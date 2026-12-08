# OpenBudgeteer (`openbudgeteer`)

Written by `python tests/references/case_pages.py` from the references in `examples/openbudgeteer/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/TheAxelander/OpenBudgeteer |
| commit | 48eba0855d637f75364007f4e7912708b700e4d2 |
| licence | AGPL-3.0 |
| why | Blazor Server application split into thirteen .NET projects, one migrations project per database, with Redis and the databases chosen by environment variables |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 110 |
| flows | 67 |
| flow steps | 405 |
| modules | 13 |
| entry points | 292 |
| routes joined to callers | 33 |
| external calls | 33 |
| stores | 19 |
| declared commands | 22 |
| proposed commands | 4 |
| environment variables | 43 |
| of which secret | 10 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OpenBudgeteer | altro |  |  |  | A self-hosted budgeting application based on the bucket budgeting principle: a Blazor Server web app and a separate web API over one database. | . | `[{"at": "README.md:15", "has": "OpenBudgeteer is a budgeting app"}]` |  |  |  |  |  |  |
| User | attore | external |  |  | The person who keeps the budget in the web app. |  | `[{"at": "OpenBudgeteer.Blazor/Pages/Login.razor:41", "has": "Label=\"Username\""}]` | OpenBudgeteer.Blazor/Shared/NavMenu.razor:2, OpenBudgeteer.Blazor/Pages/Login.razor:41 |  |  |  |  |  |
| API user | attore | external |  |  | Whoever reads or changes the budget data through the web API; no caller of the API is in the repository. |  | `[{"at": "OpenBudgeteer.API/Program.cs:246", "has": "MapScalarApiReference"}]` | OpenBudgeteer.API/Program.cs:246 |  |  |  |  |  |
| Maintainer | attore | external |  |  | Whoever pushes to main, opens pull requests and pushes release tags. |  | `[{"at": ".github/workflows/docker-image-pre-release.yml:5", "has": "branches: [ main ]"}]` | .github/workflows/docker-image-pre-release.yml:4, .github/workflows/docker-image-release.yml:4 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser that shows the web app over a Blazor Server connection and the API reference. |  | `[{"at": "OpenBudgeteer.Blazor/App.razor:35", "has": "_framework/blazor.web.js"}]` | OpenBudgeteer.Blazor/App.razor:35 |  |  |  |  |  |
| MariaDB | database | external |  |  | One of the three database servers the program can be started with. |  | `[{"at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:22", "has": "PROVIDER_MARIADB => new MariaDbConnector"}]` | OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:22, OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:61, examples/compose-mariadb.yaml:32 | mariadb | provider | relational database server of the budget data | MySQL protocol over TCP, chosen by CONNECTION_PROVIDER |  |
| MySQL | database | external |  |  | One of the three database servers the program can be started with. |  | `[{"at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:23", "has": "PROVIDER_MYSQL => new MariaDbConnector"}]` | OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:23, examples/compose-mysql.yaml:32 | mysql | provider | relational database server of the budget data | MySQL protocol over TCP, chosen by CONNECTION_PROVIDER; the same connector as MariaDB |  |
| Postgres | database | external |  |  | One of the three database servers the program can be started with. |  | `[{"at": "OpenBudgeteer.Core.Data/Connection/PostgresConnector.cs:61", "has": "UseNpgsql"}]` | OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:24, OpenBudgeteer.Core.Data/Connection/PostgresConnector.cs:61, examples/compose-postgres.yaml:30 | postgresql | provider | relational database server of the budget data | PostgreSQL protocol over TCP, chosen by CONNECTION_PROVIDER |  |
| Redis | database | external |  |  | The Redis server without which the web app does not start. |  | `[{"at": "OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:34", "has": "ConnectionMultiplexer.Connect"}]` | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:34, OpenBudgeteer.Blazor/OpenBudgeteer.Blazor.csproj:21, examples/example.env:9 | redis | provider | store of sessions, password hash, settings and theme | Redis protocol over TCP through StackExchange.Redis; required when the web app starts |  |
| Google Fonts | servizio o API | external |  |  | Gives the browser the Source Sans Pro and Roboto fonts. |  | `[{"at": "OpenBudgeteer.Blazor/App.razor:12", "has": "fonts.googleapis.com"}]` | OpenBudgeteer.Blazor/App.razor:12, OpenBudgeteer.Blazor/App.razor:13 |  | provider | web fonts of the pages | style sheets loaded by the browser |  |
| GitHub | servizio o API | external |  |  | Hosts the repository, its releases, issues and announcements. |  | `[{"at": ".github/workflows/docker-image-release.yml:143", "has": "gh release create"}]` | .github/workflows/docker-image-release.yml:143, OpenBudgeteer.Blazor/Pages/Index.razor:51 | github | provider | source repository, releases and issues | pushes, tags and the gh command in the release workflow; links in the pages |  |
| GitHub Actions | servizio o API | external |  |  | Runs the test, pre-release and release workflows. |  | `[{"at": ".github/workflows/test.yml:16", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/test.yml:3, .github/workflows/docker-image-release.yml:3 | github.actions | provider | continuous integration and release | workflows started by pull requests, pushes and tags |  |
| Docker Hub | servizio o API | external |  |  | Publishes the images axelander/openbudgeteer and axelander/openbudgeteer-api. |  | `[{"at": ".github/workflows/docker-image-pre-release.yml:47", "has": "axelander/openbudgeteer:pre-release"}]` | .github/workflows/docker-image-pre-release.yml:30, .github/workflows/docker-image-pre-release.yml:47 | docker-hub | provider | registry of the published images | login and push of the images by the workflows |  |
| Environment file | filesystem | external |  |  | An optional .env file, searched from the working folder upwards, that the web app reads when it starts. |  | `[{"at": "OpenBudgeteer.Blazor/Program.cs:24", "has": "AddDotNetEnv(\".env\""}]` | OpenBudgeteer.Blazor/Program.cs:24 |  |  |  |  |  |
| Web app | applicazione |  | OpenBudgeteer | Browser | The Blazor Server application a person opens to keep the budget. | OpenBudgeteer.Blazor | `[{"at": "OpenBudgeteer.Blazor/Program.cs:33", "has": "AddRazorComponents"}]` |  |  |  |  |  |  |
| Main layout | schermata |  | Web app | Browser | The frame of every page: top bar with sign-out and database name, navigation menu, error report, redirect to the login page. | OpenBudgeteer.Blazor/App.razor, OpenBudgeteer.Blazor/Routes.razor, OpenBudgeteer.Blazor/_Imports.razor, OpenBudgeteer.Blazor/Shared/MainLayout.razor, OpenBudgeteer.Blazor/Shared/NavMenu.razor, OpenBudgeteer.Blazor/Shared/RedirectToLogin.razor, OpenBudgeteer.Blazor/Shared/LoginLayout.razor, OpenBudgeteer.Blazor/wwwroot | `[{"at": "OpenBudgeteer.Blazor/Shared/MainLayout.razor:104", "has": "<NavMenu/>"}]` |  |  |  |  |  |  |
| Home page | schermata |  | Web app | Browser | Counts, bank balances, highest incomes and highest expenses. | OpenBudgeteer.Blazor/Pages/Index.razor, OpenBudgeteer.Blazor/Pages/Index.razor.cs | `[{"at": "OpenBudgeteer.Blazor/Pages/Index.razor:1", "has": "@page \"/\""}]` |  |  |  |  |  | GET / |
| Account page | schermata |  | Web app | Browser | The active accounts with their figures; opens the dialogs to create, edit, close and inspect an account. | OpenBudgeteer.Blazor/Pages/Account.razor, OpenBudgeteer.Blazor/Pages/Account.razor.cs | `[{"at": "OpenBudgeteer.Blazor/Pages/Account.razor:1", "has": "@page \"/account\""}]` |  |  |  |  |  | GET /account |
| Edit Account dialog | schermata |  | Account page | Browser | Name of a new or existing account. | OpenBudgeteer.Blazor/Shared/Dialog/EditAccountDialog.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Account.razor.cs:45", "has": "ShowAsync<EditAccountDialog>"}]` |  |  |  |  |  |  |
| Account Transactions dialog | schermata |  | Account page | Browser | The transactions of one account. | OpenBudgeteer.Blazor/Shared/Dialog/TransactionDialog.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Account.razor.cs:104", "has": "ShowAsync<TransactionDialog>"}]` |  |  |  |  |  |  |
| Transaction page | schermata |  | Web app | Browser | The transactions of the selected month, with filters, mass edit, deletion and bucket proposals. | OpenBudgeteer.Blazor/Pages/Transaction.razor, OpenBudgeteer.Blazor/Pages/Transaction.razor.cs | `[{"at": "OpenBudgeteer.Blazor/Pages/Transaction.razor:1", "has": "@page \"/transaction\""}]` |  |  |  |  |  | GET /transaction |
| Create Transaction dialog | schermata |  | Transaction page | Browser | Date, account, payee, memo, amount and buckets of a new transaction. | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:111", "has": "ShowAsync<CreateTransactionDialog>"}]` |  |  |  |  |  |  |
| Create Transfer dialog | schermata |  | Transaction page | Browser | The sending and the receiving transaction of a transfer between accounts. | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:160", "has": "ShowAsync<CreateTransferDialog>"}]` |  |  |  |  |  |  |
| Recurring Transactions dialog | schermata |  | Transaction page | Browser | The list of recurring transactions, with creation, mass edit and deletion. | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor, OpenBudgeteer.Blazor/Shared/Dialog/CreateRecurringTransactionDialog.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:327", "has": "ShowAsync<RecurringTransactionDialog>"}]` |  |  |  |  |  |  |
| Select Bucket dialog | schermata |  | Web app | Browser | The choice of a bucket, used by transactions and rules. | OpenBudgeteer.Blazor/Shared/Dialog/BucketSelectDialog.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:344", "has": "ShowAsync<BucketSelectDialog>"}]` |  |  |  |  |  |  |
| Message dialogs | schermata |  | Web app | Browser | Confirmation, error and progress messages shared by the pages. | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor, OpenBudgeteer.Blazor/Shared/Dialog/ErrorMessageDialog.razor, OpenBudgeteer.Blazor/Shared/Dialog/InfoDialog.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Account.razor.cs:64", "has": "ShowAsync<DeleteConfirmationDialog>"}]` |  |  |  |  |  |  |
| Bucket page | schermata |  | Web app | Browser | The buckets of the selected month by group, with the budget figures and the In and Out input. | OpenBudgeteer.Blazor/Pages/Bucket.razor, OpenBudgeteer.Blazor/Pages/Bucket.razor.cs, OpenBudgeteer.Blazor/Shared/BucketStatsElement.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Bucket.razor:1", "has": "@page \"/bucket\""}]` |  |  |  |  |  | GET /bucket |
| Manage Bucket Group dialog | schermata |  | Bucket page | Browser | The bucket groups: creation, rename, reordering and deletion. | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:62", "has": "Manage Bucket Group"}]` |  |  |  |  |  |  |
| Edit Bucket dialog | schermata |  | Bucket page | Browser | Name, group, colour, type and target of a bucket. | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:81", "has": "ShowAsync<EditBucketDialog>"}]` |  |  |  |  |  |  |
| Bucket Details dialog | schermata |  | Bucket page | Browser | The movements of one bucket and their charts. | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor, OpenBudgeteer.Blazor/Shared/ApexChartWrapper.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:161", "has": "ShowAsync<BucketDetailsDialog>"}]` |  |  |  |  |  |  |
| Import page | schermata |  | Web app | Browser | The four steps that import transactions from a CSV file, with the import profiles. | OpenBudgeteer.Blazor/Pages/Import.razor, OpenBudgeteer.Blazor/Pages/Import.razor.cs, OpenBudgeteer.Blazor/Common/InputLargeTextArea, OpenBudgeteer.Blazor/wwwroot/js/InputLargeTextArea.js | `[{"at": "OpenBudgeteer.Blazor/Pages/Import.razor:1", "has": "@page \"/import\""}]` |  |  |  |  |  | GET /import |
| Report page | schermata |  | Web app | Browser | The charts: general, buckets, remaining budgets and monthly bucket expenses. | OpenBudgeteer.Blazor/Pages/Report.razor, OpenBudgeteer.Blazor/Pages/Report.razor.cs, OpenBudgeteer.Blazor/Shared/ApexChartWrapper.razor, OpenBudgeteer.Blazor/Common/ApexHelper.cs | `[{"at": "OpenBudgeteer.Blazor/Pages/Report.razor:1", "has": "@page \"/report\""}]` |  |  |  |  |  | GET /report |
| Rules page | schermata |  | Web app | Browser | The rules that propose a bucket for a transaction. | OpenBudgeteer.Blazor/Pages/Rules.razor, OpenBudgeteer.Blazor/Pages/Rules.razor.cs | `[{"at": "OpenBudgeteer.Blazor/Pages/Rules.razor:1", "has": "@page \"/rules\""}]` |  |  |  |  |  | GET /rules |
| Edit Rule dialog | schermata |  | Rules page | Browser | Name, target bucket and mapping rules of a rule. | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Rules.razor.cs:107", "has": "ShowAsync<EditRuleSetDialog>"}]` |  |  |  |  |  |  |
| Data Consistency page | schermata |  | Web app | Browser | The results of the checks on the stored data, run when the page opens. | OpenBudgeteer.Blazor/Pages/DataConsistency.razor, OpenBudgeteer.Blazor/Pages/DataConsistency.razor.cs | `[{"at": "OpenBudgeteer.Blazor/Pages/DataConsistency.razor:1", "has": "@page \"/dataconsistency\""}]` |  |  |  |  |  | GET /dataconsistency |
| Settings page | schermata |  | Web app | Browser | The theme colours and the number of records the pages show. | OpenBudgeteer.Blazor/Pages/Settings.razor, OpenBudgeteer.Blazor/Pages/Settings.razor.cs, OpenBudgeteer.Blazor/Shared/MudThemeColorItem.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Settings.razor:1", "has": "@page \"/settings\""}]` |  |  |  |  |  | GET /settings |
| Info page | schermata |  | Web app | Browser | The database connection details and the third-party software. | OpenBudgeteer.Blazor/Pages/Info.razor, OpenBudgeteer.Blazor/Pages/Info.razor.cs | `[{"at": "OpenBudgeteer.Blazor/Pages/Info.razor:1", "has": "@page \"/info\""}]` |  |  |  |  |  | GET /info |
| Login page | schermata |  | Web app | Browser | The sign-in form; it goes back to the home page when authentication is off. | OpenBudgeteer.Blazor/Pages/Login.razor, OpenBudgeteer.Blazor/Pages/Login.razor.cs, OpenBudgeteer.Blazor/Shared/LoginLayout.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Login.razor:1", "has": "@page \"/login\""}]` |  |  |  |  |  | GET /login |
| Error page | schermata |  | Web app | Browser | The page shown when a request fails outside development. | OpenBudgeteer.Blazor/Pages/Error.razor | `[{"at": "OpenBudgeteer.Blazor/Pages/Error.razor:1", "has": "@page \"/error\""}]` |  |  |  |  |  | GET /error |
| Month selector | funzionalità |  | Web app |  | The year and month shared by the transaction, bucket and report pages. | OpenBudgeteer.Blazor/Shared/YearMonthSelector.razor, OpenBudgeteer.Core/ViewModels/Helper/YearMonthSelectorViewModel.cs | `[{"at": "OpenBudgeteer.Blazor/Program.cs:50", "has": "YearMonthSelectorViewModel"}]` |  |  |  |  |  |  |
| Authentication | autenticazione |  | Web app |  | The optional sign-in of the one configured user: credentials, cookie and server-side sessions. | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs, OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs, OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs, OpenBudgeteer.Blazor/Common/Services/SessionValidatingCookieEvents.cs, OpenBudgeteer.Blazor/Common/Services/SessionRevalidatingAuthenticationStateProvider.cs | `[{"at": "OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:22", "has": "\"/auth/login\""}]` |  |  |  |  |  | POST /auth/login, POST /auth/logout |
| Database migrator | funzionalità |  | Web app |  | The hosted service that migrates the database and loads the demo data when the web app starts. | OpenBudgeteer.Blazor/Common/Services/DatabaseMigratorService.cs | `[{"at": "OpenBudgeteer.Blazor/Common/Services/DatabaseMigratorService.cs:27", "has": "MigrateAsync"}]` |  |  |  |  |  |  |
| App initializer | funzionalità |  | Web app |  | The hosted service that loads settings, theme and password hash when the web app starts. | OpenBudgeteer.Blazor/Common/Services/AppInitializerHostedService.cs | `[{"at": "OpenBudgeteer.Blazor/Common/Services/AppInitializerHostedService.cs:25", "has": "_appSettingService.InitializeAsync"}]` |  |  |  |  |  |  |
| App settings service | funzionalità |  | Web app |  | Reads and writes the number of records the pages show. | OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs | `[{"at": "OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs:90", "has": "ApplySettingsAsync"}]` |  |  |  |  |  |  |
| Theme service | funzionalità |  | Web app |  | Reads, applies and resets the theme. | OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs | `[{"at": "OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs:146", "has": "ApplyThemeAsync"}]` |  |  |  |  |  |  |
| Settings view model | funzionalità |  | Web app |  | The state and the actions of the settings page. | OpenBudgeteer.Blazor/ViewModels/SettingsPageViewModel.cs | `[{"at": "OpenBudgeteer.Blazor/ViewModels/SettingsPageViewModel.cs:11", "has": "SettingsPageViewModel"}]` |  |  |  |  |  |  |
| Table filters | funzionalità |  | Web app |  | The filters of the table columns by date, account, bucket, rule and import error. | OpenBudgeteer.Blazor/Common/CustomMudFilter | `[{"at": "OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:32", "has": "DateOnlyMudFilter<TransactionViewModel>"}]` |  |  |  |  |  |  |
| Web API | servizio o API |  | OpenBudgeteer |  | The HTTP API over the same data services, started on its own and without a login. | OpenBudgeteer.API | `[{"at": "OpenBudgeteer.API/Program.cs:28", "has": "builder.Build()"}]` |  |  |  |  |  |  |
| Account API | servizio o API |  | Web API |  | The routes of the accounts. | OpenBudgeteer.API/Program.cs | `[{"at": "OpenBudgeteer.API/Program.cs:36", "has": "MapGroup(\"/account\")"}]` |  |  |  |  |  | GET /account/{id}, GET /account, GET /account/activeAccounts, POST /account, PATCH /account, DELETE /account/{id}, DELETE /account/close/{id} |
| Transaction API | servizio o API |  | Web API |  | The routes of the bank transactions. | OpenBudgeteer.API/Program.cs | `[{"at": "OpenBudgeteer.API/Program.cs:58", "has": "MapGroup(\"/transaction\")"}]` |  |  |  |  |  | GET /transaction/{id}, GET /transaction, GET /transaction/fromAccount/{id}, GET /transaction/withEntities/{id}, POST /transaction, POST /transaction/withBucket, PATCH /transaction, PATCH /transaction/withBucket, DELETE /transaction/{id} |
| Recurring transaction API | servizio o API |  | Web API |  | The routes of the recurring transactions. | OpenBudgeteer.API/Program.cs | `[{"at": "OpenBudgeteer.API/Program.cs:89", "has": "MapGroup(\"/recurring\")"}]` |  |  |  |  |  | GET /recurring/{id}, GET /recurring, GET /recurring/withEntities/{id}, GET /recurring/pendingTransactions, POST /recurring, POST /recurring/pendingTransactions, PATCH /recurring, DELETE /recurring/{id} |
| Bucket API | servizio o API |  | Web API |  | The routes of the buckets and their figures. | OpenBudgeteer.API/Program.cs | `[{"at": "OpenBudgeteer.API/Program.cs:117", "has": "MapGroup(\"/bucket\")"}]` |  |  |  |  |  | GET /bucket/{id}, GET /bucket/withLatestVersion/{id}, GET /bucket, GET /bucket/withoutSystemBuckets, GET /bucket/systemBuckets, GET /bucket/activeBuckets, GET /bucket/getVersion/{id}, GET /bucket/figures/{id}, GET /bucket/balance/{id}, GET /bucket/inOut/{id}, POST /bucket, PATCH /bucket, DELETE /bucket/{id}, DELETE /bucket/close/{id} |
| Bucket group API | servizio o API |  | Web API |  | The routes of the bucket groups. | OpenBudgeteer.API/Program.cs | `[{"at": "OpenBudgeteer.API/Program.cs:154", "has": "MapGroup(\"/group\")"}]` |  |  |  |  |  | GET /group/{id}, GET /group, POST /group, PATCH /group, PATCH /group/move/{id}, DELETE /group/{id} |
| Rules API | servizio o API |  | Web API |  | The routes of the rules. | OpenBudgeteer.API/Program.cs | `[{"at": "OpenBudgeteer.API/Program.cs:177", "has": "MapGroup(\"/rules\")"}]` |  |  |  |  |  | GET /rules/{id}, GET /rules, GET /rules/mappings/{id}, POST /rules, PATCH /rules, DELETE /rules/{id} |
| Bucket movement API | servizio o API |  | Web API |  | The routes of the bucket movements. | OpenBudgeteer.API/Program.cs | `[{"at": "OpenBudgeteer.API/Program.cs:200", "has": "MapGroup(\"/movement\")"}]` |  |  |  |  |  | GET /movement/{id}, GET /movement, GET /movement/fromBucket/{id}, POST /movement, PATCH /movement, DELETE /movement/{id} |
| Import profile API | servizio o API |  | Web API |  | The routes of the import profiles. | OpenBudgeteer.API/Program.cs | `[{"at": "OpenBudgeteer.API/Program.cs:225", "has": "MapGroup( \"/import\")"}]` |  |  |  |  |  | GET /import/{id}, GET /import, POST /import, PATCH /import, DELETE /import/{id} |
| OpenBudgeteer API reference | schermata |  | Web API | Browser | The Scalar page and the OpenAPI document of the API. | OpenBudgeteer.API/Program.cs, OpenBudgeteer.API/CustomDocumentTransformer.cs | `[{"at": "OpenBudgeteer.API/Program.cs:246", "has": "MapScalarApiReference(\"/api\""}]` |  |  |  |  |  | GET /api, GET /openapi/{documentName}/openapi.json |
| View models | funzionalità |  | OpenBudgeteer |  | The state and the logic of the pages, independent from Blazor. | OpenBudgeteer.Core | `[{"at": "OpenBudgeteer.Core/ViewModels/PageViewModels/AccountPageViewModel.cs:23", "has": "AccountPageViewModel(IServiceManager"}]` |  |  |  |  |  |  |
| Home view model | funzionalità |  | View models |  | The statistics of the home page. | OpenBudgeteer.Core/ViewModels/PageViewModels/HomePageViewModel.cs | `[{"at": "OpenBudgeteer.Core/ViewModels/PageViewModels/HomePageViewModel.cs:102", "has": "LoadData(int topTransactionsAmount)"}]` |  |  |  |  |  |  |
| Account view models | funzionalità |  | View models |  | The list of accounts and the creation, update and closing of an account. | OpenBudgeteer.Core/ViewModels/PageViewModels/AccountPageViewModel.cs, OpenBudgeteer.Core/ViewModels/EntityViewModels/AccountViewModel.cs | `[{"at": "OpenBudgeteer.Core/ViewModels/EntityViewModels/AccountViewModel.cs:160", "has": "CreateOrUpdateAccount"}]` |  |  |  |  |  |  |
| Transaction view models | funzionalità |  | View models |  | The list of transactions, their creation, update and deletion, their buckets and the bucket proposal. | OpenBudgeteer.Core/ViewModels/PageViewModels/TransactionPageViewModel.cs, OpenBudgeteer.Core/ViewModels/Helper/TransactionListingViewModel.cs, OpenBudgeteer.Core/ViewModels/EntityViewModels/TransactionViewModel.cs, OpenBudgeteer.Core/ViewModels/EntityViewModels/PartialBucketViewModel.cs | `[{"at": "OpenBudgeteer.Core/ViewModels/EntityViewModels/TransactionViewModel.cs:509", "has": "CreateOrUpdateTransaction"}]` |  |  |  |  |  |  |
| Recurring transaction view models | funzionalità |  | View models |  | The list of recurring transactions and their creation, update and deletion. | OpenBudgeteer.Core/ViewModels/Helper/RecurringTransactionHandlerViewModel.cs, OpenBudgeteer.Core/ViewModels/EntityViewModels/RecurringTransactionViewModel.cs | `[{"at": "OpenBudgeteer.Core/ViewModels/Helper/RecurringTransactionHandlerViewModel.cs:91", "has": "CreateItem"}]` |  |  |  |  |  |  |
| Bucket view models | funzionalità |  | View models |  | The buckets by group and month, their figures, movements, details and groups. | OpenBudgeteer.Core/ViewModels/PageViewModels/BucketPageViewModel.cs, OpenBudgeteer.Core/ViewModels/Helper/BucketListingViewModel.cs, OpenBudgeteer.Core/ViewModels/Helper/BucketDetailsViewModel.cs, OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketViewModel.cs, OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketGroupViewModel.cs, OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketVersionViewModel.cs, OpenBudgeteer.Blazor/ViewModels/BlazorBucketStatisticsViewModel.cs | `[{"at": "OpenBudgeteer.Core/ViewModels/PageViewModels/BucketPageViewModel.cs:162", "has": "DistributeBudget"}]` |  |  |  |  |  |  |
| Import view models | funzionalità |  | View models |  | The reading of a CSV file, the check of duplicates, the import and the import profiles. | OpenBudgeteer.Core/ViewModels/PageViewModels/ImportPageViewModel.cs, OpenBudgeteer.Core/ViewModels/EntityViewModels/ImportProfileViewModel.cs, OpenBudgeteer.Core/Common/CsvBankTransactionMapping.cs, OpenBudgeteer.Core/Common/ParsedBankTransaction.cs, OpenBudgeteer.Core/Common/Extensions/DuplicateMatchComparer.cs | `[{"at": "OpenBudgeteer.Core/ViewModels/PageViewModels/ImportPageViewModel.cs:380", "has": "ValidateDataAsync"}]` |  |  |  |  |  |  |
| Rule view models | funzionalità |  | View models |  | The rules and their creation, update and deletion. | OpenBudgeteer.Core/ViewModels/PageViewModels/RulesPageViewModel.cs, OpenBudgeteer.Core/ViewModels/EntityViewModels/RuleSetViewModel.cs, OpenBudgeteer.Core/ViewModels/EntityViewModels/MappingRuleViewModel.cs | `[{"at": "OpenBudgeteer.Core/ViewModels/EntityViewModels/RuleSetViewModel.cs:291", "has": "CreateUpdateRuleSetItem"}]` |  |  |  |  |  |  |
| Report view models | funzionalità |  | View models |  | The series of the report charts. | OpenBudgeteer.Core/ViewModels/PageViewModels/ReportPageViewModel.cs, OpenBudgeteer.Blazor/ViewModels/ApexReportViewModel.cs | `[{"at": "OpenBudgeteer.Core/ViewModels/PageViewModels/ReportPageViewModel.cs:56", "has": "LoadMonthBalancesAsync"}]` |  |  |  |  |  |  |
| Data consistency view model | funzionalità |  | View models |  | The checks on transfers, balances and bucket assignments. | OpenBudgeteer.Core/ViewModels/PageViewModels/DataConsistencyPageViewModel.cs, OpenBudgeteer.Core/Common/DataConsistencyCheckResult.cs | `[{"at": "OpenBudgeteer.Core/ViewModels/PageViewModels/DataConsistencyPageViewModel.cs:33", "has": "RunAllChecksAsync"}]` |  |  |  |  |  |  |
| Data services | funzionalità |  | OpenBudgeteer |  | The services and repositories the web app and the API use to read and write the data. | OpenBudgeteer.Core.Data.Services, OpenBudgeteer.Core.Data.Contracts, OpenBudgeteer.Core.Data.Repository | `[{"at": "OpenBudgeteer.Core.Data.Services/EFCore/EFCoreServiceManager.cs:40", "has": "EFCoreServiceManager(IDbContextFactory"}]` |  |  |  |  |  |  |
| Account service | funzionalità |  | Data services |  | Reads, creates, updates and closes the accounts. | OpenBudgeteer.Core.Data.Services/EFCore/EFCoreAccountService.cs, OpenBudgeteer.Core.Data.Services/Generic/GenericAccountService.cs, OpenBudgeteer.Core.Data.Repository/AccountRepository.cs | `[{"at": "OpenBudgeteer.Core.Data.Services/Generic/GenericAccountService.cs:52", "has": "CloseAccount"}]` |  |  |  |  |  |  |
| Bank transaction service | funzionalità |  | Data services |  | Reads, imports, creates, updates and deletes the bank transactions with their bucket assignments. | OpenBudgeteer.Core.Data.Services/EFCore/EFCoreBankTransactionService.cs, OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs, OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs | `[{"at": "OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs:62", "has": "ImportTransactions"}]` |  |  |  |  |  |  |
| Recurring transaction service | funzionalità |  | Data services |  | Keeps the recurring transactions and books those due in a month. | OpenBudgeteer.Core.Data.Services/EFCore/EFCoreRecurringBankTransactionService.cs, OpenBudgeteer.Core.Data.Services/Generic/GenericRecurringBankTransactionService.cs, OpenBudgeteer.Core.Data.Repository/RecurringBankTransactionRepository.cs | `[{"at": "OpenBudgeteer.Core.Data.Services/Generic/GenericRecurringBankTransactionService.cs:78", "has": "CreatePendingBankTransactionAsync"}]` |  |  |  |  |  |  |
| Bucket service | funzionalità |  | Data services |  | Keeps the buckets with their versions, figures and movements. | OpenBudgeteer.Core.Data.Services/EFCore/EFCoreBucketService.cs, OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs, OpenBudgeteer.Core.Data.Repository/BucketRepository.cs, OpenBudgeteer.Core.Data.Repository/BucketVersionRepository.cs | `[{"at": "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:308", "has": "CreateMovement"}]` |  |  |  |  |  |  |
| Bucket group service | funzionalità |  | Data services |  | Keeps the bucket groups and their order. | OpenBudgeteer.Core.Data.Services/EFCore/EFCoreBucketGroupService.cs, OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs, OpenBudgeteer.Core.Data.Repository/BucketGroupRepository.cs | `[{"at": "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs:106", "has": "Move("}]` |  |  |  |  |  |  |
| Bucket movement service | funzionalità |  | Data services |  | Reads and keeps the movements of the buckets. | OpenBudgeteer.Core.Data.Services/EFCore/EFCoreBucketMovementService.cs, OpenBudgeteer.Core.Data.Services/Generic/GenericBucketMovementService.cs, OpenBudgeteer.Core.Data.Repository/BucketMovementRepository.cs | `[{"at": "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketMovementService.cs:19", "has": "_bucketMovementRepository"}]` |  |  |  |  |  |  |
| Budgeted transaction service | funzionalità |  | Data services |  | Reads the assignments of transactions to buckets. | OpenBudgeteer.Core.Data.Services/EFCore/EFCoreBudgetedTransactionService.cs, OpenBudgeteer.Core.Data.Services/Generic/GenericBudgetedTransactionService.cs, OpenBudgeteer.Core.Data.Repository/BudgetedTransactionRepository.cs | `[{"at": "OpenBudgeteer.Core.Data.Services/Generic/GenericBudgetedTransactionService.cs:19", "has": "_budgetedTransactionRepository"}]` |  |  |  |  |  |  |
| Rule service | funzionalità |  | Data services |  | Keeps the rules with their mapping rules. | OpenBudgeteer.Core.Data.Services/EFCore/EFCoreBucketRuleSetService.cs, OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs, OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs, OpenBudgeteer.Core.Data.Repository/MappingRuleRepository.cs | `[{"at": "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs:43", "has": "Update(BucketRuleSet entity)"}]` |  |  |  |  |  |  |
| Import profile service | funzionalità |  | Data services |  | Keeps the import profiles. | OpenBudgeteer.Core.Data.Services/EFCore/EFCoreImportProfileService.cs, OpenBudgeteer.Core.Data.Services/Generic/GenericImportProfileService.cs, OpenBudgeteer.Core.Data.Repository/ImportProfileRepository.cs | `[{"at": "OpenBudgeteer.Core.Data.Services/Generic/GenericImportProfileService.cs:18", "has": "Create(ImportProfile entity)"}]` |  |  |  |  |  |  |
| Budget database | database |  | OpenBudgeteer | MariaDB, MySQL, Postgres | The relational database of the budget, with its schema, its migrations and its connection. | OpenBudgeteer.Core.Data.Entities, OpenBudgeteer.Core.Data, OpenBudgeteer.Core.Data.MySql.Migrations, OpenBudgeteer.Core.Data.Postgres.Migrations | `[{"at": "OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:6", "has": "class DatabaseContext"}]` |  |  |  |  |  |  |
| Database connection | funzionalità |  | Budget database |  | Chooses the database from the configuration, checks that it answers and creates database and user when the root password is given. | OpenBudgeteer.Core.Data/Connection, OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs, OpenBudgeteer.Core.Data/Initialization/IDatabaseInitializer.cs, OpenBudgeteer.Core.Data/Initialization/MariaDbDatabaseInitializer.cs, OpenBudgeteer.Core.Data/Initialization/PostgresDatabaseInitializer.cs, OpenBudgeteer.Core.Data/Initialization/NoOpDatabaseInitializer.cs, OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs | `[{"at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:13", "has": "AddDatabase"}]` |  |  |  |  |  |  |
| Demo data generator | funzionalità |  | Budget database |  | Fills an empty database with sample accounts, buckets and transactions. | OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs | `[{"at": "OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs:18", "has": "GenerateDemoData"}]` |  |  |  |  |  |  |
| MySQL and MariaDB migrations | altro |  | Budget database |  | The schema migrations for MariaDB and MySQL, with the system bucket group and buckets. | OpenBudgeteer.Core.Data.MySql.Migrations | `[{"at": "OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:64", "has": "OpenBudgeteer.Core.Data.MySql.Migrations"}]` |  |  |  |  |  |  |
| PostgreSQL migrations | altro |  | Budget database |  | The schema migrations for PostgreSQL, with the system bucket group and buckets. | OpenBudgeteer.Core.Data.Postgres.Migrations | `[{"at": "OpenBudgeteer.Core.Data/Connection/PostgresConnector.cs:63", "has": "OpenBudgeteer.Core.Data.Postgres.Migrations"}]` |  |  |  |  |  |  |
| SQLite migrations | altro |  | Budget database |  | The leftover migrations of SQLite, no longer a provider and not part of the solution. | OpenBudgeteer.Core.Data.Sqlite.Migrations | `[{"at": "OpenBudgeteer.Core.Data.Sqlite.Migrations/OpenBudgeteer.Core.Data.Sqlite.Migrations.csproj:4", "has": "net8.0"}, {"at": "CHANGELOG.md:161", "has": "Dropping support for SQLite"}]` |  |  |  |  |  |  |
| Account | entità |  | Budget database | Budget database | A bank account or another place that holds money. | OpenBudgeteer.Core.Data.Entities/Models/Account.cs, store:budget/Account | `[{"at": "OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:8", "has": "DbSet<Account>"}]` |  |  |  |  |  |  |
| Bank transaction | entità |  | Budget database | Budget database | A transaction of an account. | OpenBudgeteer.Core.Data.Entities/Models/BankTransaction.cs, store:budget/BankTransaction | `[{"at": "OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:9", "has": "DbSet<BankTransaction>"}]` |  |  |  |  |  |  |
| Recurring transaction | entità |  | Budget database | Budget database | A transaction that comes back, with its first date and its recurrence. | OpenBudgeteer.Core.Data.Entities/Models/RecurringBankTransaction.cs, store:budget/RecurringBankTransaction | `[{"at": "OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:10", "has": "DbSet<RecurringBankTransaction>"}]` |  |  |  |  |  |  |
| Bucket | entità |  | Budget database | Budget database | A purpose money is set aside for. | OpenBudgeteer.Core.Data.Entities/Models/Bucket.cs, store:budget/Bucket | `[{"at": "OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:11", "has": "DbSet<Bucket>"}]` |  |  |  |  |  |  |
| Bucket group | entità |  | Budget database | Budget database | A named and ordered group of buckets. | OpenBudgeteer.Core.Data.Entities/Models/BucketGroup.cs, store:budget/BucketGroup | `[{"at": "OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:12", "has": "DbSet<BucketGroup>"}]` |  |  |  |  |  |  |
| Bucket movement | entità |  | Budget database | Budget database | Money put into a bucket or taken out of it. | OpenBudgeteer.Core.Data.Entities/Models/BucketMovement.cs, store:budget/BucketMovement | `[{"at": "OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:13", "has": "DbSet<BucketMovement>"}]` |  |  |  |  |  |  |
| Bucket version | entità |  | Budget database | Budget database | The type and target of a bucket from a date on. | OpenBudgeteer.Core.Data.Entities/Models/BucketVersion.cs, store:budget/BucketVersion | `[{"at": "OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:14", "has": "DbSet<BucketVersion>"}]` |  |  |  |  |  |  |
| Budgeted transaction | entità |  | Budget database | Budget database | The part of a transaction assigned to a bucket. | OpenBudgeteer.Core.Data.Entities/Models/BudgetedTransaction.cs, store:budget/BudgetedTransaction | `[{"at": "OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:15", "has": "DbSet<BudgetedTransaction>"}]` |  |  |  |  |  |  |
| Import profile | entità |  | Budget database | Budget database | How the columns of a CSV file become transactions of an account. | OpenBudgeteer.Core.Data.Entities/Models/ImportProfile.cs, store:budget/ImportProfile | `[{"at": "OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:16", "has": "DbSet<ImportProfile>"}]` |  |  |  |  |  |  |
| Bucket rule set | entità |  | Budget database | Budget database | A rule with the bucket it proposes. | OpenBudgeteer.Core.Data.Entities/Models/BucketRuleSet.cs, store:budget/BucketRuleSet | `[{"at": "OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:17", "has": "DbSet<BucketRuleSet>"}]` |  |  |  |  |  |  |
| Mapping rule | entità |  | Budget database | Budget database | One condition of a rule: a field, a comparison and a value. | OpenBudgeteer.Core.Data.Entities/Models/MappingRule.cs, store:budget/MappingRule | `[{"at": "OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:18", "has": "DbSet<MappingRule>"}]` |  |  |  |  |  |  |
| Settings and session store | database |  | OpenBudgeteer | Redis | The Redis keys of the web app, under an optional prefix. | OpenBudgeteer.Blazor/Common/Services/RedisService.cs, OpenBudgeteer.Blazor/Common/Services/IRedisService.cs, OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs | `[{"at": "OpenBudgeteer.Blazor/Common/Services/RedisService.cs:22", "has": "GetKey"}]` |  |  |  |  |  |  |
| Session | entità |  | Settings and session store | Settings and session store | A server-side session of the signed-in user, with an expiry. | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs::SessionData, store:redis/auth:session | `[{"at": "OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:18", "has": "\"auth:session\""}]` |  |  |  |  |  |  |
| Password hash | entità |  | Settings and session store | Settings and session store | The hash of the configured password. | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs::PASSWORD_HASH_KEY, store:redis/auth:password_hash | `[{"at": "OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:19", "has": "\"auth:password_hash\""}]` |  |  |  |  |  |  |
| App setting | entità |  | Settings and session store | Settings and session store | How many records the home, transaction and report pages show. | OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs::AppSettings, store:redis/app settings | `[{"at": "OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs:23", "has": "\"HomePage:TopCount\""}]` |  |  |  |  |  |  |
| Theme setting | entità |  | Settings and session store | Settings and session store | The dark mode and the changed colours of the light and dark palettes. | OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs::MudThemeSetting, store:redis/Theme | `[{"at": "OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs:19", "has": "\"Theme:IsDarkMode\""}]` |  |  |  |  |  |  |
| Authentication cookie | entità |  | Web app | Browser | The cookie with the user's name and the session identifier. | OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs, store:cookies/OpenBudgeteer.Auth | `[{"at": "OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs:32", "has": "OpenBudgeteer.Auth"}]` |  |  |  |  |  |  |
| Test suite | altro |  | OpenBudgeteer |  | The xUnit tests of the view models, the repositories and the authentication. | OpenBudgeteer.Core.Test, OpenBudgeteer.Blazor.Test | `[{"at": ".github/workflows/test.yml:62", "has": "dotnet test OpenBudgeteer.Core.Test"}]` |  |  |  |  |  |  |
| Core tests | altro |  | Test suite |  | The tests of the repositories on an in-memory database and of the view models on mocks. | OpenBudgeteer.Core.Test | `[{"at": "OpenBudgeteer.Core.Test/Tests/Database/BaseDatabaseTest.cs:39", "has": "UseInMemoryDatabase"}]` |  |  |  |  |  |  |
| Authentication tests | altro |  | Test suite |  | The tests of login, logout and sessions on a test host with an in-memory replacement of Redis. | OpenBudgeteer.Blazor.Test | `[{"at": "OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:34", "has": "UseTestServer"}]` |  |  |  |  |  |  |
| Delivery | altro |  | OpenBudgeteer |  | The workflows, the images and the compose examples. | .github/workflows, Dockerfile, API.Dockerfile, .dockerignore, examples, OpenBudgeteer.sln | `[{"at": "Dockerfile:20", "has": "OpenBudgeteer.dll"}]` |  |  |  |  |  |  |
| Test workflow | altro |  | Delivery |  | Builds the web app and runs the two test projects. | .github/workflows/test.yml | `[{"at": ".github/workflows/test.yml:1", "has": "name: Test"}]` |  |  |  |  |  |  |
| Pre-release workflow | altro |  | Delivery |  | Tests and publishes the pre-release images on every push to main. | .github/workflows/docker-image-pre-release.yml | `[{"at": ".github/workflows/docker-image-pre-release.yml:1", "has": "Docker Image (pre-release)"}]` |  |  |  |  |  |  |
| Release workflow | altro |  | Delivery |  | Checks the version, tests, publishes the images and creates the GitHub release on a version tag. | .github/workflows/docker-image-release.yml | `[{"at": ".github/workflows/docker-image-release.yml:1", "has": "Docker Image (Release)"}]` |  |  |  |  |  |  |
| App image | altro |  | Delivery |  | The container image of the web app. | Dockerfile | `[{"at": "Dockerfile:15", "has": "OpenBudgeteer.Blazor.csproj"}]` |  |  |  |  |  |  |
| API image | altro |  | Delivery |  | The container image of the web API. | API.Dockerfile | `[{"at": "API.Dockerfile:15", "has": "OpenBudgeteer.API.csproj"}]` |  |  |  |  |  |  |
| Compose examples | altro |  | Delivery |  | One compose file per database and an example of the environment file. | examples | `[{"at": "examples/compose-mariadb.yaml:16", "has": "CONNECTION_PROVIDER=mariadb"}]` |  |  |  |  |  |  |

