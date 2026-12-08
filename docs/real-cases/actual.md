# Actual (`actual`)

Written by `python tests/references/case_pages.py` from the references in `examples/actual/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/actualbudget/actual |
| commit | 9f046e7d638b0e775d678af3c15380fa43a2f3d3 |
| licence | MIT |
| why | Yarn workspace of fifteen packages: web, Electron and Capacitor clients, a sync server and libraries, each with its own frameworks; the services are bank-sync APIs reached from code |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 174 |
| flows | 99 |
| flow steps | 390 |
| modules | 18 |
| entry points | 632 |
| routes joined to callers | 61 |
| external calls | 28 |
| stores | 53 |
| declared commands | 150 |
| proposed commands | 3 |
| environment variables | 125 |
| of which secret | 37 |
| logins | 10 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Actual | altro |  |  |  | A local-first personal finance system: web, desktop and mobile clients over one local engine, an optional sync server, a library, a command line and a documentation site. | package.json, packages | `[{"at": "package.json:5", "has": "A local-first personal finance system"}]` |  |  |  |  |  |  |
| Budget user | attore | external |  |  | The person who keeps the budget. |  | `[{"at": "packages/desktop-client/src/components/manager/WelcomeScreen.tsx:122", "has": "createBudget({})"}]` | packages/desktop-client/src/components/manager/WelcomeScreen.tsx:122, packages/desktop-client/src/components/FinancesApp.tsx:283 |  |  |  |  |  |
| Server administrator | attore | external |  |  | The person with the ADMIN role, who sets up the server, its login method, its users and the server-wide bank credentials. |  | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:572", "has": "Permissions.ADMINISTRATOR"}]` | packages/sync-server/src/app-admin.js:48, packages/desktop-client/src/components/FinancesApp.tsx:572 |  |  |  |  |  |
| Script author | attore | external |  |  | The person who drives a budget from the command line or from their own program. |  | `[{"at": "packages/cli/src/index.ts:23", "has": "CLI for Actual Budget"}]` | packages/cli/src/index.ts:22, packages/api/index.ts:14 |  |  |  |  |  |
| Site visitor | attore | external |  |  | A reader of the public documentation site. |  | `[{"at": "packages/docs/docusaurus.config.js:18", "has": "Your finances - made simple"}]` | packages/docs/docusaurus.config.js:17 |  |  |  |  |  |
| Maintainer | attore | external |  |  | A contributor or maintainer who pushes code, tags and releases. |  | `[{"at": ".github/workflows/electron-master.yml:12", "has": "tags:"}]` | CODEOWNERS, .github/workflows/electron-master.yml:10 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that runs the web client, the documentation site and the component catalogue. |  | `[{"at": "packages/desktop-client/package.json:142", "has": "vite build --mode=browser"}]` | packages/desktop-client/package.json:142, package.json:128 |  |  |  |  |  |
| Windows PC | dispositivo | external |  |  | Desktop target of Electron: NSIS installer and Microsoft Store appx. |  | `[{"at": "packages/desktop-electron/package.json:122", "has": "nsis"}]` | packages/desktop-electron/package.json:111 |  |  |  |  |  |
| Mac | dispositivo | external |  |  | Desktop target of Electron: dmg and Mac App Store build. |  | `[{"at": "packages/desktop-electron/package.json:67", "has": "dmg"}]` | packages/desktop-electron/package.json:59, packages/desktop-electron/package.json:78 |  |  |  |  |  |
| Linux PC | dispositivo | external |  |  | Desktop target of Electron: AppImage. |  | `[{"at": "packages/desktop-electron/package.json:91", "has": "AppImage"}]` | packages/desktop-electron/package.json:88 |  |  |  |  |  |
| Android phone | dispositivo | external |  |  | Android target of Capacitor, from SDK 24. |  | `[{"at": "packages/mobile-client/android/variables.gradle:2", "has": "minSdkVersion = 24"}]` | packages/mobile-client/android/app/src/main/AndroidManifest.xml, packages/mobile-client/android/variables.gradle:2 |  |  |  |  |  |
| iPhone | dispositivo | external |  |  | iOS target of Capacitor, from iOS 15. |  | `[{"at": "packages/mobile-client/ios/App/Podfile:3", "has": "platform :ios, '15.0'"}]` | packages/mobile-client/ios/App/Podfile:3 |  |  |  |  |  |
| Computer with Node.js | dispositivo | external |  |  | The machine on which the command line or a program with the API library runs. |  | `[{"at": "packages/cli/package.json:50", "has": "node"}]` | packages/cli/package.json:50, packages/api/package.json:75 |  |  |  |  |  |
| Server host | dispositivo | external |  |  | The machine or container that runs the sync server. |  | `[{"at": "packages/sync-server/docker-compose.yml:3", "has": "actualbudget/actual-server"}]` | packages/sync-server/docker-compose.yml:3, sync-server.Dockerfile:77 |  |  |  |  |  |
| Location sensor | dispositivo | external |  |  | The position of the device, through the Web Geolocation API. |  | `[{"at": "packages/desktop-client/src/payees/location-adapters.ts:50", "has": "getCurrentPosition"}]` | packages/desktop-client/src/payees/location-adapters.ts:50 |  |  |  |  |  |
| GoCardless Bank Account Data | servizio o API | external |  |  | Open-banking aggregator (formerly Nordigen). |  | `[{"at": "packages/sync-server/src/app-gocardless/services/gocardless-api.ts:21", "has": "bankaccountdata.gocardless.com"}]` | packages/sync-server/src/app-gocardless/services/gocardless-api.ts:21 | gocardless-bank-account-data | piattaforma di integrazione | source of European bank accounts and transactions | API calls and browser redirect to the bank |  |
| SimpleFIN Bridge | servizio o API | external |  |  | Bank-data bridge reached with a claimed access key. |  | `[{"at": "packages/sync-server/src/app-simplefin/app-simplefin.js:259", "has": "bridge.simplefin.org"}]` | packages/sync-server/src/app-simplefin/app-simplefin.js:496 | simplefin | piattaforma di integrazione | source of bank accounts and transactions | API calls to the address held in the access key |  |
| Pluggy | servizio o API | external |  |  | Open-finance aggregator. |  | `[{"at": "packages/sync-server/package.json:108", "has": "pluggy-sdk"}]` | packages/sync-server/src/app-pluggyai/pluggyai-service.js:63, packages/sync-server/package.json:108 | pluggy | piattaforma di integrazione | source of Brazilian bank accounts and transactions | API calls through pluggy-sdk |  |
| Akahu | servizio o API | external |  |  | Open-finance aggregator. |  | `[{"at": "packages/sync-server/src/app-akahu/app-akahu.ts:91", "has": "AkahuClient"}]` | packages/sync-server/src/app-akahu/app-akahu.ts:91, packages/sync-server/package.json:93 | akahu | piattaforma di integrazione | source of New Zealand bank accounts and transactions | API calls through the akahu SDK |  |
| Enable Banking | servizio o API | external |  |  | Open-banking aggregator. |  | `[{"at": "packages/sync-server/src/app-enablebanking/services/enablebanking-service.ts:18", "has": "api.enablebanking.com"}]` | packages/sync-server/src/app-enablebanking/services/enablebanking-service.ts:18 | enable-banking | piattaforma di integrazione | source of European bank accounts and transactions | API calls and browser redirect to the bank with a return address |  |
| OpenID provider | autenticazione | external |  |  | The identity provider the administrator configures; any issuer. |  | `[{"at": "packages/sync-server/src/accounts/openid.ts:85", "has": "Issuer.discover"}]` | packages/sync-server/src/accounts/openid.ts:85, packages/sync-server/src/load-config.js:222 |  | provider | identity of the users of a server with OpenID login | OpenID Connect or OAuth 2 authorization code with PKCE |  |
| GitHub | servizio o API | external |  |  | GitHub's API and raw content. |  | `[{"at": "packages/desktop-client/src/util/versions.ts:65", "has": "api.github.com/repos/actualbudget/actual/releases/latest"}]` | packages/desktop-client/src/util/versions.ts:65, packages/desktop-client/src/hooks/useThemeCatalog.ts:5, packages/sync-server/src/app-cors-proxy.js:48 | github | provider | source of the latest release, the news feed, the theme catalogue, themes and the plugin list; code host and releases | HTTPS reads from the client and the server; gh calls from CI |  |
| Github Actions | servizio o API | external |  |  | Runs the checks, the builds and the publications. |  | `[{"at": ".github/workflows/check.yml:116", "has": "yarn test"}]` | .github/workflows/build.yml, .github/workflows/check.yml | github.actions | provider | continuous integration and release runner | workflows of the repository |  |
| Depot.dev | servizio o API | external |  |  | Hosted runners for the workflows. |  | `[{"at": ".github/workflows/check.yml:118", "has": "depot/test-report-action"}]` | .github/workflows/check.yml:118, .github/workflows/build.yml:26 | depotdev | provider | CI runners and test reports | runner labels and a report action |  |
| Netlify | servizio o API | external |  |  | Static hosting of the released web bundle; pull-request previews by its environment variables. |  | `[{"at": ".github/workflows/netlify-release.yml:50", "has": "netlify deploy"}]` | .github/workflows/netlify-release.yml:50, packages/desktop-client/public/_redirects:1 | netlify | provider | hosting of the web client | deploy from the release workflow |  |
| Docker Hub | servizio o API | external |  |  | Public image registry. |  | `[{"at": ".github/workflows/docker-nightly.yml:61", "has": "Docker Hub"}]` | .github/workflows/docker-release.yml:67, .github/workflows/docker-nightly.yml:61 | docker-hub | provider | registry of the sync server image | image push from CI |  |
| GitHub Container Registry | servizio o API | external |  |  | ghcr.io. |  | `[{"at": ".github/workflows/docker-nightly.yml:72", "has": "ghcr.io"}]` | .github/workflows/docker-nightly.yml:72 |  | provider | second registry of the sync server image | image push from CI |  |
| npm | servizio o API | external |  |  | Holds core, web, sync-server, api, cli and crdt. |  | `[{"at": ".github/workflows/publish-crdt.yml:88", "has": "npm publish"}]` | .github/workflows/publish-npm-packages.yml:122, .github/workflows/publish-crdt.yml:88 | npm | provider | registry of the published packages | publish from CI with provenance |  |
| App Store | servizio o API | external |  |  | Apple's store. |  | `[{"at": ".github/workflows/publish-ios.yml:145", "has": "Upload to App Store Connect"}]` | .github/workflows/publish-ios.yml:145, .github/workflows/publish-mac-app-store.yml:105 | app-store | provider | distribution of the iOS and Mac apps | upload through App Store Connect |  |
| Microsoft Store | servizio o API | external |  |  | Microsoft's store. |  | `[{"at": ".github/workflows/publish-microsoft-store.yml:91", "has": "Submit to Microsoft Store"}]` | .github/workflows/publish-microsoft-store.yml:91 |  | provider | distribution of the Windows app | submission with StoreBroker |  |
| Flathub | servizio o API | external |  |  | Flatpak store. |  | `[{"at": ".github/workflows/publish-flathub.yml:125", "has": "Create PR in Flathub repo"}]` | .github/workflows/publish-flathub.yml:125 |  | provider | distribution of the Linux app | pull request on the Flathub manifest repository |  |
| Weblate | servizio o API | external |  |  | Hosted Weblate project. |  | `[{"at": ".github/workflows/i18n-string-extract-master.yml:56", "has": "hosted.weblate.org"}]` | .github/workflows/i18n-string-extract-master.yml:56 |  | provider | crowd translation of the strings | wlc calls from a daily workflow and a translations git repository |  |
| Discord | servizio o API | external |  |  | Chat server of the project. |  | `[{"at": ".github/workflows/discord-release-notifications.yml:31", "has": "actions-status-discord"}]` | .github/workflows/discord-release-notifications.yml:31 | discord | provider | release and nightly-scan notices to the community | webhook from CI |  |
| Web client | applicazione |  | Actual | Browser, Desktop app, Android app, iOS app | The React interface, served to browsers and hosted as the page of the desktop and mobile shells. | packages/desktop-client | `[{"at": "packages/desktop-client/src/index.tsx:96", "has": "root.render("}]` |  |  |  |  |  |  |
| Connect to a server | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | Choice of the sync server, or of none; on the desktop also the start of the embedded server. | packages/desktop-client/src/components/manager/ConfigServer.tsx, packages/desktop-client/src/components/manager/ServerURL.tsx, packages/desktop-client/src/components/ServerContext.tsx | `[{"at": "packages/desktop-client/src/components/manager/ManagementApp.tsx:193", "has": "/config-server"}]` |  |  |  |  |  |  |
| Server set-up | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | «Welcome to Actual!»: first password of a new server. | packages/desktop-client/src/components/manager/subscribe/Bootstrap.tsx, packages/desktop-client/src/components/manager/subscribe/ConfirmPasswordForm.tsx | `[{"at": "packages/desktop-client/src/components/manager/ManagementApp.tsx:194", "has": "/bootstrap"}]` |  |  |  |  |  |  |
| Sign in | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | Sign-in with password, header or OpenID, and the page the OpenID login returns to. | packages/desktop-client/src/components/manager/subscribe/Login.tsx, packages/desktop-client/src/components/manager/subscribe/OpenIdCallback.ts, packages/desktop-client/src/components/manager/subscribe/OpenIdForm.tsx | `[{"at": "packages/desktop-client/src/components/manager/ManagementApp.tsx:190", "has": "/login"}]` |  |  |  |  |  |  |
| Change password | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | Change of the server password. | packages/desktop-client/src/components/manager/subscribe/ChangePassword.tsx | `[{"at": "packages/desktop-client/src/components/manager/ManagementApp.tsx:139", "has": "/change-password"}]` |  |  |  |  |  |  |
| Files | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | The list of local and remote budget files, with the welcome page when there is none. | packages/desktop-client/src/components/manager/BudgetFileSelection.tsx, packages/desktop-client/src/components/manager/WelcomeScreen.tsx, packages/desktop-client/src/budgetfiles | `[{"at": "packages/desktop-client/src/components/manager/ManagementApp.tsx:141", "has": "BudgetFileSelection"}]` |  |  |  |  |  |  |
| Import budget | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | Import of a budget exported from Actual, YNAB4 or nYNAB. | packages/desktop-client/src/components/modals/manager/ImportModal.tsx, packages/desktop-client/src/components/modals/manager/ImportActualModal.tsx, packages/desktop-client/src/components/modals/manager/ImportYNAB4Modal.tsx, packages/desktop-client/src/components/modals/manager/ImportYNAB5Modal.tsx, packages/desktop-client/src/components/modals/manager/ImportProgress.tsx | `[{"at": "packages/desktop-client/src/components/modals/manager/ImportYNAB4Modal.tsx:43", "has": "type: 'ynab4'"}]` |  |  |  |  |  |  |
| Budget | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | The monthly budget, envelope or tracking, on wide and narrow layouts. | packages/desktop-client/src/components/budget, packages/desktop-client/src/components/mobile/budget/BudgetPage.tsx, packages/desktop-client/src/budget | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:283", "has": "/budget"}]` |  |  |  |  |  |  |
| Category transactions | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | The transactions of one category. | packages/desktop-client/src/components/mobile/budget/CategoryPage.tsx, packages/desktop-client/src/components/mobile/budget/CategoryTransactions.tsx | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:557", "has": "/categories/:id"}]` |  |  |  |  |  |  |
| Accounts | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | The accounts, all or one, with the table of transactions and reconciliation. | packages/desktop-client/src/components/accounts, packages/desktop-client/src/components/mobile/accounts, packages/desktop-client/src/components/transactions, packages/desktop-client/src/accounts | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:531", "has": "/accounts/:id"}]` |  |  |  |  |  |  |
| Transaction entry | schermata |  | Web client | Browser, Android app, iOS app | The narrow-layout form of one transaction, with nearby payees. | packages/desktop-client/src/components/mobile/transactions, packages/desktop-client/src/payees/location-adapters.ts | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:543", "has": "/transactions/:transactionId"}]` |  |  |  |  |  |  |
| Import transactions | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | Import of a CSV, TSV, QIF, OFX, QFX or CAMT file into an account. | packages/desktop-client/src/components/modals/ImportTransactionsModal | `[{"at": "packages/desktop-client/src/components/modals/ImportTransactionsModal/ImportTransactionsModal.tsx:392", "has": "transactions-parse-file"}]` |  |  |  |  |  |  |
| Link bank account | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | The dialogs that choose a provider, send the user to the bank and link its accounts. | packages/desktop-client/src/components/modals/CreateAccountModal.tsx, packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx, packages/desktop-client/src/components/modals/GoCardlessExternalMsgModal.tsx, packages/desktop-client/src/components/modals/EnableBankingExternalMsgModal.tsx, packages/desktop-client/src/gocardless.ts, packages/desktop-client/src/enablebanking.ts, packages/desktop-client/src/components/banksync/useBuiltInBankSyncProviders.ts | `[{"at": "packages/desktop-client/src/gocardless.ts:26", "has": "gocardless-create-web-token"}]` |  |  |  |  |  |  |
| Bank authorization return | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | The pages the bank's authorization returns to. | packages/desktop-client/src/components/EnableBankingCallback.tsx, packages/desktop-client/src/components/gocardless/GoCardlessLink.tsx | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:514", "has": "/enablebanking/auth_callback"}]` |  |  |  |  |  |  |
| Bank Sync | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | The providers, the linked accounts, their field mapping and the automatic interval. | packages/desktop-client/src/components/banksync, packages/desktop-client/src/components/mobile/banksync, packages/desktop-client/src/components/modals/GoCardlessInitialiseModal.tsx, packages/desktop-client/src/components/modals/SimpleFinInitialiseModal.tsx, packages/desktop-client/src/components/modals/PluggyAiInitialiseModal.tsx, packages/desktop-client/src/components/modals/AkahuInitialiseModal.tsx, packages/desktop-client/src/components/modals/EnableBankingInitialiseModal.tsx | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:413", "has": "/bank-sync"}]` |  |  |  |  |  |  |
| Automatic bank sync | lavoro a orario |  | Web client |  | Every minute while the app is open, starts a bank sync when the chosen interval has passed. | packages/desktop-client/src/hooks/useAutomaticBankSync.ts | `[{"at": "packages/desktop-client/src/hooks/useAutomaticBankSync.ts:142", "has": "setInterval(maybeSync"}]` |  |  |  |  |  |  |
| Schedules | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | The scheduled transactions and their discovery. | packages/desktop-client/src/components/schedules, packages/desktop-client/src/components/mobile/schedules | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:295", "has": "/schedules"}]` |  |  |  |  |  |  |
| Payees | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | The payees, with rename and merge. | packages/desktop-client/src/components/payees, packages/desktop-client/src/components/mobile/payees, packages/desktop-client/src/payees | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:361", "has": "/payees"}]` |  |  |  |  |  |  |
| Tags | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | The tags used in notes. | packages/desktop-client/src/components/tags, packages/desktop-client/src/components/mobile/tags, packages/desktop-client/src/tags | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:387", "has": "/tags"}]` |  |  |  |  |  |  |
| Rules | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | The rules that fill transactions, and their editor. | packages/desktop-client/src/components/rules, packages/desktop-client/src/components/ManageRules.tsx, packages/desktop-client/src/components/mobile/rules | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:400", "has": "/rules"}]` |  |  |  |  |  |  |
| Reports | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | The report dashboards and the single reports. | packages/desktop-client/src/components/reports, packages/desktop-client/src/reports | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:280", "has": "/reports/*"}]` |  |  |  |  |  |  |
| Dashboard | schermata |  | Reports | Browser, Desktop app, Android app, iOS app | A page of report widgets the user arranges. | packages/desktop-client/src/components/reports/Overview.tsx, packages/desktop-client/src/components/reports/ReportsDashboardRouter.tsx | `[{"at": "packages/desktop-client/src/components/reports/ReportRouter.tsx:44", "has": "/:dashboardId"}]` |  |  |  |  |  |  |
| Net Worth | schermata |  | Reports | Browser, Desktop app, Android app, iOS app | Net worth over time. | packages/desktop-client/src/components/reports/reports/NetWorth.tsx, packages/desktop-client/src/components/reports/spreadsheets/net-worth-spreadsheet.ts | `[{"at": "packages/desktop-client/src/components/reports/ReportRouter.tsx:46", "has": "/net-worth"}]` |  |  |  |  |  |  |
| Cash Flow | schermata |  | Reports | Browser, Desktop app, Android app, iOS app | Income and expenses over time. | packages/desktop-client/src/components/reports/reports/CashFlow.tsx | `[{"at": "packages/desktop-client/src/components/reports/ReportRouter.tsx:94", "has": "/cash-flow"}]` |  |  |  |  |  |  |
| Custom Report editor | schermata |  | Reports | Browser, Desktop app, Android app, iOS app | A report the user builds and saves. | packages/desktop-client/src/components/reports/reports/CustomReport.tsx, packages/desktop-client/src/components/reports/SaveReport.tsx | `[{"at": "packages/desktop-client/src/components/reports/ReportRouter.tsx:110", "has": "/custom"}]` |  |  |  |  |  |  |
| Spending Analysis | schermata |  | Reports | Browser, Desktop app, Android app, iOS app | Spending of a month against another period. | packages/desktop-client/src/components/reports/reports/Spending.tsx | `[{"at": "packages/desktop-client/src/components/reports/ReportRouter.tsx:126", "has": "/spending"}]` |  |  |  |  |  |  |
| Summary | schermata |  | Reports | Browser, Desktop app, Android app, iOS app | One summed or averaged figure. | packages/desktop-client/src/components/reports/reports/Summary.tsx | `[{"at": "packages/desktop-client/src/components/reports/ReportRouter.tsx:162", "has": "/summary"}]` |  |  |  |  |  |  |
| Calendar | schermata |  | Reports | Browser, Desktop app, Android app, iOS app | Transactions by day. | packages/desktop-client/src/components/reports/reports/Calendar.tsx | `[{"at": "packages/desktop-client/src/components/reports/ReportRouter.tsx:178", "has": "/calendar"}]` |  |  |  |  |  |  |
| Formula | schermata |  | Reports | Browser, Desktop app, Android app, iOS app | A spreadsheet formula over queries. | packages/desktop-client/src/components/reports/reports/Formula.tsx, packages/desktop-client/src/hooks/useFormulaExecution.ts | `[{"at": "packages/desktop-client/src/components/reports/ReportRouter.tsx:194", "has": "/formula"}]` |  |  |  |  |  |  |
| Analysis reports | schermata |  | Reports | Browser, Desktop app, Android app, iOS app | Crossover point, age of money, budget analysis, Sankey and Monte Carlo reports, some behind a feature flag. | packages/desktop-client/src/components/reports/reports/Crossover.tsx, packages/desktop-client/src/components/reports/reports/AgeOfMoney.tsx, packages/desktop-client/src/components/reports/reports/BudgetAnalysis.tsx, packages/desktop-client/src/components/reports/reports/Sankey.tsx, packages/desktop-client/src/components/reports/reports/monte-carlo | `[{"at": "packages/desktop-client/src/components/reports/ReportRouter.tsx:62", "has": "/crossover"}]` |  |  |  |  |  |  |
| Balance Forecast | schermata |  | Reports | Browser, Desktop app, Android app, iOS app | Forecast of balances from schedules. | packages/desktop-client/src/components/reports/reports/BalanceForecast.tsx, packages/desktop-client/src/hooks/useBalanceForecast.ts | `[{"at": "packages/desktop-client/src/components/reports/ReportRouter.tsx:212", "has": "/forecast"}]` |  |  |  |  |  |  |
| Settings | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | General, advanced and experimental settings. | packages/desktop-client/src/components/settings | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:429", "has": "/settings"}]` |  |  |  |  |  |  |
| Export | schermata |  | Settings | Browser, Desktop app, Android app, iOS app | Export of the budget as a zip. | packages/desktop-client/src/components/settings/Export.tsx | `[{"at": "packages/desktop-client/src/components/settings/Export.tsx:53", "has": "Export"}]` |  |  |  |  |  |  |
| End-to-end encryption | schermata |  | Settings | Browser, Desktop app, Android app, iOS app | Creation and repair of the encryption key of a budget. | packages/desktop-client/src/components/settings/Encryption.tsx, packages/desktop-client/src/components/modals/CreateEncryptionKeyModal.tsx, packages/desktop-client/src/components/modals/FixEncryptionKeyModal.tsx | `[{"at": "packages/desktop-client/src/components/settings/Encryption.tsx:49", "has": "End-to-end encryption"}]` |  |  |  |  |  |  |
| API keys | schermata |  | Settings | Browser, Desktop app, Android app, iOS app | The budget-scoped API keys of the user. | packages/desktop-client/src/components/settings/ApiKeys.tsx, packages/desktop-client/src/components/modals/ApiKeyModal.tsx | `[{"at": "packages/desktop-client/src/components/settings/ApiKeys.tsx:61", "has": "API keys"}]` |  |  |  |  |  |  |
| Authentication method | schermata |  | Settings | Browser, Desktop app, Android app, iOS app | Switch of the server between password and OpenID. | packages/desktop-client/src/components/settings/AuthSettings.tsx, packages/desktop-client/src/components/modals/OpenIDEnableModal.tsx, packages/desktop-client/src/components/modals/PasswordEnableModal.tsx | `[{"at": "packages/desktop-client/src/components/settings/AuthSettings.tsx:33", "has": "Authentication method"}]` |  |  |  |  |  |  |
| Backups | schermata |  | Settings | Desktop app | The local backups of a budget, and the return to one. | packages/desktop-client/src/components/settings/Backups.tsx, packages/desktop-client/src/components/modals/LoadBackupModal.tsx | `[{"at": "packages/desktop-client/src/components/settings/Backups.tsx:13", "has": "Backups"}]` |  |  |  |  |  |  |
| Themes | schermata |  | Settings | Browser, Desktop app, Android app, iOS app | Choice of a theme and installation of a custom one from GitHub. | packages/desktop-client/src/components/settings/Themes.tsx, packages/desktop-client/src/components/settings/ThemeInstaller.tsx, packages/desktop-client/src/style/customThemes.ts, packages/desktop-client/src/hooks/useThemeCatalog.ts | `[{"at": "packages/desktop-client/src/components/settings/ThemeInstaller.tsx:69", "has": "useThemeCatalog"}]` |  |  |  |  |  |  |
| Reset sync | schermata |  | Settings | Browser, Desktop app, Android app, iOS app | Reset of the budget cache and of the sync state. | packages/desktop-client/src/components/settings/Reset.tsx, packages/desktop-client/src/app/appSlice.ts | `[{"at": "packages/desktop-client/src/components/settings/Reset.tsx:63", "has": "Sync"}]` |  |  |  |  |  |  |
| Notifications | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | The project's news and releases inside the app. | packages/desktop-client/src/components/news, packages/desktop-client/src/news, packages/desktop-client/src/util/versions.ts | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:426", "has": "/notifications"}]` |  |  |  |  |  |  |
| User Directory | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | The users of a server with OpenID login. | packages/desktop-client/src/components/admin/UserDirectory, packages/desktop-client/src/components/modals/EditUser.tsx | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:569", "has": "/user-directory"}]` |  |  |  |  |  |  |
| User Access | schermata |  | Web client | Browser, Desktop app, Android app, iOS app | Who may open a budget, and who owns it. | packages/desktop-client/src/components/admin/UserAccess, packages/desktop-client/src/components/modals/EditAccess.tsx, packages/desktop-client/src/components/modals/TransferOwnership.tsx | `[{"at": "packages/desktop-client/src/components/FinancesApp.tsx:580", "has": "/user-access"}]` |  |  |  |  |  |  |
| Live views | funzionalità |  | Web client |  | The listeners that refresh the screens when the core pushes a change. | packages/desktop-client/src/sync-events.ts, packages/desktop-client/src/global-events.ts, packages/desktop-client/src/queries, packages/desktop-client/src/hooks/useSpreadsheet.tsx, packages/desktop-client/src/undo | `[{"at": "packages/desktop-client/src/queries/liveQuery.ts:139", "has": "sync-event"}]` |  |  |  |  |  |  |
| Browser backend | funzionalità |  | Web client |  | The workers that run the core next to the page, with one coordinator for several tabs. | packages/desktop-client/src/browser-preload.js, packages/desktop-client/src/browser-server.js, packages/desktop-client/src/shared-browser-server.ts, packages/desktop-client/src/browser-preload.mobile.ts, packages/desktop-client/src/browser-preload.electron.ts | `[{"at": "packages/desktop-client/src/browser-preload.js:54", "has": "startBrowserBackend"}]` |  |  |  |  |  |  |
| Plugin service worker | funzionalità |  | Web client | Browser | A service worker that serves the files of front-end plugins; built and staged, its registration is switched off. | packages/plugins-service | `[{"at": "packages/plugins-service/src/plugin-service-worker.ts:65", "has": "handlePlugin"}]` |  |  |  |  |  |  |
| Desktop app | applicazione |  | Actual | Windows PC, Mac, Linux PC | The Electron shell: window, menus, dialogs, the backend process and the embedded sync server. | packages/desktop-electron | `[{"at": "packages/desktop-electron/index.ts:630", "has": "app.on('ready'"}]` |  |  |  |  |  |  |
| Application window | funzionalità |  | Desktop app |  | The window that loads the web client, and its bridge to the main process. | packages/desktop-electron/index.ts, packages/desktop-electron/preload.ts, packages/desktop-electron/menu.ts, packages/desktop-electron/external-links.ts, packages/desktop-electron/security.ts | `[{"at": "packages/desktop-electron/index.ts:523", "has": "new BrowserWindow"}]` |  |  |  |  |  |  |
| Backend process | funzionalità |  | Desktop app |  | The utility process that loads the core bundle. | packages/desktop-electron/server.ts, packages/desktop-electron/certificates.ts | `[{"at": "packages/desktop-electron/index.ts:334", "has": "utilityProcess.fork"}]` |  |  |  |  |  |  |
| Embedded sync server | funzionalità |  | Desktop app |  | Starts and stops a sync server on the same computer. | packages/desktop-electron/index.ts::startSyncServer, packages/desktop-electron/index.ts::stopSyncServer | `[{"at": "packages/desktop-electron/index.ts:393", "has": "startSyncServer"}]` |  |  |  |  |  |  |
| OpenID return listener | servizio o API |  | Desktop app |  | A local HTTP listener on port 3010 that takes the session back after an OpenID login in the browser. | packages/desktop-electron/index.ts::createOAuthServer | `[{"at": "packages/desktop-electron/index.ts:114", "has": "3010"}]` |  |  |  |  |  |  |
| Global preferences file | filesystem |  | Desktop app |  | global-store.json in the data folder: server address, session, theme and other device preferences. | packages/desktop-electron/index.ts::getGlobalPrefsPath, packages/loot-core/src/platform/server/asyncStorage/index.electron.ts | `[{"at": "packages/desktop-electron/index.ts:167", "has": "global-store.json"}]` |  |  |  |  |  |  |
| Window state file | filesystem |  | Desktop app |  | window.json: size and position of the window. | packages/desktop-electron/window-state.ts | `[{"at": "packages/desktop-electron/window-state.ts:52", "has": "window.json"}]` |  |  |  |  |  |  |
| Mobile app | applicazione |  | Actual |  | The Capacitor wrapper of the mobile build of the web client. | packages/mobile-client/package.json, packages/mobile-client/capacitor.config.ts, packages/mobile-client/bin | `[{"at": "packages/mobile-client/capacitor.config.ts:5", "has": "Actual Budget"}]` |  |  |  |  |  |  |
| Android app | applicazione |  | Mobile app | Android phone | The Android shell with its WebView. | packages/mobile-client/android | `[{"at": "packages/mobile-client/android/app/src/main/java/org/actualbudget/MainActivity.java:5", "has": "BridgeActivity"}]` |  |  |  |  |  |  |
| iOS app | applicazione |  | Mobile app | iPhone | The iOS shell with its WebView. | packages/mobile-client/ios | `[{"at": "packages/mobile-client/ios/App/App/AppDelegate.swift:5", "has": "class AppDelegate"}]` |  |  |  |  |  |  |
| Share cache | filesystem |  | Mobile app |  | The app's cache folder, where an export is written before the system share sheet takes it. | packages/desktop-client/src/util/saveFileInNativeApp.ts | `[{"at": "packages/desktop-client/src/util/saveFileInNativeApp.ts:21", "has": "Directory.Cache"}]` |  |  |  |  |  |  |
| Core | servizio o API |  | Actual | Web client, Desktop app, API library | The local engine: it answers named messages from the interface or the library and owns the budget file. | packages/loot-core | `[{"at": "packages/loot-core/src/server/main.ts:134", "has": "app.combine"}]` |  |  |  |  |  |  |
| Sign-in requests | servizio o API |  | Core |  | Server address, bootstrap, sign-in, sign-out, password, OpenID and API keys. | packages/loot-core/src/server/auth, packages/loot-core/src/server/server-config.ts, packages/loot-core/src/server/main.ts, packages/loot-core/src/server/post.ts | `[{"at": "packages/loot-core/src/server/auth/app.ts:40", "has": "subscribe-sign-in"}]` |  |  |  |  |  |  |
| User administration requests | servizio o API |  | Core |  | Users and access to budgets. | packages/loot-core/src/server/admin | `[{"at": "packages/loot-core/src/server/admin/app.ts:27", "has": "users-get"}]` |  |  |  |  |  |  |
| Budget file requests | servizio o API |  | Core |  | Create, open, close, upload, download, duplicate, delete, import and export a budget file. | packages/loot-core/src/server/budgetfiles/app.ts, packages/loot-core/src/server/cloud-storage.ts, packages/loot-core/src/server/prefs.ts, packages/loot-core/src/server/update.ts, packages/loot-core/src/server/migrate | `[{"at": "packages/loot-core/src/server/budgetfiles/app.ts:94", "has": "load-budget"}]` |  |  |  |  |  |  |
| Budget importers | funzionalità |  | Core |  | Readers of Actual, YNAB4 and nYNAB exports. | packages/loot-core/src/server/importers | `[{"at": "packages/loot-core/src/server/importers/index.ts:17", "has": "importers"}]` |  |  |  |  |  |  |
| Account requests | servizio o API |  | Core |  | Accounts, account groups, links to banks and bank sync. | packages/loot-core/src/server/accounts, packages/loot-core/src/server/account-groups | `[{"at": "packages/loot-core/src/server/accounts/app.ts:1828", "has": "accounts-bank-sync"}]` |  |  |  |  |  |  |
| Transaction requests | servizio o API |  | Core |  | Writing, merging, importing and exporting transactions. | packages/loot-core/src/server/transactions/app.ts, packages/loot-core/src/server/transactions/index.ts, packages/loot-core/src/server/transactions/import, packages/loot-core/src/server/transactions/export, packages/loot-core/src/server/transactions/merge.ts, packages/loot-core/src/server/transactions/transfer.ts, packages/loot-core/src/server/tools | `[{"at": "packages/loot-core/src/server/transactions/app.ts:156", "has": "transactions-batch-update"}]` |  |  |  |  |  |  |
| Budget requests | servizio o API |  | Core |  | Budgeted amounts, templates, categories and their groups. | packages/loot-core/src/server/budget | `[{"at": "packages/loot-core/src/server/budget/app.ts:74", "has": "budget/budget-amount"}]` |  |  |  |  |  |  |
| Schedule requests | servizio o API |  | Core |  | Scheduled transactions. | packages/loot-core/src/server/schedules | `[{"at": "packages/loot-core/src/server/schedules/app.ts:852", "has": "schedule/create"}]` |  |  |  |  |  |  |
| Schedule posting | funzionalità |  | Core |  | Once a day, after a sync ends, advances the schedules and posts the transactions that are due. | packages/loot-core/src/server/schedules/app.ts::advanceSchedulesService | `[{"at": "packages/loot-core/src/server/schedules/app.ts:672", "has": "advanceSchedulesService"}]` |  |  |  |  |  |  |
| Rule, payee, tag and note requests | servizio o API |  | Core |  | Rules, payees and their places, tags, notes and saved filters. | packages/loot-core/src/server/rules, packages/loot-core/src/server/payees, packages/loot-core/src/server/tags, packages/loot-core/src/server/notes, packages/loot-core/src/server/filters, packages/loot-core/src/server/transactions/transaction-rules.ts | `[{"at": "packages/loot-core/src/server/rules/app.ts:88", "has": "rule-add"}]` |  |  |  |  |  |  |
| Report requests | servizio o API |  | Core |  | Custom reports, dashboards, forecast and formula preferences. | packages/loot-core/src/server/reports, packages/loot-core/src/server/dashboard, packages/loot-core/src/server/forecast, packages/loot-core/src/server/formulas | `[{"at": "packages/loot-core/src/server/reports/app.ts:207", "has": "report/create"}]` |  |  |  |  |  |  |
| Query requests | servizio o API |  | Core |  | ActualQL queries and the cells of the budget spreadsheet. | packages/loot-core/src/server/aql, packages/loot-core/src/server/spreadsheet, packages/loot-core/src/server/sheet.ts | `[{"at": "packages/loot-core/src/server/main.ts:70", "has": "handlers['query']"}]` |  |  |  |  |  |  |
| Preference requests | servizio o API |  | Core |  | Device, budget and server preferences. | packages/loot-core/src/server/preferences | `[{"at": "packages/loot-core/src/server/preferences/app.ts:41", "has": "save-global-prefs"}]` |  |  |  |  |  |  |
| Encryption requests | servizio o API |  | Core |  | Creation and test of the key that encrypts a budget end to end. | packages/loot-core/src/server/encryption | `[{"at": "packages/loot-core/src/server/encryption/app.ts:20", "has": "key-make"}]` |  |  |  |  |  |  |
| Sync engine | funzionalità |  | Core |  | Every write becomes CRDT messages, applied locally, kept in a log and exchanged with the server. | packages/loot-core/src/server/sync, packages/loot-core/src/server/db, packages/loot-core/src/server/mutators.ts, packages/loot-core/src/server/undo.ts | `[{"at": "packages/loot-core/src/server/sync/index.ts:757", "has": "sendMessages"}]` |  |  |  |  |  |  |
| Automation requests | servizio o API |  | Core |  | The api/… messages, for the library and the command line. | packages/loot-core/src/server/api.ts, packages/loot-core/src/server/api-models.ts | `[{"at": "packages/loot-core/src/server/api.ts:249", "has": "api/download-budget"}]` |  |  |  |  |  |  |
| Backup job | lavoro a orario |  | Core |  | Every fifteen minutes while a budget is open outside a browser, zips the budget. | packages/loot-core/src/server/budgetfiles/backups.ts | `[{"at": "packages/loot-core/src/server/budgetfiles/backups.ts:263", "has": "setInterval"}]` |  |  |  |  |  |  |
| Storage adapters | funzionalità |  | Core |  | File, key-value and SQLite access for each platform. | packages/loot-core/src/platform/server, packages/loot-core/src/server/storage | `[{"at": "packages/loot-core/src/server/storage/app.ts:18", "has": "storage-flush"}]` |  |  |  |  |  |  |
| Budget folder | filesystem |  | Core |  | One folder per budget, with db.sqlite and metadata.json; in the browser a folder of the virtual file system. | packages/loot-core/src/platform/server/fs/shared.ts::getBudgetDir | `[{"at": "packages/loot-core/src/server/budgetfiles/app.ts:524", "has": "db.sqlite"}]` |  |  |  |  |  |  |
| Backups folder | filesystem |  | Core | Budget folder | The zipped copies of a budget, ten at most. | packages/loot-core/src/server/budgetfiles/backups.ts::makeBackup | `[{"at": "packages/loot-core/src/server/budgetfiles/backups.ts:117", "has": "backups"}]` |  |  |  |  |  |  |
| Browser storage | filesystem |  | Core | Browser | IndexedDB (key-value and files) and the origin private file system, where the browser keeps budgets and the session. | packages/loot-core/src/platform/server/indexeddb, packages/loot-core/src/platform/server/sqlite/storage | `[{"at": "packages/loot-core/src/platform/server/indexeddb/index.ts:9", "has": "indexedDB.open"}]` |  |  |  |  |  |  |
| Budget database | database |  | Actual | Budget folder, Browser storage | The SQLite file of one budget. | packages/loot-core/migrations, packages/loot-core/src/server/sql, packages/loot-core/src/server/aql/schema | `[{"at": "packages/loot-core/src/server/sql/init.sql:38", "has": "CREATE TABLE transactions"}]` |  |  |  |  |  |  |
| Account | entità |  | Budget database | Budget database | A bank or cash account, with its link to a provider. | store:budget/accounts, packages/loot-core/src/server/sql/init.sql | `[{"at": "packages/loot-core/src/server/sql/init.sql:14", "has": "CREATE TABLE accounts"}]` |  |  |  |  |  |  |
| Account group | entità |  | Budget database | Budget database | A named group of accounts. | store:budget/account_groups, packages/loot-core/migrations/1787013118115_add_account_groups.sql | `[{"at": "packages/loot-core/migrations/1787013118115_add_account_groups.sql:3", "has": "account_groups"}]` |  |  |  |  |  |  |
| Transaction | entità |  | Budget database | Budget database | A movement of an account, whole or split. | store:budget/transactions, packages/loot-core/src/server/sql/init.sql | `[{"at": "packages/loot-core/src/server/sql/init.sql:38", "has": "CREATE TABLE transactions"}]` |  |  |  |  |  |  |
| Category | entità |  | Budget database | Budget database | A spending or income category. | store:budget/categories, packages/loot-core/src/server/sql/init.sql | `[{"at": "packages/loot-core/src/server/sql/init.sql:58", "has": "CREATE TABLE categories"}]` |  |  |  |  |  |  |
| Category group | entità |  | Budget database | Budget database | A group of categories. | store:budget/category_groups, packages/loot-core/src/server/sql/init.sql | `[{"at": "packages/loot-core/src/server/sql/init.sql:66", "has": "CREATE TABLE category_groups"}]` |  |  |  |  |  |  |
| Budgeted amount | entità |  | Budget database | Budget database | What a category receives in a month, in envelope or tracking budgeting. | store:budget/zero_budgets, store:budget/reflect_budgets, store:budget/zero_budget_months, packages/loot-core/migrations/1632571489012_remove_cache.js | `[{"at": "packages/loot-core/migrations/1632571489012_remove_cache.js:11", "has": "zero_budgets"}]` |  |  |  |  |  |  |
| Payee | entità |  | Budget database | Budget database | Who is paid or pays. | store:budget/payees, store:budget/payee_mapping, packages/loot-core/migrations/1550601598648_payees.sql | `[{"at": "packages/loot-core/migrations/1550601598648_payees.sql:3", "has": "payees"}]` |  |  |  |  |  |  |
| Payee location | entità |  | Budget database | Budget database | A place where a payee was used. | store:budget/payee_locations, packages/loot-core/migrations/1768872504000_add_payee_locations.sql | `[{"at": "packages/loot-core/migrations/1768872504000_add_payee_locations.sql:3", "has": "payee_locations"}]` |  |  |  |  |  |  |
| Schedule | entità |  | Budget database | Budget database | A recurring or single future transaction. | store:budget/schedules, store:budget/schedules_next_date, packages/loot-core/migrations/1618975177358_schedules.sql | `[{"at": "packages/loot-core/migrations/1618975177358_schedules.sql:3", "has": "schedules"}]` |  |  |  |  |  |  |
| Rule | entità |  | Budget database | Budget database | Conditions and actions applied to transactions. | store:budget/rules, packages/loot-core/migrations/1597756566448_rules.sql | `[{"at": "packages/loot-core/migrations/1597756566448_rules.sql:3", "has": "rules"}]` |  |  |  |  |  |  |
| Tag | entità |  | Budget database | Budget database | A tag written in notes, with its colour. | store:budget/tags, packages/loot-core/migrations/1749799110000_add_tags.sql | `[{"at": "packages/loot-core/migrations/1749799110000_add_tags.sql:3", "has": "tags"}]` |  |  |  |  |  |  |
| Note | entità |  | Budget database | Budget database | A note on a category, a month or an account. | store:budget/notes, packages/loot-core/migrations/1632571489012_remove_cache.js, packages/loot-core/src/server/notes/app.ts | `[{"at": "packages/loot-core/src/server/notes/app.ts:19", "has": "notes"}]` |  |  |  |  |  |  |
| Custom report | entità |  | Budget database | Budget database | A saved report. | store:budget/custom_reports, packages/loot-core/migrations/1707267033000_reports.sql | `[{"at": "packages/loot-core/migrations/1707267033000_reports.sql:3", "has": "custom_reports"}]` |  |  |  |  |  |  |
| Dashboard page | entità |  | Budget database | Budget database | A dashboard and its widgets. | store:budget/dashboard_pages, store:budget/dashboard, packages/loot-core/migrations/1765518577215_multiple_dashboards.js | `[{"at": "packages/loot-core/migrations/1765518577215_multiple_dashboards.js:7", "has": "dashboard_pages"}]` |  |  |  |  |  |  |
| Saved filter | entità |  | Budget database | Budget database | A named filter of transactions. | store:budget/transaction_filters, packages/loot-core/migrations/1688749527273_transaction_filters.sql | `[{"at": "packages/loot-core/migrations/1688749527273_transaction_filters.sql:3", "has": "transaction_filters"}]` |  |  |  |  |  |  |
| Synced preference | entità |  | Budget database | Budget database | A preference that travels with the budget. | store:budget/preferences, packages/loot-core/migrations/1723665565000_prefs.js | `[{"at": "packages/loot-core/migrations/1723665565000_prefs.js:21", "has": "preferences"}]` |  |  |  |  |  |  |
| Change message | entità |  | Budget database | Budget database | The log of every change and the clock of the device. | store:budget/messages_crdt, store:budget/messages_clock, packages/loot-core/src/server/sql/init.sql | `[{"at": "packages/loot-core/src/server/sql/init.sql:73", "has": "messages_crdt"}]` |  |  |  |  |  |  |
| Budget metadata | entità |  | Core | Budget folder | metadata.json: name, cloud file, group and key of a budget. | packages/loot-core/src/server/prefs.ts | `[{"at": "packages/loot-core/src/server/prefs.ts:30", "has": "metadata.json"}]` |  |  |  |  |  |  |
| Sync protocol | funzionalità |  | Actual |  | Hybrid timestamps, the Merkle trie and the protobuf messages shared by core and server. | packages/crdt | `[{"at": "packages/crdt/package.json:4", "has": "CRDT layer of Actual"}]` |  |  |  |  |  |  |
| Sync server | servizio o API |  | Actual | Server host | The Express server: sessions, budget files, change messages, bank providers and the web client. | packages/sync-server | `[{"at": "packages/sync-server/src/app.ts:28", "has": "const app = express()"}]` |  |  |  |  |  |  |
| Account routes | servizio o API |  | Sync server |  | Bootstrap, login, logout, password, session check and server preferences. | packages/sync-server/src/app-account.js, packages/sync-server/src/accounts/password.js, packages/sync-server/src/account-db.js | `[{"at": "packages/sync-server/src/app.ts:66", "has": "/account"}]` |  |  |  |  |  | GET /account/needs-bootstrap, POST /account/bootstrap, GET /account/login-methods, POST /account/login, POST /account/logout, POST /account/change-password, POST /account/server-prefs, GET /account/validate |
| API key routes | servizio o API |  | Sync server |  | Budget-scoped API keys. | packages/sync-server/src/app-api-keys.ts | `[{"at": "packages/sync-server/src/app.ts:67", "has": "/api-keys"}]` |  |  |  |  |  | POST /api-keys, GET /api-keys, DELETE /api-keys/:id |
| OpenID routes | servizio o API |  | Sync server |  | Activation of OpenID and the return of its login. | packages/sync-server/src/app-openid.ts, packages/sync-server/src/accounts/openid.ts | `[{"at": "packages/sync-server/src/app.ts:80", "has": "/openid"}]` |  |  |  |  |  | POST /openid/enable, POST /openid/disable, POST /openid/config, GET /openid/callback |
| Administration routes | servizio o API |  | Sync server |  | Users and access to budgets. | packages/sync-server/src/app-admin.js, packages/sync-server/src/services/user-service.ts | `[{"at": "packages/sync-server/src/app.ts:79", "has": "/admin"}]` |  |  |  |  |  | GET /admin/owner-created/, GET /admin/users/, POST /admin/users, PATCH /admin/users, DELETE /admin/users, GET /admin/access, POST /admin/access, DELETE /admin/access, GET /admin/access/users, POST /admin/access/transfer-ownership/ |
| Sync routes | servizio o API |  | Sync server |  | Exchange of changes, and storage of whole budget files. | packages/sync-server/src/app-sync.ts, packages/sync-server/src/app-sync, packages/sync-server/src/sync-simple.js | `[{"at": "packages/sync-server/src/app.ts:65", "has": "/sync"}]` |  |  |  |  |  | POST /sync/sync, POST /sync/user-get-key, POST /sync/user-create-key, POST /sync/reset-user-file, POST /sync/upload-user-file, GET /sync/download-user-file, POST /sync/update-user-filename, GET /sync/list-user-files, GET /sync/get-user-file-info, POST /sync/delete-user-file |
| Bank credential routes | servizio o API |  | Sync server |  | The credentials of the bank providers, for the whole server or for one budget. | packages/sync-server/src/app-secrets.js | `[{"at": "packages/sync-server/src/app.ts:73", "has": "/secret"}]` |  |  |  |  |  | POST /secret, DELETE /secret/:name, GET /secret/:name |
| GoCardless routes | servizio o API |  | Sync server |  | Banks, authorization, accounts and transactions through GoCardless. | packages/sync-server/src/app-gocardless | `[{"at": "packages/sync-server/src/app.ts:68", "has": "/gocardless"}]` |  |  |  |  |  | GET /gocardless/link, POST /gocardless/status, POST /gocardless/create-web-token, POST /gocardless/get-accounts, POST /gocardless/get-banks, POST /gocardless/remove-account, POST /gocardless/transactions |
| SimpleFIN routes | servizio o API |  | Sync server |  | Accounts and transactions through SimpleFIN. | packages/sync-server/src/app-simplefin | `[{"at": "packages/sync-server/src/app.ts:69", "has": "/simplefin"}]` |  |  |  |  |  | POST /simplefin/status, POST /simplefin/accounts, POST /simplefin/transactions |
| Pluggy routes | servizio o API |  | Sync server |  | Accounts and transactions through Pluggy. | packages/sync-server/src/app-pluggyai | `[{"at": "packages/sync-server/src/app.ts:70", "has": "/pluggyai"}]` |  |  |  |  |  | POST /pluggyai/status, POST /pluggyai/accounts, POST /pluggyai/transactions |
| Akahu routes | servizio o API |  | Sync server |  | Accounts and transactions through Akahu. | packages/sync-server/src/app-akahu | `[{"at": "packages/sync-server/src/app.ts:71", "has": "/akahu"}]` |  |  |  |  |  | POST /akahu/status, POST /akahu/accounts, POST /akahu/transactions |
| Enable Banking routes | servizio o API |  | Sync server |  | Banks, authorization, accounts and transactions through Enable Banking. | packages/sync-server/src/app-enablebanking | `[{"at": "packages/sync-server/src/app.ts:72", "has": "/enablebanking"}]` |  |  |  |  |  | GET /enablebanking/auth_callback, POST /enablebanking/status, POST /enablebanking/configure, POST /enablebanking/aspsps, POST /enablebanking/start-auth, POST /enablebanking/complete-auth, POST /enablebanking/poll-auth, POST /enablebanking/transactions |
| Plugin proxy | gateway |  | Sync server |  | When switched on, fetches the files of allowed plugin repositories for a signed-in client. | packages/sync-server/src/app-cors-proxy.js | `[{"at": "packages/sync-server/src/app.ts:76", "has": "/cors-proxy"}]` |  |  |  |  |  | ALL /cors-proxy |
| Service routes | servizio o API |  | Sync server |  | Mode, version, health, memory figures and the files of the web client. | packages/sync-server/src/app.ts, packages/sync-server/src/scripts/health-check.ts | `[{"at": "packages/sync-server/src/app.ts:127", "has": "/health"}]` |  |  |  |  |  | GET /mode, GET /info, GET /health, GET /metrics, GET /{*splat} |
| Server migrations | funzionalità |  | Sync server |  | Runs the pending migrations before the server starts. | packages/sync-server/migrations, packages/sync-server/src/migrations.ts, packages/sync-server/app.ts | `[{"at": "packages/sync-server/app.ts:3", "has": "runMigrations()"}]` |  |  |  |  |  |  |
| Server administration commands | funzionalità |  | Sync server |  | Password reset, OpenID on and off, migrations, health check and the actual-server binary. | packages/sync-server/src/scripts, packages/sync-server/bin | `[{"at": "packages/sync-server/package.json:87", "has": "disable-openid"}]` |  |  |  |  |  |  |
| Server files folder | filesystem |  | Sync server | Server host | server-files: the account database. | packages/sync-server/src/account-db.js::getAccountDb | `[{"at": "packages/sync-server/src/account-db.js:19", "has": "account.sqlite"}]` |  |  |  |  |  |  |
| User files folder | filesystem |  | Sync server | Server host | user-files: one blob per budget and one SQLite log per sync group. | packages/sync-server/src/util/paths.ts | `[{"at": "packages/sync-server/src/util/paths.ts:22", "has": ".blob"}]` |  |  |  |  |  |  |
| Account database | database |  | Actual | Server files folder | The SQLite database of the sync server. | packages/sync-server/src/db.js, packages/sync-server/migrations/1694360479680-create-account-db.js, packages/sync-server/migrations/1719409568000-multiuser.js | `[{"at": "packages/sync-server/src/account-db.js:19", "has": "account.sqlite"}]` |  |  |  |  |  |  |
| Login method | entità |  | Account database | Account database | Password or OpenID, with its hash or configuration. | store:account/auth, packages/sync-server/migrations/1718889148000-openid.js | `[{"at": "packages/sync-server/migrations/1694360479680-create-account-db.js:5", "has": "auth"}]` |  |  |  |  |  |  |
| Session | entità |  | Account database | Account database | A signed-in client. | store:account/sessions, packages/sync-server/migrations/1694360479680-create-account-db.js | `[{"at": "packages/sync-server/migrations/1694360479680-create-account-db.js:8", "has": "sessions"}]` |  |  |  |  |  |  |
| Pending OpenID login | entità |  | Account database | Account database | A login waiting for the provider. | store:account/pending_openid_requests, packages/sync-server/migrations/1718889148000-openid.js | `[{"at": "packages/sync-server/migrations/1718889148000-openid.js:17", "has": "pending_openid_requests"}]` |  |  |  |  |  |  |
| Server user | entità |  | Account database | Account database | A user of the server, with a role. | store:account/users, packages/sync-server/migrations/1719409568000-multiuser.js | `[{"at": "packages/sync-server/migrations/1719409568000-multiuser.js:11", "has": "users"}]` |  |  |  |  |  |  |
| Budget access | entità |  | Account database | Account database | A user's right to open a budget. | store:account/user_access, packages/sync-server/migrations/1719409568000-multiuser.js | `[{"at": "packages/sync-server/migrations/1719409568000-multiuser.js:19", "has": "user_access"}]` |  |  |  |  |  |  |
| Budget file record | entità |  | Account database | Account database | A budget stored on the server: name, group, owner and key. | store:account/files, packages/sync-server/src/app-sync/services/files-service.ts | `[{"at": "packages/sync-server/migrations/1694360479680-create-account-db.js:11", "has": "files"}]` |  |  |  |  |  |  |
| Bank credential | entità |  | Account database | Account database | A credential of a bank provider, for the server or for one budget. | store:account/secrets, packages/sync-server/src/services/secrets-service.js | `[{"at": "packages/sync-server/src/services/secrets-service.js:46", "has": "INTO secrets"}]` |  |  |  |  |  |  |
| Server preference | entità |  | Account database | Account database | A preference shared by every user of the server. | store:account/server_prefs, packages/sync-server/migrations/1763873568237-server-global-prefs.js | `[{"at": "packages/sync-server/migrations/1763873568237-server-global-prefs.js:7", "has": "server_prefs"}]` |  |  |  |  |  |  |
| API key | entità |  | Account database | Account database | The digest of a key and the budgets it opens. | store:account/api_keys, store:account/api_key_budgets, packages/sync-server/migrations/1793059200000-create-api-keys.ts | `[{"at": "packages/sync-server/migrations/1793059200000-create-api-keys.ts:5", "has": "api_keys"}]` |  |  |  |  |  |  |
| Group database | database |  | Actual | User files folder | One SQLite file per sync group, with its change messages. | packages/sync-server/src/sql/messages.sql, packages/sync-server/src/sync-simple.js | `[{"at": "packages/sync-server/src/sql/messages.sql:2", "has": "messages_binary"}]` |  |  |  |  |  |  |
| Synced message | entità |  | Group database | Group database | A change of a budget as the server keeps it, encrypted or not, and the Merkle trie of the group. | store:group/messages_binary, store:group/messages_merkles, packages/sync-server/src/sql/messages.sql | `[{"at": "packages/sync-server/src/sql/messages.sql:7", "has": "messages_merkles"}]` |  |  |  |  |  |  |
| API library | servizio o API |  | Actual | Computer with Node.js, Browser | The published library that runs the core inside a program, in Node or in a browser. | packages/api | `[{"at": "packages/api/index.ts:14", "has": "export async function init"}]` |  |  |  |  |  |  |
| Command line | applicazione |  | Actual | Computer with Node.js | The actual command: accounts, budgets, transactions, rules and more from a terminal. | packages/cli | `[{"at": "packages/cli/src/index.ts:22", "has": ".name('actual')"}]` |  |  |  |  |  |  |
| Data commands | funzionalità |  | Command line |  | The groups of commands over the entities of a budget. | packages/cli/src/commands, packages/cli/src/index.ts | `[{"at": "packages/cli/src/index.ts:60", "has": "registerAccountsCommand"}]` |  |  |  |  |  |  |
| Connection and cache | funzionalità |  | Command line |  | Sign-in, download or sync of the budget before a command, and push after it. | packages/cli/src/connection.ts, packages/cli/src/cache.ts, packages/cli/src/lock.ts, packages/cli/src/config.ts | `[{"at": "packages/cli/src/connection.ts:40", "has": "withConnection"}]` |  |  |  |  |  |  |
| Command line data folder | filesystem |  | Command line | Computer with Node.js | ~/.actual-cli/data: the budget, the state of the cache and the lock. | packages/cli/src/cache.ts::getMetaDir, packages/cli/src/lock.ts::lockfilePath | `[{"at": "packages/cli/src/cache.ts:9", "has": ".actual-cli"}]` |  |  |  |  |  |  |
| Component library | funzionalità |  | Actual |  | The React components, icons and themes of the interface. | packages/component-library | `[{"at": "packages/component-library/package.json:2", "has": "@actual-app/components"}]` |  |  |  |  |  |  |
| Component catalogue | applicazione |  | Component library | Browser | The Storybook of the components. | packages/component-library/.storybook | `[{"at": "packages/component-library/package.json:57", "has": "storybook dev -p 6006"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | Actual | Browser | The public Docusaurus site: home, download, documentation and blog. | packages/docs | `[{"at": "packages/docs/docusaurus.config.js:19", "has": "actualbudget.org"}]` |  |  |  |  |  |  |
| Site pages | schermata |  | Documentation site | Browser | Home and download. | packages/docs/src/pages | `[{"at": "packages/docs/docusaurus.config.js:117", "has": "/download"}]` |  |  |  |  |  |  |
| Documentation | schermata |  | Documentation site | Browser | The guides and the release notes. | packages/docs/docs, packages/docs/docs-sidebar.js | `[{"at": "packages/docs/docusaurus.config.js:52", "has": "routeBasePath: 'docs'"}]` |  |  |  |  |  |  |
| Blog | schermata |  | Documentation site | Browser | The posts and their RSS feed. | packages/docs/blog | `[{"at": "packages/docs/docusaurus.config.js:56", "has": "blog:"}]` |  |  |  |  |  |  |
| Release tooling | altro |  | Actual | Github Actions | The workflows, build scripts, lint rules and grammar plugin that check, build and release the project. | .github, bin, packages/ci-actions, packages/eslint-plugin-actual, packages/vite-plugin-peggy, lage.config.js, upcoming-release-notes | `[{"at": "bin/package-browser:39", "has": "lage"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | Release tooling |  | Scripts for versions, release notes, the news feed, migrations checks and bundle sizes. | packages/ci-actions, .github/actions, .github/scripts | `[{"at": "packages/ci-actions/package.json:2", "has": "@actual-app/ci-actions"}]` |  |  |  |  |  |  |

## 4. Flows

### Connection to a server

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Budget user, Connect to a server, Sign-in requests, Account routes, Login method, Browser storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Connect to a server | OK on the server address |

**Effects**

| node | what |
| --- | --- |
| Browser storage | the server address kept on the device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Connect to a server | address of the server | usa | packages/desktop-client/src/components/manager/ConfigServer.tsx:516 | onPress={onSubmit} |
| 2 | Connect to a server | Sign-in requests | server address | chiama | packages/desktop-client/src/components/ServerContext.tsx:165 | set-server-url |
| 3 | Sign-in requests | Account routes | question whether the server is set up | chiama | packages/loot-core/src/server/auth/app.ts:69 | /needs-bootstrap |
| 4 | Login method | Account routes | login methods | legge | packages/sync-server/src/account-db.js:28 | SELECT * FROM auth |
| 5 | Sign-in requests | Browser storage | server address | scrive | packages/loot-core/src/server/main.ts:117 | server-url |

### Server set-up

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Server administrator, Server set-up, Sign-in requests, Account routes, Login method |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Server set-up | OK on the new password |

**Effects**

| node | what |
| --- | --- |
| Login method | the server has a password |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server administrator | Server set-up | first password | usa | packages/desktop-client/src/components/manager/subscribe/Bootstrap.tsx:49 | onSetPassword |
| 2 | Server set-up | Sign-in requests | password | chiama | packages/desktop-client/src/components/manager/subscribe/Bootstrap.tsx:51 | subscribe-bootstrap |
| 3 | Sign-in requests | Account routes | password | chiama | packages/loot-core/src/server/auth/app.ts:113 | /bootstrap |
| 4 | Account routes | Login method | password hash | scrive | packages/sync-server/src/accounts/password.js:56 | INSERT INTO auth |

### Sign-in with a password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Budget user, Sign in, Sign-in requests, Account routes, Login method, Server user, Session, Browser storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | Sign in |

**Effects**

| node | what |
| --- | --- |
| Session | a session opened |
| Browser storage | the session kept on the device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Sign in | password | usa | packages/desktop-client/src/components/manager/subscribe/Login.tsx:74 | onSubmitPassword |
| 2 | Sign in | Sign-in requests | password | chiama | packages/desktop-client/src/components/manager/subscribe/Login.tsx:47 | subscribe-sign-in |
| 3 | Sign-in requests | Account routes | password and method | chiama | packages/loot-core/src/server/auth/app.ts:277 | /login |
| 4 | Login method | Account routes | password hash | legge | packages/sync-server/src/accounts/password.js:80 | SELECT extra_data FROM auth |
| 5 | Account routes | Server user | first user, where there is none | scrive | packages/sync-server/src/accounts/password.js:121 | INSERT INTO users |
| 6 | Account routes | Session | new session | scrive | packages/sync-server/src/accounts/password.js:148 | INSERT INTO sessions |
| 7 | Account routes | Sign-in requests | session identifier | trasferisce | packages/sync-server/src/app-account.js:134 | status: 'ok' |
| 8 | Sign-in requests | Browser storage | session identifier | scrive | packages/loot-core/src/server/auth/app.ts:296 | user-token |

### Sign-in with OpenID

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Budget user, Sign in, Sign-in requests, Account routes, Pending OpenID login, OpenID provider, OpenID routes, Server user, Session, Browser storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | Sign in with OpenID |

**Effects**

| node | what |
| --- | --- |
| Session | a session opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Sign in | wish to sign in | usa | packages/desktop-client/src/components/manager/subscribe/Login.tsx:189 | onSubmitOpenId |
| 2 | Sign in | Sign-in requests | return address | chiama | packages/desktop-client/src/components/manager/subscribe/Login.tsx:147 | subscribe-sign-in |
| 3 | Sign-in requests | Account routes | return address | chiama | packages/loot-core/src/server/auth/app.ts:277 | /login |
| 4 | Account routes | Pending OpenID login | state and verifier | scrive | packages/sync-server/src/accounts/openid.ts:170 | INSERT INTO pending_openid_requests |
| 5 | Sign in | OpenID provider | browser sent to the provider | chiama | packages/desktop-client/src/components/manager/subscribe/Login.tsx:159 | window.location.href = redirectUrl |
| 6 | OpenID provider | OpenID routes | authorization code | chiama | packages/sync-server/src/app-openid.ts:99 | /callback |
| 7 | Pending OpenID login | OpenID routes | verifier of the state | legge | packages/sync-server/src/accounts/openid.ts:217 | FROM pending_openid_requests |
| 8 | OpenID routes | OpenID provider | code for the user's profile | chiama | packages/sync-server/src/accounts/openid.ts:244 | client.userinfo |
| 9 | OpenID routes | Server user | new user, where allowed | scrive | packages/sync-server/src/accounts/openid.ts:277 | INSERT INTO users |
| 10 | OpenID routes | Session | new session | scrive | packages/sync-server/src/accounts/openid.ts:339 | INSERT INTO sessions |
| 11 | OpenID routes | Sign in | redirect with the session identifier | trasferisce | packages/sync-server/src/app-openid.ts:112 | res.redirect(url) |
| 12 | Sign in | Sign-in requests | session identifier | chiama | packages/desktop-client/src/components/manager/subscribe/OpenIdCallback.ts:22 | subscribe-set-token |
| 13 | Sign-in requests | Browser storage | session identifier | scrive | packages/loot-core/src/server/auth/app.ts:323 | user-token |

### Return of the OpenID login to the desktop

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Sign in, Application window, OpenID return listener, Browser, OpenID routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | Sign in with OpenID on the desktop app |

**Effects**

| node | what |
| --- | --- |
| Application window | the window is on the return page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application window | OpenID return listener | request for a return address | attiva | packages/desktop-electron/index.ts:743 | start-oauth-server |
| 2 | Sign in | Application window | address to open in the browser | chiama | packages/desktop-client/src/components/manager/subscribe/Login.tsx:157 | openURLInBrowser |
| 3 | Application window | Browser | address of the provider | attiva | packages/desktop-electron/index.ts:857 | open-external-url |
| 4 | OpenID routes | OpenID return listener | redirect with the session identifier | trasferisce | packages/sync-server/src/accounts/openid.ts:345 | /openid-cb |
| 5 | OpenID return listener | Application window | page with the session identifier | attiva | packages/desktop-electron/index.ts:134 | app://actual/openid-cb |

### Return of the OpenID login to a phone

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Sign in, Android app, iOS app, OpenID routes, Web client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Android app | opening of an actualbudget:// address |
| evento del sistema operativo | iOS app | opening of an actualbudget:// address |

**Effects**

| node | what |
| --- | --- |
| Sign in | the app is on the return page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | OpenID routes | Android app | address of the app with the session identifier | trasferisce | packages/mobile-client/android/app/src/main/AndroidManifest.xml:30 | actualbudget |
| 2 | OpenID routes | iOS app | address of the app with the session identifier | trasferisce | packages/mobile-client/ios/App/App/Info.plist:30 | actualbudget |
| 3 | Android app | Web client | opened address | attiva | packages/desktop-client/src/hooks/useMobileOpenIdCallback.ts:24 | appUrlOpen |
| 4 | iOS app | Web client | opened address | attiva | packages/desktop-client/src/hooks/useMobileOpenIdCallback.ts:24 | appUrlOpen |
| 5 | Web client | Sign in | page with the session identifier | attiva | packages/desktop-client/src/hooks/useMobileOpenIdCallback.ts:27 | navigate(pathname |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Budget user, Web client, Sign-in requests, Account routes, Session, Browser storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web client | Sign out in the user menu |

**Effects**

| node | what |
| --- | --- |
| Session | the session deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Web client | wish to sign out | usa | packages/desktop-client/src/components/LoggedInUser.tsx:105 | signOut() |
| 2 | Web client | Sign-in requests | end of the session | chiama | packages/desktop-client/src/users/usersSlice.ts:48 | subscribe-sign-out |
| 3 | Sign-in requests | Account routes | session identifier | chiama | packages/loot-core/src/server/auth/app.ts:305 | /logout |
| 4 | Account routes | Session | session to delete | scrive | packages/sync-server/src/app-account.js:143 | DELETE FROM sessions |
| 5 | Sign-in requests | Browser storage | session and keys removed | scrive | packages/loot-core/src/server/auth/app.ts:313 | multiRemove |

### Server password change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Server administrator, Change password, Sign-in requests, Account routes, Login method, Session, API key |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Change password | Change password |

**Effects**

| node | what |
| --- | --- |
| Login method | the new password |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server administrator | Change password | old and new password | usa | packages/desktop-client/src/components/manager/subscribe/ChangePassword.tsx:17 | ChangePassword |
| 2 | Change password | Sign-in requests | old and new password | chiama | packages/desktop-client/src/components/manager/subscribe/ChangePassword.tsx:48 | subscribe-change-password |
| 3 | Sign-in requests | Account routes | old and new password | chiama | packages/loot-core/src/server/auth/app.ts:232 | /change-password |
| 4 | Account routes | Login method | new hash | scrive | packages/sync-server/src/accounts/password.js:185 | UPDATE auth SET extra_data |
| 5 | Account routes | Session | password sessions to end | scrive | packages/sync-server/src/accounts/password.js:191 | DELETE FROM sessions |
| 6 | Account routes | API key | keys to revoke | scrive | packages/sync-server/src/accounts/password.js:193 | DELETE FROM api_keys |

### OpenID activation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Server administrator, Authentication method, Sign-in requests, OpenID routes, OpenID provider, Login method, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authentication method | Start using OpenID |

**Effects**

| node | what |
| --- | --- |
| Login method | OpenID is the active method |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server administrator | Authentication method | configuration of the provider | usa | packages/desktop-client/src/components/settings/AuthSettings.tsx:33 | Authentication method |
| 2 | Authentication method | Sign-in requests | configuration of the provider | chiama | packages/desktop-client/src/components/modals/OpenIDEnableModal.tsx:39 | enable-openid |
| 3 | Sign-in requests | OpenID routes | configuration of the provider | chiama | packages/loot-core/src/server/auth/app.ts:339 | /openid/enable |
| 4 | OpenID routes | OpenID provider | discovery of its endpoints | chiama | packages/sync-server/src/accounts/openid.ts:85 | Issuer.discover |
| 5 | OpenID routes | Login method | OpenID configuration | scrive | packages/sync-server/src/accounts/openid.ts:69 | INSERT INTO auth |
| 6 | OpenID routes | Session | sessions to end | scrive | packages/sync-server/src/account-db.js:168 | DELETE FROM sessions |

### Return to password login

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Authentication method, Sign-in requests, OpenID routes, Login method, Server user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authentication method | Disable OpenID |

**Effects**

| node | what |
| --- | --- |
| Login method | only the password remains |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Authentication method | Sign-in requests | server password | chiama | packages/desktop-client/src/components/modals/PasswordEnableModal.tsx:62 | enable-password |
| 2 | Sign-in requests | OpenID routes | server password | chiama | packages/loot-core/src/server/auth/app.ts:400 | /openid/disable |
| 3 | OpenID routes | Login method | OpenID method to remove | scrive | packages/sync-server/src/account-db.js:217 | DELETE FROM auth |
| 4 | OpenID routes | Server user | named users to remove | scrive | packages/sync-server/src/account-db.js:216 | DELETE FROM users |

### User creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Server administrator, User Directory, User administration requests, Administration routes, Server user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User Directory | Add user |

**Effects**

| node | what |
| --- | --- |
| Server user | the user exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server administrator | User Directory | name and role of a user | usa | packages/desktop-client/src/components/modals/EditUser.tsx:196 | user-add |
| 2 | User Directory | User administration requests | new or changed user | chiama | packages/desktop-client/src/components/modals/EditUser.tsx:75 | send(method, user) |
| 3 | User administration requests | Administration routes | new user | chiama | packages/loot-core/src/server/admin/app.ts:96 | /admin/users/ |
| 4 | Administration routes | Server user | user | scrive | packages/sync-server/src/services/user-service.ts:64 | INSERT INTO users |

### User removal

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | User Directory, User administration requests, Administration routes, Server user, Budget file record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User Directory | Delete users |

**Effects**

| node | what |
| --- | --- |
| Server user | the users are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User Directory | User administration requests | users to remove | chiama | packages/desktop-client/src/components/admin/UserDirectory/UserDirectory.tsx:146 | user-delete-all |
| 2 | User administration requests | Administration routes | users to remove | chiama | packages/loot-core/src/server/admin/app.ts:69 | /admin/users |
| 3 | Administration routes | Budget file record | files passed to the owner | scrive | packages/sync-server/src/app-admin.js:169 | transferAllFilesFromUser |
| 4 | Administration routes | Server user | users removed | scrive | packages/sync-server/src/app-admin.js:170 | deleteUser |

### Budget sharing

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | User Access, User administration requests, Administration routes, Budget access |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User Access | tick of a user |

**Effects**

| node | what |
| --- | --- |
| Budget access | the user may open the budget |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User Access | User administration requests | user and budget | chiama | packages/desktop-client/src/components/admin/UserAccess/UserAccessRow.tsx:38 | access-add |
| 2 | User administration requests | Administration routes | user and budget | chiama | packages/loot-core/src/server/admin/app.ts:136 | /admin/access/ |
| 3 | Administration routes | Budget access | right to open the budget | scrive | packages/sync-server/src/app-admin.js:275 | addUserAccess |

### Ownership transfer

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | User Access, User administration requests, Administration routes, Budget file record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User Access | Transfer ownership |

**Effects**

| node | what |
| --- | --- |
| Budget file record | the budget has a new owner |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User Access | User administration requests | new owner | chiama | packages/desktop-client/src/components/modals/TransferOwnership.tsx:85 | transfer-ownership |
| 2 | User administration requests | Administration routes | new owner | chiama | packages/loot-core/src/server/admin/app.ts:219 | transfer-ownership |
| 3 | Administration routes | Budget file record | owner | scrive | packages/sync-server/src/app-admin.js:411 | updateFileOwner |

### API key creation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Budget user, API keys, Sign-in requests, API key routes, API key |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API keys | Create API key |

**Effects**

| node | what |
| --- | --- |
| API key | the key works for its budgets |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | API keys | name of the key | usa | packages/desktop-client/src/components/modals/ApiKeyModal.tsx:35 | name.trim() |
| 2 | API keys | Sign-in requests | name and budget | chiama | packages/desktop-client/src/components/modals/ApiKeyModal.tsx:33 | api-keys-create |
| 3 | Sign-in requests | API key routes | name and budgets | chiama | packages/loot-core/src/server/auth/api-keys.ts:44 | 'POST' |
| 4 | API key routes | API key | digest and budgets | scrive | packages/sync-server/src/app-api-keys.ts:54 | INSERT INTO api_keys |
| 5 | API key routes | API keys | the key, shown once | trasferisce | packages/sync-server/src/app-api-keys.ts:68 | createdAt, key |

### Budget creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Budget user, Files, Budget file requests, Budget folder, Budget metadata, Sync routes, User files folder, Budget file record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Files | Start fresh |

**Effects**

| node | what |
| --- | --- |
| Budget folder | a new budget |
| Budget file record | the budget on the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Files | wish for a new budget | usa | packages/desktop-client/src/components/manager/WelcomeScreen.tsx:122 | createBudget({}) |
| 2 | Files | Budget file requests | new budget | chiama | packages/desktop-client/src/budgetfiles/budgetfilesSlice.ts:161 | create-budget |
| 3 | Budget file requests | Budget folder | copy of the default database | scrive | packages/loot-core/src/server/budgetfiles/app.ts:524 | bundledDatabasePath |
| 4 | Budget file requests | Budget metadata | name and identifier | scrive | packages/loot-core/src/server/budgetfiles/app.ts:528 | metadata.json |
| 5 | Budget file requests | Sync routes | zipped budget, when a server is set | trasferisce | packages/loot-core/src/server/cloud-storage.ts:343 | /upload-user-file |
| 6 | Sync routes | User files folder | budget file | scrive | packages/sync-server/src/app-sync.ts:396 | atomicWriteFile |
| 7 | Sync routes | Budget file record | record of the file | scrive | packages/sync-server/src/app-sync.ts:407 | filesService.set |

### Budget opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Budget user, Files, Web client, Budget file requests, Budget metadata, Budget database, Query requests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Files | click on a budget |
| avvio di un processo | Web client | the last budget at start |

**Effects**

| node | what |
| --- | --- |
| Budget database | the budget is open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web client | Budget file requests | last budget, at start | chiama | packages/desktop-client/src/components/App.tsx:105 | get-last-opened-backup |
| 2 | Budget user | Files | choice of a budget | usa | packages/desktop-client/src/components/manager/BudgetFileSelection.tsx:606 | loadBudget({ id: file.id }) |
| 3 | Files | Budget file requests | identifier of the budget | chiama | packages/desktop-client/src/budgetfiles/budgetfilesSlice.ts:62 | load-budget |
| 4 | Budget metadata | Budget file requests | metadata | legge | packages/loot-core/src/server/prefs.ts:33 | JSON.parse |
| 5 | Budget file requests | Budget database | database to open and migrate | usa | packages/loot-core/src/server/budgetfiles/app.ts:656 | db.openDatabase |
| 6 | Budget file requests | Query requests | cells to load | attiva | packages/loot-core/src/server/budgetfiles/app.ts:744 | sheet.loadSpreadsheet |

### Budget download

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Files, Budget file requests, Sync routes, Budget file record, User files folder, Budget folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Files | click on a remote budget |

**Effects**

| node | what |
| --- | --- |
| Budget folder | the budget on this device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Files | Budget file requests | cloud file | chiama | packages/desktop-client/src/budgetfiles/budgetfilesSlice.ts:321 | download-budget |
| 2 | Budget file requests | Sync routes | file wanted | chiama | packages/loot-core/src/server/cloud-storage.ts:457 | /download-user-file |
| 3 | Budget file record | Sync routes | record and right to it | legge | packages/sync-server/src/app-sync.ts:460 | verifyFileExists |
| 4 | User files folder | Sync routes | budget file | legge | packages/sync-server/src/app-sync.ts:487 | res.sendFile |
| 5 | Budget file requests | Budget folder | database and metadata | scrive | packages/loot-core/src/server/cloud-storage.ts:292 | db.sqlite |

### Budget deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Files, Budget file requests, Sync routes, Budget file record, Bank credential, Budget folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Files | Delete file |

**Effects**

| node | what |
| --- | --- |
| Budget file record | the budget is deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Files | Budget file requests | budget to delete | chiama | packages/desktop-client/src/budgetfiles/budgetfilesSlice.ts:135 | delete-budget |
| 2 | Budget file requests | Sync routes | file to delete | chiama | packages/loot-core/src/server/cloud-storage.ts:416 | /delete-user-file |
| 3 | Sync routes | Budget file record | deleted mark | scrive | packages/sync-server/src/app-sync.ts:609 | deleted: true |
| 4 | Sync routes | Bank credential | credentials of the budget removed | scrive | packages/sync-server/src/app-sync.ts:611 | reset(name, file.id) |
| 5 | Budget file requests | Budget folder | folder removed | scrive | packages/loot-core/src/server/budgetfiles/app.ts:395 | removeDirRecursively |

### Budget duplication

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Files, Budget file requests, Budget folder, Sync routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Files | Duplicate |

**Effects**

| node | what |
| --- | --- |
| Budget folder | a second budget |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Files | Budget file requests | budget and new name | chiama | packages/desktop-client/src/budgetfiles/budgetfilesSlice.ts:216 | duplicate-budget |
| 2 | Budget file requests | Budget folder | copy of the budget | scrive | packages/loot-core/src/server/budgetfiles/app.ts:448 | fs.copyFile |
| 3 | Budget file requests | Sync routes | copy, when asked | trasferisce | packages/loot-core/src/server/budgetfiles/app.ts:472 | cloudStorage.upload |

### Import of a budget

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Budget user, Import budget, Budget file requests, Budget importers, Automation requests, Budget folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Import budget | Select a file |

**Effects**

| node | what |
| --- | --- |
| Budget folder | the imported budget |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Import budget | exported file | usa | packages/desktop-client/src/components/modals/manager/ImportYNAB4Modal.tsx:43 | importBudget |
| 2 | Import budget | Budget file requests | file and its type | chiama | packages/desktop-client/src/budgetfiles/budgetfilesSlice.ts:247 | import-budget |
| 3 | Budget file requests | Budget importers | contents of the file | chiama | packages/loot-core/src/server/budgetfiles/app.ts:589 | handleBudgetImport |
| 4 | Budget importers | Automation requests | new budget to fill (YNAB) | chiama | packages/loot-core/src/server/importers/index.ts:45 | api/start-import |
| 5 | Automation requests | Budget file requests | new budget | chiama | packages/loot-core/src/server/api.ts:424 | create-budget |
| 6 | Budget folder | Budget importers | database (Actual export) | legge | packages/loot-core/src/server/importers/actual.ts:30 | db.sqlite |

### Export of a budget

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Budget user, Export, Budget file requests, Budget folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Export | Export data |

**Effects**

| node | what |
| --- | --- |
| Export | a zip saved by the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Export | wish for an export | usa | packages/desktop-client/src/components/settings/Export.tsx:22 | onExport |
| 2 | Export | Budget file requests | request of the zip | chiama | packages/desktop-client/src/components/settings/Export.tsx:27 | export-budget |
| 3 | Budget folder | Budget file requests | database and metadata | legge | packages/loot-core/src/server/budgetfiles/app.ts:604 | exportBuffer |
| 4 | Budget file requests | Export | zip of the budget | trasferisce | packages/loot-core/src/server/budgetfiles/app.ts:606 | exported?.data |

### Transaction entry

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Budget user, Accounts, Transaction requests, Transaction, Sync engine, Change message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Accounts | Add new |

**Effects**

| node | what |
| --- | --- |
| Transaction | the transaction saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Accounts | new or changed transaction | usa | packages/desktop-client/src/components/FinancesApp.tsx:531 | /accounts/:id |
| 2 | Accounts | Transaction requests | added, changed and deleted transactions | chiama | packages/desktop-client/src/components/transactions/TransactionList.tsx:64 | transactions-batch-update |
| 3 | Transaction requests | Transaction | transaction | scrive | packages/loot-core/src/server/transactions/index.ts:95 | db.insertTransaction |
| 4 | Transaction requests | Sync engine | changes as messages | chiama | packages/loot-core/src/server/db/index.ts:259 | sendMessages |
| 5 | Sync engine | Change message | messages | scrive | packages/loot-core/src/server/sync/index.ts:524 | INSERT INTO messages_crdt |

### Transaction entry on a phone

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Budget user, Transaction entry, Transaction requests, Transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Transaction entry | Add transaction |

**Effects**

| node | what |
| --- | --- |
| Transaction | the transaction saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Transaction entry | new transaction | usa | packages/desktop-client/src/components/mobile/transactions/AddTransactionButton.tsx:16 | /transactions/new |
| 2 | Transaction entry | Transaction requests | changes | chiama | packages/desktop-client/src/components/mobile/transactions/TransactionEdit.tsx:1914 | transactions-batch-update |
| 3 | Transaction requests | Transaction | transaction | scrive | packages/loot-core/src/server/transactions/index.ts:95 | db.insertTransaction |

### Nearby payee

| field | value |
| --- | --- |
| area | funzioni principali |
| types | hardware, funzionale |
| nodes | Transaction entry, Location sensor, Rule, payee, tag and note requests, Payee location |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Transaction entry | save of the place |

**Effects**

| node | what |
| --- | --- |
| Payee location | the place remembered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Location sensor | Transaction entry | position of the device | legge | packages/desktop-client/src/payees/location-adapters.ts:50 | getCurrentPosition |
| 2 | Transaction entry | Rule, payee, tag and note requests | payee and position | chiama | packages/desktop-client/src/payees/location-adapters.ts:71 | payee-location-create |
| 3 | Rule, payee, tag and note requests | Payee location | place of the payee | scrive | packages/loot-core/src/server/payees/app.ts:171 | payee_locations |

### Transaction file import

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Budget user, Import transactions, Transaction requests, Account requests, Rule, Transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Import transactions | Import |

**Effects**

| node | what |
| --- | --- |
| Transaction | the transactions of the file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Import transactions | bank file | usa | packages/desktop-client/src/components/modals/ImportTransactionsModal/ImportTransactionsModal.tsx:387 | getFileType(filename) |
| 2 | Import transactions | Transaction requests | file to parse | chiama | packages/desktop-client/src/components/modals/ImportTransactionsModal/ImportTransactionsModal.tsx:392 | transactions-parse-file |
| 3 | Import transactions | Account requests | parsed transactions | chiama | packages/desktop-client/src/accounts/mutations.ts:300 | transactions-import |
| 4 | Account requests | Rule | rules to apply | usa | packages/loot-core/src/server/accounts/sync.ts:1059 | runRules |
| 5 | Account requests | Transaction | new and matched transactions | scrive | packages/loot-core/src/server/accounts/sync.ts:1101 | db.insertTransaction |

### Budget amount

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Budget user, Budget, Budget requests, Budgeted amount, Query requests, Live views |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Budget | amount typed in a cell |

**Effects**

| node | what |
| --- | --- |
| Budgeted amount | the amount saved |
| Live views | the totals recomputed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Budget | amount of a category | usa | packages/desktop-client/src/components/budget/index.tsx:171 | applyBudgetAction.mutate |
| 2 | Budget | Budget requests | month, category and amount | chiama | packages/desktop-client/src/budget/mutations.ts:782 | budget/budget-amount |
| 3 | Budget requests | Budgeted amount | amount | scrive | packages/loot-core/src/server/budget/actions.ts:151 | db.insert(table |
| 4 | Query requests | Live views | changed cells | trasferisce | packages/loot-core/src/server/budgetfiles/app.ts:621 | cells-changed |

### Budget templates

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Budget, Budget requests, Note, Budgeted amount |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Budget | Apply budget template |

**Effects**

| node | what |
| --- | --- |
| Budgeted amount | the month filled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget | Budget requests | month to fill | chiama | packages/desktop-client/src/budget/mutations.ts:806 | budget/apply-goal-template |
| 2 | Budget requests | Budgeted amount | amounts from the templates | scrive | packages/loot-core/src/server/budget/goal-template.ts:210 | setBudget({ |
| 3 | Note | Budget requests | templates written in the notes | legge | packages/loot-core/src/server/budget/statements.ts:34 | getCategoriesWithTemplateNotes |

### Category creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Budget, Budget requests, Category |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Budget | Add category |

**Effects**

| node | what |
| --- | --- |
| Category | the category exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget | Budget requests | new category | chiama | packages/desktop-client/src/budget/mutations.ts:157 | category-create |
| 2 | Budget requests | Category | category | scrive | packages/loot-core/src/server/budget/app.ts:149 | createCategory |

### Account creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Accounts, Account requests, Account, Payee, Transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Accounts | Create a local account |

**Effects**

| node | what |
| --- | --- |
| Account | the account exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Accounts | Account requests | name and starting balance | chiama | packages/desktop-client/src/accounts/mutations.ts:72 | account-create |
| 2 | Account requests | Account | account | scrive | packages/loot-core/src/server/accounts/app.ts:568 | db.insertAccount |
| 3 | Account requests | Payee | transfer payee of the account | scrive | packages/loot-core/src/server/accounts/app.ts:574 | db.insertPayee |
| 4 | Account requests | Transaction | starting balance | scrive | packages/loot-core/src/server/accounts/app.ts:582 | db.insertTransaction |

### Account reconciliation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Accounts, Transaction requests, Transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Accounts | Lock transactions |

**Effects**

| node | what |
| --- | --- |
| Transaction | the transactions are reconciled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Accounts | Transaction requests | transactions to lock | chiama | packages/desktop-client/src/accounts/reconciliation.ts:44 | transactions-batch-update |
| 2 | Transaction requests | Transaction | reconciled mark | scrive | packages/loot-core/src/server/transactions/index.ts:124 | db.updateTransaction |

### Schedule creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Budget user, Schedules, Schedule requests, Schedule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Schedules | Add |

**Effects**

| node | what |
| --- | --- |
| Schedule | the schedule exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Schedules | payee, amount and date | usa | packages/desktop-client/src/components/schedules/ScheduleEditForm.tsx:130 | Schedule Name |
| 2 | Schedules | Schedule requests | schedule | chiama | packages/desktop-client/src/components/schedules/ScheduleEditModal.tsx:125 | schedule/create |
| 3 | Schedule requests | Schedule | schedule and its rule | scrive | packages/loot-core/src/server/schedules/app.ts:852 | createSchedule |

### Posting of due schedules

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Sync engine, Schedule posting, Schedule, Account requests, Transaction, Live views, Budget metadata |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Schedule posting | the first sync of the day ends |

**Effects**

| node | what |
| --- | --- |
| Transaction | due transactions posted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sync engine | Schedule posting | end of a sync | attiva | packages/loot-core/src/server/schedules/app.ts:894 | app.events.on('sync' |
| 2 | Schedule posting | Schedule | next date | scrive | packages/loot-core/src/server/schedules/app.ts:791 | setNextDate |
| 3 | Schedule posting | Account requests | transaction that is due | chiama | packages/loot-core/src/server/schedules/app.ts:619 | addTransactions |
| 4 | Account requests | Transaction | posted transaction | scrive | packages/loot-core/src/server/accounts/sync.ts:1092 | batchUpdateTransactions |
| 5 | Schedule posting | Live views | tables that changed | trasferisce | packages/loot-core/src/server/schedules/app.ts:825 | sync-event |
| 6 | Schedule posting | Budget metadata | day of the last run | scrive | packages/loot-core/src/server/schedules/app.ts:886 | lastScheduleRun |

### Rule saving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Budget user, Rules, Rule, payee, tag and note requests, Rule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Rules | Save |

**Effects**

| node | what |
| --- | --- |
| Rule | the rule applies to new transactions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Rules | conditions and actions | usa | packages/desktop-client/src/components/rules/RuleEditor.tsx:1660 | onSave |
| 2 | Rules | Rule, payee, tag and note requests | rule | chiama | packages/desktop-client/src/components/rules/RuleEditor.tsx:1357 | send(method, rule) |
| 3 | Rule, payee, tag and note requests | Rule | rule | scrive | packages/loot-core/src/server/transactions/transaction-rules.ts:228 | insertWithUUID('rules' |

### Payee merge

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Payees, Rule, payee, tag and note requests, Payee |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Payees | Merge |

**Effects**

| node | what |
| --- | --- |
| Payee | one payee remains |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Payees | Rule, payee, tag and note requests | payees to merge | chiama | packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:124 | payees-merge |
| 2 | Rule, payee, tag and note requests | Payee | merged payee | scrive | packages/loot-core/src/server/payees/app.ts:92 | mergePayees |

### Tag renaming

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Tags, Rule, payee, tag and note requests, Tag, Transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tags | rename of a tag |

**Effects**

| node | what |
| --- | --- |
| Tag | the tag renamed |
| Transaction | its transactions follow |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tags | Rule, payee, tag and note requests | new name | chiama | packages/desktop-client/src/tags/mutations.ts:100 | tags-rename |
| 2 | Rule, payee, tag and note requests | Tag | new name | scrive | packages/loot-core/src/server/tags/app.ts:139 | db.updateTag |
| 3 | Rule, payee, tag and note requests | Transaction | notes with the new name | scrive | packages/loot-core/src/server/tags/app.ts:144 | db.updateTransaction |

### Note writing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Budget, Rule, payee, tag and note requests, Note |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Budget | save of a note |

**Effects**

| node | what |
| --- | --- |
| Note | the note saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget | Rule, payee, tag and note requests | note | chiama | packages/desktop-client/src/components/mobile/budget/BudgetPage.tsx:332 | notes-save |
| 2 | Rule, payee, tag and note requests | Note | note | scrive | packages/loot-core/src/server/notes/app.ts:19 | db.update('notes' |

### Net worth report

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Budget user, Net Worth, Query requests, Transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Net Worth | opening of the report |

**Effects**

| node | what |
| --- | --- |
| Net Worth | the graph |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Net Worth | period and filters | usa | packages/desktop-client/src/components/reports/ReportRouter.tsx:46 | /net-worth |
| 2 | Net Worth | Query requests | balances by month | chiama | packages/desktop-client/src/components/reports/spreadsheets/net-worth-spreadsheet.ts:124 | aqlQuery( |
| 3 | Transaction | Query requests | transactions | legge | packages/loot-core/src/server/main.ts:75 | aqlQuery(query) |

### Custom report saving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Custom Report editor, Report requests, Custom report |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Custom Report editor | Save new report |

**Effects**

| node | what |
| --- | --- |
| Custom report | the report saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Custom Report editor | Report requests | report | chiama | packages/desktop-client/src/reports/mutations.ts:128 | report/create |
| 2 | Report requests | Custom report | name and settings | scrive | packages/loot-core/src/server/reports/app.ts:170 | custom_reports |

### Dashboard editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Dashboard, Report requests, Dashboard page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dashboard | Add new widget |

**Effects**

| node | what |
| --- | --- |
| Dashboard page | the widget on the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dashboard | Report requests | new widget | chiama | packages/desktop-client/src/reports/mutations.ts:337 | dashboard-add-widget |
| 2 | Report requests | Dashboard page | widget | scrive | packages/loot-core/src/server/dashboard/app.ts:305 | insertWithSchema('dashboard' |

### Forecast of balances

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Balance Forecast, Report requests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Balance Forecast | opening of the report |

**Effects**

| node | what |
| --- | --- |
| Balance Forecast | the forecast |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Balance Forecast | Report requests | period and accounts | chiama | packages/desktop-client/src/hooks/useBalanceForecast.ts:58 | forecast/generate |
| 2 | Report requests | Balance Forecast | future balances | trasferisce | packages/loot-core/src/server/forecast/app.ts:58 | generateForecast |

### Undo

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Live views, Sync engine, Budget database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Live views | Ctrl+Z |

**Effects**

| node | what |
| --- | --- |
| Budget database | the last change undone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Live views | Sync engine | wish to undo | chiama | packages/desktop-client/src/undo/index.ts:16 | send('undo' |
| 2 | Sync engine | Budget database | opposite changes | scrive | packages/loot-core/src/server/undo.ts:157 | applyUndoAction |
| 3 | Sync engine | Live views | what was undone | trasferisce | packages/loot-core/src/server/undo.ts:123 | undo-event |

### Bank provider credentials

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Server administrator, Bank Sync, Account requests, Bank credential routes, Bank credential |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bank Sync | Set up a provider |

**Effects**

| node | what |
| --- | --- |
| Bank credential | the provider is configured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server administrator | Bank Sync | credentials of a provider | usa | packages/desktop-client/src/components/modals/GoCardlessInitialiseModal.tsx:53 | secret-set |
| 2 | Bank Sync | Account requests | credentials | chiama | packages/desktop-client/src/components/modals/GoCardlessInitialiseModal.tsx:65 | secret-set |
| 3 | Account requests | Bank credential routes | credentials | chiama | packages/loot-core/src/server/accounts/app.ts:759 | /secret |
| 4 | Bank credential routes | Bank credential | credentials | scrive | packages/sync-server/src/app-secrets.js:78 | secretsService.set |

### Enable Banking set-up

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Bank Sync, Account requests, Enable Banking routes, Enable Banking, Bank credential |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bank Sync | Set up Enable Banking |

**Effects**

| node | what |
| --- | --- |
| Bank credential | Enable Banking is configured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bank Sync | Account requests | application and key | chiama | packages/desktop-client/src/components/modals/EnableBankingInitialiseModal.tsx:80 | enablebanking-configure |
| 2 | Account requests | Enable Banking routes | application and key | chiama | packages/loot-core/src/server/accounts/app.ts:1226 | /configure |
| 3 | Enable Banking routes | Enable Banking | check of the application | chiama | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:284 | validateCredentials |
| 4 | Enable Banking routes | Bank credential | application and key | scrive | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:307 | enablebanking_applicationId |

### Bank link with GoCardless

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Budget user, Link bank account, Account requests, GoCardless routes, GoCardless Bank Account Data, Account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Link bank account | Link bank in browser |

**Effects**

| node | what |
| --- | --- |
| Account | accounts linked to the bank |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Link bank account | country and bank | usa | packages/desktop-client/src/gocardless.ts:25 | onMoveExternal |
| 2 | Link bank account | Account requests | bank | chiama | packages/desktop-client/src/gocardless.ts:26 | gocardless-create-web-token |
| 3 | Account requests | GoCardless routes | bank | chiama | packages/loot-core/src/server/accounts/app.ts:1272 | /create-web-token |
| 4 | GoCardless routes | GoCardless Bank Account Data | requisition with the return address | chiama | packages/sync-server/src/app-gocardless/app-gocardless.ts:138 | createRequisition |
| 5 | Link bank account | GoCardless Bank Account Data | browser sent to the bank | attiva | packages/desktop-client/src/gocardless.ts:36 | openURLInBrowser |
| 6 | GoCardless Bank Account Data | GoCardless routes | return of the browser | chiama | packages/sync-server/src/app-gocardless/app-gocardless.ts:87 | /link |
| 7 | Account requests | GoCardless routes | polling for the accounts | chiama | packages/loot-core/src/server/accounts/app.ts:831 | /get-accounts |
| 8 | Link bank account | Account requests | accounts to link | chiama | packages/desktop-client/src/accounts/mutations.ts:402 | gocardless-accounts-link |
| 9 | Account requests | Account | linked account | scrive | packages/loot-core/src/server/accounts/app.ts:205 | insertWithUUID('accounts' |

### Bank link with Enable Banking

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Link bank account, Account requests, Enable Banking routes, Enable Banking, Bank authorization return, Account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Link bank account | Link bank in browser |

**Effects**

| node | what |
| --- | --- |
| Account | accounts linked to the bank |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Link bank account | Account requests | bank and return address | chiama | packages/desktop-client/src/enablebanking.ts:36 | enablebanking-start-auth |
| 2 | Account requests | Enable Banking routes | bank and return address | chiama | packages/loot-core/src/server/accounts/app.ts:1124 | /start-auth |
| 3 | Enable Banking routes | Enable Banking | authorization request | chiama | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:361 | startAuth |
| 4 | Enable Banking | Enable Banking routes | authorization code, where the client is served by the server | chiama | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:129 | /auth_callback |
| 5 | Enable Banking | Bank authorization return | authorization code, where the client is served elsewhere | trasferisce | packages/desktop-client/src/enablebanking.ts:35 | /enablebanking/auth_callback |
| 6 | Bank authorization return | Account requests | authorization code | chiama | packages/desktop-client/src/components/EnableBankingCallback.tsx:56 | enablebanking-complete-auth |
| 7 | Account requests | Enable Banking routes | authorization code | chiama | packages/loot-core/src/server/accounts/app.ts:1160 | /complete-auth |
| 8 | Enable Banking routes | Enable Banking | code for a session and its accounts | chiama | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:405 | createSession |
| 9 | Link bank account | Account requests | polling for the accounts | chiama | packages/desktop-client/src/enablebanking.ts:79 | enablebanking-poll-auth |
| 10 | Account requests | Account | linked account | scrive | packages/loot-core/src/server/accounts/app.ts:518 | insertWithUUID('accounts' |

### Bank link with SimpleFIN

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Link bank account, Account requests, SimpleFIN routes, SimpleFIN Bridge, Bank credential, Account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Link bank account | Link with SimpleFIN |

**Effects**

| node | what |
| --- | --- |
| Account | accounts linked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Link bank account | Account requests | wish for the accounts | chiama | packages/desktop-client/src/components/banksync/useBuiltInBankSyncProviders.ts:425 | simplefin-accounts |
| 2 | Account requests | SimpleFIN routes | wish for the accounts | chiama | packages/loot-core/src/server/accounts/app.ts:980 | /accounts |
| 3 | SimpleFIN routes | SimpleFIN Bridge | claim of the access key | chiama | packages/sync-server/src/app-simplefin/app-simplefin.js:421 | fetch(claimUrl |
| 4 | SimpleFIN routes | Bank credential | access key | scrive | packages/sync-server/src/app-simplefin/app-simplefin.js:129 | simplefin_accessKey |
| 5 | Link bank account | Account requests | accounts to link | chiama | packages/desktop-client/src/accounts/mutations.ts:443 | simplefin-accounts-link |
| 6 | Account requests | Account | linked account | scrive | packages/loot-core/src/server/accounts/app.ts:283 | insertWithUUID('accounts' |

### Bank link with Pluggy

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Link bank account, Account requests, Pluggy routes, Pluggy, Account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Link bank account | Link with Pluggy |

**Effects**

| node | what |
| --- | --- |
| Account | accounts linked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Link bank account | Account requests | wish for the accounts | chiama | packages/desktop-client/src/components/banksync/useBuiltInBankSyncProviders.ts:519 | pluggyai-accounts |
| 2 | Account requests | Pluggy routes | wish for the accounts | chiama | packages/loot-core/src/server/accounts/app.ts:1008 | /accounts |
| 3 | Pluggy routes | Pluggy | accounts of an item | chiama | packages/sync-server/src/app-pluggyai/pluggyai-service.js:81 | fetchAccounts |
| 4 | Account requests | Account | linked account | scrive | packages/loot-core/src/server/accounts/app.ts:362 | insertWithUUID('accounts' |

### Bank link with Akahu

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Link bank account, Account requests, Akahu routes, Akahu, Account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Link bank account | Link with Akahu |

**Effects**

| node | what |
| --- | --- |
| Account | accounts linked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Link bank account | Account requests | wish for the accounts | chiama | packages/desktop-client/src/components/banksync/useBuiltInBankSyncProviders.ts:590 | akahu-accounts |
| 2 | Account requests | Akahu routes | wish for the accounts | chiama | packages/loot-core/src/server/accounts/app.ts:1035 | /accounts |
| 3 | Akahu routes | Akahu | accounts of the user | chiama | packages/sync-server/src/app-akahu/app-akahu.ts:92 | akahu.accounts.list |
| 4 | Account requests | Account | linked account | scrive | packages/loot-core/src/server/accounts/app.ts:437 | insertWithUUID('accounts' |

### Bank transactions download

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | Budget user, Accounts, Automatic bank sync, Account requests, GoCardless routes, GoCardless Bank Account Data, SimpleFIN routes, SimpleFIN Bridge, Pluggy routes, Pluggy, Akahu routes, Akahu, Enable Banking routes, Enable Banking, Transaction, Account, Live views |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Accounts | Bank Sync |
| orario | Automatic bank sync | a check every minute against the chosen interval |

**Effects**

| node | what |
| --- | --- |
| Transaction | the bank's transactions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Accounts | wish to sync an account | usa | packages/desktop-client/src/components/accounts/Account.tsx:2183 | syncAndDownload({ id }) |
| 2 | Accounts | Account requests | account to sync | chiama | packages/desktop-client/src/accounts/mutations.ts:692 | accounts-bank-sync |
| 3 | Automatic bank sync | Account requests | every linked account, when due | chiama | packages/desktop-client/src/hooks/useAutomaticBankSync.ts:132 | syncAndDownload.mutate |
| 4 | Account requests | GoCardless routes | account and start date | chiama | packages/loot-core/src/server/accounts/sync.ts:144 | /transactions |
| 5 | GoCardless routes | GoCardless Bank Account Data | transactions and balances | chiama | packages/sync-server/src/app-gocardless/app-gocardless.ts:262 | getTransactionsWithBalance |
| 6 | Account requests | SimpleFIN routes | accounts and start dates | chiama | packages/loot-core/src/server/accounts/sync.ts:204 | /transactions |
| 7 | SimpleFIN routes | SimpleFIN Bridge | transactions and balances | chiama | packages/sync-server/src/app-simplefin/app-simplefin.js:510 | fetch(currentUrl |
| 8 | Account requests | Pluggy routes | account and start date | chiama | packages/loot-core/src/server/accounts/sync.ts:291 | /transactions |
| 9 | Pluggy routes | Pluggy | transactions | chiama | packages/sync-server/src/app-pluggyai/pluggyai-service.js:134 | fetchAllTransactions |
| 10 | Account requests | Akahu routes | account and start date | chiama | packages/loot-core/src/server/accounts/sync.ts:331 | /transactions |
| 11 | Akahu routes | Akahu | transactions | chiama | packages/sync-server/src/app-akahu/app-akahu.ts:178 | listTransactions |
| 12 | Account requests | Enable Banking routes | account and start date | chiama | packages/loot-core/src/server/accounts/sync.ts:371 | /transactions |
| 13 | Enable Banking routes | Enable Banking | transactions | chiama | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:601 | getAllTransactions |
| 14 | Account requests | Transaction | new and matched transactions | scrive | packages/loot-core/src/server/accounts/sync.ts:1306 | processBankSyncDownload |
| 15 | Account requests | Account | date and outcome of the sync | scrive | packages/loot-core/src/server/accounts/app.ts:1313 | db.update('accounts' |
| 16 | Account requests | Live views | tables that changed | trasferisce | packages/loot-core/src/server/accounts/app.ts:1522 | sync-event |

### Bank unlink

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Accounts, Account requests, Account, GoCardless routes, GoCardless Bank Account Data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Accounts | Unlink account |

**Effects**

| node | what |
| --- | --- |
| Account | the account is local |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Accounts | Account requests | account to unlink | chiama | packages/desktop-client/src/accounts/mutations.ts:358 | account-unlink |
| 2 | Account requests | Account | link removed | scrive | packages/loot-core/src/server/accounts/app.ts:1731 | db.updateAccount |
| 3 | Account requests | GoCardless routes | requisition of the last account of a bank | chiama | packages/loot-core/src/server/accounts/app.ts:1777 | /remove-account |
| 4 | GoCardless routes | GoCardless Bank Account Data | requisition to delete | chiama | packages/sync-server/src/app-gocardless/app-gocardless.ts:223 | deleteRequisition |

### Device sync

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico, operativo |
| nodes | Web client, Sync engine, Change message, Sync protocol, Sync routes, Budget file record, Synced message, Budget database, Live views |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Sync engine | a local change, after a short delay |
| controllo dell'interfaccia | Web client | Sync in the title bar |

**Effects**

| node | what |
| --- | --- |
| Synced message | the changes on the server |
| Budget database | the changes of the other devices |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web client | Sync engine | wish to sync | chiama | packages/desktop-client/src/app/appSlice.ts:94 | send('sync' |
| 2 | Change message | Sync engine | messages since the last sync | legge | packages/loot-core/src/server/sync/index.ts:802 | FROM messages_crdt |
| 3 | Sync engine | Sync routes | encoded messages | trasferisce | packages/loot-core/src/server/sync/index.ts:1026 | SYNC_SERVER + '/sync' |
| 4 | Sync routes | Sync protocol | protobuf request | usa | packages/sync-server/src/app-sync.ts:165 | SyncRequestSchema |
| 5 | Budget file record | Sync routes | file, group and key | legge | packages/sync-server/src/app-sync.ts:208 | validateSyncedFile |
| 6 | Sync routes | Synced message | new messages and trie | scrive | packages/sync-server/src/sync-simple.js:38 | messages_binary |
| 7 | Sync routes | Sync engine | messages of other devices and trie | trasferisce | packages/sync-server/src/app-sync.ts:229 | SyncResponseSchema |
| 8 | Sync engine | Budget database | received changes | scrive | packages/loot-core/src/server/sync/index.ts:1055 | receiveMessages |
| 9 | Sync engine | Live views | tables that changed | trasferisce | packages/loot-core/src/server/main-app.ts:11 | sync-event |

### Sync on focus

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Application window, Web client, Sync engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Application window | focus |

**Effects**

| node | what |
| --- | --- |
| Sync engine | a sync starts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application window | Web client | focus of the window | attiva | packages/desktop-electron/index.ts:587 | appFocused() |
| 2 | Web client | Sync engine | wish to sync | chiama | packages/desktop-client/src/index.tsx:58 | app-focused |

### Whole-file upload

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Budget file requests, Budget metadata, Sync routes, User files folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Budget file requests | a budget is opened and its last upload is old |

**Effects**

| node | what |
| --- | --- |
| User files folder | a fresh whole file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget metadata | Budget file requests | day of the last upload | legge | packages/loot-core/src/server/cloud-storage.ts:390 | lastUploaded |
| 2 | Budget file requests | Sync routes | zipped budget | trasferisce | packages/loot-core/src/server/cloud-storage.ts:343 | /upload-user-file |
| 3 | Sync routes | User files folder | budget file | scrive | packages/sync-server/src/app-sync.ts:396 | atomicWriteFile |

### End-to-end encryption

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Budget user, End-to-end encryption, Encryption requests, Sync engine, Budget file requests, Sync routes, Budget file record, Browser storage, User files folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | End-to-end encryption | Enable |

**Effects**

| node | what |
| --- | --- |
| Budget file record | the budget asks for its key |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | End-to-end encryption | encryption password | usa | packages/desktop-client/src/components/modals/CreateEncryptionKeyModal.tsx:37 | CreateEncryptionKeyModal |
| 2 | End-to-end encryption | Encryption requests | encryption password | chiama | packages/desktop-client/src/components/modals/CreateEncryptionKeyModal.tsx:55 | key-make |
| 3 | Encryption requests | Sync engine | new key | chiama | packages/loot-core/src/server/encryption/app.ts:45 | resetSync({ |
| 4 | Sync engine | Budget file requests | new key | chiama | packages/loot-core/src/server/sync/reset.ts:28 | resetSyncState(keyState) |
| 5 | Budget file requests | Sync routes | identifier, salt and test of the key | chiama | packages/loot-core/src/server/cloud-storage.ts:127 | /user-create-key |
| 6 | Sync routes | Budget file record | identifier, salt and test of the key | scrive | packages/sync-server/src/app-sync.ts:281 | encryptSalt |
| 7 | Sync engine | Browser storage | key of the budget | scrive | packages/loot-core/src/server/sync/reset.ts:90 | encrypt-keys |
| 8 | Budget file requests | Sync routes | encrypted file | trasferisce | packages/loot-core/src/server/cloud-storage.ts:343 | /upload-user-file |
| 9 | Sync routes | User files folder | encrypted file | scrive | packages/sync-server/src/app-sync.ts:396 | atomicWriteFile |

### Sync reset

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reset sync, Sync engine, Budget file requests, Sync routes, Budget file record, Change message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reset sync | Reset sync |

**Effects**

| node | what |
| --- | --- |
| Budget file record | a new sync group |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reset sync | Sync engine | wish to reset | chiama | packages/desktop-client/src/app/appSlice.ts:50 | sync-reset |
| 2 | Sync engine | Budget file requests | wish to reset | chiama | packages/loot-core/src/server/sync/reset.ts:28 | resetSyncState |
| 3 | Budget file requests | Sync routes | file to reset | chiama | packages/loot-core/src/server/cloud-storage.ts:110 | /reset-user-file |
| 4 | Sync routes | Budget file record | group removed | scrive | packages/sync-server/src/app-sync.ts:314 | groupId: null |
| 5 | Sync engine | Change message | log emptied | scrive | packages/loot-core/src/server/sync/reset.ts:53 | DELETE FROM messages_crdt |

### Screen refresh

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Sync engine, Live views, Query requests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Sync engine | a change is applied |

**Effects**

| node | what |
| --- | --- |
| Live views | fresh data on the screen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sync engine | Live views | tables that changed | trasferisce | packages/loot-core/src/server/main-app.ts:11 | sync-event |
| 2 | Live views | Query requests | queries to run again | chiama | packages/desktop-client/src/queries/aqlQuery.ts:5 | send('query' |

### Automatic backup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Backup job, Budget folder, Backups folder, Backups |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Backup job | every 15 minutes while a budget is open |

**Effects**

| node | what |
| --- | --- |
| Backups folder | a new backup, the old ones pruned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget folder | Backup job | copy of the database | legge | packages/loot-core/src/server/budgetfiles/backups.ts:130 | fs.copyFile |
| 2 | Backup job | Backups folder | zip of the budget | scrive | packages/loot-core/src/server/budgetfiles/backups.ts:149 | fs.writeFile(backupPath |
| 3 | Backup job | Backups | list of backups | trasferisce | packages/loot-core/src/server/budgetfiles/backups.ts:164 | backups-updated |

### Backup restore

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Budget user, Backups, Budget file requests, Backups folder, Budget folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Backups | click on a backup |

**Effects**

| node | what |
| --- | --- |
| Budget folder | the budget of that moment |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Backups | choice of a backup | usa | packages/desktop-client/src/components/modals/LoadBackupModal.tsx:52 | LoadBackupModal |
| 2 | Backups | Budget file requests | backup to load | chiama | packages/desktop-client/src/budgetfiles/budgetfilesSlice.ts:403 | backup-load |
| 3 | Backups folder | Budget file requests | zip | legge | packages/loot-core/src/server/budgetfiles/backups.ts:233 | fs.readFile |
| 4 | Budget file requests | Budget folder | database and metadata | scrive | packages/loot-core/src/server/budgetfiles/backups.ts:249 | db.sqlite |

### Server preferences

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Settings, Preference requests, Account routes, Server preference |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | change of a server preference |

**Effects**

| node | what |
| --- | --- |
| Server preference | the preference for every user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Preference requests | preference | chiama | packages/desktop-client/src/prefs/prefsSlice.ts:157 | save-server-prefs |
| 2 | Preference requests | Account routes | preference | chiama | packages/loot-core/src/server/preferences/app.ts:261 | /server-prefs |
| 3 | Account routes | Server preference | preference | scrive | packages/sync-server/src/account-db.js:272 | INSERT INTO server_prefs |

### Device preferences

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Settings, Preference requests, Browser storage, Global preferences file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | change of a preference |

**Effects**

| node | what |
| --- | --- |
| Browser storage | the preference kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Preference requests | preference | chiama | packages/desktop-client/src/prefs/prefsSlice.ts:124 | save-global-prefs |
| 2 | Preference requests | Browser storage | preference, in a browser | scrive | packages/loot-core/src/platform/server/asyncStorage/index.ts:33 | objectStore.put |
| 3 | Preference requests | Global preferences file | preference, on the desktop | scrive | packages/loot-core/src/platform/server/asyncStorage/index.electron.ts:11 | global-store.json |

### News feed

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Notifications, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Notifications | the app opens a budget |

**Effects**

| node | what |
| --- | --- |
| Notifications | the news and a notice of what is new |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Notifications | news.json of the main branch | legge | packages/desktop-client/src/news/fetchNewsFeed.ts:80 | fetch(await getNewsFeedUrl()) |

### Release check

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Notifications, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Notifications | the app opens a budget |

**Effects**

| node | what |
| --- | --- |
| Notifications | a notice when a newer version exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Notifications | latest release | legge | packages/desktop-client/src/util/versions.ts:65 | releases/latest |

### Theme installation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Budget user, Themes, GitHub, Preference requests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Themes | Apply |

**Effects**

| node | what |
| --- | --- |
| Preference requests | the theme kept on the device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Themes | choice of a theme | usa | packages/desktop-client/src/components/settings/ThemeInstaller.tsx:46 | ThemeInstaller |
| 2 | GitHub | Themes | catalogue | legge | packages/desktop-client/src/hooks/useThemeCatalog.ts:21 | fetch(CATALOG_URL) |
| 3 | GitHub | Themes | CSS of a theme | legge | packages/desktop-client/src/style/customThemes.ts:79 | fetch(url |
| 4 | Themes | Preference requests | installed theme | chiama | packages/desktop-client/src/prefs/prefsSlice.ts:124 | save-global-prefs |

### Plugin file proxy

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Plugin proxy, Session, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Plugin proxy | ALL /cors-proxy, when switched on |

**Effects**

| node | what |
| --- | --- |
| Plugin proxy | the file returned to the caller |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Session | Plugin proxy | session of the caller | legge | packages/sync-server/src/app-cors-proxy.js:141 | validateSession |
| 2 | GitHub | Plugin proxy | list of allowed plugins | legge | packages/sync-server/src/app-cors-proxy.js:48 | plugin-store |
| 3 | GitHub | Plugin proxy | file of a plugin | legge | packages/sync-server/src/app-cors-proxy.js:213 | fetch(url.href |

### Command on a budget

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Script author, Data commands, Connection and cache, API library, Automation requests, Command line data folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Data commands | actual <group> <command> |

**Effects**

| node | what |
| --- | --- |
| Automation requests | the budget read or changed, and synced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Script author | Data commands | command and options | usa | packages/cli/src/index.ts:85 | parseAsync |
| 2 | Data commands | Connection and cache | command to run | chiama | packages/cli/src/commands/accounts.ts:17 | withConnection |
| 3 | Command line data folder | Connection and cache | state of the cache | legge | packages/cli/src/connection.ts:90 | readCacheState |
| 4 | Connection and cache | API library | server, credentials and budget | chiama | packages/cli/src/connection.ts:109 | api.downloadBudget |
| 5 | API library | Automation requests | budget wanted | chiama | packages/api/methods.ts:51 | api/download-budget |
| 6 | Data commands | API library | read or write | chiama | packages/cli/src/commands/accounts.ts:20 | api.getAccounts() |
| 7 | Connection and cache | API library | push of the changes | chiama | packages/cli/src/connection.ts:155 | api.sync() |
| 8 | Connection and cache | Command line data folder | time of the sync | scrive | packages/cli/src/connection.ts:157 | writeCacheState |

### Bank sync from a script

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Data commands, API library, Automation requests, Account requests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Data commands | actual server bank-sync |

**Effects**

| node | what |
| --- | --- |
| Account requests | the bank's transactions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Data commands | API library | account, or all | chiama | packages/cli/src/commands/server.ts:62 | api.runBankSync |
| 2 | Automation requests | Account requests | accounts to sync | chiama | packages/loot-core/src/server/api.ts:403 | accounts-bank-sync |
| 3 | API library | Automation requests | account, or all | chiama | packages/api/methods.ts:126 | api/bank-sync |

### Library session

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Script author, API library, Sign-in requests, Account routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | API library | init() in a program |

**Effects**

| node | what |
| --- | --- |
| API library | a signed-in session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Script author | API library | server and credentials | usa | packages/api/index.ts:14 | export async function init |
| 2 | API library | Sign-in requests | credentials | chiama | packages/loot-core/src/server/main.ts:372 | subscribe-sign-in |
| 3 | Sign-in requests | Account routes | credentials | chiama | packages/loot-core/src/server/auth/app.ts:277 | /login |

### Desktop start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Budget user, Desktop app, Application window, Global preferences file, Window state file, Backend process, Core, Web client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Desktop app | the app starts |

**Effects**

| node | what |
| --- | --- |
| Core | the engine answers the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Global preferences file | Application window | preferences | legge | packages/desktop-electron/index.ts:635 | loadGlobalPrefs |
| 2 | Window state file | Application window | size and position | legge | packages/desktop-electron/index.ts:520 | getWindowState |
| 3 | Application window | Web client | page of the client | attiva | packages/desktop-electron/index.ts:567 | app://actual/ |
| 4 | Application window | Backend process | new process | attiva | packages/desktop-electron/index.ts:334 | utilityProcess.fork |
| 5 | Backend process | Core | bundle to run | attiva | packages/desktop-electron/server.ts:74 | lootCoreScript |
| 6 | Budget user | Desktop app | start of the app | usa | packages/desktop-electron/index.ts:630 | app.on('ready' |

### Desktop message relay

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web client, Application window, Backend process, Core |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Web client | a request of the page |

**Effects**

| node | what |
| --- | --- |
| Web client | the reply |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web client | Application window | named message | trasferisce | packages/loot-core/src/platform/client/connection/index.electron.ts:117 | socketClient.emit('message' |
| 2 | Application window | Backend process | named message | trasferisce | packages/desktop-electron/index.ts:875 | serverProcess.postMessage |
| 3 | Backend process | Core | named message | chiama | packages/loot-core/src/platform/server/connection/index.electron.ts:15 | runHandler |
| 4 | Backend process | Application window | reply or push | trasferisce | packages/desktop-electron/index.ts:352 | startedProcess.on('message' |
| 5 | Application window | Web client | reply or push | trasferisce | packages/desktop-electron/index.ts:361 | webContents.send('message' |

### Browser message relay

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web client, Browser backend, Core |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Web client | a request of the page |

**Effects**

| node | what |
| --- | --- |
| Web client | the reply |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web client | Browser backend | named message | trasferisce | packages/loot-core/src/platform/client/connection/index.ts:177 | globalWorker.postMessage |
| 2 | Browser backend | Core | named message | chiama | packages/loot-core/src/platform/server/connection/index.ts:57 | runHandler |
| 3 | Core | Web client | reply | trasferisce | packages/loot-core/src/platform/server/connection/index.ts:59 | post({ |

### Embedded server start

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Budget user, Connect to a server, Application window, Embedded sync server, Sync server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Connect to a server | Start using the local server |

**Effects**

| node | what |
| --- | --- |
| Sync server | a server on this computer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget user | Connect to a server | port of the local server | usa | packages/desktop-client/src/components/manager/ConfigServer.tsx:74 | syncServerConfig |
| 2 | Connect to a server | Application window | wish to start the server | chiama | packages/desktop-client/src/components/manager/ConfigServer.tsx:84 | startSyncServer |
| 3 | Application window | Embedded sync server | wish to start the server | attiva | packages/desktop-electron/index.ts:735 | start-sync-server |
| 4 | Embedded sync server | Sync server | process with port and folders | attiva | packages/desktop-electron/index.ts:464 | utilityProcess.fork(serverPath |
| 5 | Sync server | Embedded sync server | server started | trasferisce | packages/sync-server/src/app.ts:200 | server-started |

### Data folder move

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Web client, Application window, Budget folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web client | Change location |

**Effects**

| node | what |
| --- | --- |
| Budget folder | the budgets in the new folder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web client | Application window | old and new folder | chiama | packages/desktop-electron/preload.ts:97 | move-budget-directory |
| 2 | Application window | Budget folder | copy of the folder | scrive | packages/desktop-electron/index.ts:905 | cp(currentBudgetDirectory |

### File sharing from a phone

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | hardware, funzionale |
| nodes | Export, Browser backend, Share cache, Android phone, iPhone |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Export | Export data in a native app |

**Effects**

| node | what |
| --- | --- |
| Share cache | a copy handed to the share sheet |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Export | Browser backend | zip to save | chiama | packages/desktop-client/src/components/settings/Export.tsx:39 | window.Actual.saveFile |
| 2 | Browser backend | Share cache | zip | scrive | packages/desktop-client/src/util/saveFileInNativeApp.ts:15 | Filesystem.writeFile |
| 3 | Browser backend | Android phone | file for the share sheet | attiva | packages/desktop-client/src/util/saveFileInNativeApp.ts:29 | Share.share |
| 4 | Browser backend | iPhone | file for the share sheet | attiva | packages/desktop-client/src/util/saveFileInNativeApp.ts:29 | Share.share |

### Web app update

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web client, Browser backend, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Browser backend | the page loads |

**Effects**

| node | what |
| --- | --- |
| Web client | the new version runs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser backend | Browser | service worker to register | attiva | packages/desktop-client/src/browser-preload.js:107 | registerSW |
| 2 | Browser backend | Web client | update ready | trasferisce | packages/desktop-client/src/browser-preload.js:109 | markUpdateReadyForDownload |
| 3 | Web client | Browser backend | wish to update | chiama | packages/desktop-client/src/components/FinancesApp.tsx:146 | applyAppUpdate |

### Budget migration

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Budget file requests, Budget database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Budget file requests | a budget is opened |

**Effects**

| node | what |
| --- | --- |
| Budget database | the schema of this version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget file requests | Budget database | pending migrations and views | scrive | packages/loot-core/src/server/update.ts:11 | migrations.migrate |

### Server start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Server host, Server migrations, Account database, Server files folder, User files folder, Service routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Server migrations | node build/app.js |

**Effects**

| node | what |
| --- | --- |
| Service routes | the server listens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server host | Server migrations | start of the process | attiva | sync-server.Dockerfile:77 | build/app.js |
| 2 | Server migrations | Account database | pending migrations | scrive | packages/sync-server/src/migrations.ts:60 | set[direction] |
| 3 | Server migrations | Server files folder | folder | scrive | packages/sync-server/migrations/1694360000000-create-folders.ts:18 | serverFiles |
| 4 | Server migrations | User files folder | folder | scrive | packages/sync-server/migrations/1694360000000-create-folders.ts:19 | userFiles |
| 5 | Server migrations | Service routes | server to run | attiva | packages/sync-server/app.ts:6 | app.run() |

### Health check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Server host, Server administration commands, Service routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Server administration commands | healthcheck of compose, every 60 seconds |

**Effects**

| node | what |
| --- | --- |
| Server host | the state of the container |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server host | Server administration commands | check every minute | attiva | packages/sync-server/docker-compose.yml:24 | health-check.js |
| 2 | Server administration commands | Service routes | question whether it is up | chiama | packages/sync-server/src/scripts/health-check.ts:23 | /health |

### Server password reset

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Server administrator, Server administration commands, Login method |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Server administration commands | yarn reset-password |

**Effects**

| node | what |
| --- | --- |
| Login method | the new password |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server administrator | Server administration commands | new password | usa | packages/sync-server/package.json:86 | reset-password |
| 2 | Server administration commands | Login method | new hash | scrive | packages/sync-server/src/accounts/password.js:185 | UPDATE auth |

### Documentation reading

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Site visitor, Site pages, Documentation, Blog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Documentation | GET /docs |

**Effects**

| node | what |
| --- | --- |
| Documentation | the page read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site visitor | Documentation | page wanted | usa | packages/docs/docusaurus.config.js:101 | docId: 'index' |
| 2 | Site visitor | Blog | post wanted | usa | packages/docs/docusaurus.config.js:106 | to: 'blog' |
| 3 | Site visitor | Site pages | download wanted | usa | packages/docs/docusaurus.config.js:117 | /download |

### Budget name

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Budget metadata, Budget file record, Preference requests, Sync routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Preference requests | the budget is renamed |

**Effects**

| node | what |
| --- | --- |
| Budget file record | the same name on the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Budget metadata | Budget file record | name of the budget | stessa informazione | packages/loot-core/src/server/preferences/app.ts:226 | Need to sync the budget name |
| 2 | Preference requests | Sync routes | new name | chiama | packages/loot-core/src/server/preferences/app.ts:235 | /update-user-filename |

### Changes of a budget

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Change message, Synced message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Change message | a change |

**Effects**

| node | what |
| --- | --- |
| Synced message | the same change on the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Change message | Synced message | change of a cell | stessa informazione | packages/sync-server/src/sync-simple.js:38 | messages_binary |

### Checks of a change

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Release tooling, Depot.dev |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | pull request, merge group or push to master |

**Effects**

| node | what |
| --- | --- |
| Depot.dev | the results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | pull request | attiva | .github/workflows/check.yml:7 | pull_request |
| 2 | Github Actions | Release tooling | tests of every package | attiva | .github/workflows/check.yml:116 | yarn test |
| 3 | Github Actions | Depot.dev | test report | trasferisce | .github/workflows/check.yml:118 | depot/test-report-action |

### Interface tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Web client, Desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | pull request or merge group |

**Effects**

| node | what |
| --- | --- |
| Github Actions | the reports |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Web client | functional and visual tests | attiva | .github/workflows/e2e-test.yml:93 | yarn e2e |
| 2 | Github Actions | Desktop app | functional tests of the desktop app | attiva | .github/workflows/e2e-test.yml:205 | yarn e2e:desktop |

### Web release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Web client, Netlify |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | version tag |

**Effects**

| node | what |
| --- | --- |
| Netlify | the new web client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | version tag | attiva | .github/workflows/netlify-release.yml:12 | tags: |
| 2 | Github Actions | Web client | build | attiva | .github/workflows/netlify-release.yml:42 | yarn build:browser |
| 3 | Github Actions | Netlify | bundle | trasferisce | .github/workflows/netlify-release.yml:50 | netlify deploy |

### Server image release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Sync server, Docker Hub, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | version tag, or push to master for the nightly |

**Effects**

| node | what |
| --- | --- |
| Docker Hub | the new image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | version tag | attiva | .github/workflows/docker-release.yml:6 | tags: |
| 2 | Github Actions | Sync server | build | attiva | .github/workflows/docker-release.yml:88 | yarn build:server |
| 3 | Github Actions | Docker Hub | image | trasferisce | .github/workflows/docker-release.yml:114 | steps.meta.outputs.tags |
| 4 | Github Actions | GitHub Container Registry | image | trasferisce | .github/workflows/docker-release.yml:15 | ghcr.io/actualbudget |

### Package release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Core, API library, Command line, npm |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | version tag |
| orario | Github Actions | every night at 00:00 UTC |

**Effects**

| node | what |
| --- | --- |
| npm | the new packages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | API library | build and pack | attiva | .github/workflows/publish-npm-packages.yml:67 | yarn build:api |
| 2 | Github Actions | Command line | build and pack | attiva | .github/workflows/publish-npm-packages.yml:74 | @actual-app/cli build |
| 3 | Github Actions | Core | pack | attiva | .github/workflows/publish-npm-packages.yml:56 | @actual-app/core pack |
| 4 | Github Actions | npm | packages | trasferisce | .github/workflows/publish-npm-packages.yml:122 | npm publish |

### Protocol package release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Sync protocol, npm |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push that changes the package |

**Effects**

| node | what |
| --- | --- |
| npm | the new protocol package |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Sync protocol | build | attiva | .github/workflows/publish-crdt.yml:73 | @actual-app/crdt build |
| 2 | Github Actions | npm | package | trasferisce | .github/workflows/publish-crdt.yml:88 | npm publish |

### Desktop release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Desktop app, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | version tag |

**Effects**

| node | what |
| --- | --- |
| GitHub | the installers in the release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | version tag | attiva | .github/workflows/electron-master.yml:12 | tags: |
| 2 | Github Actions | Desktop app | build for three systems | attiva | .github/workflows/electron-master.yml:124 | ./bin/package-electron |
| 3 | Github Actions | GitHub | installers of the draft release | trasferisce | .github/workflows/electron-master.yml:155 | gh release upload |

### Microsoft Store publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, GitHub, Microsoft Store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | release published |

**Effects**

| node | what |
| --- | --- |
| Microsoft Store | the new version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Github Actions | appx of the release | legge | .github/workflows/publish-microsoft-store.yml:84 | gh release download |
| 2 | Github Actions | Microsoft Store | submission | trasferisce | .github/workflows/publish-microsoft-store.yml:109 | Update-ApplicationSubmission |

### Flathub publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Flathub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | release published |

**Effects**

| node | what |
| --- | --- |
| Flathub | a pull request with the new version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Flathub | new manifest | trasferisce | .github/workflows/publish-flathub.yml:126 | create-pull-request |

### iOS publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Web client, iOS app, App Store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | every night at 01:00 UTC |
| evento del repository | Github Actions | release |

**Effects**

| node | what |
| --- | --- |
| App Store | the new build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Web client | mobile build | attiva | .github/workflows/publish-ios.yml:66 | yarn build:browser --mobile |
| 2 | Github Actions | iOS app | signed archive | attiva | .github/workflows/publish-ios.yml:103 | build:ipa |
| 3 | Github Actions | App Store | app | trasferisce | .github/workflows/publish-ios.yml:146 | app-store-connect-publish |

### Mac App Store publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Desktop app, App Store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | every night at 01:00 UTC |
| evento del repository | Github Actions | release |

**Effects**

| node | what |
| --- | --- |
| App Store | the new build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Desktop app | signed package | attiva | .github/workflows/publish-mac-app-store.yml:86 | build:mas |
| 2 | Github Actions | App Store | app | trasferisce | .github/workflows/publish-mac-app-store.yml:106 | app-store-connect-publish |

### Nightly desktop build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Repository automation, Desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | every night at 00:00 UTC |

**Effects**

| node | what |
| --- | --- |
| Desktop app | a nightly build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Repository automation | nightly version | attiva | .github/workflows/publish-nightly-electron.yml:68 | get-next-package-version |
| 2 | Github Actions | Desktop app | version of the package | scrive | .github/workflows/publish-nightly-electron.yml:88 | --workspace=desktop-electron |

### String extraction

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Web client, Weblate |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | every day at 04:00 UTC |

**Effects**

| node | what |
| --- | --- |
| Weblate | the strings to translate |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web client | Github Actions | strings of the interface | legge | .github/workflows/i18n-string-extract-master.yml:79 | yarn generate:i18n |
| 2 | Github Actions | Weblate | new strings | trasferisce | .github/workflows/i18n-string-extract-master.yml:97 | hosted.weblate.org |

### News feed generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Repository automation, Notifications |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | pull request |

**Effects**

| node | what |
| --- | --- |
| Notifications | the feed the clients read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Repository automation | feed to rebuild | attiva | .github/workflows/autofix.yml:28 | generate:news-feed |
| 2 | Repository automation | Notifications | news.json | scrive | packages/ci-actions/bin/generate-news-feed.ts:69 | fs.writeFile(outputPath |

### Theme catalogue scan

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Themes, GitHub, Discord |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | every day at 05:15 UTC |

**Effects**

| node | what |
| --- | --- |
| Discord | a notice when a theme fails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Themes | catalogue to check | attiva | .github/workflows/nightly-theme-catalog-scan.yml:29 | validate:theme-catalog |
| 2 | GitHub | Themes | CSS of every theme | legge | packages/desktop-client/bin/validate-theme-catalog.mts:129 | raw.githubusercontent.com |
| 3 | Github Actions | Discord | failure notice | trasferisce | .github/workflows/nightly-theme-catalog-scan.yml:40 | actions-status-discord |

### Release notice

| field | value |
| --- | --- |
| area | comunicazioni |
| types | devops |
| nodes | Github Actions, Discord |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | version tag or release |

**Effects**

| node | what |
| --- | --- |
| Discord | the notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Discord | new version | trasferisce | .github/workflows/discord-release-notifications.yml:31 | actions-status-discord |

### Release branch cut

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Repository automation, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | the 25th of each month at 17:00 UTC |

**Effects**

| node | what |
| --- | --- |
| GitHub | the release branch and its pull requests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Repository automation | next version | attiva | .github/workflows/cut-release-branch.yml:54 | get-next-package-version |
| 2 | Github Actions | GitHub | release branch | scrive | .github/workflows/cut-release-branch.yml:132 | git push origin |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| npm-package | packages/api | packages/api/package.json |
| npm-package | packages/ci-actions | packages/ci-actions/package.json |
| npm-package | packages/cli | packages/cli/package.json |
| npm-package | packages/component-library | packages/component-library/package.json |
| npm-package | packages/crdt | packages/crdt/package.json |
| npm-package | packages/desktop-client | packages/desktop-client/package.json |
| npm-package | packages/desktop-electron | packages/desktop-electron/package.json |
| npm-package | packages/docs | packages/docs/package.json |
| npm-package | packages/eslint-plugin-actual | packages/eslint-plugin-actual/package.json |
| npm-package | packages/loot-core | packages/loot-core/package.json |
| npm-package | packages/mobile-client | packages/mobile-client/package.json |
| gradle-project | packages/mobile-client/android | packages/mobile-client/android/settings.gradle |
| gradle-project | packages/mobile-client/android/app | packages/mobile-client/android/app/build.gradle |
| cocoapods-project | packages/mobile-client/ios/App | packages/mobile-client/ios/App/Podfile |
| npm-package | packages/plugins-service | packages/plugins-service/package.json |
| npm-package | packages/sync-server | packages/sync-server/package.json |
| npm-package | packages/vite-plugin-peggy | packages/vite-plugin-peggy/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| actual | support | workspace |  | no | . | yarn | package.json | yarn.lock | javascript, typescript, bash, yaml | `[{"tool": "node", "version": ">=22.18.0", "declared_in": "package.json"}, {"tool": "node", "version": "v24.22.1", "declared_in": ".nvmrc"}, {"tool": "yarn", "version": "4.17.1", "declared_in": "package.json"}]` | yarn, lage, typescript, vitest, oxlint, oxfmt, eslint, husky, nano-staged, knip, npm-run-all, docker, docker-compose | `{"command": "yarn start:browser", "declared_in": "package.json", "port": 3001}` | `{"command": "lage test --continue", "declared_in": "package.json"}` | Yarn workspace root of Actual Budget with the lage, lint and packaging scripts for its packages. |
| @actual-app/api | module | library |  | no | packages/api | yarn | packages/api/package.json | yarn.lock | typescript, javascript, markup | `[{"tool": "node", "version": ">=22", "declared_in": "packages/api/package.json"}]` | typescript, vite, vitest, playwright, better-sqlite3, sqlite |  | `{"command": "vitest --run", "declared_in": "packages/api/package.json"}` | Node API package that loads the Actual engine to read and change budgets from code. |
| @actual-app/ci-actions | support | tooling |  | no | packages/ci-actions | yarn | packages/ci-actions/package.json | yarn.lock | typescript, javascript, bash |  | typescript, vitest, octokit, gray-matter |  | `{"command": "vitest --run", "declared_in": "packages/ci-actions/package.json"}` | Scripts of the repository's CI workflows: release notes, migration checks, package versions and bundle stats. |
| @actual-app/cli | module | cli |  | yes | packages/cli | yarn | packages/cli/package.json | yarn.lock | typescript | `[{"tool": "node", "version": ">=22", "declared_in": "packages/cli/package.json"}]` | typescript, vite, vitest, commander, cosmiconfig, proper-lockfile, cli-table3 |  | `{"command": "vitest --run", "declared_in": "packages/cli/package.json"}` | Command line of Actual Budget that reads and changes budgets on a sync server through the API. |
| @actual-app/components | module | library |  | no | packages/component-library | yarn | packages/component-library/package.json | yarn.lock | typescript, css, markup |  | react, react-dom, typescript, vite, vitest, storybook, testinglibrary, emotion, react-aria-components, svgr, babel, chromatic, eslint | `{"command": "storybook dev -p 6006", "declared_in": "packages/component-library/package.json", "port": 6006}` | `{"command": "ENV=web vitest --run -c vitest.web.config.ts", "declared_in": "packages/component-library/package.json"}` | React component library of the Actual interface, with its icons and Storybook catalogue. |
| @actual-app/crdt | module | library |  | no | packages/crdt | yarn | packages/crdt/package.json | yarn.lock | typescript, protobuf, bash |  | typescript, vite, vitest, protobuf, murmurhash |  | `{"command": "vitest --run", "declared_in": "packages/crdt/package.json"}` | CRDT primitives of Actual's sync: Merkle trie, timestamps and protobuf messages. |
| @actual-app/web | module | app | web | yes | packages/desktop-client | yarn | packages/desktop-client/package.json | yarn.lock | typescript, javascript, css, markup, bash |  | react, react-dom, react-router, redux-toolkit, tanstack-query, react-aria, typescript, vite, vite-plugin-pwa, vitest, playwright, testinglibrary, jsdom, emotion, sass, i18next, codemirror, recharts, hyperformula, capacitorjs, react-spring, react-grid-layout, babel, rolldown | `{"command": "cross-env ./bin/watch-browser", "declared_in": "packages/desktop-client/package.json", "port": 3001}` | `{"command": "vitest --run", "declared_in": "packages/desktop-client/package.json"}` | React web client of Actual Budget, also the page loaded by the desktop and mobile shells. |
| desktop-electron | module | app | webview | yes | packages/desktop-electron | yarn | packages/desktop-electron/package.json | yarn.lock | typescript, markup, bash | `[{"tool": "electron", "version": "43.8.1", "declared_in": "packages/desktop-electron/package.json"}]` | electron, electron-builder, typescript, vitest, playwright, better-sqlite3 | `{"command": "yarn build:dist && cross-env ACTUAL_DOCUMENT_DIR=\"../../data\" ACTUAL_DATA_DIR=\"../../data\" electron .", "declared_in": "packages/desktop-electron/package.json", "port": null}` | `{"command": "vitest --run", "declared_in": "packages/desktop-electron/package.json"}` | Electron desktop shell of Actual that runs the engine and the embedded server and loads the web client. |
| docs | support | docs |  | no | packages/docs | yarn | packages/docs/package.json | yarn.lock | javascript, typescript, markdown, css |  | docusaurus, react, react-dom, mdx, mermaid, docusaurus-search-local | `{"command": "node scripts/generate-upcoming-release-notes.mjs && docusaurus start", "declared_in": "packages/docs/package.json", "port": null}` |  | Docusaurus documentation site of Actual Budget. |
| eslint-plugin-actual | module | plugin |  | no | packages/eslint-plugin-actual | yarn | packages/eslint-plugin-actual/package.json | yarn.lock | javascript |  | eslint, oxlint, vitest |  | `{"command": "vitest --run", "declared_in": "packages/eslint-plugin-actual/package.json"}` | Custom lint rules of the repository for ESLint and oxlint. |
| @actual-app/core | module | library |  | no | packages/loot-core | yarn | packages/loot-core/package.json | yarn.lock | typescript, javascript, sql, peggy |  | typescript, vite, vitest, sqlite, better-sqlite3, sql.js, sqlite-wasm, absurd-sql, peggy, handlebars, hyperformula, rschedule, date-fns, csv-parse, xml2js, fflate, fast-check |  | `{"command": "npm-run-all -cp 'test:*'", "declared_in": "packages/loot-core/package.json"}` | Budgeting engine of Actual (loot-core): database, sync, rules, importers and the server handlers the clients call. |
| mobile-client | module | app | android, ios | yes | packages/mobile-client | yarn | packages/mobile-client/package.json | yarn.lock | typescript, javascript |  | capacitorjs, typescript | `{"command": "yarn build:android && cap run android --live-reload --port 3001", "declared_in": "packages/mobile-client/package.json", "port": 3001}` |  | Capacitor project that stages the web client and holds the Android and iOS native shells with their scripts. |
|  | support | workspace |  | no | packages/mobile-client/android | gradle | packages/mobile-client/android/settings.gradle |  | groovy | `[{"tool": "gradle", "version": "9.5.0", "declared_in": "packages/mobile-client/android/gradle/wrapper/gradle-wrapper.properties"}, {"tool": "android gradle plugin", "version": "9.3.0", "declared_in": "packages/mobile-client/android/build.gradle"}]` | gradle, android, google-services |  |  | Root Gradle project of the Android shell. |
| app | module | app | android | yes | packages/mobile-client/android/app | gradle | packages/mobile-client/android/app/build.gradle |  | java, xml | `[{"tool": "android sdk", "version": "36", "declared_in": "packages/mobile-client/android/variables.gradle"}]` | android, gradle, java, capacitorjs, junit, espresso |  |  | Android app of Actual: the Capacitor activity that hosts the web client. |
|  | module | app | ios | yes | packages/mobile-client/ios/App | cocoapods | packages/mobile-client/ios/App/Podfile | packages/mobile-client/ios/App/Podfile.lock | swift, ruby, xml | `[{"tool": "ios", "version": "15.0", "declared_in": "packages/mobile-client/ios/App/Podfile"}]` | swift, cocoapods, capacitorjs, xcode, fastlane |  |  | iOS app of Actual: the Capacitor Xcode project that hosts the web client. |
| plugins-service | module | plugin |  | no | packages/plugins-service | yarn | packages/plugins-service/package.json | yarn.lock | typescript |  | typescript, vite, workbox |  |  | Service worker loaded by the web client to serve plugin files. |
| @actual-app/sync-server | module | app | web | yes | packages/sync-server | yarn | packages/sync-server/package.json | yarn.lock | typescript, javascript, sql | `[{"tool": "node", "version": ">=22.19.0", "declared_in": "packages/sync-server/package.json"}, {"tool": "node", "version": "24.22.1", "declared_in": "sync-server.Dockerfile"}]` | express, nodejs, typescript, vite, vitest, supertest, sqlite, better-sqlite3, migrate, convict, argon2, bcrypt, openid-client, jws, undici, winston, express-rate-limit, akahu, pluggy, nodemon, docker, docker-compose | `{"command": "yarn build && node build/app.js", "declared_in": "packages/sync-server/package.json", "port": 5006}` | `{"command": "NODE_ENV=test NODE_OPTIONS='--experimental-vm-modules --trace-warnings' vitest --run", "declared_in": "packages/sync-server/package.json"}` | Express sync server of Actual that stores budget files, syncs changes, links banks and serves the web client. |
| @actual-app/vite-plugin-peggy | module | plugin |  | no | packages/vite-plugin-peggy | yarn | packages/vite-plugin-peggy/package.json | yarn.lock | javascript |  | vite, peggy |  |  | Vite plugin that compiles Peggy grammars into ES modules. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| dependency | @actual-app/api | @actual-app/core | packages/api/package.json:58 | workspace dependency |
| dependency | @actual-app/api | @actual-app/crdt | packages/api/package.json:59 | workspace dependency |
| dev-dependency | @actual-app/api | @actual-app/vite-plugin-peggy | packages/api/package.json:65 | workspace dependency (dev) |
| dependency | @actual-app/cli | @actual-app/api | packages/cli/package.json:35 | workspace dependency |
| dev-dependency | @actual-app/web | @actual-app/components | packages/desktop-client/package.json:153 | workspace dependency (dev) |
| dev-dependency | @actual-app/web | @actual-app/core | packages/desktop-client/package.json:154 | workspace dependency (dev) |
| dev-dependency | @actual-app/web | plugins-service | packages/desktop-client/package.json:204 | workspace dependency (dev) |
| dependency | desktop-electron | @actual-app/sync-server | packages/desktop-electron/package.json:21 | workspace dependency |
| dev-dependency | desktop-electron | @actual-app/core | packages/desktop-electron/package.json:25 | workspace dependency (dev) |
| dev-dependency | desktop-electron | @actual-app/web | packages/desktop-electron/package.json:26 | workspace dependency (dev) |
| dev-dependency | docs | @actual-app/ci-actions | packages/docs/package.json:33 | workspace dependency (dev) |
| dev-dependency | @actual-app/core | @actual-app/crdt | packages/loot-core/package.json:218 | workspace dependency (dev) |
| dev-dependency | @actual-app/core | @actual-app/vite-plugin-peggy | packages/loot-core/package.json:219 | workspace dependency (dev) |
| dependency | mobile-client | @actual-app/web | packages/mobile-client/package.json:21 | workspace dependency |
| dependency | @actual-app/sync-server | @actual-app/crdt | packages/sync-server/package.json:91 | workspace dependency |
| dependency | @actual-app/sync-server | @actual-app/web | packages/sync-server/package.json:92 | workspace dependency (its build is the web root) |
| build-dependency | actual | eslint-plugin-actual | .oxlintrc.json:7 | lint plugin by path |
| launches | desktop-electron | @actual-app/sync-server | packages/desktop-electron/index.ts:464 | process |
| launches | desktop-electron | @actual-app/core | packages/desktop-electron/server.ts:74 | process |
| http | @actual-app/core | @actual-app/sync-server | packages/loot-core/src/server/server-config.ts:45 |  |
| message | @actual-app/web | @actual-app/core | packages/loot-core/src/platform/client/connection/index.ts:177 | message (Web Worker) |
| message | desktop-electron | @actual-app/core | packages/desktop-electron/index.ts:875 | message (utility process) |
| dependency | packages/mobile-client/android | app | packages/mobile-client/android/settings.gradle:1 | gradle include |
| dependency | mobile-client | packages/mobile-client/android | packages/mobile-client/package.json:11 | capacitor platform |
| dependency | mobile-client | packages/mobile-client/ios/App | packages/mobile-client/package.json:10 | capacitor platform |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | servizio o API | packages/sync-server/src/app-gocardless/services/gocardless-api.ts | gocardless-bank-account-data | packages/sync-server/src/app-gocardless/services/gocardless-service.ts |
|  | servizio o API | packages/sync-server/src/app-simplefin/app-simplefin.js | simplefin | packages/sync-server/src/app-simplefin/app-simplefin.js::claimAccessKey, packages/sync-server/src/app-simplefin/app-simplefin.js::getAccounts |
|  | servizio o API | packages/sync-server/package.json | pluggy | packages/sync-server/src/app-pluggyai/pluggyai-service.js::getPluggyClient |
|  | servizio o API | packages/sync-server/package.json | akahu | packages/sync-server/src/app-akahu/app-akahu.ts:91, packages/sync-server/src/app-akahu/app-akahu.ts:142 |
|  | servizio o API | packages/sync-server/src/app-enablebanking/services/enablebanking-service.ts | enable-banking | packages/sync-server/src/app-enablebanking/services/enablebanking-service.ts:166 |
| OpenID provider | autenticazione | packages/sync-server/src/load-config.js, packages/sync-server/package.json |  | packages/sync-server/src/accounts/openid.ts::setupOpenIdClient, packages/sync-server/src/accounts/openid.ts::loginWithOpenIdFinalize |
|  | servizio o API | packages/desktop-client/src/util/versions.ts, packages/desktop-client/src/hooks/useThemeCatalog.ts, packages/desktop-client/src/news/fetchNewsFeed.ts, packages/desktop-client/src/style/customThemes.ts, packages/sync-server/src/app-cors-proxy.js | github | packages/desktop-client/src/util/versions.ts::getLatestVersion, packages/desktop-client/src/hooks/useThemeCatalog.ts::useThemeCatalog, packages/desktop-client/src/news/fetchNewsFeed.ts::fetchNewsFeed, packages/desktop-client/src/style/customThemes.ts::fetchDirectCss, packages/sync-server/src/app-cors-proxy.js::fetchAllowlist, packages/desktop-client/bin/validate-theme-catalog.mts::fetchCss |
|  | servizio o API | .github/workflows, .github/actions/setup/action.yml | github.actions |  |
|  | servizio o API | .github/workflows/check.yml, .github/workflows/build.yml, .actrc | depotdev |  |
|  | servizio o API | .github/workflows/netlify-release.yml, packages/desktop-client/public/_redirects, packages/docs/docusaurus.netlify-config.js | netlify | packages/desktop-client/vite.config.mts:270 |
|  | servizio o API | .github/workflows/docker-release.yml, .github/workflows/docker-nightly.yml, packages/sync-server/docker-compose.yml | docker-hub |  |
| GitHub Container Registry | servizio o API | .github/workflows/docker-release.yml, .github/workflows/docker-nightly.yml |  |  |
|  | servizio o API | .github/workflows/publish-npm-packages.yml, .github/workflows/publish-crdt.yml | npm |  |
|  | servizio o API | .github/workflows/publish-ios.yml, .github/workflows/publish-mac-app-store.yml, .github/actions/app-store-connect-publish/action.yml | app-store |  |
| Microsoft Store | servizio o API | .github/workflows/publish-microsoft-store.yml, packages/desktop-electron/package.json |  |  |
| Flathub | servizio o API | .github/workflows/publish-flathub.yml |  |  |
| Weblate | servizio o API | .github/workflows/i18n-string-extract-master.yml |  | packages/desktop-client/src/components/settings/LanguageSettings.tsx:54 |
|  | servizio o API | .github/workflows/discord-release-notifications.yml, .github/workflows/nightly-theme-catalog-scan.yml | discord |  |
|  | database | packages/sync-server/package.json, packages/loot-core/package.json | sqlite | packages/sync-server/src/db.js::openDatabase, packages/loot-core/src/platform/server/sqlite/index.electron.ts::openDatabase, packages/loot-core/src/platform/server/sqlite/index.ts::openDatabase |

## 9. Entry points

### main

| module | symbol | how |
| --- | --- | --- |
| @actual-app/web | packages/desktop-client/src/index.tsx:96 | the page the Vite build loads renders App |
| @actual-app/web | packages/desktop-client/src/browser-server.js | Web Worker that imports the core bundle |
| @actual-app/web | packages/desktop-client/src/shared-browser-server.ts | SharedWorker that coordinates tabs |
| @actual-app/core | packages/loot-core/src/server/main.ts::initApp | library entry of the worker and desktop bundles |
| @actual-app/core | packages/loot-core/src/server/main.ts::init | called by the API library |
| desktop-electron | packages/desktop-electron/index.ts:630 | Electron main process |
| desktop-electron | packages/desktop-electron/server.ts | utility process of the backend |
| desktop-electron | packages/desktop-electron/preload.ts | preload of the window |
| @actual-app/sync-server | packages/sync-server/app.ts | node build/app.js: migrations, then the server |
| @actual-app/sync-server | packages/sync-server/bin/actual-server.js | binary actual-server |
| @actual-app/sync-server | packages/sync-server/src/scripts/run-migrations.js | script db:migrate and its kin |
| @actual-app/sync-server | packages/sync-server/src/scripts/reset-password.js | script reset-password |
| @actual-app/sync-server | packages/sync-server/src/scripts/disable-openid.js | script disable-openid |
| @actual-app/sync-server | packages/sync-server/src/scripts/enable-openid.js | built, no package script calls it by that name |
| @actual-app/sync-server | packages/sync-server/src/scripts/health-check.ts | script health-check and the compose health check |
| @actual-app/cli | packages/cli/src/index.ts::program | binaries actual and actual-cli |
| @actual-app/api | packages/api/index.ts::init | Node entry of the library |
| @actual-app/api | packages/api/index.browser.ts::init | browser entry of the library |
| @actual-app/api | packages/api/browser-worker.ts | inline worker of the browser entry |
| plugins-service | packages/plugins-service/src/plugin-service-worker.ts | service worker, not registered |
| app | packages/mobile-client/android/app/src/main/java/org/actualbudget/MainActivity.java::MainActivity | launcher activity |
| packages/mobile-client/ios/App | packages/mobile-client/ios/App/App/AppDelegate.swift::AppDelegate | iOS application delegate |
| @actual-app/ci-actions | packages/ci-actions/bin/check-migrations.ts | workflow Test |
| @actual-app/ci-actions | packages/ci-actions/bin/get-next-package-version.ts | release workflows |
| @actual-app/ci-actions | packages/ci-actions/bin/generate-news-feed.ts | yarn generate:news-feed |
| @actual-app/ci-actions | packages/ci-actions/bin/release-notes-check.mjs | release notes action |
| @actual-app/ci-actions | packages/ci-actions/bin/release-notes-generate.mjs | release notes action |
| @actual-app/ci-actions | packages/ci-actions/bin/bundle-stats-comment.mjs | workflow Compare Sizes |
| @actual-app/ci-actions | packages/ci-actions/bin/update-bundle-stats-comment.mjs | workflow Compare Sizes |
| @actual-app/web | packages/desktop-client/bin/serve-build.mjs | static server of the built client for the e2e tests |
| @actual-app/web | packages/desktop-client/bin/validate-theme-catalog.mts::main | script validate:theme-catalog |
| actual | bin/release-note-generator.mts | yarn generate:release-notes |
| actual | bin/validate-publish-imports.mts | checked by its own test |

### route

| module | method | path | handler | at | literal | middleware | condition |
| --- | --- | --- | --- | --- | --- | --- | --- |
| @actual-app/sync-server | POST | /sync/sync | packages/sync-server/src/app-sync.ts:162 | packages/sync-server/src/app-sync.ts:162 | /sync | packages/sync-server/src/app-sync.ts:48 |  |
| @actual-app/sync-server | POST | /sync/user-get-key | packages/sync-server/src/app-sync.ts:232 | packages/sync-server/src/app-sync.ts:232 | /user-get-key | packages/sync-server/src/app-sync.ts:48 |  |
| @actual-app/sync-server | POST | /sync/user-create-key | packages/sync-server/src/app-sync.ts:261 | packages/sync-server/src/app-sync.ts:261 | /user-create-key | packages/sync-server/src/app-sync.ts:48 |  |
| @actual-app/sync-server | POST | /sync/reset-user-file | packages/sync-server/src/app-sync.ts:290 | packages/sync-server/src/app-sync.ts:290 | /reset-user-file | packages/sync-server/src/app-sync.ts:48 |  |
| @actual-app/sync-server | POST | /sync/upload-user-file | packages/sync-server/src/app-sync.ts:327 | packages/sync-server/src/app-sync.ts:327 | /upload-user-file | packages/sync-server/src/app-sync.ts:48 |  |
| @actual-app/sync-server | GET | /sync/download-user-file | packages/sync-server/src/app-sync.ts:446 | packages/sync-server/src/app-sync.ts:446 | /download-user-file | packages/sync-server/src/app-sync.ts:48 |  |
| @actual-app/sync-server | POST | /sync/update-user-filename | packages/sync-server/src/app-sync.ts:490 | packages/sync-server/src/app-sync.ts:490 | /update-user-filename | packages/sync-server/src/app-sync.ts:48 |  |
| @actual-app/sync-server | GET | /sync/list-user-files | packages/sync-server/src/app-sync.ts:511 | packages/sync-server/src/app-sync.ts:511 | /list-user-files | packages/sync-server/src/app-sync.ts:48 |  |
| @actual-app/sync-server | GET | /sync/get-user-file-info | packages/sync-server/src/app-sync.ts:536 | packages/sync-server/src/app-sync.ts:536 | /get-user-file-info | packages/sync-server/src/app-sync.ts:48 |  |
| @actual-app/sync-server | POST | /sync/delete-user-file | packages/sync-server/src/app-sync.ts:582 | packages/sync-server/src/app-sync.ts:582 | /delete-user-file | packages/sync-server/src/app-sync.ts:48 |  |
| @actual-app/sync-server | GET | /account/needs-bootstrap | packages/sync-server/src/app-account.js:49 | packages/sync-server/src/app-account.js:49 | /needs-bootstrap |  |  |
| @actual-app/sync-server | POST | /account/bootstrap | packages/sync-server/src/app-account.js:65 | packages/sync-server/src/app-account.js:65 | /bootstrap | packages/sync-server/src/app-account.js::authRateLimiter |  |
| @actual-app/sync-server | GET | /account/login-methods | packages/sync-server/src/app-account.js:75 | packages/sync-server/src/app-account.js:75 | /login-methods |  |  |
| @actual-app/sync-server | POST | /account/login | packages/sync-server/src/app-account.js:80 | packages/sync-server/src/app-account.js:80 | /login | packages/sync-server/src/app-account.js::authRateLimiter |  |
| @actual-app/sync-server | POST | /account/logout | packages/sync-server/src/app-account.js:137 | packages/sync-server/src/app-account.js:137 | /logout |  |  |
| @actual-app/sync-server | POST | /account/change-password | packages/sync-server/src/app-account.js:147 | packages/sync-server/src/app-account.js:147 | /change-password | packages/sync-server/src/app-account.js::authRateLimiter |  |
| @actual-app/sync-server | POST | /account/server-prefs | packages/sync-server/src/app-account.js:189 | packages/sync-server/src/app-account.js:189 | /server-prefs |  |  |
| @actual-app/sync-server | GET | /account/validate | packages/sync-server/src/app-account.js:214 | packages/sync-server/src/app-account.js:214 | /validate |  |  |
| @actual-app/sync-server | POST | /api-keys | packages/sync-server/src/app-api-keys.ts:25 | packages/sync-server/src/app-api-keys.ts:25 | app.post('/' | packages/sync-server/src/app-api-keys.ts:19 |  |
| @actual-app/sync-server | GET | /api-keys | packages/sync-server/src/app-api-keys.ts:72 | packages/sync-server/src/app-api-keys.ts:72 | app.get('/' | packages/sync-server/src/app-api-keys.ts:19 |  |
| @actual-app/sync-server | DELETE | /api-keys/:id | packages/sync-server/src/app-api-keys.ts:93 | packages/sync-server/src/app-api-keys.ts:93 | /:id | packages/sync-server/src/app-api-keys.ts:19 |  |
| @actual-app/sync-server | GET | /gocardless/link | packages/sync-server/src/app-gocardless/app-gocardless.ts:87 | packages/sync-server/src/app-gocardless/app-gocardless.ts:87 | /link |  |  |
| @actual-app/sync-server | POST | /gocardless/status | packages/sync-server/src/app-gocardless/app-gocardless.ts:103 | packages/sync-server/src/app-gocardless/app-gocardless.ts:103 | /status | packages/sync-server/src/app-gocardless/app-gocardless.ts:101 |  |
| @actual-app/sync-server | POST | /gocardless/create-web-token | packages/sync-server/src/app-gocardless/app-gocardless.ts:133 | packages/sync-server/src/app-gocardless/app-gocardless.ts:132 | /create-web-token | packages/sync-server/src/app-gocardless/app-gocardless.ts:101 |  |
| @actual-app/sync-server | POST | /gocardless/get-accounts | packages/sync-server/src/app-gocardless/app-gocardless.ts:155 | packages/sync-server/src/app-gocardless/app-gocardless.ts:154 | /get-accounts | packages/sync-server/src/app-gocardless/app-gocardless.ts:101 |  |
| @actual-app/sync-server | POST | /gocardless/get-banks | packages/sync-server/src/app-gocardless/app-gocardless.ts:194 | packages/sync-server/src/app-gocardless/app-gocardless.ts:193 | /get-banks | packages/sync-server/src/app-gocardless/app-gocardless.ts:101 |  |
| @actual-app/sync-server | POST | /gocardless/remove-account | packages/sync-server/src/app-gocardless/app-gocardless.ts:218 | packages/sync-server/src/app-gocardless/app-gocardless.ts:217 | /remove-account | packages/sync-server/src/app-gocardless/app-gocardless.ts:101 |  |
| @actual-app/sync-server | POST | /gocardless/transactions | packages/sync-server/src/app-gocardless/app-gocardless.ts:244 | packages/sync-server/src/app-gocardless/app-gocardless.ts:242 | /transactions | packages/sync-server/src/app-gocardless/app-gocardless.ts::ensureConfigured |  |
| @actual-app/sync-server | POST | /simplefin/status | packages/sync-server/src/app-simplefin/app-simplefin.js:62 | packages/sync-server/src/app-simplefin/app-simplefin.js:61 | /status | packages/sync-server/src/app-simplefin/app-simplefin.js:33 |  |
| @actual-app/sync-server | POST | /simplefin/accounts | packages/sync-server/src/app-simplefin/app-simplefin.js:85 | packages/sync-server/src/app-simplefin/app-simplefin.js:84 | /accounts | packages/sync-server/src/app-simplefin/app-simplefin.js:33 |  |
| @actual-app/sync-server | POST | /simplefin/transactions | packages/sync-server/src/app-simplefin/app-simplefin.js:153 | packages/sync-server/src/app-simplefin/app-simplefin.js:152 | /transactions | packages/sync-server/src/app-simplefin/app-simplefin.js:33 |  |
| @actual-app/sync-server | POST | /pluggyai/status | packages/sync-server/src/app-pluggyai/app-pluggyai.js:29 | packages/sync-server/src/app-pluggyai/app-pluggyai.js:28 | /status | packages/sync-server/src/app-pluggyai/app-pluggyai.js:25 |  |
| @actual-app/sync-server | POST | /pluggyai/accounts | packages/sync-server/src/app-pluggyai/app-pluggyai.js:68 | packages/sync-server/src/app-pluggyai/app-pluggyai.js:67 | /accounts | packages/sync-server/src/app-pluggyai/app-pluggyai.js:25 |  |
| @actual-app/sync-server | POST | /pluggyai/transactions | packages/sync-server/src/app-pluggyai/app-pluggyai.js:142 | packages/sync-server/src/app-pluggyai/app-pluggyai.js:141 | /transactions | packages/sync-server/src/app-pluggyai/app-pluggyai.js:25 |  |
| @actual-app/sync-server | POST | /akahu/status | packages/sync-server/src/app-akahu/app-akahu.ts:59 | packages/sync-server/src/app-akahu/app-akahu.ts:58 | /status | packages/sync-server/src/app-akahu/app-akahu.ts:55 |  |
| @actual-app/sync-server | POST | /akahu/accounts | packages/sync-server/src/app-akahu/app-akahu.ts:76 | packages/sync-server/src/app-akahu/app-akahu.ts:75 | /accounts | packages/sync-server/src/app-akahu/app-akahu.ts:55 |  |
| @actual-app/sync-server | POST | /akahu/transactions | packages/sync-server/src/app-akahu/app-akahu.ts:116 | packages/sync-server/src/app-akahu/app-akahu.ts:115 | /transactions | packages/sync-server/src/app-akahu/app-akahu.ts:55 |  |
| @actual-app/sync-server | GET | /enablebanking/auth_callback | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:129 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:129 | /auth_callback |  |  |
| @actual-app/sync-server | POST | /enablebanking/status | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:238 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:237 | /status | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:205 |  |
| @actual-app/sync-server | POST | /enablebanking/configure | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:252 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:251 | /configure | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:205 |  |
| @actual-app/sync-server | POST | /enablebanking/aspsps | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:321 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:320 | /aspsps | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:205 |  |
| @actual-app/sync-server | POST | /enablebanking/start-auth | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:344 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:343 | /start-auth | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:205 |  |
| @actual-app/sync-server | POST | /enablebanking/complete-auth | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:390 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:389 | /complete-auth | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:205 |  |
| @actual-app/sync-server | POST | /enablebanking/poll-auth | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:453 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:452 | /poll-auth | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:205 |  |
| @actual-app/sync-server | POST | /enablebanking/transactions | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:546 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:545 | /transactions | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:205 |  |
| @actual-app/sync-server | POST | /secret | packages/sync-server/src/app-secrets.js:36 | packages/sync-server/src/app-secrets.js:36 | app.post('/' | packages/sync-server/src/app-secrets.js:17 |  |
| @actual-app/sync-server | DELETE | /secret/:name | packages/sync-server/src/app-secrets.js:83 | packages/sync-server/src/app-secrets.js:83 | /:name | packages/sync-server/src/app-secrets.js:17 |  |
| @actual-app/sync-server | GET | /secret/:name | packages/sync-server/src/app-secrets.js:130 | packages/sync-server/src/app-secrets.js:130 | /:name | packages/sync-server/src/app-secrets.js:17 |  |
| @actual-app/sync-server | ALL | /cors-proxy | packages/sync-server/src/app-cors-proxy.js:124 | packages/sync-server/src/app.ts:76 |  |  | only when corsProxy.enabled |
| @actual-app/sync-server | GET | /admin/owner-created/ | packages/sync-server/src/app-admin.js:20 | packages/sync-server/src/app-admin.js:20 | /owner-created/ |  |  |
| @actual-app/sync-server | GET | /admin/users/ | packages/sync-server/src/app-admin.js:36 | packages/sync-server/src/app-admin.js:36 | /users/ |  |  |
| @actual-app/sync-server | POST | /admin/users | packages/sync-server/src/app-admin.js:47 | packages/sync-server/src/app-admin.js:47 | /users |  |  |
| @actual-app/sync-server | PATCH | /admin/users | packages/sync-server/src/app-admin.js:99 | packages/sync-server/src/app-admin.js:99 | /users |  |  |
| @actual-app/sync-server | DELETE | /admin/users | packages/sync-server/src/app-admin.js:151 | packages/sync-server/src/app-admin.js:151 | /users |  |  |
| @actual-app/sync-server | GET | /admin/access | packages/sync-server/src/app-admin.js:187 | packages/sync-server/src/app-admin.js:187 | /access |  |  |
| @actual-app/sync-server | POST | /admin/access | packages/sync-server/src/app-admin.js:225 | packages/sync-server/src/app-admin.js:225 | /access |  |  |
| @actual-app/sync-server | DELETE | /admin/access | packages/sync-server/src/app-admin.js:280 | packages/sync-server/src/app-admin.js:280 | /access |  |  |
| @actual-app/sync-server | GET | /admin/access/users | packages/sync-server/src/app-admin.js:327 | packages/sync-server/src/app-admin.js:327 | /access/users |  |  |
| @actual-app/sync-server | POST | /admin/access/transfer-ownership/ | packages/sync-server/src/app-admin.js:360 | packages/sync-server/src/app-admin.js:361 | /access/transfer-ownership/ |  |  |
| @actual-app/sync-server | POST | /openid/enable | packages/sync-server/src/app-openid.ts:29 | packages/sync-server/src/app-openid.ts:29 | /enable |  |  |
| @actual-app/sync-server | POST | /openid/disable | packages/sync-server/src/app-openid.ts:48 | packages/sync-server/src/app-openid.ts:48 | /disable |  |  |
| @actual-app/sync-server | POST | /openid/config | packages/sync-server/src/app-openid.ts:67 | packages/sync-server/src/app-openid.ts:67 | /config | packages/sync-server/src/app-openid.ts::openIdConfigRateLimiter |  |
| @actual-app/sync-server | GET | /openid/callback | packages/sync-server/src/app-openid.ts:99 | packages/sync-server/src/app-openid.ts:99 | /callback |  |  |
| @actual-app/sync-server | GET | /mode | packages/sync-server/src/app.ts:82 | packages/sync-server/src/app.ts:82 |  |  |  |
| @actual-app/sync-server | GET | /info | packages/sync-server/src/app.ts:86 | packages/sync-server/src/app.ts:86 |  |  |  |
| @actual-app/sync-server | GET | /health | packages/sync-server/src/app.ts:127 | packages/sync-server/src/app.ts:127 |  |  |  |
| @actual-app/sync-server | GET | /metrics | packages/sync-server/src/app.ts:131 | packages/sync-server/src/app.ts:131 |  |  |  |
| @actual-app/sync-server | GET | /{*splat} | packages/sync-server/src/app.ts:182 | packages/sync-server/src/app.ts:182 | /{*splat} |  | outside development; in development a proxy to http://localhost:3001 answers |
| desktop-electron | GET | /openid-cb | packages/desktop-electron/index.ts:123 | packages/desktop-electron/index.ts:114 | 3010 |  | any path of the local listener on port 3010, with ?token= |

### page

| module | route | template | at | title | also | shell | condition |
| --- | --- | --- | --- | --- | --- | --- | --- |
| @actual-app/web | / | packages/desktop-client/src/components/FinancesApp.tsx | packages/desktop-client/src/components/FinancesApp.tsx:278 | redirect to the start page |  |  |  |
| @actual-app/web | /reports/* | packages/desktop-client/src/components/reports/ReportRouter.tsx | packages/desktop-client/src/components/FinancesApp.tsx:280 | Reports |  |  |  |
| @actual-app/web | /budget | packages/desktop-client/src/components/budget/index.tsx | packages/desktop-client/src/components/FinancesApp.tsx:283 | Budget | narrow: src/components/mobile/budget/BudgetPage.tsx |  |  |
| @actual-app/web | /schedules | packages/desktop-client/src/components/schedules/index.tsx | packages/desktop-client/src/components/FinancesApp.tsx:295 | Schedules | narrow: src/components/mobile/schedules/MobileSchedulesPage.tsx |  |  |
| @actual-app/web | /schedules/:id | packages/desktop-client/src/components/mobile/schedules/MobileScheduleEditPage.tsx | packages/desktop-client/src/components/FinancesApp.tsx:308 |  |  |  |  |
| @actual-app/web | /payees/:id | packages/desktop-client/src/components/mobile/payees/MobilePayeeEditPage.tsx | packages/desktop-client/src/components/FinancesApp.tsx:322 |  |  |  |  |
| @actual-app/web | /rules/:id | packages/desktop-client/src/components/mobile/rules/MobileRuleEditPage.tsx | packages/desktop-client/src/components/FinancesApp.tsx:335 |  |  |  |  |
| @actual-app/web | /bank-sync/account/:accountId/edit | packages/desktop-client/src/components/mobile/banksync/MobileBankSyncAccountEditPage.tsx | packages/desktop-client/src/components/FinancesApp.tsx:348 |  |  |  |  |
| @actual-app/web | /payees | packages/desktop-client/src/components/payees/ManagePayeesPage.tsx | packages/desktop-client/src/components/FinancesApp.tsx:361 | Payees | narrow: src/components/mobile/payees/MobilePayeesPage.tsx |  |  |
| @actual-app/web | /tags/:id | packages/desktop-client/src/components/mobile/tags/MobileTagEditPage.tsx | packages/desktop-client/src/components/FinancesApp.tsx:374 |  |  |  |  |
| @actual-app/web | /tags | packages/desktop-client/src/components/tags/ManageTagsPage.tsx | packages/desktop-client/src/components/FinancesApp.tsx:387 | Tags |  |  |  |
| @actual-app/web | /rules | packages/desktop-client/src/components/ManageRulesPage.tsx | packages/desktop-client/src/components/FinancesApp.tsx:400 | Rules | narrow: src/components/mobile/rules/MobileRulesPage.tsx |  |  |
| @actual-app/web | /bank-sync | packages/desktop-client/src/components/banksync/index.tsx | packages/desktop-client/src/components/FinancesApp.tsx:413 | Bank Sync | narrow: src/components/mobile/banksync/MobileBankSyncPage.tsx |  |  |
| @actual-app/web | /notifications | packages/desktop-client/src/components/news/NotificationsPage.tsx | packages/desktop-client/src/components/FinancesApp.tsx:426 | Notifications |  |  |  |
| @actual-app/web | /settings | packages/desktop-client/src/components/settings/index.tsx | packages/desktop-client/src/components/FinancesApp.tsx:429 | Settings |  |  |  |
| @actual-app/web | /settings/general | packages/desktop-client/src/components/settings/index.tsx | packages/desktop-client/src/components/FinancesApp.tsx:431 | General |  |  |  |
| @actual-app/web | /settings/schedules | packages/desktop-client/src/components/schedules/index.tsx | packages/desktop-client/src/components/FinancesApp.tsx:433 | Schedules |  |  |  |
| @actual-app/web | /settings/payees | packages/desktop-client/src/components/payees/ManagePayeesPage.tsx | packages/desktop-client/src/components/FinancesApp.tsx:446 | Payees |  |  |  |
| @actual-app/web | /settings/tags | packages/desktop-client/src/components/tags/ManageTagsPage.tsx | packages/desktop-client/src/components/FinancesApp.tsx:459 | Tags |  |  |  |
| @actual-app/web | /settings/rules | packages/desktop-client/src/components/ManageRulesPage.tsx | packages/desktop-client/src/components/FinancesApp.tsx:472 | Rules |  |  |  |
| @actual-app/web | /settings/bank-sync | packages/desktop-client/src/components/banksync/index.tsx | packages/desktop-client/src/components/FinancesApp.tsx:485 | Bank Sync |  |  |  |
| @actual-app/web | /settings/advanced | packages/desktop-client/src/components/settings/index.tsx | packages/desktop-client/src/components/FinancesApp.tsx:497 | Advanced |  |  |  |
| @actual-app/web | /settings/experimental | packages/desktop-client/src/components/settings/index.tsx | packages/desktop-client/src/components/FinancesApp.tsx:499 | Experimental |  |  |  |
| @actual-app/web | /gocardless/link | packages/desktop-client/src/components/gocardless/GoCardlessLink.tsx | packages/desktop-client/src/components/FinancesApp.tsx:505 |  |  |  |  |
| @actual-app/web | /enablebanking/auth_callback | packages/desktop-client/src/components/EnableBankingCallback.tsx | packages/desktop-client/src/components/FinancesApp.tsx:514 |  |  |  |  |
| @actual-app/web | /accounts | packages/desktop-client/src/components/accounts/Account.tsx | packages/desktop-client/src/components/FinancesApp.tsx:519 |  | narrow: src/components/mobile/accounts/AccountsPage.tsx |  |  |
| @actual-app/web | /accounts/:id | packages/desktop-client/src/components/accounts/Account.tsx | packages/desktop-client/src/components/FinancesApp.tsx:531 |  | narrow: src/components/mobile/accounts/AccountPage.tsx |  |  |
| @actual-app/web | /transactions/:transactionId | packages/desktop-client/src/components/mobile/transactions/TransactionEdit.tsx | packages/desktop-client/src/components/FinancesApp.tsx:543 |  |  |  |  |
| @actual-app/web | /categories/:id | packages/desktop-client/src/components/accounts/Account.tsx | packages/desktop-client/src/components/FinancesApp.tsx:557 |  | narrow: src/components/mobile/budget/CategoryPage.tsx |  |  |
| @actual-app/web | /user-directory | packages/desktop-client/src/components/admin/UserDirectory/UserDirectoryPage.tsx | packages/desktop-client/src/components/FinancesApp.tsx:569 | User Directory |  |  |  |
| @actual-app/web | /user-access | packages/desktop-client/src/components/admin/UserAccess/UserAccessPage.tsx | packages/desktop-client/src/components/FinancesApp.tsx:580 | User Access |  |  |  |
| @actual-app/web | /* | packages/desktop-client/src/components/FinancesApp.tsx | packages/desktop-client/src/components/FinancesApp.tsx:591 | redirect to the start page |  |  |  |
| @actual-app/web | /config-server | packages/desktop-client/src/components/manager/ConfigServer.tsx | packages/desktop-client/src/components/manager/ManagementApp.tsx:193 |  |  | ManagementApp |  |
| @actual-app/web | /change-password | packages/desktop-client/src/components/manager/subscribe/ChangePassword.tsx | packages/desktop-client/src/components/manager/ManagementApp.tsx:139 |  |  | ManagementApp |  |
| @actual-app/web | / | packages/desktop-client/src/components/manager/BudgetFileSelection.tsx | packages/desktop-client/src/components/manager/ManagementApp.tsx:141 |  | src/components/manager/WelcomeScreen.tsx when there is no file | ManagementApp |  |
| @actual-app/web | /user-directory | packages/desktop-client/src/components/admin/UserDirectory/UserDirectoryPage.tsx | packages/desktop-client/src/components/manager/ManagementApp.tsx:148 |  |  | ManagementApp |  |
| @actual-app/web | /login | packages/desktop-client/src/components/manager/subscribe/Login.tsx | packages/desktop-client/src/components/manager/ManagementApp.tsx:190 |  |  | ManagementApp |  |
| @actual-app/web | /openid-cb | packages/desktop-client/src/components/manager/subscribe/OpenIdCallback.ts | packages/desktop-client/src/components/manager/ManagementApp.tsx:191 |  |  | ManagementApp |  |
| @actual-app/web | /error | packages/desktop-client/src/components/manager/subscribe/Error.tsx | packages/desktop-client/src/components/manager/ManagementApp.tsx:192 |  |  | ManagementApp |  |
| @actual-app/web | /bootstrap | packages/desktop-client/src/components/manager/subscribe/Bootstrap.tsx | packages/desktop-client/src/components/manager/ManagementApp.tsx:194 | Welcome to Actual! |  | ManagementApp |  |
| @actual-app/web | /userdirectory | packages/desktop-client/src/components/admin/UserDirectory/UserDirectoryPage.tsx | packages/desktop-client/src/components/manager/ManagementApp.tsx:197 |  |  | ManagementApp |  |
| @actual-app/web | /reports | packages/desktop-client/src/components/reports/ReportsDashboardRouter.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:43 |  |  |  |  |
| @actual-app/web | /reports/:dashboardId | packages/desktop-client/src/components/reports/ReportsDashboardRouter.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:44 |  |  |  |  |
| @actual-app/web | /reports/net-worth | packages/desktop-client/src/components/reports/reports/NetWorth.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:46 | Net Worth |  |  |  |
| @actual-app/web | /reports/net-worth/:id | packages/desktop-client/src/components/reports/reports/NetWorth.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:54 | Net Worth |  |  |  |
| @actual-app/web | /reports/crossover | packages/desktop-client/src/components/reports/reports/Crossover.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:62 | Crossover Point |  |  |  |
| @actual-app/web | /reports/crossover/:id | packages/desktop-client/src/components/reports/reports/Crossover.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:70 | Crossover Point |  |  |  |
| @actual-app/web | /reports/age-of-money | packages/desktop-client/src/components/reports/reports/AgeOfMoney.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:78 | Age of Money |  |  |  |
| @actual-app/web | /reports/age-of-money/:id | packages/desktop-client/src/components/reports/reports/AgeOfMoney.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:86 | Age of Money |  |  |  |
| @actual-app/web | /reports/cash-flow | packages/desktop-client/src/components/reports/reports/CashFlow.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:94 | Cash Flow |  |  |  |
| @actual-app/web | /reports/cash-flow/:id | packages/desktop-client/src/components/reports/reports/CashFlow.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:102 | Cash Flow |  |  |  |
| @actual-app/web | /reports/custom | packages/desktop-client/src/components/reports/reports/CustomReport.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:110 | Custom Report |  |  |  |
| @actual-app/web | /reports/custom/:id | packages/desktop-client/src/components/reports/reports/CustomReport.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:118 | Custom Report |  |  |  |
| @actual-app/web | /reports/spending | packages/desktop-client/src/components/reports/reports/Spending.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:126 |  |  |  |  |
| @actual-app/web | /reports/spending/:id | packages/desktop-client/src/components/reports/reports/Spending.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:134 |  |  |  |  |
| @actual-app/web | /reports/budget-analysis | packages/desktop-client/src/components/reports/reports/BudgetAnalysis.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:144 | Budget Analysis |  |  | feature flag |
| @actual-app/web | /reports/budget-analysis/:id | packages/desktop-client/src/components/reports/reports/BudgetAnalysis.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:152 | Budget Analysis |  |  | feature flag |
| @actual-app/web | /reports/summary | packages/desktop-client/src/components/reports/reports/Summary.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:162 | Summary |  |  |  |
| @actual-app/web | /reports/summary/:id | packages/desktop-client/src/components/reports/reports/Summary.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:170 | Summary |  |  |  |
| @actual-app/web | /reports/calendar | packages/desktop-client/src/components/reports/reports/Calendar.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:178 |  |  |  |  |
| @actual-app/web | /reports/calendar/:id | packages/desktop-client/src/components/reports/reports/Calendar.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:186 |  |  |  |  |
| @actual-app/web | /reports/formula | packages/desktop-client/src/components/reports/reports/Formula.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:194 |  |  |  |  |
| @actual-app/web | /reports/formula/:id | packages/desktop-client/src/components/reports/reports/Formula.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:202 |  |  |  |  |
| @actual-app/web | /reports/forecast | packages/desktop-client/src/components/reports/reports/BalanceForecast.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:212 |  |  |  | feature flag |
| @actual-app/web | /reports/forecast/:id | packages/desktop-client/src/components/reports/reports/BalanceForecast.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:220 |  |  |  | feature flag |
| @actual-app/web | /reports/monte-carlo | packages/desktop-client/src/components/reports/reports/monte-carlo/MonteCarlo.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:232 |  |  |  | feature flag |
| @actual-app/web | /reports/monte-carlo/:id | packages/desktop-client/src/components/reports/reports/monte-carlo/MonteCarlo.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:240 |  |  |  | feature flag |
| @actual-app/web | /reports/sankey | packages/desktop-client/src/components/reports/reports/Sankey.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:252 | Sankey |  |  | feature flag |
| @actual-app/web | /reports/sankey/:id | packages/desktop-client/src/components/reports/reports/Sankey.tsx | packages/desktop-client/src/components/reports/ReportRouter.tsx:260 | Sankey |  |  | feature flag |
| docs | / | packages/docs/src/pages/index.jsx |  | Actual Budget |  |  |  |
| docs | /download | packages/docs/src/pages/download.md | packages/docs/docusaurus.config.js:117 |  |  |  |  |
| docs | /docs/* | packages/docs/docs | packages/docs/docusaurus.config.js:52 |  |  |  |  |
| docs | /blog/* | packages/docs/blog | packages/docs/docusaurus.config.js:56 |  |  |  |  |

### message

| kind | module | message | at |
| --- | --- | --- | --- |
|  | @actual-app/core | undo | packages/loot-core/src/server/main.ts:55 |
|  | @actual-app/core | redo | packages/loot-core/src/server/main.ts:59 |
|  | @actual-app/core | make-filters-from-conditions | packages/loot-core/src/server/main.ts:63 |
|  | @actual-app/core | query | packages/loot-core/src/server/main.ts:70 |
|  | @actual-app/core | get-server-version | packages/loot-core/src/server/main.ts:78 |
|  | @actual-app/core | get-server-url | packages/loot-core/src/server/main.ts:96 |
|  | @actual-app/core | set-server-url | packages/loot-core/src/server/main.ts:100 |
|  | @actual-app/core | app-focused | packages/loot-core/src/server/main.ts:123 |
|  | @actual-app/core | account-groups-get | packages/loot-core/src/server/account-groups/app.ts:16 |
|  | @actual-app/core | account-group-create | packages/loot-core/src/server/account-groups/app.ts:17 |
|  | @actual-app/core | account-group-update | packages/loot-core/src/server/account-groups/app.ts:18 |
|  | @actual-app/core | account-group-delete | packages/loot-core/src/server/account-groups/app.ts:19 |
|  | @actual-app/core | account-group-move | packages/loot-core/src/server/account-groups/app.ts:20 |
|  | @actual-app/core | account-update | packages/loot-core/src/server/accounts/app.ts:1795 |
|  | @actual-app/core | accounts-get | packages/loot-core/src/server/accounts/app.ts:1796 |
|  | @actual-app/core | account-balance | packages/loot-core/src/server/accounts/app.ts:1797 |
|  | @actual-app/core | account-properties | packages/loot-core/src/server/accounts/app.ts:1798 |
|  | @actual-app/core | gocardless-accounts-link | packages/loot-core/src/server/accounts/app.ts:1799 |
|  | @actual-app/core | simplefin-accounts-link | packages/loot-core/src/server/accounts/app.ts:1800 |
|  | @actual-app/core | pluggyai-accounts-link | packages/loot-core/src/server/accounts/app.ts:1801 |
|  | @actual-app/core | akahu-accounts-link | packages/loot-core/src/server/accounts/app.ts:1802 |
|  | @actual-app/core | enablebanking-accounts-link | packages/loot-core/src/server/accounts/app.ts:1803 |
|  | @actual-app/core | account-create | packages/loot-core/src/server/accounts/app.ts:1804 |
|  | @actual-app/core | account-close | packages/loot-core/src/server/accounts/app.ts:1805 |
|  | @actual-app/core | account-reopen | packages/loot-core/src/server/accounts/app.ts:1806 |
|  | @actual-app/core | account-move | packages/loot-core/src/server/accounts/app.ts:1807 |
|  | @actual-app/core | secret-set | packages/loot-core/src/server/accounts/app.ts:1808 |
|  | @actual-app/core | secret-check | packages/loot-core/src/server/accounts/app.ts:1809 |
|  | @actual-app/core | gocardless-poll-web-token | packages/loot-core/src/server/accounts/app.ts:1810 |
|  | @actual-app/core | gocardless-poll-web-token-stop | packages/loot-core/src/server/accounts/app.ts:1811 |
|  | @actual-app/core | gocardless-status | packages/loot-core/src/server/accounts/app.ts:1812 |
|  | @actual-app/core | simplefin-status | packages/loot-core/src/server/accounts/app.ts:1813 |
|  | @actual-app/core | pluggyai-status | packages/loot-core/src/server/accounts/app.ts:1814 |
|  | @actual-app/core | akahu-status | packages/loot-core/src/server/accounts/app.ts:1815 |
|  | @actual-app/core | enablebanking-status | packages/loot-core/src/server/accounts/app.ts:1816 |
|  | @actual-app/core | enablebanking-aspsps | packages/loot-core/src/server/accounts/app.ts:1817 |
|  | @actual-app/core | enablebanking-start-auth | packages/loot-core/src/server/accounts/app.ts:1818 |
|  | @actual-app/core | enablebanking-complete-auth | packages/loot-core/src/server/accounts/app.ts:1819 |
|  | @actual-app/core | enablebanking-poll-auth | packages/loot-core/src/server/accounts/app.ts:1820 |
|  | @actual-app/core | enablebanking-poll-auth-stop | packages/loot-core/src/server/accounts/app.ts:1821 |
|  | @actual-app/core | enablebanking-configure | packages/loot-core/src/server/accounts/app.ts:1822 |
|  | @actual-app/core | simplefin-accounts | packages/loot-core/src/server/accounts/app.ts:1823 |
|  | @actual-app/core | pluggyai-accounts | packages/loot-core/src/server/accounts/app.ts:1824 |
|  | @actual-app/core | akahu-accounts | packages/loot-core/src/server/accounts/app.ts:1825 |
|  | @actual-app/core | gocardless-get-banks | packages/loot-core/src/server/accounts/app.ts:1826 |
|  | @actual-app/core | gocardless-create-web-token | packages/loot-core/src/server/accounts/app.ts:1827 |
|  | @actual-app/core | accounts-bank-sync | packages/loot-core/src/server/accounts/app.ts:1828 |
|  | @actual-app/core | simplefin-batch-sync | packages/loot-core/src/server/accounts/app.ts:1829 |
|  | @actual-app/core | transactions-import | packages/loot-core/src/server/accounts/app.ts:1830 |
|  | @actual-app/core | account-unlink | packages/loot-core/src/server/accounts/app.ts:1831 |
|  | @actual-app/core | users-get | packages/loot-core/src/server/admin/app.ts:27 |
|  | @actual-app/core | user-delete-all | packages/loot-core/src/server/admin/app.ts:28 |
|  | @actual-app/core | user-add | packages/loot-core/src/server/admin/app.ts:29 |
|  | @actual-app/core | user-update | packages/loot-core/src/server/admin/app.ts:30 |
|  | @actual-app/core | access-add | packages/loot-core/src/server/admin/app.ts:31 |
|  | @actual-app/core | access-delete-all | packages/loot-core/src/server/admin/app.ts:32 |
|  | @actual-app/core | access-get-available-users | packages/loot-core/src/server/admin/app.ts:33 |
|  | @actual-app/core | transfer-ownership | packages/loot-core/src/server/admin/app.ts:34 |
|  | @actual-app/core | owner-created | packages/loot-core/src/server/admin/app.ts:35 |
|  | @actual-app/core | api-keys-list | packages/loot-core/src/server/auth/app.ts:31 |
|  | @actual-app/core | api-keys-create | packages/loot-core/src/server/auth/app.ts:32 |
|  | @actual-app/core | api-keys-revoke | packages/loot-core/src/server/auth/app.ts:33 |
|  | @actual-app/core | get-did-bootstrap | packages/loot-core/src/server/auth/app.ts:34 |
|  | @actual-app/core | subscribe-needs-bootstrap | packages/loot-core/src/server/auth/app.ts:35 |
|  | @actual-app/core | subscribe-bootstrap | packages/loot-core/src/server/auth/app.ts:36 |
|  | @actual-app/core | subscribe-get-login-methods | packages/loot-core/src/server/auth/app.ts:37 |
|  | @actual-app/core | subscribe-get-user | packages/loot-core/src/server/auth/app.ts:38 |
|  | @actual-app/core | subscribe-change-password | packages/loot-core/src/server/auth/app.ts:39 |
|  | @actual-app/core | subscribe-sign-in | packages/loot-core/src/server/auth/app.ts:40 |
|  | @actual-app/core | subscribe-sign-out | packages/loot-core/src/server/auth/app.ts:41 |
|  | @actual-app/core | subscribe-set-token | packages/loot-core/src/server/auth/app.ts:42 |
|  | @actual-app/core | enable-openid | packages/loot-core/src/server/auth/app.ts:43 |
|  | @actual-app/core | get-openid-config | packages/loot-core/src/server/auth/app.ts:44 |
|  | @actual-app/core | enable-password | packages/loot-core/src/server/auth/app.ts:45 |
|  | @actual-app/core | budget/budget-amount | packages/loot-core/src/server/budget/app.ts:74 |
|  | @actual-app/core | budget/copy-previous-month | packages/loot-core/src/server/budget/app.ts:76 |
|  | @actual-app/core | budget/copy-single-month | packages/loot-core/src/server/budget/app.ts:80 |
|  | @actual-app/core | budget/set-zero | packages/loot-core/src/server/budget/app.ts:83 |
|  | @actual-app/core | budget/set-3month-avg | packages/loot-core/src/server/budget/app.ts:84 |
|  | @actual-app/core | budget/set-6month-avg | packages/loot-core/src/server/budget/app.ts:85 |
|  | @actual-app/core | budget/set-12month-avg | packages/loot-core/src/server/budget/app.ts:86 |
|  | @actual-app/core | budget/set-n-month-avg | packages/loot-core/src/server/budget/app.ts:87 |
|  | @actual-app/core | budget/check-templates | packages/loot-core/src/server/budget/app.ts:89 |
|  | @actual-app/core | budget/apply-goal-template | packages/loot-core/src/server/budget/app.ts:93 |
|  | @actual-app/core | budget/apply-multiple-templates | packages/loot-core/src/server/budget/app.ts:97 |
|  | @actual-app/core | budget/overwrite-goal-template | packages/loot-core/src/server/budget/app.ts:101 |
|  | @actual-app/core | budget/apply-single-template | packages/loot-core/src/server/budget/app.ts:105 |
|  | @actual-app/core | budget/cleanup-goal-template | packages/loot-core/src/server/budget/app.ts:109 |
|  | @actual-app/core | budget/hold-for-next-month | packages/loot-core/src/server/budget/app.ts:113 |
|  | @actual-app/core | budget/reset-hold | packages/loot-core/src/server/budget/app.ts:116 |
|  | @actual-app/core | budget/cover-overspending | packages/loot-core/src/server/budget/app.ts:118 |
|  | @actual-app/core | budget/transfer-available | packages/loot-core/src/server/budget/app.ts:122 |
|  | @actual-app/core | budget/cover-overbudgeted | packages/loot-core/src/server/budget/app.ts:126 |
|  | @actual-app/core | budget/transfer-category | packages/loot-core/src/server/budget/app.ts:130 |
|  | @actual-app/core | budget/copy-until-year-end | packages/loot-core/src/server/budget/app.ts:134 |
|  | @actual-app/core | budget/set-carryover | packages/loot-core/src/server/budget/app.ts:138 |
|  | @actual-app/core | budget/reset-income-carryover | packages/loot-core/src/server/budget/app.ts:142 |
|  | @actual-app/core | get-categories | packages/loot-core/src/server/budget/app.ts:145 |
|  | @actual-app/core | get-budget-bounds | packages/loot-core/src/server/budget/app.ts:146 |
|  | @actual-app/core | envelope-budget-month | packages/loot-core/src/server/budget/app.ts:147 |
|  | @actual-app/core | tracking-budget-month | packages/loot-core/src/server/budget/app.ts:148 |
|  | @actual-app/core | category-create | packages/loot-core/src/server/budget/app.ts:149 |
|  | @actual-app/core | category-update | packages/loot-core/src/server/budget/app.ts:150 |
|  | @actual-app/core | category-move | packages/loot-core/src/server/budget/app.ts:151 |
|  | @actual-app/core | categories-sort | packages/loot-core/src/server/budget/app.ts:152 |
|  | @actual-app/core | category-delete | packages/loot-core/src/server/budget/app.ts:153 |
|  | @actual-app/core | get-category-groups | packages/loot-core/src/server/budget/app.ts:154 |
|  | @actual-app/core | category-group-create | packages/loot-core/src/server/budget/app.ts:155 |
|  | @actual-app/core | category-group-update | packages/loot-core/src/server/budget/app.ts:156 |
|  | @actual-app/core | category-group-move | packages/loot-core/src/server/budget/app.ts:157 |
|  | @actual-app/core | category-group-delete | packages/loot-core/src/server/budget/app.ts:158 |
|  | @actual-app/core | must-category-transfer | packages/loot-core/src/server/budget/app.ts:159 |
|  | @actual-app/core | budget/get-category-automations | packages/loot-core/src/server/budget/app.ts:162 |
|  | @actual-app/core | budget/set-category-automations | packages/loot-core/src/server/budget/app.ts:166 |
|  | @actual-app/core | budget/dry-run-category-template | packages/loot-core/src/server/budget/app.ts:170 |
|  | @actual-app/core | budget/store-note-templates | packages/loot-core/src/server/budget/app.ts:174 |
|  | @actual-app/core | budget/store-note-cleanups | packages/loot-core/src/server/budget/app.ts:177 |
|  | @actual-app/core | budget/render-note-templates | packages/loot-core/src/server/budget/app.ts:178 |
|  | @actual-app/core | budget/create-cleanup-group | packages/loot-core/src/server/budget/app.ts:180 |
|  | @actual-app/core | validate-budget-name | packages/loot-core/src/server/budgetfiles/app.ts:86 |
|  | @actual-app/core | unique-budget-name | packages/loot-core/src/server/budgetfiles/app.ts:87 |
|  | @actual-app/core | get-budgets | packages/loot-core/src/server/budgetfiles/app.ts:88 |
|  | @actual-app/core | get-remote-files | packages/loot-core/src/server/budgetfiles/app.ts:89 |
|  | @actual-app/core | reset-budget-cache | packages/loot-core/src/server/budgetfiles/app.ts:90 |
|  | @actual-app/core | upload-budget | packages/loot-core/src/server/budgetfiles/app.ts:91 |
|  | @actual-app/core | download-budget | packages/loot-core/src/server/budgetfiles/app.ts:92 |
|  | @actual-app/core | sync-budget | packages/loot-core/src/server/budgetfiles/app.ts:93 |
|  | @actual-app/core | load-budget | packages/loot-core/src/server/budgetfiles/app.ts:94 |
|  | @actual-app/core | create-demo-budget | packages/loot-core/src/server/budgetfiles/app.ts:95 |
|  | @actual-app/core | close-budget | packages/loot-core/src/server/budgetfiles/app.ts:96 |
|  | @actual-app/core | delete-budget | packages/loot-core/src/server/budgetfiles/app.ts:97 |
|  | @actual-app/core | duplicate-budget | packages/loot-core/src/server/budgetfiles/app.ts:98 |
|  | @actual-app/core | create-budget | packages/loot-core/src/server/budgetfiles/app.ts:99 |
|  | @actual-app/core | import-budget | packages/loot-core/src/server/budgetfiles/app.ts:100 |
|  | @actual-app/core | export-budget | packages/loot-core/src/server/budgetfiles/app.ts:101 |
|  | @actual-app/core | upload-file-web | packages/loot-core/src/server/budgetfiles/app.ts:102 |
|  | @actual-app/core | backups-get | packages/loot-core/src/server/budgetfiles/app.ts:103 |
|  | @actual-app/core | backup-load | packages/loot-core/src/server/budgetfiles/app.ts:104 |
|  | @actual-app/core | backup-make | packages/loot-core/src/server/budgetfiles/app.ts:105 |
|  | @actual-app/core | get-last-opened-backup | packages/loot-core/src/server/budgetfiles/app.ts:106 |
|  | @actual-app/core | dashboard-get-pages | packages/loot-core/src/server/dashboard/app.ts:461 |
|  | @actual-app/core | dashboard-get-widgets | packages/loot-core/src/server/dashboard/app.ts:462 |
|  | @actual-app/core | dashboard-create | packages/loot-core/src/server/dashboard/app.ts:463 |
|  | @actual-app/core | dashboard-delete | packages/loot-core/src/server/dashboard/app.ts:464 |
|  | @actual-app/core | dashboard-rename | packages/loot-core/src/server/dashboard/app.ts:465 |
|  | @actual-app/core | dashboard-move | packages/loot-core/src/server/dashboard/app.ts:466 |
|  | @actual-app/core | dashboard-update | packages/loot-core/src/server/dashboard/app.ts:467 |
|  | @actual-app/core | dashboard-update-widget | packages/loot-core/src/server/dashboard/app.ts:468 |
|  | @actual-app/core | dashboard-reset | packages/loot-core/src/server/dashboard/app.ts:469 |
|  | @actual-app/core | dashboard-add-widget | packages/loot-core/src/server/dashboard/app.ts:470 |
|  | @actual-app/core | dashboard-remove-widget | packages/loot-core/src/server/dashboard/app.ts:471 |
|  | @actual-app/core | dashboard-copy-widget | packages/loot-core/src/server/dashboard/app.ts:472 |
|  | @actual-app/core | dashboard-import | packages/loot-core/src/server/dashboard/app.ts:473 |
|  | @actual-app/core | key-make | packages/loot-core/src/server/encryption/app.ts:20 |
|  | @actual-app/core | key-test | packages/loot-core/src/server/encryption/app.ts:21 |
|  | @actual-app/core | filter-create | packages/loot-core/src/server/filters/app.ts:189 |
|  | @actual-app/core | filter-update | packages/loot-core/src/server/filters/app.ts:190 |
|  | @actual-app/core | filter-delete | packages/loot-core/src/server/filters/app.ts:191 |
|  | @actual-app/core | forecast/generate | packages/loot-core/src/server/forecast/app.ts:187 |
|  | @actual-app/core | formula-load-user-preferences | packages/loot-core/src/server/formulas/app.ts:10 |
|  | @actual-app/core | notes-save | packages/loot-core/src/server/notes/app.ts:14 |
|  | @actual-app/core | notes-save-undoable | packages/loot-core/src/server/notes/app.ts:15 |
|  | @actual-app/core | notes-get | packages/loot-core/src/server/notes/app.ts:16 |
|  | @actual-app/core | payee-create | packages/loot-core/src/server/payees/app.ts:34 |
|  | @actual-app/core | common-payees-get | packages/loot-core/src/server/payees/app.ts:35 |
|  | @actual-app/core | payees-get | packages/loot-core/src/server/payees/app.ts:36 |
|  | @actual-app/core | payees-get-orphaned | packages/loot-core/src/server/payees/app.ts:37 |
|  | @actual-app/core | payees-get-rule-counts | packages/loot-core/src/server/payees/app.ts:38 |
|  | @actual-app/core | payees-merge | packages/loot-core/src/server/payees/app.ts:40 |
|  | @actual-app/core | payees-batch-change | packages/loot-core/src/server/payees/app.ts:48 |
|  | @actual-app/core | payees-check-orphaned | packages/loot-core/src/server/payees/app.ts:49 |
|  | @actual-app/core | payees-get-rules | packages/loot-core/src/server/payees/app.ts:50 |
|  | @actual-app/core | payee-location-create | packages/loot-core/src/server/payees/app.ts:51 |
|  | @actual-app/core | payee-locations-get | packages/loot-core/src/server/payees/app.ts:52 |
|  | @actual-app/core | payee-location-delete | packages/loot-core/src/server/payees/app.ts:53 |
|  | @actual-app/core | payees-get-nearby | packages/loot-core/src/server/payees/app.ts:54 |
|  | @actual-app/core | preferences/save | packages/loot-core/src/server/preferences/app.ts:39 |
|  | @actual-app/core | preferences/get | packages/loot-core/src/server/preferences/app.ts:40 |
|  | @actual-app/core | save-global-prefs | packages/loot-core/src/server/preferences/app.ts:41 |
|  | @actual-app/core | load-global-prefs | packages/loot-core/src/server/preferences/app.ts:42 |
|  | @actual-app/core | save-prefs | packages/loot-core/src/server/preferences/app.ts:43 |
|  | @actual-app/core | load-prefs | packages/loot-core/src/server/preferences/app.ts:44 |
|  | @actual-app/core | save-server-prefs | packages/loot-core/src/server/preferences/app.ts:45 |
|  | @actual-app/core | report/get | packages/loot-core/src/server/reports/app.ts:206 |
|  | @actual-app/core | report/create | packages/loot-core/src/server/reports/app.ts:207 |
|  | @actual-app/core | report/update | packages/loot-core/src/server/reports/app.ts:208 |
|  | @actual-app/core | report/delete | packages/loot-core/src/server/reports/app.ts:209 |
|  | @actual-app/core | rule-validate | packages/loot-core/src/server/rules/app.ts:87 |
|  | @actual-app/core | rule-add | packages/loot-core/src/server/rules/app.ts:88 |
|  | @actual-app/core | rule-update | packages/loot-core/src/server/rules/app.ts:89 |
|  | @actual-app/core | rule-delete | packages/loot-core/src/server/rules/app.ts:90 |
|  | @actual-app/core | rule-delete-all | packages/loot-core/src/server/rules/app.ts:91 |
|  | @actual-app/core | rule-apply-actions | packages/loot-core/src/server/rules/app.ts:92 |
|  | @actual-app/core | rule-add-payee-rename | packages/loot-core/src/server/rules/app.ts:93 |
|  | @actual-app/core | rules-get | packages/loot-core/src/server/rules/app.ts:94 |
|  | @actual-app/core | rule-get | packages/loot-core/src/server/rules/app.ts:95 |
|  | @actual-app/core | rules-run | packages/loot-core/src/server/rules/app.ts:96 |
|  | @actual-app/core | schedule/create | packages/loot-core/src/server/schedules/app.ts:852 |
|  | @actual-app/core | schedule/update | packages/loot-core/src/server/schedules/app.ts:853 |
|  | @actual-app/core | schedule/delete | packages/loot-core/src/server/schedules/app.ts:854 |
|  | @actual-app/core | schedule/move | packages/loot-core/src/server/schedules/app.ts:855 |
|  | @actual-app/core | schedule/skip-next-date | packages/loot-core/src/server/schedules/app.ts:856 |
|  | @actual-app/core | schedule/post-transaction | packages/loot-core/src/server/schedules/app.ts:858 |
|  | @actual-app/core | schedule/force-run-service | packages/loot-core/src/server/schedules/app.ts:862 |
|  | @actual-app/core | schedule/discover | packages/loot-core/src/server/schedules/app.ts:865 |
|  | @actual-app/core | schedule/get-upcoming-dates | packages/loot-core/src/server/schedules/app.ts:866 |
|  | @actual-app/core | get-cell | packages/loot-core/src/server/spreadsheet/app.ts:15 |
|  | @actual-app/core | get-cell-names | packages/loot-core/src/server/spreadsheet/app.ts:16 |
|  | @actual-app/core | create-query | packages/loot-core/src/server/spreadsheet/app.ts:17 |
|  | @actual-app/core | storage-flush | packages/loot-core/src/server/storage/app.ts:18 |
|  | @actual-app/core | storage-release | packages/loot-core/src/server/storage/app.ts:19 |
|  | @actual-app/core | storage-resume | packages/loot-core/src/server/storage/app.ts:20 |
|  | @actual-app/core | storage-info | packages/loot-core/src/server/storage/app.ts:21 |
|  | @actual-app/core | storage-revert | packages/loot-core/src/server/storage/app.ts:22 |
|  | @actual-app/core | sync | packages/loot-core/src/server/sync/app.ts:15 |
|  | @actual-app/core | sync-reset | packages/loot-core/src/server/sync/app.ts:16 |
|  | @actual-app/core | sync-repair | packages/loot-core/src/server/sync/app.ts:17 |
|  | @actual-app/core | tags-get | packages/loot-core/src/server/tags/app.ts:22 |
|  | @actual-app/core | tags-create | packages/loot-core/src/server/tags/app.ts:23 |
|  | @actual-app/core | tags-delete | packages/loot-core/src/server/tags/app.ts:24 |
|  | @actual-app/core | tags-delete-all | packages/loot-core/src/server/tags/app.ts:25 |
|  | @actual-app/core | tags-hide-all | packages/loot-core/src/server/tags/app.ts:26 |
|  | @actual-app/core | tags-unhide-all | packages/loot-core/src/server/tags/app.ts:27 |
|  | @actual-app/core | tags-update | packages/loot-core/src/server/tags/app.ts:28 |
|  | @actual-app/core | tags-rename | packages/loot-core/src/server/tags/app.ts:29 |
|  | @actual-app/core | tags-discover | packages/loot-core/src/server/tags/app.ts:30 |
|  | @actual-app/core | tools/fix-split-transactions | packages/loot-core/src/server/tools/app.ts:16 |
|  | @actual-app/core | transactions-batch-update | packages/loot-core/src/server/transactions/app.ts:156 |
|  | @actual-app/core | transactions-merge | packages/loot-core/src/server/transactions/app.ts:159 |
|  | @actual-app/core | transaction-add | packages/loot-core/src/server/transactions/app.ts:161 |
|  | @actual-app/core | transaction-update | packages/loot-core/src/server/transactions/app.ts:162 |
|  | @actual-app/core | transaction-delete | packages/loot-core/src/server/transactions/app.ts:163 |
|  | @actual-app/core | transaction-move | packages/loot-core/src/server/transactions/app.ts:164 |
|  | @actual-app/core | transactions-parse-file | packages/loot-core/src/server/transactions/app.ts:165 |
|  | @actual-app/core | transactions-export | packages/loot-core/src/server/transactions/app.ts:166 |
|  | @actual-app/core | transactions-export-query | packages/loot-core/src/server/transactions/app.ts:167 |
|  | @actual-app/core | get-earliest-transaction | packages/loot-core/src/server/transactions/app.ts:168 |
|  | @actual-app/core | get-latest-transaction | packages/loot-core/src/server/transactions/app.ts:169 |
|  | @actual-app/api | api-browser/init | packages/api/browser-worker.ts:72 |
| api_message | @actual-app/core | api/batch-budget-start | packages/loot-core/src/server/api.ts:200 |
| api_message | @actual-app/core | api/batch-budget-end | packages/loot-core/src/server/api.ts:223 |
| api_message | @actual-app/core | api/load-budget | packages/loot-core/src/server/api.ts:232 |
| api_message | @actual-app/core | api/download-budget | packages/loot-core/src/server/api.ts:249 |
| api_message | @actual-app/core | api/get-budgets | packages/loot-core/src/server/api.ts:336 |
| api_message | @actual-app/core | api/sync | packages/loot-core/src/server/api.ts:345 |
| api_message | @actual-app/core | api/bank-sync | packages/loot-core/src/server/api.ts:356 |
| api_message | @actual-app/core | api/start-import | packages/loot-core/src/server/api.ts:419 |
| api_message | @actual-app/core | api/finish-import | packages/loot-core/src/server/api.ts:437 |
| api_message | @actual-app/core | api/abort-import | packages/loot-core/src/server/api.ts:460 |
| api_message | @actual-app/core | api/query | packages/loot-core/src/server/api.ts:474 |
| api_message | @actual-app/core | api/budget-months | packages/loot-core/src/server/api.ts:479 |
| api_message | @actual-app/core | api/budget-month | packages/loot-core/src/server/api.ts:485 |
| api_message | @actual-app/core | api/budget-set-amount | packages/loot-core/src/server/api.ts:562 |
| api_message | @actual-app/core | api/budget-set-carryover | packages/loot-core/src/server/api.ts:575 |
| api_message | @actual-app/core | api/budget-hold-for-next-month | packages/loot-core/src/server/api.ts:590 |
| api_message | @actual-app/core | api/budget-reset-hold | packages/loot-core/src/server/api.ts:605 |
| api_message | @actual-app/core | api/budget-apply-category-template | packages/loot-core/src/server/api.ts:611 |
| api_message | @actual-app/core | api/budget-get-category-template-amount | packages/loot-core/src/server/api.ts:634 |
| api_message | @actual-app/core | api/transactions-export | packages/loot-core/src/server/api.ts:663 |
| api_message | @actual-app/core | api/transactions-import | packages/loot-core/src/server/api.ts:678 |
| api_message | @actual-app/core | api/transactions-add | packages/loot-core/src/server/api.ts:693 |
| api_message | @actual-app/core | api/transactions-get | packages/loot-core/src/server/api.ts:707 |
| api_message | @actual-app/core | api/transaction-update | packages/loot-core/src/server/api.ts:728 |
| api_message | @actual-app/core | api/transaction-delete | packages/loot-core/src/server/api.ts:748 |
| api_message | @actual-app/core | api/transactions-merge | packages/loot-core/src/server/api.ts:763 |
| api_message | @actual-app/core | api/accounts-get | packages/loot-core/src/server/api.ts:768 |
| api_message | @actual-app/core | api/account-create | packages/loot-core/src/server/api.ts:774 |
| api_message | @actual-app/core | api/account-update | packages/loot-core/src/server/api.ts:789 |
| api_message | @actual-app/core | api/account-close | packages/loot-core/src/server/api.ts:795 |
| api_message | @actual-app/core | api/account-reopen | packages/loot-core/src/server/api.ts:808 |
| api_message | @actual-app/core | api/account-delete | packages/loot-core/src/server/api.ts:813 |
| api_message | @actual-app/core | api/account-balance | packages/loot-core/src/server/api.ts:818 |
| api_message | @actual-app/core | api/account-groups-get | packages/loot-core/src/server/api.ts:826 |
| api_message | @actual-app/core | api/account-group-create | packages/loot-core/src/server/api.ts:832 |
| api_message | @actual-app/core | api/account-group-update | packages/loot-core/src/server/api.ts:837 |
| api_message | @actual-app/core | api/account-group-delete | packages/loot-core/src/server/api.ts:849 |
| api_message | @actual-app/core | api/categories-get | packages/loot-core/src/server/api.ts:854 |
| api_message | @actual-app/core | api/category-groups-get | packages/loot-core/src/server/api.ts:862 |
| api_message | @actual-app/core | api/category-group-create | packages/loot-core/src/server/api.ts:870 |
| api_message | @actual-app/core | api/category-group-update | packages/loot-core/src/server/api.ts:880 |
| api_message | @actual-app/core | api/category-group-delete | packages/loot-core/src/server/api.ts:892 |
| api_message | @actual-app/core | api/category-create | packages/loot-core/src/server/api.ts:903 |
| api_message | @actual-app/core | api/category-update | packages/loot-core/src/server/api.ts:913 |
| api_message | @actual-app/core | api/category-delete | packages/loot-core/src/server/api.ts:922 |
| api_message | @actual-app/core | api/note-get | packages/loot-core/src/server/api.ts:933 |
| api_message | @actual-app/core | api/note-update | packages/loot-core/src/server/api.ts:938 |
| api_message | @actual-app/core | api/common-payees-get | packages/loot-core/src/server/api.ts:943 |
| api_message | @actual-app/core | api/payees-get | packages/loot-core/src/server/api.ts:949 |
| api_message | @actual-app/core | api/payee-create | packages/loot-core/src/server/api.ts:955 |
| api_message | @actual-app/core | api/payee-update | packages/loot-core/src/server/api.ts:960 |
| api_message | @actual-app/core | api/payee-delete | packages/loot-core/src/server/api.ts:968 |
| api_message | @actual-app/core | api/payees-merge | packages/loot-core/src/server/api.ts:973 |
| api_message | @actual-app/core | api/tags-get | packages/loot-core/src/server/api.ts:981 |
| api_message | @actual-app/core | api/tag-create | packages/loot-core/src/server/api.ts:987 |
| api_message | @actual-app/core | api/tag-update | packages/loot-core/src/server/api.ts:997 |
| api_message | @actual-app/core | api/tag-delete | packages/loot-core/src/server/api.ts:1002 |
| api_message | @actual-app/core | api/payee-location-create | packages/loot-core/src/server/api.ts:1007 |
| api_message | @actual-app/core | api/payee-locations-get | packages/loot-core/src/server/api.ts:1016 |
| api_message | @actual-app/core | api/payee-location-delete | packages/loot-core/src/server/api.ts:1021 |
| api_message | @actual-app/core | api/payees-get-nearby | packages/loot-core/src/server/api.ts:1026 |
| api_message | @actual-app/core | api/rules-get | packages/loot-core/src/server/api.ts:1035 |
| api_message | @actual-app/core | api/payee-rules-get | packages/loot-core/src/server/api.ts:1040 |
| api_message | @actual-app/core | api/rule-create | packages/loot-core/src/server/api.ts:1045 |
| api_message | @actual-app/core | api/rule-update | packages/loot-core/src/server/api.ts:1056 |
| api_message | @actual-app/core | api/rule-delete | packages/loot-core/src/server/api.ts:1069 |
| api_message | @actual-app/core | api/schedules-get | packages/loot-core/src/server/api.ts:1074 |
| api_message | @actual-app/core | api/schedule-dates-get | packages/loot-core/src/server/api.ts:1081 |
| api_message | @actual-app/core | api/schedule-create | packages/loot-core/src/server/api.ts:1106 |
| api_message | @actual-app/core | api/schedule-update | packages/loot-core/src/server/api.ts:1121 |
| api_message | @actual-app/core | api/schedule-delete | packages/loot-core/src/server/api.ts:1263 |
| api_message | @actual-app/core | api/get-id-by-name | packages/loot-core/src/server/api.ts:1268 |
| api_message | @actual-app/core | api/get-server-version | packages/loot-core/src/server/api.ts:1286 |

### ipc

| module | message | at | used_by |
| --- | --- | --- | --- |
| desktop-electron | get-bootstrap-data | packages/desktop-electron/index.ts:726 | packages/desktop-electron/preload.ts:12 |
| desktop-electron | start-sync-server | packages/desktop-electron/index.ts:735 | packages/desktop-electron/preload.ts:34 |
| desktop-electron | stop-sync-server | packages/desktop-electron/index.ts:737 | packages/desktop-electron/preload.ts:36 |
| desktop-electron | is-sync-server-running | packages/desktop-electron/index.ts:739 | packages/desktop-electron/preload.ts:38 |
| desktop-electron | start-oauth-server | packages/desktop-electron/index.ts:743 | packages/desktop-electron/preload.ts:40 |
| desktop-electron | restart-server | packages/desktop-electron/index.ts:749 | packages/desktop-electron/preload.ts:47 |
| desktop-electron | set-document-dir | packages/desktop-electron/index.ts:762 | packages/desktop-electron/preload.ts:105 |
| desktop-electron | relaunch | packages/desktop-electron/index.ts:794 | packages/desktop-electron/preload.ts:43 |
| desktop-electron | open-file-dialog | packages/desktop-electron/index.ts:805 | packages/desktop-electron/preload.ts:51 |
| desktop-electron | save-file-dialog | packages/desktop-electron/index.ts:841 | packages/desktop-electron/preload.ts:59 |
| desktop-electron | open-external-url | packages/desktop-electron/index.ts:857 | packages/desktop-electron/preload.ts:67 |
| desktop-electron | open-in-file-manager | packages/desktop-electron/index.ts:861 | packages/desktop-electron/preload.ts:71 |
| desktop-electron | message | packages/desktop-electron/index.ts:865 | packages/desktop-electron/preload.ts:29 |
| desktop-electron | set-theme | packages/desktop-electron/index.ts:878 | packages/desktop-electron/preload.ts:90 |
| desktop-electron | move-budget-directory | packages/desktop-electron/index.ts:888 | packages/desktop-electron/preload.ts:98 |

### command

| module | command | at |
| --- | --- | --- |
| @actual-app/cli | accounts list | packages/cli/src/commands/accounts.ts:12 |
| @actual-app/cli | accounts create | packages/cli/src/commands/accounts.ts:44 |
| @actual-app/cli | accounts update <id> | packages/cli/src/commands/accounts.ts:70 |
| @actual-app/cli | accounts close <id> | packages/cli/src/commands/accounts.ts:103 |
| @actual-app/cli | accounts reopen <id> | packages/cli/src/commands/accounts.ts:130 |
| @actual-app/cli | accounts delete <id> | packages/cli/src/commands/accounts.ts:145 |
| @actual-app/cli | accounts balance <id> | packages/cli/src/commands/accounts.ts:160 |
| @actual-app/cli | budgets list | packages/cli/src/commands/budgets.ts:12 |
| @actual-app/cli | budgets download <syncId> | packages/cli/src/commands/budgets.ts:27 |
| @actual-app/cli | budgets months | packages/cli/src/commands/budgets.ts:47 |
| @actual-app/cli | budgets month <month> | packages/cli/src/commands/budgets.ts:62 |
| @actual-app/cli | budgets set-amount | packages/cli/src/commands/budgets.ts:77 |
| @actual-app/cli | budgets set-carryover | packages/cli/src/commands/budgets.ts:99 |
| @actual-app/cli | budgets hold-next-month | packages/cli/src/commands/budgets.ts:118 |
| @actual-app/cli | budgets reset-hold | packages/cli/src/commands/budgets.ts:139 |
| @actual-app/cli | categories list | packages/cli/src/commands/categories.ts:14 |
| @actual-app/cli | categories create | packages/cli/src/commands/categories.ts:32 |
| @actual-app/cli | categories update <id> | packages/cli/src/commands/categories.ts:55 |
| @actual-app/cli | categories delete <id> | packages/cli/src/commands/categories.ts:80 |
| @actual-app/cli | category-groups list | packages/cli/src/commands/category-groups.ts:14 |
| @actual-app/cli | category-groups create | packages/cli/src/commands/category-groups.ts:32 |
| @actual-app/cli | category-groups update <id> | packages/cli/src/commands/category-groups.ts:53 |
| @actual-app/cli | category-groups delete <id> | packages/cli/src/commands/category-groups.ts:78 |
| @actual-app/cli | payees list | packages/cli/src/commands/payees.ts:11 |
| @actual-app/cli | payees common | packages/cli/src/commands/payees.ts:26 |
| @actual-app/cli | payees create | packages/cli/src/commands/payees.ts:41 |
| @actual-app/cli | payees update <id> | packages/cli/src/commands/payees.ts:57 |
| @actual-app/cli | payees delete <id> | packages/cli/src/commands/payees.ts:80 |
| @actual-app/cli | payees merge | packages/cli/src/commands/payees.ts:95 |
| @actual-app/cli | query run | packages/cli/src/commands/query.ts:270 |
| @actual-app/cli | query tables | packages/cli/src/commands/query.ts:332 |
| @actual-app/cli | query fields <table> | packages/cli/src/commands/query.ts:341 |
| @actual-app/cli | rules list | packages/cli/src/commands/rules.ts:14 |
| @actual-app/cli | rules payee-rules <payeeId> | packages/cli/src/commands/rules.ts:29 |
| @actual-app/cli | rules create | packages/cli/src/commands/rules.ts:44 |
| @actual-app/cli | rules update | packages/cli/src/commands/rules.ts:64 |
| @actual-app/cli | rules delete <id> | packages/cli/src/commands/rules.ts:84 |
| @actual-app/cli | schedules list | packages/cli/src/commands/schedules.ts:14 |
| @actual-app/cli | schedules create | packages/cli/src/commands/schedules.ts:29 |
| @actual-app/cli | schedules update <id> | packages/cli/src/commands/schedules.ts:49 |
| @actual-app/cli | schedules delete <id> | packages/cli/src/commands/schedules.ts:70 |
| @actual-app/cli | server version | packages/cli/src/commands/server.ts:12 |
| @actual-app/cli | server get-id | packages/cli/src/commands/server.ts:27 |
| @actual-app/cli | server bank-sync | packages/cli/src/commands/server.ts:51 |
| @actual-app/cli | sync | packages/cli/src/commands/sync.ts:33 |
| @actual-app/cli | tags list | packages/cli/src/commands/tags.ts:11 |
| @actual-app/cli | tags create | packages/cli/src/commands/tags.ts:26 |
| @actual-app/cli | tags update <id> | packages/cli/src/commands/tags.ts:48 |
| @actual-app/cli | tags delete <id> | packages/cli/src/commands/tags.ts:77 |
| @actual-app/cli | transactions list | packages/cli/src/commands/transactions.ts:14 |
| @actual-app/cli | transactions add | packages/cli/src/commands/transactions.ts:36 |
| @actual-app/cli | transactions import | packages/cli/src/commands/transactions.ts:69 |
| @actual-app/cli | transactions update <id> | packages/cli/src/commands/transactions.ts:101 |
| @actual-app/cli | transactions delete <id> | packages/cli/src/commands/transactions.ts:121 |
| @actual-app/sync-server | actual-server [--config] [--version] [--help] [--reset-password] | packages/sync-server/bin/actual-server.js:25 |

### scheduled

| module | what | symbol | at | schedule |
| --- | --- | --- | --- | --- |
| @actual-app/core | backup of the open budget | packages/loot-core/src/server/budgetfiles/backups.ts::startBackupService | packages/loot-core/src/server/budgetfiles/backups.ts:263 | every 15 minutes, outside the browser |
| @actual-app/web | automatic bank sync | packages/desktop-client/src/hooks/useAutomaticBankSync.ts::useAutomaticBankSync | packages/desktop-client/src/hooks/useAutomaticBankSync.ts:142 | a check every minute against the chosen interval |
| @actual-app/core | heartbeat of the tabs | packages/loot-core/src/platform/client/browser-server/coordinator.ts::createCoordinator | packages/loot-core/src/platform/client/browser-server/coordinator.ts:260 | interval of the SharedWorker |
| @actual-app/core | check that the origin private file system is still there | packages/loot-core/src/platform/server/sqlite/storage/opfs-keep-alive.ts | packages/loot-core/src/platform/server/sqlite/storage/opfs-keep-alive.ts:91 | interval |
| @actual-app/sync-server | health check of the container | packages/sync-server/src/scripts/health-check.ts | packages/sync-server/docker-compose.yml:27 | every 60 seconds |
|  | nightly desktop build |  | .github/workflows/publish-nightly-electron.yml:6 | 0 0 * * * |
|  | nightly npm packages |  | .github/workflows/publish-npm-packages.yml:9 | 0 0 * * * |
|  | nightly iOS build |  | .github/workflows/publish-ios.yml:31 | 0 1 * * * |
|  | nightly Mac App Store build |  | .github/workflows/publish-mac-app-store.yml:30 | 0 1 * * * |
|  | extraction of the strings |  | .github/workflows/i18n-string-extract-master.yml:6 | 0 4 * * * |
|  | scan of the theme catalogue |  | .github/workflows/nightly-theme-catalog-scan.yml:7 | 15 5 * * * |
|  | release branch |  | .github/workflows/cut-release-branch.yml:6 | 0 17 25 * * |
|  | count of points |  | .github/workflows/count-points.yml:6 | 0 0 1 * * |
|  | CodeQL |  | .github/workflows/codeql.yml:8 | 23 11 * * 6 |
|  | stale pull requests |  | .github/workflows/stale.yml:4 | 30 1 * * * |

### event

| module | what | event | at |
| --- | --- | --- | --- |
| @actual-app/core | push of the event to the interface | sync | packages/loot-core/src/server/main-app.ts:10 |
| @actual-app/core | advance of the schedules, once a day | sync | packages/loot-core/src/server/schedules/app.ts:894 |
| @actual-app/core | offline mode of a library without a server | load-budget | packages/loot-core/src/server/main.ts:389 |
| @actual-app/core | requests of the page, in the worker | message | packages/loot-core/src/platform/server/connection/index.ts:37 |
| @actual-app/core | requests of the page, in the utility process | message | packages/loot-core/src/platform/server/connection/index.electron.ts:11 |
| @actual-app/web | session lost | sync-event | packages/desktop-client/src/sync-events.ts:63 |
| @actual-app/web | server reachable or not | sync-event | packages/desktop-client/src/sync-events.ts:80 |
| @actual-app/web | refresh after a sync | sync-event | packages/desktop-client/src/sync-events.ts:93 |
| @actual-app/web | user menu | sync-event | packages/desktop-client/src/components/LoggedInUser.tsx:70 |
| @actual-app/web | payees | sync-event | packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:36 |
| @actual-app/web | forecast | sync-event | packages/desktop-client/src/hooks/useBalanceForecast.ts:97 |
| @actual-app/web | status of the server | sync-event | packages/desktop-client/src/hooks/useSyncStatus.ts:26 |
| @actual-app/web | transactions | sync-event | packages/desktop-client/src/hooks/useTransactions.ts:127 |
| @actual-app/web | live queries | sync-event | packages/desktop-client/src/queries/liveQuery.ts:139 |
| @actual-app/web | cells of the spreadsheet | cells-changed | packages/desktop-client/src/hooks/useSpreadsheet.tsx:66 |
| @actual-app/web | account page | undo-event | packages/desktop-client/src/components/accounts/Account.tsx:400 |
| @actual-app/web | rules on a phone | undo-event | packages/desktop-client/src/components/mobile/rules/MobileRulesPage.tsx:124 |
| @actual-app/web | payees | undo-event | packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:77 |
| @actual-app/web | tags | undo-event | packages/desktop-client/src/components/tags/ManageTags.tsx:32 |
| @actual-app/web | global | undo-event | packages/desktop-client/src/global-events.ts:59 |
| @actual-app/web | selection | undo-event | packages/desktop-client/src/hooks/useSelected.tsx:233 |
| @actual-app/web | list of backups | backups-updated | packages/desktop-client/src/components/modals/LoadBackupModal.tsx:70 |
| @actual-app/web | progress of an import | import-progress | packages/desktop-client/src/components/modals/manager/ImportProgress.tsx:26 |
| @actual-app/web | settings | prefs-updated | packages/desktop-client/src/components/settings/index.tsx:345 |
| @actual-app/web | notice | server-error | packages/desktop-client/src/global-events.ts:29 |
| @actual-app/web | dialog | schedules-offline | packages/desktop-client/src/global-events.ts:51 |
| @actual-app/web | notice | fallback-write-error | packages/desktop-client/src/global-events.ts:157 |
| @actual-app/web | notice | storage-write-failed | packages/desktop-client/src/global-events.ts:177 |
| @actual-app/web | notice | storage-lost | packages/desktop-client/src/global-events.ts:196 |
| @actual-app/web | notice | indexeddb-quota-error | packages/desktop-client/src/global-events.ts:212 |
| @actual-app/web | close of the budget | start-load | packages/desktop-client/src/global-events.ts:220 |
| @actual-app/web | reload of the preferences | finish-load | packages/desktop-client/src/global-events.ts:225 |
| @actual-app/web | close of the budget | start-import | packages/desktop-client/src/global-events.ts:231 |
| @actual-app/web | reload of the preferences | finish-import | packages/desktop-client/src/global-events.ts:235 |
| @actual-app/web | list of the budgets | show-budgets | packages/desktop-client/src/global-events.ts:241 |
| @actual-app/web | reload behind an authenticating proxy | api-fetch-redirected | packages/desktop-client/src/global-events.ts:246 |
| desktop-electron | protocol, window and backend | ready | packages/desktop-electron/index.ts:630 |
| desktop-electron | quit outside macOS | window-all-closed | packages/desktop-electron/index.ts:700 |
| desktop-electron | end of the backend | before-quit | packages/desktop-electron/index.ts:707 |
| desktop-electron | new window | activate | packages/desktop-electron/index.ts:715 |
| desktop-electron | sync of the open budget | focus | packages/desktop-electron/index.ts:582 |
| plugins-service | files of a plugin | fetch | packages/plugins-service/src/plugin-service-worker.ts:53 |
| plugins-service | SKIP_WAITING | message | packages/plugins-service/src/plugin-service-worker.ts:47 |
| plugins-service | claim of the clients | activate | packages/plugins-service/src/plugin-service-worker.ts:34 |

### test

| module | runner | in | files |
| --- | --- | --- | --- |
| @actual-app/api | vitest | packages/api | 2 |
| @actual-app/api | playwright | packages/api/e2e | 2 |
| @actual-app/ci-actions | vitest | packages/ci-actions/src | 4 |
| @actual-app/cli | vitest | packages/cli/src | 10 |
| @actual-app/components | vitest | packages/component-library/src | 5 |
| @actual-app/crdt | vitest | packages/crdt/src | 2 |
| @actual-app/web | vitest | packages/desktop-client/src | 146 |
| @actual-app/web | playwright | packages/desktop-client/e2e | 29 |
| desktop-electron | vitest | packages/desktop-electron/tests | 3 |
| desktop-electron | playwright | packages/desktop-electron/e2e | 4 |
| eslint-plugin-actual | vitest | packages/eslint-plugin-actual/lib/rules/__tests__ | 9 |
| @actual-app/core | vitest | packages/loot-core/src | 109 |
| @actual-app/sync-server | vitest | packages/sync-server/src | 69 |
| actual | vitest | bin/__tests__ | 1 |
| app | junit | packages/mobile-client/android/app/src/test | 1 |
| app | androidx.test | packages/mobile-client/android/app/src/androidTest | 1 |

## 10. Routes and their callers

| module | method | path | from | caller | handler |
| --- | --- | --- | --- | --- | --- |
| @actual-app/sync-server | GET | /info | @actual-app/core | packages/loot-core/src/server/main.ts:85 | packages/sync-server/src/app.ts:86 |
| @actual-app/sync-server | GET | /account/needs-bootstrap | @actual-app/core | packages/loot-core/src/server/auth/app.ts:69 | packages/sync-server/src/app-account.js:49 |
| @actual-app/sync-server | POST | /account/bootstrap | @actual-app/core | packages/loot-core/src/server/auth/app.ts:113 | packages/sync-server/src/app-account.js:65 |
| @actual-app/sync-server | GET | /account/login-methods | @actual-app/core | packages/loot-core/src/server/auth/app.ts:135 | packages/sync-server/src/app-account.js:75 |
| @actual-app/sync-server | GET | /account/validate | @actual-app/core | packages/loot-core/src/server/auth/app.ts:170 | packages/sync-server/src/app-account.js:214 |
| @actual-app/sync-server | POST | /account/change-password | @actual-app/core | packages/loot-core/src/server/auth/app.ts:232 | packages/sync-server/src/app-account.js:147 |
| @actual-app/sync-server | POST | /account/login | @actual-app/core | packages/loot-core/src/server/auth/app.ts:277 | packages/sync-server/src/app-account.js:80 |
| @actual-app/sync-server | POST | /account/logout | @actual-app/core | packages/loot-core/src/server/auth/app.ts:305 | packages/sync-server/src/app-account.js:137 |
| @actual-app/sync-server | POST | /openid/enable | @actual-app/core | packages/loot-core/src/server/auth/app.ts:339 | packages/sync-server/src/app-openid.ts:29 |
| @actual-app/sync-server | POST | /openid/config | @actual-app/core | packages/loot-core/src/server/auth/app.ts:364 | packages/sync-server/src/app-openid.ts:67 |
| @actual-app/sync-server | POST | /openid/disable | @actual-app/core | packages/loot-core/src/server/auth/app.ts:400 | packages/sync-server/src/app-openid.ts:48 |
| @actual-app/sync-server | GET | /api-keys | @actual-app/core | packages/loot-core/src/server/auth/api-keys.ts:37 | packages/sync-server/src/app-api-keys.ts:72 |
| @actual-app/sync-server | POST | /api-keys | @actual-app/core | packages/loot-core/src/server/auth/api-keys.ts:44 | packages/sync-server/src/app-api-keys.ts:25 |
| @actual-app/sync-server | DELETE | /api-keys/:id | @actual-app/core | packages/loot-core/src/server/auth/api-keys.ts:48 | packages/sync-server/src/app-api-keys.ts:93 |
| @actual-app/sync-server | POST | /account/server-prefs | @actual-app/core | packages/loot-core/src/server/preferences/app.ts:261 | packages/sync-server/src/app-account.js:189 |
| @actual-app/sync-server | POST | /sync/update-user-filename | @actual-app/core | packages/loot-core/src/server/preferences/app.ts:235 | packages/sync-server/src/app-sync.ts:490 |
| @actual-app/sync-server | POST | /sync/user-get-key | @actual-app/core | packages/loot-core/src/server/cloud-storage.ts:86 | packages/sync-server/src/app-sync.ts:232 |
| @actual-app/sync-server | POST | /sync/user-get-key | @actual-app/core | packages/loot-core/src/server/encryption/app.ts:81 | packages/sync-server/src/app-sync.ts:232 |
| @actual-app/sync-server | POST | /sync/reset-user-file | @actual-app/core | packages/loot-core/src/server/cloud-storage.ts:110 | packages/sync-server/src/app-sync.ts:290 |
| @actual-app/sync-server | POST | /sync/user-create-key | @actual-app/core | packages/loot-core/src/server/cloud-storage.ts:127 | packages/sync-server/src/app-sync.ts:261 |
| @actual-app/sync-server | POST | /sync/upload-user-file | @actual-app/core | packages/loot-core/src/server/cloud-storage.ts:343 | packages/sync-server/src/app-sync.ts:327 |
| @actual-app/sync-server | POST | /sync/delete-user-file | @actual-app/core | packages/loot-core/src/server/cloud-storage.ts:416 | packages/sync-server/src/app-sync.ts:582 |
| @actual-app/sync-server | GET | /sync/list-user-files | @actual-app/core | packages/loot-core/src/server/cloud-storage.ts:430 | packages/sync-server/src/app-sync.ts:511 |
| @actual-app/sync-server | GET | /sync/download-user-file | @actual-app/core | packages/loot-core/src/server/cloud-storage.ts:457 | packages/sync-server/src/app-sync.ts:446 |
| @actual-app/sync-server | GET | /sync/get-user-file-info | @actual-app/core | packages/loot-core/src/server/cloud-storage.ts:475 | packages/sync-server/src/app-sync.ts:536 |
| @actual-app/sync-server | POST | /sync/sync | @actual-app/core | packages/loot-core/src/server/sync/index.ts:1026 | packages/sync-server/src/app-sync.ts:162 |
| @actual-app/sync-server | GET | /admin/users/ | @actual-app/core | packages/loot-core/src/server/admin/app.ts:41 | packages/sync-server/src/app-admin.js:36 |
| @actual-app/sync-server | DELETE | /admin/users | @actual-app/core | packages/loot-core/src/server/admin/app.ts:69 | packages/sync-server/src/app-admin.js:151 |
| @actual-app/sync-server | POST | /admin/users | @actual-app/core | packages/loot-core/src/server/admin/app.ts:96 | packages/sync-server/src/app-admin.js:47 |
| @actual-app/sync-server | PATCH | /admin/users | @actual-app/core | packages/loot-core/src/server/admin/app.ts:116 | packages/sync-server/src/app-admin.js:99 |
| @actual-app/sync-server | POST | /admin/access | @actual-app/core | packages/loot-core/src/server/admin/app.ts:136 | packages/sync-server/src/app-admin.js:225 |
| @actual-app/sync-server | DELETE | /admin/access | @actual-app/core | packages/loot-core/src/server/admin/app.ts:162 | packages/sync-server/src/app-admin.js:280 |
| @actual-app/sync-server | GET | /admin/access/users | @actual-app/core | packages/loot-core/src/server/admin/app.ts:187 | packages/sync-server/src/app-admin.js:327 |
| @actual-app/sync-server | POST | /admin/access/transfer-ownership/ | @actual-app/core | packages/loot-core/src/server/admin/app.ts:219 | packages/sync-server/src/app-admin.js:360 |
| @actual-app/sync-server | GET | /admin/owner-created/ | @actual-app/core | packages/loot-core/src/server/admin/app.ts:234 | packages/sync-server/src/app-admin.js:20 |
| @actual-app/sync-server | POST | /secret | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:759 | packages/sync-server/src/app-secrets.js:36 |
| @actual-app/sync-server | DELETE | /secret/:name | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:752 | packages/sync-server/src/app-secrets.js:83 |
| @actual-app/sync-server | GET | /secret/:name | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:786 | packages/sync-server/src/app-secrets.js:130 |
| @actual-app/sync-server | POST | /gocardless/get-accounts | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:831 | packages/sync-server/src/app-gocardless/app-gocardless.ts:155 |
| @actual-app/sync-server | POST | /gocardless/status | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:890 | packages/sync-server/src/app-gocardless/app-gocardless.ts:103 |
| @actual-app/sync-server | POST | /gocardless/get-banks | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:1244 | packages/sync-server/src/app-gocardless/app-gocardless.ts:194 |
| @actual-app/sync-server | POST | /gocardless/create-web-token | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:1272 | packages/sync-server/src/app-gocardless/app-gocardless.ts:133 |
| @actual-app/sync-server | POST | /gocardless/remove-account | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:1777 | packages/sync-server/src/app-gocardless/app-gocardless.ts:218 |
| @actual-app/sync-server | POST | /gocardless/transactions | @actual-app/core | packages/loot-core/src/server/accounts/sync.ts:144 | packages/sync-server/src/app-gocardless/app-gocardless.ts:244 |
| @actual-app/sync-server | POST | /simplefin/status | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:912 | packages/sync-server/src/app-simplefin/app-simplefin.js:62 |
| @actual-app/sync-server | POST | /simplefin/accounts | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:980 | packages/sync-server/src/app-simplefin/app-simplefin.js:85 |
| @actual-app/sync-server | POST | /simplefin/transactions | @actual-app/core | packages/loot-core/src/server/accounts/sync.ts:204 | packages/sync-server/src/app-simplefin/app-simplefin.js:153 |
| @actual-app/sync-server | POST | /pluggyai/status | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:935 | packages/sync-server/src/app-pluggyai/app-pluggyai.js:29 |
| @actual-app/sync-server | POST | /pluggyai/accounts | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:1008 | packages/sync-server/src/app-pluggyai/app-pluggyai.js:68 |
| @actual-app/sync-server | POST | /pluggyai/transactions | @actual-app/core | packages/loot-core/src/server/accounts/sync.ts:291 | packages/sync-server/src/app-pluggyai/app-pluggyai.js:142 |
| @actual-app/sync-server | POST | /akahu/status | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:957 | packages/sync-server/src/app-akahu/app-akahu.ts:59 |
| @actual-app/sync-server | POST | /akahu/accounts | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:1035 | packages/sync-server/src/app-akahu/app-akahu.ts:76 |
| @actual-app/sync-server | POST | /akahu/transactions | @actual-app/core | packages/loot-core/src/server/accounts/sync.ts:331 | packages/sync-server/src/app-akahu/app-akahu.ts:116 |
| @actual-app/sync-server | POST | /enablebanking/status | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:1060 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:238 |
| @actual-app/sync-server | POST | /enablebanking/aspsps | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:1081 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:321 |
| @actual-app/sync-server | POST | /enablebanking/start-auth | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:1124 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:344 |
| @actual-app/sync-server | POST | /enablebanking/complete-auth | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:1160 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:390 |
| @actual-app/sync-server | POST | /enablebanking/poll-auth | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:1187 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:453 |
| @actual-app/sync-server | POST | /enablebanking/configure | @actual-app/core | packages/loot-core/src/server/accounts/app.ts:1226 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:252 |
| @actual-app/sync-server | POST | /enablebanking/transactions | @actual-app/core | packages/loot-core/src/server/accounts/sync.ts:371 | packages/sync-server/src/app-enablebanking/app-enablebanking.ts:546 |
| @actual-app/sync-server | GET | /health | @actual-app/sync-server | packages/sync-server/src/scripts/health-check.ts:23 | packages/sync-server/src/app.ts:127 |

## 11. Calls to external services

| to | what | caller | through |
| --- | --- | --- | --- |
| gocardless-bank-account-data | every request of the GoCardless client: token, institutions, requisitions, accounts, balances and transactions | packages/sync-server/src/app-gocardless/services/gocardless-api.ts:129 |  |
| gocardless-bank-account-data | new requisition | packages/sync-server/src/app-gocardless/services/gocardless-service.ts:344 | packages/sync-server/src/app-gocardless/services/gocardless-api.ts |
| gocardless-bank-account-data | deletion of a requisition | packages/sync-server/src/app-gocardless/services/gocardless-service.ts:378 |  |
| gocardless-bank-account-data | banks of a country | packages/sync-server/src/app-gocardless/services/gocardless-service.ts:419 |  |
| gocardless-bank-account-data | balances of an account | packages/sync-server/src/app-gocardless/services/gocardless-service.ts:476 |  |
| simplefin | POST to the claim address of the set-up token | packages/sync-server/src/app-simplefin/app-simplefin.js:421 |  |
| simplefin | GET /accounts of the bridge, redirects followed by hand | packages/sync-server/src/app-simplefin/app-simplefin.js:510 |  |
| pluggy | accounts of an item | packages/sync-server/src/app-pluggyai/pluggyai-service.js:81 |  |
| pluggy | one account | packages/sync-server/src/app-pluggyai/pluggyai-service.js:98 |  |
| pluggy | transactions of an account | packages/sync-server/src/app-pluggyai/pluggyai-service.js:134 |  |
| akahu | accounts of the user | packages/sync-server/src/app-akahu/app-akahu.ts:92 |  |
| akahu | refreshed account | packages/sync-server/src/app-akahu/app-akahu.ts:144 |  |
| akahu | transactions, page by page | packages/sync-server/src/app-akahu/app-akahu.ts:178 |  |
| akahu | pending transactions | packages/sync-server/src/app-akahu/app-akahu.ts:189 |  |
| enable-banking | every request of the Enable Banking client: application, banks, authorization, sessions, balances and transactions | packages/sync-server/src/app-enablebanking/services/enablebanking-service.ts:166 |  |
| OpenID provider | discovery of the issuer | packages/sync-server/src/accounts/openid.ts:85 |  |
| OpenID provider | exchange of the code (OpenID Connect) | packages/sync-server/src/accounts/openid.ts:232 |  |
| OpenID provider | exchange of the code (OAuth 2) | packages/sync-server/src/accounts/openid.ts:237 |  |
| OpenID provider | user information | packages/sync-server/src/accounts/openid.ts:244 |  |
| github | list of allowed plugins | packages/sync-server/src/app-cors-proxy.js:47 |  |
| github | file of an allowed plugin repository | packages/sync-server/src/app-cors-proxy.js:213 |  |
| github | GET /repos/actualbudget/actual/releases/latest | packages/desktop-client/src/util/versions.ts:64 |  |
| github | news.json of master, or of REACT_APP_NEWS_FEED_URL | packages/desktop-client/src/news/fetchNewsFeed.ts:80 |  |
| github | customThemeCatalog.json | packages/desktop-client/src/hooks/useThemeCatalog.ts:21 |  |
| github | actual.css of a theme | packages/desktop-client/src/style/customThemes.ts:79 |  |
| github | fonts of a theme | packages/desktop-client/src/style/customThemes.ts:609 |  |
| github | actual.css of every theme of the catalogue, in CI | packages/desktop-client/bin/validate-theme-catalog.mts:81 |  |
| github | git clone of actualbudget/translations | bin/package-browser:30 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| account/auth | sqlite table | packages/sync-server/migrations/1694360479680-create-account-db.js:5, packages/sync-server/migrations/1718889148000-openid.js:7 | entità | packages/sync-server/src/accounts/password.js::setPasswordHash, packages/sync-server/src/accounts/password.js::changePassword, packages/sync-server/src/accounts/password.js::loginWithPassword, packages/sync-server/src/accounts/openid.ts::bootstrapOpenId, packages/sync-server/src/account-db.js::disableOpenID | packages/sync-server/src/account-db.js::needsBootstrap, packages/sync-server/src/account-db.js::listLoginMethods, packages/sync-server/src/account-db.js::getActiveLoginMethod, packages/sync-server/src/accounts/password.js::loginWithPassword, packages/sync-server/src/accounts/openid.ts::loginWithOpenIdSetup, packages/sync-server/src/accounts/openid.ts::getServerHostname, packages/sync-server/src/services/user-service.ts::getOpenIDConfig |
| account/sessions | sqlite table | packages/sync-server/migrations/1694360479680-create-account-db.js:8, packages/sync-server/migrations/1719409568000-multiuser.js:61 | entità | packages/sync-server/src/accounts/password.js::loginWithPassword, packages/sync-server/src/accounts/password.js::changePassword, packages/sync-server/src/accounts/openid.ts::loginWithOpenIdFinalize, packages/sync-server/src/app-account.js:143, packages/sync-server/src/account-db.js::enableOpenID, packages/sync-server/src/account-db.js::disableOpenID, packages/sync-server/src/account-db.js::clearExpiredSessions | packages/sync-server/src/account-db.js::getSession |
| account/pending_openid_requests | sqlite table | packages/sync-server/migrations/1718889148000-openid.js:17 | entità | packages/sync-server/src/accounts/openid.ts::loginWithOpenIdSetup | packages/sync-server/src/accounts/openid.ts::loginWithOpenIdFinalize |
| account/users | sqlite table | packages/sync-server/migrations/1719409568000-multiuser.js:11 | entità | packages/sync-server/src/services/user-service.ts::insertUser, packages/sync-server/src/services/user-service.ts::updateUserWithRole, packages/sync-server/src/services/user-service.ts::deleteUser, packages/sync-server/src/accounts/password.js::loginWithPassword, packages/sync-server/src/accounts/openid.ts::loginWithOpenIdFinalize, packages/sync-server/src/account-db.js::disableOpenID | packages/sync-server/src/services/user-service.ts::getAllUsers, packages/sync-server/src/services/user-service.ts::getUserByUsername, packages/sync-server/src/account-db.js::getUserInfo, packages/sync-server/src/account-db.js::getUserPermission, packages/sync-server/src/account-db.js::getSession |
| account/user_access | sqlite table | packages/sync-server/migrations/1719409568000-multiuser.js:19 | entità | packages/sync-server/src/services/user-service.ts::addUserAccess, packages/sync-server/src/services/user-service.ts::deleteUserAccess, packages/sync-server/src/services/user-service.ts::deleteUserAccessByFileId, packages/sync-server/src/account-db.js::disableOpenID | packages/sync-server/src/services/user-service.ts::countUserAccess, packages/sync-server/src/services/user-service.ts::getUserAccess, packages/sync-server/src/app-sync/services/files-service.ts::findUsersWithAccess |
| account/files | sqlite table | packages/sync-server/migrations/1694360479680-create-account-db.js:11, packages/sync-server/migrations/1719409568000-multiuser.js:72 | entità | packages/sync-server/src/app-sync/services/files-service.ts::FilesService.set, packages/sync-server/src/app-sync/services/files-service.ts::FilesService.update, packages/sync-server/src/services/user-service.ts::updateFileOwner, packages/sync-server/src/services/user-service.ts::transferAllFilesFromUser | packages/sync-server/src/app-sync/services/files-service.ts::FilesService.find, packages/sync-server/src/app-sync/services/files-service.ts::FilesService.get, packages/sync-server/src/services/user-service.ts::getFileById |
| account/secrets | sqlite table | packages/sync-server/migrations/1694362247011-create-secret-table.js:5 | entità | packages/sync-server/src/services/secrets-service.js::SecretsDb.set, packages/sync-server/src/services/secrets-service.js::SecretsDb.reset | packages/sync-server/src/services/secrets-service.js::SecretsDb.get |
| account/server_prefs | sqlite table | packages/sync-server/migrations/1763873568237-server-global-prefs.js:7 | entità | packages/sync-server/src/account-db.js::setServerPrefs | packages/sync-server/src/account-db.js::getServerPrefs |
| account/api_keys | sqlite table | packages/sync-server/migrations/1793059200000-create-api-keys.ts:5 | entità | packages/sync-server/src/app-api-keys.ts:54, packages/sync-server/src/app-api-keys.ts:95, packages/sync-server/src/account-db.js::enableOpenID, packages/sync-server/src/account-db.js::disableOpenID, packages/sync-server/src/accounts/password.js::changePassword | packages/sync-server/src/app-api-keys.ts:79, packages/sync-server/src/util/validate-budget-session.ts::validateBudgetSession |
| account/api_key_budgets | sqlite table | packages/sync-server/migrations/1793059200000-create-api-keys.ts:13 | entità | packages/sync-server/src/app-api-keys.ts:59 | packages/sync-server/src/app-api-keys.ts:80, packages/sync-server/src/util/validate-budget-session.ts::validateBudgetSession |
| group/messages_binary | sqlite table, one file per sync group | packages/sync-server/src/sql/messages.sql:2 | entità | packages/sync-server/src/sync-simple.js::addMessages | packages/sync-server/src/sync-simple.js::sync |
| group/messages_merkles | sqlite table, one file per sync group | packages/sync-server/src/sql/messages.sql:7 | entità | packages/sync-server/src/sync-simple.js::addMessages | packages/sync-server/src/sync-simple.js::getMerkle |
| user-files | folder: file-<id>.blob and group-<id>.sqlite | packages/sync-server/src/util/paths.ts:20, packages/sync-server/src/load-config.js:124 | filesystem | packages/sync-server/src/app-sync.ts:396, packages/sync-server/src/app-sync.ts:318 | packages/sync-server/src/app-sync.ts:487, packages/sync-server/src/sync-simple.js::getGroupDb |
| server-files | folder: account.sqlite | packages/sync-server/src/load-config.js:115 | filesystem | packages/sync-server/src/account-db.js::getAccountDb | packages/sync-server/src/account-db.js::getAccountDb |
| server .migrate | file with the applied migrations | packages/sync-server/src/migrations.ts:54 | filesystem | packages/sync-server/src/migrations.ts::run | packages/sync-server/src/migrations.ts::run |
| budget/transactions | sqlite table | packages/loot-core/src/server/sql/init.sql:38 | entità | packages/loot-core/src/server/db/index.ts::insertTransaction, packages/loot-core/src/server/db/index.ts::updateTransaction, packages/loot-core/src/server/db/index.ts::deleteTransaction, packages/loot-core/src/server/transactions/index.ts::batchUpdateTransactions | packages/loot-core/src/server/aql, packages/loot-core/src/server/db/index.ts::getTransaction |
| budget/accounts | sqlite table | packages/loot-core/src/server/sql/init.sql:14 | entità | packages/loot-core/src/server/accounts/app.ts::createAccount, packages/loot-core/src/server/accounts/app.ts::updateAccount, packages/loot-core/src/server/accounts/app.ts::closeAccount, packages/loot-core/src/server/accounts/app.ts::linkGoCardlessAccount, packages/loot-core/src/server/accounts/app.ts::handleSyncResponse, packages/loot-core/src/server/accounts/app.ts::unlinkAccount | packages/loot-core/src/server/accounts/app.ts::getAccounts, packages/loot-core/src/server/accounts/app.ts::accountsBankSync |
| budget/banks | sqlite table | packages/loot-core/src/server/sql/init.sql:8 | entità | packages/loot-core/src/server/accounts/app.ts::linkGoCardlessAccount | packages/loot-core/src/server/accounts/app.ts::accountsBankSync, packages/loot-core/src/server/accounts/sync.ts::syncAccount |
| budget/account_groups | sqlite table | packages/loot-core/migrations/1787013118115_add_account_groups.sql:3 | entità | packages/loot-core/src/server/account-groups/app.ts::createAccountGroup | packages/loot-core/src/server/account-groups/app.ts::getAccountGroups |
| budget/categories | sqlite table | packages/loot-core/src/server/sql/init.sql:58 | entità | packages/loot-core/src/server/budget/app.ts::createCategory, packages/loot-core/src/server/budget/app.ts::updateCategory, packages/loot-core/src/server/budget/app.ts::deleteCategory | packages/loot-core/src/server/budget/app.ts::getCategories |
| budget/category_groups | sqlite table | packages/loot-core/src/server/sql/init.sql:66 | entità | packages/loot-core/src/server/budget/app.ts::createCategoryGroup, packages/loot-core/src/server/budget/app.ts::deleteCategoryGroup | packages/loot-core/src/server/budget/app.ts::getCategoryGroups |
| budget/zero_budgets | sqlite table (envelope budget) | packages/loot-core/migrations/1632571489012_remove_cache.js:11 | entità | packages/loot-core/src/server/budget/actions.ts::setBudget, packages/loot-core/src/server/budget/actions.ts::setGoal | packages/loot-core/src/server/budget/actions.ts::getBudgetData |
| budget/reflect_budgets | sqlite table (tracking budget) | packages/loot-core/migrations/1632571489012_remove_cache.js:18 | entità | packages/loot-core/src/server/budget/actions.ts::setBudget, packages/loot-core/src/server/budget/actions.ts::setGoal | packages/loot-core/src/server/budget/actions.ts::getBudgetData |
| budget/zero_budget_months | sqlite table | packages/loot-core/migrations/1632571489012_remove_cache.js:7 | entità | packages/loot-core/src/server/budget/actions.ts::setBuffer | packages/loot-core/src/server/budget/actions.ts::setBuffer |
| budget/payees | sqlite table | packages/loot-core/migrations/1550601598648_payees.sql:3 | entità | packages/loot-core/src/server/payees/app.ts::createPayee, packages/loot-core/src/server/payees/app.ts::batchChangePayees, packages/loot-core/src/server/payees/app.ts::mergePayees, packages/loot-core/src/server/accounts/sync.ts::createNewPayees | packages/loot-core/src/server/payees/app.ts::getPayees |
| budget/payee_locations | sqlite table | packages/loot-core/migrations/1768872504000_add_payee_locations.sql:3 | entità | packages/loot-core/src/server/payees/app.ts::createPayeeLocation, packages/loot-core/src/server/payees/app.ts::deletePayeeLocation | packages/loot-core/src/server/payees/app.ts::getPayeeLocations, packages/loot-core/src/server/payees/app.ts::getNearbyPayees |
| budget/rules | sqlite table | packages/loot-core/migrations/1597756566448_rules.sql:3 | entità | packages/loot-core/src/server/transactions/transaction-rules.ts::insertRule, packages/loot-core/src/server/transactions/transaction-rules.ts::updateRule, packages/loot-core/src/server/transactions/transaction-rules.ts::deleteRule | packages/loot-core/src/server/rules/app.ts::getRules, packages/loot-core/src/server/rules/app.ts::getRule |
| budget/schedules | sqlite table | packages/loot-core/migrations/1618975177358_schedules.sql:3 | entità | packages/loot-core/src/server/schedules/app.ts::createSchedule, packages/loot-core/src/server/schedules/app.ts::updateSchedule, packages/loot-core/src/server/schedules/app.ts::deleteSchedule | packages/loot-core/src/server/schedules/app.ts::getSchedule, packages/loot-core/src/server/schedules/app.ts::advanceSchedulesService |
| budget/schedules_next_date | sqlite table | packages/loot-core/migrations/1618975177358_schedules.sql:11 | entità | packages/loot-core/src/server/schedules/app.ts::setNextDate | packages/loot-core/src/server/schedules/app.ts::setNextDate |
| budget/tags | sqlite table | packages/loot-core/migrations/1749799110000_add_tags.sql:3 | entità | packages/loot-core/src/server/tags/app.ts::createTag, packages/loot-core/src/server/tags/app.ts::updateTag, packages/loot-core/src/server/tags/app.ts::renameTag, packages/loot-core/src/server/tags/app.ts::deleteTag | packages/loot-core/src/server/tags/app.ts::getTags |
| budget/notes | sqlite table | packages/loot-core/migrations/1632571489012_remove_cache.js:25 | entità | packages/loot-core/src/server/notes/app.ts::updateNotes | packages/loot-core/src/server/notes/app.ts::getNote |
| budget/custom_reports | sqlite table | packages/loot-core/migrations/1707267033000_reports.sql:3 | entità | packages/loot-core/src/server/reports/app.ts::createReport, packages/loot-core/src/server/reports/app.ts::updateReport, packages/loot-core/src/server/reports/app.ts::deleteReport | packages/loot-core/src/server/reports/app.ts::getReports |
| budget/dashboard | sqlite table | packages/loot-core/migrations/1722804019000_create_dashboard_table.js:14 | entità | packages/loot-core/src/server/dashboard/app.ts::addDashboardWidget, packages/loot-core/src/server/dashboard/app.ts::updateDashboardWidget, packages/loot-core/src/server/dashboard/app.ts::removeDashboardWidget | packages/loot-core/src/server/dashboard/app.ts::getDashboardWidgets |
| budget/dashboard_pages | sqlite table | packages/loot-core/migrations/1765518577215_multiple_dashboards.js:7 | entità | packages/loot-core/src/server/dashboard/app.ts::createDashboardPage, packages/loot-core/src/server/dashboard/app.ts::renameDashboardPage, packages/loot-core/src/server/dashboard/app.ts::deleteDashboardPage | packages/loot-core/src/server/dashboard/app.ts::getDashboardPages |
| budget/transaction_filters | sqlite table | packages/loot-core/migrations/1688749527273_transaction_filters.sql:3 | entità | packages/loot-core/src/server/filters/app.ts::createFilter, packages/loot-core/src/server/filters/app.ts::updateFilter, packages/loot-core/src/server/filters/app.ts::deleteFilter | packages/loot-core/src/server/aql |
| budget/preferences | sqlite table | packages/loot-core/migrations/1723665565000_prefs.js:21 | entità | packages/loot-core/src/server/preferences/app.ts::saveSyncedPrefs | packages/loot-core/src/server/preferences/app.ts::getSyncedPrefs |
| budget/cleanup_groups | sqlite table | packages/loot-core/migrations/1778510362740_add_cleanup_groups_and_def.sql:5 | entità | packages/loot-core/src/server/budget/cleanup-groups.ts::createCleanupGroup, packages/loot-core/src/server/budget/cleanup-groups.ts::resolveCleanupGroup | packages/loot-core/src/server/budget/cleanup-groups.ts::resolveCleanupGroup |
| budget/messages_crdt | sqlite table | packages/loot-core/src/server/sql/init.sql:73 | entità | packages/loot-core/src/server/sync/index.ts:524, packages/loot-core/src/server/sync/reset.ts:53 | packages/loot-core/src/server/sync/index.ts::getMessagesSince |
| budget/messages_clock | sqlite table | packages/loot-core/src/server/sql/init.sql:85 | entità | packages/loot-core/src/server/db/index.ts::loadClock, packages/loot-core/src/server/sync/index.ts:540 | packages/loot-core/src/server/db/index.ts::loadClock |
| budget/messages_pending | sqlite table | packages/loot-core/migrations/1788468782000_add_messages_pending.js | entità | packages/loot-core/src/server/sync/index.ts::deferMessage | packages/loot-core/src/server/sync/replay.ts |
| budget/__migrations__ | sqlite table | packages/loot-core/src/server/sql/init.sql:88 | entità | packages/loot-core/src/server/migrate/migrations.ts::applyMigration | packages/loot-core/src/server/migrate/migrations.ts::getAppliedMigrations |
| budget folder | folder: db.sqlite, metadata.json | packages/loot-core/src/platform/server/fs/shared.ts:14 | filesystem | packages/loot-core/src/server/budgetfiles/app.ts::createBudget, packages/loot-core/src/server/budgetfiles/app.ts::duplicateBudget, packages/loot-core/src/server/budgetfiles/app.ts::deleteBudget, packages/loot-core/src/server/cloud-storage.ts::importBuffer, packages/loot-core/src/server/prefs.ts::savePrefs, packages/desktop-electron/index.ts:905 | packages/loot-core/src/server/budgetfiles/app.ts::getBudgets, packages/loot-core/src/server/prefs.ts::loadPrefs, packages/loot-core/src/server/cloud-storage.ts::exportBuffer |
| backups folder | folder of zips | packages/loot-core/src/server/budgetfiles/backups.ts:117 | filesystem | packages/loot-core/src/server/budgetfiles/backups.ts::makeBackup | packages/loot-core/src/server/budgetfiles/backups.ts::getBackups, packages/loot-core/src/server/budgetfiles/backups.ts::loadBackup |
| global-store.json | file of the desktop app | packages/desktop-electron/index.ts:167, packages/loot-core/src/platform/server/asyncStorage/index.electron.ts:11 | filesystem | packages/desktop-electron/index.ts::saveGlobalPrefs, packages/loot-core/src/platform/server/asyncStorage/index.electron.ts::_saveStore | packages/desktop-electron/index.ts::loadGlobalPrefs, packages/loot-core/src/platform/server/asyncStorage/index.electron.ts::loadStore |
| window.json | file of the desktop app | packages/desktop-electron/window-state.ts:52 | filesystem | packages/desktop-electron/window-state.ts:51 | packages/desktop-electron/window-state.ts:25 |
| indexeddb/asyncStorage | IndexedDB object store | packages/loot-core/src/platform/server/indexeddb/index.ts:24 | filesystem | packages/loot-core/src/platform/server/asyncStorage/index.ts::setItem, packages/loot-core/src/platform/server/asyncStorage/index.ts::removeItem | packages/loot-core/src/platform/server/asyncStorage/index.ts::getItem, packages/loot-core/src/platform/server/asyncStorage/index.ts::multiGet |
| indexeddb/files | IndexedDB object store | packages/loot-core/src/platform/server/indexeddb/index.ts:27 | filesystem | packages/loot-core/src/platform/server/fs/fs.legacy.ts | packages/loot-core/src/platform/server/fs/fs.legacy.ts |
| opfs | origin private file system, opt-in storage of the browser | packages/loot-core/src/platform/server/sqlite/storage/config.ts:28 | filesystem | packages/loot-core/src/platform/server/sqlite/storage/opfs-sahpool.ts | packages/loot-core/src/platform/server/sqlite/storage/opfs-sahpool.ts |
| cli state | state.json under .actual-cli/<syncId> | packages/cli/src/cache.ts:7 | filesystem | packages/cli/src/cache.ts::writeCacheState | packages/cli/src/cache.ts::readCacheState |
| cli lock | lock and readers under .actual-cli/<syncId> | packages/cli/src/lock.ts:13 | filesystem | packages/cli/src/lock.ts::acquireExclusive, packages/cli/src/lock.ts::acquireShared | packages/cli/src/lock.ts::acquireExclusive |
| localStorage/enablebanking_auth_state | browser key | packages/desktop-client/src/enablebanking.ts:70 | filesystem | packages/desktop-client/src/enablebanking.ts:70 | packages/desktop-client/src/components/EnableBankingCallback.tsx::EnableBankingCallback |
| share cache | cache folder of the mobile app | packages/desktop-client/src/util/saveFileInNativeApp.ts:21 | filesystem | packages/desktop-client/src/util/saveFileInNativeApp.ts::saveFileInNativeApp | packages/desktop-client/src/util/saveFileInNativeApp.ts:29 |
| budget/payee_mapping | sqlite table | packages/loot-core/migrations/1550601598648_payees.sql:3 | entità |  |  |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| packages/sync-server/src/load-config.js:107 | ACTUAL_PORT | packages/sync-server/src/app.ts:205, packages/sync-server/src/scripts/health-check.ts:23 |
| packages/sync-server/src/load-config.js:106, packages/desktop-client/bin/watch-browser:6 | PORT | packages/sync-server/src/load-config.js:106, packages/desktop-client/vite.config.mts:358, packages/desktop-client/bin/serve-build.mjs:15, packages/api/e2e/serve-dist.mjs:12 |
| packages/sync-server/src/load-config.js:113 | ACTUAL_HOSTNAME | packages/sync-server/src/app.ts:207 |
| packages/sync-server/src/load-config.js:101 | ACTUAL_DATA_DIR | packages/sync-server/src/load-config.js:19, packages/sync-server/bin/actual-server.js:61, packages/desktop-electron/index.ts:167, packages/loot-core/src/server/main.ts:336, packages/cli/src/config.ts:195, packages/loot-core/src/platform/server/fs/index.electron.ts:26 |
| packages/desktop-electron/package.json:15 | ACTUAL_DOCUMENT_DIR | packages/desktop-electron/index.ts:67, packages/loot-core/src/server/main.ts:161 |
| packages/sync-server/src/load-config.js:122 | ACTUAL_SERVER_FILES | packages/sync-server/src/account-db.js:19 |
| packages/sync-server/src/load-config.js:131 | ACTUAL_USER_FILES | packages/sync-server/src/util/paths.ts:21 |
| packages/sync-server/src/load-config.js:137 | ACTUAL_WEB_ROOT | packages/sync-server/src/app.ts:181 |
| packages/sync-server/bin/actual-server.js:96 | ACTUAL_CONFIG_PATH | packages/sync-server/src/load-config.js:327 |
| packages/sync-server/src/load-config.js:143 | ACTUAL_LOGIN_METHOD | packages/sync-server/src/account-db.js:76 |
| packages/sync-server/src/load-config.js:149 | ACTUAL_ALLOWED_LOGIN_METHODS | packages/sync-server/src/account-db.js:65 |
| packages/sync-server/src/load-config.js:155 | ACTUAL_SIMPLEFIN_ALLOWED_NETWORKS | packages/sync-server/src/app-simplefin/app-simplefin.js |
| packages/sync-server/src/load-config.js:167 | ACTUAL_TRUSTED_PROXIES | packages/sync-server/src/app.ts:37 |
| packages/sync-server/src/load-config.js:173 | ACTUAL_TRUSTED_AUTH_PROXIES | packages/sync-server/src/util/validate-user.ts:47 |
| packages/sync-server/src/load-config.js:183 | ACTUAL_HTTPS_KEY | packages/sync-server/src/app.ts:226 |
| packages/sync-server/src/load-config.js:190 | ACTUAL_HTTPS_CERT | packages/sync-server/src/app.ts:226 |
| packages/sync-server/src/load-config.js:201 | ACTUAL_UPLOAD_FILE_SYNC_SIZE_LIMIT_MB | packages/sync-server/src/app.ts:54 |
| packages/sync-server/src/load-config.js:208 | ACTUAL_UPLOAD_SYNC_ENCRYPTED_FILE_SYNC_SIZE_LIMIT_MB | packages/sync-server/src/app.ts:61 |
| packages/sync-server/src/load-config.js:215 | ACTUAL_UPLOAD_FILE_SIZE_LIMIT_MB | packages/sync-server/src/app.ts:49 |
| packages/sync-server/src/load-config.js:226 | ACTUAL_OPENID_DISCOVERY_URL | packages/sync-server/src/app.ts:210 |
| packages/sync-server/src/load-config.js:235 | ACTUAL_OPENID_PROVIDER_NAME | packages/sync-server/src/accounts/openid.ts:87 |
| packages/sync-server/src/load-config.js:241 | ACTUAL_OPENID_AUTHORIZATION_ENDPOINT | packages/sync-server/src/app.ts:211 |
| packages/sync-server/src/load-config.js:247 | ACTUAL_OPENID_TOKEN_ENDPOINT | packages/sync-server/src/accounts/openid.ts:89 |
| packages/sync-server/src/load-config.js:253 | ACTUAL_OPENID_USERINFO_ENDPOINT | packages/sync-server/src/accounts/openid.ts:90 |
| packages/sync-server/src/load-config.js:260 | ACTUAL_OPENID_CLIENT_ID | packages/sync-server/src/accounts/openid.ts:94 |
| packages/sync-server/src/load-config.js:266 | ACTUAL_OPENID_CLIENT_SECRET | packages/sync-server/src/accounts/openid.ts:95 |
| packages/sync-server/src/load-config.js:350 | ACTUAL_OPENID_CLIENT_SECRET_FILE | packages/sync-server/src/config-file-env.ts |
| packages/sync-server/src/load-config.js:272 | ACTUAL_OPENID_SERVER_HOSTNAME | packages/sync-server/src/accounts/openid.ts:98 |
| packages/sync-server/src/load-config.js:278 | ACTUAL_OPENID_AUTH_METHOD | packages/sync-server/src/accounts/openid.ts:230 |
| packages/sync-server/src/load-config.js:293 | ACTUAL_OPENID_ENFORCE | packages/sync-server/src/account-db.js:37 |
| packages/sync-server/src/load-config.js:286 | ACTUAL_TOKEN_EXPIRATION | packages/sync-server/src/accounts/password.js:139, packages/sync-server/src/accounts/openid.ts:327 |
| packages/sync-server/src/load-config.js:300 | ACTUAL_USER_CREATION_MODE | packages/sync-server/src/accounts/openid.ts:273 |
| packages/sync-server/src/load-config.js:310 | ACTUAL_GITHUB_TOKEN | packages/sync-server/src/app-cors-proxy.js:199 |
| packages/sync-server/src/load-config.js:351 | ACTUAL_GITHUB_TOKEN_FILE | packages/sync-server/src/config-file-env.ts |
| packages/sync-server/src/load-config.js:320 | ACTUAL_CORS_PROXY_ENABLED | packages/sync-server/src/app.ts:75 |
| packages/sync-server/src/load-config.js:85, sync-server.Dockerfile:68 | NODE_ENV | packages/sync-server/src/app.ts:38, packages/sync-server/src/app.ts:143, packages/mobile-client/capacitor.config.ts:26, packages/loot-core/src/shared/environment.ts:6 |
| packages/desktop-electron/index.ts:321 | ACTUAL_SERVER_SELF_SIGNED_CERT | packages/desktop-electron/server.ts:114 |
| packages/desktop-electron/index.ts:56 | lootCoreScript | packages/desktop-electron/server.ts:61 |
| packages/desktop-electron/e2e/fixtures.ts:57 | EXECUTION_CONTEXT | packages/desktop-electron/index.ts:53, packages/desktop-electron/window-state.ts:134 |
| packages/cli/src/index.ts:25 | ACTUAL_SERVER_URL | packages/cli/src/config.ts:174, packages/loot-core/src/server/main.ts:337 |
| packages/cli/src/index.ts:26 | ACTUAL_PASSWORD | packages/cli/src/config.ts:181 |
| packages/cli/src/config.ts:180 | ACTUAL_PASSWORD_FILE | packages/cli/src/config.ts:180 |
| packages/cli/src/index.ts:29 | ACTUAL_SESSION_TOKEN | packages/cli/src/config.ts:187 |
| packages/cli/src/config.ts:186 | ACTUAL_SESSION_TOKEN_FILE | packages/cli/src/config.ts:186 |
| packages/cli/src/index.ts:31 | ACTUAL_SYNC_ID | packages/cli/src/config.ts:191 |
| packages/cli/src/index.ts:35 | ACTUAL_ENCRYPTION_PASSWORD | packages/cli/src/config.ts:202 |
| packages/cli/src/config.ts:201 | ACTUAL_ENCRYPTION_PASSWORD_FILE | packages/cli/src/config.ts:201 |
| packages/cli/src/index.ts:39 | ACTUAL_CACHE_TTL | packages/cli/src/config.ts:220 |
| packages/cli/src/index.ts:46 | ACTUAL_LOCK_TIMEOUT | packages/cli/src/config.ts:231 |
| packages/cli/src/index.ts:51 | ACTUAL_NO_LOCK | packages/cli/src/config.ts:244 |
| packages/loot-core/vite.config.mts:115 | PUBLIC_URL | packages/loot-core/src/platform/server/fs/fs.legacy.ts:295, packages/loot-core/src/platform/server/sqlite/wasm.ts:56 |
| .github/workflows/e2e-test.yml:49 | REACT_APP_NETLIFY | packages/loot-core/src/shared/environment.browser.ts:2 |
| packages/desktop-client/vite.config.mts:271 | REACT_APP_REVIEW_ID | packages/desktop-client/src/util/versions.ts:54, packages/desktop-client/src/news/fetchNewsFeed.ts:34 |
| packages/desktop-client/vite.config.mts:272 | REACT_APP_BRANCH | packages/desktop-client/src/hooks/useThemeCatalog.ts:5 |
| packages/desktop-client/vite.config.mts:282 | REACT_APP_COMMIT_REF | packages/desktop-client/src/browser-preload.js:25 |
| packages/desktop-client/vite.config.mts:304, packages/desktop-client/bin/watch-browser:7 | REACT_APP_BACKEND_WORKER_HASH | packages/desktop-client/src/browser-preload.js:60 |
| packages/desktop-client/src/news/fetchNewsFeed.ts:29 | REACT_APP_NEWS_FEED_URL | packages/desktop-client/src/news/fetchNewsFeed.ts:29 |
| packages/desktop-client/src/components/FinancesApp.tsx:175 | REACT_APP_IS_PIKAPODS | packages/desktop-client/src/components/FinancesApp.tsx:175 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | needs | note | in_daodan | also_in | targets | before | shell | runner | scope | port | port_in | env | surface | evidence | from_docs | configured_in | ports | launcher | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  |  | . | yarn, --immutable | ci | dichiarato | .github/actions/setup/action.yml:65 | yarn --immutable | Installs the dependencies of the workspace. | yes | `{"tools": [{"name": "node", "at": ".github/actions/setup/action.yml:24"}]}` | Every workflow runs this composite action first; install scripts run for argon2, bcrypt, electron, esbuild and sharp. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  |  | . | yarn, install | project | dichiarato | .devcontainer/devcontainer.json:10 | yarn install | Installs the dependencies in the development container and in the image. | yes |  |  | not measured | sync-server.Dockerfile:24 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | actual |  |  | . | husky | project | dichiarato | package.json:69 | husky | Installs the git hooks after an install. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | actual |  |  | . | npm-run-all, --parallel, rebuild-electron, build:plugins-service | project | dichiarato | package.json:27 | npm-run-all --parallel rebuild-electron | Native modules and plugin worker the desktop app needs. |  |  |  | not measured |  | desktop-electron |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | actual |  |  | . | ./node_modules/.bin/electron-rebuild, -m, ./packages/desktop-electron, -o, better-sqlite3,bcrypt,argon2, --build-from-source, -f | project | dichiarato | package.json:59 | electron-rebuild -m ./packages/desktop-electron | Compiles the native modules for Electron. |  |  |  | not measured |  | desktop-electron |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | actual |  |  | . | yarn, rebuild-electron | ci | dichiarato | .github/workflows/e2e-test.yml:204 | yarn rebuild-electron | Compiles the native modules for Electron before the desktop tests. |  |  |  | not measured | .github/workflows/vrt-update-generate.yml:198 | desktop-electron | `[{"root": ".", "argv": ["apt-get", "install", "-y", "build-essential", "python3"], "declared_in": ".github/workflows/e2e-test.yml:200"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | actual |  |  | . | yarn, workspace, @actual-app/core, rebuild | project | dichiarato | package.json:60 | yarn workspace @actual-app/core rebuild | Compiles the native modules for Node again. |  |  | packages/loot-core/package.json has no script named rebuild; yarn's own rebuild would be yarn rebuild. | not measured |  | @actual-app/core |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | actual |  |  | . | yarn, workspaces, focus, @actual-app/sync-server, --production | project | dichiarato | package.json:64 | yarn workspaces focus @actual-app/sync-server --production | Installs only what the server needs in production. |  |  |  | not measured | sync-server.Dockerfile:45, packages/sync-server/docker/alpine.Dockerfile:20, packages/sync-server/docker/ubuntu.Dockerfile:20 | @actual-app/sync-server |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | actual |  |  | . | yarn, workspace, @actual-app/web, generate:i18n | project | dichiarato | package.json:49 | yarn workspace @actual-app/web generate:i18n | Extracts the strings of the interface. |  |  |  | not measured |  | @actual-app/web |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | actual |  |  | . | yarn, generate:i18n | ci | dichiarato | .github/workflows/i18n-string-extract-master.yml:79 | yarn generate:i18n | Extracts the strings before they go to Weblate. |  |  |  | not measured |  | @actual-app/web |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @actual-app/web |  | packages/desktop-client/package.json:144 | packages/desktop-client | i18next | project | dichiarato | packages/desktop-client/package.json:144 | i18next | Runs the extractor of the strings. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | actual |  |  | . | yarn, workspace, @actual-app/ci-actions, tsx, bin/generate-news-feed.ts | project | dichiarato | package.json:51 | bin/generate-news-feed.ts | Rebuilds src/data/news.json of the client from the blog. |  |  |  | not measured |  | @actual-app/web |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | actual |  |  | . | yarn, generate:news-feed | ci | dichiarato | .github/workflows/autofix.yml:28 | yarn generate:news-feed | Rebuilds the news feed and checks it is committed. |  |  |  | not measured | .github/workflows/news-feed-check.yml:35 | @actual-app/web |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | actual |  | bin/package-browser | . | git, clone, https://github.com/actualbudget/translations, packages/desktop-client/locale | project | dichiarato | bin/package-browser:30 | git clone https://github.com/actualbudget/translations | Takes the translations from their repository. |  |  |  | not measured | bin/package-electron:41 | @actual-app/web |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | actual |  |  | . | packages/desktop-client/bin/remove-untranslated-languages | ci | dichiarato | .github/actions/setup/action.yml:81 | remove-untranslated-languages | Drops the languages translated under a half. |  |  |  | not measured |  | @actual-app/web |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @actual-app/crdt |  |  | packages/crdt | ./bin/generate-proto | project | dichiarato | packages/crdt/package.json:36 | ./bin/generate-proto | Generates the protobuf code. |  | `{"tools": [{"name": "protoc", "at": "packages/crdt/bin/generate-proto:6"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @actual-app/crdt |  | packages/crdt/bin/generate-proto | packages/crdt | protoc, --plugin=protoc-gen-es=../../node_modules/.bin/protoc-gen-es, --es_opt=target=ts, --es_out=src/proto, --proto_path=src/proto, sync.proto | project | dichiarato | packages/crdt/bin/generate-proto:11 | protoc --plugin= | The line of the script that generates the code. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @actual-app/components |  |  | packages/component-library | rm src/icons/*/*.tsx; cd src/icons && svgr --template template.ts --index-template index-template.ts --typescript --expand-props start -d . . | project | dichiarato | packages/component-library/package.json:55 | svgr --template template.ts | Generates the icon components from the SVG files. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | desktop-electron |  |  | packages/desktop-electron | bin/update-client | project | dichiarato | packages/desktop-electron/package.json:9 | bin/update-client | Copies the desktop build of the client and the core bundle into the app. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | desktop-electron |  |  | packages/desktop-electron | copyfiles, --exclude, build/**/*, **/*.html, icons/**/*, build/desktop-electron | project | dichiarato | packages/desktop-electron/package.json:14 | copyfiles --exclude | Copies the static files into the build. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mobile-client |  |  | packages/mobile-client | node, bin/stage-www.mjs | project | dichiarato | packages/mobile-client/package.json:9 | node bin/stage-www.mjs | Stages the mobile web build for Capacitor. |  | `{"commands": [{"name": "yarn build:browser --mobile", "at": "packages/mobile-client/bin/stage-www.mjs:1"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mobile-client |  |  | packages/mobile-client | yarn stage:www && cap sync ios | project | dichiarato | packages/mobile-client/package.json:10 | cap sync ios | Copies the web build and the plugins into the iOS project. |  |  |  | not measured |  | packages/mobile-client/ios/App |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mobile-client |  |  | packages/mobile-client | yarn stage:www && cap sync android | project | dichiarato | packages/mobile-client/package.json:11 | cap sync android | Copies the web build and the plugins into the Android project. |  |  |  | not measured |  | packages/mobile-client/android |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @actual-app/sync-server |  |  | packages/sync-server | yarn build && cross-env NODE_ENV=development node build/scripts/run-migrations.js up | project | dichiarato | packages/sync-server/package.json:82 | run-migrations.js up | Runs the migrations of the server. |  |  | The server runs them by itself at start. | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @actual-app/sync-server |  |  | packages/sync-server | yarn build && cross-env NODE_ENV=development node build/scripts/run-migrations.js down | project | dichiarato | packages/sync-server/package.json:83 | run-migrations.js down | Takes the migrations of the server back. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @actual-app/sync-server |  |  | packages/sync-server | yarn build && cross-env NODE_ENV=test node build/scripts/run-migrations.js up | project | dichiarato | packages/sync-server/package.json:84 | NODE_ENV=test node build/scripts/run-migrations.js up | Runs the migrations on the test files. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @actual-app/sync-server |  |  | packages/sync-server | yarn build && cross-env NODE_ENV=test node build/scripts/run-migrations.js down | project | dichiarato | packages/sync-server/package.json:85 | NODE_ENV=test node build/scripts/run-migrations.js down | Takes the migrations of the test files back. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | yarn, test | ci | dichiarato | .github/workflows/check.yml:116 | yarn test | The unit tests of every package. | yes |  |  | not measured |  |  | `[{"root": ".", "argv": ["yarn", "--immutable"], "declared_in": ".github/actions/setup/action.yml:65"}]` |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | lage, test, --continue | project | dichiarato | package.json:52 | lage test --continue | Runs the test script of every package. | yes |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | lage, test, --no-cache, --continue | project | dichiarato | package.json:53 | lage test --no-cache --continue | The same without the cache. | yes |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | actual |  |  | . | vitest, --run | project | dichiarato | vitest.config.ts:6 | bin/vitest.config.mts | Every vitest project of the repository, with the tests of bin. |  |  | The configuration declares the projects; no script of the root calls vitest itself. | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | @actual-app/api |  |  | packages/api | vitest, --run | project | dichiarato | packages/api/package.json:53 | vitest --run | Unit tests of the library. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | @actual-app/api |  |  | . | yarn, workspace, @actual-app/api, e2e | ci | dichiarato | .github/workflows/api-browser-test.yml:40 | yarn workspace @actual-app/api e2e | The browser build of the library in a real browser. |  | `{"tools": [{"name": "mcr.microsoft.com/playwright:v1.61.1-jammy", "at": ".github/workflows/api-browser-test.yml:26"}]}` |  | not measured |  |  | `[{"root": ".", "argv": ["yarn", "build:api"], "declared_in": ".github/workflows/api-browser-test.yml:38"}]` |  | playwright | integration |  |  |  |  |  |  |  |  |  |  |
| tests | @actual-app/api |  |  | packages/api | playwright, test | project | dichiarato | packages/api/package.json:54 | playwright test | The same from the package; the configuration starts e2e/serve-dist.mjs. |  |  |  | not measured |  |  |  |  | playwright | integration | 4180 | packages/api/playwright.config.ts:12 |  |  |  |  |  |  |  |  |
| tests | @actual-app/ci-actions |  |  | packages/ci-actions | vitest, --run | project | dichiarato | packages/ci-actions/package.json:7 | vitest --run | Unit tests of the repository scripts. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | @actual-app/cli |  |  | packages/cli | vitest, --run | project | dichiarato | packages/cli/package.json:31 | vitest --run | Unit tests of the command line. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | @actual-app/components |  |  | packages/component-library | vitest, --run, -c, vitest.web.config.ts | project | dichiarato | packages/component-library/package.json:56 | vitest --run -c vitest.web.config.ts | Unit tests of the components in jsdom. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  | `{"ENV": "web"}` |  |  |  |  |  |  |  |
| tests | @actual-app/crdt |  |  | packages/crdt | vitest, --run | project | dichiarato | packages/crdt/package.json:38 | vitest --run | Unit tests of the protocol. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | @actual-app/web |  |  | packages/desktop-client | vitest, --run | project | dichiarato | packages/desktop-client/package.json:145 | vitest --run | Unit tests of the client in jsdom. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | @actual-app/web | Web client |  | . | yarn, e2e, --shard=${{ matrix.shard }}/$SHARD_TOTAL | ci | dichiarato | .github/workflows/e2e-test.yml:93 | yarn e2e --shard= | Functional tests of the client on the built bundle, by shards. |  | `{"env": [{"name": "REACT_APP_NETLIFY", "at": ".github/workflows/e2e-test.yml:49"}, {"name": "E2E_USE_BUILD", "at": ".github/workflows/e2e-test.yml:70"}, {"name": "E2E_PORT", "at": ".github/workflows/e2e-test.yml:88"}, {"name": "SHARD_TOTAL", "at": ".github/workflows/e2e-test.yml:92"}], "tools": [{"name": "mcr.microsoft.com/playwright:v1.61.1-jammy", "at": ".github/workflows/e2e-test.yml:68"}]}` | A second job runs the same words with E2E_STORAGE_BACKEND=opfs. | not measured | .github/workflows/e2e-test.yml:148 |  | `[{"root": ".", "argv": ["yarn", "build:browser", "--skip-translations"], "declared_in": ".github/workflows/e2e-test.yml:50"}]` | yes | playwright | ui | 3001 | packages/desktop-client/playwright.config.ts:5 |  | web |  |  |  |  |  |  |
| tests | @actual-app/web | Web client |  | . | yarn, vrt, --shard=${{ matrix.shard }}/$SHARD_TOTAL | ci | dichiarato | .github/workflows/e2e-test.yml:253 | yarn vrt --shard= | Visual regression tests of the client, by shards. |  | `{"env": [{"name": "E2E_USE_BUILD", "at": ".github/workflows/e2e-test.yml:230"}, {"name": "SHARD_TOTAL", "at": ".github/workflows/e2e-test.yml:252"}], "tools": [{"name": "mcr.microsoft.com/playwright:v1.61.1-jammy", "at": ".github/workflows/e2e-test.yml:228"}]}` |  | not measured |  |  | `[{"root": ".", "argv": ["yarn", "build:browser", "--skip-translations"], "declared_in": ".github/workflows/e2e-test.yml:50"}]` | yes | playwright | ui | 3001 | packages/desktop-client/playwright.config.ts:5 |  | web |  |  |  |  |  |  |
| tests | @actual-app/web | Web client |  | . | yarn, vrt, --update-snapshots, --shard=${{ matrix.shard }}/3 | ci | dichiarato | .github/workflows/vrt-update-generate.yml:131 | yarn vrt --update-snapshots | Renews the screenshots on request of a comment. |  |  |  | not measured |  |  | `[{"root": ".", "argv": ["yarn", "build:browser", "--skip-translations"], "declared_in": ".github/workflows/vrt-update-generate.yml:89"}]` | yes | playwright | ui | 3001 | packages/desktop-client/playwright.config.ts:5 |  | web |  |  |  |  |  |  |
| tests | @actual-app/web | Web client |  | packages/desktop-client | npx, playwright, test, --browser=chromium | project | dichiarato | packages/desktop-client/package.json:147 | npx playwright test --browser=chromium | Functional tests of the client; the configuration starts the client when none is running. |  |  |  | not measured |  |  |  |  | playwright | ui | 3001 | packages/desktop-client/playwright.config.ts:5 |  | web |  |  |  |  |  |  |
| tests | @actual-app/web | Web client |  | packages/desktop-client | cross-env, VRT=true, npx, playwright, test, --browser=chromium | project | dichiarato | packages/desktop-client/package.json:148 | cross-env VRT=true | Visual regression tests of the client. |  |  |  | not measured |  |  |  |  | playwright | ui | 3001 | packages/desktop-client/playwright.config.ts:5 |  | web |  |  |  |  |  |  |
| tests | actual | Web client |  | . | yarn, workspace, @actual-app/web, run, e2e | project | dichiarato | package.json:54 | @actual-app/web run e2e | Forwards to the functional tests of the client. |  |  |  | not measured |  | @actual-app/web |  |  | playwright | ui | 3001 | packages/desktop-client/playwright.config.ts:5 |  | web |  |  |  |  |  |  |
| tests | actual | Web client |  | . | yarn, workspace, @actual-app/web, run, vrt | project | dichiarato | package.json:57 | @actual-app/web run vrt | Forwards to the visual tests of the client. |  |  |  | not measured |  | @actual-app/web |  |  | playwright | ui | 3001 | packages/desktop-client/playwright.config.ts:5 |  | web |  |  |  |  |  |  |
| tests | actual | Web client |  | . | ./bin/run-vrt | project | dichiarato | package.json:58 | ./bin/run-vrt | Visual tests in the Playwright container against a running client. |  | `{"tools": [{"name": "docker", "at": "packages/desktop-client/README.md:31"}], "commands": [{"name": "HTTPS=true yarn start", "at": "packages/desktop-client/README.md:38"}]}` |  | not measured |  | @actual-app/web |  |  | playwright | ui | 3001 | bin/run-vrt:9 |  | web |  |  |  |  |  |  |
| tests | desktop-electron |  |  | packages/desktop-electron | vitest, --run | project | dichiarato | packages/desktop-electron/package.json:12 | vitest --run | Unit tests of the shell. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | actual | Desktop app |  | . | xvfb-run, --auto-servernum, --server-args=-screen 0 1920x1080x24, --, yarn, e2e:desktop | ci | dichiarato | .github/workflows/e2e-test.yml:205 | yarn e2e:desktop | Functional and visual tests of the desktop app on Linux, under a virtual display. |  | `{"tools": [{"name": "mcr.microsoft.com/playwright:v1.61.1-noble", "at": ".github/workflows/e2e-test.yml:186"}]}` |  | not measured |  | desktop-electron | `[{"root": ".", "argv": ["apt-get", "install", "-y", "build-essential", "python3"], "declared_in": ".github/workflows/e2e-test.yml:200"}, {"root": ".", "argv": ["yarn", "rebuild-electron"], "declared_in": ".github/workflows/e2e-test.yml:204"}]` |  | playwright | ui |  |  |  | webview |  |  |  |  |  |  |
| tests | actual | Desktop app |  | . | yarn build:desktop --skip-exe-build --skip-translations && yarn workspace desktop-electron e2e | project | dichiarato | package.json:55 | yarn workspace desktop-electron e2e | Builds the desktop app without installers and tests it. |  |  |  | not measured |  | desktop-electron |  | yes | playwright | ui |  |  |  | webview |  |  |  |  |  |  |
| tests | desktop-electron | Desktop app |  | packages/desktop-electron | npx, playwright, test | project | dichiarato | packages/desktop-electron/package.json:16 | npx playwright test | Tests of the built desktop app; the fixture sets the variables. |  | `{"env": [{"name": "ACTUAL_DOCUMENT_DIR", "at": "packages/desktop-electron/e2e/fixtures.ts:55"}, {"name": "ACTUAL_DATA_DIR", "at": "packages/desktop-electron/e2e/fixtures.ts:56"}, {"name": "EXECUTION_CONTEXT", "at": "packages/desktop-electron/e2e/fixtures.ts:57"}]}` |  | not measured |  |  |  |  | playwright | ui |  |  |  | webview |  |  |  |  |  |  |
| tests | eslint-plugin-actual |  |  | packages/eslint-plugin-actual | vitest, --run | project | dichiarato | packages/eslint-plugin-actual/package.json:8 | vitest --run | Unit tests of the lint rules. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | @actual-app/core |  |  | packages/loot-core | npm-run-all, -cp, test:* | project | dichiarato | packages/loot-core/package.json:190 | npm-run-all -cp 'test:*' | Both suites of the core. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | @actual-app/core |  |  | packages/loot-core | vitest, --run | project | dichiarato | packages/loot-core/package.json:191 | ENV=node vitest --run | The suite of the core in Node. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  | `{"ENV": "node"}` |  |  |  |  |  |  |  |
| tests | @actual-app/core |  |  | packages/loot-core | vitest, --run, -c, vitest.web.config.ts | project | dichiarato | packages/loot-core/package.json:192 | ENV=web vitest --run -c vitest.web.config.ts | The suite of the core for the browser storage. |  |  |  | not measured |  |  |  |  | vitest | unit |  |  | `{"ENV": "web"}` |  |  |  |  |  |  |  |
| tests | @actual-app/sync-server |  |  | packages/sync-server | vitest, --run | project | dichiarato | packages/sync-server/package.json:81 | --trace-warnings' vitest --run | Tests of the server on a SQLite file that the global set-up migrates and seeds. |  |  | One file at a time: they share account.sqlite. | not measured |  |  |  |  | vitest | integration |  |  | `{"NODE_ENV": "test", "NODE_OPTIONS": "--experimental-vm-modules --trace-warnings"}` |  |  |  |  |  |  |  |
| tests | app |  |  | packages/mobile-client/android | ./gradlew, test | convention | dichiarato | packages/mobile-client/android/app/build.gradle:39 | junit:junit | The example unit test of the Android template. |  | `{"commands": [{"name": "yarn sync:android", "at": "packages/mobile-client/package.json:11"}], "tools": [{"name": "Android SDK 36", "at": "packages/mobile-client/android/variables.gradle:3"}]}` |  | not measured |  |  |  |  | junit | unit |  |  |  |  | packages/mobile-client/android/app/src/test/java/com/getcapacitor/myapp/ExampleUnitTest.java |  |  |  |  |  |
| tests | app |  |  | packages/mobile-client/android | ./gradlew, connectedAndroidTest | convention | dichiarato | packages/mobile-client/android/app/build.gradle:12 | testInstrumentationRunner | The example instrumented test of the Android template. |  | `{"tools": [{"name": "an Android device or emulator", "at": "packages/mobile-client/android/app/src/androidTest/java/com/getcapacitor/myapp/ExampleInstrumentedTest.java:12"}]}` | It expects the package name of the app and drives no interface. | not measured |  |  |  |  | androidx.test | integration |  |  |  |  | packages/mobile-client/android/app/src/androidTest/java/com/getcapacitor/myapp/ExampleInstrumentedTest.java |  |  |  |  |  |
| starts |  | Web client |  | . | yarn, start:browser | project | dichiarato | package.json:21 | yarn start:browser | Starts the web client for development. | yes |  |  | not measured |  | @actual-app/web |  |  |  |  | 3001 | packages/desktop-client/bin/watch-browser:6 |  | web |  |  |  |  |  |  |
| starts |  | Web client |  | . | npm-run-all, --parallel, start:browser-*, start:service-plugins | project | dichiarato | package.json:32 | npm-run-all --parallel 'start:browser-*' | The client and the watch of the plugin worker together. | yes |  |  | not measured |  | @actual-app/web |  |  |  |  | 3001 | packages/desktop-client/bin/watch-browser:6 |  | web |  |  |  |  |  |  |
| starts |  | Web client |  | . | yarn, workspace, @actual-app/web, start:browser | project | dichiarato | package.json:34 | @actual-app/web start:browser | Forwards to the client. | yes |  |  | not measured |  | @actual-app/web |  |  |  |  | 3001 | packages/desktop-client/bin/watch-browser:6 |  | web |  |  |  |  |  |  |
| starts | @actual-app/web | Web client |  | packages/desktop-client | cross-env, ./bin/watch-browser | project | dichiarato | packages/desktop-client/package.json:139 | cross-env ./bin/watch-browser | The development server of the client in browser mode. |  |  |  | not measured |  |  |  |  |  |  | 3001 | packages/desktop-client/bin/watch-browser:6 |  | web |  |  |  |  |  |  |
| starts | @actual-app/web | Web client | packages/desktop-client/bin/watch-browser | packages/desktop-client | yarn, start, --mode=browser | project | dichiarato | packages/desktop-client/bin/watch-browser:9 | yarn start --mode=browser | The line of the script that starts Vite. |  |  |  | not measured |  |  |  |  |  |  | 3001 | packages/desktop-client/bin/watch-browser:6 |  | web |  |  |  |  |  |  |
| starts | @actual-app/web | Web client |  | packages/desktop-client | cross-env, PORT=3001, vite | project | dichiarato | packages/desktop-client/package.json:138 | cross-env PORT=3001 vite | Vite on port 3001; without a mode it resolves the desktop preload. |  |  |  | not measured |  |  |  |  |  |  | 3001 | packages/desktop-client/package.json:138 |  | web |  |  |  |  |  |  |
| starts | @actual-app/web | Web client |  | packages/desktop-client | cross-env, BROWSER=none, yarn, start | project | dichiarato | packages/desktop-client/package.json:140 | cross-env BROWSER=none yarn start | The page that the desktop shell loads in development. |  |  |  | not measured |  |  |  |  |  |  | 3001 | packages/desktop-electron/index.ts:563 |  | webview |  |  |  |  |  |  |
| starts | @actual-app/web | Web client |  | . | PORT=${e2ePort} node packages/desktop-client/bin/serve-build.mjs | project | dichiarato | packages/desktop-client/playwright.config.ts:44 | node packages/desktop-client/bin/serve-build.mjs | Serves the built client for the tests. |  | `{"commands": [{"name": "yarn build:browser", "at": "packages/desktop-client/bin/serve-build.mjs:13"}]}` |  | not measured |  |  |  | yes |  |  | 3001 | packages/desktop-client/playwright.config.ts:5 |  | web |  |  |  |  |  |  |
| starts |  | Web client |  | . | sh, ./bin/docker-start | project | dichiarato | Dockerfile:11 | ./bin/docker-start | Starts the client in the development container, installing the dependencies when they are missing. | yes |  |  | not measured |  |  |  |  |  |  | 3001 | docker-compose.yml:14 |  | web |  |  |  |  |  |  |
| starts |  | Web client | bin/docker-start | . | yarn, start:browser | project | dichiarato | bin/docker-start:13 | BROWSER=0 yarn start:browser | The line of the container script that starts the client. | yes |  |  | not measured |  |  |  |  |  |  | 3001 | docker-compose.yml:14 | `{"BROWSER": "0"}` | web |  |  |  |  |  |  |
| starts |  | Web client |  | . | docker, compose, up, --build | project | dichiarato | packages/desktop-client/README.md:44 | docker compose up --build | The development container, with the client only. | yes |  |  | not measured |  |  |  |  |  |  | 3001 | docker-compose.yml:14 | `{"HTTPS": "true"}` | web |  | yes | docker-compose.yml:9 |  |  |  |
| starts |  | Web client |  | . | yarn, npm-run-all, --parallel, start:server-monitor, start | project | dichiarato | package.json:24 | npm-run-all --parallel 'start:server-monitor' 'start' | The sync server and the client together; the server proxies the client. | yes |  |  | not measured |  |  |  |  |  |  | 5006 | package.json:24 | `{"NODE_ENV": "development", "BROWSER_OPEN": "localhost:5006"}` | web |  |  |  | `[{"service": "@actual-app/sync-server", "port": 5006, "port_in": "packages/sync-server/src/load-config.js:106"}, {"service": "@actual-app/web", "port": 3001, "port_in": "packages/sync-server/src/app.ts:173"}]` |  |  |
| starts |  | Web client |  | . | yarn, workspace, @actual-app/sync-server, start | project | dichiarato | package.json:22 | @actual-app/sync-server start | Forwards to the server. | yes |  |  | not measured |  | @actual-app/sync-server |  |  |  |  | 5006 | packages/sync-server/src/load-config.js:106 |  | web |  |  |  |  |  |  |
| starts |  |  |  | . | yarn, workspace, @actual-app/sync-server, start-monitor | project | dichiarato | package.json:23 | @actual-app/sync-server start-monitor | Forwards to the server with reload. | yes |  |  | not measured |  | @actual-app/sync-server |  |  |  |  | 5006 | packages/sync-server/src/load-config.js:106 |  | web |  |  |  |  |  |  |
| starts | @actual-app/sync-server | Web client |  | packages/sync-server | yarn build && node build/app.js | project | dichiarato | packages/sync-server/package.json:77 | yarn build && node build/app.js | Builds and starts the server, which serves the built client. |  | `{"commands": [{"name": "yarn build:browser", "at": "packages/sync-server/src/load-config.js:27"}]}` |  | not measured |  |  |  | yes |  |  | 5006 | packages/sync-server/src/load-config.js:106 |  | web |  |  |  |  |  |  |
| starts | @actual-app/sync-server |  |  | packages/sync-server | nodemon, --exec, yarn build && node build/app.js, --ignore, ./build/**/*, --ext, ts,js, build/app.js | project | dichiarato | packages/sync-server/package.json:78 | nodemon --exec | The server, rebuilt at every change. |  |  |  | not measured |  |  |  |  |  |  | 5006 | packages/sync-server/src/load-config.js:106 |  | web |  |  |  |  |  |  |
| starts | @actual-app/sync-server | Web client |  | . | node, build/app.js | project | dichiarato | sync-server.Dockerfile:77 | build/app.js | The server of the image built from the sources. |  |  | It runs in /app of the image. | not measured |  |  |  |  |  |  | 5006 | sync-server.Dockerfile:76 |  | web |  |  |  |  |  |  |
| starts | @actual-app/sync-server | Web client |  | . | node, app.js | project | dichiarato | packages/sync-server/docker/ubuntu.Dockerfile:54 | app.js | The server of the published images. |  |  | It runs in /app of the image. | not measured | packages/sync-server/docker/alpine.Dockerfile:63 |  |  |  |  |  | 5006 | packages/sync-server/docker/ubuntu.Dockerfile:53 |  | web |  |  |  |  |  |  |
| starts | @actual-app/sync-server | Web client |  | . | docker, run, --detach, --network=host, --name, actual-server, actualbudget/actual-server-testing | ci | dichiarato | .github/workflows/docker-nightly.yml:98 | docker run --detach --network=host | Checks that the image starts, with the health check of the compose file. |  |  |  | not measured | .github/workflows/docker-release.yml:103, .github/workflows/docker-release.yml:129 |  | `[{"root": ".", "argv": ["yarn", "build:server"], "declared_in": ".github/workflows/docker-nightly.yml:84"}]` |  |  |  | 5006 | packages/sync-server/docker/ubuntu.Dockerfile:53 |  | web |  |  |  |  |  |  |
| starts | @actual-app/sync-server | Web client |  | packages/sync-server | docker, compose, up, --detach | project | dichiarato | packages/docs/docs/install/docker.md:37 | docker compose up --detach | Starts the published image of the server. |  |  | It pulls docker.io/actualbudget/actual-server:latest, not the checkout. | not measured |  |  |  |  |  |  | 5006 | packages/sync-server/docker-compose.yml:7 |  | web |  | yes | packages/sync-server/docker-compose.yml:3 |  |  |  |
| starts | @actual-app/sync-server | Web client |  | . | actual-server | project | dichiarato | packages/sync-server/package.json:12 | actual-server | The binary of the published package. |  |  |  | not measured |  |  |  |  |  |  | 5006 | packages/sync-server/src/load-config.js:106 |  | web |  |  |  |  |  |  |
| starts |  | Desktop app |  | . | yarn desktop-dependencies && npm-run-all --parallel 'start:desktop-*' | project | dichiarato | package.json:25 | npm-run-all --parallel 'start:desktop-*' | The desktop app for development, on Windows, macOS and Linux: core watch, client, built client for the server and Electron. | yes |  |  | not measured |  | desktop-electron, @actual-app/web, @actual-app/core |  | yes |  |  | 3001 | packages/desktop-electron/index.ts:563 |  | webview |  |  |  |  |  |  |
| starts |  | Desktop app |  | . | yarn, workspace, desktop-electron, watch | project | dichiarato | package.json:31 | yarn workspace desktop-electron watch | Forwards to the shell. | yes |  |  | not measured |  | desktop-electron |  |  |  |  | 3001 | packages/desktop-electron/index.ts:563 |  | webview |  |  |  |  |  |  |
| starts |  | Web client |  | . | yarn, workspace, @actual-app/web, watch | project | dichiarato | package.json:29 | @actual-app/web watch | Forwards to the page of the desktop app. | yes |  |  | not measured |  | @actual-app/web |  |  |  |  | 3001 | packages/desktop-electron/index.ts:563 |  | webview |  |  |  |  |  |  |
| starts | desktop-electron | Desktop app |  | packages/desktop-electron | yarn build:dist && cross-env ACTUAL_DOCUMENT_DIR="../../data" ACTUAL_DATA_DIR="../../data" electron . | project | dichiarato | packages/desktop-electron/package.json:15 | electron . | Compiles the shell and starts Electron on the page of port 3001, on Windows, macOS and Linux. |  | `{"commands": [{"name": "yarn rebuild-electron", "at": "package.json:27"}, {"name": "yarn workspace @actual-app/core watch:node", "at": "package.json:28"}, {"name": "yarn workspace @actual-app/web watch", "at": "package.json:29"}]}` |  | not measured |  |  |  | yes |  |  | 3001 | packages/desktop-electron/index.ts:563 |  | webview |  |  |  |  |  |  |
| starts |  | Android app |  | . | yarn build:browser --mobile && yarn workspace mobile-client start:android | project | dichiarato | package.json:38 | yarn workspace mobile-client start:android | Builds the mobile client and starts the Android app. | yes |  |  | not measured |  | app |  | yes |  |  | 3001 | packages/mobile-client/package.json:18 |  | android |  |  |  |  |  |  |
| starts | mobile-client | Android app |  | packages/mobile-client | yarn build:android && cap run android --live-reload --port 3001 | project | dichiarato | packages/mobile-client/package.json:18 | cap run android --live-reload --port 3001 | Builds and runs the Android app, with the page of the development server. |  | `{"commands": [{"name": "yarn build:browser --mobile", "at": "package.json:38"}, {"name": "yarn start:browser", "at": "packages/mobile-client/package.json:18"}], "tools": [{"name": "Android SDK 36", "at": "packages/mobile-client/android/variables.gradle:3"}]}` |  | not measured |  | app |  | yes |  |  | 3001 | packages/mobile-client/package.json:18 |  | android |  |  |  |  |  |  |
| starts |  | iOS app |  | . | yarn build:browser --mobile && yarn workspace mobile-client start:ios | project | dichiarato | package.json:37 | yarn workspace mobile-client start:ios | Builds the mobile client and starts the iOS app. | yes |  |  | not measured |  | packages/mobile-client/ios/App |  | yes |  |  | 3001 | packages/mobile-client/package.json:17 |  | ios |  |  |  |  |  |  |
| starts | mobile-client | iOS app |  | packages/mobile-client | yarn build:ios && cap run ios --live-reload --port 3001 | project | dichiarato | packages/mobile-client/package.json:17 | cap run ios --live-reload --port 3001 | Builds and runs the iOS app. |  | `{"tools": [{"name": "xcodebuild", "at": "packages/mobile-client/package.json:12"}]}` |  | not measured |  | packages/mobile-client/ios/App |  | yes |  |  | 3001 | packages/mobile-client/package.json:17 |  | ios |  |  |  |  |  |  |
| starts |  | Component catalogue |  | . | yarn, workspace, @actual-app/components, start:storybook | project | dichiarato | package.json:35 | @actual-app/components start:storybook | Forwards to the catalogue. | yes |  |  | not measured |  | @actual-app/components |  |  |  |  | 6006 | packages/component-library/package.json:57 |  | web |  |  |  |  |  |  |
| starts | @actual-app/components | Component catalogue |  | packages/component-library | storybook, dev, -p, 6006 | project | dichiarato | packages/component-library/package.json:57 | storybook dev -p 6006 | The catalogue of the components. |  |  |  | not measured |  |  |  |  |  |  | 6006 | packages/component-library/package.json:57 |  | web |  |  |  |  |  |  |
| starts |  | Documentation site |  | . | yarn, workspace, docs, start | project | dichiarato | package.json:26 | yarn workspace docs start | Forwards to the documentation. | yes |  |  | not measured |  | docs |  |  |  |  |  |  |  | web |  |  |  |  |  |  |
| starts | docs | Documentation site |  | packages/docs | node scripts/generate-upcoming-release-notes.mjs && docusaurus start | project | dichiarato | packages/docs/package.json:7 | docusaurus start | The documentation for development. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  | web |  |  |  |  |  |  |
| starts | docs | Documentation site |  | packages/docs | docusaurus, serve | project | dichiarato | packages/docs/package.json:12 | docusaurus serve | Serves the built documentation. |  | `{"commands": [{"name": "yarn build", "at": "packages/docs/package.json:8"}]}` |  | not measured |  |  |  |  |  |  |  |  |  | web |  |  |  |  |  |  |
| builds |  |  |  | . | lage, build | project | dichiarato | package.json:36 | lage build | The build script of every package, in order. | yes |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn build:browser && yarn workspace @actual-app/sync-server build | project | dichiarato | package.json:39 | @actual-app/sync-server build | The client and the server. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, build:server | ci | dichiarato | .github/workflows/check.yml:98 | yarn build:server | The client and the server, in CI. |  |  |  | not measured | .github/workflows/docker-nightly.yml:84, .github/workflows/docker-release.yml:88, .github/workflows/publish-npm-packages.yml:59 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, build:server | project | dichiarato | sync-server.Dockerfile:42 | yarn build:server | The client and the server, in the image. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | ./bin/package-browser | project | dichiarato | package.json:40 | ./bin/package-browser | The client for browsers, with the translations. |  | `{"tools": [{"name": "git", "at": "bin/package-browser:30"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  | bin/package-browser | . | lage, $TASK, --to=@actual-app/web | project | dichiarato | bin/package-browser:39 | --to=@actual-app/web | The line of the script that builds; TASK is build:browser or build:mobile. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, build:browser | ci | dichiarato | .github/workflows/build.yml:104 | yarn build:browser | The client for browsers, in CI. |  |  |  | not measured | .github/workflows/netlify-release.yml:42 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, build:browser, --skip-translations | ci | dichiarato | .github/workflows/e2e-test.yml:50 | yarn build:browser --skip-translations | The client for the interface tests. |  | `{"env": [{"name": "REACT_APP_NETLIFY", "at": ".github/workflows/e2e-test.yml:49"}]}` |  | not measured | .github/workflows/vrt-update-generate.yml:89 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, build:browser, --mobile | ci | dichiarato | .github/workflows/publish-ios.yml:66 | yarn build:browser --mobile | The client for the mobile apps. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | ./bin/package-electron | project | dichiarato | package.json:41 | ./bin/package-electron | The desktop app with its installers. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | ./bin/package-electron, --skip-translations | ci | dichiarato | .github/workflows/electron-pr.yml:79 | ./bin/package-electron --skip-translations | The desktop app on the system of the runner. |  |  |  | not measured | .github/workflows/electron-master.yml:124, .github/workflows/electron-master.yml:115, .github/workflows/publish-nightly-electron.yml:102 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | ./bin/package-electron, --skip-translations, --skip-exe-build | ci | dichiarato | .github/workflows/publish-mac-app-store.yml:72 | --skip-exe-build | The sources of the desktop app without an installer. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/web |  | bin/package-electron | . | yarn, workspace, @actual-app/web, build, --mode=desktop | project | dichiarato | bin/package-electron:57 | build --mode=desktop | The client for the desktop shell. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/core |  | bin/package-electron | . | yarn, workspace, @actual-app/core, exec, tsgo, -p, tsconfig.json | project | dichiarato | bin/package-electron:64 | @actual-app/core exec tsgo | The declarations of the core. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, workspace, plugins-service, build | project | dichiarato | package.json:42 | yarn workspace plugins-service build | Forwards to the plugin worker. |  |  |  | not measured | bin/package-electron:55 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, build:plugins-service | ci | dichiarato | .github/workflows/check.yml:70 | yarn build:plugins-service | The plugin worker before the check of unused code. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, build, --scope=@actual-app/api | project | dichiarato | package.json:43 | --scope=@actual-app/api | The library and what it needs. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, build:api | ci | dichiarato | .github/workflows/build.yml:50 | yarn build:api | The library, in CI. |  |  |  | not measured | .github/workflows/api-browser-test.yml:38, .github/workflows/publish-npm-packages.yml:67 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, build, --scope=mobile-client | project | dichiarato | package.json:44 | --scope=mobile-client | The mobile apps and what they need. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, build:mobile | ci | dichiarato | .github/workflows/build.yml:129 | yarn build:mobile | The iOS and Android apps on a macOS runner. |  | `{"env": [{"name": "ANDROID_HOME", "at": ".github/workflows/build.yml:120"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, build, --scope=@actual-app/cli | project | dichiarato | package.json:45 | --scope=@actual-app/cli | The command line and what it needs. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, build:cli | ci | dichiarato | .github/workflows/build.yml:148 | yarn build:cli | The command line, in CI. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, workspace, docs, build | project | dichiarato | package.json:46 | yarn workspace docs build | Forwards to the documentation. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, workspace, @actual-app/components, build:storybook | project | dichiarato | package.json:47 | @actual-app/components build:storybook | Forwards to the catalogue. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, workspace, @actual-app/web, build:browser | project | dichiarato | package.json:30 | @actual-app/web build:browser | The client that the embedded server serves. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, workspace, @actual-app/core, watch:node | project | dichiarato | package.json:28 | @actual-app/core watch:node | Forwards to the watch of the desktop bundle. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | actual |  |  | . | yarn, workspace, plugins-service, watch | project | dichiarato | package.json:33 | yarn workspace plugins-service watch | Forwards to the watch of the plugin worker. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/api |  |  | packages/api | vite build && tsgo --emitDeclarationOnly && vite build --config vite.browser.config.mts | project | dichiarato | packages/api/package.json:52 | vite.browser.config.mts | The Node and browser bundles and the types. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/cli |  |  | packages/cli | vite, build | project | dichiarato | packages/cli/package.json:30 | vite build | The bundle of the command line. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/cli |  |  | . | yarn, workspace, @actual-app/cli, build | ci | dichiarato | .github/workflows/publish-npm-packages.yml:74 | yarn workspace @actual-app/cli build | The command line before its publication. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/components |  |  | packages/component-library | storybook, build | project | dichiarato | packages/component-library/package.json:58 | storybook build | The static catalogue. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/crdt |  |  | packages/crdt | yarn run build:node && tsgo -b | project | dichiarato | packages/crdt/package.json:37 | yarn run build:node && tsgo -b | The bundle and the types. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/crdt |  |  | packages/crdt | vite, build | project | dichiarato | packages/crdt/package.json:35 | vite build | The bundle. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/crdt |  |  | packages/crdt | yarn, build | ci | dichiarato | .github/workflows/build.yml:78 | cd packages/crdt && yarn build | The protocol, in CI. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/crdt |  |  | . | yarn, workspace, @actual-app/crdt, build | ci | dichiarato | .github/workflows/publish-crdt.yml:73 | yarn workspace @actual-app/crdt build | The protocol before its publication. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/web |  |  | packages/desktop-client | vite, build | project | dichiarato | packages/desktop-client/package.json:141 | vite build | The client, production mode. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/web |  |  | packages/desktop-client | vite, build, --mode=browser | project | dichiarato | packages/desktop-client/package.json:142 | vite build --mode=browser | The client for browsers. |  | `{"commands": [{"name": "yarn workspace plugins-service build", "at": "packages/desktop-client/vite.config.mts:301"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/web |  |  | packages/desktop-client | vite, build, --mode=mobile | project | dichiarato | packages/desktop-client/package.json:143 | vite build --mode=mobile | The client for the mobile apps. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | desktop-electron |  |  | packages/desktop-electron | yarn build:dist && electron-builder | project | dichiarato | packages/desktop-electron/package.json:10 | yarn build:dist && electron-builder | The installers of the system it runs on. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | desktop-electron |  |  | packages/desktop-electron | tsgo && yarn copy-static-assets | project | dichiarato | packages/desktop-electron/package.json:11 | tsgo && yarn copy-static-assets | The compiled shell. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | desktop-electron |  |  | packages/desktop-electron | electron-builder --mac mas --arm64 --config.mac.bundleVersion="$(date -u +%Y%m%d%H%M)" | project | dichiarato | packages/desktop-electron/package.json:17 | electron-builder --mac mas --arm64 | The Mac App Store build. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | desktop-electron |  |  | . | yarn, workspace, desktop-electron, build:mas | ci | dichiarato | .github/workflows/publish-mac-app-store.yml:86 | desktop-electron build:mas | The signed Mac App Store build. |  | `{"env": [{"name": "CSC_LINK", "at": ".github/workflows/publish-mac-app-store.yml:82"}, {"name": "CSC_INSTALLER_LINK", "at": ".github/workflows/publish-mac-app-store.yml:84"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | desktop-electron |  |  | packages/desktop-electron | electron-builder, --mac, mas-dev, --arm64 | project | dichiarato | packages/desktop-electron/package.json:18 | electron-builder --mac mas-dev --arm64 | The development build for the Mac App Store. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | docs |  |  | packages/docs | node scripts/generate-upcoming-release-notes.mjs && docusaurus build | project | dichiarato | packages/docs/package.json:8 | docusaurus build | The static documentation. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/core |  |  | packages/loot-core | cross-env, NODE_ENV=production, vite, build, --config, ./vite.desktop.config.mts | project | dichiarato | packages/loot-core/package.json:188 | vite build --config ./vite.desktop.config.mts | The desktop bundle of the core. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/core |  |  | packages/loot-core | cross-env, NODE_ENV=development, vite, build, --config, ./vite.desktop.config.mts, --watch | project | dichiarato | packages/loot-core/package.json:189 | vite.desktop.config.mts --watch | The desktop bundle of the core, rebuilt at every change. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/core |  |  | packages/loot-core | tsgo, -b | project | dichiarato | packages/loot-core/package.json:194 | tsgo -b | The types of the core. |  |  | The browser worker is built by the Vite configuration of the client. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | mobile-client |  |  | packages/mobile-client | yarn build:ios && yarn build:android | project | dichiarato | packages/mobile-client/package.json:16 | yarn build:ios && yarn build:android | Both apps. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | mobile-client |  |  | packages/mobile-client | yarn sync:ios && xcodebuild -workspace ios/App/App.xcworkspace -scheme App -archivePath ./build/App.xcarchive archive CODE_SIGN_IDENTITY="" CODE_SIGNING_REQUIRED=NO CODE_SIGNING_ALLOWED=NO | project | dichiarato | packages/mobile-client/package.json:12 | xcodebuild -workspace ios/App/App.xcworkspace | The unsigned iOS archive. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | mobile-client |  |  | packages/mobile-client | yarn sync:android && cd android/ && ./gradlew assembleDebug && cp ./app/build/outputs/apk/debug/app-debug.apk ../build/ | project | dichiarato | packages/mobile-client/package.json:13 | ./gradlew assembleDebug | The debug APK. |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | app |  | packages/mobile-client/package.json:13 | packages/mobile-client/android | ./gradlew, assembleDebug | project | dichiarato | packages/mobile-client/package.json:13 | ./gradlew assembleDebug | The part of the script that Gradle runs. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | plugins-service |  |  | packages/plugins-service | cross-env, NODE_ENV=production, vite, build | project | dichiarato | packages/plugins-service/package.json:9 | NODE_ENV=production vite build | The plugin worker. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | plugins-service |  |  | packages/plugins-service | cross-env, NODE_ENV=development, vite, build | project | dichiarato | packages/plugins-service/package.json:10 | NODE_ENV=development vite build | The plugin worker for development. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | plugins-service |  |  | packages/plugins-service | cross-env, NODE_ENV=development, vite, build, --watch | project | dichiarato | packages/plugins-service/package.json:11 | vite build --watch | The plugin worker, rebuilt at every change. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/sync-server |  |  | packages/sync-server | vite, build | project | dichiarato | packages/sync-server/package.json:79 | vite build | The server, its binary and its scripts. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @actual-app/sync-server |  |  | . | yarn, workspace, @actual-app/sync-server, build | ci | dichiarato | .github/workflows/build.yml:176 | yarn workspace @actual-app/sync-server build | The server, in CI. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| debug | desktop-electron | Desktop app |  | packages/desktop-electron |  | project | dichiarato | packages/desktop-electron/index.ts:331 | execArgv: ['--inspect'] | In development the shell starts the backend and the embedded server with the inspector, and opens the developer tools of the window. |  |  | It comes with the watch start; the main process itself has no inspector. | not measured |  |  |  |  |  |  |  |  |  | webview |  |  |  |  | `{"tool": "electron utilityProcess", "type": "node", "request": "launch", "execArgv": ["--inspect"]}` |  |
| debug | @actual-app/web | Web client |  | . | yarn, workspace, @actual-app/web, run, playwright, test, --headed, --debug, accounts.test.ts | project | dichiarato | AGENTS.md:445 | playwright test --headed --debug accounts.test.ts | Steps through one interface test in a visible browser. |  |  |  | not measured | packages/docs/docs/contributing/testing.md:103 |  |  |  |  |  |  |  |  | web |  | yes | packages/desktop-client/playwright.config.ts:7 |  |  | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | before | rests_on | needs | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | @actual-app/cli | Command line | packages/cli | node, dist/cli.js | proposal | proposto | Runs the command line from the checkout. | The manifest names dist/cli.js as the binary and the build writes it; no script starts it. |  | `[{"root": ".", "argv": ["yarn", "build:cli"], "declared_in": "package.json:45"}]` | packages/cli/package.json:12, packages/cli/vite.config.ts:27 | `{"env": [{"name": "ACTUAL_SERVER_URL", "at": "packages/cli/src/config.ts:174"}, {"name": "ACTUAL_PASSWORD", "at": "packages/cli/src/config.ts:181"}]}` | Every data command needs a server and its password or session; it has no interface of one of the surfaces. | not measured |
| debug | @actual-app/sync-server |  | packages/sync-server | node, --inspect, build/app.js | proposal | proposto | Starts the server with the inspector. | The start runs node on build/app.js with source maps, and attaching to the inspector is Node's convention. |  | `[{"root": ".", "argv": ["yarn", "workspace", "@actual-app/sync-server", "build"], "declared_in": ".github/workflows/build.yml:176"}]` | packages/sync-server/package.json:77, packages/sync-server/vite.config.mts:34 |  |  | not measured |
| debug | @actual-app/cli |  | packages/cli | node, --inspect, dist/cli.js | proposal | proposto | Runs the command line with the inspector. | The binary is a Node program, and attaching to the inspector is Node's convention. |  | `[{"root": ".", "argv": ["yarn", "build:cli"], "declared_in": "package.json:45"}]` | packages/cli/package.json:12, packages/cli/vite.config.ts:27 |  |  | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NODE_ENV | Development proxies the client and drops the rate limit; production serves the build. | no | @actual-app/sync-server, @actual-app/core, mobile-client | starts, tests, builds | packages/sync-server/src/app.ts:38 | no | packages/sync-server/src/load-config.js:84 | `[{"where": "dockerfile", "at": "sync-server.Dockerfile:68", "how": "literal"}, {"where": "script", "at": "package.json:24", "how": "literal"}, {"where": "script", "at": "packages/sync-server/package.json:81", "how": "literal"}]` |  |
| PORT | Port of the development server, of the static servers of the tests and, as a fallback, of the sync server. | no | @actual-app/sync-server, @actual-app/web, @actual-app/api | starts, tests | packages/desktop-client/vite.config.mts:358 | no | packages/sync-server/src/load-config.js:106 | `[{"where": "script", "at": "packages/desktop-client/bin/watch-browser:6", "how": "literal"}, {"where": "script", "at": "packages/desktop-client/package.json:138", "how": "literal"}]` |  |
| ACTUAL_PORT | Port of the sync server. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:107 | no | packages/sync-server/src/load-config.js:106 | `[{"where": "script", "at": "packages/desktop-electron/index.ts:439", "how": "reference"}]` |  |
| ACTUAL_HOSTNAME | Address the sync server listens on. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:113 | no | packages/sync-server/src/load-config.js:112 | `[{"where": "script", "at": "packages/desktop-electron/index.ts:440", "how": "reference"}]` |  |
| ACTUAL_DATA_DIR | Data folder of the server, of the desktop app, of the library and of the command line. | no | @actual-app/sync-server, desktop-electron, @actual-app/core, @actual-app/cli | starts, tests, builds | packages/sync-server/src/load-config.js:19 | no | packages/sync-server/src/load-config.js:100 | `[{"where": "script", "at": "packages/desktop-electron/package.json:15", "how": "literal"}, {"where": "script", "at": "packages/desktop-electron/e2e/fixtures.ts:56", "how": "reference"}, {"where": "script", "at": "packages/loot-core/vite.config.mts:116", "how": "literal"}]` |  |
| ACTUAL_DOCUMENT_DIR | Folder that holds the budgets. | no | desktop-electron, @actual-app/core | starts, tests, builds | packages/loot-core/src/server/main.ts:161 | no | packages/desktop-electron/index.ts:74 | `[{"where": "script", "at": "packages/desktop-electron/package.json:15", "how": "literal"}, {"where": "script", "at": "packages/desktop-electron/e2e/fixtures.ts:55", "how": "reference"}, {"where": "script", "at": "packages/loot-core/vite.config.mts:117", "how": "literal"}]` |  |
| ACTUAL_SERVER_FILES | Folder of the account database. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:122 | no | packages/sync-server/src/load-config.js:121 | `[{"where": "script", "at": "packages/desktop-electron/index.ts:441", "how": "reference"}]` |  |
| ACTUAL_USER_FILES | Folder of the budget files. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:131 | no | packages/sync-server/src/load-config.js:130 | `[{"where": "script", "at": "packages/desktop-electron/index.ts:442", "how": "reference"}]` |  |
| ACTUAL_WEB_ROOT | Folder of the built client. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:137 | no | packages/sync-server/src/load-config.js:136 | `[{"where": "script", "at": "packages/desktop-electron/index.ts:444", "how": "reference"}]` |  |
| ACTUAL_CONFIG_PATH | Path of config.json. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:327 | no | packages/sync-server/src/load-config.js:333 | `[{"where": "script", "at": "packages/sync-server/bin/actual-server.js:96", "how": "reference"}]` |  |
| ACTUAL_LOGIN_METHOD | Default login method: password, header or openid. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:143 | no | packages/sync-server/src/load-config.js:142 |  |  |
| ACTUAL_ALLOWED_LOGIN_METHODS | Login methods that are allowed. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:149 | no | packages/sync-server/src/load-config.js:148 |  |  |
| ACTUAL_SIMPLEFIN_ALLOWED_NETWORKS | Private networks a SimpleFIN server may be on. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:155 | no | packages/sync-server/src/load-config.js:154 |  | SimpleFIN server on a private network |
| ACTUAL_TRUSTED_PROXIES | Proxies whose forwarded addresses are trusted. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:167 | no | packages/sync-server/src/load-config.js:160 |  |  |
| ACTUAL_TRUSTED_AUTH_PROXIES | Proxies that may send the login header. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:173 | no | packages/sync-server/src/load-config.js:172 |  | header login |
| ACTUAL_HTTPS_KEY | Key of the HTTPS certificate, or its path. | yes | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:183 | no | packages/sync-server/src/load-config.js:182 |  | HTTPS |
| ACTUAL_HTTPS_CERT | HTTPS certificate, or its path. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:190 | no | packages/sync-server/src/load-config.js:189 |  | HTTPS |
| ACTUAL_UPLOAD_FILE_SYNC_SIZE_LIMIT_MB | Largest sync request. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:201 | no | packages/sync-server/src/load-config.js:200 |  |  |
| ACTUAL_UPLOAD_SYNC_ENCRYPTED_FILE_SYNC_SIZE_LIMIT_MB | Largest encrypted file. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:208 | no | packages/sync-server/src/load-config.js:207 |  |  |
| ACTUAL_UPLOAD_FILE_SIZE_LIMIT_MB | Largest JSON request. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:215 | no | packages/sync-server/src/load-config.js:214 |  |  |
| ACTUAL_OPENID_DISCOVERY_URL | Discovery address of the identity provider. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:226 | no | packages/sync-server/src/load-config.js:225 |  | OpenID login set at start |
| ACTUAL_OPENID_PROVIDER_NAME | Name of the provider without discovery. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:235 | no | packages/sync-server/src/load-config.js:233 |  | OpenID login set at start |
| ACTUAL_OPENID_AUTHORIZATION_ENDPOINT | Authorization endpoint without discovery. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:241 | no | packages/sync-server/src/load-config.js:239 |  | OpenID login set at start |
| ACTUAL_OPENID_TOKEN_ENDPOINT | Token endpoint without discovery. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:247 | no | packages/sync-server/src/load-config.js:245 |  | OpenID login set at start |
| ACTUAL_OPENID_USERINFO_ENDPOINT | User information endpoint without discovery. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:253 | no | packages/sync-server/src/load-config.js:251 |  | OpenID login set at start |
| ACTUAL_OPENID_CLIENT_ID | Client of the identity provider. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:260 | no | packages/sync-server/src/load-config.js:259 |  | OpenID login set at start |
| ACTUAL_OPENID_CLIENT_SECRET | Secret of the client of the identity provider. | yes | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:266 | no | packages/sync-server/src/load-config.js:265 |  | OpenID login set at start |
| ACTUAL_OPENID_CLIENT_SECRET_FILE | Path of a file with that secret. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:350 | no |  |  | OpenID secret from a file |
| ACTUAL_OPENID_SERVER_HOSTNAME | Public address of the server, for the return of the login. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:272 | no | packages/sync-server/src/load-config.js:271 |  | OpenID login set at start |
| ACTUAL_OPENID_AUTH_METHOD | OpenID Connect or plain OAuth 2. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:278 | no | packages/sync-server/src/load-config.js:277 |  |  |
| ACTUAL_OPENID_ENFORCE | Offers only OpenID when it is set up. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:293 | no | packages/sync-server/src/load-config.js:292 |  |  |
| ACTUAL_TOKEN_EXPIRATION | Life of a session. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:286 | no | packages/sync-server/src/load-config.js:285 |  |  |
| ACTUAL_USER_CREATION_MODE | Whether an OpenID login creates its user. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:300 | no | packages/sync-server/src/load-config.js:299 |  |  |
| ACTUAL_GITHUB_TOKEN | GitHub token of the plugin proxy. | yes | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:310 | no | packages/sync-server/src/load-config.js:309 |  | authenticated plugin downloads |
| ACTUAL_GITHUB_TOKEN_FILE | Path of a file with that token. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:351 | no |  |  | GitHub token from a file |
| ACTUAL_CORS_PROXY_ENABLED | Switches the plugin proxy on. | no | @actual-app/sync-server | starts | packages/sync-server/src/load-config.js:320 | no | packages/sync-server/src/load-config.js:319 |  | plugin proxy |
| ACTUAL_SERVER_SELF_SIGNED_CERT | Certificate the desktop backend trusts. | no | desktop-electron | starts | packages/desktop-electron/server.ts:114 | no |  | `[{"where": "script", "at": "packages/desktop-electron/index.ts:321", "how": "reference"}]` | server with a self-signed certificate |
| lootCoreScript | Path of the core bundle, set by the main process. | no | desktop-electron | starts | packages/desktop-electron/server.ts:61 | yes |  | `[{"where": "script", "at": "packages/desktop-electron/index.ts:56", "how": "literal"}]` |  |
| EXECUTION_CONTEXT | Tells the shell it runs under the tests. | no | desktop-electron | tests | packages/desktop-electron/index.ts:53 | no |  | `[{"where": "script", "at": "packages/desktop-electron/e2e/fixtures.ts:57", "how": "literal"}]` |  |
| CC_target | C compiler of the arm64 pass. | no | desktop-electron | builds | packages/desktop-electron/beforePackHook.ts:27 | no |  | `[{"where": "script", "at": "packages/desktop-electron/beforePackHook.ts:24", "how": "literal"}]` |  |
| CXX_target | C++ compiler of the arm64 pass. | no | desktop-electron | builds | packages/desktop-electron/beforePackHook.ts:28 | no |  | `[{"where": "script", "at": "packages/desktop-electron/beforePackHook.ts:25", "how": "literal"}]` |  |
| npm_config_force_build | Forces the native modules to be compiled. | no | desktop-electron | builds | packages/desktop-electron/beforePackHook.ts:33 | no |  | `[{"where": "script", "at": "packages/desktop-electron/beforePackHook.ts:33", "how": "literal"}]` |  |
| NODE_OPTIONS | Memory limit of the builds and module flags of the tests; Node reads it. | no | actual, @actual-app/sync-server | builds, tests | bin/package-electron:52 | no |  | `[{"where": "script", "at": "bin/package-electron:52", "how": "literal"}, {"where": "dockerfile", "at": "sync-server.Dockerfile:33", "how": "literal"}, {"where": "script", "at": "packages/sync-server/package.json:81", "how": "literal"}]` |  |
| CI | Reporters, workers and retries of the tests. | no | actual, @actual-app/web, @actual-app/api, @actual-app/core, @actual-app/components, @actual-app/crdt, @actual-app/ci-actions, desktop-electron, eslint-plugin-actual, @actual-app/sync-server | tests, builds | packages/desktop-client/playwright.config.ts:11 | no | bin/package-electron:6 | `[{"where": "ci", "at": ".github/workflows/build.yml:8", "how": "literal"}]` |  |
| VITEST | Set by vitest itself; leaves the backend build out of a test run. | no | @actual-app/web, @actual-app/api | tests | packages/desktop-client/vite.config.mts:263 | no |  |  |  |
| HTTPS | Serves the client with a self-signed certificate. | no | @actual-app/web | starts | packages/desktop-client/vite.config.mts:441 | no |  | `[{"where": "compose", "at": "docker-compose.yml:12", "how": "reference"}, {"where": "docs", "at": "packages/desktop-client/README.md:38", "how": "literal"}]` | HTTPS of the development server |
| BROWSER | Browser that Vite opens, or none. | no | @actual-app/web | starts | packages/desktop-client/vite.config.mts:359 | no |  | `[{"where": "script", "at": "packages/desktop-client/package.json:140", "how": "literal"}, {"where": "script", "at": "bin/docker-start:13", "how": "literal"}]` |  |
| BROWSER_OPEN | Address that Vite opens. | no | @actual-app/web | starts | packages/desktop-client/vite.config.mts:311 | no |  | `[{"where": "script", "at": "package.json:24", "how": "literal"}]` |  |
| REACT_APP_NETLIFY | Marks a build as not of production; the interface tests need it. | no | @actual-app/core | builds, tests | packages/loot-core/src/shared/environment.browser.ts:2 | no |  | `[{"where": "ci", "at": ".github/workflows/e2e-test.yml:49", "how": "literal"}]` | button that creates a test file in a production build |
| REACT_APP_REVIEW_ID | Identifier of a preview build. | no | @actual-app/web | builds | packages/desktop-client/src/util/versions.ts:54 | no |  | `[{"where": "script", "at": "packages/desktop-client/vite.config.mts:271", "how": "reference"}]` |  |
| REVIEW_ID | Identifier of a Netlify preview, set by Netlify. | no | @actual-app/web | builds | packages/desktop-client/vite.config.mts:270 | no |  |  |  |
| BRANCH | Branch of a Netlify preview, set by Netlify. | no | @actual-app/web | builds | packages/desktop-client/vite.config.mts:272 | no |  |  |  |
| REACT_APP_BRANCH | Branch whose theme catalogue is read. | no | @actual-app/web | builds | packages/desktop-client/src/hooks/useThemeCatalog.ts:5 | no | packages/desktop-client/src/hooks/useThemeCatalog.ts:5 | `[{"where": "script", "at": "packages/desktop-client/vite.config.mts:272", "how": "reference"}]` |  |
| COMMIT_REF | Commit of a Netlify build, set by Netlify. | no | @actual-app/web | builds | packages/desktop-client/vite.config.mts:280 | no |  |  |  |
| GITHUB_SHA | Commit of a GitHub Actions build, set by the runner. | no | @actual-app/web | builds | packages/desktop-client/vite.config.mts:280 | no |  |  |  |
| GITHUB_REF_TYPE | Tells a tag build, set by the runner. | no | @actual-app/web | builds | packages/desktop-client/vite.config.mts:279 | no |  |  |  |
| REACT_APP_COMMIT_REF | Commit shown in the version. | no | @actual-app/web | builds | packages/desktop-client/src/browser-preload.js:25 | no |  | `[{"where": "script", "at": "packages/desktop-client/vite.config.mts:282", "how": "reference"}]` |  |
| REACT_APP_BACKEND_WORKER_HASH | Hash of the worker bundle, set by the build. | no | @actual-app/web | starts, builds | packages/desktop-client/src/browser-preload.js:60 | yes |  | `[{"where": "script", "at": "packages/desktop-client/bin/watch-browser:7", "how": "literal"}, {"where": "script", "at": "packages/desktop-client/vite.config.mts:304", "how": "reference"}]` |  |
| REACT_APP_NEWS_FEED_URL | Another address of the news feed. | no | @actual-app/web | builds, starts | packages/desktop-client/src/news/fetchNewsFeed.ts:29 | no | packages/desktop-client/src/news/fetchNewsFeed.ts:16 |  |  |
| REACT_APP_IS_PIKAPODS | Changes the text of the update notice on PikaPods. | no | @actual-app/web | builds | packages/desktop-client/src/components/FinancesApp.tsx:175 | no | packages/desktop-client/src/components/FinancesApp.tsx:175 |  |  |
| PUBLIC_URL | Base address from which the worker reads its files. | no | @actual-app/core | builds | packages/loot-core/vite.config.mts:115 | no | packages/loot-core/vite.config.mts:115 |  |  |
| E2E_PORT | Port of the client under test. | no | @actual-app/web | tests | packages/desktop-client/playwright.config.ts:5 | no | packages/desktop-client/playwright.config.ts:5 | `[{"where": "ci", "at": ".github/workflows/e2e-test.yml:88", "how": "literal"}]` |  |
| E2E_WORKERS | Workers of the interface tests. | no | @actual-app/web | tests | packages/desktop-client/playwright.config.ts:11 | no | packages/desktop-client/playwright.config.ts:11 |  |  |
| E2E_START_URL | Address of a client already running. | no | @actual-app/web, actual | tests | packages/desktop-client/playwright.config.ts:20 | no | bin/run-vrt:9 | `[{"where": "docs", "at": "packages/desktop-client/README.md:22", "how": "literal"}]` |  |
| E2E_USE_BUILD | Tests the built client instead of the development server. | no | @actual-app/web | tests | packages/desktop-client/playwright.config.ts:43 | no |  | `[{"where": "ci", "at": ".github/workflows/e2e-test.yml:70", "how": "literal"}]` |  |
| E2E_STORAGE_BACKEND | Storage engine the interface tests run on. | no | @actual-app/web | tests | packages/desktop-client/e2e/fixtures.ts:42 | no |  | `[{"where": "ci", "at": ".github/workflows/e2e-test.yml:125", "how": "literal"}]` |  |
| VRT | Turns the screenshots on. | no | @actual-app/web | tests | packages/desktop-client/e2e/fixtures.ts:81 | no |  | `[{"where": "script", "at": "packages/desktop-client/package.json:148", "how": "literal"}]` |  |
| SHARD_TOTAL | Number of shards in CI. | no |  | tests | .github/workflows/e2e-test.yml:93 | yes | .github/workflows/e2e-test.yml:92 | `[{"where": "ci", "at": ".github/workflows/e2e-test.yml:92", "how": "variable"}]` |  |
| TZ | Time zone a test sets for itself. | no | @actual-app/core | tests | packages/loot-core/src/server/schedules/app.test.ts:853 | no |  | `[{"where": "script", "at": "packages/loot-core/src/server/schedules/app.test.ts:854", "how": "literal"}]` |  |
| ACTUAL_SERVER_URL | Address of the server for the command line and the library. | no | @actual-app/cli, @actual-app/core | starts | packages/cli/src/config.ts:174 | yes |  |  |  |
| ACTUAL_PASSWORD | Password of the server; a session or an API key may stand for it. | yes | @actual-app/cli | starts | packages/cli/src/config.ts:181 | yes |  |  |  |
| ACTUAL_PASSWORD_FILE | Path of a file with the password. | no | @actual-app/cli | starts | packages/cli/src/config.ts:180 | no |  |  |  |
| ACTUAL_SESSION_TOKEN | Session or API key, instead of the password. | yes | @actual-app/cli | starts | packages/cli/src/config.ts:187 | no |  |  |  |
| ACTUAL_SESSION_TOKEN_FILE | Path of a file with the session. | no | @actual-app/cli | starts | packages/cli/src/config.ts:186 | no |  |  |  |
| ACTUAL_SYNC_ID | Budget the commands work on. | no | @actual-app/cli | starts | packages/cli/src/config.ts:191 | no |  |  | commands on a budget |
| ACTUAL_ENCRYPTION_PASSWORD | Password of an encrypted budget. | yes | @actual-app/cli | starts | packages/cli/src/config.ts:202 | no |  |  | encrypted budgets |
| ACTUAL_ENCRYPTION_PASSWORD_FILE | Path of a file with that password. | no | @actual-app/cli | starts | packages/cli/src/config.ts:201 | no |  |  | encrypted budgets |
| ACTUAL_CACHE_TTL | Seconds a synced budget is reused. | no | @actual-app/cli | starts | packages/cli/src/config.ts:220 | no | packages/cli/src/config.ts:224 |  |  |
| ACTUAL_LOCK_TIMEOUT | Seconds to wait for the lock. | no | @actual-app/cli | starts | packages/cli/src/config.ts:231 | no | packages/cli/src/config.ts:235 |  |  |
| ACTUAL_NO_LOCK | Switches the lock off. | no | @actual-app/cli | starts | packages/cli/src/config.ts:244 | no | packages/cli/src/config.ts:246 |  |  |
| ANDROID_HOME | Android SDK; Gradle reads it. | no |  | builds | .github/workflows/build.yml:120 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:120", "how": "literal"}]` |  |
| ANDROID_SDK_ROOT | Older name of the Android SDK. | no |  | builds | .github/workflows/build.yml:121 | no |  | `[{"where": "ci", "at": ".github/workflows/build.yml:121", "how": "literal"}]` |  |
| XCODEBUILD_AUTH_ARGS | Arguments with which xcodebuild signs in to App Store Connect. | no | mobile-client | release | packages/mobile-client/package.json:14 | no | packages/mobile-client/package.json:14 | `[{"where": "ci", "at": ".github/workflows/publish-ios.yml:102", "how": "reference"}]` |  |
| APPLE_TEAM_ID | Team of the Apple signature. | yes | mobile-client | release | packages/mobile-client/package.json:14 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-ios.yml:98", "how": "secret"}, {"where": "ci", "at": ".github/workflows/electron-master.yml:121", "how": "secret"}]` |  |
| APPLE_ID | Account of the notarization; electron-builder reads it. | yes |  | release | .github/workflows/electron-master.yml:119 | yes |  | `[{"where": "ci", "at": ".github/workflows/electron-master.yml:119", "how": "secret"}, {"where": "ci", "at": ".github/workflows/publish-nightly-electron.yml:96", "how": "secret"}]` |  |
| APPLE_APP_SPECIFIC_PASSWORD | Password of the notarization. | yes |  | release | .github/workflows/electron-master.yml:120 | yes |  | `[{"where": "ci", "at": ".github/workflows/electron-master.yml:120", "how": "secret"}, {"where": "ci", "at": ".github/workflows/publish-nightly-electron.yml:97", "how": "secret"}]` |  |
| CSC_LINK | Certificate that signs the desktop app. | yes | desktop-electron | release, builds | packages/desktop-electron/afterSignHook.ts:9 | no |  | `[{"where": "ci", "at": ".github/workflows/electron-master.yml:118", "how": "secret"}, {"where": "ci", "at": ".github/workflows/publish-mac-app-store.yml:82", "how": "secret"}]` | signature of the Mac app |
| CSC_KEY_PASSWORD | Password of that certificate. | yes |  | release | .github/workflows/electron-master.yml:117 | yes |  | `[{"where": "ci", "at": ".github/workflows/electron-master.yml:117", "how": "secret"}, {"where": "ci", "at": ".github/workflows/publish-mac-app-store.yml:83", "how": "secret"}]` |  |
| CSC_INSTALLER_LINK | Certificate of the Mac installer. | yes |  | release | .github/workflows/publish-mac-app-store.yml:84 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-mac-app-store.yml:84", "how": "secret"}]` |  |
| CSC_INSTALLER_KEY_PASSWORD | Password of that certificate. | yes |  | release | .github/workflows/publish-mac-app-store.yml:85 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-mac-app-store.yml:85", "how": "secret"}]` |  |
| PROFILE_BASE64 | Provisioning profile of the Mac App Store. | yes |  | release | .github/workflows/publish-mac-app-store.yml:77 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-mac-app-store.yml:76", "how": "secret"}]` |  |
| P12_BASE64 | Certificate that signs the iOS app. | yes |  | release | .github/workflows/publish-ios.yml:70 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-ios.yml:70", "how": "secret"}]` |  |
| P12_PASSWORD | Password of that certificate. | yes |  | release | .github/workflows/publish-ios.yml:71 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-ios.yml:71", "how": "secret"}]` |  |
| API_KEY_P8 | Key of App Store Connect. | yes |  | release | .github/workflows/publish-ios.yml:91 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-ios.yml:91", "how": "secret"}]` |  |
| API_KEY_ID | Identifier of that key. | yes |  | release | .github/workflows/publish-ios.yml:99 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-ios.yml:99", "how": "secret"}]` |  |
| API_ISSUER_ID | Issuer of that key. | yes |  | release | .github/workflows/publish-ios.yml:100 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-ios.yml:100", "how": "secret"}]` |  |
| APP_STORE_CONNECT_KEY_IDENTIFIER | Identifier of the upload key. | yes |  | release | .github/actions/app-store-connect-publish/action.yml:31 | yes |  | `[{"where": "ci", "at": ".github/actions/app-store-connect-publish/action.yml:31", "how": "reference"}]` |  |
| APP_STORE_CONNECT_ISSUER_ID | Issuer of the upload key. | yes |  | release | .github/actions/app-store-connect-publish/action.yml:32 | yes |  | `[{"where": "ci", "at": ".github/actions/app-store-connect-publish/action.yml:32", "how": "reference"}]` |  |
| APP_STORE_CONNECT_PRIVATE_KEY | Upload key. | yes |  | release | .github/actions/app-store-connect-publish/action.yml:33 | yes |  | `[{"where": "ci", "at": ".github/actions/app-store-connect-publish/action.yml:33", "how": "reference"}]` |  |
| MICROSOFT_STORE_CLIENT_SECRET | Secret of the store application. | yes |  | release | .github/workflows/publish-microsoft-store.yml:98 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-microsoft-store.yml:98", "how": "secret"}]` |  |
| MICROSOFT_STORE_CLIENT_ID | Identifier of the store application. | yes |  | release | .github/workflows/publish-microsoft-store.yml:99 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-microsoft-store.yml:99", "how": "secret"}]` |  |
| MICROSOFT_STORE_TENANT_ID | Tenant of the store application. | yes |  | release | .github/workflows/publish-microsoft-store.yml:100 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-microsoft-store.yml:100", "how": "secret"}]` |  |
| MICROSOFT_STORE_PRODUCT_ID | Product of the store. | yes |  | release | .github/workflows/publish-microsoft-store.yml:104 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-microsoft-store.yml:104", "how": "secret"}]` |  |
| NETLIFY_SITE_ID | Site of the web client. | yes |  | release | .github/workflows/netlify-release.yml:47 | yes |  | `[{"where": "ci", "at": ".github/workflows/netlify-release.yml:47", "how": "secret"}]` |  |
| NETLIFY_AUTH_TOKEN | Deploy token of Netlify. | yes |  | release | .github/workflows/netlify-release.yml:48 | yes |  | `[{"where": "ci", "at": ".github/workflows/netlify-release.yml:48", "how": "secret"}]` |  |
| DOCKERHUB_USERNAME | Account of Docker Hub. | yes |  | release | .github/workflows/docker-release.yml:70 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-release.yml:70", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Token of Docker Hub. | yes |  | release | .github/workflows/docker-release.yml:71 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-release.yml:71", "how": "secret"}]` |  |
| GITHUB_TOKEN | Token of the workflow for GitHub's API. | yes | @actual-app/ci-actions | release | packages/ci-actions/bin/release-notes-generate.mjs:30 | yes |  | `[{"where": "ci", "at": ".github/workflows/size-compare.yml:185", "how": "secret"}, {"where": "ci", "at": ".github/workflows/count-points.yml:33", "how": "secret"}]` |  |
| GH_TOKEN | Token of the gh command in the workflows. | yes |  | release | .github/workflows/electron-master.yml:31 | yes |  | `[{"where": "ci", "at": ".github/workflows/electron-master.yml:31", "how": "secret"}]` |  |
| DISCORD_WEBHOOK_URL | Webhook of the notices. | yes |  | release | .github/workflows/discord-release-notifications.yml:33 | yes |  | `[{"where": "ci", "at": ".github/workflows/discord-release-notifications.yml:33", "how": "secret"}]` |  |
| FLATHUB_GITHUB_TOKEN | Token of the pull request on Flathub. | yes |  | release | .github/workflows/publish-flathub.yml:105 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-flathub.yml:105", "how": "secret"}]` |  |
| WEBLATE_API_KEY | Key of Weblate. | yes |  | release | .github/workflows/i18n-string-extract-master.yml:45 | yes |  | `[{"where": "ci", "at": ".github/workflows/i18n-string-extract-master.yml:37", "how": "secret"}]` |  |
| STRING_IMPORT_DEPLOY_KEY | Deploy key of the translations repository. | yes |  | release | .github/workflows/i18n-string-extract-master.yml:69 | yes |  | `[{"where": "ci", "at": ".github/workflows/i18n-string-extract-master.yml:69", "how": "secret"}]` |  |
| ACTIONS_UPDATE_TOKEN | Token that pushes renewed screenshots. | yes |  | release | .github/workflows/vrt-update-apply.yml:64 | yes |  | `[{"where": "ci", "at": ".github/workflows/vrt-update-apply.yml:64", "how": "secret"}]` |  |
| GITHUB_REPOSITORY | Repository of the run, set by the runner. | no | @actual-app/ci-actions | release | packages/ci-actions/bin/release-notes-generate.mjs:10 | yes |  |  |  |
| GITHUB_OUTPUT | File of the step outputs, set by the runner. | no | @actual-app/ci-actions | release | packages/ci-actions/bin/get-next-package-version.ts:83 | no |  |  |  |
| GITHUB_STEP_SUMMARY | File of the step summary, set by the runner. | no | @actual-app/ci-actions, @actual-app/web | release | packages/ci-actions/bin/release-notes-check.mjs:31 | no |  |  |  |
| GITHUB_ACTOR | Who started the run, set by the runner. | no | @actual-app/ci-actions | release | packages/ci-actions/bin/release-notes-generate.mjs:80 | no |  |  |  |
| RUNNER_TEMP | Temporary folder, set by the runner. | no | @actual-app/ci-actions | release | packages/ci-actions/bin/release-notes-generate.mjs:111 | no |  |  |  |
| BASE_REF | Base of the pull request. | no | @actual-app/ci-actions | release | packages/ci-actions/bin/release-notes-check.mjs:18 | no |  | `[{"where": "ci", "at": ".github/actions/release-notes/check/action.yml:15", "how": "reference"}]` |  |
| RELEASE_BRANCH | Branch of the release. | no | @actual-app/ci-actions | release | packages/ci-actions/bin/release-notes-generate.mjs:15 | yes |  | `[{"where": "ci", "at": ".github/actions/release-notes/generate/action.yml:28", "how": "reference"}]` |  |
| NOTES_BRANCH | Branch of the notes. | no | @actual-app/ci-actions | release | packages/ci-actions/bin/release-notes-generate.mjs:16 | yes |  | `[{"where": "ci", "at": ".github/actions/release-notes/generate/action.yml:29", "how": "reference"}]` |  |
| VERSION | Version of the notes. | no | @actual-app/ci-actions | release | packages/ci-actions/bin/release-notes-generate.mjs:17 | yes |  |  |  |
| PR_NUMBER | Number of the pull request. | no | @actual-app/ci-actions | release | packages/ci-actions/bin/update-bundle-stats-comment.mjs:93 | yes |  | `[{"where": "ci", "at": ".github/workflows/issues-feature-implemented.yml:38", "how": "reference"}]` |  |
| START_DATE | Start of the count of points. | no |  | release | .github/scripts/count-points.mjs:128 | no |  | `[{"where": "ci", "at": ".github/workflows/count-points.yml:34", "how": "reference"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| @actual-app/sync-server | Server set-up | form | subscribe-bootstrap | A new server has no password: the first person who opens it sets one. | packages/desktop-client/src/components/manager/subscribe/Bootstrap.tsx:51 | packages/sync-server/src/app-account.js:65 | `{"from": "registration", "env": [], "at": "packages/sync-server/src/accounts/password.js:56"}` | Server set-up |  |
| @actual-app/sync-server | Sign in | form | subscribe-sign-in | The server's password, without a user name. | packages/desktop-client/src/components/manager/subscribe/Login.tsx:47 | packages/sync-server/src/accounts/password.js:88 | `{"from": "registration", "env": [], "at": "packages/sync-server/src/accounts/password.js:56"}` | Sign-in with a password, Device sync, Bank transactions download |  |
| @actual-app/sync-server | Sign in | external provider | subscribe-sign-in | Sign-in through the identity provider the administrator configured; its first user owns the server. | packages/desktop-client/src/components/manager/subscribe/Login.tsx:147 | packages/sync-server/src/accounts/openid.ts:232 | `{"from": "external", "env": [], "at": "packages/sync-server/src/accounts/openid.ts:277"}` | Sign-in with OpenID, User creation, Budget sharing | OpenID provider |
| @actual-app/sync-server |  | token | x-actual-password | Header login: a trusted proxy sends the server's password in a header. | packages/sync-server/src/app-account.js:86 | packages/sync-server/src/util/validate-user.ts:44 | `{"from": "registration", "env": [], "at": "packages/sync-server/src/accounts/password.js:56"}` |  |  |
| @actual-app/sync-server |  | token | x-actual-token | Every other route asks for the session identifier the login gave. | packages/sync-server/src/util/validate-user.ts:14 | packages/sync-server/src/util/validate-user.ts:17 | `{"from": "registration", "env": [], "at": "packages/sync-server/src/accounts/password.js:148"}` | Device sync |  |
| @actual-app/sync-server |  | api key | actual_ | A key a signed-in user creates for some budgets. | packages/sync-server/src/util/validate-budget-session.ts:14 | packages/sync-server/src/util/validate-budget-session.ts:20 | `{"from": "registration", "env": [], "at": "packages/sync-server/src/app-api-keys.ts:47"}` | Command on a budget |  |
| @actual-app/sync-server |  | token | x-actual-token | The tests create an administrator with its sessions. | packages/sync-server/src/util/validate-user.ts:14 | packages/sync-server/src/util/validate-user.ts:17 | `{"from": "fixture", "env": [], "at": "packages/sync-server/vitest.globalSetup.js:68", "user": "admin"}` | tests of @actual-app/sync-server |  |
| @actual-app/sync-server |  | token | x-actual-token | The tests create a basic user too. | packages/sync-server/src/util/validate-user.ts:14 | packages/sync-server/src/util/validate-user.ts:17 | `{"from": "fixture", "env": [], "at": "packages/sync-server/vitest.globalSetup.js:99", "user": "user"}` | tests of @actual-app/sync-server |  |
| @actual-app/sync-server | Command line | token | config.sessionToken | The command line with a session or an API key. | packages/cli/src/connection.ts:49 | packages/sync-server/src/app-account.js:214 | `{"from": "registration", "env": ["ACTUAL_SESSION_TOKEN"], "at": "packages/sync-server/src/app-api-keys.ts:47"}` | Command on a budget |  |
| @actual-app/sync-server | Command line | form | config.password | The command line with the server's password, given as an option or a variable. | packages/cli/src/connection.ts:56 | packages/sync-server/src/accounts/password.js:88 | `{"from": "registration", "env": ["ACTUAL_PASSWORD"], "at": "packages/sync-server/src/accounts/password.js:56"}` | Command on a budget, Library session |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| packages/docs holds 696 tracked files that are content (docs, blog, images); only its pages, documentation and blog are nodes. | Documentation: no flow of the product crosses it. |
| Of the 4,585 tracked files, 352 are Markdown, 14 are test snapshots and about 1,500 are images (VRT screenshots, icons, documentation); packages/desktop-client/e2e alone holds 498 PNG. | Test evidence and assets, owned by the member folders and not mapped one by one. |
| The translations are not in the repository: packages/desktop-client/locale is cloned from actualbudget/translations by the build and by CI. | bin/package-browser:30 clones it; the folder is git-ignored. |
| .claude, .agents, .cursor, .codex, .husky, scripts, .vscode, .devcontainer and data are owned by no node. | Developer and agent tooling, and an empty data folder. |
| The plugin service worker is built and copied into the web build but nothing registers it, and no client code calls /cors-proxy. | packages/desktop-client/vite.config.mts:385 says the plugin worker build is disabled; no caller of cors-proxy was found in the clients. |
| POST /gocardless/accounts is called by getGoCardlessAccounts and no route answers it. | packages/loot-core/src/server/accounts/sync.ts:110; app-gocardless.ts declares no /accounts; the function has no caller found. |
| Which nodes of the Enable Banking flow use GET /enablebanking/auth_callback of the server: the client asks for a return to its own page with the same path. | In production the server's route shadows the page of the client, in development the page of the client answers; the code holds both. |
| The header login method is offered by the server and no page of the client sends it. | packages/sync-server/src/app-account.js:85 reads the header; it is meant for a trusted proxy in front of the server. |
| GET /admin/access, GET /mode and GET /metrics have no caller in the repository. | Searched in core, client, api, cli and desktop. |
| Where the documentation site is deployed. | docusaurus.netlify-config.js and static/_redirects point to Netlify and package.json has docusaurus deploy; no workflow deploys it. |
| Pikapods and Fly.io, named as hosting options, are not nodes. | Only the README and one build variable name them; nothing binds to them. |

### Of the graph

| what | class |
| --- | --- |
| the callers of the core messages (send, sendCatch, sendThrow and useSendPlatformRequest in desktop-client, and packages/api/methods.ts) are about 400 plus 85 and are not joined one by one; every message has its declaration, and the flows of the map cite the callers of the product's main messages | not_enumerated |
| a message reaches its handler by a string looked up in app.handlers, through postMessage (browser), IPC and a utility process (desktop) or a direct call (API): no call of the code links the two | message_dispatch |
| some message names are computed: rule.id ? 'rule-update' : 'rule-add', adding ? 'schedule/create' : 'schedule/update', 'user-add' \| 'user-update', api-keys' method and path | computed_name |
| the address of every HTTP call of the core is the server the user types (BASE_SERVER); the join to the sync-server holds by method and path, through the prefixes of server-config.ts and the mounts of src/app.ts | base_url |
| POST /gocardless/accounts, called at packages/loot-core/src/server/accounts/sync.ts:110, has no route; the function that calls it has no caller | unmatched_call |
| GET /admin/access, GET /mode, GET /metrics, GET /gocardless/link and ALL /cors-proxy have no caller in the repository (the link page is opened by the bank's redirect) | route_without_caller |
| in development the server proxies every other path to Vite on port 3001; in production it serves the web build: the same pages from two places | two_servers |
| GET /enablebanking/auth_callback of the server and the page with the same path of the client: which one answers depends on who serves the origin | two_servers |
| the page of a route is chosen at run time by the width of the window (NarrowAlternate loads components/responsive/wide or narrow) | runtime_choice |
| modals are opened by name in a Redux slice (about 80 names) and have no route; they are not listed as pages | not_enumerated |
| the buttons and forms of the interface (entry kind action) run to many hundreds and are not enumerated | not_enumerated |
| the 397 test files are given by suite with their number, not one by one; of the 69 of sync-server 26 test the bank adapters | not_enumerated |
| the bank adapters of packages/sync-server/src/app-gocardless/banks are chosen by institution at run time (bank-factory.ts) and are not entry points | runtime_choice |
| every write to a budget table goes through db.insert, update and delete_ as CRDT messages and is applied by sync/index.ts with a table name held in data: the writers named are the functions that start it | indirect_write |
| src/platform modules are chosen by package.json import conditions (electron, api, mobile, default): one import has up to four implementations | conditional_import |
| grammars .pegjs are compiled by @actual-app/vite-plugin-peggy at build time: the parsers are not in the repository | generated_code |
| packages/crdt/src/proto/sync_pb.ts is generated from sync.proto by bin/generate-proto and tracked | generated_code |
| the translations are cloned from actualbudget/translations and are not in the repository | outside_repository |
| packages/mobile-client/android/capacitor-cordova-android-plugins, included by settings.gradle, is made by cap sync and is not tracked | generated_code |
| the routes of the documentation are files of packages/docs/docs (125) and packages/docs/blog (83): Docusaurus makes one page each | file_based_routing |
| technologies without an entry in the service registry are written by their package name | naming |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| @actual-app/web | The single screens of the Web client have no entries of their own for starts and tests. | Every screen is reached from the same start and the same Playwright suite; without a server («Don't use a server») every screen but those of the server can be reached. | not_established |
| actual | Whether lage test runs the tests of bin. | lage runs the test script of the packages and the root's script is lage itself; check.yml:122 collects a report of bin all the same. | not_established |
| desktop-electron | Which accounts the interface tests of the Desktop app use. | They reach the bootstrap page of the embedded server and set no password. | not_established |
| actual | lint, lint:fix, knip, constraints, typecheck, check:tsconfig-references, sync:tsconfig-references, generate:release-notes, deploy:docs, playwright. | Lint, format, type checks and release are none of the five kinds. | other_kind |
| @actual-app/api | typecheck; yarn pack in CI. | Type check and packaging. | other_kind |
| @actual-app/ci-actions | tsx, typecheck; check-migrations, get-next-package-version, release-notes and bundle-stats scripts in the workflows. | Checks and release. | other_kind |
| @actual-app/cli | typecheck; yarn pack in CI. | Type check and packaging. | other_kind |
| @actual-app/components | typecheck. | Type check. | other_kind |
| @actual-app/crdt | typecheck; yarn pack and npm publish in CI. | Type check and release. | other_kind |
| @actual-app/web | validate:theme-catalog, playwright (merge of the reports), typecheck. | Checks and reports. | other_kind |
| desktop-electron | clean, typecheck. | Clean-up and type check. | other_kind |
| docs | docusaurus, swizzle, deploy, clear, write-translations, write-heading-ids. | Maintenance and release. | other_kind |
| @actual-app/core | typecheck, prepack, postpack. | Type check and packaging. | other_kind |
| mobile-client | build:ipa and release:android. | Signed release builds; build:ipa runs in publish-ios.yml:103. | other_kind |
| plugins-service | typecheck. | Type check. | other_kind |
| @actual-app/sync-server | typecheck, reset-password, disable-openid, health-check; node build/bin/actual-server.js --version in check.yml:100. | Type check and administration. | other_kind |
| packages/mobile-client/ios/App | The Xcode project has no test target. | The Podfile and the tracked files hold only App. | no_tests |
| plugins-service | The plugin worker has no tests. | No test file. | no_tests |
| @actual-app/vite-plugin-peggy | The grammar plugin has no tests. | No test file. | no_tests |
| @actual-app/components | The Component catalogue has no interface tests. | Its stories are shown, not driven. | no_ui_tests |
| @actual-app/cli | The Command line has no interface tests. | Only unit tests with a fake library. | no_ui_tests |
| @actual-app/components | No debug command. | The catalogue is a development server read with the browser's tools. | no_debug |
| @actual-app/api | No debug command. | A library that is not started. | no_debug |
| @actual-app/core | No debug command. | It is debugged inside the program that holds it. | no_debug |
| @actual-app/cli | The Command line listens on no port. | It is a client of the server. | port_not_declared |
| desktop-electron | The tests of the Desktop app use no port. | The built app serves its page through app://actual. | port_not_declared |
| @actual-app/sync-server | Session identifiers of the tests are literals in packages/sync-server/vitest.globalSetup.js (lines 70 to 97) and passwords in the tests of the routes. | Test values; they open nothing but the test database. | secret_in_source |
| @actual-app/sync-server | The bank flows need an account of GoCardless, SimpleFIN, Pluggy, Akahu or Enable Banking. | The credentials are typed in the interface and kept in the account database; GoCardless offers a demo bank in a build that is not of production. | external_account_required |
| @actual-app/sync-server | The OpenID login needs an identity provider. | None is part of the project. | external_account_required |
| desktop-electron | The signed desktop and mobile builds need Apple and Microsoft accounts. | The certificates and keys are secrets of the release environment of CI. | external_account_required |
| @actual-app/web | The translations come from actualbudget/translations. | bin/package-browser:30 and the setup action clone them; --skip-translations leaves them out. | outside_repository |
| docs | The deployment of the documentation site. | No workflow deploys it; the Netlify configuration points to a set-up outside. | outside_repository |
| @actual-app/web | REVIEW_ID, BRANCH and COMMIT_REF are set by Netlify. | The Netlify project of the previews is configured outside the checkout. | outside_repository |
| app | The Android app has no interface tests. | The instrumented test drives no interface; the mobile layouts are tested in a browser by the *.mobile.test.ts files. | no_ui_tests |
| packages/mobile-client/ios/App | The iOS app has no interface tests. | The Xcode project has no test target; the mobile layouts are tested in a browser by the *.mobile.test.ts files. | no_ui_tests |
| mobile-client | No dedicated tests command declared for mobile-client. | Root orchestration or workspace commands run at whole_system level; no module-scoped command is declared. | no_tests |