## 4. Flows

### Home statistics

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Main layout, Home page, Home view model, App settings service, Account service, Bank transaction service, Bucket service, Budgeted transaction service, Account, Bank transaction, Bucket, Budgeted transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main layout | Home in the navigation menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Home page | counts, bank balances, highest incomes and expenses |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main layout | choice of Home | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:2 | Href="/" |
| 2 | Main layout | Home page | opening of the page | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:2 | Href="/" |
| 3 | App settings service | Home page | number of records to show | legge | OpenBudgeteer.Blazor/Pages/Index.razor.cs:23 | CurrentSettings.HomePageTopCount |
| 4 | Home page | Home view model | request of the statistics | chiama | OpenBudgeteer.Blazor/Pages/Index.razor.cs:23 | _dataContext.LoadData |
| 5 | Home view model | Account service | accounts to count | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/HomePageViewModel.cs:106 | AccountService.GetAll |
| 6 | Home view model | Bank transaction service | transactions to count and sum | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/HomePageViewModel.cs:107 | BankTransactionService.GetAll |
| 7 | Home view model | Bucket service | buckets to count | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/HomePageViewModel.cs:108 | BucketService.GetAll |
| 8 | Home view model | Budgeted transaction service | transactions to rank | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/HomePageViewModel.cs:120 | BudgetedTransactionService |
| 9 | Account | Account service | accounts | legge | OpenBudgeteer.Core.Data.Repository/AccountRepository.cs:17 | DatabaseContext.Account |
| 10 | Bank transaction | Bank transaction service | bank transactions | legge | OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs:18 | DatabaseContext.BankTransaction |
| 11 | Bucket | Bucket service | buckets | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:42 | _bucketRepository |
| 12 | Budgeted transaction | Budgeted transaction service | bucket assignments | legge | OpenBudgeteer.Core.Data.Repository/BudgetedTransactionRepository.cs:18 | DatabaseContext.BudgetedTransaction |
| 13 | Home view model | Home page | statistics | trasferisce | OpenBudgeteer.Blazor/Pages/Index.razor:97 | @_dataContext.TotalAccounts |

### Account listing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Main layout, Account page, Account view models, Account service, Bank transaction service, Account, Bank transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main layout | Account in the navigation menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Account page | active accounts with their figures |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main layout | choice of Account | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:5 | Href="account" |
| 2 | Main layout | Account page | opening of the page | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:5 | Href="account" |
| 3 | Account page | Account view models | request of the accounts | chiama | OpenBudgeteer.Blazor/Pages/Account.razor.cs:23 | _dataContext.LoadData() |
| 4 | Account view models | Account service | request of the active accounts | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/AccountPageViewModel.cs:38 | GetActiveAccounts |
| 5 | Account | Account service | active accounts | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericAccountService.cs:41 | _accountRepository |
| 6 | Account view models | Bank transaction service | account of which the transactions are wanted | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/AccountPageViewModel.cs:44 | BankTransactionService.GetFromAccount |
| 7 | Bank transaction | Bank transaction service | transactions of the account | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs:49 | _bankTransactionRepository |
| 8 | Account view models | Account page | accounts with figures | trasferisce | OpenBudgeteer.Blazor/Pages/Account.razor:22 | _dataContext.Accounts |

### Account creation and edit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Account page, Edit Account dialog, Account view models, Account service, Account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account page | New account or Edit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Account | account created or changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Account page | click on New account or Edit | attiva | OpenBudgeteer.Blazor/Pages/Account.razor:11 | ShowEditAccountDialog(null) |
| 2 | Account page | Edit Account dialog | account to fill in | attiva | OpenBudgeteer.Blazor/Pages/Account.razor.cs:45 | ShowAsync<EditAccountDialog> |
| 3 | User | Edit Account dialog | account name | attiva | OpenBudgeteer.Blazor/Shared/Dialog/EditAccountDialog.razor:16 | ConfirmSave |
| 4 | Edit Account dialog | Account page | confirmation | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/EditAccountDialog.razor:50 | MudDialog.Close |
| 5 | Account page | Account view models | account to save | chiama | OpenBudgeteer.Blazor/Pages/Account.razor.cs:49 | CreateOrUpdateAccount |
| 6 | Account view models | Account service | account to save | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/AccountViewModel.cs:165 | AccountService.Create |
| 7 | Account service | Account | new or changed account | scrive | OpenBudgeteer.Core.Data.Repository/AccountRepository.cs:31 | Account.Add(entity) |

### Account closing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Account page, Message dialogs, Account view models, Account service, Bank transaction, Account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account page | Close |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Account | account set to inactive, only with a balance of zero |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Account page | click on Close | attiva | OpenBudgeteer.Blazor/Pages/Account.razor:44 | ShowCloseAccountDialog(account) |
| 2 | Account page | Message dialogs | question | attiva | OpenBudgeteer.Blazor/Pages/Account.razor.cs:64 | ShowAsync<DeleteConfirmationDialog> |
| 3 | Message dialogs | Account page | confirmation | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor:43 | ConfirmYes |
| 4 | Account page | Account view models | account to close | chiama | OpenBudgeteer.Blazor/Pages/Account.razor.cs:68 | account.CloseAccount() |
| 5 | Account view models | Account service | account identifier | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/AccountViewModel.cs:190 | AccountService.CloseAccount |
| 6 | Bank transaction | Account service | balance of the account | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericAccountService.cs:54 | _bankTransactionRepository |
| 7 | Account service | Account | inactive flag | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericAccountService.cs:64 | Update(account) |

### Account transactions display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Account page, Account Transactions dialog, Transaction view models, Bank transaction service, Bank transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account page | Display Transactions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Account Transactions dialog | transactions of the account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Account page | click on Display Transactions | attiva | OpenBudgeteer.Blazor/Pages/Account.razor:30 | ShowTransactionListingDialog(account) |
| 2 | Account page | Transaction view models | account identifier | chiama | OpenBudgeteer.Blazor/Pages/Account.razor.cs:93 | LoadDataAsync(account.AccountId) |
| 3 | Transaction view models | Bank transaction service | account identifier | chiama | OpenBudgeteer.Core/ViewModels/Helper/TransactionListingViewModel.cs:143 | BankTransactionService.GetFromAccount |
| 4 | Bank transaction | Bank transaction service | transactions of the account | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs:49 | _bankTransactionRepository |
| 5 | Account page | Account Transactions dialog | transactions of the account | trasferisce | OpenBudgeteer.Blazor/Pages/Account.razor.cs:104 | ShowAsync<TransactionDialog> |

### Transactions of the month

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Main layout, Transaction page, Transaction view models, Account service, Bucket service, Bank transaction service, Budgeted transaction service, Account, Bucket, Bank transaction, Budgeted transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main layout | Transaction in the navigation menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Transaction page | transactions of the month with their buckets |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main layout | choice of Transaction | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:8 | Href="transaction" |
| 2 | Main layout | Transaction page | opening of the page | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:8 | Href="transaction" |
| 3 | Transaction page | Transaction view models | request of the transactions of the month | chiama | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:68 | _dataContext.LoadDataAsync() |
| 4 | Transaction view models | Account service | request of the active accounts | chiama | OpenBudgeteer.Core/ViewModels/Helper/TransactionListingViewModel.cs:54 | ServiceManager.AccountService |
| 5 | Transaction view models | Bucket service | request of the buckets active in the month | chiama | OpenBudgeteer.Core/ViewModels/Helper/TransactionListingViewModel.cs:57 | BucketService.GetActiveBuckets |
| 6 | Transaction view models | Bank transaction service | start and end of the month | chiama | OpenBudgeteer.Core/ViewModels/Helper/TransactionListingViewModel.cs:58 | ServiceManager.BankTransactionService |
| 7 | Transaction view models | Budgeted transaction service | transaction of which the buckets are wanted | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/TransactionViewModel.cs:211 | serviceManager.BudgetedTransactionService |
| 8 | Account | Account service | active accounts | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericAccountService.cs:41 | _accountRepository |
| 9 | Bucket | Bucket service | active buckets with versions | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:71 | AllWithVersions |
| 10 | Bank transaction | Bank transaction service | transactions of the period | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs:30 | _bankTransactionRepository |
| 11 | Budgeted transaction | Budgeted transaction service | bucket assignments of the transaction | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBudgetedTransactionService.cs:45 | _budgetedTransactionRepository |
| 12 | Transaction view models | Transaction page | transactions with their buckets | trasferisce | OpenBudgeteer.Blazor/Pages/Transaction.razor:106 | _dataContext.Transactions |

### Transaction creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Transaction page, Create Transaction dialog, Select Bucket dialog, Transaction view models, Bank transaction service, Bank transaction, Budgeted transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Transaction page | Create Transaction |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bank transaction | transaction created |
| state change | Budgeted transaction | its amount assigned to buckets, where a bucket is chosen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Transaction page | click on Create Transaction | attiva | OpenBudgeteer.Blazor/Pages/Transaction.razor:38 | ShowCreateTransactionDialog |
| 2 | Transaction page | Create Transaction dialog | empty transaction | attiva | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:111 | ShowAsync<CreateTransactionDialog> |
| 3 | Create Transaction dialog | Select Bucket dialog | buckets to choose from | attiva | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor:166 | ShowAsync<BucketSelectDialog> |
| 4 | Select Bucket dialog | Create Transaction dialog | chosen bucket | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/BucketSelectDialog.razor:148 | DialogResult.Ok(bucket) |
| 5 | Create Transaction dialog | Transaction page | confirmation | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor:143 | CreateDialogResponse.Create |
| 6 | Transaction page | Transaction view models | new transaction | chiama | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:116 | _dataContext.CreateItem(_createTransactionDataContext) |
| 7 | Transaction view models | Bank transaction service | new transaction with its buckets | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/TransactionViewModel.cs:518 | BankTransactionService.Create |
| 8 | Bank transaction service | Bank transaction | new transaction | scrive | OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs:35 | BankTransaction.Add(entity) |
| 9 | Bank transaction service | Budgeted transaction | bucket assignments carried by the transaction | scrive | OpenBudgeteer.Core/ViewModels/EntityViewModels/TransactionViewModel.cs:428 | result.BudgetedTransactions.Add |

### Transfer creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Transaction page, Create Transfer dialog, Transaction view models, Bank transaction service, Bank transaction, Budgeted transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Transaction page | Create Transfer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bank transaction | sending and receiving transaction created |
| state change | Budgeted transaction | both assigned to the system bucket Transfer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Transaction page | click on Create Transfer | attiva | OpenBudgeteer.Blazor/Pages/Transaction.razor:44 | ShowCreateTransferDialog |
| 2 | Transaction page | Create Transfer dialog | two empty transactions | attiva | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:160 | ShowAsync<CreateTransferDialog> |
| 3 | Create Transfer dialog | Transaction page | confirmation | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor:103 | ConfirmCreate |
| 4 | Transaction page | Transaction view models | sending and receiving transaction with the Transfer bucket | chiama | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:188 | _dataContext.CreateItem(sender) |
| 5 | Transaction view models | Bank transaction service | each transaction with its bucket | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/TransactionViewModel.cs:518 | BankTransactionService.Create |
| 6 | Bank transaction service | Bank transaction | new transaction | scrive | OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs:35 | BankTransaction.Add(entity) |
| 7 | Bank transaction service | Budgeted transaction | assignment to the Transfer bucket | scrive | OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs:35 | BankTransaction.Add(entity) |

### Transaction edit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Transaction page, Select Bucket dialog, Transaction view models, Bank transaction service, Budgeted transaction, Bank transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Transaction page | Edit, then Save all |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bank transaction | changed transactions stored |
| state change | Budgeted transaction | old assignments replaced by the new ones |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Transaction page | click on Edit and on Save all | attiva | OpenBudgeteer.Blazor/Pages/Transaction.razor:19 | SaveAllTransaction |
| 2 | Transaction page | Select Bucket dialog | buckets to choose from | attiva | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:344 | ShowAsync<BucketSelectDialog> |
| 3 | Select Bucket dialog | Transaction page | chosen bucket | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/BucketSelectDialog.razor:148 | DialogResult.Ok(bucket) |
| 4 | Transaction page | Transaction view models | order to save the transactions in modification | chiama | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:292 | _dataContext.SaveAllTransaction() |
| 5 | Transaction view models | Bank transaction service | changed transaction with its buckets | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/TransactionViewModel.cs:524 | BankTransactionService.Update |
| 6 | Bank transaction service | Budgeted transaction | removal of the old assignments | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs:82 | _budgetedTransactionRepository.DeleteRange |
| 7 | Bank transaction service | Bank transaction | changed transaction with its new assignments | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs:95 | _bankTransactionRepository.Update |

### Transaction deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Transaction page, Message dialogs, Transaction view models, Bank transaction service, Bank transaction, Budgeted transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Transaction page | Delete Selected |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bank transaction | selected transactions deleted |
| state change | Budgeted transaction | their assignments deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Transaction page | click on Delete Selected | attiva | OpenBudgeteer.Blazor/Pages/Transaction.razor:57 | DeleteSelectedTransactions |
| 2 | Transaction page | Message dialogs | question | attiva | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:250 | ShowAsync<DeleteConfirmationDialog> |
| 3 | Message dialogs | Transaction page | confirmation | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor:43 | ConfirmYes |
| 4 | Transaction page | Transaction view models | selected transactions | chiama | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:255 | DeleteTransaction() |
| 5 | Transaction view models | Bank transaction service | transaction identifier | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/TransactionViewModel.cs:605 | BankTransactionService.Delete |
| 6 | Bank transaction service | Bank transaction | removal of the transaction | scrive | OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs:64 | BankTransaction.Remove(entity) |
| 7 | Bank transaction service | Budgeted transaction | removal of the assignments loaded with the transaction | scrive | OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs:60 | Include(i => i.BudgetedTransactions) |

### Bucket proposal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Transaction page, Message dialogs, Transaction view models, Rule service, Bucket service, Bucket rule set, Mapping rule, Bucket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Transaction page | Propose Buckets |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Transaction page | proposed buckets in edit mode, stored only with Save all |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Transaction page | click on Propose Buckets | attiva | OpenBudgeteer.Blazor/Pages/Transaction.razor:64 | ProposeBucketsAsync |
| 2 | Transaction page | Message dialogs | progress message | attiva | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:277 | ShowAsync<InfoDialog> |
| 3 | Transaction page | Transaction view models | request for the transactions without a bucket | chiama | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:279 | _dataContext.ProposeBuckets() |
| 4 | Transaction view models | Rule service | request of the rules and their conditions | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/TransactionViewModel.cs:667 | BucketRuleSetService.GetAll |
| 5 | Bucket rule set | Rule service | rules by priority | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs:29 | _bucketRuleSetRepository |
| 6 | Mapping rule | Rule service | conditions of the rule | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs:37 | _mappingRuleRepository |
| 7 | Transaction view models | Bucket service | bucket of the rule that applies | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/TransactionViewModel.cs:681 | BucketService.Get |
| 8 | Bucket | Bucket service | proposed bucket | legge | OpenBudgeteer.Core.Data.Repository/BucketRepository.cs:36 | DatabaseContext.Bucket |
| 9 | Transaction view models | Transaction page | proposed buckets | trasferisce | OpenBudgeteer.Core/ViewModels/EntityViewModels/TransactionViewModel.cs:658 | Buckets.Add(PartialBucketViewModel.CreateFromBucket |

### Recurring transaction listing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Transaction page, Recurring Transactions dialog, Recurring transaction view models, Account service, Recurring transaction service, Account, Recurring transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Transaction page | Manage Recurring Transactions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Recurring Transactions dialog | recurring transactions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Transaction page | click on Manage Recurring Transactions | attiva | OpenBudgeteer.Blazor/Pages/Transaction.razor:79 | ShowRecurringTransactionDialog |
| 2 | Transaction page | Recurring transaction view models | request of the recurring transactions | chiama | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:317 | _recurringTransactionHandlerViewModel.LoadDataAsync() |
| 3 | Recurring transaction view models | Account service | request of the active accounts | chiama | OpenBudgeteer.Core/ViewModels/Helper/RecurringTransactionHandlerViewModel.cs:57 | ServiceManager.AccountService |
| 4 | Recurring transaction view models | Recurring transaction service | request of the recurring transactions | chiama | OpenBudgeteer.Core/ViewModels/Helper/RecurringTransactionHandlerViewModel.cs:62 | RecurringBankTransactionService |
| 5 | Account | Account service | active accounts | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericAccountService.cs:41 | _accountRepository |
| 6 | Recurring transaction | Recurring transaction service | recurring transactions | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericRecurringBankTransactionService.cs:30 | _recurringBankTransactionRepository |
| 7 | Transaction page | Recurring Transactions dialog | recurring transactions | trasferisce | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:327 | ShowAsync<RecurringTransactionDialog> |

### Recurring transaction creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Recurring Transactions dialog, Recurring transaction view models, Recurring transaction service, Recurring transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recurring Transactions dialog | Create Transaction of the dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Recurring transaction | recurring transaction created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Recurring Transactions dialog | click on Create Transaction | attiva | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:45 | StartCreateNewRecurringTransaction |
| 2 | Recurring Transactions dialog | Recurring transaction view models | new recurring transaction | chiama | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:274 | DataContext.CreateItem() |
| 3 | Recurring transaction view models | Recurring transaction service | new recurring transaction | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/RecurringTransactionViewModel.cs:317 | RecurringBankTransactionService.Create |
| 4 | Recurring transaction service | Recurring transaction | new recurring transaction | scrive | OpenBudgeteer.Core.Data.Repository/RecurringBankTransactionRepository.cs:34 | RecurringBankTransaction.Add(entity) |

### Recurring transaction edit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Recurring Transactions dialog, Recurring transaction view models, Recurring transaction service, Recurring transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recurring Transactions dialog | edit all, then save all |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Recurring transaction | changed recurring transactions stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Recurring Transactions dialog | click on the save button | attiva | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:24 | SaveAllRecurringTransaction |
| 2 | Recurring Transactions dialog | Recurring transaction view models | order to save the changes | chiama | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:309 | DataContext.SaveAllTransaction() |
| 3 | Recurring transaction view models | Recurring transaction service | changed recurring transaction | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/RecurringTransactionViewModel.cs:319 | RecurringBankTransactionService.Update |
| 4 | Recurring transaction service | Recurring transaction | changed recurring transaction | scrive | OpenBudgeteer.Core.Data.Repository/RecurringBankTransactionRepository.cs:46 | RecurringBankTransaction.Update(entity) |

### Recurring transaction deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Recurring Transactions dialog, Message dialogs, Recurring transaction view models, Recurring transaction service, Recurring transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recurring Transactions dialog | delete of the selected rows |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Recurring transaction | selected recurring transactions deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Recurring Transactions dialog | click on the delete button | attiva | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:61 | DeleteSelectedRecurringTransactions |
| 2 | Recurring Transactions dialog | Message dialogs | question | attiva | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:326 | ShowAsync<DeleteConfirmationDialog> |
| 3 | Message dialogs | Recurring Transactions dialog | confirmation | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor:43 | ConfirmYes |
| 4 | Recurring Transactions dialog | Recurring transaction view models | selected recurring transactions | chiama | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:331 | DeleteItem() |
| 5 | Recurring transaction view models | Recurring transaction service | recurring transaction identifier | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/RecurringTransactionViewModel.cs:360 | RecurringBankTransactionService.Delete |
| 6 | Recurring transaction service | Recurring transaction | removal of the recurring transaction | scrive | OpenBudgeteer.Core.Data.Repository/RecurringBankTransactionRepository.cs:61 | RecurringBankTransaction.Remove(entity) |

### Booking of the recurring transactions of a month

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Transaction page, Transaction view models, Recurring transaction service, Recurring transaction, Bank transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Transaction page | Add Recurring Transactions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bank transaction | a transaction for every occurrence in the selected month, without a check on those already booked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Transaction page | click on Add Recurring Transactions | attiva | OpenBudgeteer.Blazor/Pages/Transaction.razor:73 | AddRecurringTransactions |
| 2 | Transaction page | Transaction view models | request to book the month | chiama | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:304 | _dataContext.AddRecurringTransactionsAsync() |
| 3 | Transaction view models | Recurring transaction service | selected month | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/TransactionPageViewModel.cs:178 | CreatePendingBankTransactionAsync |
| 4 | Recurring transaction | Recurring transaction service | recurring transactions | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericRecurringBankTransactionService.cs:38 | _recurringBankTransactionRepository.AllWithIncludedEntities |
| 5 | Recurring transaction service | Bank transaction | transactions due in the month | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericRecurringBankTransactionService.cs:90 | _bankTransactionRepository.CreateRange |

### Budget of the month

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Main layout, Bucket page, Bucket view models, Bucket group service, Bucket service, Budgeted transaction service, Bank transaction service, Bucket movement service, Bucket group, Bucket, Budgeted transaction, Bank transaction, Bucket movement |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main layout | Bucket in the navigation menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Bucket page | buckets by group and budget figures of the month |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main layout | choice of Bucket | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:11 | Href="bucket" |
| 2 | Main layout | Bucket page | opening of the page | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:11 | Href="bucket" |
| 3 | Bucket page | Bucket view models | request of the buckets of the month | chiama | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:37 | _dataContext.LoadDataAsync() |
| 4 | Bucket view models | Bucket group service | request of the groups with their buckets | chiama | OpenBudgeteer.Core/ViewModels/Helper/BucketListingViewModel.cs:120 | BucketGroupService.GetAll() |
| 5 | Bucket group | Bucket group service | groups with their buckets | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs:28 | _bucketGroupRepository |
| 6 | Bucket view models | Bucket service | bucket and month of which the figures are wanted | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketViewModel.cs:501 | BucketService.GetFigures |
| 7 | Bucket | Bucket service | bucket with its transactions and movements | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:107 | ByIdWithTransactions |
| 8 | Bucket view models | Budgeted transaction service | month of the income and expenses | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/BucketPageViewModel.cs:235 | BudgetedTransactionService |
| 9 | Budgeted transaction | Budgeted transaction service | bucket assignments without transfers | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBudgetedTransactionService.cs:78 | _budgetedTransactionRepository |
| 10 | Bucket view models | Bank transaction service | request of every transaction | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/BucketPageViewModel.cs:250 | ServiceManager.BankTransactionService |
| 11 | Bank transaction | Bank transaction service | amounts of the transactions | legge | OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs:18 | DatabaseContext.BankTransaction |
| 12 | Bucket view models | Bucket movement service | request of every movement | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/BucketPageViewModel.cs:258 | ServiceManager.BucketMovementService |
| 13 | Bucket movement | Bucket movement service | amounts of the movements | legge | OpenBudgeteer.Core.Data.Repository/BucketMovementRepository.cs:17 | DatabaseContext.BucketMovement |
| 14 | Bucket view models | Bucket page | buckets and figures | trasferisce | OpenBudgeteer.Blazor/Pages/Bucket.razor:123 | _dataContext.LoadedBuckets |

### Month change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Month selector, Bucket page, Transaction page, Report page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Month selector | previous, next, month or year |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Bucket page | buckets of the chosen month |
| value shown | Transaction page | transactions of the chosen month |
| value shown | Report page | bucket charts up to the chosen month |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Month selector | chosen month | attiva | OpenBudgeteer.Blazor/Shared/YearMonthSelector.razor:10 | DataContext.PreviousMonth |
| 2 | Month selector | Bucket page | change of the month | attiva | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:39 | SelectedYearMonthChanged += |
| 3 | Month selector | Transaction page | change of the month | attiva | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:59 | SelectedYearMonthChanged += |
| 4 | Month selector | Report page | change of the month | attiva | OpenBudgeteer.Blazor/Pages/Report.razor.cs:144 | SelectedYearMonthChanged += |

### Bucket creation and edit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bucket page, Edit Bucket dialog, Bucket view models, Bucket service, Bucket, Bucket version |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bucket page | Create Bucket or the edit icon of a bucket |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bucket | bucket created or changed |
| state change | Bucket version | a version created or the one of the same month overwritten, where type or target changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bucket page | click on Create Bucket or on the edit icon | attiva | OpenBudgeteer.Blazor/Pages/Bucket.razor:76 | ShowEditBucketDialog |
| 2 | Bucket page | Edit Bucket dialog | bucket to fill in | attiva | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:81 | ShowAsync<EditBucketDialog> |
| 3 | Edit Bucket dialog | Bucket page | confirmation | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor:210 | MudDialog.Close |
| 4 | Bucket page | Bucket view models | bucket to save | chiama | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:85 | _dataContext.SaveChanges(bucket) |
| 5 | Bucket view models | Bucket service | bucket with its version | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketViewModel.cs:662 | BucketService.Create |
| 6 | Bucket service | Bucket | new or changed bucket | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:262 | _bucketRepository.Update(entity) |
| 7 | Bucket service | Bucket version | version carried by the bucket | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:257 | BucketVersions.Add(newVersion) |

### Bucket closing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bucket page, Message dialogs, Bucket view models, Bucket service, Budgeted transaction, Bucket movement, Bucket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bucket page | delete icon of a bucket |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bucket | bucket inactive from the next month, or deleted when it has no transactions and movements |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bucket page | click on the delete icon | attiva | OpenBudgeteer.Blazor/Pages/Bucket.razor:234 | CloseBucket(context) |
| 2 | Bucket page | Message dialogs | question | attiva | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:102 | ShowAsync<DeleteConfirmationDialog> |
| 3 | Message dialogs | Bucket page | confirmation | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor:43 | ConfirmYes |
| 4 | Bucket page | Bucket view models | bucket to close | chiama | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:106 | _dataContext.CloseBucket(bucket) |
| 5 | Bucket view models | Bucket service | bucket identifier and month | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketViewModel.cs:729 | BucketService.Close |
| 6 | Budgeted transaction | Bucket service | assignments of the bucket | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:270 | _budgetedTransactionRepository.All() |
| 7 | Bucket movement | Bucket service | movements of the bucket | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:271 | _bucketMovementRepository.All() |
| 8 | Bucket service | Bucket | inactive flag or removal | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:279 | _bucketRepository.Update(entity) |

### Money movement of a bucket

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bucket page, Bucket view models, Bucket service, Bucket movement |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bucket page | amount typed in the In and Out field, Enter key |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bucket movement | movement created in the selected month |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bucket page | amount to move | attiva | OpenBudgeteer.Blazor/Pages/Bucket.razor:179 | InOut_Changed(context, args) |
| 2 | Bucket page | Bucket view models | amount to move | chiama | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:132 | bucket.HandleInOutInput() |
| 3 | Bucket view models | Bucket service | bucket, amount and date | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketViewModel.cs:762 | BucketService.CreateMovement |
| 4 | Bucket service | Bucket movement | new movement | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:317 | _bucketMovementRepository.Create |

### Budget distribution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bucket page, Bucket view models, Bucket service, Bucket movement |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bucket page | Distribute Budget |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bucket movement | a movement for every want and every negative balance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bucket page | click on Distribute Budget | attiva | OpenBudgeteer.Blazor/Pages/Bucket.razor:83 | DistributeBudget |
| 2 | Bucket page | Bucket view models | order to distribute | chiama | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:48 | _dataContext.DistributeBudget() |
| 3 | Bucket view models | Bucket service | bucket, wanted amount and date | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketViewModel.cs:762 | BucketService.CreateMovement |
| 4 | Bucket service | Bucket movement | new movements | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:317 | _bucketMovementRepository.Create |

### Bucket details display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bucket page, Bucket Details dialog, Bucket view models, Budgeted transaction service, Bucket movement service, Budgeted transaction, Bucket movement |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bucket page | details icon of a bucket |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Bucket Details dialog | transactions, movements and charts of the bucket |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bucket page | click on the details icon | attiva | OpenBudgeteer.Blazor/Pages/Bucket.razor:228 | DisplayBucketDetails(context) |
| 2 | Bucket page | Bucket view models | bucket of which the details are wanted | chiama | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:149 | dialogDataContext.LoadDataAsync |
| 3 | Bucket view models | Budgeted transaction service | bucket identifier | chiama | OpenBudgeteer.Core/ViewModels/Helper/BucketDetailsViewModel.cs:191 | ServiceManager.BudgetedTransactionService |
| 4 | Bucket view models | Bucket movement service | bucket identifier | chiama | OpenBudgeteer.Core/ViewModels/Helper/BucketDetailsViewModel.cs:197 | ServiceManager.BucketMovementService |
| 5 | Budgeted transaction | Budgeted transaction service | assignments of the bucket | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBudgetedTransactionService.cs:61 | _budgetedTransactionRepository |
| 6 | Bucket movement | Bucket movement service | movements of the bucket | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketMovementService.cs:34 | _bucketMovementRepository |
| 7 | Bucket page | Bucket Details dialog | details of the bucket | trasferisce | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:161 | ShowAsync<BucketDetailsDialog> |

### Bucket group creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bucket page, Manage Bucket Group dialog, Bucket view models, Bucket group service, Bucket group |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bucket page | Manage Bucket Groups |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bucket group | group created at the first or last position |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bucket page | click on Manage Bucket Groups | attiva | OpenBudgeteer.Blazor/Pages/Bucket.razor:70 | ShowBucketGroupDialog |
| 2 | Bucket page | Manage Bucket Group dialog | groups | attiva | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:62 | ShowAsync<BucketGroupDialog> |
| 3 | User | Manage Bucket Group dialog | click on a create button | attiva | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:24 | CreateNewBucketGroup() |
| 4 | Manage Bucket Group dialog | Bucket view models | new group | chiama | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:129 | bucketGroup.CreateGroup() |
| 5 | Bucket view models | Bucket group service | new group | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketGroupViewModel.cs:243 | BucketGroupService.Create |
| 6 | Bucket group service | Bucket group | new group and moved positions | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs:72 | _bucketGroupRepository.Create(entity) |

### Bucket group rename

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Manage Bucket Group dialog, Bucket view models, Bucket group service, Bucket group |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Manage Bucket Group dialog | cell of the table changed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bucket group | name stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Manage Bucket Group dialog | new name | attiva | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:35 | BucketGroup_ItemChanged |
| 2 | Manage Bucket Group dialog | Bucket view models | changed group | chiama | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:167 | item.SaveModification() |
| 3 | Bucket view models | Bucket group service | changed group | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketGroupViewModel.cs:266 | BucketGroupService.Update |
| 4 | Bucket group service | Bucket group | changed group | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs:86 | base.Update(entity) |

### Bucket group reordering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Manage Bucket Group dialog, Bucket view models, Bucket group service, Bucket group |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Manage Bucket Group dialog | up or down icon of a group |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bucket group | positions stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Manage Bucket Group dialog | click on the up or down icon | attiva | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:53 | MoveGroup(-1) |
| 2 | Manage Bucket Group dialog | Bucket view models | steps to move | chiama | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:56 | MoveGroup(1) |
| 3 | Bucket view models | Bucket group service | group and steps | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketGroupViewModel.cs:321 | BucketGroupService.Move |
| 4 | Bucket group service | Bucket group | new positions | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs:134 | _bucketGroupRepository.Update(group) |

### Bucket group deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Manage Bucket Group dialog, Message dialogs, Bucket view models, Bucket group service, Bucket group |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Manage Bucket Group dialog | delete icon of a group |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bucket group | empty group deleted and positions moved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Manage Bucket Group dialog | click on the delete icon | attiva | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:59 | DeleteBucketGroup(context.Item!) |
| 2 | Manage Bucket Group dialog | Message dialogs | question | attiva | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:139 | ShowAsync<DeleteConfirmationDialog> |
| 3 | Message dialogs | Manage Bucket Group dialog | confirmation | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor:43 | ConfirmYes |
| 4 | Manage Bucket Group dialog | Bucket view models | group to delete | chiama | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:143 | bucketGroup.DeleteGroup() |
| 5 | Bucket view models | Bucket group service | group identifier | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketGroupViewModel.cs:292 | BucketGroupService.Delete |
| 6 | Bucket group service | Bucket group | removal of the group and new positions | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs:96 | _bucketGroupRepository.Delete(id) |

### Validation of an import file

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Import page, Import view models, Account service, Account, Import profile service, Import profile, Bank transaction service, Bank transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Import page | Open File, Load Header and Validate Data |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Import page | valid records, records with errors and potential duplicates |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Import page | CSV file | attiva | OpenBudgeteer.Blazor/Pages/Import.razor:30 | FilesChanged="UploadFile" |
| 2 | Import page | Import view models | content of the file | trasferisce | OpenBudgeteer.Blazor/Pages/Import.razor.cs:133 | HandleOpenFileAsync(file.OpenReadStream()) |
| 3 | Import view models | Import profile service | request of the profiles | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/ImportPageViewModel.cs:560 | ImportProfileService.GetAll |
| 4 | Import profile | Import profile service | profiles | legge | OpenBudgeteer.Core.Data.Repository/ImportProfileRepository.cs:18 | DatabaseContext.ImportProfile |
| 5 | Import view models | Account service | request of the active accounts | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/ImportPageViewModel.cs:187 | AccountService.GetActiveAccounts |
| 6 | Account | Account service | active accounts | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericAccountService.cs:41 | _accountRepository |
| 7 | Import page | Import view models | order to validate | chiama | OpenBudgeteer.Blazor/Pages/Import.razor.cs:267 | _dataContext.ValidateDataAsync() |
| 8 | Import view models | Bank transaction service | account in which duplicates are looked for | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/ImportPageViewModel.cs:471 | ServiceManager.BankTransactionService |
| 9 | Bank transaction | Bank transaction service | transactions of the account | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs:49 | _bankTransactionRepository |
| 10 | Import view models | Import page | parsed records, errors and duplicates | trasferisce | OpenBudgeteer.Blazor/Pages/Import.razor.cs:268 | _dataContext.ParsedRecords |

### Import of transactions

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Import page, Import view models, Bank transaction service, Bank transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Import page | Import Data, with or without the duplicates |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bank transaction | validated records created, without a bucket |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Import page | click on Import Data | attiva | OpenBudgeteer.Blazor/Pages/Import.razor:355 | ImportDataAsync(true) |
| 2 | Import page | Import view models | order to import | chiama | OpenBudgeteer.Blazor/Pages/Import.razor.cs:281 | _dataContext.ImportDataAsync(withoutDuplicates) |
| 3 | Import view models | Bank transaction service | new transactions of the account | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/ImportPageViewModel.cs:537 | ImportTransactions(newRecords) |
| 4 | Bank transaction service | Bank transaction | new transactions | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs:65 | _bankTransactionRepository.CreateRange |

### Import profile creation and edit

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Import page, Import view models, Import profile service, Import profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Import page | Create Profile or Save Profile |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Import profile | profile created or changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Import page | click on Create Profile or Save Profile | attiva | OpenBudgeteer.Blazor/Pages/Import.razor:66 | CreateProfile |
| 2 | Import page | Import view models | profile to save | chiama | OpenBudgeteer.Blazor/Pages/Import.razor.cs:183 | _dataContext.CreateProfile() |
| 3 | Import view models | Import profile service | profile to save | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/ImportProfileViewModel.cs:386 | ImportProfileService.Create |
| 4 | Import profile service | Import profile | new or changed profile | scrive | OpenBudgeteer.Core.Data.Repository/ImportProfileRepository.cs:34 | ImportProfile.Add(entity) |

### Import profile deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Import page, Message dialogs, Import view models, Import profile service, Import profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Import page | Delete Profile |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Import profile | profile deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Import page | click on Delete Profile | attiva | OpenBudgeteer.Blazor/Pages/Import.razor:81 | DeleteProfile |
| 2 | Import page | Message dialogs | question | attiva | OpenBudgeteer.Blazor/Pages/Import.razor.cs:228 | ShowAsync<DeleteConfirmationDialog> |
| 3 | Message dialogs | Import page | confirmation | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor:43 | ConfirmYes |
| 4 | Import page | Import view models | order to delete the selected profile | chiama | OpenBudgeteer.Blazor/Pages/Import.razor.cs:232 | _dataContext.DeleteProfile() |
| 5 | Import view models | Import profile service | profile identifier | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/ImportProfileViewModel.cs:435 | ImportProfileService.Delete |
| 6 | Import profile service | Import profile | removal of the profile | scrive | OpenBudgeteer.Core.Data.Repository/ImportProfileRepository.cs:61 | ImportProfile.Remove(entity) |

### Rule listing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Main layout, Rules page, Rule view models, Bucket service, Rule service, Bucket, Bucket rule set, Mapping rule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main layout | Rules in the navigation menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Rules page | rules with their conditions and target buckets |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main layout | choice of Rules | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:20 | Href="rules" |
| 2 | Main layout | Rules page | opening of the page | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:20 | Href="rules" |
| 3 | Rules page | Rule view models | request of the rules | chiama | OpenBudgeteer.Blazor/Pages/Rules.razor.cs:31 | _dataContext.LoadDataAsync() |
| 4 | Rule view models | Bucket service | request of the active buckets | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/RulesPageViewModel.cs:48 | BucketService.GetActiveBuckets |
| 5 | Rule view models | Rule service | request of the rules | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/RulesPageViewModel.cs:49 | BucketRuleSetService.GetAll |
| 6 | Bucket | Bucket service | active buckets | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:71 | AllWithVersions |
| 7 | Bucket rule set | Rule service | rules by priority | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs:29 | _bucketRuleSetRepository |
| 8 | Mapping rule | Rule service | conditions of the rules | legge | OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs:23 | Include(i => i.MappingRules) |
| 9 | Rule view models | Rules page | rules | trasferisce | OpenBudgeteer.Blazor/Pages/Rules.razor.cs:58 | _dataContext.RuleSets |

### Rule creation and edit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Rules page, Edit Rule dialog, Select Bucket dialog, Rule view models, Rule service, Mapping rule, Bucket rule set |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Rules page | Create Rule or the edit icon of a rule |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bucket rule set | rule created or changed |
| state change | Mapping rule | conditions created, changed or removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Rules page | click on Create Rule or on the edit icon | attiva | OpenBudgeteer.Blazor/Pages/Rules.razor:16 | ShowEditRuleSetDialog(null) |
| 2 | Rules page | Edit Rule dialog | rule to fill in | attiva | OpenBudgeteer.Blazor/Pages/Rules.razor.cs:107 | ShowAsync<EditRuleSetDialog> |
| 3 | Edit Rule dialog | Select Bucket dialog | buckets to choose from | attiva | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor:145 | ShowAsync<BucketSelectDialog> |
| 4 | Select Bucket dialog | Edit Rule dialog | chosen bucket | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/BucketSelectDialog.razor:148 | DialogResult.Ok(bucket) |
| 5 | Edit Rule dialog | Rules page | confirmation | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor:128 | MudDialog.Close |
| 6 | Rules page | Rule view models | rule to save | chiama | OpenBudgeteer.Blazor/Pages/Rules.razor.cs:112 | SaveRuleSetItem(dialogDataContext) |
| 7 | Rule view models | Rule service | rule with its conditions | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/RuleSetViewModel.cs:296 | BucketRuleSetService.Create |
| 8 | Rule service | Mapping rule | conditions carried by the rule and removal of the dropped ones | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs:58 | _mappingRuleRepository.DeleteRange(deletedIds) |
| 9 | Rule service | Bucket rule set | new or changed rule | scrive | OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs:36 | BucketRuleSet.Add(entity) |

### Rule deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Rules page, Message dialogs, Rule view models, Rule service, Mapping rule, Bucket rule set |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Rules page | delete of the selected rules |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bucket rule set | selected rules deleted |
| state change | Mapping rule | their conditions deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Rules page | click on the delete button | attiva | OpenBudgeteer.Blazor/Pages/Rules.razor:24 | DeleteSelectedRuleSets |
| 2 | Rules page | Message dialogs | question | attiva | OpenBudgeteer.Blazor/Pages/Rules.razor.cs:80 | ShowAsync<DeleteConfirmationDialog> |
| 3 | Message dialogs | Rules page | confirmation | trasferisce | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor:43 | ConfirmYes |
| 4 | Rules page | Rule view models | selected rules | chiama | OpenBudgeteer.Blazor/Pages/Rules.razor.cs:85 | DeleteRuleSet() |
| 5 | Rule view models | Rule service | rule identifier | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/RuleSetViewModel.cs:336 | BucketRuleSetService.Delete |
| 6 | Rule service | Mapping rule | removal of the conditions | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs:72 | _mappingRuleRepository.DeleteRange |
| 7 | Rule service | Bucket rule set | removal of the rule | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs:79 | _bucketRuleSetRepository.Delete(id) |

### Budget reports

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Main layout, Report page, Report view models, App settings service, Bucket view models, Budgeted transaction service, Bank transaction service, Bucket service, Budgeted transaction, Bank transaction, Bucket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main layout | Report in the navigation menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Report page | charts of balances, income, expenses and buckets |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main layout | choice of Report | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:17 | Href="report" |
| 2 | Main layout | Report page | opening of the page | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:17 | Href="report" |
| 3 | Report page | Report view models | request of the series | chiama | OpenBudgeteer.Blazor/Pages/Report.razor.cs:135 | _dataContext.LoadDataAsync() |
| 4 | App settings service | Report view models | number of months and years | legge | OpenBudgeteer.Blazor/ViewModels/ApexReportViewModel.cs:46 | CurrentSettings.ReportCounts |
| 5 | Report view models | Budgeted transaction service | period of the series | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/ReportPageViewModel.cs:62 | ServiceManager.BudgetedTransactionService |
| 6 | Report view models | Bank transaction service | period of the bank balances | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/ReportPageViewModel.cs:175 | ServiceManager.BankTransactionService |
| 7 | Report view models | Bucket service | request of the buckets | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/ReportPageViewModel.cs:201 | ServiceManager.BucketService |
| 8 | Report view models | Bucket view models | month of the bucket statistics | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/ReportPageViewModel.cs:267 | LoadDataForReportingAsync |
| 9 | Bucket view models | Bucket service | bucket and month of which the figures are wanted | chiama | OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketViewModel.cs:501 | BucketService.GetFigures |
| 10 | Budgeted transaction | Budgeted transaction service | bucket assignments of the period | legge | OpenBudgeteer.Core.Data.Repository/BudgetedTransactionRepository.cs:18 | DatabaseContext.BudgetedTransaction |
| 11 | Bank transaction | Bank transaction service | transactions of the period | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs:30 | _bankTransactionRepository |
| 12 | Bucket | Bucket service | buckets | legge | OpenBudgeteer.Core.Data.Repository/BucketRepository.cs:17 | DatabaseContext.Bucket |
| 13 | Report view models | Report page | series of the charts | trasferisce | OpenBudgeteer.Blazor/Pages/Report.razor:31 | _dataContext.MonthBalances |

### Data consistency check

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | User, Main layout, Data Consistency page, Data consistency view model, Budgeted transaction service, Bucket service, Bucket movement service, Bank transaction service, Budgeted transaction, Bucket, Bucket movement, Bank transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main layout | Data Consistency in the navigation menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Data Consistency page | outcome of every check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main layout | choice of Data Consistency | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:23 | Href="dataconsistency" |
| 2 | Main layout | Data Consistency page | opening of the page | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:23 | Href="dataconsistency" |
| 3 | Data Consistency page | Data consistency view model | order to run the checks | chiama | OpenBudgeteer.Blazor/Pages/DataConsistency.razor.cs:35 | _dataContext.RunAllChecksAsync() |
| 4 | Data consistency view model | Budgeted transaction service | request of the transfers and assignments | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/DataConsistencyPageViewModel.cs:61 | ServiceManager.BudgetedTransactionService |
| 5 | Data consistency view model | Bucket service | request of the buckets | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/DataConsistencyPageViewModel.cs:82 | ServiceManager.BucketService |
| 6 | Data consistency view model | Bucket movement service | bucket of which the movements are wanted | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/DataConsistencyPageViewModel.cs:89 | BucketMovementService.GetAllFromBucket |
| 7 | Data consistency view model | Bank transaction service | request of the transactions | chiama | OpenBudgeteer.Core/ViewModels/PageViewModels/DataConsistencyPageViewModel.cs:141 | ServiceManager.BankTransactionService |
| 8 | Budgeted transaction | Budgeted transaction service | bucket assignments | legge | OpenBudgeteer.Core.Data.Repository/BudgetedTransactionRepository.cs:18 | DatabaseContext.BudgetedTransaction |
| 9 | Bucket | Bucket service | buckets | legge | OpenBudgeteer.Core.Data.Repository/BucketRepository.cs:17 | DatabaseContext.Bucket |
| 10 | Bucket movement | Bucket movement service | movements of the bucket | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketMovementService.cs:34 | _bucketMovementRepository |
| 11 | Bank transaction | Bank transaction service | transactions | legge | OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs:18 | DatabaseContext.BankTransaction |
| 12 | Data consistency view model | Data Consistency page | results of the checks | trasferisce | OpenBudgeteer.Blazor/Pages/DataConsistency.razor:5 | _dataContext.DataConsistencyChecks |

### Theme change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | User, Settings page, Settings view model, Theme service, Theme setting, Main layout |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings page | Apply Changes of the Theme tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Theme setting | dark mode and changed colours stored |
| value shown | Main layout | new theme |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings page | click on Apply Changes | attiva | OpenBudgeteer.Blazor/Pages/Settings.razor:18 | ApplyThemeAsync |
| 2 | Settings page | Settings view model | chosen theme | chiama | OpenBudgeteer.Blazor/Pages/Settings.razor.cs:48 | _dataContext.ApplyThemeAsync() |
| 3 | Settings view model | Theme service | chosen theme | chiama | OpenBudgeteer.Blazor/ViewModels/SettingsPageViewModel.cs:173 | _mudThemeService.ApplyThemeAsync |
| 4 | Theme service | Theme setting | dark mode and changed colours | scrive | OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs:148 | SetStringValueAsync(IS_DARK_MODE |
| 5 | Theme service | Main layout | change of the theme | attiva | OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs:154 | ThemeChanged?.Invoke |

### Reset of the theme

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | User, Settings page, Settings view model, Theme service, Theme setting, Main layout |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings page | Restore Default of the Theme tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Theme setting | stored colours deleted |
| value shown | Main layout | default theme |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings page | click on Restore Default | attiva | OpenBudgeteer.Blazor/Pages/Settings.razor:30 | RestoreDefaultThemeAsync |
| 2 | Settings page | Settings view model | order to restore | chiama | OpenBudgeteer.Blazor/Pages/Settings.razor.cs:60 | _dataContext.RestoreDefaultThemeAsync() |
| 3 | Settings view model | Theme service | order to delete the colours | chiama | OpenBudgeteer.Blazor/ViewModels/SettingsPageViewModel.cs:189 | _mudThemeService.ResetThemeAsync() |
| 4 | Theme service | Theme setting | removal of the palettes | scrive | OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs:196 | DeleteKeyAsync(PALETTE_LIGHT) |
| 5 | Theme service | Main layout | change of the theme | attiva | OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs:154 | ThemeChanged?.Invoke |

### Settings change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | User, Settings page, Settings view model, App settings service, App setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings page | Apply Changes of the Misc tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App setting | counts stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings page | click on Apply Changes | attiva | OpenBudgeteer.Blazor/Pages/Settings.razor:194 | ApplySettingsAsync |
| 2 | Settings page | Settings view model | chosen counts | chiama | OpenBudgeteer.Blazor/Pages/Settings.razor.cs:66 | _dataContext.ApplySettingsAsync() |
| 3 | Settings view model | App settings service | chosen counts | chiama | OpenBudgeteer.Blazor/ViewModels/SettingsPageViewModel.cs:200 | _settingService.ApplySettingsAsync |
| 4 | App settings service | App setting | counts | scrive | OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs:93 | SetStringValueAsync(HOME_PAGE_TOP_COUNT |

### Settings display

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | User, Main layout, Settings page, Settings view model, Theme service, App settings service, Theme setting, App setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main layout | Settings in the navigation menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Settings page | stored theme and counts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main layout | choice of Settings | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:26 | Href="settings" |
| 2 | Main layout | Settings page | opening of the page | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:26 | Href="settings" |
| 3 | Settings page | Settings view model | request of the settings | chiama | OpenBudgeteer.Blazor/Pages/Settings.razor.cs:54 | _dataContext.LoadDataAsync() |
| 4 | Settings view model | Theme service | request of the theme | chiama | OpenBudgeteer.Blazor/ViewModels/SettingsPageViewModel.cs:144 | _mudThemeService.GetThemeAsync() |
| 5 | Settings view model | App settings service | request of the counts | chiama | OpenBudgeteer.Blazor/ViewModels/SettingsPageViewModel.cs:150 | _settingService.GetSettingsAsync() |
| 6 | Theme setting | Theme service | dark mode and colours | legge | OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs:54 | GetHashEntriesAsync(redisKey) |
| 7 | App setting | App settings service | counts | legge | OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs:72 | GetStringValueAsync(key) |
| 8 | Settings view model | Settings page | theme and counts | trasferisce | OpenBudgeteer.Blazor/Pages/Settings.razor:36 | @bind-Value |

### Database details display

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | User, Main layout, Info page, Database connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main layout | Info in the navigation menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Info page | provider, server, database and user name of the connection |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main layout | choice of Info | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:29 | Href="info" |
| 2 | Main layout | Info page | opening of the page | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:29 | Href="info" |
| 3 | Database connection | Info page | details of the connection | legge | OpenBudgeteer.Blazor/Pages/Info.razor.cs:12 | DatabaseConnector |
| 4 | Database connection | Info page | provider, server, database and user name | trasferisce | OpenBudgeteer.Blazor/Pages/Info.razor:21 | @DatabaseConnector.Provider |

### Redirect to the login page

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Main layout, Authentication, Login page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main layout | a page opened without a session, with authentication on |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Login page | sign-in form with the address to go back to |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main layout | page to open | attiva | OpenBudgeteer.Blazor/Shared/NavMenu.razor:2 | Href="/" |
| 2 | Main layout | Authentication | question whether authentication is on | chiama | OpenBudgeteer.Blazor/Routes.razor:3 | AuthService.IsAuthenticationEnabled() |
| 3 | Main layout | Login page | address to go back to | attiva | OpenBudgeteer.Blazor/Shared/RedirectToLogin.razor:8 | /login?returnUrl= |
| 4 | Authentication | Login page | redirect of a request without a valid cookie | attiva | OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs:38 | options.LoginPath |

### Sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Login page, Authentication, Password hash, Session, Authentication cookie, Home page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login page | Sign In |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | session stored with an expiry |
| state change | Authentication cookie | cookie set |
| value shown | Home page | the page asked for, the home page by default |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Login page | user name and password | attiva | OpenBudgeteer.Blazor/Pages/Login.razor:58 | ButtonType.Submit |
| 2 | Login page | Authentication | user name, password and return address | chiama | OpenBudgeteer.Blazor/Pages/Login.razor:12 | action="/auth/login" |
| 3 | Password hash | Authentication | hash of the configured password | legge | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:174 | GetStringValueAsync(PASSWORD_HASH_KEY) |
| 4 | Authentication | Session | new session | scrive | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:79 | SetStringValueWithExpirationAsync |
| 5 | Authentication | Authentication cookie | user name and session identifier | scrive | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:63 | SignInAsync |
| 6 | Authentication | Home page | redirect to the return address | trasferisce | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:69 | Results.Redirect(returnUrl) |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Main layout, Authentication, Session, Authentication cookie, Login page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main layout | Logout |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | session deleted |
| state change | Authentication cookie | cookie removed |
| value shown | Login page | sign-in form |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main layout | click on Logout | attiva | OpenBudgeteer.Blazor/Shared/MainLayout.razor:74 | ButtonType.Submit |
| 2 | Main layout | Authentication | sign-out request | chiama | OpenBudgeteer.Blazor/Shared/MainLayout.razor:71 | action="/auth/logout" |
| 3 | Authentication | Session | removal of the session | scrive | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:128 | DeleteKeyAsync(sessionKey) |
| 4 | Authentication | Authentication cookie | removal of the cookie | scrive | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:84 | SignOutAsync |
| 5 | Authentication | Login page | redirect | trasferisce | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:87 | Results.Redirect("/login") |

### Session check of a request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Browser, Authentication cookie, Authentication, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | any request with the cookie |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | expiry extended when the cookie is renewed |
| state change | Authentication cookie | cookie removed when the session is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Authentication | cookie with the session identifier | trasferisce | OpenBudgeteer.Blazor/Common/Services/SessionValidatingCookieEvents.cs:22 | SESSION_ID_CLAIM |
| 2 | Session | Authentication | session of the identifier | legge | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:92 | GetStringValueAsync |
| 3 | Authentication | Session | new expiry | scrive | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:115 | KeyExpireAsync |
| 4 | Authentication | Authentication cookie | removal of the cookie of a revoked session | scrive | OpenBudgeteer.Blazor/Common/Services/SessionValidatingCookieEvents.cs:26 | SignOutAsync |

### Session revalidation of open pages

| field | value |
| --- | --- |
| area | accesso e identità |
| types | operativo |
| nodes | Authentication, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Authentication | every minute for each open page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Authentication | user of the page signed out when the session is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Session | Authentication | session of the open page | legge | OpenBudgeteer.Blazor/Common/Services/SessionRevalidatingAuthenticationStateProvider.cs:31 | ValidateSessionAsync(sessionId) |

### Session identifier in cookie and Redis

| field | value |
| --- | --- |
| area | accesso e identità |
| types | dati |
| nodes | Authentication cookie, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Authentication cookie | sign-in |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | key with the same identifier |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Authentication cookie | Session | session identifier | stessa informazione | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:52 | SESSION_ID_CLAIM, sessionId |

### Database preparation at start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Environment file, Web app, Database connection, Database migrator, MySQL and MariaDB migrations, PostgreSQL migrations, Budget database, Bucket group, Bucket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web app | start of the web app |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Budget database | database and user created when the root password is given, schema migrated |
| state change | Bucket | system buckets Income and Transfer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Environment file | Web app | configuration | legge | OpenBudgeteer.Blazor/Program.cs:24 | AddDotNetEnv(".env" |
| 2 | Web app | Database connection | configuration of the database | chiama | OpenBudgeteer.Blazor/Program.cs:42 | AddDatabase(configuration) |
| 3 | Web app | Database migrator | start | attiva | OpenBudgeteer.Blazor/Program.cs:43 | AddHostedService<DatabaseMigratorService> |
| 4 | Database migrator | Database connection | request of a context | chiama | OpenBudgeteer.Blazor/Common/Services/DatabaseMigratorService.cs:26 | CreateDbContextAsync |
| 5 | Database connection | Budget database | check of the connection, creation of database and user | scrive | OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:67 | initializer.InitializeDatabase |
| 6 | Database connection | MySQL and MariaDB migrations | name of the migrations assembly | usa | OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:64 | MigrationsAssembly |
| 7 | Database connection | PostgreSQL migrations | name of the migrations assembly | usa | OpenBudgeteer.Core.Data/Connection/PostgresConnector.cs:63 | MigrationsAssembly |
| 8 | Database migrator | Budget database | pending migrations | scrive | OpenBudgeteer.Blazor/Common/Services/DatabaseMigratorService.cs:27 | MigrateAsync |
| 9 | PostgreSQL migrations | Bucket group | system group | scrive | OpenBudgeteer.Core.Data.Postgres.Migrations/20230509110446_InitialData.cs:16 | "System", 0 |
| 10 | PostgreSQL migrations | Bucket | system buckets | scrive | OpenBudgeteer.Core.Data.Postgres.Migrations/20230509110446_InitialData.cs:20 | "Income" |
| 11 | MySQL and MariaDB migrations | Bucket group | system group | scrive | OpenBudgeteer.Core.Data.MySql.Migrations/20230211161733_GuidKeys.cs:212 | "System", 0 |
| 12 | MySQL and MariaDB migrations | Bucket | system buckets | scrive | OpenBudgeteer.Core.Data.MySql.Migrations/20200622121904_DefaultIncomeTransferBucket.cs:12 | "Income" |

### Database connection of the API at start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web API, Database connection, Budget database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web API | start of the web API |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Budget database | database and user created when the root password is given, no migration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web API | Database connection | configuration of the database | chiama | OpenBudgeteer.API/Program.cs:22 | AddDatabase(builder.Configuration) |
| 2 | Database connection | Budget database | check of the connection, creation of database and user | scrive | OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:67 | initializer.InitializeDatabase |

### Demo data load

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Database migrator, Demo data generator, Account, Bucket group, Bucket, Bucket version, Bank transaction, Bucket movement, Budgeted transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Database migrator | start with APPSETTINGS_DEMO_DATA on and an empty database |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Account | sample accounts |
| state change | Bucket group | sample groups |
| state change | Bucket | sample buckets |
| state change | Bucket version | sample versions |
| state change | Bank transaction | sample transactions |
| state change | Bucket movement | sample movements |
| state change | Budgeted transaction | sample assignments |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database migrator | Demo data generator | order to generate | chiama | OpenBudgeteer.Blazor/Common/Services/DatabaseMigratorService.cs:30 | GenerateDemoData() |
| 2 | Demo data generator | Account | sample accounts | scrive | OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs:37 | dbContext.Account.AddRange |
| 3 | Demo data generator | Bucket group | sample groups | scrive | OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs:53 | dbContext.BucketGroup.AddRange |
| 4 | Demo data generator | Bucket | sample buckets | scrive | OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs:113 | dbContext.Bucket.AddRange |
| 5 | Demo data generator | Bucket version | sample versions | scrive | OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs:187 | dbContext.BucketVersion.AddRange |
| 6 | Demo data generator | Bank transaction | sample transactions | scrive | OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs:275 | dbContext.BankTransaction.AddRange |
| 7 | Demo data generator | Bucket movement | sample movements | scrive | OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs:355 | dbContext.BucketMovement.AddRange |
| 8 | Demo data generator | Budgeted transaction | sample assignments | scrive | OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs:440 | dbContext.BudgetedTransaction.AddRange |

### Settings load at start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web app, Settings and session store, App initializer, App settings service, Theme service, App setting, Theme setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web app | start of the web app |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App settings service | current counts in memory |
| state change | Theme service | current theme in memory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Settings and session store | check that Redis answers and connection | chiama | OpenBudgeteer.Blazor/Program.cs:44 | AddRedis(configuration) |
| 2 | Web app | App initializer | start | attiva | OpenBudgeteer.Blazor/Program.cs:53 | AddHostedService<AppInitializerHostedService> |
| 3 | App initializer | App settings service | order to load | chiama | OpenBudgeteer.Blazor/Common/Services/AppInitializerHostedService.cs:25 | _appSettingService.InitializeAsync() |
| 4 | App initializer | Theme service | order to load | chiama | OpenBudgeteer.Blazor/Common/Services/AppInitializerHostedService.cs:26 | _mudThemeService.InitializeAsync() |
| 5 | App setting | App settings service | counts | legge | OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs:72 | GetStringValueAsync(key) |
| 6 | Theme setting | Theme service | dark mode and colours | legge | OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs:37 | GetStringValueAsync(IS_DARK_MODE) |

### Password change at start

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Web app, App initializer, Authentication, Password hash, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web app | start with authentication on |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Password hash | hash of the configured password stored when missing or different |
| state change | Session | every session revoked when the password is different |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | App initializer | start | attiva | OpenBudgeteer.Blazor/Program.cs:53 | AddHostedService<AppInitializerHostedService> |
| 2 | App initializer | Authentication | order to check the password | chiama | OpenBudgeteer.Blazor/Common/Services/AppInitializerHostedService.cs:27 | _authService.InitializeAsync() |
| 3 | Password hash | Authentication | stored hash | legge | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:174 | GetStringValueAsync(PASSWORD_HASH_KEY) |
| 4 | Authentication | Session | removal of every session | scrive | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:142 | DeleteKeysByPatternAsync |
| 5 | Authentication | Password hash | new hash | scrive | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:187 | SetStringValueAsync(PASSWORD_HASH_KEY |

### Error page of a failed request

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web app, Error page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web app | a request that fails outside development |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Error page | error message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Error page | failed request | attiva | OpenBudgeteer.Blazor/Program.cs:61 | UseExceptionHandler("/Error") |

### Font load of the pages

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Main layout, Browser, Google Fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | opening of any page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Browser | text in the loaded fonts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main layout | Browser | addresses of the style sheets | trasferisce | OpenBudgeteer.Blazor/App.razor:12 | fonts.googleapis.com |
| 2 | Browser | Google Fonts | request of the fonts | chiama | OpenBudgeteer.Blazor/App.razor:13 | family=Roboto |

### Account access through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API user, Account API, Account service, Account, Bank transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Account API | the routes under /account |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Account | accounts read, created, changed, closed or deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Account API | request on accounts | chiama | OpenBudgeteer.API/Program.cs:36 | MapGroup("/account") |
| 2 | Account API | Account service | account or its identifier | chiama | OpenBudgeteer.API/Program.cs:45 | accountService.Create(entity) |
| 3 | Account | Account service | accounts | legge | OpenBudgeteer.Core.Data.Repository/AccountRepository.cs:17 | DatabaseContext.Account |
| 4 | Bank transaction | Account service | balance of the account before closing | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericAccountService.cs:54 | _bankTransactionRepository |
| 5 | Account service | Account | new, changed or removed account | scrive | OpenBudgeteer.Core.Data.Repository/AccountRepository.cs:43 | Account.Update(entity) |

### Transaction access through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API user, Transaction API, Bank transaction service, Bank transaction, Budgeted transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Transaction API | the routes under /transaction |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bank transaction | transactions read, created, changed or deleted |
| state change | Budgeted transaction | assignments replaced when the changed transaction carries some |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Transaction API | request on transactions | chiama | OpenBudgeteer.API/Program.cs:58 | MapGroup("/transaction") |
| 2 | Transaction API | Bank transaction service | transaction, its identifier or a period | chiama | OpenBudgeteer.API/Program.cs:71 | bankTransactionService.Create(entity) |
| 3 | Bank transaction | Bank transaction service | transactions | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs:30 | _bankTransactionRepository |
| 4 | Bank transaction service | Bank transaction | new, changed or removed transaction | scrive | OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs:35 | BankTransaction.Add(entity) |
| 5 | Bank transaction service | Budgeted transaction | removal of the old assignments | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs:82 | _budgetedTransactionRepository.DeleteRange |

### Recurring transaction access through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API user, Recurring transaction API, Recurring transaction service, Recurring transaction, Bank transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Recurring transaction API | the routes under /recurring |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Recurring transaction | recurring transactions read, created, changed or deleted |
| state change | Bank transaction | transactions due in a month created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Recurring transaction API | request on recurring transactions | chiama | OpenBudgeteer.API/Program.cs:89 | MapGroup("/recurring") |
| 2 | Recurring transaction API | Recurring transaction service | recurring transaction, its identifier or a month | chiama | OpenBudgeteer.API/Program.cs:101 | recurringTransactionService.Create(entity) |
| 3 | Recurring transaction | Recurring transaction service | recurring transactions | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericRecurringBankTransactionService.cs:30 | _recurringBankTransactionRepository |
| 4 | Recurring transaction service | Recurring transaction | new, changed or removed recurring transaction | scrive | OpenBudgeteer.Core.Data.Repository/RecurringBankTransactionRepository.cs:34 | RecurringBankTransaction.Add(entity) |
| 5 | Recurring transaction service | Bank transaction | transactions due in the month | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericRecurringBankTransactionService.cs:90 | _bankTransactionRepository.CreateRange |

### Bucket access through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API user, Bucket API, Bucket service, Bucket, Bucket version, Bucket rule set |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Bucket API | the routes under /bucket |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bucket | buckets and figures read, buckets created, changed, closed or deleted |
| state change | Bucket version | versions created or overwritten |
| state change | Bucket rule set | rules of a deleted bucket deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Bucket API | request on buckets | chiama | OpenBudgeteer.API/Program.cs:117 | MapGroup("/bucket") |
| 2 | Bucket API | Bucket service | bucket, its identifier or a month | chiama | OpenBudgeteer.API/Program.cs:138 | bucketService.Create(entity) |
| 3 | Bucket | Bucket service | buckets with transactions and movements | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:107 | ByIdWithTransactions |
| 4 | Bucket service | Bucket | new, changed or removed bucket | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:220 | _bucketRepository.Create(entity) |
| 5 | Bucket service | Bucket version | version carried by the bucket | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:218 | BucketVersions.Add(entity.CurrentVersion) |
| 6 | Bucket service | Bucket rule set | removal of the rules of the bucket | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs:305 | _bucketRuleSetRepository.DeleteRange |

### Bucket group access through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API user, Bucket group API, Bucket group service, Bucket group |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Bucket group API | the routes under /group |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bucket group | groups read, created, changed, moved or deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Bucket group API | request on bucket groups | chiama | OpenBudgeteer.API/Program.cs:154 | MapGroup("/group") |
| 2 | Bucket group API | Bucket group service | group, its identifier or steps to move | chiama | OpenBudgeteer.API/Program.cs:168 | groupService.Move(id, positions) |
| 3 | Bucket group | Bucket group service | groups | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs:28 | _bucketGroupRepository |
| 4 | Bucket group service | Bucket group | new, changed, moved or removed group | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs:134 | _bucketGroupRepository.Update(group) |

### Rule access through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API user, Rules API, Rule service, Bucket rule set, Mapping rule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Rules API | the routes under /rules |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bucket rule set | rules read, created, changed or deleted |
| state change | Mapping rule | conditions read, created, changed or deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Rules API | request on rules | chiama | OpenBudgeteer.API/Program.cs:177 | MapGroup("/rules") |
| 2 | Rules API | Rule service | rule or its identifier | chiama | OpenBudgeteer.API/Program.cs:186 | ruleSetService.Create(entity) |
| 3 | Bucket rule set | Rule service | rules | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs:29 | _bucketRuleSetRepository |
| 4 | Rule service | Bucket rule set | new, changed or removed rule | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs:64 | _bucketRuleSetRepository.Update(entity) |
| 5 | Mapping rule | Rule service | conditions | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs:37 | _mappingRuleRepository |
| 6 | Rule service | Mapping rule | removal of the conditions | scrive | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs:72 | _mappingRuleRepository.DeleteRange |

### Bucket movement access through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API user, Bucket movement API, Bucket movement service, Bucket movement |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Bucket movement API | the routes under /movement |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bucket movement | movements read, created, changed or deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Bucket movement API | request on bucket movements | chiama | OpenBudgeteer.API/Program.cs:200 | MapGroup("/movement") |
| 2 | Bucket movement API | Bucket movement service | movement, its identifier or a period | chiama | OpenBudgeteer.API/Program.cs:211 | movementService.Create(entity) |
| 3 | Bucket movement | Bucket movement service | movements | legge | OpenBudgeteer.Core.Data.Services/Generic/GenericBucketMovementService.cs:19 | _bucketMovementRepository |
| 4 | Bucket movement service | Bucket movement | new, changed or removed movement | scrive | OpenBudgeteer.Core.Data.Repository/BucketMovementRepository.cs:33 | BucketMovement.Add(entity) |

### Import profile access through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API user, Import profile API, Import profile service, Import profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Import profile API | the routes under /import |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Import profile | profiles read, created, changed or deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Import profile API | request on import profiles | chiama | OpenBudgeteer.API/Program.cs:225 | MapGroup( "/import") |
| 2 | Import profile API | Import profile service | profile or its identifier | chiama | OpenBudgeteer.API/Program.cs:233 | importProfileService.Create(entity) |
| 3 | Import profile | Import profile service | profiles | legge | OpenBudgeteer.Core.Data.Repository/ImportProfileRepository.cs:18 | DatabaseContext.ImportProfile |
| 4 | Import profile service | Import profile | new, changed or removed profile | scrive | OpenBudgeteer.Core.Data.Repository/ImportProfileRepository.cs:34 | ImportProfile.Add(entity) |

### API reference display

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API user, OpenBudgeteer API reference |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OpenBudgeteer API reference | GET /api |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | OpenBudgeteer API reference | reference of the routes from the OpenAPI document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | OpenBudgeteer API reference | request of the reference | chiama | OpenBudgeteer.API/Program.cs:246 | MapScalarApiReference("/api" |

### Tests of a pull request

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, GitHub, GitHub Actions, Test workflow, Core tests, Authentication tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | pull request on main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Core tests | outcome of the core tests |
| value returned | Authentication tests | outcome of the authentication tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | GitHub | pull request | trasferisce | .github/workflows/test.yml:4 | pull_request |
| 2 | GitHub | GitHub Actions | event of the pull request | attiva | .github/workflows/test.yml:4 | pull_request |
| 3 | GitHub Actions | Test workflow | steps to run | attiva | .github/workflows/test.yml:16 | runs-on: ubuntu-latest |
| 4 | Test workflow | Core tests | test run | attiva | .github/workflows/test.yml:62 | dotnet test OpenBudgeteer.Core.Test |
| 5 | Test workflow | Authentication tests | test run | attiva | .github/workflows/test.yml:65 | dotnet test OpenBudgeteer.Blazor.Test |

### Pre-release of the images

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, GitHub, GitHub Actions, Pre-release workflow, Test workflow, App image, API image, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to main, or a manual start |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Hub | images with the tag pre-release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | GitHub | commits on main | trasferisce | .github/workflows/docker-image-pre-release.yml:5 | branches: [ main ] |
| 2 | GitHub | GitHub Actions | event of the push | attiva | .github/workflows/docker-image-pre-release.yml:4 | push: |
| 3 | GitHub Actions | Pre-release workflow | jobs to run | attiva | .github/workflows/docker-image-pre-release.yml:16 | jobs: |
| 4 | Pre-release workflow | Test workflow | test run before the images | attiva | .github/workflows/docker-image-pre-release.yml:19 | uses: ./.github/workflows/test.yml |
| 5 | Pre-release workflow | App image | build context | attiva | .github/workflows/docker-image-pre-release.yml:43 | docker/build-push-action |
| 6 | Pre-release workflow | API image | build context | attiva | .github/workflows/docker-image-pre-release.yml:77 | file: API.Dockerfile |
| 7 | App image | Docker Hub | image axelander/openbudgeteer:pre-release | trasferisce | .github/workflows/docker-image-pre-release.yml:47 | axelander/openbudgeteer:pre-release |
| 8 | API image | Docker Hub | image axelander/openbudgeteer-api:pre-release | trasferisce | .github/workflows/docker-image-pre-release.yml:76 | axelander/openbudgeteer-api:pre-release |

### Release of the images

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, GitHub, GitHub Actions, Release workflow, Test workflow, App image, API image, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push of a version tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Hub | image of the app with the version, and latest for the highest version; image of the API as latest only for the highest version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | GitHub | version tag | trasferisce | .github/workflows/docker-image-release.yml:5 | tags: |
| 2 | GitHub | GitHub Actions | event of the tag | attiva | .github/workflows/docker-image-release.yml:4 | push: |
| 3 | GitHub Actions | Release workflow | jobs to run | attiva | .github/workflows/docker-image-release.yml:17 | jobs: |
| 4 | Release workflow | Test workflow | test run after the check of the version | attiva | .github/workflows/docker-image-release.yml:56 | uses: ./.github/workflows/test.yml |
| 5 | Release workflow | App image | build context | attiva | .github/workflows/docker-image-release.yml:80 | docker/build-push-action |
| 6 | Release workflow | API image | build context | attiva | .github/workflows/docker-image-release.yml:116 | file: API.Dockerfile |
| 7 | App image | Docker Hub | image axelander/openbudgeteer with its tags | trasferisce | .github/workflows/docker-image-release.yml:85 | axelander/openbudgeteer: |
| 8 | API image | Docker Hub | image axelander/openbudgeteer-api:latest | trasferisce | .github/workflows/docker-image-release.yml:115 | axelander/openbudgeteer-api:latest |

### Publication of the GitHub release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, Release workflow, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | push of a version tag, after the app image is published |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | release with the notes of the changelog |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Release workflow | job to run | attiva | .github/workflows/docker-image-release.yml:119 | github-release: |
| 2 | Release workflow | GitHub | version and release notes | scrive | .github/workflows/docker-image-release.yml:143 | gh release create |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| dotnet-project | OpenBudgeteer.API | OpenBudgeteer.API/OpenBudgeteer.API.csproj |
| dotnet-project | OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/OpenBudgeteer.Blazor.csproj |
| dotnet-project | OpenBudgeteer.Blazor.Test | OpenBudgeteer.Blazor.Test/OpenBudgeteer.Blazor.Test.csproj |
| dotnet-project | OpenBudgeteer.Core | OpenBudgeteer.Core/OpenBudgeteer.Core.csproj |
| dotnet-project | OpenBudgeteer.Core.Data | OpenBudgeteer.Core.Data/OpenBudgeteer.Core.Data.csproj |
| dotnet-project | OpenBudgeteer.Core.Data.Contracts | OpenBudgeteer.Core.Data.Contracts/OpenBudgeteer.Core.Data.Contracts.csproj |
| dotnet-project | OpenBudgeteer.Core.Data.Entities | OpenBudgeteer.Core.Data.Entities/OpenBudgeteer.Core.Data.Entities.csproj |
| dotnet-project | OpenBudgeteer.Core.Data.MySql.Migrations | OpenBudgeteer.Core.Data.MySql.Migrations/OpenBudgeteer.Core.Data.MySql.Migrations.csproj |
| dotnet-project | OpenBudgeteer.Core.Data.Postgres.Migrations | OpenBudgeteer.Core.Data.Postgres.Migrations/OpenBudgeteer.Core.Data.Postgres.Migrations.csproj |
| dotnet-project | OpenBudgeteer.Core.Data.Repository | OpenBudgeteer.Core.Data.Repository/OpenBudgeteer.Core.Data.Repository.csproj |
| dotnet-project | OpenBudgeteer.Core.Data.Services | OpenBudgeteer.Core.Data.Services/OpenBudgeteer.Core.Data.Services.csproj |
| dotnet-project | OpenBudgeteer.Core.Data.Sqlite.Migrations | OpenBudgeteer.Core.Data.Sqlite.Migrations/OpenBudgeteer.Core.Data.Sqlite.Migrations.csproj |
| dotnet-project | OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/OpenBudgeteer.Core.Test.csproj |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | solution | assembly | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OpenBudgeteer.Blazor | module | app | web | yes | OpenBudgeteer.Blazor | dotnet | OpenBudgeteer.Blazor/OpenBudgeteer.Blazor.csproj |  | OpenBudgeteer.sln | OpenBudgeteer | csharp, razor, css, javascript | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "OpenBudgeteer.Blazor/OpenBudgeteer.Blazor.csproj:4"}, {"tool": "csharp", "version": "13", "declared_in": "OpenBudgeteer.Blazor/OpenBudgeteer.Blazor.csproj:10"}, {"tool": "dotnet", "version": "10.0", "declared_in": "Dockerfile:8"}, {"tool": "dotnet", "version": "10.0.x", "declared_in": ".github/workflows/test.yml:12"}]` | aspnetcore, blazor, mudblazor, blazor-apexcharts, dotnetenv, entity-framework-core, redis, docker | The OpenBudgeteer web app: a Blazor Server budgeting application with MudBlazor pages for accounts, transactions, buckets and imports. |
| OpenBudgeteer.API | module | service |  | yes | OpenBudgeteer.API | dotnet | OpenBudgeteer.API/OpenBudgeteer.API.csproj |  | OpenBudgeteer.sln |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "OpenBudgeteer.API/OpenBudgeteer.API.csproj:4"}, {"tool": "csharp", "version": "13", "declared_in": "OpenBudgeteer.API/OpenBudgeteer.API.csproj:8"}, {"tool": "dotnet", "version": "10.0", "declared_in": "API.Dockerfile:8"}]` | aspnetcore, openapi, scalar, aspnet-api-versioning, entity-framework-core, docker | ASP.NET Core REST API of OpenBudgeteer over the same data, with an OpenAPI document and a Scalar reference page. |
| OpenBudgeteer.Core | module | library |  | no | OpenBudgeteer.Core | dotnet | OpenBudgeteer.Core/OpenBudgeteer.Core.csproj |  | OpenBudgeteer.sln |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "OpenBudgeteer.Core/OpenBudgeteer.Core.csproj:4"}, {"tool": "csharp", "version": "13", "declared_in": "OpenBudgeteer.Core/OpenBudgeteer.Core.csproj:6"}]` | entity-framework-core, mysql, mariadb, tinycsvparser | Core library of OpenBudgeteer: the page view models and the budgeting logic the web app uses. |
| OpenBudgeteer.Core.Data | module | library |  | no | OpenBudgeteer.Core.Data | dotnet | OpenBudgeteer.Core.Data/OpenBudgeteer.Core.Data.csproj |  | OpenBudgeteer.sln |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "OpenBudgeteer.Core.Data/OpenBudgeteer.Core.Data.csproj:4"}, {"tool": "csharp", "version": "13", "declared_in": "OpenBudgeteer.Core.Data/OpenBudgeteer.Core.Data.csproj:7"}]` | entity-framework-core, mysql, mariadb, postgresql | Database layer of OpenBudgeteer: connectors for MariaDB, MySQL and PostgreSQL and the initialisation and migration of the database. |
| OpenBudgeteer.Core.Data.Contracts | module | library |  | no | OpenBudgeteer.Core.Data.Contracts | dotnet | OpenBudgeteer.Core.Data.Contracts/OpenBudgeteer.Core.Data.Contracts.csproj |  | OpenBudgeteer.sln |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "OpenBudgeteer.Core.Data.Contracts/OpenBudgeteer.Core.Data.Contracts.csproj:4"}, {"tool": "csharp", "version": "13", "declared_in": "OpenBudgeteer.Core.Data.Contracts/OpenBudgeteer.Core.Data.Contracts.csproj:7"}]` |  | Interfaces of OpenBudgeteer's repositories and services. |
| OpenBudgeteer.Core.Data.Entities | module | library |  | no | OpenBudgeteer.Core.Data.Entities | dotnet | OpenBudgeteer.Core.Data.Entities/OpenBudgeteer.Core.Data.Entities.csproj |  | OpenBudgeteer.sln |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "OpenBudgeteer.Core.Data.Entities/OpenBudgeteer.Core.Data.Entities.csproj:4"}, {"tool": "csharp", "version": "13", "declared_in": "OpenBudgeteer.Core.Data.Entities/OpenBudgeteer.Core.Data.Entities.csproj:7"}]` | entity-framework-core | Entity Framework Core entities and database context of OpenBudgeteer. |
| OpenBudgeteer.Core.Data.Repository | module | library |  | no | OpenBudgeteer.Core.Data.Repository | dotnet | OpenBudgeteer.Core.Data.Repository/OpenBudgeteer.Core.Data.Repository.csproj |  | OpenBudgeteer.sln |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "OpenBudgeteer.Core.Data.Repository/OpenBudgeteer.Core.Data.Repository.csproj:4"}, {"tool": "csharp", "version": "13", "declared_in": "OpenBudgeteer.Core.Data.Repository/OpenBudgeteer.Core.Data.Repository.csproj:7"}]` | entity-framework-core | Entity Framework Core repositories of OpenBudgeteer's entities. |
| OpenBudgeteer.Core.Data.Services | module | library |  | no | OpenBudgeteer.Core.Data.Services | dotnet | OpenBudgeteer.Core.Data.Services/OpenBudgeteer.Core.Data.Services.csproj |  | OpenBudgeteer.sln |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "OpenBudgeteer.Core.Data.Services/OpenBudgeteer.Core.Data.Services.csproj:4"}, {"tool": "csharp", "version": "13", "declared_in": "OpenBudgeteer.Core.Data.Services/OpenBudgeteer.Core.Data.Services.csproj:7"}]` | entity-framework-core | Data services of OpenBudgeteer over its repositories: accounts, transactions, buckets and rules. |
| OpenBudgeteer.Core.Data.MySql.Migrations | module | library |  | no | OpenBudgeteer.Core.Data.MySql.Migrations | dotnet | OpenBudgeteer.Core.Data.MySql.Migrations/OpenBudgeteer.Core.Data.MySql.Migrations.csproj |  | OpenBudgeteer.sln |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "OpenBudgeteer.Core.Data.MySql.Migrations/OpenBudgeteer.Core.Data.MySql.Migrations.csproj:4"}, {"tool": "csharp", "version": "13", "declared_in": "OpenBudgeteer.Core.Data.MySql.Migrations/OpenBudgeteer.Core.Data.MySql.Migrations.csproj:8"}]` | entity-framework-core, mysql, mariadb | Entity Framework Core migrations for MariaDB and MySQL, applied when the app starts on those databases. |
| OpenBudgeteer.Core.Data.Postgres.Migrations | module | library |  | no | OpenBudgeteer.Core.Data.Postgres.Migrations | dotnet | OpenBudgeteer.Core.Data.Postgres.Migrations/OpenBudgeteer.Core.Data.Postgres.Migrations.csproj |  | OpenBudgeteer.sln |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "OpenBudgeteer.Core.Data.Postgres.Migrations/OpenBudgeteer.Core.Data.Postgres.Migrations.csproj:4"}, {"tool": "csharp", "version": "13", "declared_in": "OpenBudgeteer.Core.Data.Postgres.Migrations/OpenBudgeteer.Core.Data.Postgres.Migrations.csproj:8"}]` | entity-framework-core, postgresql | Entity Framework Core migrations for PostgreSQL, applied when the app starts on that database. |
| OpenBudgeteer.Core.Data.Sqlite.Migrations | module | library |  | no | OpenBudgeteer.Core.Data.Sqlite.Migrations | dotnet | OpenBudgeteer.Core.Data.Sqlite.Migrations/OpenBudgeteer.Core.Data.Sqlite.Migrations.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "net8.0", "declared_in": "OpenBudgeteer.Core.Data.Sqlite.Migrations/OpenBudgeteer.Core.Data.Sqlite.Migrations.csproj:4"}]` | entity-framework-core, sqlite | Entity Framework Core migrations for SQLite, a provider the app no longer offers. |
| OpenBudgeteer.Core.Test | support | test |  | no | OpenBudgeteer.Core.Test | dotnet | OpenBudgeteer.Core.Test/OpenBudgeteer.Core.Test.csproj |  | OpenBudgeteer.sln |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "OpenBudgeteer.Core.Test/OpenBudgeteer.Core.Test.csproj:9"}, {"tool": "csharp", "version": "13", "declared_in": "OpenBudgeteer.Core.Test/OpenBudgeteer.Core.Test.csproj:7"}, {"tool": "dotnet", "version": "10.0.x", "declared_in": ".github/workflows/test.yml:12"}]` | entity-framework-core, xunit, coverlet | xUnit tests of OpenBudgeteer's view models and repositories, on mocks and an in-memory database. |
| OpenBudgeteer.Blazor.Test | support | test |  | no | OpenBudgeteer.Blazor.Test | dotnet | OpenBudgeteer.Blazor.Test/OpenBudgeteer.Blazor.Test.csproj |  | OpenBudgeteer.sln |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "OpenBudgeteer.Blazor.Test/OpenBudgeteer.Blazor.Test.csproj:6"}, {"tool": "csharp", "version": "13", "declared_in": "OpenBudgeteer.Blazor.Test/OpenBudgeteer.Blazor.Test.csproj:5"}, {"tool": "dotnet", "version": "10.0.x", "declared_in": ".github/workflows/test.yml:12"}]` | aspnetcore, xunit, coverlet | xUnit tests of the web app's authentication endpoints on a test host. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| project-reference | OpenBudgeteer.Blazor | OpenBudgeteer.Core | OpenBudgeteer.Blazor/OpenBudgeteer.Blazor.csproj:25 | project reference |
| project-reference | OpenBudgeteer.Blazor | OpenBudgeteer.Core.Data.MySql.Migrations | OpenBudgeteer.Blazor/OpenBudgeteer.Blazor.csproj:26 | project reference |
| project-reference | OpenBudgeteer.Blazor | OpenBudgeteer.Core.Data.Postgres.Migrations | OpenBudgeteer.Blazor/OpenBudgeteer.Blazor.csproj:27 | project reference |
| project-reference | OpenBudgeteer.Blazor.Test | OpenBudgeteer.Blazor | OpenBudgeteer.Blazor.Test/OpenBudgeteer.Blazor.Test.csproj:29 | project reference |
| project-reference | OpenBudgeteer.API | OpenBudgeteer.Core.Data.Services | OpenBudgeteer.API/OpenBudgeteer.API.csproj:19 | project reference |
| project-reference | OpenBudgeteer.API | OpenBudgeteer.Core.Data | OpenBudgeteer.API/OpenBudgeteer.API.csproj:20 | project reference |
| dependency | OpenBudgeteer.API | OpenBudgeteer.Blazor | OpenBudgeteer.API/OpenBudgeteer.API.csproj:12 | appsettings.json of the web app, copied to the output |
| project-reference | OpenBudgeteer.Core | OpenBudgeteer.Core.Data.Services | OpenBudgeteer.Core/OpenBudgeteer.Core.csproj:19 | project reference |
| project-reference | OpenBudgeteer.Core | OpenBudgeteer.Core.Data | OpenBudgeteer.Core/OpenBudgeteer.Core.csproj:20 | project reference |
| project-reference | OpenBudgeteer.Core.Data | OpenBudgeteer.Core.Data.Entities | OpenBudgeteer.Core.Data/OpenBudgeteer.Core.Data.csproj:38 | project reference |
| project-reference | OpenBudgeteer.Core.Data | OpenBudgeteer.Core.Data.MySql.Migrations | OpenBudgeteer.Core.Data/OpenBudgeteer.Core.Data.csproj:39 | project reference |
| project-reference | OpenBudgeteer.Core.Data | OpenBudgeteer.Core.Data.Postgres.Migrations | OpenBudgeteer.Core.Data/OpenBudgeteer.Core.Data.csproj:40 | project reference |
| dependency | OpenBudgeteer.Core.Data | OpenBudgeteer.Core.Data.MySql.Migrations | OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:64 | MigrationsAssembly |
| dependency | OpenBudgeteer.Core.Data | OpenBudgeteer.Core.Data.Postgres.Migrations | OpenBudgeteer.Core.Data/Connection/PostgresConnector.cs:63 | MigrationsAssembly |
| dependency | OpenBudgeteer.Core.Data | OpenBudgeteer.Blazor | OpenBudgeteer.Core.Data/OpenBudgeteer.Core.Data.csproj:31 | appsettings.json of the web app, copied to the output |
| project-reference | OpenBudgeteer.Core.Data.Contracts | OpenBudgeteer.Core.Data.Entities | OpenBudgeteer.Core.Data.Contracts/OpenBudgeteer.Core.Data.Contracts.csproj:11 | project reference |
| project-reference | OpenBudgeteer.Core.Data.Repository | OpenBudgeteer.Core.Data.Contracts | OpenBudgeteer.Core.Data.Repository/OpenBudgeteer.Core.Data.Repository.csproj:11 | project reference |
| project-reference | OpenBudgeteer.Core.Data.Services | OpenBudgeteer.Core.Data.Contracts | OpenBudgeteer.Core.Data.Services/OpenBudgeteer.Core.Data.Services.csproj:11 | project reference |
| project-reference | OpenBudgeteer.Core.Data.Services | OpenBudgeteer.Core.Data.Entities | OpenBudgeteer.Core.Data.Services/OpenBudgeteer.Core.Data.Services.csproj:12 | project reference |
| project-reference | OpenBudgeteer.Core.Data.Services | OpenBudgeteer.Core.Data.Repository | OpenBudgeteer.Core.Data.Services/OpenBudgeteer.Core.Data.Services.csproj:13 | project reference |
| project-reference | OpenBudgeteer.Core.Data.MySql.Migrations | OpenBudgeteer.Core.Data.Entities | OpenBudgeteer.Core.Data.MySql.Migrations/OpenBudgeteer.Core.Data.MySql.Migrations.csproj:21 | project reference |
| project-reference | OpenBudgeteer.Core.Data.Postgres.Migrations | OpenBudgeteer.Core.Data.Entities | OpenBudgeteer.Core.Data.Postgres.Migrations/OpenBudgeteer.Core.Data.Postgres.Migrations.csproj:21 | project reference |
| project-reference | OpenBudgeteer.Core.Data.Sqlite.Migrations | OpenBudgeteer.Core.Data.Entities | OpenBudgeteer.Core.Data.Sqlite.Migrations/OpenBudgeteer.Core.Data.Sqlite.Migrations.csproj:19 | project reference |
| project-reference | OpenBudgeteer.Core.Test | OpenBudgeteer.Core | OpenBudgeteer.Core.Test/OpenBudgeteer.Core.Test.csproj:56 | project reference |
| project-reference | OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Data.MySql.Migrations | OpenBudgeteer.Core.Test/OpenBudgeteer.Core.Test.csproj:57 | project reference |
| project-reference | OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Data | OpenBudgeteer.Core.Test/OpenBudgeteer.Core.Test.csproj:58 | project reference |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:22, examples/compose-mariadb.yaml:32, .github/workflows/test.yml:25, OpenBudgeteer.Core.Data/OpenBudgeteer.Core.Data.csproj:22 | mariadb | OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs::MariaDbConnector, OpenBudgeteer.Core.Data/Initialization/MariaDbDatabaseInitializer.cs::MariaDbDatabaseInitializer |  |
|  | database | OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:23, examples/compose-mysql.yaml:32, OpenBudgeteer.Core.Data/OpenBudgeteer.Core.Data.csproj:22 | mysql | OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs::MariaDbConnector, OpenBudgeteer.Core.Data/Initialization/MariaDbDatabaseInitializer.cs::MariaDbDatabaseInitializer |  |
|  | database | OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:24, examples/compose-postgres.yaml:30, OpenBudgeteer.Core.Data/OpenBudgeteer.Core.Data.csproj:21 | postgresql | OpenBudgeteer.Core.Data/Connection/PostgresConnector.cs::PostgresConnector, OpenBudgeteer.Core.Data/Initialization/PostgresDatabaseInitializer.cs::PostgresDatabaseInitializer |  |
|  | database | OpenBudgeteer.Blazor/OpenBudgeteer.Blazor.csproj:21, examples/example.env:9 | redis | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs::RedisInitializationExtension, OpenBudgeteer.Blazor/Common/Services/RedisService.cs::RedisService |  |
|  | servizio o API | .github/workflows/test.yml, .github/workflows/docker-image-pre-release.yml, .github/workflows/docker-image-release.yml | github.actions |  |  |
|  | servizio o API | .github/workflows/docker-image-release.yml:143 | github | .github/workflows/docker-image-release.yml:136 |  |
|  | servizio o API | .github/workflows/docker-image-pre-release.yml:30, .github/workflows/docker-image-release.yml:67 | docker-hub | .github/workflows/docker-image-pre-release.yml:47, .github/workflows/docker-image-pre-release.yml:76, .github/workflows/docker-image-release.yml:85, .github/workflows/docker-image-release.yml:115 |  |
| Google Fonts | servizio o API | OpenBudgeteer.Blazor/App.razor:12, OpenBudgeteer.Blazor/App.razor:13 |  | OpenBudgeteer.Blazor/App.razor:12 | https://fonts.googleapis.com |

## 9. Entry points

### route

| kind | module | method | path | handler | at | authorize | condition | literal | calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Blazor page | OpenBudgeteer.Blazor | GET | / | OpenBudgeteer.Blazor/Pages/Index.razor | OpenBudgeteer.Blazor/Pages/Index.razor:1 | yes |  |  |  |
| Blazor page | OpenBudgeteer.Blazor | GET | /account | OpenBudgeteer.Blazor/Pages/Account.razor | OpenBudgeteer.Blazor/Pages/Account.razor:1 | yes |  |  |  |
| Blazor page | OpenBudgeteer.Blazor | GET | /transaction | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:1 | yes |  |  |  |
| Blazor page | OpenBudgeteer.Blazor | GET | /bucket | OpenBudgeteer.Blazor/Pages/Bucket.razor | OpenBudgeteer.Blazor/Pages/Bucket.razor:1 | yes |  |  |  |
| Blazor page | OpenBudgeteer.Blazor | GET | /import | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:1 | yes |  |  |  |
| Blazor page | OpenBudgeteer.Blazor | GET | /report | OpenBudgeteer.Blazor/Pages/Report.razor | OpenBudgeteer.Blazor/Pages/Report.razor:1 | yes |  |  |  |
| Blazor page | OpenBudgeteer.Blazor | GET | /rules | OpenBudgeteer.Blazor/Pages/Rules.razor | OpenBudgeteer.Blazor/Pages/Rules.razor:1 | yes |  |  |  |
| Blazor page | OpenBudgeteer.Blazor | GET | /dataconsistency | OpenBudgeteer.Blazor/Pages/DataConsistency.razor | OpenBudgeteer.Blazor/Pages/DataConsistency.razor:1 | yes |  |  |  |
| Blazor page | OpenBudgeteer.Blazor | GET | /settings | OpenBudgeteer.Blazor/Pages/Settings.razor | OpenBudgeteer.Blazor/Pages/Settings.razor:1 | yes |  |  |  |
| Blazor page | OpenBudgeteer.Blazor | GET | /info | OpenBudgeteer.Blazor/Pages/Info.razor | OpenBudgeteer.Blazor/Pages/Info.razor:1 | yes |  |  |  |
| Blazor page | OpenBudgeteer.Blazor | GET | /login | OpenBudgeteer.Blazor/Pages/Login.razor | OpenBudgeteer.Blazor/Pages/Login.razor:1 | no |  |  |  |
| Blazor page | OpenBudgeteer.Blazor | GET | /error | OpenBudgeteer.Blazor/Pages/Error.razor | OpenBudgeteer.Blazor/Pages/Error.razor:1 | no |  |  |  |
|  | OpenBudgeteer.Blazor | POST | /auth/login | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs::AuthenticationEndpoints.HandleLogin | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:22 | no | only with APPSETTINGS_AUTH_ENABLED (OpenBudgeteer.Blazor/Program.cs:79) |  |  |
|  | OpenBudgeteer.Blazor | POST | /auth/logout | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs::AuthenticationEndpoints.HandleLogout | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:26 |  | only with APPSETTINGS_AUTH_ENABLED (OpenBudgeteer.Blazor/Program.cs:79) |  |  |
|  | OpenBudgeteer.API | GET | /account/{id} | OpenBudgeteer.API/Program.cs:40 | OpenBudgeteer.API/Program.cs:40 |  |  | {id:guid} | AccountService.Get |
|  | OpenBudgeteer.API | GET | /account | OpenBudgeteer.API/Program.cs:41 | OpenBudgeteer.API/Program.cs:41 |  |  | "/" | AccountService.GetAll |
|  | OpenBudgeteer.API | GET | /account/activeAccounts | OpenBudgeteer.API/Program.cs:42 | OpenBudgeteer.API/Program.cs:42 |  |  | /activeAccounts | AccountService.GetActiveAccounts |
|  | OpenBudgeteer.API | POST | /account | OpenBudgeteer.API/Program.cs:45 | OpenBudgeteer.API/Program.cs:45 |  |  | "/" | AccountService.Create |
|  | OpenBudgeteer.API | PATCH | /account | OpenBudgeteer.API/Program.cs:48 | OpenBudgeteer.API/Program.cs:48 |  |  | "/" | AccountService.Update |
|  | OpenBudgeteer.API | DELETE | /account/{id} | OpenBudgeteer.API/Program.cs:51 | OpenBudgeteer.API/Program.cs:51 |  |  | /{id:guid} | AccountService.Delete |
|  | OpenBudgeteer.API | DELETE | /account/close/{id} | OpenBudgeteer.API/Program.cs:52 | OpenBudgeteer.API/Program.cs:52 |  |  | /close/{id:guid} | AccountService.CloseAccount |
|  | OpenBudgeteer.API | GET | /transaction/{id} | OpenBudgeteer.API/Program.cs:62 | OpenBudgeteer.API/Program.cs:62 |  |  | {id:guid} | BankTransactionService.Get |
|  | OpenBudgeteer.API | GET | /transaction | OpenBudgeteer.API/Program.cs:63 | OpenBudgeteer.API/Program.cs:63 |  |  | "/" | BankTransactionService.GetAll |
|  | OpenBudgeteer.API | GET | /transaction/fromAccount/{id} | OpenBudgeteer.API/Program.cs:65 | OpenBudgeteer.API/Program.cs:65 |  |  | /fromAccount/{id:guid} | BankTransactionService.GetFromAccount |
|  | OpenBudgeteer.API | GET | /transaction/withEntities/{id} | OpenBudgeteer.API/Program.cs:67 | OpenBudgeteer.API/Program.cs:67 |  |  | /withEntities/{id:guid} | BankTransactionService.GetWithEntities |
|  | OpenBudgeteer.API | POST | /transaction | OpenBudgeteer.API/Program.cs:71 | OpenBudgeteer.API/Program.cs:71 |  |  | "/" | BankTransactionService.Create |
|  | OpenBudgeteer.API | POST | /transaction/withBucket | OpenBudgeteer.API/Program.cs:73 | OpenBudgeteer.API/Program.cs:73 |  |  | /withBucket | BankTransactionService.Create |
|  | OpenBudgeteer.API | PATCH | /transaction | OpenBudgeteer.API/Program.cs:77 | OpenBudgeteer.API/Program.cs:77 |  |  | "/" | BankTransactionService.Update |
|  | OpenBudgeteer.API | PATCH | /transaction/withBucket | OpenBudgeteer.API/Program.cs:79 | OpenBudgeteer.API/Program.cs:79 |  |  | /withBucket | BankTransactionService.Update |
|  | OpenBudgeteer.API | DELETE | /transaction/{id} | OpenBudgeteer.API/Program.cs:83 | OpenBudgeteer.API/Program.cs:83 |  |  | /{id:guid} | BankTransactionService.Delete |
|  | OpenBudgeteer.API | GET | /recurring/{id} | OpenBudgeteer.API/Program.cs:93 | OpenBudgeteer.API/Program.cs:93 |  |  | {id:guid} | RecurringBankTransactionService.Get |
|  | OpenBudgeteer.API | GET | /recurring | OpenBudgeteer.API/Program.cs:94 | OpenBudgeteer.API/Program.cs:94 |  |  | "/" | RecurringBankTransactionService.GetAllWithEntities |
|  | OpenBudgeteer.API | GET | /recurring/withEntities/{id} | OpenBudgeteer.API/Program.cs:95 | OpenBudgeteer.API/Program.cs:95 |  |  | /withEntities/{id:guid} | RecurringBankTransactionService.GetWithEntities |
|  | OpenBudgeteer.API | GET | /recurring/pendingTransactions | OpenBudgeteer.API/Program.cs:97 | OpenBudgeteer.API/Program.cs:97 |  |  | /pendingTransactions | RecurringBankTransactionService.GetPendingBankTransactionAsync |
|  | OpenBudgeteer.API | POST | /recurring | OpenBudgeteer.API/Program.cs:101 | OpenBudgeteer.API/Program.cs:101 |  |  | "/" | RecurringBankTransactionService.Create |
|  | OpenBudgeteer.API | POST | /recurring/pendingTransactions | OpenBudgeteer.API/Program.cs:103 | OpenBudgeteer.API/Program.cs:103 |  |  | /pendingTransactions | RecurringBankTransactionService.CreatePendingBankTransactionAsync |
|  | OpenBudgeteer.API | PATCH | /recurring | OpenBudgeteer.API/Program.cs:107 | OpenBudgeteer.API/Program.cs:107 |  |  | "/" | RecurringBankTransactionService.Update |
|  | OpenBudgeteer.API | DELETE | /recurring/{id} | OpenBudgeteer.API/Program.cs:111 | OpenBudgeteer.API/Program.cs:111 |  |  | /{id:guid} | RecurringBankTransactionService.Delete |
|  | OpenBudgeteer.API | GET | /bucket/{id} | OpenBudgeteer.API/Program.cs:121 | OpenBudgeteer.API/Program.cs:121 |  |  | {id:guid} | BucketService.Get |
|  | OpenBudgeteer.API | GET | /bucket/withLatestVersion/{id} | OpenBudgeteer.API/Program.cs:122 | OpenBudgeteer.API/Program.cs:122 |  |  | /withLatestVersion/{id:guid} | BucketService.GetWithLatestVersion |
|  | OpenBudgeteer.API | GET | /bucket | OpenBudgeteer.API/Program.cs:123 | OpenBudgeteer.API/Program.cs:123 |  |  | "/" | BucketService.GetAll |
|  | OpenBudgeteer.API | GET | /bucket/withoutSystemBuckets | OpenBudgeteer.API/Program.cs:124 | OpenBudgeteer.API/Program.cs:124 |  |  | /withoutSystemBuckets | BucketService.GetAllWithoutSystemBuckets |
|  | OpenBudgeteer.API | GET | /bucket/systemBuckets | OpenBudgeteer.API/Program.cs:125 | OpenBudgeteer.API/Program.cs:125 |  |  | /systemBuckets | BucketService.GetSystemBuckets |
|  | OpenBudgeteer.API | GET | /bucket/activeBuckets | OpenBudgeteer.API/Program.cs:126 | OpenBudgeteer.API/Program.cs:126 |  |  | /activeBuckets | BucketService.GetActiveBuckets |
|  | OpenBudgeteer.API | GET | /bucket/getVersion/{id} | OpenBudgeteer.API/Program.cs:128 | OpenBudgeteer.API/Program.cs:128 |  |  | /getVersion/{id:guid} | BucketService.GetLatestVersion |
|  | OpenBudgeteer.API | GET | /bucket/figures/{id} | OpenBudgeteer.API/Program.cs:130 | OpenBudgeteer.API/Program.cs:130 |  |  | /figures/{id:guid} | BucketService.GetFigures |
|  | OpenBudgeteer.API | GET | /bucket/balance/{id} | OpenBudgeteer.API/Program.cs:132 | OpenBudgeteer.API/Program.cs:132 |  |  | /balance/{id:guid} | BucketService.GetBalance |
|  | OpenBudgeteer.API | GET | /bucket/inOut/{id} | OpenBudgeteer.API/Program.cs:134 | OpenBudgeteer.API/Program.cs:134 |  |  | /inOut/{id:guid} | BucketService.GetInAndOut |
|  | OpenBudgeteer.API | POST | /bucket | OpenBudgeteer.API/Program.cs:138 | OpenBudgeteer.API/Program.cs:138 |  |  | "/" | BucketService.Create |
|  | OpenBudgeteer.API | PATCH | /bucket | OpenBudgeteer.API/Program.cs:142 | OpenBudgeteer.API/Program.cs:142 |  |  | "/" | BucketService.Update |
|  | OpenBudgeteer.API | DELETE | /bucket/{id} | OpenBudgeteer.API/Program.cs:146 | OpenBudgeteer.API/Program.cs:146 |  |  | /{id:guid} | BucketService.Delete |
|  | OpenBudgeteer.API | DELETE | /bucket/close/{id} | OpenBudgeteer.API/Program.cs:147 | OpenBudgeteer.API/Program.cs:147 |  |  | /close/{id:guid} | BucketService.Close |
|  | OpenBudgeteer.API | GET | /group/{id} | OpenBudgeteer.API/Program.cs:158 | OpenBudgeteer.API/Program.cs:158 |  |  | {id:guid} | BucketGroupService.GetWithBuckets |
|  | OpenBudgeteer.API | GET | /group | OpenBudgeteer.API/Program.cs:159 | OpenBudgeteer.API/Program.cs:159 |  |  | "/" | BucketGroupService.GetAllFull or BucketGroupService.GetAll, by the query parameter full |
|  | OpenBudgeteer.API | POST | /group | OpenBudgeteer.API/Program.cs:162 | OpenBudgeteer.API/Program.cs:162 |  |  | "/" | BucketGroupService.Create |
|  | OpenBudgeteer.API | PATCH | /group | OpenBudgeteer.API/Program.cs:166 | OpenBudgeteer.API/Program.cs:166 |  |  | "/" | BucketGroupService.Update |
|  | OpenBudgeteer.API | PATCH | /group/move/{id} | OpenBudgeteer.API/Program.cs:168 | OpenBudgeteer.API/Program.cs:168 |  |  | /move/{id:guid} | BucketGroupService.Move |
|  | OpenBudgeteer.API | DELETE | /group/{id} | OpenBudgeteer.API/Program.cs:171 | OpenBudgeteer.API/Program.cs:171 |  |  | /{id:guid} | BucketGroupService.Delete |
|  | OpenBudgeteer.API | GET | /rules/{id} | OpenBudgeteer.API/Program.cs:181 | OpenBudgeteer.API/Program.cs:181 |  |  | {id:guid} | BucketRuleSetService.Get |
|  | OpenBudgeteer.API | GET | /rules | OpenBudgeteer.API/Program.cs:182 | OpenBudgeteer.API/Program.cs:182 |  |  | "/" | BucketRuleSetService.GetAll |
|  | OpenBudgeteer.API | GET | /rules/mappings/{id} | OpenBudgeteer.API/Program.cs:183 | OpenBudgeteer.API/Program.cs:183 |  |  | /mappings/{id:guid} | BucketRuleSetService.GetMappingRules |
|  | OpenBudgeteer.API | POST | /rules | OpenBudgeteer.API/Program.cs:186 | OpenBudgeteer.API/Program.cs:186 |  |  | "/" | BucketRuleSetService.Create |
|  | OpenBudgeteer.API | PATCH | /rules | OpenBudgeteer.API/Program.cs:190 | OpenBudgeteer.API/Program.cs:190 |  |  | "/" | BucketRuleSetService.Update |
|  | OpenBudgeteer.API | DELETE | /rules/{id} | OpenBudgeteer.API/Program.cs:194 | OpenBudgeteer.API/Program.cs:194 |  |  | /{id:guid} | BucketRuleSetService.Delete |
|  | OpenBudgeteer.API | GET | /movement/{id} | OpenBudgeteer.API/Program.cs:204 | OpenBudgeteer.API/Program.cs:204 |  |  | {id:guid} | BucketMovementService.Get |
|  | OpenBudgeteer.API | GET | /movement | OpenBudgeteer.API/Program.cs:205 | OpenBudgeteer.API/Program.cs:205 |  |  | "/" | BucketMovementService.GetAll |
|  | OpenBudgeteer.API | GET | /movement/fromBucket/{id} | OpenBudgeteer.API/Program.cs:207 | OpenBudgeteer.API/Program.cs:207 |  |  | /fromBucket/{id:guid} | BucketMovementService.GetAllFromBucket |
|  | OpenBudgeteer.API | POST | /movement | OpenBudgeteer.API/Program.cs:211 | OpenBudgeteer.API/Program.cs:211 |  |  | "/" | BucketMovementService.Create |
|  | OpenBudgeteer.API | PATCH | /movement | OpenBudgeteer.API/Program.cs:215 | OpenBudgeteer.API/Program.cs:215 |  |  | "/" | BucketMovementService.Update |
|  | OpenBudgeteer.API | DELETE | /movement/{id} | OpenBudgeteer.API/Program.cs:219 | OpenBudgeteer.API/Program.cs:219 |  |  | /{id:guid} | BucketMovementService.Delete |
|  | OpenBudgeteer.API | GET | /import/{id} | OpenBudgeteer.API/Program.cs:229 | OpenBudgeteer.API/Program.cs:229 |  |  | {id:guid} | ImportProfileService.Get |
|  | OpenBudgeteer.API | GET | /import | OpenBudgeteer.API/Program.cs:230 | OpenBudgeteer.API/Program.cs:230 |  |  | "/" | ImportProfileService.GetAll |
|  | OpenBudgeteer.API | POST | /import | OpenBudgeteer.API/Program.cs:233 | OpenBudgeteer.API/Program.cs:233 |  |  | "/" | ImportProfileService.Create |
|  | OpenBudgeteer.API | PATCH | /import | OpenBudgeteer.API/Program.cs:237 | OpenBudgeteer.API/Program.cs:237 |  |  | "/" | ImportProfileService.Update |
|  | OpenBudgeteer.API | DELETE | /import/{id} | OpenBudgeteer.API/Program.cs:241 | OpenBudgeteer.API/Program.cs:241 |  |  | /{id:guid} | ImportProfileService.Delete |
| OpenAPI document | OpenBudgeteer.API | GET | /openapi/{documentName}/openapi.json | OpenBudgeteer.API/Program.cs:245 | OpenBudgeteer.API/Program.cs:245 |  |  |  |  |
| Scalar page | OpenBudgeteer.API | GET | /api | OpenBudgeteer.API/Program.cs:246 | OpenBudgeteer.API/Program.cs:246 |  |  |  |  |
| route of the test host only | OpenBudgeteer.Blazor.Test | GET | /protected | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:47 | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:47 | yes |  |  |  |

### page

| module | template | name_on_screen | rendered_by | at | route | layout |
| --- | --- | --- | --- | --- | --- | --- |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Pages/Index.razor | Home | OpenBudgeteer.Blazor/Pages/Index.razor.cs::Index | OpenBudgeteer.Blazor/Pages/Index.razor:1 | / |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Pages/Account.razor | Account | OpenBudgeteer.Blazor/Pages/Account.razor.cs::Account | OpenBudgeteer.Blazor/Pages/Account.razor:1 | /account |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Pages/Transaction.razor | Transaction | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs::Transaction | OpenBudgeteer.Blazor/Pages/Transaction.razor:1 | /transaction |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Pages/Bucket.razor | Bucket | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs::Bucket | OpenBudgeteer.Blazor/Pages/Bucket.razor:1 | /bucket |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Pages/Import.razor | Import | OpenBudgeteer.Blazor/Pages/Import.razor.cs::Import | OpenBudgeteer.Blazor/Pages/Import.razor:1 | /import |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Pages/Report.razor | Report | OpenBudgeteer.Blazor/Pages/Report.razor.cs::Report | OpenBudgeteer.Blazor/Pages/Report.razor:1 | /report |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Pages/Rules.razor | Rules | OpenBudgeteer.Blazor/Pages/Rules.razor.cs::Rules | OpenBudgeteer.Blazor/Pages/Rules.razor:1 | /rules |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Pages/DataConsistency.razor | Data Consistency | OpenBudgeteer.Blazor/Pages/DataConsistency.razor.cs::DataConsistency | OpenBudgeteer.Blazor/Pages/DataConsistency.razor:1 | /dataconsistency |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Pages/Settings.razor | Settings | OpenBudgeteer.Blazor/Pages/Settings.razor.cs::Settings | OpenBudgeteer.Blazor/Pages/Settings.razor:1 | /settings |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Pages/Info.razor | Info | OpenBudgeteer.Blazor/Pages/Info.razor.cs::Info | OpenBudgeteer.Blazor/Pages/Info.razor:1 | /info |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Pages/Login.razor | OpenBudgeteer | OpenBudgeteer.Blazor/Pages/Login.razor.cs::Login | OpenBudgeteer.Blazor/Pages/Login.razor:1 | /login | LoginLayout |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Pages/Error.razor | Error. | OpenBudgeteer.Blazor/Pages/Error.razor | OpenBudgeteer.Blazor/Pages/Error.razor:1 | /error |  |

### dialog

| module | template | at | also_opened_at |
| --- | --- | --- | --- |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Shared/Dialog/EditAccountDialog.razor | OpenBudgeteer.Blazor/Pages/Account.razor.cs:45 |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Shared/Dialog/TransactionDialog.razor | OpenBudgeteer.Blazor/Pages/Account.razor.cs:104 |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:111 |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:160 |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:327 |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Shared/Dialog/CreateRecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:269 |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Shared/Dialog/BucketSelectDialog.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:344 | Create Transaction dialog (line 166) and Edit Rule Set dialog (line 145) |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:62 |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:81 |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:161 |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor | OpenBudgeteer.Blazor/Pages/Rules.razor.cs:107 |  |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor | OpenBudgeteer.Blazor/Pages/Account.razor.cs:64 | the pages Bucket, Import, Rules and Transaction and the dialogs of the bucket groups and of the recurring transactions |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Shared/Dialog/ErrorMessageDialog.razor | OpenBudgeteer.Blazor/Pages/Account.razor.cs:81 | HandleResult of every page with data and of the dialogs that write |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Shared/Dialog/InfoDialog.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:277 | the pages Import and Data Consistency |

### action

| label | in | at | does | handler | form |
| --- | --- | --- | --- | --- | --- |
| Home | OpenBudgeteer.Blazor/Shared/NavMenu.razor | OpenBudgeteer.Blazor/Shared/NavMenu.razor:2 | GET / |  |  |
| Account | OpenBudgeteer.Blazor/Shared/NavMenu.razor | OpenBudgeteer.Blazor/Shared/NavMenu.razor:5 | GET /account |  |  |
| Transaction | OpenBudgeteer.Blazor/Shared/NavMenu.razor | OpenBudgeteer.Blazor/Shared/NavMenu.razor:8 | GET /transaction |  |  |
| Bucket | OpenBudgeteer.Blazor/Shared/NavMenu.razor | OpenBudgeteer.Blazor/Shared/NavMenu.razor:11 | GET /bucket |  |  |
| Import | OpenBudgeteer.Blazor/Shared/NavMenu.razor | OpenBudgeteer.Blazor/Shared/NavMenu.razor:14 | GET /import |  |  |
| Report | OpenBudgeteer.Blazor/Shared/NavMenu.razor | OpenBudgeteer.Blazor/Shared/NavMenu.razor:17 | GET /report |  |  |
| Rules | OpenBudgeteer.Blazor/Shared/NavMenu.razor | OpenBudgeteer.Blazor/Shared/NavMenu.razor:20 | GET /rules |  |  |
| Data Consistency | OpenBudgeteer.Blazor/Shared/NavMenu.razor | OpenBudgeteer.Blazor/Shared/NavMenu.razor:23 | GET /dataconsistency |  |  |
| Settings | OpenBudgeteer.Blazor/Shared/NavMenu.razor | OpenBudgeteer.Blazor/Shared/NavMenu.razor:26 | GET /settings |  |  |
| Info | OpenBudgeteer.Blazor/Shared/NavMenu.razor | OpenBudgeteer.Blazor/Shared/NavMenu.razor:29 | GET /info |  |  |
| menu icon | OpenBudgeteer.Blazor/Shared/MainLayout.razor | OpenBudgeteer.Blazor/Shared/MainLayout.razor:23 | opens or closes the navigation menu | OpenBudgeteer.Blazor/Shared/MainLayout.razor::DrawerToggle |  |
| GitHub icon | OpenBudgeteer.Blazor/Shared/MainLayout.razor | OpenBudgeteer.Blazor/Shared/MainLayout.razor:59 | opens the repository in another tab |  |  |
| book icon | OpenBudgeteer.Blazor/Shared/MainLayout.razor | OpenBudgeteer.Blazor/Shared/MainLayout.razor:63 | opens the documentation in another tab |  |  |
| Change Log | OpenBudgeteer.Blazor/Shared/MainLayout.razor | OpenBudgeteer.Blazor/Shared/MainLayout.razor:97 | opens the changelog in another tab |  |  |
| Logout | OpenBudgeteer.Blazor/Shared/MainLayout.razor | OpenBudgeteer.Blazor/Shared/MainLayout.razor:74 | POST /auth/logout (HTML form) | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs::HandleLogout | OpenBudgeteer.Blazor/Shared/MainLayout.razor:71 |
| error alert | OpenBudgeteer.Blazor/Shared/MainLayout.razor | OpenBudgeteer.Blazor/Shared/MainLayout.razor:124 | toggles a flag of the error report (lambda) |  |  |
| Sign In | OpenBudgeteer.Blazor/Pages/Login.razor | OpenBudgeteer.Blazor/Pages/Login.razor:58 | POST /auth/login (HTML form) | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs::HandleLogin | OpenBudgeteer.Blazor/Pages/Login.razor:11 |
| Open Repository | OpenBudgeteer.Blazor/Pages/Index.razor | OpenBudgeteer.Blazor/Pages/Index.razor:29 | opens the repository |  |  |
| Create Issue | OpenBudgeteer.Blazor/Pages/Index.razor | OpenBudgeteer.Blazor/Pages/Index.razor:51 | opens the issue form of the repository |  |  |
| Display Announcements | OpenBudgeteer.Blazor/Pages/Index.razor | OpenBudgeteer.Blazor/Pages/Index.razor:75 | opens the announcements of the repository |  |  |
| name of a third-party software | OpenBudgeteer.Blazor/Pages/Info.razor | OpenBudgeteer.Blazor/Pages/Info.razor:64 | opens the address of the row |  |  |
| licence of a third-party software | OpenBudgeteer.Blazor/Pages/Info.razor | OpenBudgeteer.Blazor/Pages/Info.razor:68 | opens the address of the licence |  |  |
| New account | OpenBudgeteer.Blazor/Pages/Account.razor | OpenBudgeteer.Blazor/Pages/Account.razor:11 | opens the dialog of a new account and creates it | OpenBudgeteer.Blazor/Pages/Account.razor.cs::ShowEditAccountDialog |  |
| Display Transactions | OpenBudgeteer.Blazor/Pages/Account.razor | OpenBudgeteer.Blazor/Pages/Account.razor:30 | opens the transactions of the account | OpenBudgeteer.Blazor/Pages/Account.razor.cs::ShowTransactionListingDialog |  |
| Edit | OpenBudgeteer.Blazor/Pages/Account.razor | OpenBudgeteer.Blazor/Pages/Account.razor:37 | opens the dialog of the account and updates it | OpenBudgeteer.Blazor/Pages/Account.razor.cs::ShowEditAccountDialog |  |
| Close | OpenBudgeteer.Blazor/Pages/Account.razor | OpenBudgeteer.Blazor/Pages/Account.razor:44 | asks and closes the account | OpenBudgeteer.Blazor/Pages/Account.razor.cs::ShowCloseAccountDialog |  |
| Manage Bucket Groups | OpenBudgeteer.Blazor/Pages/Bucket.razor | OpenBudgeteer.Blazor/Pages/Bucket.razor:70 | opens the dialog of the groups | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs::ShowBucketGroupDialog |  |
| Create Bucket | OpenBudgeteer.Blazor/Pages/Bucket.razor | OpenBudgeteer.Blazor/Pages/Bucket.razor:76 | opens the dialog of a new bucket and creates it | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs::ShowEditBucketDialog |  |
| Distribute Budget | OpenBudgeteer.Blazor/Pages/Bucket.razor | OpenBudgeteer.Blazor/Pages/Bucket.razor:83 | creates movements for the wants and the negative balances | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs::DistributeBudget |  |
| Collapse All | OpenBudgeteer.Blazor/Pages/Bucket.razor | OpenBudgeteer.Blazor/Pages/Bucket.razor:90 | collapses the groups of the table (lambda) |  |  |
| Expand All | OpenBudgeteer.Blazor/Pages/Bucket.razor | OpenBudgeteer.Blazor/Pages/Bucket.razor:96 | expands the groups of the table (lambda) |  |  |
| In and Out field of a bucket | OpenBudgeteer.Blazor/Pages/Bucket.razor | OpenBudgeteer.Blazor/Pages/Bucket.razor:179 | on Enter creates a movement | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs::InOut_Changed |  |
| list icon of a bucket | OpenBudgeteer.Blazor/Pages/Bucket.razor | OpenBudgeteer.Blazor/Pages/Bucket.razor:228 | opens the details of the bucket | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs::DisplayBucketDetails |  |
| edit icon of a bucket | OpenBudgeteer.Blazor/Pages/Bucket.razor | OpenBudgeteer.Blazor/Pages/Bucket.razor:231 | opens the dialog of the bucket and updates it | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs::ShowEditBucketDialog |  |
| delete icon of a bucket | OpenBudgeteer.Blazor/Pages/Bucket.razor | OpenBudgeteer.Blazor/Pages/Bucket.razor:234 | asks and closes the bucket | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs::CloseBucket |  |
| step of the import | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:15 | refuses a step that is not ready | OpenBudgeteer.Blazor/Pages/Import.razor.cs::OnPreviewInteraction |  |
| file of the import | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:30 | reads the chosen file | OpenBudgeteer.Blazor/Pages/Import.razor.cs::UploadFile |  |
| Open File | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:36 | opens the file picker of the component (lambda) |  |  |
| Create Profile | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:66 | creates an import profile | OpenBudgeteer.Blazor/Pages/Import.razor.cs::CreateProfile |  |
| Save Profile | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:72 | updates the import profile | OpenBudgeteer.Blazor/Pages/Import.razor.cs::SaveProfile |  |
| Delete Profile | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:81 | asks and deletes the import profile | OpenBudgeteer.Blazor/Pages/Import.razor.cs::DeleteProfile |  |
| import profile | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:96 | resets the figures and goes on to the mapping when the headers are known | OpenBudgeteer.Blazor/Pages/Import.razor.cs::SelectedImportProfile_SelectionChanged |  |
| Load Header | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:160 | reads the columns of the file | OpenBudgeteer.Blazor/Pages/Import.razor.cs::LoadHeaders |  |
| Validate Data | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:324 | parses the file and looks for duplicates | OpenBudgeteer.Blazor/Pages/Import.razor.cs::ValidateDataAsync |  |
| Import Data | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:349 | imports the valid records | OpenBudgeteer.Blazor/Pages/Import.razor.cs::ImportDataAsync |  |
| Import Data (without Duplicates) | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:355 | imports the valid records that are no duplicates | OpenBudgeteer.Blazor/Pages/Import.razor.cs::ImportDataAsync |  |
| Clear (date of the valid records) | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:424 | clears a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/DateOnlyMudFilter.cs::ResetFilterOnContextAsync |  |
| Filter (date of the valid records) | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:427 | applies a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/DateOnlyMudFilter.cs::ApplyFilterOnContextAsync |  |
| Clear (errors) | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:491 | clears a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/CsvMappingErrorMudFilter.cs::ResetFilterOnContextAsync |  |
| Filter (errors) | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:494 | applies a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/CsvMappingErrorMudFilter.cs::ApplyFilterOnContextAsync |  |
| Clear (date of the duplicates) | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:540 | clears a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/DateOnlyMudFilter.cs::ResetFilterOnContextAsync |  |
| Filter (date of the duplicates) | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:543 | applies a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/DateOnlyMudFilter.cs::ApplyFilterOnContextAsync |  |
| Exclude | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:586 | removes the duplicate from the records to import | OpenBudgeteer.Core/ViewModels/PageViewModels/ImportPageViewModel.cs::ExcludeDuplicateRecord |  |
| Reset | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:603 | starts the import again | OpenBudgeteer.Blazor/Pages/Import.razor.cs::ClearFormAsync |  |
| Previous | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:610 | goes to the previous step (lambda) |  |  |
| Next | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:621 | goes to the next step (lambda) |  |  |
| preview text | OpenBudgeteer.Blazor/Pages/Import.razor | OpenBudgeteer.Blazor/Pages/Import.razor:634 | copies the changed text to the view model | OpenBudgeteer.Blazor/Pages/Import.razor.cs::PreviewTextAreaChangedAsync |  |
| Create Rule | OpenBudgeteer.Blazor/Pages/Rules.razor | OpenBudgeteer.Blazor/Pages/Rules.razor:16 | opens the dialog of a new rule and creates it | OpenBudgeteer.Blazor/Pages/Rules.razor.cs::ShowEditRuleSetDialog |  |
| Delete Selected | OpenBudgeteer.Blazor/Pages/Rules.razor | OpenBudgeteer.Blazor/Pages/Rules.razor:24 | asks and deletes the selected rules | OpenBudgeteer.Blazor/Pages/Rules.razor.cs::DeleteSelectedRuleSets |  |
| selection of rules | OpenBudgeteer.Blazor/Pages/Rules.razor | OpenBudgeteer.Blazor/Pages/Rules.razor:36 | keeps the selected rows | OpenBudgeteer.Blazor/Pages/Rules.razor.cs::RuleSet_SelectionChanged |  |
| Clear (target bucket) | OpenBudgeteer.Blazor/Pages/Rules.razor | OpenBudgeteer.Blazor/Pages/Rules.razor:83 | clears a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/EntityViewModelMudFilter.cs::ResetFilterOnContextAsync |  |
| Filter (target bucket) | OpenBudgeteer.Blazor/Pages/Rules.razor | OpenBudgeteer.Blazor/Pages/Rules.razor:86 | applies a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/EntityViewModelMudFilter.cs::ApplyFilterOnContextAsync |  |
| Clear (mapping rules) | OpenBudgeteer.Blazor/Pages/Rules.razor | OpenBudgeteer.Blazor/Pages/Rules.razor:126 | clears a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/MappingRuleMudFilter.cs::ResetFilterOnContextAsync |  |
| Filter (mapping rules) | OpenBudgeteer.Blazor/Pages/Rules.razor | OpenBudgeteer.Blazor/Pages/Rules.razor:129 | applies a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/MappingRuleMudFilter.cs::ApplyFilterOnContextAsync |  |
| edit icon of a rule | OpenBudgeteer.Blazor/Pages/Rules.razor | OpenBudgeteer.Blazor/Pages/Rules.razor:142 | opens the dialog of the rule and updates it | OpenBudgeteer.Blazor/Pages/Rules.razor.cs::ShowEditRuleSetDialog |  |
| Apply Changes (Theme) | OpenBudgeteer.Blazor/Pages/Settings.razor | OpenBudgeteer.Blazor/Pages/Settings.razor:18 | stores the theme | OpenBudgeteer.Blazor/Pages/Settings.razor.cs::ApplyThemeAsync |  |
| Restore Theme | OpenBudgeteer.Blazor/Pages/Settings.razor | OpenBudgeteer.Blazor/Pages/Settings.razor:24 | loads the stored theme again | OpenBudgeteer.Blazor/Pages/Settings.razor.cs::RestoreThemeAsync |  |
| Restore Default | OpenBudgeteer.Blazor/Pages/Settings.razor | OpenBudgeteer.Blazor/Pages/Settings.razor:30 | deletes the stored colours | OpenBudgeteer.Blazor/Pages/Settings.razor.cs::RestoreDefaultThemeAsync |  |
| Apply Changes (Misc) | OpenBudgeteer.Blazor/Pages/Settings.razor | OpenBudgeteer.Blazor/Pages/Settings.razor:194 | stores the counts | OpenBudgeteer.Blazor/Pages/Settings.razor.cs::ApplySettingsAsync |  |
| Cancel | OpenBudgeteer.Blazor/Pages/Settings.razor | OpenBudgeteer.Blazor/Pages/Settings.razor:200 | loads the stored counts again | OpenBudgeteer.Blazor/Pages/Settings.razor.cs::RestoreSettingsAsync |  |
| Save all | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:19 | stores the transactions in modification | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs::SaveAllTransaction |  |
| Cancel all | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:25 | leaves the edit mode and loads the transactions again | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs::CancelAllTransaction |  |
| Create Transaction | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:38 | opens the dialog of a new transaction and creates it | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs::ShowCreateTransactionDialog |  |
| Create Transfer | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:44 | opens the dialog of a transfer and creates two transactions | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs::ShowCreateTransferDialog |  |
| Edit all or the selected ones | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:49 | enters the edit mode | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs::SwitchToEditMode |  |
| Delete Selected | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:57 | asks and deletes the selected transactions | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs::DeleteSelectedTransactions |  |
| Propose Buckets | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:64 | applies the rules to the transactions without a bucket, stores nothing | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs::ProposeBucketsAsync |  |
| Add Recurring Transactions | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:73 | creates the recurring transactions of the month | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs::AddRecurringTransactions |  |
| Manage Recurring Transactions | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:79 | opens the recurring transactions | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs::ShowRecurringTransactionDialog |  |
| selection of transactions | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:107 | keeps the selected rows | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs::Transactions_SelectionChanged |  |
| date of a transaction | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:127 | changes the date in the view model | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs::TransactionDateChanged |  |
| Clear (date) | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:141 | clears a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/DateOnlyMudFilter.cs::ResetFilterOnContextAsync |  |
| Filter (date) | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:144 | applies a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/DateOnlyMudFilter.cs::ApplyFilterOnContextAsync |  |
| Clear (account) | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:184 | clears a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/EntityViewModelMudFilter.cs::ResetFilterOnContextAsync |  |
| Filter (account) | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:187 | applies a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/EntityViewModelMudFilter.cs::ApplyFilterOnContextAsync |  |
| bucket of a transaction | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:242 | opens the choice of a bucket | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs::ShowBucketSelectDialog |  |
| removal of a bucket of a transaction | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:257 | removes the bucket from the view model | OpenBudgeteer.Core/ViewModels/EntityViewModels/PartialBucketViewModel.cs::DeleteBucket |  |
| Clear (bucket) | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:302 | clears a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/EntityViewModelMudFilter.cs::ResetFilterOnContextAsync |  |
| Filter (bucket) | OpenBudgeteer.Blazor/Pages/Transaction.razor | OpenBudgeteer.Blazor/Pages/Transaction.razor:305 | applies a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/EntityViewModelMudFilter.cs::ApplyFilterOnContextAsync |  |
| colour of the theme | OpenBudgeteer.Blazor/Shared/MudThemeColorItem.razor | OpenBudgeteer.Blazor/Shared/MudThemeColorItem.razor:10 | opens or closes the colour picker (lambda) |  |  |
| colour picker | OpenBudgeteer.Blazor/Shared/MudThemeColorItem.razor | OpenBudgeteer.Blazor/Shared/MudThemeColorItem.razor:24 | gives the chosen colour to the page | OpenBudgeteer.Blazor/Shared/MudThemeColorItem.razor::OnColorSelected |  |
| previous month | OpenBudgeteer.Blazor/Shared/YearMonthSelector.razor | OpenBudgeteer.Blazor/Shared/YearMonthSelector.razor:10 | raises SelectedYearMonthChanged | OpenBudgeteer.Core/ViewModels/Helper/YearMonthSelectorViewModel.cs::PreviousMonth |  |
| next month | OpenBudgeteer.Blazor/Shared/YearMonthSelector.razor | OpenBudgeteer.Blazor/Shared/YearMonthSelector.razor:34 | raises SelectedYearMonthChanged | OpenBudgeteer.Core/ViewModels/Helper/YearMonthSelectorViewModel.cs::NextMonth |  |
| include the bucket movements | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor:26 | loads the details with or without the movements | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor::IncludeBucketMovementCheckboxChanged |  |
| Clear (date) | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor:54 | clears a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/DateOnlyMudFilter.cs::ResetFilterOnContextAsync |  |
| Filter (date) | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor:57 | applies a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/DateOnlyMudFilter.cs::ApplyFilterOnContextAsync |  |
| Clear (account) | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor:88 | clears a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/EntityViewModelMudFilter.cs::ResetFilterOnContextAsync |  |
| Filter (account) | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor:91 | applies a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/EntityViewModelMudFilter.cs::ApplyFilterOnContextAsync |  |
| Close | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor:217 | closes the dialog | OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor::CloseDialog |  |
| Create on first position | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:17 | creates a group | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor::CreateNewBucketGroup |  |
| Create on last position | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:24 | creates a group | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor::CreateNewBucketGroup |  |
| name of a group | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:35 | updates the group | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor::BucketGroup_ItemChanged |  |
| up icon of a group | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:53 | moves the group up | OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketGroupViewModel.cs::MoveGroup |  |
| down icon of a group | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:56 | moves the group down | OpenBudgeteer.Core/ViewModels/EntityViewModels/BucketGroupViewModel.cs::MoveGroup |  |
| delete icon of a group | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:59 | asks and deletes the group | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor::DeleteBucketGroup |  |
| Close | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor:80 | closes the dialog | OpenBudgeteer.Blazor/Shared/Dialog/BucketGroupDialog.razor::CloseDialog |  |
| quick choice of a bucket | OpenBudgeteer.Blazor/Shared/Dialog/BucketSelectDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketSelectDialog.razor:19 | returns the bucket | OpenBudgeteer.Blazor/Shared/Dialog/BucketSelectDialog.razor::BucketQuickSelectChanged |  |
| choice of a bucket in the list | OpenBudgeteer.Blazor/Shared/Dialog/BucketSelectDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketSelectDialog.razor:54 | returns the bucket | OpenBudgeteer.Blazor/Shared/Dialog/BucketSelectDialog.razor::ConfirmSelection |  |
| Cancel | OpenBudgeteer.Blazor/Shared/Dialog/BucketSelectDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/BucketSelectDialog.razor:111 | closes the dialog | OpenBudgeteer.Blazor/Shared/Dialog/BucketSelectDialog.razor::CancelSelection |  |
| first occurrence date | OpenBudgeteer.Blazor/Shared/Dialog/CreateRecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateRecurringTransactionDialog.razor:16 | changes the date in the view model | OpenBudgeteer.Blazor/Shared/Dialog/CreateRecurringTransactionDialog.razor::FirstOccurrenceDateChanged |  |
| Create | OpenBudgeteer.Blazor/Shared/Dialog/CreateRecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateRecurringTransactionDialog.razor:74 | confirms the creation | OpenBudgeteer.Blazor/Shared/Dialog/CreateRecurringTransactionDialog.razor::ConfirmCreate |  |
| Create another | OpenBudgeteer.Blazor/Shared/Dialog/CreateRecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateRecurringTransactionDialog.razor:80 | confirms the creation and opens the dialog again | OpenBudgeteer.Blazor/Shared/Dialog/CreateRecurringTransactionDialog.razor::ConfirmCreateAnother |  |
| Cancel | OpenBudgeteer.Blazor/Shared/Dialog/CreateRecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateRecurringTransactionDialog.razor:86 | closes the dialog | OpenBudgeteer.Blazor/Shared/Dialog/CreateRecurringTransactionDialog.razor::CancelDialog |  |
| transaction date | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor:23 | changes the date in the view model | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor::TransactionDateChanged |  |
| bucket of the new transaction | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor:70 | opens the choice of a bucket | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor::ShowBucketSelectDialog |  |
| removal of a bucket of the new transaction | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor:84 | removes the bucket from the view model | OpenBudgeteer.Core/ViewModels/EntityViewModels/PartialBucketViewModel.cs::DeleteBucket |  |
| Create | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor:115 | confirms the creation | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor::ConfirmCreate |  |
| Create another | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor:121 | confirms the creation and opens the dialog again | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor::ConfirmCreateAnother |  |
| Cancel | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor:127 | closes the dialog | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransactionDialog.razor::CancelDialog |  |
| date of the sending transaction | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor:19 | changes the date in the view model | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor::TransactionDateChanged |  |
| date of the receiving transaction | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor:57 | changes the date in the view model | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor::TransactionDateChanged |  |
| Create | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor:103 | confirms the creation | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor::ConfirmCreate |  |
| Create another | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor:109 | confirms the creation and opens the dialog again | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor::ConfirmCreateAnother |  |
| Cancel | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor:115 | closes the dialog | OpenBudgeteer.Blazor/Shared/Dialog/CreateTransferDialog.razor::CancelDialog |  |
| Yes | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor:9 | confirms | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor::ConfirmYes |  |
| No | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor:15 | cancels | OpenBudgeteer.Blazor/Shared/Dialog/DeleteConfirmationDialog.razor::ConfirmNo |  |
| Save | OpenBudgeteer.Blazor/Shared/Dialog/EditAccountDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/EditAccountDialog.razor:16 | confirms the account | OpenBudgeteer.Blazor/Shared/Dialog/EditAccountDialog.razor::ConfirmSave |  |
| Cancel | OpenBudgeteer.Blazor/Shared/Dialog/EditAccountDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/EditAccountDialog.razor:22 | closes the dialog | OpenBudgeteer.Blazor/Shared/Dialog/EditAccountDialog.razor::ConfirmCancel |  |
| bucket type | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor:40 | changes the type and the fields that apply | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor::BucketType_SelectionChanged |  |
| target date | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor:73 | changes the date in the view model | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor::TransactionDateChanged |  |
| Save | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor:148 | confirms the bucket | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor::ConfirmSave |  |
| Cancel | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor:154 | closes the dialog | OpenBudgeteer.Blazor/Shared/Dialog/EditBucketDialog.razor::ConfirmCancel |  |
| target bucket of a rule | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor:36 | opens the choice of a bucket | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor::ShowBucketSelectDialog |  |
| Add Mapping Rule | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor:47 | adds a condition in the view model | OpenBudgeteer.Core/ViewModels/EntityViewModels/RuleSetViewModel.cs::AddEmptyMappingRule |  |
| removal of a mapping rule | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor:92 | removes a condition from the view model | OpenBudgeteer.Core/ViewModels/EntityViewModels/RuleSetViewModel.cs::DeleteMappingRule |  |
| Save | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor:103 | confirms the rule | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor::ConfirmSave |  |
| Cancel | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor:109 | closes the dialog | OpenBudgeteer.Blazor/Shared/Dialog/EditRuleSetDialog.razor::ConfirmCancel |  |
| Close | OpenBudgeteer.Blazor/Shared/Dialog/ErrorMessageDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/ErrorMessageDialog.razor:9 | closes the dialog | OpenBudgeteer.Blazor/Shared/Dialog/ErrorMessageDialog.razor::CloseDialog |  |
| Ok | OpenBudgeteer.Blazor/Shared/Dialog/InfoDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/InfoDialog.razor:12 | closes the dialog | OpenBudgeteer.Blazor/Shared/Dialog/InfoDialog.razor::CloseDialog |  |
| Save all | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:24 | stores the recurring transactions in modification | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor::SaveAllRecurringTransaction |  |
| Cancel all | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:31 | loads the recurring transactions again | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor::CancelAllRecurringTransaction |  |
| Create Transaction | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:45 | opens the dialog of a new recurring transaction and creates it | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor::StartCreateNewRecurringTransaction |  |
| Edit all | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:52 | enters the edit mode | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor::EditAllRecurringTransaction |  |
| Delete Selected | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:61 | asks and deletes the selected recurring transactions | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor::DeleteSelectedRecurringTransactions |  |
| selection of recurring transactions | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:75 | keeps the selected rows | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor::RecurringTransactions_SelectionChanged |  |
| first occurrence date of a row | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:94 | changes the date in the view model | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor::FirstOccurrenceDateChanged |  |
| Clear (date) | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:108 | clears a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/DateOnlyMudFilter.cs::ResetFilterOnContextAsync |  |
| Filter (date) | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:111 | applies a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/DateOnlyMudFilter.cs::ApplyFilterOnContextAsync |  |
| Clear (account) | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:170 | clears a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/EntityViewModelMudFilter.cs::ResetFilterOnContextAsync |  |
| Filter (account) | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:173 | applies a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/EntityViewModelMudFilter.cs::ApplyFilterOnContextAsync |  |
| Close | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor:205 | closes the dialog | OpenBudgeteer.Blazor/Shared/Dialog/RecurringTransactionDialog.razor::CloseDialog |  |
| Clear (date) | OpenBudgeteer.Blazor/Shared/Dialog/TransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/TransactionDialog.razor:43 | clears a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/DateOnlyMudFilter.cs::ResetFilterOnContextAsync |  |
| Filter (date) | OpenBudgeteer.Blazor/Shared/Dialog/TransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/TransactionDialog.razor:46 | applies a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/DateOnlyMudFilter.cs::ApplyFilterOnContextAsync |  |
| Clear (account) | OpenBudgeteer.Blazor/Shared/Dialog/TransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/TransactionDialog.razor:77 | clears a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/EntityViewModelMudFilter.cs::ResetFilterOnContextAsync |  |
| Filter (account) | OpenBudgeteer.Blazor/Shared/Dialog/TransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/TransactionDialog.razor:80 | applies a column filter | OpenBudgeteer.Blazor/Common/CustomMudFilter/EntityViewModelMudFilter.cs::ApplyFilterOnContextAsync |  |
| Close | OpenBudgeteer.Blazor/Shared/Dialog/TransactionDialog.razor | OpenBudgeteer.Blazor/Shared/Dialog/TransactionDialog.razor:108 | closes the dialog | OpenBudgeteer.Blazor/Shared/Dialog/TransactionDialog.razor::CloseDialog |  |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Program.cs | OpenBudgeteer.Blazor/Program.cs:22 | top-level statements of the assembly OpenBudgeteer.dll |
| OpenBudgeteer.API | OpenBudgeteer.API/Program.cs | OpenBudgeteer.API/Program.cs:11 | top-level statements of the assembly OpenBudgeteer.API.dll |

### startup

| module | what | symbol | at |
| --- | --- | --- | --- |
| OpenBudgeteer.Blazor | migrations and, with APPSETTINGS_DEMO_DATA, demo data | OpenBudgeteer.Blazor/Common/Services/DatabaseMigratorService.cs::DatabaseMigratorService.StartAsync | OpenBudgeteer.Blazor/Program.cs:43 |
| OpenBudgeteer.Blazor | settings, theme and password hash from Redis | OpenBudgeteer.Blazor/Common/Services/AppInitializerHostedService.cs::AppInitializerHostedService.StartAsync | OpenBudgeteer.Blazor/Program.cs:53 |

### scheduled

| module | symbol | at | every |
| --- | --- | --- | --- |
| OpenBudgeteer.Blazor | OpenBudgeteer.Blazor/Common/Services/SessionRevalidatingAuthenticationStateProvider.cs::ValidateAuthenticationStateAsync | OpenBudgeteer.Blazor/Common/Services/SessionRevalidatingAuthenticationStateProvider.cs:25 | 1 minute for each open page, only with authentication on |

### event

| module | what | at | handler | runs_in |
| --- | --- | --- | --- | --- |
| OpenBudgeteer.Blazor | SelectedYearMonthChanged reloads the buckets | OpenBudgeteer.Blazor/Pages/Bucket.razor.cs:39 |  |  |
| OpenBudgeteer.Blazor | SelectedYearMonthChanged reloads the transactions | OpenBudgeteer.Blazor/Pages/Transaction.razor.cs:59 |  |  |
| OpenBudgeteer.Blazor | SelectedYearMonthChanged reloads the bucket reports | OpenBudgeteer.Blazor/Pages/Report.razor.cs:144 |  |  |
| OpenBudgeteer.Blazor | ThemeChanged renders the main layout again | OpenBudgeteer.Blazor/Shared/MainLayout.razor:162 |  |  |
| OpenBudgeteer.Blazor | ThemeChanged renders the login layout again | OpenBudgeteer.Blazor/Shared/LoginLayout.razor:15 |  |  |
| OpenBudgeteer.Blazor | change of the text area calls NotifyChange from JavaScript | OpenBudgeteer.Blazor/wwwroot/js/InputLargeTextArea.js:10 | OpenBudgeteer.Blazor/Common/InputLargeTextArea/InputLargeTextArea.cs::NotifyChange |  |
| OpenBudgeteer.Blazor | ValidatePrincipal of the cookie, on each request | OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs:41 | OpenBudgeteer.Blazor/Common/Services/SessionValidatingCookieEvents.cs::SessionValidatingCookieEvents.ValidatePrincipal |  |
|  | Test, on a pull request to main or called by another workflow | .github/workflows/test.yml:4 |  | GitHub Actions |
|  | Docker Image (pre-release), on a push to main or by hand | .github/workflows/docker-image-pre-release.yml:4 |  | GitHub Actions |
|  | Docker Image (Release), on a push of a version tag | .github/workflows/docker-image-release.yml:4 |  | GitHub Actions |

### test

| module | at | runner | framework | methods |
| --- | --- | --- | --- | --- |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/Database/AccountDatabaseTest.cs:14 | dotnet test | xunit | 3 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/Database/BankTransactionDatabaseTest.cs:14 | dotnet test | xunit | 3 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/Database/BucketDatabaseTest.cs:14 | dotnet test | xunit | 3 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/Database/BucketGroupDatabaseTest.cs:14 | dotnet test | xunit | 3 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/Database/BucketMovementDatabaseTest.cs:14 | dotnet test | xunit | 3 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/Database/BucketRuleSetDatabaseTest.cs:14 | dotnet test | xunit | 3 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/Database/BucketVersionDatabaseTest.cs:14 | dotnet test | xunit | 3 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/Database/BudgetedTransactionDatabaseTest.cs:14 | dotnet test | xunit | 3 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/Database/ImportProfileDatabaseTest.cs:14 | dotnet test | xunit | 3 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/Database/MappingRuleDatabaseTest.cs:14 | dotnet test | xunit | 3 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/Database/RecurringBankTransactionDatabaseTest.cs:14 | dotnet test | xunit | 3 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/PageViewModels/AccountPageViewModelTest.cs:12 | dotnet test | xunit | 2 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/PageViewModels/BucketPageViewModelTest.cs:15 | dotnet test | xunit | 11 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/PageViewModels/ImportPageViewModelTest.cs:17 | dotnet test | xunit | 11 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/PageViewModels/TransactionPageViewModelTest.cs:14 | dotnet test | xunit | 1 |
| OpenBudgeteer.Core.Test | OpenBudgeteer.Core.Test/Tests/PageViewModels/YearMonthSelectorViewModelTest.cs:13 | dotnet test | xunit | 4 |
| OpenBudgeteer.Blazor.Test | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:21 | dotnet test | xunit | 7 |

## 10. Routes and their callers

| module | method | path | from | caller | handler | how |
| --- | --- | --- | --- | --- | --- | --- |
| OpenBudgeteer.Blazor | GET | / |  | OpenBudgeteer.Blazor/Shared/NavMenu.razor:2 | OpenBudgeteer.Blazor/Pages/Index.razor |  |
| OpenBudgeteer.Blazor | GET | /account |  | OpenBudgeteer.Blazor/Shared/NavMenu.razor:5 | OpenBudgeteer.Blazor/Pages/Account.razor |  |
| OpenBudgeteer.Blazor | GET | /transaction |  | OpenBudgeteer.Blazor/Shared/NavMenu.razor:8 | OpenBudgeteer.Blazor/Pages/Transaction.razor |  |
| OpenBudgeteer.Blazor | GET | /bucket |  | OpenBudgeteer.Blazor/Shared/NavMenu.razor:11 | OpenBudgeteer.Blazor/Pages/Bucket.razor |  |
| OpenBudgeteer.Blazor | GET | /import |  | OpenBudgeteer.Blazor/Shared/NavMenu.razor:14 | OpenBudgeteer.Blazor/Pages/Import.razor |  |
| OpenBudgeteer.Blazor | GET | /report |  | OpenBudgeteer.Blazor/Shared/NavMenu.razor:17 | OpenBudgeteer.Blazor/Pages/Report.razor |  |
| OpenBudgeteer.Blazor | GET | /rules |  | OpenBudgeteer.Blazor/Shared/NavMenu.razor:20 | OpenBudgeteer.Blazor/Pages/Rules.razor |  |
| OpenBudgeteer.Blazor | GET | /dataconsistency |  | OpenBudgeteer.Blazor/Shared/NavMenu.razor:23 | OpenBudgeteer.Blazor/Pages/DataConsistency.razor |  |
| OpenBudgeteer.Blazor | GET | /settings |  | OpenBudgeteer.Blazor/Shared/NavMenu.razor:26 | OpenBudgeteer.Blazor/Pages/Settings.razor |  |
| OpenBudgeteer.Blazor | GET | /info |  | OpenBudgeteer.Blazor/Shared/NavMenu.razor:29 | OpenBudgeteer.Blazor/Pages/Info.razor |  |
| OpenBudgeteer.Blazor | GET | /login |  | OpenBudgeteer.Blazor/Shared/RedirectToLogin.razor:8 | OpenBudgeteer.Blazor/Pages/Login.razor | navigation with returnUrl |
| OpenBudgeteer.Blazor | GET | / |  | OpenBudgeteer.Blazor/Pages/Login.razor.cs:23 | OpenBudgeteer.Blazor/Pages/Index.razor | navigation when authentication is off |
| OpenBudgeteer.Blazor | GET | /login |  | OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs:38 | OpenBudgeteer.Blazor/Pages/Login.razor | LoginPath of the cookie, redirect of a request without a session |
| OpenBudgeteer.Blazor | GET | /login |  | OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs:40 | OpenBudgeteer.Blazor/Pages/Login.razor | AccessDeniedPath of the cookie |
| OpenBudgeteer.Blazor | GET | /login |  | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:43 | OpenBudgeteer.Blazor/Pages/Login.razor | redirect after wrong credentials |
| OpenBudgeteer.Blazor | GET | / |  | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:69 | OpenBudgeteer.Blazor/Pages/Index.razor | redirect after sign-in, to returnUrl or / by default |
| OpenBudgeteer.Blazor | GET | /login |  | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:73 | OpenBudgeteer.Blazor/Pages/Login.razor | redirect after an error |
| OpenBudgeteer.Blazor | GET | /login |  | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:87 | OpenBudgeteer.Blazor/Pages/Login.razor | redirect after the sign-out |
| OpenBudgeteer.Blazor | GET | /error |  | OpenBudgeteer.Blazor/Program.cs:61 | OpenBudgeteer.Blazor/Pages/Error.razor | exception handler outside development, the path is written /Error |
| OpenBudgeteer.Blazor | POST | /auth/login |  | OpenBudgeteer.Blazor/Pages/Login.razor:12 | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs::AuthenticationEndpoints.HandleLogin | HTML form |
| OpenBudgeteer.Blazor | POST | /auth/logout |  | OpenBudgeteer.Blazor/Shared/MainLayout.razor:71 | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs::AuthenticationEndpoints.HandleLogout | HTML form |
| OpenBudgeteer.Blazor | POST | /auth/login | OpenBudgeteer.Blazor.Test | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:67 | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs::AuthenticationEndpoints.HandleLogin | client of the test host |
| OpenBudgeteer.Blazor | POST | /auth/logout | OpenBudgeteer.Blazor.Test | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:107 | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs::AuthenticationEndpoints.HandleLogout | client of the test host |
| OpenBudgeteer.Blazor.Test | GET | /protected | OpenBudgeteer.Blazor.Test | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:92 | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:47 |  |
| OpenBudgeteer.Blazor.Test | GET | /protected | OpenBudgeteer.Blazor.Test | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:104 | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:47 |  |
| OpenBudgeteer.Blazor.Test | GET | /protected | OpenBudgeteer.Blazor.Test | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:111 | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:47 |  |
| OpenBudgeteer.Blazor.Test | GET | /protected | OpenBudgeteer.Blazor.Test | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:118 | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:47 |  |
| OpenBudgeteer.Blazor.Test | GET | /protected | OpenBudgeteer.Blazor.Test | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:122 | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:47 |  |
| OpenBudgeteer.Blazor.Test | GET | /protected | OpenBudgeteer.Blazor.Test | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:131 | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:47 |  |
| OpenBudgeteer.Blazor.Test | GET | /protected | OpenBudgeteer.Blazor.Test | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:138 | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:47 |  |
| OpenBudgeteer.Blazor.Test | GET | /protected | OpenBudgeteer.Blazor.Test | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:144 | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:47 |  |
| OpenBudgeteer.Blazor.Test | GET | /protected | OpenBudgeteer.Blazor.Test | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:152 | OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:47 |  |
| OpenBudgeteer.API | GET | /openapi/{documentName}/openapi.json |  | OpenBudgeteer.API/Program.cs:248 | OpenBudgeteer.API/Program.cs:245 | document of the Scalar page |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| mariadb, mysql, postgresql | TCP connection to the server and port, up to 10 attempts every 5 seconds, when the database options are first built | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:40 |
| mariadb, mysql | version of the server (ServerVersion.AutoDetect) | OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:60 |
| mariadb, mysql | every query and write of the data services, through Entity Framework Core | OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:61 |
| mariadb, mysql | SELECT 1 as the user, or as root when the root password is given | OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:73 |
| mariadb, mysql | creation of the user and of the database and grants, as root | OpenBudgeteer.Core.Data/Initialization/MariaDbDatabaseInitializer.cs:23 |
| postgresql | every query and write of the data services, through Entity Framework Core | OpenBudgeteer.Core.Data/Connection/PostgresConnector.cs:61 |
| postgresql | SELECT 1 as the user, or as postgres when the root password is given | OpenBudgeteer.Core.Data/Connection/PostgresConnector.cs:72 |
| postgresql | creation of the role and of the database and grants, as postgres | OpenBudgeteer.Core.Data/Initialization/PostgresDatabaseInitializer.cs:23 |
| redis | TCP connection to the server and port, up to 10 attempts every 5 seconds, at start | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:44 |
| redis | connection of StackExchange.Redis | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:34 |
| redis | read of a string | OpenBudgeteer.Blazor/Common/Services/RedisService.cs:26 |
| redis | read of a hash | OpenBudgeteer.Blazor/Common/Services/RedisService.cs:31 |
| redis | write of a string | OpenBudgeteer.Blazor/Common/Services/RedisService.cs:36 |
| redis | write of a hash | OpenBudgeteer.Blazor/Common/Services/RedisService.cs:44 |
| redis | deletion of a key | OpenBudgeteer.Blazor/Common/Services/RedisService.cs:49 |
| redis | existence of a key | OpenBudgeteer.Blazor/Common/Services/RedisService.cs:54 |
| redis | write of a string with an expiry | OpenBudgeteer.Blazor/Common/Services/RedisService.cs:59 |
| redis | new expiry of a key | OpenBudgeteer.Blazor/Common/Services/RedisService.cs:64 |
| redis | scan of the keys of a pattern | OpenBudgeteer.Blazor/Common/Services/RedisService.cs:76 |
| redis | deletion of the found keys, in groups of 100 | OpenBudgeteer.Blazor/Common/Services/RedisService.cs:80 |
| redis | deletion of the last found keys | OpenBudgeteer.Blazor/Common/Services/RedisService.cs:83 |
| Google Fonts | style sheet of Source Sans Pro, by the browser | OpenBudgeteer.Blazor/App.razor:12 |
| Google Fonts | style sheet of Roboto, by the browser | OpenBudgeteer.Blazor/App.razor:13 |
| docker-hub | login, before the push of the app image | .github/workflows/docker-image-pre-release.yml:31 |
| docker-hub | push of axelander/openbudgeteer:pre-release | .github/workflows/docker-image-pre-release.yml:43 |
| docker-hub | login, before the push of the API image | .github/workflows/docker-image-pre-release.yml:60 |
| docker-hub | push of axelander/openbudgeteer-api:pre-release | .github/workflows/docker-image-pre-release.yml:72 |
| docker-hub | login, before the push of the app image | .github/workflows/docker-image-release.yml:68 |
| docker-hub | push of axelander/openbudgeteer with the version, and latest for the highest version | .github/workflows/docker-image-release.yml:80 |
| docker-hub | login, before the push of the API image | .github/workflows/docker-image-release.yml:99 |
| docker-hub | push of axelander/openbudgeteer-api:latest | .github/workflows/docker-image-release.yml:111 |
| github | gh release view of the version | .github/workflows/docker-image-release.yml:136 |
| github | gh release create of the version | .github/workflows/docker-image-release.yml:143 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| budget/Account | relational table (MariaDB, MySQL or Postgres) | OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:8, OpenBudgeteer.Core.Data.Entities/Models/Account.cs:7, OpenBudgeteer.Core.Data.Postgres.Migrations/20230509101553_InitialCreate.cs:15 | entità | OpenBudgeteer.Core.Data.Repository/AccountRepository.cs::AccountRepository.Create, OpenBudgeteer.Core.Data.Repository/AccountRepository.cs::AccountRepository.Update, OpenBudgeteer.Core.Data.Repository/AccountRepository.cs::AccountRepository.Delete, OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs::DemoDataGenerator.GenerateDemoData | OpenBudgeteer.Core.Data.Repository/AccountRepository.cs::AccountRepository.All, OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs::BankTransactionRepository.AllWithIncludedEntities | `{"writes": ["OpenBudgeteer.Core.Data.Services/Generic/GenericAccountService.cs::GenericAccountService.CloseAccount", "OpenBudgeteer.Core.Data.Services/Generic/GenericBaseService.cs::GenericBaseService.Create"], "reads": ["OpenBudgeteer.Core.Data.Services/Generic/GenericAccountService.cs::GenericAccountService.GetActiveAccounts", "OpenBudgeteer.Core.Data.Services/Generic/GenericAccountService.cs::GenericAccountService.GetAll"]}` |
| budget/BankTransaction | relational table (MariaDB, MySQL or Postgres) | OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:9, OpenBudgeteer.Core.Data.Entities/Models/BankTransaction.cs:7, OpenBudgeteer.Core.Data.Postgres.Migrations/20230509101553_InitialCreate.cs:41 | entità | OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs::BankTransactionRepository.Create, OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs::BankTransactionRepository.CreateRange, OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs::BankTransactionRepository.Update, OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs::BankTransactionRepository.Delete, OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs::DemoDataGenerator.GenerateDemoData | OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs::BankTransactionRepository.All, OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs::BankTransactionRepository.AllWithIncludedEntities, OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs::BankTransactionRepository.ByIdWithIncludedEntities, OpenBudgeteer.Core.Data.Repository/BudgetedTransactionRepository.cs::BudgetedTransactionRepository.AllWithTransactions | `{"writes": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs::GenericBankTransactionService.ImportTransactions", "OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs::GenericBankTransactionService.Update", "OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs::GenericBankTransactionService.Delete", "OpenBudgeteer.Core.Data.Services/Generic/GenericBaseService.cs::GenericBaseService.Create", "OpenBudgeteer.Core.Data.Services/Generic/GenericRecurringBankTransactionService.cs::GenericRecurringBankTransactionService.CreatePendingBankTransactionAsync"], "reads": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs::GenericBankTransactionService.GetAll", "OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs::GenericBankTransactionService.GetFromAccount", "OpenBudgeteer.Core.Data.Services/Generic/GenericAccountService.cs::GenericAccountService.CloseAccount"]}` |
| budget/RecurringBankTransaction | relational table (MariaDB, MySQL or Postgres) | OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:10, OpenBudgeteer.Core.Data.Entities/Models/RecurringBankTransaction.cs:7, OpenBudgeteer.Core.Data.Postgres.Migrations/20230509101553_InitialCreate.cs:97 | entità | OpenBudgeteer.Core.Data.Repository/RecurringBankTransactionRepository.cs::RecurringBankTransactionRepository.Create, OpenBudgeteer.Core.Data.Repository/RecurringBankTransactionRepository.cs::RecurringBankTransactionRepository.Update, OpenBudgeteer.Core.Data.Repository/RecurringBankTransactionRepository.cs::RecurringBankTransactionRepository.Delete | OpenBudgeteer.Core.Data.Repository/RecurringBankTransactionRepository.cs::RecurringBankTransactionRepository.AllWithIncludedEntities, OpenBudgeteer.Core.Data.Repository/RecurringBankTransactionRepository.cs::RecurringBankTransactionRepository.ByIdWithIncludedEntities | `{"writes": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBaseService.cs::GenericBaseService.Create"], "reads": ["OpenBudgeteer.Core.Data.Services/Generic/GenericRecurringBankTransactionService.cs::GenericRecurringBankTransactionService.GetAllWithEntities", "OpenBudgeteer.Core.Data.Services/Generic/GenericRecurringBankTransactionService.cs::GenericRecurringBankTransactionService.GetPendingBankTransactionAsync"]}` |
| budget/Bucket | relational table (MariaDB, MySQL or Postgres) | OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:11, OpenBudgeteer.Core.Data.Entities/Models/Bucket.cs:8, OpenBudgeteer.Core.Data.Postgres.Migrations/20230509101553_InitialCreate.cs:121 | entità | OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.Create, OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.Update, OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.Delete, OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs::DemoDataGenerator.GenerateDemoData, OpenBudgeteer.Core.Data.Postgres.Migrations/20230509110446_InitialData.cs:17, OpenBudgeteer.Core.Data.MySql.Migrations/20200622121904_DefaultIncomeTransferBucket.cs:9 | OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.All, OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.AllWithVersions, OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.ByIdWithTransactions, OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.ByIdWithMovements, OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.ByIdWithVersions | `{"writes": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs::GenericBucketService.Create", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs::GenericBucketService.Update", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs::GenericBucketService.Close", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs::GenericBucketService.Delete"], "reads": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs::GenericBucketService.GetActiveBuckets", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs::GenericBucketService.GetFigures", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs::GenericBucketService.GetBalance", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs::GenericBucketService.GetInAndOut"]}` |
| budget/BucketGroup | relational table (MariaDB, MySQL or Postgres) | OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:12, OpenBudgeteer.Core.Data.Entities/Models/BucketGroup.cs:7, OpenBudgeteer.Core.Data.Postgres.Migrations/20230509101553_InitialCreate.cs:28 | entità | OpenBudgeteer.Core.Data.Repository/BucketGroupRepository.cs::BucketGroupRepository.Create, OpenBudgeteer.Core.Data.Repository/BucketGroupRepository.cs::BucketGroupRepository.Update, OpenBudgeteer.Core.Data.Repository/BucketGroupRepository.cs::BucketGroupRepository.Delete, OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs::DemoDataGenerator.GenerateDemoData, OpenBudgeteer.Core.Data.Postgres.Migrations/20230509110446_InitialData.cs:13, OpenBudgeteer.Core.Data.MySql.Migrations/20230211161733_GuidKeys.cs:209 | OpenBudgeteer.Core.Data.Repository/BucketGroupRepository.cs::BucketGroupRepository.AllWithIncludedEntities, OpenBudgeteer.Core.Data.Repository/BucketGroupRepository.cs::BucketGroupRepository.ByIdWithIncludedEntities | `{"writes": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs::GenericBucketGroupService.Create", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs::GenericBucketGroupService.Update", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs::GenericBucketGroupService.Delete", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs::GenericBucketGroupService.Move"], "reads": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs::GenericBucketGroupService.GetAll", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketGroupService.cs::GenericBucketGroupService.GetAllFull"]}` |
| budget/BucketMovement | relational table (MariaDB, MySQL or Postgres) | OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:13, OpenBudgeteer.Core.Data.Entities/Models/BucketMovement.cs:8, OpenBudgeteer.Core.Data.Postgres.Migrations/20230509101553_InitialCreate.cs:144 | entità | OpenBudgeteer.Core.Data.Repository/BucketMovementRepository.cs::BucketMovementRepository.Create, OpenBudgeteer.Core.Data.Repository/BucketMovementRepository.cs::BucketMovementRepository.Update, OpenBudgeteer.Core.Data.Repository/BucketMovementRepository.cs::BucketMovementRepository.Delete, OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs::DemoDataGenerator.GenerateDemoData | OpenBudgeteer.Core.Data.Repository/BucketMovementRepository.cs::BucketMovementRepository.All, OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.ByIdWithMovements | `{"writes": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs::GenericBucketService.CreateMovement", "OpenBudgeteer.Core.Data.Services/Generic/GenericBaseService.cs::GenericBaseService.Create"], "reads": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBucketMovementService.cs::GenericBucketMovementService.GetAll", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketMovementService.cs::GenericBucketMovementService.GetAllFromBucket"]}` |
| budget/BucketVersion | relational table (MariaDB, MySQL or Postgres) | OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:14, OpenBudgeteer.Core.Data.Entities/Models/BucketVersion.cs:8, OpenBudgeteer.Core.Data.Postgres.Migrations/20230509101553_InitialCreate.cs:184 | entità | OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.Create, OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.Update, OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.Delete, OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs::DemoDataGenerator.GenerateDemoData, OpenBudgeteer.Core.Data.Postgres.Migrations/20231111133900_AddSystemBucketVersion.cs:14, OpenBudgeteer.Core.Data.MySql.Migrations/20231111132532_AddSystemBucketVersion.cs:14 | OpenBudgeteer.Core.Data.Repository/BucketVersionRepository.cs::BucketVersionRepository.All, OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.AllWithVersions, OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.ByIdWithVersions | `{"writes": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs::GenericBucketService.Create", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs::GenericBucketService.Update"], "reads": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs::GenericBucketService.GetLatestVersion"]}` |
| budget/BudgetedTransaction | relational table (MariaDB, MySQL or Postgres) | OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:15, OpenBudgeteer.Core.Data.Entities/Models/BudgetedTransaction.cs:8, OpenBudgeteer.Core.Data.Postgres.Migrations/20230509101553_InitialCreate.cs:209 | entità | OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs::BankTransactionRepository.Create, OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs::BankTransactionRepository.Update, OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs::BankTransactionRepository.Delete, OpenBudgeteer.Core.Data.Repository/BudgetedTransactionRepository.cs::BudgetedTransactionRepository.DeleteRange, OpenBudgeteer.Core.Data/Initialization/DemoDataGenerator.cs::DemoDataGenerator.GenerateDemoData | OpenBudgeteer.Core.Data.Repository/BudgetedTransactionRepository.cs::BudgetedTransactionRepository.All, OpenBudgeteer.Core.Data.Repository/BudgetedTransactionRepository.cs::BudgetedTransactionRepository.AllWithTransactions, OpenBudgeteer.Core.Data.Repository/BucketRepository.cs::BucketRepository.ByIdWithTransactions, OpenBudgeteer.Core.Data.Repository/BankTransactionRepository.cs::BankTransactionRepository.ByIdWithIncludedEntities | `{"writes": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBankTransactionService.cs::GenericBankTransactionService.Update"], "reads": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBudgetedTransactionService.cs::GenericBudgetedTransactionService.GetAllFromTransaction", "OpenBudgeteer.Core.Data.Services/Generic/GenericBudgetedTransactionService.cs::GenericBudgetedTransactionService.GetAllFromBucket", "OpenBudgeteer.Core.Data.Services/Generic/GenericBudgetedTransactionService.cs::GenericBudgetedTransactionService.GetAllNonTransfer"]}` |
| budget/ImportProfile | relational table (MariaDB, MySQL or Postgres) | OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:16, OpenBudgeteer.Core.Data.Entities/Models/ImportProfile.cs:7, OpenBudgeteer.Core.Data.Postgres.Migrations/20230509101553_InitialCreate.cs:63 | entità | OpenBudgeteer.Core.Data.Repository/ImportProfileRepository.cs::ImportProfileRepository.Create, OpenBudgeteer.Core.Data.Repository/ImportProfileRepository.cs::ImportProfileRepository.Update, OpenBudgeteer.Core.Data.Repository/ImportProfileRepository.cs::ImportProfileRepository.Delete | OpenBudgeteer.Core.Data.Repository/ImportProfileRepository.cs::ImportProfileRepository.All | `{"writes": ["OpenBudgeteer.Core.Data.Services/Generic/GenericImportProfileService.cs::GenericImportProfileService.Create", "OpenBudgeteer.Core.Data.Services/Generic/GenericImportProfileService.cs::GenericImportProfileService.Update", "OpenBudgeteer.Core.Data.Services/Generic/GenericBaseService.cs::GenericBaseService.Delete"], "reads": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBaseService.cs::GenericBaseService.GetAll"]}` |
| budget/BucketRuleSet | relational table (MariaDB, MySQL or Postgres) | OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:17, OpenBudgeteer.Core.Data.Entities/Models/BucketRuleSet.cs:7, OpenBudgeteer.Core.Data.Postgres.Migrations/20230509101553_InitialCreate.cs:164 | entità | OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs::BucketRuleSetRepository.Create, OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs::BucketRuleSetRepository.Update, OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs::BucketRuleSetRepository.Delete, OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs::BucketRuleSetRepository.DeleteRange | OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs::BucketRuleSetRepository.All, OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs::BucketRuleSetRepository.AllWithIncludedEntities, OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs::BucketRuleSetRepository.ByIdWithIncludedEntities | `{"writes": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs::GenericBucketRuleSetService.Update", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs::GenericBucketRuleSetService.Delete", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketService.cs::GenericBucketService.Delete", "OpenBudgeteer.Core.Data.Services/Generic/GenericBaseService.cs::GenericBaseService.Create"], "reads": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs::GenericBucketRuleSetService.GetAll"]}` |
| budget/MappingRule | relational table (MariaDB, MySQL or Postgres) | OpenBudgeteer.Core.Data.Entities/DatabaseContext.cs:18, OpenBudgeteer.Core.Data.Entities/Models/MappingRule.cs:8, OpenBudgeteer.Core.Data.Postgres.Migrations/20230509101553_InitialCreate.cs:235 | entità | OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs::BucketRuleSetRepository.Create, OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs::BucketRuleSetRepository.Update, OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs::BucketRuleSetRepository.Delete, OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs::BucketRuleSetRepository.DeleteRange, OpenBudgeteer.Core.Data.Repository/MappingRuleRepository.cs::MappingRuleRepository.DeleteRange | OpenBudgeteer.Core.Data.Repository/MappingRuleRepository.cs::MappingRuleRepository.All, OpenBudgeteer.Core.Data.Repository/MappingRuleRepository.cs::MappingRuleRepository.AllWithIncludedEntities, OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs::BucketRuleSetRepository.AllWithIncludedEntities, OpenBudgeteer.Core.Data.Repository/BucketRuleSetRepository.cs::BucketRuleSetRepository.ByIdWithIncludedEntities | `{"writes": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs::GenericBucketRuleSetService.Update", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs::GenericBucketRuleSetService.Delete"], "reads": ["OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs::GenericBucketRuleSetService.GetMappingRules", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs::GenericBucketRuleSetService.GetAll", "OpenBudgeteer.Core.Data.Services/Generic/GenericBucketRuleSetService.cs::GenericBucketRuleSetService.Get"]}` |
| redis/auth:session | Redis string with an expiry, JSON of user name and dates, one key per session | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:18 | entità | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs::AppAuthenticationService.CreateSessionAsync, OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs::AppAuthenticationService.RefreshSessionAsync, OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs::AppAuthenticationService.RemoveSessionAsync, OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs::AppAuthenticationService.RemoveAllSessionsAsync | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs::AppAuthenticationService.ValidateSessionAsync |  |
| redis/auth:password_hash | Redis string | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:19 | entità | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs::AppAuthenticationService.GetPasswordHashAsync | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs::AppAuthenticationService.GetPasswordHashAsync |  |
| redis/app settings | seven Redis strings: HomePage:TopCount, Transaction:PageSize and five ReportPage counts | OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs:23, OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs:24, OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs:29 | entità | OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs::AppSettingService.ApplySettingsAsync, OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs::AppSettingService.ResetSettingsAsync | OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs::AppSettingService.GetSettingsAsync |  |
| redis/Theme | Redis string Theme:IsDarkMode and hashes Theme:PaletteLight and Theme:PaletteDark | OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs:19, OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs:20, OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs:21 | entità | OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs::MudThemeService.ApplyThemeAsync, OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs::MudThemeService.ResetThemeAsync | OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs::MudThemeService.GetThemeAsync |  |
| memory/CurrentSettings | property of a singleton, copy of the settings in Redis | OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs:19 | entità | OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs::AppSettingService.InitializeAsync, OpenBudgeteer.Blazor/Common/Services/AppSettingService.cs::AppSettingService.ApplySettingsAsync | OpenBudgeteer.Blazor/Pages/Index.razor.cs:23, OpenBudgeteer.Blazor/ViewModels/ApexReportViewModel.cs:46, OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor:38, OpenBudgeteer.Blazor/Shared/Dialog/TransactionDialog.razor:26 |  |
| memory/CurrentThemeSetting | property of a singleton, copy of the theme in Redis | OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs:13 | entità | OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs::MudThemeService.InitializeAsync, OpenBudgeteer.Blazor/Common/Services/MudThemeService.cs::MudThemeService.ApplyThemeAsync | OpenBudgeteer.Blazor/Shared/MainLayout.razor:10, OpenBudgeteer.Blazor/Shared/LoginLayout.razor:4, OpenBudgeteer.Blazor/Pages/Login.razor.cs:18, OpenBudgeteer.Blazor/Pages/Report.razor.cs:58, OpenBudgeteer.Blazor/Shared/Dialog/BucketDetailsDialog.razor:260 |  |
| cookies/OpenBudgeteer.Auth | encrypted authentication cookie with the user name and the session identifier | OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs:32 | entità | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs::AuthenticationEndpoints.HandleLogin, OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs::AuthenticationEndpoints.HandleLogout, OpenBudgeteer.Blazor/Common/Services/SessionValidatingCookieEvents.cs::SessionValidatingCookieEvents.ValidatePrincipal | OpenBudgeteer.Blazor/Common/Services/SessionValidatingCookieEvents.cs::SessionValidatingCookieEvents.ValidatePrincipal, OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs::AuthenticationEndpoints.HandleLogout |  |
| file/.env | optional file of values, not in the repository | OpenBudgeteer.Blazor/Program.cs:24 | filesystem |  | OpenBudgeteer.Blazor/Program.cs:24 |  |

## 13. Configuration

| declared_in | key | reads | secret | note |
| --- | --- | --- | --- | --- |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:11, examples/example.env:1, examples/compose-mariadb.yaml:16, examples/compose-mysql.yaml:16, examples/compose-postgres.yaml:16, .github/workflows/test.yml:56 | CONNECTION_PROVIDER | OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:16 |  |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:5, examples/example.env:2, examples/compose-mariadb.yaml:17, examples/compose-mysql.yaml:17, examples/compose-postgres.yaml:17, .github/workflows/test.yml:57 | CONNECTION_SERVER | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:22 |  |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:6, examples/example.env:3, examples/compose-mariadb.yaml:18, examples/compose-mysql.yaml:18, .github/workflows/test.yml:58 | CONNECTION_PORT | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:23 |  |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:7, examples/example.env:4, examples/compose-mariadb.yaml:19, examples/compose-mysql.yaml:19, examples/compose-postgres.yaml:18, .github/workflows/test.yml:61 | CONNECTION_DATABASE | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:24 |  |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:8, examples/example.env:5, examples/compose-mariadb.yaml:20, examples/compose-mysql.yaml:20, examples/compose-postgres.yaml:19, .github/workflows/test.yml:59 | CONNECTION_USER | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:25 |  |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:9, examples/example.env:6, examples/compose-mariadb.yaml:21, examples/compose-mysql.yaml:21, examples/compose-postgres.yaml:20, .github/workflows/test.yml:60 | CONNECTION_PASSWORD | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:26 | yes |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:10, examples/example.env:7, examples/compose-mariadb.yaml:22, examples/compose-mysql.yaml:22 | CONNECTION_ROOT_PASSWORD | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:27, OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:50 | yes |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:13, examples/example.env:9 | CONNECTION_REDIS_SERVER | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:16 |  |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:14, examples/example.env:10 | CONNECTION_REDIS_PORT | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:17 |  |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:15, examples/example.env:11 | CONNECTION_REDIS_USER | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:18 |  |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:16, examples/example.env:12 | CONNECTION_REDIS_PASSWORD | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:19 | yes |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:17, examples/example.env:13 | CONNECTION_REDIS_PREFIX | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:20 |  |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:19, examples/example.env:15, examples/compose-mariadb.yaml:23, examples/compose-mysql.yaml:23, examples/compose-postgres.yaml:21 | APPSETTINGS_CULTURE | OpenBudgeteer.Blazor/Program.cs:69 |  |  |
| examples/compose-mariadb.yaml:24, examples/compose-mysql.yaml:24, examples/compose-postgres.yaml:22 | APPSETTINGS_THEME |  |  | no code reads it: the constant of that name holds APPSETTINGS_CULTURE and is not used |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:22, examples/example.env:16 | APPSETTINGS_AUTH_ENABLED | OpenBudgeteer.Blazor/Program.cs:78, OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs:19, OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:33, OpenBudgeteer.Blazor/Shared/MainLayout.razor:66 |  |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:23, examples/example.env:17 | APPSETTINGS_AUTH_USERNAME | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:40, OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:97, OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:165 |  |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:24, examples/example.env:18 | APPSETTINGS_AUTH_PASSWORD | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:166 | yes |  |
| OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:25, examples/example.env:19 | APPSETTINGS_AUTH_SESSION_DAYS | OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs:23, OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:55, OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:75, OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:114 |  |  |
| OpenBudgeteer.Blazor/Common/Services/DatabaseMigratorService.cs:16 | APPSETTINGS_DEMO_DATA | OpenBudgeteer.Blazor/Common/Services/DatabaseMigratorService.cs:29 |  |  |
| OpenBudgeteer.Blazor/appsettings.json:4, OpenBudgeteer.Blazor/Properties/launchSettings.json:23, OpenBudgeteer.Core.Data/ConfigurationKeyConstants.cs:32 | Logging:LogLevel:Default | OpenBudgeteer.Blazor/Program.cs:39 |  |  |
| OpenBudgeteer.Blazor/appsettings.json:9 | AllowedHosts |  |  |  |
| OpenBudgeteer.Blazor/Properties/launchSettings.json:15, OpenBudgeteer.Blazor/Properties/launchSettings.json:22, OpenBudgeteer.API/Properties/launchSettings.json:17, OpenBudgeteer.API/Properties/launchSettings.json:27, OpenBudgeteer.API/Properties/launchSettings.json:34 | ASPNETCORE_ENVIRONMENT | OpenBudgeteer.Blazor/Program.cs:59 |  |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | runner | scope | needs | before | note | in_daodan | targets | shell | surface | port | port_in | configured_in | whole_system | ports | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | OpenBudgeteer.Core.Test |  | . | dotnet, test, OpenBudgeteer.Core.Test | ci | dichiarato | .github/workflows/test.yml:62 | dotnet test OpenBudgeteer.Core.Test | Runs the xUnit tests of the repositories and of the view models. | xunit | unit | `{"services": [{"name": "MariaDB", "at": ".github/workflows/test.yml:24"}], "tools": [{"name": "dotnet 10.0.x", "at": ".github/workflows/test.yml:44"}]}` | `[{"root": ".", "argv": ["dotnet", "restore", "OpenBudgeteer.Blazor"], "declared_in": ".github/workflows/test.yml:49"}, {"root": ".", "argv": ["dotnet", "build", "OpenBudgeteer.Blazor", "--configuration", "Release", "--no-restore"], "declared_in": ".github/workflows/test.yml:52"}]` | The workflow starts MariaDB and sets six CONNECTION_ variables, but the code that read them is commented out (OpenBudgeteer.Core.Test/Tests/Database/BaseDatabaseTest.cs:13): the tests use an in-memory database and mocks, so the service and the variables are not needed. | not measured | OpenBudgeteer.Core, OpenBudgeteer.Core.Data.Repository |  |  |  |  |  |  |  |  |
| tests | OpenBudgeteer.Blazor.Test |  | . | dotnet, test, OpenBudgeteer.Blazor.Test | ci | dichiarato | .github/workflows/test.yml:65 | dotnet test OpenBudgeteer.Blazor.Test | Runs the xUnit tests of login, logout and sessions on a test host. | xunit | integration | `{"tools": [{"name": "dotnet 10.0.x", "at": ".github/workflows/test.yml:44"}]}` | `[{"root": ".", "argv": ["dotnet", "restore", "OpenBudgeteer.Blazor"], "declared_in": ".github/workflows/test.yml:49"}, {"root": ".", "argv": ["dotnet", "build", "OpenBudgeteer.Blazor", "--configuration", "Release", "--no-restore"], "declared_in": ".github/workflows/test.yml:52"}]` | Redis is replaced by a class in memory; no database is used. | not measured | OpenBudgeteer.Blazor |  |  |  |  |  |  |  |  |
| prepares | OpenBudgeteer.Blazor |  | . | dotnet, restore, OpenBudgeteer.Blazor | ci | dichiarato | .github/workflows/test.yml:49 | dotnet restore OpenBudgeteer.Blazor | Installs the packages of the web app and of the projects it refers to. |  |  | `{"tools": [{"name": "dotnet 10.0.x", "at": ".github/workflows/test.yml:44"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | OpenBudgeteer.Blazor |  | . | dotnet, restore, -a, $TARGETARCH | project | dichiarato | Dockerfile:13 | dotnet restore -a $TARGETARCH | Installs the packages of the twelve projects of the solution, in the image build of the web app. |  |  | `{"env": [{"name": "TARGETARCH", "at": "Dockerfile:9"}], "tools": [{"name": "dotnet sdk 10.0", "at": "Dockerfile:8"}]}` |  |  | not measured | OpenBudgeteer.Blazor, OpenBudgeteer.API, OpenBudgeteer.Core, OpenBudgeteer.Core.Data, OpenBudgeteer.Core.Data.Contracts, OpenBudgeteer.Core.Data.Entities, OpenBudgeteer.Core.Data.Repository, OpenBudgeteer.Core.Data.Services, OpenBudgeteer.Core.Data.MySql.Migrations, OpenBudgeteer.Core.Data.Postgres.Migrations, OpenBudgeteer.Core.Test, OpenBudgeteer.Blazor.Test | yes |  |  |  |  |  |  |  |
| prepares | OpenBudgeteer.API |  | . | dotnet, restore, -a, $TARGETARCH | project | dichiarato | API.Dockerfile:13 | dotnet restore -a $TARGETARCH | Installs the packages of the twelve projects of the solution, in the image build of the API. |  |  | `{"env": [{"name": "TARGETARCH", "at": "API.Dockerfile:9"}], "tools": [{"name": "dotnet sdk 10.0", "at": "API.Dockerfile:8"}]}` |  |  | not measured | OpenBudgeteer.Blazor, OpenBudgeteer.API, OpenBudgeteer.Core, OpenBudgeteer.Core.Data, OpenBudgeteer.Core.Data.Contracts, OpenBudgeteer.Core.Data.Entities, OpenBudgeteer.Core.Data.Repository, OpenBudgeteer.Core.Data.Services, OpenBudgeteer.Core.Data.MySql.Migrations, OpenBudgeteer.Core.Data.Postgres.Migrations, OpenBudgeteer.Core.Test, OpenBudgeteer.Blazor.Test | yes |  |  |  |  |  |  |  |
| prepares | OpenBudgeteer.API |  | . | apk, add, --no-cache, icu-libs, icu-data-full | project | dichiarato | API.Dockerfile:6 | apk add --no-cache icu-libs icu-data-full | Installs the globalization libraries in the image of the API. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | OpenBudgeteer.Blazor |  | . | dotnet, build, OpenBudgeteer.Blazor, --configuration, Release, --no-restore | ci | dichiarato | .github/workflows/test.yml:52 | dotnet build OpenBudgeteer.Blazor --configuration Release --no-restore | Builds the web app and the projects it refers to. |  |  | `{"tools": [{"name": "dotnet 10.0.x", "at": ".github/workflows/test.yml:44"}]}` | `[{"root": ".", "argv": ["dotnet", "restore", "OpenBudgeteer.Blazor"], "declared_in": ".github/workflows/test.yml:49"}]` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | OpenBudgeteer.Blazor |  | OpenBudgeteer.Blazor | dotnet, publish, OpenBudgeteer.Blazor.csproj, --no-self-contained, -c, Release, -a, $TARGETARCH, -o, /app/publish | project | dichiarato | Dockerfile:15 | dotnet publish "OpenBudgeteer.Blazor.csproj" | Publishes the web app for its image. |  |  | `{"env": [{"name": "TARGETARCH", "at": "Dockerfile:9"}], "tools": [{"name": "dotnet sdk 10.0", "at": "Dockerfile:8"}]}` | `[{"root": ".", "argv": ["dotnet", "restore", "-a", "$TARGETARCH"], "declared_in": "Dockerfile:13"}]` |  | not measured |  | yes |  |  |  |  |  |  |  |
| builds | OpenBudgeteer.API |  | OpenBudgeteer.API | dotnet, publish, OpenBudgeteer.API.csproj, --no-self-contained, -c, Release, -a, $TARGETARCH, -o, /api/publish | project | dichiarato | API.Dockerfile:15 | dotnet publish "OpenBudgeteer.API.csproj" | Publishes the API for its image. |  |  | `{"env": [{"name": "TARGETARCH", "at": "API.Dockerfile:9"}], "tools": [{"name": "dotnet sdk 10.0", "at": "API.Dockerfile:8"}]}` | `[{"root": ".", "argv": ["dotnet", "restore", "-a", "$TARGETARCH"], "declared_in": "API.Dockerfile:13"}]` |  | not measured |  | yes |  |  |  |  |  |  |  |
| starts | OpenBudgeteer.Blazor | Web app | . | dotnet, OpenBudgeteer.dll | project | dichiarato | Dockerfile:20 | "dotnet", "OpenBudgeteer.dll" | Starts the published web app in its image. |  |  | `{"services": [{"name": "MariaDB, MySQL or Postgres", "at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:44"}, {"name": "Redis", "at": "OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:23"}], "env": [{"name": "CONNECTION_PROVIDER", "at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:17"}], "files": [{"name": "published web app", "at": "Dockerfile:19"}]}` | `[{"root": "OpenBudgeteer.Blazor", "argv": ["dotnet", "publish", "OpenBudgeteer.Blazor.csproj", "--no-self-contained", "-c", "Release", "-a", "$TARGETARCH", "-o", "/app/publish"], "declared_in": "Dockerfile:15"}]` | Runs in /app of the image. The start migrates the database. The image also exposes 8081, for which no file configures HTTPS. | not measured |  |  | web | 8080 | Dockerfile:5 |  |  |  |  |
| starts | OpenBudgeteer.Blazor | Web app | OpenBudgeteer.Blazor | dotnet, run | convention | dichiarato | OpenBudgeteer.Blazor/OpenBudgeteer.Blazor.csproj:1 | Microsoft.NET.Sdk.Web | Starts the web app from source with the launch profile OpenBudgeteer.Blazor, on HTTPS 5001 and HTTP 5000. |  |  | `{"services": [{"name": "MariaDB, MySQL or Postgres", "at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:44"}, {"name": "Redis", "at": "OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:23"}], "env": [{"name": "CONNECTION_PROVIDER", "at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:17"}], "tools": [{"name": "dotnet sdk 10.0", "at": "OpenBudgeteer.Blazor/OpenBudgeteer.Blazor.csproj:4"}]}` |  | The first launch profile with commandName Project is the one dotnet run takes. A .env file found upwards from the working folder also gives the variables (OpenBudgeteer.Blazor/Program.cs:24). The start migrates the database. | not measured |  |  | web | 5000 | OpenBudgeteer.Blazor/Properties/launchSettings.json:25 | OpenBudgeteer.Blazor/Properties/launchSettings.json:18 |  |  |  |
| starts | OpenBudgeteer.API | OpenBudgeteer API reference | . | dotnet, OpenBudgeteer.API.dll | project | dichiarato | API.Dockerfile:20 | "dotnet", "OpenBudgeteer.API.dll" | Starts the published API in its image. |  |  | `{"services": [{"name": "MariaDB, MySQL or Postgres", "at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:44"}], "env": [{"name": "CONNECTION_PROVIDER", "at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:17"}], "files": [{"name": "published API", "at": "API.Dockerfile:19"}]}` | `[{"root": "OpenBudgeteer.API", "argv": ["dotnet", "publish", "OpenBudgeteer.API.csproj", "--no-self-contained", "-c", "Release", "-a", "$TARGETARCH", "-o", "/api/publish"], "declared_in": "API.Dockerfile:15"}]` | Runs in /api of the image. The API never migrates the database: the web app must have started once on it. It has no login and does not use Redis. | not measured |  |  |  |  |  |  |  |  |  |
| starts | OpenBudgeteer.API | OpenBudgeteer API reference | OpenBudgeteer.API | dotnet, run | convention | dichiarato | OpenBudgeteer.API/OpenBudgeteer.API.csproj:1 | Microsoft.NET.Sdk.Web | Starts the API from source with the launch profile http. |  |  | `{"services": [{"name": "MariaDB, MySQL or Postgres", "at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:44"}], "env": [{"name": "CONNECTION_PROVIDER", "at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:17"}], "tools": [{"name": "dotnet sdk 10.0", "at": "OpenBudgeteer.API/OpenBudgeteer.API.csproj:4"}]}` |  | The database is chosen by CONNECTION_PROVIDER as for the web app: mariadb, mysql, postgres or postgresql. The API reads no .env file and never migrates the database. | not measured |  |  |  | 5243 | OpenBudgeteer.API/Properties/launchSettings.json:15 | OpenBudgeteer.API/Properties/launchSettings.json:11 |  |  |  |
| starts |  | Web app | . | docker, compose, -f, examples/compose-mariadb.yaml, up | convention | dichiarato | examples/compose-mariadb.yaml:10 | openbudgeteer: | Starts the web app with MariaDB and phpMyAdmin. |  |  | `{"services": [{"name": "Redis", "at": "OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:23"}], "files": [{"name": "image openbudgeteer:pre-release", "at": "examples/compose-mariadb.yaml:11"}, {"name": "external network app-global", "at": "examples/compose-mariadb.yaml:5"}], "tools": [{"name": "docker compose", "at": "examples/compose-mariadb.yaml:1"}]}` |  | The file has no Redis and maps 8081 to port 80 of the container while the image exposes 8080; the API is not part of it. See the gaps. | not measured |  |  | web | 8081 | examples/compose-mariadb.yaml:14 |  | yes | `[{"service": "openbudgeteer", "port": 8081, "port_in": "examples/compose-mariadb.yaml:14"}, {"service": "phpmyadmin", "port": 8080, "port_in": "examples/compose-mariadb.yaml:47"}]` |  |
| starts |  | Web app | . | docker, compose, -f, examples/compose-mysql.yaml, up | convention | dichiarato | examples/compose-mysql.yaml:10 | openbudgeteer: | Starts the web app with MySQL and phpMyAdmin. |  |  | `{"services": [{"name": "Redis", "at": "OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:23"}], "files": [{"name": "image openbudgeteer:pre-release", "at": "examples/compose-mysql.yaml:11"}, {"name": "external network app-global", "at": "examples/compose-mysql.yaml:5"}], "tools": [{"name": "docker compose", "at": "examples/compose-mysql.yaml:1"}]}` |  | The file has no Redis and maps 8081 to port 80 of the container while the image exposes 8080; the API is not part of it. See the gaps. | not measured |  |  | web | 8081 | examples/compose-mysql.yaml:14 |  | yes | `[{"service": "openbudgeteer", "port": 8081, "port_in": "examples/compose-mysql.yaml:14"}, {"service": "phpmyadmin", "port": 8080, "port_in": "examples/compose-mysql.yaml:47"}]` |  |
| starts |  | Web app | . | docker, compose, -f, examples/compose-postgres.yaml, up | convention | dichiarato | examples/compose-postgres.yaml:10 | openbudgeteer: | Starts the web app with PostgreSQL and Adminer. |  |  | `{"services": [{"name": "Redis", "at": "OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:23"}], "files": [{"name": "image openbudgeteer:pre-release", "at": "examples/compose-postgres.yaml:11"}, {"name": "external network app-global", "at": "examples/compose-postgres.yaml:5"}], "tools": [{"name": "docker compose", "at": "examples/compose-postgres.yaml:1"}]}` |  | The file has no Redis and maps 8081 to port 80 of the container while the image exposes 8080; the API is not part of it. See the gaps. | not measured |  |  | web | 8081 | examples/compose-postgres.yaml:14 |  | yes | `[{"service": "openbudgeteer", "port": 8081, "port_in": "examples/compose-postgres.yaml:14"}, {"service": "adminer", "port": 8080, "port_in": "examples/compose-postgres.yaml:47"}]` |  |
| debug | OpenBudgeteer.Blazor | Web app | OpenBudgeteer.Blazor |  | project | dichiarato | OpenBudgeteer.Blazor/Properties/launchSettings.json:18 | "OpenBudgeteer.Blazor": { | Launch profile of an editor that runs the web app from source. |  |  |  |  |  | not measured |  |  | web | 5000 | OpenBudgeteer.Blazor/Properties/launchSettings.json:25 |  |  |  | `{"tool": "launchSettings.json", "type": "Project", "request": "OpenBudgeteer.Blazor"}` |
| debug | OpenBudgeteer.Blazor | Web app | OpenBudgeteer.Blazor |  | project | dichiarato | OpenBudgeteer.Blazor/Properties/launchSettings.json:11 | "IIS Express": { | Launch profile of an editor that runs the web app under IIS Express, on Windows. |  |  |  |  |  | not measured |  |  | web | 53450 | OpenBudgeteer.Blazor/Properties/launchSettings.json:6 |  |  |  | `{"tool": "launchSettings.json", "type": "IISExpress", "request": "IIS Express"}` |
| debug | OpenBudgeteer.Blazor | Web app | OpenBudgeteer.Blazor |  | project | dichiarato | OpenBudgeteer.Blazor/Properties/launchSettings.json:27 | "Docker": { | Launch profile of an editor that runs the web app in a container, with every port published. |  |  |  |  |  | not measured |  |  | web |  |  |  |  |  | `{"tool": "launchSettings.json", "type": "Docker", "request": "Docker"}` |
| debug | OpenBudgeteer.API | OpenBudgeteer API reference | OpenBudgeteer.API |  | project | dichiarato | OpenBudgeteer.API/Properties/launchSettings.json:11 | "http": { | Launch profile of an editor that runs the API from source on HTTP. |  |  |  |  |  | not measured |  |  |  | 5243 | OpenBudgeteer.API/Properties/launchSettings.json:15 |  |  |  | `{"tool": "launchSettings.json", "type": "Project", "request": "http"}` |
| debug | OpenBudgeteer.API | OpenBudgeteer API reference | OpenBudgeteer.API |  | project | dichiarato | OpenBudgeteer.API/Properties/launchSettings.json:20 | "https": { | Launch profile of an editor that runs the API from source on HTTPS and opens its reference. |  |  |  |  |  | not measured |  |  |  | 7070 | OpenBudgeteer.API/Properties/launchSettings.json:25 |  |  |  | `{"tool": "launchSettings.json", "type": "Project", "request": "https"}` |
| debug | OpenBudgeteer.API | OpenBudgeteer API reference | OpenBudgeteer.API |  | project | dichiarato | OpenBudgeteer.API/Properties/launchSettings.json:30 | "IIS Express": { | Launch profile of an editor that runs the API under IIS Express, on Windows. |  |  |  |  |  | not measured |  |  |  | 27997 | OpenBudgeteer.API/Properties/launchSettings.json:6 |  |  |  | `{"tool": "launchSettings.json", "type": "IISExpress", "request": "IIS Express"}` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | env | port | port_in | rests_on | needs | in_daodan | whole_system | ports | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | OpenBudgeteer.Blazor | Web app | OpenBudgeteer.Blazor | dotnet, run | proposal | proposto | Starts the web app from source on MariaDB. | The provider is the only variable without a default; server, port 3306, database and user have one, and Redis is looked for on localhost 6379. | web | `{"CONNECTION_PROVIDER": "mariadb"}` | 5000 | OpenBudgeteer.Blazor/Properties/launchSettings.json:25 | OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:22, OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:17, OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:16, OpenBudgeteer.Blazor/Properties/launchSettings.json:25 | `{"services": [{"name": "MariaDB", "at": "OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:16"}, {"name": "Redis", "at": "OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:16"}], "env": [{"name": "CONNECTION_PROVIDER", "at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:16"}, {"name": "CONNECTION_PASSWORD", "at": "OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:26"}]}` | not measured |  |  |  |
| starts | OpenBudgeteer.Blazor | Web app | OpenBudgeteer.Blazor | dotnet, run | proposal | proposto | Starts the web app from source on MySQL. | The provider mysql takes the same connector as mariadb, with the same defaults. | web | `{"CONNECTION_PROVIDER": "mysql"}` | 5000 | OpenBudgeteer.Blazor/Properties/launchSettings.json:25 | OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:23, OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:17, OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:16, OpenBudgeteer.Blazor/Properties/launchSettings.json:25 | `{"services": [{"name": "MySQL", "at": "OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:16"}, {"name": "Redis", "at": "OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:16"}], "env": [{"name": "CONNECTION_PROVIDER", "at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:16"}, {"name": "CONNECTION_PASSWORD", "at": "OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:26"}]}` | not measured |  |  |  |
| starts | OpenBudgeteer.Blazor | Web app | OpenBudgeteer.Blazor | dotnet, run | proposal | proposto | Starts the web app from source on PostgreSQL. | The providers postgres and postgresql take the PostgreSQL connector, with defaults for server, port 5432, database and user. | web | `{"CONNECTION_PROVIDER": "postgres"}` | 5000 | OpenBudgeteer.Blazor/Properties/launchSettings.json:25 | OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:24, OpenBudgeteer.Core.Data/Connection/PostgresConnector.cs:17, OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:16, OpenBudgeteer.Blazor/Properties/launchSettings.json:25 | `{"services": [{"name": "Postgres", "at": "OpenBudgeteer.Core.Data/Connection/PostgresConnector.cs:16"}, {"name": "Redis", "at": "OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:16"}], "env": [{"name": "CONNECTION_PROVIDER", "at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:16"}, {"name": "CONNECTION_PASSWORD", "at": "OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:26"}]}` | not measured |  |  |  |
| starts |  |  | . | dotnet, run, --project, OpenBudgeteer.API | proposal | proposto | Starts the web app, then the API, on the same database. | No file starts the web app and the API together; the web app goes first because only it migrates the database. |  |  | 5243 | OpenBudgeteer.API/Properties/launchSettings.json:15 | OpenBudgeteer.Blazor/Common/Services/DatabaseMigratorService.cs:27, OpenBudgeteer.API/Program.cs:22, OpenBudgeteer.Blazor/Properties/launchSettings.json:25, OpenBudgeteer.API/Properties/launchSettings.json:15 | `{"services": [{"name": "MariaDB, MySQL or Postgres", "at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:44"}, {"name": "Redis", "at": "OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:23"}], "env": [{"name": "CONNECTION_PROVIDER", "at": "OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:17"}]}` | not measured | yes | `[{"service": "OpenBudgeteer.Blazor", "port": 5000, "port_in": "OpenBudgeteer.Blazor/Properties/launchSettings.json:25"}, {"service": "OpenBudgeteer.API", "port": 5243, "port_in": "OpenBudgeteer.API/Properties/launchSettings.json:15"}]` | `[{"root": ".", "argv": ["dotnet", "run", "--project", "OpenBudgeteer.Blazor"], "declared_in": "OpenBudgeteer.Blazor/OpenBudgeteer.Blazor.csproj:1"}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CONNECTION_PROVIDER | The database: mariadb, mysql, postgres or postgresql, in any case; any other value stops the start. | no | OpenBudgeteer.Core.Data | starts, debug | OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:16 | yes |  | `[{"where": "template", "at": "examples/example.env:1", "how": "literal"}, {"where": "compose", "at": "examples/compose-mariadb.yaml:16", "how": "literal"}, {"where": "compose", "at": "examples/compose-mysql.yaml:16", "how": "literal"}, {"where": "compose", "at": "examples/compose-postgres.yaml:16", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test.yml:56", "how": "literal"}]` |  |
| CONNECTION_SERVER | Host of the database server, localhost by default. | no | OpenBudgeteer.Core.Data | starts, debug | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:22 | no | OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:16 | `[{"where": "template", "at": "examples/example.env:2", "how": "literal"}, {"where": "compose", "at": "examples/compose-mariadb.yaml:17", "how": "literal"}, {"where": "compose", "at": "examples/compose-mysql.yaml:17", "how": "literal"}, {"where": "compose", "at": "examples/compose-postgres.yaml:17", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test.yml:57", "how": "literal"}]` |  |
| CONNECTION_PORT | Port of the database server, 3306 or 5432 by default. | no | OpenBudgeteer.Core.Data | starts, debug | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:23 | no | OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:17 | `[{"where": "template", "at": "examples/example.env:3", "how": "literal"}, {"where": "compose", "at": "examples/compose-mariadb.yaml:18", "how": "literal"}, {"where": "compose", "at": "examples/compose-mysql.yaml:18", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test.yml:58", "how": "literal"}]` |  |
| CONNECTION_DATABASE | Name of the database, openbudgeteer or postgres by default. | no | OpenBudgeteer.Core.Data | starts, debug | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:24 | no | OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:19 | `[{"where": "template", "at": "examples/example.env:4", "how": "literal"}, {"where": "compose", "at": "examples/compose-mariadb.yaml:19", "how": "literal"}, {"where": "compose", "at": "examples/compose-mysql.yaml:19", "how": "literal"}, {"where": "compose", "at": "examples/compose-postgres.yaml:18", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test.yml:61", "how": "literal"}]` |  |
| CONNECTION_USER | User of the database, the name of the database by default. | no | OpenBudgeteer.Core.Data | starts, debug | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:25 | no | OpenBudgeteer.Core.Data/Connection/MariaDbConnector.cs:25 | `[{"where": "template", "at": "examples/example.env:5", "how": "literal"}, {"where": "compose", "at": "examples/compose-mariadb.yaml:20", "how": "literal"}, {"where": "compose", "at": "examples/compose-mysql.yaml:20", "how": "literal"}, {"where": "compose", "at": "examples/compose-postgres.yaml:19", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test.yml:59", "how": "literal"}]` |  |
| CONNECTION_PASSWORD | Password of the database user; empty by default, which a server with a password refuses. | yes | OpenBudgeteer.Core.Data | starts, debug | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:26 | no | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:26 | `[{"where": "template", "at": "examples/example.env:6", "how": "literal"}, {"where": "compose", "at": "examples/compose-mariadb.yaml:21", "how": "literal"}, {"where": "compose", "at": "examples/compose-mysql.yaml:21", "how": "literal"}, {"where": "compose", "at": "examples/compose-postgres.yaml:20", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test.yml:60", "how": "literal"}]` |  |
| CONNECTION_ROOT_PASSWORD | Password of root or postgres, used to create the database and its user. | yes | OpenBudgeteer.Core.Data | starts, debug | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:27, OpenBudgeteer.Core.Data/Initialization/DatabaseInitializationExtensions.cs:50 | no | OpenBudgeteer.Core.Data/Connection/BaseDatabaseConnector.cs:27 | `[{"where": "template", "at": "examples/example.env:7", "how": "literal"}, {"where": "compose", "at": "examples/compose-mariadb.yaml:22", "how": "literal"}, {"where": "compose", "at": "examples/compose-mysql.yaml:22", "how": "literal"}]` | creation of the database and of its user at start |
| CONNECTION_REDIS_SERVER | Host of Redis, localhost by default. | no | OpenBudgeteer.Blazor | starts, debug | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:16 | no | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:16 | `[{"where": "template", "at": "examples/example.env:9", "how": "literal"}]` |  |
| CONNECTION_REDIS_PORT | Port of Redis, 6379 by default. | no | OpenBudgeteer.Blazor | starts, debug | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:17 | no | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:17 | `[{"where": "template", "at": "examples/example.env:10", "how": "literal"}]` |  |
| CONNECTION_REDIS_USER | User of Redis, none by default. | no | OpenBudgeteer.Blazor | starts, debug | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:18 | no | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:18 | `[{"where": "template", "at": "examples/example.env:11", "how": "literal"}]` |  |
| CONNECTION_REDIS_PASSWORD | Password of Redis, none by default. | yes | OpenBudgeteer.Blazor | starts, debug | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:19 | no | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:19 | `[{"where": "template", "at": "examples/example.env:12", "how": "literal"}]` |  |
| CONNECTION_REDIS_PREFIX | Prefix of the Redis keys, none by default. | no | OpenBudgeteer.Blazor | starts, debug | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:20 | no | OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:20 | `[{"where": "template", "at": "examples/example.env:13", "how": "literal"}]` |  |
| APPSETTINGS_CULTURE | Culture of dates and amounts, en-US by default. | no | OpenBudgeteer.Blazor | starts, debug | OpenBudgeteer.Blazor/Program.cs:69 | no | OpenBudgeteer.Blazor/Program.cs:69 | `[{"where": "template", "at": "examples/example.env:15", "how": "literal"}, {"where": "compose", "at": "examples/compose-mariadb.yaml:23", "how": "literal"}, {"where": "compose", "at": "examples/compose-mysql.yaml:23", "how": "literal"}, {"where": "compose", "at": "examples/compose-postgres.yaml:21", "how": "literal"}]` |  |
| APPSETTINGS_THEME | A theme name of earlier versions: no code reads it, the theme is chosen in the settings page. | no |  | starts | examples/compose-mariadb.yaml:24 | no |  | `[{"where": "compose", "at": "examples/compose-mariadb.yaml:24", "how": "literal"}, {"where": "compose", "at": "examples/compose-mysql.yaml:24", "how": "literal"}, {"where": "compose", "at": "examples/compose-postgres.yaml:22", "how": "literal"}]` |  |
| APPSETTINGS_AUTH_ENABLED | Turns the login on; off by default. | no | OpenBudgeteer.Blazor | starts, debug | OpenBudgeteer.Blazor/Program.cs:78, OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs:19, OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:33, OpenBudgeteer.Blazor/Shared/MainLayout.razor:66 | no | OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs:19 | `[{"where": "template", "at": "examples/example.env:16", "how": "literal"}]` | login of the web app |
| APPSETTINGS_AUTH_USERNAME | Name of the one user who can sign in. | no | OpenBudgeteer.Blazor | starts, debug | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:40, OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:97, OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:165 | no |  | `[{"where": "template", "at": "examples/example.env:17", "how": "literal"}]` | sign-in, when the login is on |
| APPSETTINGS_AUTH_PASSWORD | Password of the one user who can sign in. | yes | OpenBudgeteer.Blazor | starts, debug | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:166 | no |  | `[{"where": "template", "at": "examples/example.env:18", "how": "literal"}]` | sign-in, when the login is on |
| APPSETTINGS_AUTH_SESSION_DAYS | Days a session lasts, 7 by default. | no | OpenBudgeteer.Blazor | starts, debug | OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs:23, OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:55, OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:75, OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:114 | no | OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs:23 | `[{"where": "template", "at": "examples/example.env:19", "how": "literal"}]` |  |
| APPSETTINGS_DEMO_DATA | Loads demo data into an empty database at start; off by default. | no | OpenBudgeteer.Blazor | starts, debug | OpenBudgeteer.Blazor/Common/Services/DatabaseMigratorService.cs:29 | no | OpenBudgeteer.Blazor/Common/Services/DatabaseMigratorService.cs:29 | `[{"where": "docs", "at": "CHANGELOG.md:198", "how": "literal"}]` | demo data in an empty database |
| Logging__LogLevel__Default | Level of the log of the web app. | no | OpenBudgeteer.Blazor | starts, debug | OpenBudgeteer.Blazor/Program.cs:39 | no | OpenBudgeteer.Blazor/appsettings.json:4 | `[{"where": "script", "at": "OpenBudgeteer.Blazor/Properties/launchSettings.json:23", "how": "literal"}]` |  |
| ASPNETCORE_ENVIRONMENT | Environment of ASP.NET Core; outside Development the web app shows the error page and sends HSTS. | no | OpenBudgeteer.Blazor, OpenBudgeteer.API | starts, debug | OpenBudgeteer.Blazor/Program.cs:59 | no |  | `[{"where": "script", "at": "OpenBudgeteer.Blazor/Properties/launchSettings.json:15", "how": "literal"}, {"where": "script", "at": "OpenBudgeteer.Blazor/Properties/launchSettings.json:22", "how": "literal"}, {"where": "script", "at": "OpenBudgeteer.API/Properties/launchSettings.json:17", "how": "literal"}, {"where": "script", "at": "OpenBudgeteer.API/Properties/launchSettings.json:27", "how": "literal"}, {"where": "script", "at": "OpenBudgeteer.API/Properties/launchSettings.json:34", "how": "literal"}]` |  |
| MARIADB_ROOT_PASSWORD | Password of root of the MariaDB container. | yes |  | starts, tests | examples/compose-mariadb.yaml:35 | yes |  | `[{"where": "compose", "at": "examples/compose-mariadb.yaml:35", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test.yml:32", "how": "literal"}]` |  |
| MARIADB_DATABASE | Database of the MariaDB container of the test workflow. | no |  | tests | .github/workflows/test.yml:29 | no |  | `[{"where": "ci", "at": ".github/workflows/test.yml:29", "how": "literal"}]` |  |
| MARIADB_USER | User of the MariaDB container of the test workflow. | no |  | tests | .github/workflows/test.yml:30 | no |  | `[{"where": "ci", "at": ".github/workflows/test.yml:30", "how": "literal"}]` |  |
| MARIADB_PASSWORD | Password of the user of the MariaDB container of the test workflow. | yes |  | tests | .github/workflows/test.yml:31 | no |  | `[{"where": "ci", "at": ".github/workflows/test.yml:31", "how": "literal"}]` |  |
| MYSQL_ROOT_PASSWORD | Password of root of the MySQL container. | yes |  | starts | examples/compose-mysql.yaml:35 | yes |  | `[{"where": "compose", "at": "examples/compose-mysql.yaml:35", "how": "literal"}]` |  |
| POSTGRES_USER | User of the PostgreSQL container. | no |  | starts | examples/compose-postgres.yaml:33 | no |  | `[{"where": "compose", "at": "examples/compose-postgres.yaml:33", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Password of the user of the PostgreSQL container. | yes |  | starts | examples/compose-postgres.yaml:34 | yes |  | `[{"where": "compose", "at": "examples/compose-postgres.yaml:34", "how": "literal"}]` |  |
| POSTGRES_DB | Database of the PostgreSQL container. | no |  | starts | examples/compose-postgres.yaml:35 | no |  | `[{"where": "compose", "at": "examples/compose-postgres.yaml:35", "how": "literal"}]` |  |
| TARGETARCH | Architecture of the image, given by the image builder. | no |  | prepares, builds | Dockerfile:13, Dockerfile:15, API.Dockerfile:13, API.Dockerfile:15 | yes |  | `[{"where": "dockerfile", "at": "Dockerfile:9", "how": "empty"}, {"where": "dockerfile", "at": "API.Dockerfile:9", "how": "empty"}]` |  |
| BUILDPLATFORM | Platform of the building machine, given by the image builder. | no |  | builds | Dockerfile:8, API.Dockerfile:8 | yes |  |  |  |
| APP_UID | User of the container of the web app, set by the base image. | no |  | starts | Dockerfile:2 | yes |  |  |  |
| DOTNET_CLI_TELEMETRY_OPTOUT | Turns off the telemetry of the dotnet command; read by that command, not by the project. | no |  | builds, starts | Dockerfile:4 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:4", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:10", "how": "literal"}, {"where": "dockerfile", "at": "API.Dockerfile:3", "how": "literal"}, {"where": "dockerfile", "at": "API.Dockerfile:10", "how": "literal"}]` |  |
| DOTNET_RUNNING_IN_CONTAINER | Tells the .NET runtime that it is in a container; read by the runtime, not by the project. | no |  | starts | API.Dockerfile:4 | no |  | `[{"where": "dockerfile", "at": "API.Dockerfile:4", "how": "literal"}]` |  |
| DOTNET_SYSTEM_GLOBALIZATION_INVARIANT | Keeps the cultures of the .NET runtime; read by the runtime, not by the project. | no |  | starts | API.Dockerfile:5 | no |  | `[{"where": "dockerfile", "at": "API.Dockerfile:5", "how": "literal"}]` |  |
| DOTNET_VERSION | Version of the .NET SDK the test workflow installs. | no |  | tests, builds, prepares | .github/workflows/test.yml:46 | yes |  | `[{"where": "ci", "at": ".github/workflows/test.yml:12", "how": "literal"}]` |  |
| DOCKERHUB_USERNAME | User of Docker Hub, kept as a secret of the CI. | no |  | release | .github/workflows/docker-image-pre-release.yml:33, .github/workflows/docker-image-pre-release.yml:62, .github/workflows/docker-image-release.yml:70, .github/workflows/docker-image-release.yml:101 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-image-pre-release.yml:33", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-image-pre-release.yml:62", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-image-release.yml:70", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-image-release.yml:101", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Access token of Docker Hub. | yes |  | release | .github/workflows/docker-image-pre-release.yml:34, .github/workflows/docker-image-pre-release.yml:63, .github/workflows/docker-image-release.yml:71, .github/workflows/docker-image-release.yml:102 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-image-pre-release.yml:34", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-image-pre-release.yml:63", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-image-release.yml:71", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-image-release.yml:102", "how": "secret"}]` |  |
| GH_TOKEN | Token of the workflow for the gh command. | yes |  | release | .github/workflows/docker-image-release.yml:136, .github/workflows/docker-image-release.yml:143 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-image-release.yml:132", "how": "reference"}]` |  |
| VERSION | Version of the release, from the tag. | no |  | release | .github/workflows/docker-image-release.yml:136, .github/workflows/docker-image-release.yml:141, .github/workflows/docker-image-release.yml:143, .github/workflows/docker-image-release.yml:145 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-image-release.yml:133", "how": "reference"}]` |  |
| IS_LATEST | Whether the version is the highest one. | no |  | release | .github/workflows/docker-image-release.yml:147 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-image-release.yml:134", "how": "reference"}]` |  |
| GITHUB_REF_NAME | Name of the tag, given by GitHub Actions. | no |  | release | .github/workflows/docker-image-release.yml:33 | yes |  |  |  |
| GITHUB_OUTPUT | File of the outputs of a step, given by GitHub Actions. | no |  | release | .github/workflows/docker-image-release.yml:50 | yes |  |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OpenBudgeteer.Blazor | Login page | form | action="/auth/login" | The one user of the web app, named by the configuration; asked only with APPSETTINGS_AUTH_ENABLED, off by default. | OpenBudgeteer.Blazor/Pages/Login.razor:12 | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:49 | `{"from": "seed", "env": ["APPSETTINGS_AUTH_USERNAME", "APPSETTINGS_AUTH_PASSWORD"], "at": "OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:187", "user": "admin", "documented_in": "examples/example.env:17"}` | Sign-in, Sign-out, Session check of a request, Session revalidation of open pages |
| OpenBudgeteer.Blazor |  | form | "/auth/login" | The user the authentication tests configure on their test host. | OpenBudgeteer.Blazor/Common/Endpoints/AuthenticationEndpoints.cs:22 | OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:49 | `{"from": "fixture", "env": [], "at": "OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:37", "user": "localadmin"}` | tests of OpenBudgeteer.Blazor.Test |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The writes of budgeted transactions, bucket versions and mapping rules made together with their parent have no call of their own. | Entity Framework Core writes them through the navigation property of the bank transaction, bucket or rule; their arrows cite the line that fills, loads or removes the parent, and the first migration of PostgreSQL deletes them in cascade. |
| Who calls the web API. | No code of the repository calls it: the web app reads and writes through the data services in its own process (OpenBudgeteer.Blazor/Program.cs:46), so the flows of the API start from a generic user of it. |
| phpMyAdmin and Adminer are not nodes. | They appear only in examples/compose-*.yaml as tools to look at the database; no code of the program names them. |
| How the compose examples give the web app a Redis server. | The three files declare no Redis service and no CONNECTION_REDIS_* variable, while the web app throws at start when Redis does not answer (OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:26); a Redis on localhost inside the container would be needed. |
| Which process runs the migrations when only the web API is started. | Only OpenBudgeteer.Blazor registers DatabaseMigratorService; OpenBudgeteer.API connects to the database and never migrates it. |
| The path /logout of the cookie options has no page and no route. | options.LogoutPath is /logout (AuthenticationInitializationExtension.cs:39) while the sign-out form posts to /auth/logout. |
| assets, .github/ISSUE_TEMPLATE and the documents at the root are owned only by the node of the whole system. | Screenshots, issue templates, licences and changelog: documentation, no part of the running system. |
| The documentation site theaxelander.github.io is not a node. | The pages only link to it and its files are in another repository. |

### Of the graph

| what | class |
| --- | --- |
| the web app never calls the API: it reads and writes through the data services in its own process (OpenBudgeteer.Blazor/Program.cs:46), and no HttpClient is created outside the tests; the 61 grouped routes of the API have no caller in the repository | no_caller_in_repository |
| a screen's action reaches the server through the Blazor Server connection (SignalR), not through a route: the join from a control to its handler is the Razor attribute and the C# method, with no method and path | interaction_without_route |
| the prefix of every grouped route of the API is on the MapGroup line and the rest on the Map line; the line of a route holds only its last part, given as literal | route_prefix |
| the group routes written "/" are given without the final slash, which ASP.NET Core accepts in both forms | route_spelling |
| 113 two-way bindings (@bind-Value, @bind-DateRange, @bind-SelectedValues, @bind-ActiveIndex and the like) of 17 Razor files are not listed as actions; only a binding with an explicit after handler (OpenBudgeteer.Blazor/Pages/Import.razor:96) is | bindings_not_enumerated |
| the event handlers that only library components raise inside themselves (sorting, paging, column filters of MudDataGrid) have no line in the project | library_events |
| the 69 tests are listed by class with the number of their methods (62 in OpenBudgeteer.Core.Test, 7 in OpenBudgeteer.Blazor.Test), a Theory counted once | tests_by_class |
| which of the two migration assemblies is used depends on CONNECTION_PROVIDER, read when the process starts; the assembly is named by a string | chosen_by_configuration |
| OpenBudgeteer.Core.Data.Sqlite.Migrations is in no solution and no project refers to it; it targets net8.0 while the entities it refers to target net10.0 | orphan_module |
| the path /logout of the cookie options (OpenBudgeteer.Blazor/Common/Extensions/AuthenticationInitializationExtension.cs:39) is declared by no page and no endpoint | path_without_route |
| GET /group takes a boolean query parameter full that is not optional: a request without it is refused by the binding | required_query |
| rows of BudgetedTransaction, BucketVersion and MappingRule are also written through the navigation property of their parent (BankTransaction, Bucket, BucketRuleSet), so the write of the child has no call of its own repository | write_through_graph |
| the keys the web app reads come from a .env file found upwards from the working folder, then from the host configuration, which wins (OpenBudgeteer.Blazor/Program.cs:24); the API reads only the host configuration | configuration_order |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| OpenBudgeteer.API | The module has no tests. | No test project refers to it. | no_tests |
| OpenBudgeteer.Core.Data | The module has no test files of its own. | OpenBudgeteer.Core.Test refers to it, and the code that used its connector is commented out. | no_tests |
| OpenBudgeteer.Core.Data.Contracts | The module has no tests. | It holds interfaces only, and one record of figures. | no_tests |
| OpenBudgeteer.Core.Data.Entities | The module has no test files of its own. | It is used by OpenBudgeteer.Core.Test on an in-memory database. | no_tests |
| OpenBudgeteer.Core.Data.Services | The module has no test files of its own. | Its generic services are used by the mocks of OpenBudgeteer.Core.Test. | no_tests |
| OpenBudgeteer.Core.Data.MySql.Migrations | The module has no tests. | OpenBudgeteer.Core.Test refers to it and runs no migration. | no_tests |
| OpenBudgeteer.Core.Data.Postgres.Migrations | The module has no tests. | No test project refers to it. | no_tests |
| OpenBudgeteer.Core.Data.Sqlite.Migrations | The module has no tests. | Nothing refers to it. | no_tests |
| OpenBudgeteer.Blazor | No test drives the pages of the web app. | The only tests of the web app call its endpoints on a test host. | no_ui_tests |
| OpenBudgeteer.API | No test drives the reference page of the API. | The API has no tests. | no_ui_tests |
| OpenBudgeteer.API | The port of the API in its image. | API.Dockerfile exposes no port; the default of the base image is named by no file. | port_not_declared |
| OpenBudgeteer.Blazor | The port of the launch profile Docker. | The profile publishes every port and names none. | port_not_declared |
| OpenBudgeteer.Core.Data | dotnet ef migrations add __MigrationName__ --project ../OpenBudgeteer.Core.Data.MySql.Migrations/OpenBudgeteer.Core.Data.MySql.Migrations.csproj, and the same for the Postgres project. | OpenBudgeteer.Core.Data/README.md:10 and :15 document how a developer writes a new migration; it is not run before a start or the tests, and no file declares the dotnet-ef tool. | other_kind |
| OpenBudgeteer.Blazor | The build and push of the app image by docker/build-push-action, the check of the version and the creation of the GitHub release (gh release view, gh release create). | Release steps of .github/workflows/docker-image-pre-release.yml and .github/workflows/docker-image-release.yml; the action has no command words. | other_kind |
| OpenBudgeteer.API | The build and push of the API image by docker/build-push-action. | Release steps of .github/workflows/docker-image-pre-release.yml and .github/workflows/docker-image-release.yml; the action has no command words. | other_kind |
|  | Passwords of the database containers and of the connection written in the compose examples: examples/compose-mariadb.yaml:21, :22 and :35, examples/compose-mysql.yaml:21, :22 and :35, examples/compose-postgres.yaml:20 and :34. | The files write literal values instead of taking them from a variable. | secret_in_source |
|  | Passwords of the MariaDB service of the test workflow: .github/workflows/test.yml:31, :32 and :60. | The workflow writes literal values for its own throwaway container. | secret_in_source |
|  | Passwords in the example of the environment file: examples/example.env:6, :7, :12 and :18. | The template gives values instead of leaving them empty; the values were masked while it was read. | secret_in_source |
| OpenBudgeteer.Blazor.Test | The password of the user of the authentication tests: OpenBudgeteer.Blazor.Test/AuthenticationTests.cs:24 and :140. | The test fixture writes it as a constant. | secret_in_source |
| OpenBudgeteer.Core.Test | A default password of a test database in commented code: OpenBudgeteer.Core.Test/Tests/Database/BaseDatabaseTest.cs:24. | The code that read it is commented out. | secret_in_source |
|  | Whether the compose examples start the web app. | None of the three files has a Redis service or a CONNECTION_REDIS_ variable, and the web app throws when Redis does not answer (OpenBudgeteer.Blazor/Common/Extensions/RedisInitializationExtension.cs:26); nothing was run. | not_established |
|  | Whether the web app answers on the port the compose examples publish. | They map 8081 to port 80 of the container, while Dockerfile:5 exposes 8080 and CHANGELOG.md:188 says that the image listens on 8080. | not_established |
|  | How the image openbudgeteer:pre-release of the compose examples is built. | The published image is axelander/openbudgeteer; no file builds one with the short name. | not_established |
| OpenBudgeteer.Blazor | The login when the web app starts with APPSETTINGS_AUTH_ENABLED and without user or password. | The error is logged and the start goes on (OpenBudgeteer.Blazor/Common/Services/AppAuthenticationService.cs:159), and no credentials can then be accepted. | not_established |
| OpenBudgeteer.Core.Data.Sqlite.Migrations | Whether the module still builds. | It targets net8.0 and refers to OpenBudgeteer.Core.Data.Entities, which targets net10.0; nothing was run. | not_established |
|  | The quick start and the list of the settings. | README.md points to the documentation site theaxelander.github.io, which is in another repository. | outside_repository |
