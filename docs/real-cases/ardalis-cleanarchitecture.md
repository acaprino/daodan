# Clean Architecture (`stack-ardalis-cleanarchitecture`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-stack-ardalis-cleanarchitecture/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/ardalis/CleanArchitecture |
| commit | ecf2f4df89199e5d9e101484c990a6652bcf9065 |
| licence | MIT |
| why | dotnet new template with three solutions (Clean, MinimalClean, the sample) and 28 projects: ASP.NET Core, FastEndpoints, EF Core and Aspire spread over many units, with central package management |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 63 |
| flows | 52 |
| flow steps | 175 |
| modules | 26 |
| entry points | 129 |
| routes joined to callers | 35 |
| external calls | 26 |
| stores | 11 |
| declared commands | 41 |
| proposed commands | 2 |
| environment variables | 23 |
| of which secret | 4 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Clean Architecture | altro |  |  |  | Two `dotnet new` templates (full and minimal) for ASP.NET Core solutions in clean architecture, with a ToDo sample and the documentation site. | . | `[{"at": "CleanArchitecture.nuspec:4", "has": "Ardalis.CleanArchitecture.Template"}, {"at": "MinimalClean.nuspec:4", "has": "Ardalis.MinimalClean.Template"}]` |  |  |  |  |  |  |
| Full template | servizio o API |  | Clean Architecture |  | The Clean.Architecture solution: a contributors API split into Core, UseCases, Infrastructure and Web, with its Aspire host and its tests. | src, tests, Clean.Architecture.slnx, Directory.Build.props, Directory.Packages.props, global.json, aspire.config.json | `[{"at": "Clean.Architecture.slnx:18", "has": "src/Clean.Architecture.Web/Clean.Architecture.Web.csproj"}]` |  |  |  |  |  |  |
| Minimal template | servizio o API |  | Clean Architecture |  | The MinimalClean.Architecture solution: one Web project in vertical slices (products, cart, checkout) with its Aspire host. | MinimalClean | `[{"at": "MinimalClean/MinimalClean.Architecture.slnx:14", "has": "MinimalClean.Architecture.Web.csproj"}]` |  |  |  |  |  |  |
| ToDo sample | servizio o API |  | Clean Architecture |  | The NimblePros.SampleToDo solution: the richer example of the full template, with projects, to-do items and contributors. | sample | `[{"at": "sample/NimblePros.SampleToDo.slnx:19", "has": "NimblePros.SampleToDo.Web.csproj"}]` |  |  |  |  |  |  |
| Full template database | database |  | Clean Architecture | Microsoft SQL Server, Full template database.sqlite file | The `cleanarchitecture` database: SQL Server under Aspire or on Windows, a SQLite file otherwise; schema from the EF Core migrations. | src/Clean.Architecture.Infrastructure/Data | `[{"at": "src/Clean.Architecture.Infrastructure/Data/AppDbContext.cs:4", "has": "class AppDbContext"}, {"at": "src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:38", "has": "UseSqlServer"}, {"at": "src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:42", "has": "UseSqlite"}]` |  |  |  |  |  |  |
| Minimal template database | database |  | Clean Architecture | Microsoft SQL Server | The `AppDb` database, always SQL Server; schema from the EF Core migrations. | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data | `[{"at": "MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContext.cs:9", "has": "class AppDbContext"}, {"at": "MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/InfrastructureServiceExtensions.cs:26", "has": "UseSqlServer"}]` |  |  |  |  |  |  |
| ToDo sample database | database |  | Clean Architecture | ToDo sample database.sqlite file | The sample's database, a SQLite file created at start with EnsureCreated. | sample/src/NimblePros.SampleToDo.Infrastructure/Data | `[{"at": "sample/src/NimblePros.SampleToDo.Infrastructure/Data/AppDbContext.cs:6", "has": "class AppDbContext"}, {"at": "sample/src/NimblePros.SampleToDo.Infrastructure/InfrastructureServiceExtensions.cs:49", "has": "UseSqlite"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | Clean Architecture | Browser, Cloudflare Pages | The Hugo site of the documentation, published at cleanarchitecture.ardalis.com. | docs | `[{"at": "docs/hugo.toml:5", "has": "cleanarchitecture.ardalis.com"}]` |  |  |  |  |  |  |
| Full template API | servizio o API |  | Full template |  | The Web project: start-up, configuration, FastEndpoints endpoints and the page of the registered services. | src/Clean.Architecture.Web | `[{"at": "src/Clean.Architecture.Web/Program.cs:16", "has": "AddFastEndpoints"}, {"at": "src/Clean.Architecture.Web/Configurations/OptionConfigs.cs:29", "has": "/listservices"}]` | GET /listservices |  |  |  |  |  |
| Full template contributor routes | servizio o API |  | Full template API |  | The five contributor endpoints: list, detail, creation, update, deletion. | src/Clean.Architecture.Web/Contributors | `[{"at": "src/Clean.Architecture.Web/Contributors/List.cs:14", "has": "Get(\"/Contributors\")"}, {"at": "src/Clean.Architecture.Web/Contributors/Delete.DeleteContributorRequest.cs:5", "has": "/Contributors/{ContributorId:int}"}]` | GET /Contributors, POST /Contributors, GET /Contributors/{ContributorId:int}, PUT /Contributors/{ContributorId:int}, DELETE /Contributors/{ContributorId:int} |  |  |  |  |  |
| Full template API reference | schermata |  | Full template API | Browser | The Scalar and Swagger UI pages with the OpenAPI document, in Development only. | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs | `[{"at": "src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs:36", "has": "MapScalarApiReference"}, {"at": "src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs:32", "has": "/swagger"}]` | GET /scalar, GET /swagger, GET /openapi/{documentName}.json |  |  |  |  |  |
| Full template database.sqlite file | filesystem |  | Full template API |  | The SQLite file used when the API starts without Aspire off Windows. | store:file/database.sqlite | `[{"at": "src/Clean.Architecture.Web/appsettings.json:9", "has": "Data Source=database.sqlite"}]` |  |  |  |  |  |  |
| Full template use cases | funzionalità |  | Full template |  | Commands, queries and handlers of the contributors, called by the endpoints through Mediator. | src/Clean.Architecture.UseCases | `[{"at": "src/Clean.Architecture.UseCases/Contributors/Create/CreateContributorHandler.cs:5", "has": "class CreateContributorHandler"}]` |  |  |  |  |  |  |
| Full template domain | funzionalità |  | Full template |  | The Contributor aggregate with its domain events, the event handlers and the deletion service. | src/Clean.Architecture.Core | `[{"at": "src/Clean.Architecture.Core/ContributorAggregate/Contributor.cs:5", "has": "class Contributor"}]` |  |  |  |  |  |  |
| Full template infrastructure | funzionalità |  | Full template |  | Data access with EF Core (repository, queries, choice of the database) and outgoing e-mail with MailKit. | src/Clean.Architecture.Infrastructure | `[{"at": "src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:10", "has": "AddInfrastructureServices"}, {"at": "src/Clean.Architecture.Infrastructure/Email/MimeKitEmailSender.cs:5", "has": "class MimeKitEmailSender"}]` |  |  |  |  |  |  |
| Full template Aspire host | altro |  | Full template |  | The Aspire AppHost: starts the SQL Server container, the Papercut container and the Web project. | src/Clean.Architecture.AspireHost | `[{"at": "src/Clean.Architecture.AspireHost/AppHost.cs:3", "has": "DistributedApplication.CreateBuilder"}]` |  |  |  |  |  |  |
| Full template service defaults | funzionalità |  | Full template |  | Aspire ServiceDefaults: OpenTelemetry, service discovery, resilience and health checks. | src/Clean.Architecture.ServiceDefaults | `[{"at": "src/Clean.Architecture.ServiceDefaults/Extensions.cs:21", "has": "AddServiceDefaults"}, {"at": "src/Clean.Architecture.ServiceDefaults/Extensions.cs:18", "has": "/health"}]` | GET /health, GET /alive |  |  |  |  |  |
| Full template tests | altro |  | Full template |  | The xUnit test projects: unit, integration on the repositories, functional on the in-memory API, and the still empty Aspire project. | tests | `[{"at": "tests/Clean.Architecture.FunctionalTests/CustomWebApplicationFactory.cs:10", "has": "class CustomWebApplicationFactory"}]` |  |  |  |  |  |  |
| Full template definition | altro |  | Full template |  | What makes the solution a `dotnet new clean-arch` template, and the NuGet package that ships it. | .template.config, CleanArchitecture.nuspec, README.template.md | `[{"at": ".template.config/template.json:15", "has": "clean-arch"}, {"at": "CleanArchitecture.nuspec:33", "has": "Template"}]` |  |  |  |  |  |  |
| Contributor | entità |  | Full template database | Full template database | A contributor with a name, a status and a phone number. | src/Clean.Architecture.Core/ContributorAggregate, store:cleanarchitecture/Contributors | `[{"at": "src/Clean.Architecture.Infrastructure/Data/AppDbContext.cs:6", "has": "DbSet<Contributor>"}, {"at": "src/Clean.Architecture.Infrastructure/Data/Migrations/20231218143922_PhoneNumber.cs:14", "has": "Contributors"}]` |  |  |  |  |  |  |
| Minimal template API | servizio o API |  | Minimal template |  | The only Web project of the minimal template: endpoints, domain and infrastructure in one project. | MinimalClean/src/MinimalClean.Architecture.Web | `[{"at": "MinimalClean/src/MinimalClean.Architecture.Web/Program.cs:19", "has": "AddFastEndpoints"}]` | GET /listservices |  |  |  |  |  |
| Product routes | servizio o API |  | Minimal template API |  | The product endpoints with their handlers: list, detail, creation. | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures | `[{"at": "MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/List/ListEndpoint.cs:31", "has": "Get(\"/Products\")"}]` | GET /Products, POST /Products, GET /Products/{ProductId} |  |  |  |  |  |
| Cart routes | servizio o API |  | Minimal template API |  | The cart endpoints with their handlers: adding a product, reading, checkout. | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures | `[{"at": "MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartEndpoint.cs:9", "has": "Route = \"/cart\""}, {"at": "MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutEndpoint.cs:10", "has": "/cart/{CartId}/checkout"}]` | POST /cart, GET /cart/{CartId}, POST /cart/{CartId}/checkout |  |  |  |  |  |
| Minimal template domain | funzionalità |  | Minimal template API |  | The Cart, Order, Product and GuestUser aggregates. | MinimalClean/src/MinimalClean.Architecture.Web/Domain | `[{"at": "MinimalClean/src/MinimalClean.Architecture.Web/Domain/CartAggregate/Cart.cs:3", "has": "class Cart"}]` |  |  |  |  |  |  |
| Minimal template infrastructure | funzionalità |  | Minimal template API |  | Data access with EF Core on SQL Server, and an e-mail sender that is registered and never called. | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure | `[{"at": "MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/InfrastructureServiceExtensions.cs:10", "has": "AddInfrastructureServices"}]` |  |  |  |  |  |  |
| Minimal template API reference | schermata |  | Minimal template API | Browser | The Scalar page with the OpenAPI document, in Development only. | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs | `[{"at": "MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs:34", "has": "MapScalarApiReference"}]` | GET /scalar, GET /openapi/{documentName}.json |  |  |  |  |  |
| Minimal template Aspire host | altro |  | Minimal template |  | The Aspire AppHost: starts the SQL Server container, the Papercut container and the Web project. | MinimalClean/src/MinimalClean.Architecture.AspireHost | `[{"at": "MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:29", "has": "MinimalClean_Architecture_Web"}]` |  |  |  |  |  |  |
| Minimal template service defaults | funzionalità |  | Minimal template |  | Aspire ServiceDefaults: OpenTelemetry, service discovery, resilience and health checks. | MinimalClean/src/MinimalClean.Architecture.ServiceDefaults | `[{"at": "MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/Extensions.cs:21", "has": "AddServiceDefaults"}]` | GET /health, GET /alive |  |  |  |  |  |
| Minimal template definition | altro |  | Minimal template |  | What makes the solution a `dotnet new min-clean` template, and the NuGet package that ships it. | MinimalClean/.template.config, MinimalClean.nuspec, MinimalClean/README.template.md | `[{"at": "MinimalClean/.template.config/template.json:16", "has": "min-clean"}]` |  |  |  |  |  |  |
| Product | entità |  | Minimal template database | Minimal template database | A product with a name and a unit price. | MinimalClean/src/MinimalClean.Architecture.Web/Domain/ProductAggregate, store:AppDb/Products | `[{"at": "MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContext.cs:12", "has": "DbSet<Product>"}]` |  |  |  |  |  |  |
| Cart | entità |  | Minimal template database | Minimal template database | A cart with its lines; the checkout marks it as deleted. | MinimalClean/src/MinimalClean.Architecture.Web/Domain/CartAggregate, store:AppDb/Carts, store:AppDb/CartItems | `[{"at": "MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContext.cs:13", "has": "DbSet<Cart>"}]` |  |  |  |  |  |  |
| Order | entità |  | Minimal template database | Minimal template database | An order with its lines, created by the checkout of a cart. | MinimalClean/src/MinimalClean.Architecture.Web/Domain/OrderAggregate, store:AppDb/Orders, store:AppDb/OrderItems | `[{"at": "MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContext.cs:16", "has": "DbSet<Order>"}]` |  |  |  |  |  |  |
| Guest user | entità |  | Minimal template database | Minimal template database | Who buys without registering, known by the e-mail address given at checkout. | MinimalClean/src/MinimalClean.Architecture.Web/Domain/GuestUserAggregate, store:AppDb/GuestUsers | `[{"at": "MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContext.cs:15", "has": "DbSet<GuestUser>"}]` |  |  |  |  |  |  |
| ToDo sample API | servizio o API |  | ToDo sample |  | The sample's Web project: start-up, configuration, FastEndpoints endpoints, cache and localization. | sample/src/NimblePros.SampleToDo.Web | `[{"at": "sample/src/NimblePros.SampleToDo.Web/Program.cs:38", "has": "AddFastEndpoints"}]` | GET /listservices |  |  |  |  |  |
| ToDo sample contributor routes | servizio o API |  | ToDo sample API |  | The five contributor endpoints of the sample. | sample/src/NimblePros.SampleToDo.Web/Contributors | `[{"at": "sample/src/NimblePros.SampleToDo.Web/Contributors/List.cs:13", "has": "Get(\"/Contributors\")"}]` | GET /Contributors, POST /Contributors, GET /Contributors/{ContributorId:int}, PUT /Contributors/{ContributorId:int}, DELETE /Contributors/{ContributorId:int} |  |  |  |  |  |
| Project routes | servizio o API |  | ToDo sample API |  | The eight endpoints of the projects and of their to-do items. | sample/src/NimblePros.SampleToDo.Web/Projects | `[{"at": "sample/src/NimblePros.SampleToDo.Web/Projects/Create.CreateProjectRequest.cs:7", "has": "Route = \"/Projects\""}, {"at": "sample/src/NimblePros.SampleToDo.Web/Projects/MarkItemComplete.MarkItemCompleteRequest.cs:8", "has": "/Projects/{ProjectId:int}/ToDoItems/{ToDoItemId:int}"}]` | GET /Projects, POST /Projects, GET /Projects/{ProjectId:int}, PUT /Projects/{ProjectId:int}, DELETE /Projects/{ProjectId:int}, POST /Projects/{ProjectId:int}/ToDoItems, POST /Projects/{ProjectId:int}/ToDoItems/{ToDoItemId:int}, GET /Projects/{ProjectId}/IncompleteItems |  |  |  |  |  |
| ToDo sample API reference | schermata |  | ToDo sample API | Browser | The Swagger UI page with the OpenAPI document. | sample/src/NimblePros.SampleToDo.Web/Configurations/MiddlewareConfig.cs | `[{"at": "sample/src/NimblePros.SampleToDo.Web/Configurations/MiddlewareConfig.cs:24", "has": "UseSwaggerGen"}, {"at": "sample/src/NimblePros.SampleToDo.Web/Properties/launchSettings.json:14", "has": "swagger"}]` | GET /swagger |  |  |  |  |  |
| Query cache | funzionalità |  | ToDo sample API |  | The step of the Mediator pipeline that keeps in memory the result of the queries marked ICacheable. | sample/src/NimblePros.SampleToDo.Web/CachingBehavior.cs, sample/src/NimblePros.SampleToDo.Web/Configurations/CachingOptions.cs, store:memory-cache/query | `[{"at": "sample/src/NimblePros.SampleToDo.Web/CachingBehavior.cs:45", "has": "GetOrCreateAsync"}]` |  |  |  |  |  |  |
| log.txt file | filesystem |  | ToDo sample API |  | The daily log file written by Serilog. | store:file/log.txt | `[{"at": "sample/src/NimblePros.SampleToDo.Web/appsettings.json:21", "has": "log.txt"}]` |  |  |  |  |  |  |
| Localized texts | filesystem |  | ToDo sample API |  | The JSON files of the messages in English, French and Persian, read while the API runs. | sample/src/NimblePros.SampleToDo.Web/i18n | `[{"at": "sample/src/NimblePros.SampleToDo.Web/Program.cs:71", "has": "i18n"}]` |  |  |  |  |  |  |
| ToDo sample database.sqlite file | filesystem |  | ToDo sample API |  | The SQLite file of the sample. | store:file/sample-database.sqlite | `[{"at": "sample/src/NimblePros.SampleToDo.Web/appsettings.json:4", "has": "Data Source=database.sqlite"}]` |  |  |  |  |  |  |
| ToDo sample use cases | funzionalità |  | ToDo sample |  | Commands, queries and handlers of contributors, projects and to-do items. | sample/src/NimblePros.SampleToDo.UseCases | `[{"at": "sample/src/NimblePros.SampleToDo.UseCases/Projects/Create/CreateProjectHandler.cs:5", "has": "class CreateProjectHandler"}]` |  |  |  |  |  |  |
| ToDo sample domain | funzionalità |  | ToDo sample |  | The Project and Contributor aggregates, their domain events with the handlers, and the domain services. | sample/src/NimblePros.SampleToDo.Core | `[{"at": "sample/src/NimblePros.SampleToDo.Core/ProjectAggregate/Project.cs:5", "has": "class Project"}]` |  |  |  |  |  |  |
| ToDo sample infrastructure | funzionalità |  | ToDo sample |  | Data access with EF Core on SQLite and outgoing e-mail with MailKit; fake implementations in the Testing environment. | sample/src/NimblePros.SampleToDo.Infrastructure | `[{"at": "sample/src/NimblePros.SampleToDo.Infrastructure/InfrastructureServiceExtensions.cs:16", "has": "AddInfrastructureServices"}]` |  |  |  |  |  |  |
| ToDo sample Aspire host | altro |  | ToDo sample |  | The sample's Aspire AppHost: starts the Papercut container and the Web project, with no database. | sample/src/NimblePros.SampleToDo.AspireHost | `[{"at": "sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:22", "has": "NimblePros_SampleToDo_Web"}]` |  |  |  |  |  |  |
| ToDo sample service defaults | funzionalità |  | ToDo sample |  | Aspire ServiceDefaults: OpenTelemetry, service discovery, resilience and health checks. | sample/src/NimblePros.SampleToDo.ServiceDefaults | `[{"at": "sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs:21", "has": "AddServiceDefaults"}]` | GET /health, GET /alive |  |  |  |  |  |
| ToDo sample tests | altro |  | ToDo sample |  | The sample's xUnit test projects: unit, integration, functional on the in-memory API. | sample/tests | `[{"at": "sample/tests/NimblePros.SampleToDo.FunctionalTests/CustomWebApplicationFactory.cs:9", "has": "class CustomWebApplicationFactory"}]` |  |  |  |  |  |  |
| ToDo sample contributor | entità |  | ToDo sample database | ToDo sample database | A contributor of the sample, who can be assigned to to-do items. | sample/src/NimblePros.SampleToDo.Core/ContributorAggregate, store:database.sqlite/Contributors | `[{"at": "sample/src/NimblePros.SampleToDo.Infrastructure/Data/AppDbContext.cs:14", "has": "DbSet<Contributor>"}]` |  |  |  |  |  |  |
| Project | entità |  | ToDo sample database | ToDo sample database | A project with a name, a status and the list of its to-do items. | sample/src/NimblePros.SampleToDo.Core/ProjectAggregate/Project.cs, store:database.sqlite/Projects | `[{"at": "sample/src/NimblePros.SampleToDo.Infrastructure/Data/AppDbContext.cs:13", "has": "DbSet<Project>"}]` |  |  |  |  |  |  |
| ToDo item | entità |  | ToDo sample database | ToDo sample database | A to-do item of a project: title, description, priority, assignee, done or not. | sample/src/NimblePros.SampleToDo.Core/ProjectAggregate/ToDoItem.cs, store:database.sqlite/ToDoItems | `[{"at": "sample/src/NimblePros.SampleToDo.Infrastructure/Data/AppDbContext.cs:12", "has": "DbSet<ToDoItem>"}]` |  |  |  |  |  |  |
| Developer | attore | external |  |  | Who installs a template, creates a solution from it, starts it and tries the endpoints. |  | `[{"at": "README.md:41", "has": "dotnet new clean-arch"}]` |  | .template.config/template.json:15, src/Clean.Architecture.Web/api.http |  |  |  |  |
| API user | attore | external |  |  | Who calls the endpoints, all anonymous: the code tells no role apart. |  | `[{"at": "src/Clean.Architecture.Web/Contributors/List.cs:15", "has": "AllowAnonymous"}]` |  | src/Clean.Architecture.Web/Contributors/List.cs:14, MinimalClean/src/MinimalClean.Architecture.Web/api.http |  |  |  |  |
| Maintainer | attore | external |  |  | Who publishes a version of the templates: a tag, a release, or the workflow started by hand. |  | `[{"at": ".github/workflows/publish-templates.yml:9", "has": "workflow_dispatch"}]` |  | .github/workflows/publish-templates.yml:9 |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser that opens the API reference and the documentation site. |  | `[{"at": "src/Clean.Architecture.Web/Properties/launchSettings.json:14", "has": "\"launchUrl\": \"scalar\""}]` |  | src/Clean.Architecture.Web/Properties/launchSettings.json:14, docs/hugo.toml:5 |  |  |  |  |
| Microsoft SQL Server | database | external |  |  | The SQL server that hosts the databases of the two templates. |  | `[{"at": "src/Clean.Architecture.AspireHost/AppHost.cs:6", "has": "AddSqlServer(\"sqlserver\")"}]` |  | src/Clean.Architecture.AspireHost/AppHost.cs:6, MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:6, src/Clean.Architecture.Web/appsettings.json:7, tests/Clean.Architecture.FunctionalTests/CustomWebApplicationFactory.cs:78 | microsoft-sql-server | provider | relational database | Entity Framework Core SQL connection, to a container started by Aspire or to LocalDB |
| SMTP | servizio o API | external |  |  | The mail server configured in Mailserver, by default localhost on port 25. |  | `[{"at": "src/Clean.Architecture.Infrastructure/Email/MimeKitEmailSender.cs:16", "has": "client.ConnectAsync"}]` |  | src/Clean.Architecture.Infrastructure/Email/MimeKitEmailSender.cs:16, sample/src/NimblePros.SampleToDo.Infrastructure/Email/MimeKitEmailSender.cs:21, src/Clean.Architecture.Web/appsettings.json:45 |  | provider | outgoing e-mail | mail protocol |
| Papercut SMTP | servizio o API | external |  |  | The jijiechen/papercut container that receives and shows the e-mails in development and in the tests. |  | `[{"at": "src/Clean.Architecture.AspireHost/AppHost.cs:13", "has": "jijiechen/papercut"}]` |  | src/Clean.Architecture.AspireHost/AppHost.cs:13, MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:13, sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:6, sample/tests/NimblePros.SampleToDo.FunctionalTests/Fixtures/SmtpServerFixture.cs:8 | papercut-smtp | provider | test mail server for development | container started by the Aspire host, listening on port 25 with a page on 37408 |
| Aspire Dashboard | servizio o API | external |  |  | The dashboard that the Aspire host opens and that the Web projects send their telemetry to. |  | `[{"at": "src/Clean.Architecture.AspireHost/Properties/launchSettings.json:12", "has": "DOTNET_DASHBOARD_OTLP_ENDPOINT_URL"}]` |  | src/Clean.Architecture.ServiceDefaults/Extensions.cs:83, src/Clean.Architecture.AspireHost/Properties/launchSettings.json:12 |  | provider | collection and viewing of logs, metrics and traces | OTLP export to the address given by OTEL_EXPORTER_OTLP_ENDPOINT |
| GitHub Actions | servizio o API | external |  |  | Where build, tests, CodeQL analysis, package publication and the documentation build run. |  | `[{"at": ".github/workflows/cross-platform-build-test.yml:63", "has": "dotnet build Clean.Architecture.slnx"}]` |  | .github/workflows/cross-platform-build-test.yml, .github/workflows/cross-platform-build-test-minimal.yml, .github/workflows/publish-templates.yml, .github/workflows/publish.yml, .github/workflows/docs-build.yml, .github/workflows/hugo-docs.yml, .github/workflows/codeql-analysis.yml, .github/workflows/repro-bug.yml | github.actions | provider | continuous integration and release | workflows started by repository events, on a schedule or by hand |
| NuGet | servizio o API | external |  |  | nuget.org, where the two templates are published and installed from. |  | `[{"at": ".github/workflows/publish-templates.yml:144", "has": "https://api.nuget.org/v3/index.json"}]` |  | .github/workflows/publish-templates.yml:144, nuget.config:10 | nuget | provider | package registry: ships the templates and gives the dependencies | nuget push with OIDC login, package restore |
| Cloudflare Pages | servizio o API | external |  |  | The service that builds and publishes the documentation site. |  | `[{"at": "docs/build.sh:4", "has": "Cloudflare Pages"}]` |  | docs/build.sh:4, .github/workflows/docs-build.yml:4 | cloudflare.pages | provider | hosting of the documentation site | Git integration that runs docs/build.sh |
| GitHub Pages | servizio o API | external |  |  | The old site ardalis.github.io/CleanArchitecture, reduced to a redirect. |  | `[{"at": ".github/workflows/hugo-docs.yml:78", "has": "actions/deploy-pages"}]` |  | .github/workflows/hugo-docs.yml:78 | github.pages | provider | redirect from the old address of the documentation | static page published by a workflow |
| Dependabot | servizio o API | external |  |  | The GitHub service that proposes the package updates. |  | `[{"at": ".github/dependabot.yml:6", "has": "package-ecosystem: nuget"}]` |  | .github/dependabot.yml:6 | dependabot | provider | NuGet dependency updates | daily pull requests on the three solutions |

## 4. Flows

### Contributor list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Full template contributor routes, Full template use cases, Full template infrastructure, Contributor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Full template contributor routes | GET /Contributors |

**Effects**

| node | what |
| --- | --- |
| Full template contributor routes | the page of contributors, with the Link header for the other pages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Full template contributor routes | request for a page of the list | chiama | src/Clean.Architecture.Web/Contributors/List.cs:14 | Get("/Contributors") |
| 2 | Full template contributor routes | Full template use cases | ListContributorsQuery | chiama | src/Clean.Architecture.Web/Contributors/List.cs:51 | ListContributorsQuery |
| 3 | Full template use cases | Full template infrastructure | page number and page size | chiama | src/Clean.Architecture.UseCases/Contributors/List/ListContributorsHandler.cs:16 | _query.ListAsync |
| 4 | Contributor | Full template infrastructure | contributor rows | legge | src/Clean.Architecture.Infrastructure/Data/Queries/ListContributorsQueryService.cs:19 | FROM Contributors |

### Contributor creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Full template contributor routes, Full template use cases, Contributor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Full template contributor routes | POST /Contributors |

**Effects**

| node | what |
| --- | --- |
| Contributor | the contributor saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Full template contributor routes | name and phone number of the contributor | chiama | src/Clean.Architecture.Web/Contributors/Create.cs:25 | Post(CreateContributorRequest.Route) |
| 2 | Full template contributor routes | Full template use cases | CreateContributorCommand | chiama | src/Clean.Architecture.Web/Contributors/Create.cs:54 | CreateContributorCommand |
| 3 | Full template use cases | Contributor | the new contributor | scrive | src/Clean.Architecture.UseCases/Contributors/Create/CreateContributorHandler.cs:17 | _repository.AddAsync |

### Contributor detail

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Full template contributor routes, Full template use cases, Contributor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Full template contributor routes | GET /Contributors/{ContributorId:int} |

**Effects**

| node | what |
| --- | --- |
| Full template contributor routes | the contributor, or 404 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Full template contributor routes | contributor id | chiama | src/Clean.Architecture.Web/Contributors/GetById.cs:18 | Get(GetContributorByIdRequest.Route) |
| 2 | Full template contributor routes | Full template use cases | GetContributorByIdQuery | chiama | src/Clean.Architecture.Web/Contributors/GetById.cs:47 | GetContributorByIdQuery |
| 3 | Contributor | Full template use cases | the contributor asked for | legge | src/Clean.Architecture.UseCases/Contributors/GetById/GetContributorByIdHandler.cs:15 | _repository.FirstOrDefaultAsync |

### Contributor rename

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Full template contributor routes, Full template use cases, Full template domain, Contributor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Full template contributor routes | PUT /Contributors/{ContributorId:int} |

**Effects**

| node | what |
| --- | --- |
| Contributor | the name updated, with the ContributorNameUpdatedEvent registered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Full template contributor routes | contributor id and new name | chiama | src/Clean.Architecture.Web/Contributors/Update.cs:20 | Put(UpdateContributorRequest.Route) |
| 2 | Full template contributor routes | Full template use cases | UpdateContributorCommand | chiama | src/Clean.Architecture.Web/Contributors/Update.cs:55 | _mediator.Send(cmd, ct) |
| 3 | Contributor | Full template use cases | the existing contributor | legge | src/Clean.Architecture.UseCases/Contributors/Update/UpdateContributorHandler.cs:11 | _repository.GetByIdAsync |
| 4 | Full template use cases | Full template domain | the new name | chiama | src/Clean.Architecture.UseCases/Contributors/Update/UpdateContributorHandler.cs:17 | UpdateName |
| 5 | Full template use cases | Contributor | the renamed contributor | scrive | src/Clean.Architecture.UseCases/Contributors/Update/UpdateContributorHandler.cs:19 | _repository.UpdateAsync |

### Contributor deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Full template contributor routes, Full template use cases, Full template domain, Contributor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Full template contributor routes | DELETE /Contributors/{ContributorId:int} |

**Effects**

| node | what |
| --- | --- |
| Contributor | the contributor deleted, with the ContributorDeletedEvent published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Full template contributor routes | contributor id | chiama | src/Clean.Architecture.Web/Contributors/Delete.cs:19 | Delete(DeleteContributorRequest.Route) |
| 2 | Full template contributor routes | Full template use cases | DeleteContributorCommand | chiama | src/Clean.Architecture.Web/Contributors/Delete.cs:48 | _mediator.Send(cmd, ct) |
| 3 | Full template use cases | Full template domain | contributor id | chiama | src/Clean.Architecture.UseCases/Contributors/Delete/DeleteContributorHandler.cs:11 | _deleteContributorService.DeleteContributor |
| 4 | Contributor | Full template domain | the existing contributor | legge | src/Clean.Architecture.Core/Services/DeleteContributorService.cs:21 | _repository.GetByIdAsync |
| 5 | Full template domain | Contributor | the contributor to remove | scrive | src/Clean.Architecture.Core/Services/DeleteContributorService.cs:24 | _repository.DeleteAsync |

### Renamed contributor e-mail notice

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Full template database, Full template domain, Full template infrastructure, SMTP |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Full template database | the save of a contributor whose name changed |

**Effects**

| node | what |
| --- | --- |
| SMTP | the e-mail «Contributor … Name Updated» sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Full template database | Full template domain | ContributorNameUpdatedEvent after the save | attiva | src/Clean.Architecture.Infrastructure/Data/EventDispatcherInterceptor.cs:27 | DispatchAndClearEvents |
| 2 | Full template domain | Full template infrastructure | recipient, subject and body of the notice | chiama | src/Clean.Architecture.Core/ContributorAggregate/Handlers/ContributorNameUpdatedEmailNotificationHandler.cs:14 | emailSender.SendEmailAsync |
| 3 | Full template infrastructure | SMTP | the e-mail message | trasferisce | src/Clean.Architecture.Infrastructure/Email/MimeKitEmailSender.cs:24 | client.SendAsync |

### Deleted contributor e-mail notice

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Full template domain, Full template infrastructure, SMTP |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Full template domain | the ContributorDeletedEvent published by DeleteContributorService |

**Effects**

| node | what |
| --- | --- |
| SMTP | the e-mail «Contributor Deleted» sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Full template domain | Full template infrastructure | recipient, subject and body of the notice | chiama | src/Clean.Architecture.Core/ContributorAggregate/Handlers/ContributorDeletedHandler.cs:13 | emailSender.SendEmailAsync |
| 2 | Full template infrastructure | SMTP | the e-mail message | trasferisce | src/Clean.Architecture.Infrastructure/Email/MimeKitEmailSender.cs:24 | client.SendAsync |

### Product list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Product routes, Minimal template infrastructure, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Product routes | GET /Products |

**Effects**

| node | what |
| --- | --- |
| Product routes | the page of products |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Product routes | request for a page of the list | chiama | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/List/ListEndpoint.cs:31 | Get("/Products") |
| 2 | Product routes | Minimal template infrastructure | page number and page size | chiama | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/List/ListProductsHandler.cs:15 | _query.ListAsync |
| 3 | Product | Minimal template infrastructure | product rows | legge | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/Queries/ListProductsQueryService.cs:13 | _db.Products |

### Product creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Product routes, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Product routes | POST /Products |

**Effects**

| node | what |
| --- | --- |
| Product | the product saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Product routes | name and unit price | chiama | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/Create/CreateEndpoint.cs:23 | Post("/Products") |
| 2 | Product routes | Product | the new product | scrive | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/Create/CreateEndpoint.cs:50 | _repository.AddAsync |

### Product detail

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Product routes, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Product routes | GET /Products/{ProductId} |

**Effects**

| node | what |
| --- | --- |
| Product routes | the product, or 404 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Product routes | product id | chiama | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/GetById/GetByIdEndpoint.cs:24 | Get(GetProductByIdRequest.Route) |
| 2 | Product | Product routes | the product asked for | legge | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/GetById/GetProductHandler.cs:14 | _repository.FirstOrDefaultAsync |

### Product addition to the cart

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Cart routes, Product, Minimal template domain, Cart |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Cart routes | POST /cart |

**Effects**

| node | what |
| --- | --- |
| Cart | the cart created or updated, returned with its total |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Cart routes | cart id (if any), product id and quantity | chiama | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartEndpoint.cs:27 | Post(AddToCartRequest.Route) |
| 2 | Product | Cart routes | the product and its price | legge | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartHandler.cs:19 | productRepository.FirstOrDefaultAsync |
| 3 | Cart | Cart routes | the existing cart, when a cart id is given | legge | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartHandler.cs:30 | cartRepository.FirstOrDefaultAsync |
| 4 | Cart routes | Minimal template domain | product, quantity and price of the line | chiama | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartHandler.cs:45 | cart.AddItem |
| 5 | Cart routes | Cart | the cart with the new line | scrive | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartHandler.cs:48 | cartRepository.UpdateAsync |

### Cart view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Cart routes, Cart |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Cart routes | GET /cart/{CartId} |

**Effects**

| node | what |
| --- | --- |
| Cart routes | the cart with its total, or 404 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Cart routes | cart id | chiama | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/GetById/GetByIdEndpoint.cs:24 | Get(GetCartRequest.Route) |
| 2 | Cart | Cart routes | the cart with its lines | legge | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/GetById/GetCartHandler.cs:13 | repository.FirstOrDefaultAsync |

### Cart checkout

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Cart routes, Cart, Guest user, Order |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Cart routes | POST /cart/{CartId}/checkout |

**Effects**

| node | what |
| --- | --- |
| Order | the order created, with no payment |
| Cart | the cart closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Cart routes | cart id and e-mail of the guest | chiama | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutEndpoint.cs:28 | Post(CheckoutRequest.Route) |
| 2 | Cart | Cart routes | the cart with its lines | legge | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutHandler.cs:24 | cartRepository.FirstOrDefaultAsync |
| 3 | Guest user | Cart routes | existing guest matching the e-mail, if any | legge | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutHandler.cs:31 | guestUserRepository.FirstOrDefaultAsync |
| 4 | Cart routes | Guest user | the guest with the e-mail, when new | scrive | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutHandler.cs:37 | guestUserRepository.AddAsync |
| 5 | Cart routes | Order | the order with the lines of the cart | scrive | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutHandler.cs:53 | orderRepository.AddAsync |
| 6 | Cart routes | Cart | the cart marked as deleted | scrive | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutHandler.cs:56 | cartRepository.UpdateAsync |

### Sample contributor list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, ToDo sample contributor routes, ToDo sample use cases, ToDo sample infrastructure, ToDo sample contributor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | ToDo sample contributor routes | GET /Contributors |

**Effects**

| node | what |
| --- | --- |
| ToDo sample contributor routes | the page of contributors |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | ToDo sample contributor routes | request for a page of the list | chiama | sample/src/NimblePros.SampleToDo.Web/Contributors/List.cs:13 | Get("/Contributors") |
| 2 | ToDo sample contributor routes | ToDo sample use cases | ListContributorsQuery | chiama | sample/src/NimblePros.SampleToDo.Web/Contributors/List.cs:50 | ListContributorsQuery |
| 3 | ToDo sample use cases | ToDo sample infrastructure | page number and page size | chiama | sample/src/NimblePros.SampleToDo.UseCases/Contributors/Queries/List/ListContributorsHandler.cs:16 | _query.ListAsync |
| 4 | ToDo sample contributor | ToDo sample infrastructure | contributor rows | legge | sample/src/NimblePros.SampleToDo.Infrastructure/Data/Queries/ListContributorsQueryService.cs:19 | FROM Contributors |

### Sample contributor creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, ToDo sample contributor routes, ToDo sample use cases, ToDo sample contributor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | ToDo sample contributor routes | POST /Contributors |

**Effects**

| node | what |
| --- | --- |
| ToDo sample contributor | the contributor saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | ToDo sample contributor routes | name of the contributor | chiama | sample/src/NimblePros.SampleToDo.Web/Contributors/Create.cs:24 | Post(CreateContributorRequest.Route) |
| 2 | ToDo sample contributor routes | ToDo sample use cases | CreateContributorCommand | chiama | sample/src/NimblePros.SampleToDo.Web/Contributors/Create.cs:53 | CreateContributorCommand |
| 3 | ToDo sample use cases | ToDo sample contributor | the new contributor | scrive | sample/src/NimblePros.SampleToDo.UseCases/Contributors/Commands/Create/CreateContributorHandler.cs:13 | _repository.AddAsync |

### Sample contributor detail

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, ToDo sample contributor routes, ToDo sample use cases, ToDo sample contributor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | ToDo sample contributor routes | GET /Contributors/{ContributorId:int} |

**Effects**

| node | what |
| --- | --- |
| ToDo sample contributor routes | the contributor, or 404 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | ToDo sample contributor routes | contributor id | chiama | sample/src/NimblePros.SampleToDo.Web/Contributors/GetById.cs:16 | Get(GetContributorByIdRequest.Route) |
| 2 | ToDo sample contributor routes | ToDo sample use cases | GetContributorByIdQuery | chiama | sample/src/NimblePros.SampleToDo.Web/Contributors/GetById.cs:45 | GetContributorByIdQuery |
| 3 | ToDo sample contributor | ToDo sample use cases | the contributor asked for | legge | sample/src/NimblePros.SampleToDo.UseCases/Contributors/Queries/GetById/GetContributorByIdHandler.cs:17 | _repository.FirstOrDefaultAsync |

### Sample contributor rename

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, ToDo sample contributor routes, ToDo sample use cases, ToDo sample domain, ToDo sample contributor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | ToDo sample contributor routes | PUT /Contributors/{ContributorId:int} |

**Effects**

| node | what |
| --- | --- |
| ToDo sample contributor | the name updated; the event is only logged |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | ToDo sample contributor routes | contributor id and new name | chiama | sample/src/NimblePros.SampleToDo.Web/Contributors/Update.cs:18 | Put(UpdateContributorRequest.Route) |
| 2 | ToDo sample contributor routes | ToDo sample use cases | UpdateContributorCommand | chiama | sample/src/NimblePros.SampleToDo.Web/Contributors/Update.cs:53 | _mediator.Send(cmd, ct) |
| 3 | ToDo sample contributor | ToDo sample use cases | the existing contributor | legge | sample/src/NimblePros.SampleToDo.UseCases/Contributors/Commands/Update/UpdateContributorHandler.cs:18 | _repository.SingleOrDefaultAsync |
| 4 | ToDo sample use cases | ToDo sample domain | the new name | chiama | sample/src/NimblePros.SampleToDo.UseCases/Contributors/Commands/Update/UpdateContributorHandler.cs:24 | UpdateName |
| 5 | ToDo sample use cases | ToDo sample contributor | the renamed contributor | scrive | sample/src/NimblePros.SampleToDo.UseCases/Contributors/Commands/Update/UpdateContributorHandler.cs:26 | _repository.UpdateAsync |

### Sample contributor deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, ToDo sample contributor routes, ToDo sample use cases, ToDo sample domain, ToDo sample contributor, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | ToDo sample contributor routes | DELETE /Contributors/{ContributorId:int} |

**Effects**

| node | what |
| --- | --- |
| ToDo sample contributor | the contributor deleted |
| Project | the items that were assigned to them have no assignee |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | ToDo sample contributor routes | contributor id | chiama | sample/src/NimblePros.SampleToDo.Web/Contributors/Delete.cs:18 | Delete(DeleteContributorRequest.Route) |
| 2 | ToDo sample contributor routes | ToDo sample use cases | DeleteContributorCommand | chiama | sample/src/NimblePros.SampleToDo.Web/Contributors/Delete.cs:47 | _mediator.Send(cmd, ct) |
| 3 | ToDo sample use cases | ToDo sample domain | contributor id | chiama | sample/src/NimblePros.SampleToDo.UseCases/Contributors/Commands/Delete/DeleteContributorHandler.cs:17 | _deleteContributorService.DeleteContributor |
| 4 | ToDo sample contributor | ToDo sample domain | the existing contributor | legge | sample/src/NimblePros.SampleToDo.Core/Services/DeleteContributorService.cs:26 | _repository.GetByIdAsync |
| 5 | ToDo sample domain | ToDo sample contributor | the contributor to remove | scrive | sample/src/NimblePros.SampleToDo.Core/Services/DeleteContributorService.cs:29 | _repository.DeleteAsync |
| 6 | Project | ToDo sample domain | projects with items assigned to the deleted contributor | legge | sample/src/NimblePros.SampleToDo.Core/ContributorAggregate/Handlers/ContributorDeletedHandler.cs:25 | _repository.ListAsync |
| 7 | ToDo sample domain | Project | the projects whose items lose the deleted assignee | scrive | sample/src/NimblePros.SampleToDo.Core/ContributorAggregate/Handlers/ContributorDeletedHandler.cs:32 | _repository.UpdateAsync |

### Project creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Project routes, ToDo sample use cases, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Project routes | POST /Projects |

**Effects**

| node | what |
| --- | --- |
| Project | the project saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Project routes | name of the project | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/Create.cs:14 | Post(CreateProjectRequest.Route) |
| 2 | Project routes | ToDo sample use cases | CreateProjectCommand | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/Create.cs:43 | CreateProjectCommand |
| 3 | ToDo sample use cases | Project | the new project | scrive | sample/src/NimblePros.SampleToDo.UseCases/Projects/Create/CreateProjectHandler.cs:14 | _repository.AddAsync |

### Project list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Project routes, ToDo sample use cases, ToDo sample infrastructure, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Project routes | GET /Projects |

**Effects**

| node | what |
| --- | --- |
| Project routes | the list of projects |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Project routes | request for the list | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/List.cs:14 | Get($"/{nameof(Project)}s") |
| 2 | Project routes | ToDo sample use cases | ListProjectsShallowQuery | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/List.cs:51 | ListProjectsShallowQuery |
| 3 | ToDo sample use cases | ToDo sample infrastructure | request for the projects without their items | chiama | sample/src/NimblePros.SampleToDo.UseCases/Projects/ListShallow/ListProjectsShallowHandler.cs:10 | _query.ListAsync |
| 4 | Project | ToDo sample infrastructure | id and name of the projects | legge | sample/src/NimblePros.SampleToDo.Infrastructure/Data/Queries/ListProjectsShallowQueryService.cs:13 | FROM Projects |

### Project detail

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Project routes, ToDo sample use cases, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Project routes | GET /Projects/{ProjectId:int} |

**Effects**

| node | what |
| --- | --- |
| Project routes | the project with its items, or 404 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Project routes | project id | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/GetById.cs:16 | Get(GetProjectByIdRequest.Route) |
| 2 | Project routes | ToDo sample use cases | GetProjectWithAllItemsQuery | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/GetById.cs:53 | mediator.Send(command, ct) |
| 3 | Project | ToDo sample use cases | the project with all its items | legge | sample/src/NimblePros.SampleToDo.UseCases/Projects/GetWithAllItems/GetProjectWithAllItemsHandler.cs:21 | _repository.FirstOrDefaultAsync |

### Project rename

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Project routes, ToDo sample use cases, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Project routes | PUT /Projects/{ProjectId:int} |

**Effects**

| node | what |
| --- | --- |
| Project | the name updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Project routes | project id and new name | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/Update.cs:18 | Put(UpdateProjectRequest.Route) |
| 2 | Project routes | ToDo sample use cases | UpdateProjectCommand | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/Update.cs:53 | _mediator.Send(cmd, ct) |
| 3 | Project | ToDo sample use cases | the existing project | legge | sample/src/NimblePros.SampleToDo.UseCases/Projects/Update/UpdateProjectHandler.cs:16 | _repository.GetByIdAsync |
| 4 | ToDo sample use cases | Project | the renamed project | scrive | sample/src/NimblePros.SampleToDo.UseCases/Projects/Update/UpdateProjectHandler.cs:24 | _repository.UpdateAsync |

### Project deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Project routes, ToDo sample use cases, Project |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Project routes | DELETE /Projects/{ProjectId:int} |

**Effects**

| node | what |
| --- | --- |
| Project | the project deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Project routes | project id | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/Delete.cs:18 | Delete(DeleteProjectRequest.Route) |
| 2 | Project routes | ToDo sample use cases | DeleteProjectCommand | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/Delete.cs:47 | _mediator.Send(cmd, ct) |
| 3 | Project | ToDo sample use cases | the existing project | legge | sample/src/NimblePros.SampleToDo.UseCases/Projects/Delete/DeleteProjectHandler.cs:16 | _repository.GetByIdAsync |
| 4 | ToDo sample use cases | Project | the project to remove | scrive | sample/src/NimblePros.SampleToDo.UseCases/Projects/Delete/DeleteProjectHandler.cs:22 | _repository.DeleteAsync |

### ToDo item addition to a project

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Project routes, ToDo sample use cases, ToDo sample domain, Project, ToDo item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Project routes | POST /Projects/{ProjectId:int}/ToDoItems |

**Effects**

| node | what |
| --- | --- |
| ToDo item | the item saved in the project |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Project routes | project id, title, description and assignee | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/CreateToDoItem.cs:19 | Post(CreateToDoItemRequest.Route) |
| 2 | Project routes | ToDo sample use cases | AddToDoItemCommand | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/CreateToDoItem.cs:60 | _mediator.Send(command) |
| 3 | Project | ToDo sample use cases | the target project with its items | legge | sample/src/NimblePros.SampleToDo.UseCases/Projects/AddToDoItem/AddToDoItemHandler.cs:19 | _repository.FirstOrDefaultAsync |
| 4 | ToDo sample use cases | ToDo sample domain | the new item | chiama | sample/src/NimblePros.SampleToDo.UseCases/Projects/AddToDoItem/AddToDoItemHandler.cs:31 | entity.AddItem |
| 5 | ToDo sample use cases | ToDo item | the project with the new item | scrive | sample/src/NimblePros.SampleToDo.UseCases/Projects/AddToDoItem/AddToDoItemHandler.cs:32 | _repository.UpdateAsync |

### ToDo item completion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Project routes, ToDo sample use cases, ToDo sample domain, Project, ToDo item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Project routes | POST /Projects/{ProjectId:int}/ToDoItems/{ToDoItemId:int} |

**Effects**

| node | what |
| --- | --- |
| ToDo item | the item done, with the ToDoItemCompletedEvent registered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Project routes | project id and item id | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/MarkItemComplete.cs:15 | Post(MarkItemCompleteRequest.Route) |
| 2 | Project routes | ToDo sample use cases | MarkToDoItemCompleteCommand | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/MarkItemComplete.cs:32 | _mediator.Send(command) |
| 3 | Project | ToDo sample use cases | the project with its items | legge | sample/src/NimblePros.SampleToDo.UseCases/Projects/MarkToDoItemComplete/MarkToDoItemCompleteHandler.cs:19 | _repository.FirstOrDefaultAsync |
| 4 | ToDo sample use cases | ToDo sample domain | the item to close | chiama | sample/src/NimblePros.SampleToDo.UseCases/Projects/MarkToDoItemComplete/MarkToDoItemCompleteHandler.cs:25 | item.MarkComplete() |
| 5 | ToDo sample use cases | ToDo item | the item marked as done | scrive | sample/src/NimblePros.SampleToDo.UseCases/Projects/MarkToDoItemComplete/MarkToDoItemCompleteHandler.cs:26 | _repository.UpdateAsync |

### Incomplete ToDo item list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API user, Project routes, ToDo sample use cases, ToDo sample infrastructure, ToDo item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Project routes | GET /Projects/{ProjectId}/IncompleteItems |

**Effects**

| node | what |
| --- | --- |
| Project routes | the items still to do |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API user | Project routes | project id | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/ListIncompleteItems.cs:19 | Get(ListIncompleteItemsRequest.Route) |
| 2 | Project routes | ToDo sample use cases | ListIncompleteItemsByProjectQuery | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/ListIncompleteItems.cs:27 | ListIncompleteItemsByProjectQuery |
| 3 | ToDo sample use cases | ToDo sample infrastructure | project id | chiama | sample/src/NimblePros.SampleToDo.UseCases/Projects/ListIncompleteItems/ListIncompleteItemsByProjectHandler.cs:15 | _query.ListAsync |
| 4 | ToDo item | ToDo sample infrastructure | the items of the project that are not done | legge | sample/src/NimblePros.SampleToDo.Infrastructure/Data/Queries/ListIncompleteItemsQueryService.cs:20 | _db.ToDoItems.FromSql |

### Completed ToDo item e-mail notice

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | ToDo sample database, ToDo sample domain, ToDo sample infrastructure, SMTP |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | ToDo sample database | the save of an item just marked as done |

**Effects**

| node | what |
| --- | --- |
| SMTP | the e-mail «… was completed.» sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | ToDo sample database | ToDo sample domain | ToDoItemCompletedEvent after the save | attiva | sample/src/NimblePros.SampleToDo.Infrastructure/Data/EventDispatchInterceptor.cs:28 | DispatchAndClearEvents |
| 2 | ToDo sample domain | ToDo sample infrastructure | recipient, subject and body of the notice | chiama | sample/src/NimblePros.SampleToDo.Core/ProjectAggregate/Handlers/ItemCompletedEmailNotificationHandler.cs:23 | _emailSender.SendEmailAsync |
| 3 | ToDo sample infrastructure | SMTP | the e-mail message | trasferisce | sample/src/NimblePros.SampleToDo.Infrastructure/Email/MimeKitEmailSender.cs:29 | client.SendAsync |

### Solution creation from a template

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, NuGet, Full template definition, Minimal template definition |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Full template definition | dotnet new clean-arch -o Name |
| comando | Minimal template definition | dotnet new min-clean -o Name |

**Effects**

| node | what |
| --- | --- |
| Full template definition | a new solution where Clean.Architecture is replaced by the chosen name |
| Minimal template definition | a new solution where MinimalClean.Architecture is replaced by the chosen name |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | NuGet | Full template definition | the installed template package | trasferisce | CleanArchitecture.nuspec:4 | Ardalis.CleanArchitecture.Template |
| 2 | NuGet | Minimal template definition | the installed template package | trasferisce | MinimalClean.nuspec:4 | Ardalis.MinimalClean.Template |
| 3 | Developer | Full template definition | the name of the new solution | usa | .template.config/template.json:15 | "shortName": "clean-arch" |
| 4 | Developer | Minimal template definition | the name of the new solution | usa | MinimalClean/.template.config/template.json:16 | "shortName": "min-clean" |

### API reference lookup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Full template API reference, Full template contributor routes, Minimal template API reference, Product routes, Cart routes, ToDo sample API reference, ToDo sample contributor routes, Project routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Full template API reference | the browser opened on the launchUrl at start |
| controllo dell'interfaccia | Minimal template API reference | the browser opened on the launchUrl at start |
| controllo dell'interfaccia | ToDo sample API reference | the browser opened on the launchUrl at start |

**Effects**

| node | what |
| --- | --- |
| Full template API reference | the list of the full template endpoints, which can be tried from the page |
| Minimal template API reference | the list of the minimal template endpoints, which can be tried from the page |
| ToDo sample API reference | the list of the sample endpoints, which can be tried from the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Full template API reference | opening of the Scalar page | usa | src/Clean.Architecture.Web/Properties/launchSettings.json:14 | "launchUrl": "scalar" |
| 2 | Full template contributor routes | Full template API reference | the OpenAPI description of the endpoints | legge | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs:26 | UseSwaggerGen |
| 3 | Developer | Minimal template API reference | opening of the Scalar page | usa | MinimalClean/src/MinimalClean.Architecture.Web/Properties/launchSettings.json:6 | "launchUrl": "scalar" |
| 4 | Product routes | Minimal template API reference | the OpenAPI description of the product endpoints | legge | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs:30 | UseSwaggerGen |
| 5 | Cart routes | Minimal template API reference | the OpenAPI description of the cart endpoints | legge | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs:30 | UseSwaggerGen |
| 6 | Developer | ToDo sample API reference | opening of the Swagger UI page | usa | sample/src/NimblePros.SampleToDo.Web/Properties/launchSettings.json:14 | "launchUrl": "swagger" |
| 7 | ToDo sample contributor routes | ToDo sample API reference | the OpenAPI description of the contributor endpoints | legge | sample/src/NimblePros.SampleToDo.Web/Configurations/MiddlewareConfig.cs:24 | UseSwaggerGen |
| 8 | Project routes | ToDo sample API reference | the OpenAPI description of the project and to-do item endpoints | legge | sample/src/NimblePros.SampleToDo.Web/Configurations/MiddlewareConfig.cs:24 | UseSwaggerGen |

### Full template start with Aspire

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Developer, Full template Aspire host, Microsoft SQL Server, Papercut SMTP, Full template API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Full template Aspire host | dotnet run --project src/Clean.Architecture.AspireHost |

**Effects**

| node | what |
| --- | --- |
| Full template API | the API listening, after the database and the test mail server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Full template Aspire host | the start command | attiva | src/Clean.Architecture.AspireHost/AppHost.cs:3 | DistributedApplication.CreateBuilder |
| 2 | Full template Aspire host | Microsoft SQL Server | the persistent container and the cleanarchitecture database | attiva | src/Clean.Architecture.AspireHost/AppHost.cs:6 | AddSqlServer("sqlserver") |
| 3 | Full template Aspire host | Papercut SMTP | the container with ports 25 and 37408 | attiva | src/Clean.Architecture.AspireHost/AppHost.cs:13 | AddContainer("papercut" |
| 4 | Full template Aspire host | Full template API | the Web project with the cleanarchitecture connection string | attiva | src/Clean.Architecture.AspireHost/AppHost.cs:29 | AddProject<Projects.Clean_Architecture_Web> |

### Minimal template start with Aspire

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Developer, Minimal template Aspire host, Microsoft SQL Server, Papercut SMTP, Minimal template API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Minimal template Aspire host | dotnet run --project src/MinimalClean.Architecture.AspireHost |

**Effects**

| node | what |
| --- | --- |
| Minimal template API | the API listening on https://localhost:57379 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Minimal template Aspire host | the start command | attiva | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:3 | DistributedApplication.CreateBuilder |
| 2 | Minimal template Aspire host | Microsoft SQL Server | the persistent container and the AppDb database | attiva | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:6 | AddSqlServer("sqlserver") |
| 3 | Minimal template Aspire host | Papercut SMTP | the container with ports 25 and 37408 | attiva | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:13 | AddContainer("papercut" |
| 4 | Minimal template Aspire host | Minimal template API | the Web project with the AppDb connection string | attiva | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:29 | AddProject<Projects.MinimalClean_Architecture_Web> |

### ToDo sample start with Aspire

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Developer, ToDo sample Aspire host, Papercut SMTP, ToDo sample API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | ToDo sample Aspire host | dotnet run on the NimblePros.SampleToDo.AspireHost project |

**Effects**

| node | what |
| --- | --- |
| ToDo sample API | the API listening, checked on /health |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | ToDo sample Aspire host | the start command | attiva | sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:3 | DistributedApplication.CreateBuilder |
| 2 | ToDo sample Aspire host | Papercut SMTP | the container with ports 25 and 37408 | attiva | sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:6 | AddContainer("papercut" |
| 3 | ToDo sample Aspire host | ToDo sample API | the Web project with the Papercut addresses in its environment | attiva | sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:22 | AddProject<Projects.NimblePros_SampleToDo_Web> |

### Full template database migration and seeding

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Full template API, Full template database, Contributor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Full template API | the start in Development, or with Database:ApplyMigrationsOnStartup set to true |

**Effects**

| node | what |
| --- | --- |
| Full template database | the schema up to date |
| Contributor | the sample contributors |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Full template API | Full template database | the schema: migrations on SQL Server, EnsureCreated on SQLite | scrive | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs:78 | MigrateAsync |
| 2 | Full template API | Contributor | 27 sample contributors, when the table is empty | scrive | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs:99 | SeedData.InitializeAsync |

### Minimal template database migration and seeding

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Minimal template API, Minimal template database, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Minimal template API | every start of the API |

**Effects**

| node | what |
| --- | --- |
| Minimal template database | the schema up to date |
| Product | the sample products |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Minimal template API | Minimal template database | the pending migrations; in Development the database is dropped first when RecreateOnStartup is true | scrive | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs:65 | MigrateAsync |
| 2 | Minimal template API | Product | ten sample products, when there is none | scrive | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs:69 | SeedData.InitializeAsync |

### ToDo sample database creation and seeding

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | ToDo sample API, ToDo sample database, ToDo sample contributor, Project, ToDo item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | ToDo sample API | every start of the API |

**Effects**

| node | what |
| --- | --- |
| ToDo sample database | the schema created |
| ToDo sample contributor | 27 sample contributors seeded |
| Project | one sample project seeded; existing data is deleted when ToDoItems is empty |
| ToDo item | three sample items seeded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | ToDo sample API | ToDo sample database | the schema, created without migrations | scrive | sample/src/NimblePros.SampleToDo.Web/Configurations/MiddlewareConfig.cs:44 | EnsureCreated |
| 2 | ToDo sample API | ToDo sample contributor | 27 sample contributors, when ToDoItems is empty | scrive | sample/src/NimblePros.SampleToDo.Web/SeedData.cs:66 | dbContext.Contributors.Add |
| 3 | ToDo sample API | Project | one sample project, when ToDoItems is empty | scrive | sample/src/NimblePros.SampleToDo.Web/SeedData.cs:78 | dbContext.Projects.Add |
| 4 | ToDo sample API | ToDo item | three sample items attached to the project | scrive | sample/src/NimblePros.SampleToDo.Web/SeedData.cs:75 | TestProject1.AddItem |

### Telemetry to the Aspire dashboard

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Full template API, Full template service defaults, Minimal template API, Minimal template service defaults, ToDo sample API, ToDo sample service defaults, Aspire Dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Full template API | the start with OTEL_EXPORTER_OTLP_ENDPOINT set |
| avvio di un processo | Minimal template API | the start with OTEL_EXPORTER_OTLP_ENDPOINT set |
| avvio di un processo | ToDo sample API | the start with OTEL_EXPORTER_OTLP_ENDPOINT set |

**Effects**

| node | what |
| --- | --- |
| Aspire Dashboard | logs, metrics and traces of each Web project |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Full template API | Full template service defaults | the application builder | chiama | src/Clean.Architecture.Web/Program.cs:5 | AddServiceDefaults |
| 2 | Full template service defaults | Aspire Dashboard | logs, metrics and traces | trasferisce | src/Clean.Architecture.ServiceDefaults/Extensions.cs:87 | UseOtlpExporter |
| 3 | Minimal template API | Minimal template service defaults | the application builder | chiama | MinimalClean/src/MinimalClean.Architecture.Web/Program.cs:8 | AddServiceDefaults |
| 4 | Minimal template service defaults | Aspire Dashboard | logs, metrics and traces | trasferisce | MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/Extensions.cs:87 | UseOtlpExporter |
| 5 | ToDo sample API | ToDo sample service defaults | the application builder | chiama | sample/src/NimblePros.SampleToDo.Web/Program.cs:19 | AddServiceDefaults |
| 6 | ToDo sample service defaults | Aspire Dashboard | logs, metrics and traces | trasferisce | sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs:87 | UseOtlpExporter |

### Service health check

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Full template API, Full template service defaults, Minimal template API, Minimal template service defaults, ToDo sample Aspire host, ToDo sample API, ToDo sample service defaults |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | ToDo sample service defaults | GET /health and GET /alive, in Development only |
| rotta | Full template service defaults | GET /health and GET /alive, in Development only |
| rotta | Minimal template service defaults | GET /health and GET /alive, in Development only |

**Effects**

| node | what |
| --- | --- |
| Full template service defaults | the health status of the full template API |
| Minimal template service defaults | the health status of the minimal template API |
| ToDo sample service defaults | the health status of the ToDo sample API |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Full template API | Full template service defaults | the mapping of /health and /alive | chiama | src/Clean.Architecture.Web/Program.cs:32 | MapDefaultEndpoints |
| 2 | Minimal template API | Minimal template service defaults | the mapping of /health and /alive | chiama | MinimalClean/src/MinimalClean.Architecture.Web/Program.cs:29 | MapDefaultEndpoints |
| 3 | ToDo sample API | ToDo sample service defaults | the mapping of /health and /alive | chiama | sample/src/NimblePros.SampleToDo.Web/Configurations/MiddlewareConfig.cs:30 | MapDefaultEndpoints |
| 4 | ToDo sample Aspire host | ToDo sample service defaults | the health request | chiama | sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:23 | WithHttpHealthCheck("/health") |

### Query result caching

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Project routes, ToDo sample contributor routes, Query cache, ToDo sample use cases |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Project routes | GET /Projects, GET /Projects/{ProjectId:int} and GET /Projects/{ProjectId}/IncompleteItems |
| rotta | ToDo sample contributor routes | GET /Contributors and GET /Contributors/{ContributorId:int} |

**Effects**

| node | what |
| --- | --- |
| Query cache | the result kept in memory (10 seconds by default; queries declare «Short» and «Long» profiles) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Project routes | Query cache | an ICacheable project query with its key | chiama | sample/src/NimblePros.SampleToDo.Web/Projects/GetById.cs:53 | mediator.Send(command, ct) |
| 2 | ToDo sample contributor routes | Query cache | an ICacheable contributor query with its key | chiama | sample/src/NimblePros.SampleToDo.Web/Contributors/List.cs:50 | ListContributorsQuery |
| 3 | Query cache | ToDo sample use cases | the query, when its key is not in memory | chiama | sample/src/NimblePros.SampleToDo.Web/CachingBehavior.cs:49 | next(request, cancellationToken) |

### ToDo sample file log

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | ToDo sample API, log.txt file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | ToDo sample API | Serilog configured from the Serilog section of appsettings.json |

**Effects**

| node | what |
| --- | --- |
| log.txt file | one log file a day |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | ToDo sample API | log.txt file | the log lines | scrive | sample/src/NimblePros.SampleToDo.Web/appsettings.json:21 | "path": "log.txt" |

### Localized project messages

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | ToDo sample API, Localized texts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | ToDo sample API | every request, with its culture among en, fr and fa |

**Effects**

| node | what |
| --- | --- |
| ToDo sample API | the error messages of the projects in the language asked for |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Localized texts | ToDo sample API | the messages in the language of the request | legge | sample/src/NimblePros.SampleToDo.Web/Program.cs:71 | options.ResourcesPath = "i18n" |

### Full template continuous verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, Full template, Full template tests, Full template API, Microsoft SQL Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | a push or a pull request |

**Effects**

| node | what |
| --- | --- |
| GitHub Actions | the outcome of the tests, with TRX results and coverage as artifacts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Full template | the sources to build on Windows, Linux and macOS | usa | .github/workflows/cross-platform-build-test.yml:63 | dotnet build Clean.Architecture.slnx |
| 2 | GitHub Actions | Full template tests | the run of unit, integration and functional tests | attiva | .github/workflows/cross-platform-build-test.yml:68 | dotnet test tests/Clean.Architecture.UnitTests |
| 3 | Full template tests | Full template API | HTTP requests to the API hosted in memory | chiama | tests/Clean.Architecture.FunctionalTests/ApiEndpoints/ContributorList.cs:14 | "/Contributors" |
| 4 | Full template tests | Microsoft SQL Server | the test container, where Docker has Linux containers | attiva | tests/Clean.Architecture.FunctionalTests/CustomWebApplicationFactory.cs:77 | new MsSqlBuilder( |

### Minimal template continuous verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, Minimal template |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | a push or a pull request that touches MinimalClean/ |

**Effects**

| node | what |
| --- | --- |
| GitHub Actions | the outcome of the build alone: the minimal template has no tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Minimal template | the sources to build on Windows, Linux and macOS | usa | .github/workflows/cross-platform-build-test-minimal.yml:47 | dotnet build MinimalClean/MinimalClean.Architecture.slnx |

### ToDo sample continuous verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, ToDo sample, ToDo sample tests, ToDo sample API, Papercut SMTP |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | a push or a pull request |

**Effects**

| node | what |
| --- | --- |
| GitHub Actions | the outcome of the tests, with TRX results as artifacts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | ToDo sample | the sources to build on Linux | usa | .github/workflows/cross-platform-build-test.yml:137 | dotnet build sample/NimblePros.SampleToDo.slnx |
| 2 | GitHub Actions | ToDo sample tests | the run of unit, integration and functional tests | attiva | .github/workflows/cross-platform-build-test.yml:146 | NimblePros.SampleToDo.FunctionalTests.csproj |
| 3 | ToDo sample tests | ToDo sample API | HTTP requests to the API hosted in memory | chiama | sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorList.cs:19 | "/Contributors" |
| 4 | ToDo sample tests | Papercut SMTP | the test mail container on port 25 | attiva | sample/tests/NimblePros.SampleToDo.FunctionalTests/Fixtures/SmtpServerFixture.cs:15 | new ContainerBuilder(SmtpServerImageName) |

### Template publication to NuGet

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, GitHub Actions, Full template definition, Minimal template definition, NuGet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | a v* tag, a published release or workflow_dispatch (publish-templates.yml; publish.yml does the same for the full template alone) |

**Effects**

| node | what |
| --- | --- |
| NuGet | Ardalis.CleanArchitecture.Template and Ardalis.MinimalClean.Template published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | GitHub Actions | a v* tag, a release, or a manual start with the choice of the templates | attiva | .github/workflows/publish-templates.yml:9 | workflow_dispatch |
| 2 | GitHub Actions | Full template definition | the files to pack | usa | .github/workflows/publish-templates.yml:95 | nuget pack CleanArchitecture.nuspec |
| 3 | GitHub Actions | Minimal template definition | the files to pack | usa | .github/workflows/publish-templates.yml:99 | nuget pack MinimalClean.nuspec |
| 4 | GitHub Actions | NuGet | the .nupkg packages of the templates | trasferisce | .github/workflows/publish-templates.yml:142 | dotnet nuget push |

### Documentation publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Cloudflare Pages, GitHub Actions, Documentation site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Cloudflare Pages | a push (Git integration of Cloudflare Pages) |
| evento del repository | GitHub Actions | a push to main or a pull request that touches docs/ |

**Effects**

| node | what |
| --- | --- |
| Documentation site | the site updated at cleanarchitecture.ardalis.com |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cloudflare Pages | Documentation site | the Hugo sources, built with build.sh and published | usa | docs/build.sh:4 | Used by Cloudflare Pages |
| 2 | GitHub Actions | Documentation site | the checking build, also for pull requests from forks | chiama | .github/workflows/docs-build.yml:48 | bash docs/build.sh |

### Old documentation redirect

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, GitHub Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | a push to main that touches hugo-docs.yml, or a manual start |

**Effects**

| node | what |
| --- | --- |
| GitHub Pages | every old address forwards to the same path on the new site |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | GitHub Pages | the index.html and 404.html pages that forward to the new domain | trasferisce | .github/workflows/hugo-docs.yml:78 | actions/deploy-pages |

### CodeQL security analysis

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | GitHub Actions, Full template |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | GitHub Actions | the first day of the month at 8 UTC, or a manual start |

**Effects**

| node | what |
| --- | --- |
| GitHub Actions | the security alerts of the repository |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Full template | GitHub Actions | the C# code built for the analysis | legge | .github/workflows/codeql-analysis.yml:53 | dotnet build ./Clean.Architecture.slnx |

### Bug reproduction on video

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, Full template API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | the bug label on a pull request of the repository, or a manual start |

**Effects**

| node | what |
| --- | --- |
| GitHub Actions | video, traces and logs as artifacts, with a comment on the issue |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Full template API | the start of the API on http://127.0.0.1:5010 | attiva | .github/workflows/repro-bug.yml:44 | dotnet run --project src/Clean.Architecture.Web/Clean.Architecture.Web.csproj |
| 2 | GitHub Actions | Full template API | the visit of Playwright to the address of the API, recorded on video | chiama | .github/workflows/repro-bug.yml:263 | page.goto(process.env.APP_URL |

### Dependency update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Dependabot, Full template, Minimal template, ToDo sample |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | every day |

**Effects**

| node | what |
| --- | --- |
| Dependabot | one pull request per group of updates, the same for the three solutions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Full template | Dependabot | the package versions of Directory.Packages.props | legge | .github/dependabot.yml:8 | - "/" |
| 2 | Minimal template | Dependabot | the package versions of Directory.Packages.props | legge | .github/dependabot.yml:9 | - "/MinimalClean" |
| 3 | ToDo sample | Dependabot | the package versions of Directory.Packages.props | legge | .github/dependabot.yml:10 | - "/sample" |

### Package versions of the three solutions

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Full template, Minimal template, ToDo sample |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Full template | a version changed in Directory.Packages.props |

**Effects**

| node | what |
| --- | --- |
| Minimal template | MinimalClean/Directory.Packages.props kept equal |
| ToDo sample | sample/Directory.Packages.props kept equal |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Full template | Minimal template | the version of each NuGet package | stessa informazione | MinimalClean/Directory.Packages.props:14 | FastEndpoints" Version="9.0.0" |
| 2 | Full template | ToDo sample | the version of each NuGet package | stessa informazione | sample/Directory.Packages.props:14 | FastEndpoints" Version="9.0.0" |

### Local address of the minimal API

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Minimal template Aspire host, Minimal template API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Minimal template API | applicationUrl of the https profile in launchSettings.json |

**Effects**

| node | what |
| --- | --- |
| Minimal template Aspire host | the same address written in WithUrl |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Minimal template API | Minimal template Aspire host | https://localhost:57379 | stessa informazione | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:34 | Match launchSettings |

### Mail server port

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Full template Aspire host, Full template infrastructure, Full template API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Full template Aspire host | the SMTP port of Papercut in AppHost.cs (e.Port = 25) |

**Effects**

| node | what |
| --- | --- |
| Full template infrastructure | the same port in the default of MailserverConfiguration |
| Full template API | the same port in appsettings.json: it is the only link between the API and Papercut |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Full template Aspire host | Full template infrastructure | port 25 | stessa informazione | src/Clean.Architecture.Infrastructure/Email/MailserverConfiguration.cs:6 | Port { get; set; } = 25 |
| 2 | Full template Aspire host | Full template API | port 25 | stessa informazione | src/Clean.Architecture.Web/appsettings.json:47 | "Port": 25 |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| dotnet-project | src/Clean.Architecture.AspireHost | src/Clean.Architecture.AspireHost/Clean.Architecture.AspireHost.csproj |
| dotnet-project | src/Clean.Architecture.Core | src/Clean.Architecture.Core/Clean.Architecture.Core.csproj |
| dotnet-project | src/Clean.Architecture.Infrastructure | src/Clean.Architecture.Infrastructure/Clean.Architecture.Infrastructure.csproj |
| dotnet-project | src/Clean.Architecture.ServiceDefaults | src/Clean.Architecture.ServiceDefaults/Clean.Architecture.ServiceDefaults.csproj |
| dotnet-project | src/Clean.Architecture.UseCases | src/Clean.Architecture.UseCases/Clean.Architecture.UseCases.csproj |
| dotnet-project | src/Clean.Architecture.Web | src/Clean.Architecture.Web/Clean.Architecture.Web.csproj |
| dotnet-project | tests/Clean.Architecture.AspireTests | tests/Clean.Architecture.AspireTests/Clean.Architecture.AspireTests.csproj |
| dotnet-project | tests/Clean.Architecture.FunctionalTests | tests/Clean.Architecture.FunctionalTests/Clean.Architecture.FunctionalTests.csproj |
| dotnet-project | tests/Clean.Architecture.IntegrationTests | tests/Clean.Architecture.IntegrationTests/Clean.Architecture.IntegrationTests.csproj |
| dotnet-project | tests/Clean.Architecture.UnitTests | tests/Clean.Architecture.UnitTests/Clean.Architecture.UnitTests.csproj |
| dotnet-project | MinimalClean/src/MinimalClean.Architecture.AspireHost | MinimalClean/src/MinimalClean.Architecture.AspireHost/MinimalClean.Architecture.AspireHost.csproj |
| dotnet-project | MinimalClean/src/MinimalClean.Architecture.ServiceDefaults | MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/MinimalClean.Architecture.ServiceDefaults.csproj |
| dotnet-project | MinimalClean/src/MinimalClean.Architecture.Web | MinimalClean/src/MinimalClean.Architecture.Web/MinimalClean.Architecture.Web.csproj |
| dotnet-project | sample/src/NimblePros.SampleToDo.AspireHost | sample/src/NimblePros.SampleToDo.AspireHost/NimblePros.SampleToDo.AspireHost.csproj |
| dotnet-project | sample/src/NimblePros.SampleToDo.Core | sample/src/NimblePros.SampleToDo.Core/NimblePros.SampleToDo.Core.csproj |
| dotnet-project | sample/src/NimblePros.SampleToDo.Infrastructure | sample/src/NimblePros.SampleToDo.Infrastructure/NimblePros.SampleToDo.Infrastructure.csproj |
| dotnet-project | sample/src/NimblePros.SampleToDo.ServiceDefaults | sample/src/NimblePros.SampleToDo.ServiceDefaults/NimblePros.SampleToDo.ServiceDefaults.csproj |
| dotnet-project | sample/src/NimblePros.SampleToDo.UseCases | sample/src/NimblePros.SampleToDo.UseCases/NimblePros.SampleToDo.UseCases.csproj |
| dotnet-project | sample/src/NimblePros.SampleToDo.Web | sample/src/NimblePros.SampleToDo.Web/NimblePros.SampleToDo.Web.csproj |
| dotnet-project | sample/tests/NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/NimblePros.SampleToDo.FunctionalTests.csproj |
| dotnet-project | sample/tests/NimblePros.SampleToDo.IntegrationTests | sample/tests/NimblePros.SampleToDo.IntegrationTests/NimblePros.SampleToDo.IntegrationTests.csproj |
| dotnet-project | sample/tests/NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/NimblePros.SampleToDo.UnitTests.csproj |
| dotnet-solution | . | Clean.Architecture.slnx |
| dotnet-solution | MinimalClean | MinimalClean/MinimalClean.Architecture.slnx |
| dotnet-solution | sample | sample/NimblePros.SampleToDo.slnx |
| hugo-site | docs | docs/hugo.toml |

## 6. Modules

| name | root | tool | manifest | lockfile | packaging | aggregates | languages | toolchains | technologies | package_versions | template | solution | sdk | libraries | theme |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Clean.Architecture | . | dotnet | Clean.Architecture.slnx |  | solution | Clean.Architecture.Core, Clean.Architecture.Infrastructure, Clean.Architecture.UseCases, Clean.Architecture.Web, Clean.Architecture.AspireHost, Clean.Architecture.ServiceDefaults, Clean.Architecture.FunctionalTests, Clean.Architecture.IntegrationTests, Clean.Architecture.UnitTests |  | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}]` |  | Directory.Packages.props | `{"short_name": "clean-arch", "declared_in": ".template.config/template.json", "package": "CleanArchitecture.nuspec"}` |  |  |  |  |
| Clean.Architecture.Core | src/Clean.Architecture.Core | dotnet | src/Clean.Architecture.Core/Clean.Architecture.Core.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "Directory.Build.props"}]` | Mediator, Vogen, Ardalis.SharedKernel, Ardalis.Specification, Ardalis.Result, Ardalis.GuardClauses, Ardalis.SmartEnum |  |  | Clean.Architecture | Microsoft.NET.Sdk | Ardalis.SharedKernel, Ardalis.Specification, Mediator, Vogen |  |
| Clean.Architecture.UseCases | src/Clean.Architecture.UseCases | dotnet | src/Clean.Architecture.UseCases/Clean.Architecture.UseCases.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "Directory.Build.props"}]` | Ardalis.Result, Mediator |  |  | Clean.Architecture | Microsoft.NET.Sdk | Ardalis.Result |  |
| Clean.Architecture.Infrastructure | src/Clean.Architecture.Infrastructure | dotnet | src/Clean.Architecture.Infrastructure/Clean.Architecture.Infrastructure.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "Directory.Build.props"}]` | Entity Framework Core, Microsoft SQL Server, SQLite, MailKit, Azure.Identity, Ardalis.SharedKernel, Ardalis.Specification, NimblePros.Metronome, Vogen |  |  | Clean.Architecture | Microsoft.NET.Sdk | Ardalis.Specification.EntityFrameworkCore, MailKit, NimblePros.Metronome, Vogen |  |
| Clean.Architecture.Web | src/Clean.Architecture.Web | dotnet | src/Clean.Architecture.Web/Clean.Architecture.Web.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "Directory.Build.props"}]` | ASP.NET Core, FastEndpoints, FastEndpoints.Swagger, Entity Framework Core, Scalar, Serilog, Mediator, FluentValidation, Ardalis.Result, Ardalis.ListStartupServices |  |  | Clean.Architecture | Microsoft.NET.Sdk.Web | Mediator.SourceGenerator, Scalar.AspNetCore, Serilog.AspNetCore, Ardalis.ListStartupServices |  |
| Clean.Architecture.AspireHost | src/Clean.Architecture.AspireHost | dotnet | src/Clean.Architecture.AspireHost/Clean.Architecture.AspireHost.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "Directory.Build.props"}, {"tool": "aspire", "version": "13.6.5", "declared_in": "src/Clean.Architecture.AspireHost/Clean.Architecture.AspireHost.csproj"}]` | Aspire, Microsoft SQL Server, MessagePack |  |  | Clean.Architecture | Aspire.AppHost.Sdk/13.6.5 |  |  |
| Clean.Architecture.ServiceDefaults | src/Clean.Architecture.ServiceDefaults | dotnet | src/Clean.Architecture.ServiceDefaults/Clean.Architecture.ServiceDefaults.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "Directory.Build.props"}]` | ASP.NET Core, Aspire, OpenTelemetry, Microsoft.Extensions.ServiceDiscovery, Microsoft.Extensions.Http.Resilience |  |  | Clean.Architecture | Microsoft.NET.Sdk | OpenTelemetry, Microsoft.Extensions.ServiceDiscovery, Microsoft.Extensions.Http.Resilience |  |
| Clean.Architecture.UnitTests | tests/Clean.Architecture.UnitTests | dotnet | tests/Clean.Architecture.UnitTests/Clean.Architecture.UnitTests.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "Directory.Build.props"}]` | xUnit, Shouldly, NSubstitute, Coverlet, ReportGenerator, Mediator |  |  | Clean.Architecture | Microsoft.NET.Sdk | Shouldly, NSubstitute, coverlet.collector, ReportGenerator, Mediator.SourceGenerator |  |
| Clean.Architecture.IntegrationTests | tests/Clean.Architecture.IntegrationTests | dotnet | tests/Clean.Architecture.IntegrationTests/Clean.Architecture.IntegrationTests.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "Directory.Build.props"}]` | Entity Framework Core, Microsoft SQL Server, SQLite, xUnit, Testcontainers, Shouldly, NSubstitute, Coverlet, Microsoft.AspNetCore.Mvc.Testing |  |  | Clean.Architecture | Microsoft.NET.Sdk | Shouldly, NSubstitute, coverlet.collector, Microsoft.AspNetCore.Mvc.Testing |  |
| Clean.Architecture.FunctionalTests | tests/Clean.Architecture.FunctionalTests | dotnet | tests/Clean.Architecture.FunctionalTests/Clean.Architecture.FunctionalTests.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "Directory.Build.props"}]` | xUnit, Testcontainers, Microsoft SQL Server, SQLite, Entity Framework Core, Microsoft.AspNetCore.Mvc.Testing, Shouldly, Ardalis.HttpClientTestExtensions, Coverlet |  |  | Clean.Architecture | Microsoft.NET.Sdk | Microsoft.AspNetCore.Mvc.Testing, Shouldly, Ardalis.HttpClientTestExtensions, coverlet.collector |  |
| Clean.Architecture.AspireTests | tests/Clean.Architecture.AspireTests | dotnet | tests/Clean.Architecture.AspireTests/Clean.Architecture.AspireTests.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "tests/Clean.Architecture.AspireTests/Clean.Architecture.AspireTests.csproj"}]` | Aspire, xUnit, Coverlet |  |  |  | Microsoft.NET.Sdk |  |  |
| MinimalClean.Architecture | MinimalClean | dotnet | MinimalClean/MinimalClean.Architecture.slnx |  | solution | MinimalClean.Architecture.Web, MinimalClean.Architecture.AspireHost, MinimalClean.Architecture.ServiceDefaults |  | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "MinimalClean/global.json"}]` |  | MinimalClean/Directory.Packages.props | `{"short_name": "min-clean", "declared_in": "MinimalClean/.template.config/template.json", "package": "MinimalClean.nuspec"}` |  |  |  |  |
| MinimalClean.Architecture.Web | MinimalClean/src/MinimalClean.Architecture.Web | dotnet | MinimalClean/src/MinimalClean.Architecture.Web/MinimalClean.Architecture.Web.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "MinimalClean/global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "MinimalClean/Directory.Build.props"}]` | ASP.NET Core, FastEndpoints, FastEndpoints.Swagger, Entity Framework Core, Microsoft SQL Server, Scalar, Serilog, OpenTelemetry, Mediator, MailKit, MimeKit, FluentValidation, Vogen, NsDepCop, Azure.Identity, NimblePros.Metronome, Ardalis.SharedKernel, Ardalis.Specification, Ardalis.Result, Ardalis.GuardClauses, Ardalis.SmartEnum, Ardalis.ListStartupServices |  |  | MinimalClean.Architecture | Microsoft.NET.Sdk.Web | Mediator.SourceGenerator, MailKit, MimeKit, Scalar.AspNetCore, Serilog.AspNetCore, Serilog.Sinks.OpenTelemetry, Vogen, NsDepCop, NimblePros.Metronome, Ardalis.Specification.EntityFrameworkCore |  |
| MinimalClean.Architecture.AspireHost | MinimalClean/src/MinimalClean.Architecture.AspireHost | dotnet | MinimalClean/src/MinimalClean.Architecture.AspireHost/MinimalClean.Architecture.AspireHost.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "MinimalClean/global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "MinimalClean/Directory.Build.props"}, {"tool": "aspire", "version": "13.6.5", "declared_in": "MinimalClean/src/MinimalClean.Architecture.AspireHost/MinimalClean.Architecture.AspireHost.csproj"}]` | Aspire, Microsoft SQL Server, OpenTelemetry, Microsoft.Extensions.Http.Resilience, Microsoft.Extensions.ServiceDiscovery |  |  | MinimalClean.Architecture | Microsoft.NET.Sdk with Aspire.AppHost.Sdk 13.6.5 |  |  |
| MinimalClean.Architecture.ServiceDefaults | MinimalClean/src/MinimalClean.Architecture.ServiceDefaults | dotnet | MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/MinimalClean.Architecture.ServiceDefaults.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "MinimalClean/global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "MinimalClean/Directory.Build.props"}]` | ASP.NET Core, Aspire, OpenTelemetry, Microsoft.Extensions.ServiceDiscovery, Microsoft.Extensions.Http.Resilience |  |  | MinimalClean.Architecture | Microsoft.NET.Sdk | OpenTelemetry, Microsoft.Extensions.ServiceDiscovery, Microsoft.Extensions.Http.Resilience |  |
| NimblePros.SampleToDo | sample | dotnet | sample/NimblePros.SampleToDo.slnx |  | solution | NimblePros.SampleToDo.AspireHost, NimblePros.SampleToDo.Core, NimblePros.SampleToDo.Infrastructure, NimblePros.SampleToDo.ServiceDefaults, NimblePros.SampleToDo.UseCases, NimblePros.SampleToDo.Web, NimblePros.SampleToDo.FunctionalTests, NimblePros.SampleToDo.IntegrationTests, NimblePros.SampleToDo.UnitTests |  | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}]` |  | sample/Directory.Packages.props |  |  |  |  |  |
| NimblePros.SampleToDo.Core | sample/src/NimblePros.SampleToDo.Core | dotnet | sample/src/NimblePros.SampleToDo.Core/NimblePros.SampleToDo.Core.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "sample/Directory.Build.props"}]` | NimblePros.SharedKernel, Ardalis.Specification, Ardalis.Result, Ardalis.GuardClauses, Ardalis.SmartEnum, Mediator, Vogen, Microsoft.Extensions.Localization, NsDepCop |  |  | NimblePros.SampleToDo | Microsoft.NET.Sdk | NimblePros.SharedKernel, Ardalis.Specification, Mediator, Vogen, Microsoft.Extensions.Localization, NsDepCop |  |
| NimblePros.SampleToDo.UseCases | sample/src/NimblePros.SampleToDo.UseCases | dotnet | sample/src/NimblePros.SampleToDo.UseCases/NimblePros.SampleToDo.UseCases.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "sample/Directory.Build.props"}]` | Entity Framework Core, Ardalis.Result, NimblePros.SharedKernel, Mediator, NsDepCop |  |  | NimblePros.SampleToDo | Microsoft.NET.Sdk | Ardalis.Result, NimblePros.SharedKernel, NsDepCop |  |
| NimblePros.SampleToDo.Infrastructure | sample/src/NimblePros.SampleToDo.Infrastructure | dotnet | sample/src/NimblePros.SampleToDo.Infrastructure/NimblePros.SampleToDo.Infrastructure.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "sample/Directory.Build.props"}]` | Entity Framework Core, SQLite, Microsoft SQL Server, MailKit, Ardalis.Specification, NimblePros.Metronome, Vogen |  |  | NimblePros.SampleToDo | Microsoft.NET.Sdk | Ardalis.Specification.EntityFrameworkCore, MailKit, NimblePros.Metronome, Vogen |  |
| NimblePros.SampleToDo.Web | sample/src/NimblePros.SampleToDo.Web | dotnet | sample/src/NimblePros.SampleToDo.Web/NimblePros.SampleToDo.Web.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "sample/Directory.Build.props"}]` | ASP.NET Core, FastEndpoints, FastEndpoints.Swagger, Swashbuckle, Entity Framework Core, SQLite, Json.NET, FluentValidation, Mediator, Serilog, OpenTelemetry, Azure Application Insights, AspNetCore.Localizer.Json, NimblePros.Metronome, NimblePros.SharedKernel, Ardalis.Result, Ardalis.ListStartupServices |  |  | NimblePros.SampleToDo | Microsoft.NET.Sdk.Web | Mediator.SourceGenerator, Serilog.AspNetCore, Serilog.Sinks.ApplicationInsights, Serilog.Sinks.OpenTelemetry, AspNetCore.Localizer.Json, FluentValidation, NimblePros.Metronome, Ardalis.ListStartupServices |  |
| NimblePros.SampleToDo.AspireHost | sample/src/NimblePros.SampleToDo.AspireHost | dotnet | sample/src/NimblePros.SampleToDo.AspireHost/NimblePros.SampleToDo.AspireHost.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "sample/Directory.Build.props"}, {"tool": "aspire", "version": "13.6.5", "declared_in": "sample/src/NimblePros.SampleToDo.AspireHost/NimblePros.SampleToDo.AspireHost.csproj"}]` | Aspire |  |  | NimblePros.SampleToDo | Microsoft.NET.Sdk with Aspire.AppHost.Sdk 13.6.5 |  |  |
| NimblePros.SampleToDo.ServiceDefaults | sample/src/NimblePros.SampleToDo.ServiceDefaults | dotnet | sample/src/NimblePros.SampleToDo.ServiceDefaults/NimblePros.SampleToDo.ServiceDefaults.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "sample/Directory.Build.props"}]` | ASP.NET Core, Aspire, OpenTelemetry, Microsoft.Extensions.ServiceDiscovery, Microsoft.Extensions.Http.Resilience |  |  | NimblePros.SampleToDo | Microsoft.NET.Sdk | OpenTelemetry, Microsoft.Extensions.ServiceDiscovery, Microsoft.Extensions.Http.Resilience |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests | dotnet | sample/tests/NimblePros.SampleToDo.UnitTests/NimblePros.SampleToDo.UnitTests.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "sample/Directory.Build.props"}]` | xUnit, Shouldly, NSubstitute, Coverlet, ReportGenerator, NimblePros.SharedKernel |  |  | NimblePros.SampleToDo | Microsoft.NET.Sdk | Shouldly, NSubstitute, coverlet.collector, ReportGenerator |  |
| NimblePros.SampleToDo.IntegrationTests | sample/tests/NimblePros.SampleToDo.IntegrationTests | dotnet | sample/tests/NimblePros.SampleToDo.IntegrationTests/NimblePros.SampleToDo.IntegrationTests.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "sample/Directory.Build.props"}]` | Entity Framework Core, SQLite, xUnit, Microsoft.AspNetCore.Mvc.Testing, Coverlet, NimblePros.SharedKernel |  |  | NimblePros.SampleToDo | Microsoft.NET.Sdk | Microsoft.AspNetCore.Mvc.Testing, coverlet.collector |  |
| NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests | dotnet | sample/tests/NimblePros.SampleToDo.FunctionalTests/NimblePros.SampleToDo.FunctionalTests.csproj |  |  |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "sample/Directory.Build.props"}]` | Entity Framework Core, xUnit, Testcontainers, Json.NET, Microsoft.AspNetCore.Mvc.Testing, Shouldly, Ardalis.HttpClientTestExtensions, Coverlet, NimblePros.SharedKernel |  |  | NimblePros.SampleToDo | Microsoft.NET.Sdk | Microsoft.AspNetCore.Mvc.Testing, Shouldly, Ardalis.HttpClientTestExtensions, coverlet.collector |  |
|  | docs | hugo | docs/hugo.toml |  |  |  | markdown, shell | `[{"tool": "hugo", "version": "0.169.0", "declared_in": ".github/workflows/docs-build.yml"}]` | Hugo |  |  |  |  |  | `{"name": "hugo-book", "pinned_in": "docs/build.sh"}` |

## 7. Edges between modules

| kind | from | to | at | starts | hosts_in_memory |
| --- | --- | --- | --- | --- | --- |
| project-reference | Clean.Architecture.UseCases | Clean.Architecture.Core | src/Clean.Architecture.UseCases/Clean.Architecture.UseCases.csproj:8 |  |  |
| project-reference | Clean.Architecture.Infrastructure | Clean.Architecture.Core | src/Clean.Architecture.Infrastructure/Clean.Architecture.Infrastructure.csproj:23 |  |  |
| project-reference | Clean.Architecture.Infrastructure | Clean.Architecture.UseCases | src/Clean.Architecture.Infrastructure/Clean.Architecture.Infrastructure.csproj:24 |  |  |
| project-reference | Clean.Architecture.Web | Clean.Architecture.Infrastructure | src/Clean.Architecture.Web/Clean.Architecture.Web.csproj:27 |  |  |
| project-reference | Clean.Architecture.Web | Clean.Architecture.UseCases | src/Clean.Architecture.Web/Clean.Architecture.Web.csproj:28 |  |  |
| project-reference | Clean.Architecture.Web | Clean.Architecture.ServiceDefaults | src/Clean.Architecture.Web/Clean.Architecture.Web.csproj:29 |  |  |
| project-reference | Clean.Architecture.AspireHost | Clean.Architecture.Web | src/Clean.Architecture.AspireHost/Clean.Architecture.AspireHost.csproj:17 | src/Clean.Architecture.AspireHost/AppHost.cs:29 |  |
| project-reference | Clean.Architecture.AspireHost | Clean.Architecture.ServiceDefaults | src/Clean.Architecture.AspireHost/Clean.Architecture.AspireHost.csproj:23 |  |  |
| project-reference | Clean.Architecture.UnitTests | Clean.Architecture.Core | tests/Clean.Architecture.UnitTests/Clean.Architecture.UnitTests.csproj:42 |  |  |
| project-reference | Clean.Architecture.UnitTests | Clean.Architecture.UseCases | tests/Clean.Architecture.UnitTests/Clean.Architecture.UnitTests.csproj:43 |  |  |
| project-reference | Clean.Architecture.IntegrationTests | Clean.Architecture.Infrastructure | tests/Clean.Architecture.IntegrationTests/Clean.Architecture.IntegrationTests.csproj:23 |  |  |
| project-reference | Clean.Architecture.FunctionalTests | Clean.Architecture.Infrastructure | tests/Clean.Architecture.FunctionalTests/Clean.Architecture.FunctionalTests.csproj:23 |  |  |
| project-reference | Clean.Architecture.FunctionalTests | Clean.Architecture.UseCases | tests/Clean.Architecture.FunctionalTests/Clean.Architecture.FunctionalTests.csproj:24 |  |  |
| project-reference | Clean.Architecture.FunctionalTests | Clean.Architecture.Web | tests/Clean.Architecture.FunctionalTests/Clean.Architecture.FunctionalTests.csproj:25 |  | tests/Clean.Architecture.FunctionalTests/CustomWebApplicationFactory.cs:10 |
| project-reference | Clean.Architecture.AspireTests | Clean.Architecture.AspireHost | tests/Clean.Architecture.AspireTests/Clean.Architecture.AspireTests.csproj:28 |  |  |
| project-reference | MinimalClean.Architecture.Web | MinimalClean.Architecture.ServiceDefaults | MinimalClean/src/MinimalClean.Architecture.Web/MinimalClean.Architecture.Web.csproj:56 |  |  |
| project-reference | MinimalClean.Architecture.AspireHost | MinimalClean.Architecture.ServiceDefaults | MinimalClean/src/MinimalClean.Architecture.AspireHost/MinimalClean.Architecture.AspireHost.csproj:28 |  |  |
| project-reference | MinimalClean.Architecture.AspireHost | MinimalClean.Architecture.Web | MinimalClean/src/MinimalClean.Architecture.AspireHost/MinimalClean.Architecture.AspireHost.csproj:29 | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:29 |  |
| project-reference | NimblePros.SampleToDo.UseCases | NimblePros.SampleToDo.Core | sample/src/NimblePros.SampleToDo.UseCases/NimblePros.SampleToDo.UseCases.csproj:23 |  |  |
| project-reference | NimblePros.SampleToDo.Infrastructure | NimblePros.SampleToDo.Core | sample/src/NimblePros.SampleToDo.Infrastructure/NimblePros.SampleToDo.Infrastructure.csproj:16 |  |  |
| project-reference | NimblePros.SampleToDo.Infrastructure | NimblePros.SampleToDo.UseCases | sample/src/NimblePros.SampleToDo.Infrastructure/NimblePros.SampleToDo.Infrastructure.csproj:17 |  |  |
| project-reference | NimblePros.SampleToDo.Web | NimblePros.SampleToDo.Infrastructure | sample/src/NimblePros.SampleToDo.Web/NimblePros.SampleToDo.Web.csproj:34 |  |  |
| project-reference | NimblePros.SampleToDo.Web | NimblePros.SampleToDo.ServiceDefaults | sample/src/NimblePros.SampleToDo.Web/NimblePros.SampleToDo.Web.csproj:35 |  |  |
| project-reference | NimblePros.SampleToDo.Web | NimblePros.SampleToDo.UseCases | sample/src/NimblePros.SampleToDo.Web/NimblePros.SampleToDo.Web.csproj:36 |  |  |
| project-reference | NimblePros.SampleToDo.AspireHost | NimblePros.SampleToDo.Web | sample/src/NimblePros.SampleToDo.AspireHost/NimblePros.SampleToDo.AspireHost.csproj:18 | sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:22 |  |
| project-reference | NimblePros.SampleToDo.AspireHost | NimblePros.SampleToDo.ServiceDefaults | sample/src/NimblePros.SampleToDo.AspireHost/NimblePros.SampleToDo.AspireHost.csproj:24 |  |  |
| project-reference | NimblePros.SampleToDo.UnitTests | NimblePros.SampleToDo.Core | sample/tests/NimblePros.SampleToDo.UnitTests/NimblePros.SampleToDo.UnitTests.csproj:35 |  |  |
| project-reference | NimblePros.SampleToDo.UnitTests | NimblePros.SampleToDo.UseCases | sample/tests/NimblePros.SampleToDo.UnitTests/NimblePros.SampleToDo.UnitTests.csproj:36 |  |  |
| project-reference | NimblePros.SampleToDo.IntegrationTests | NimblePros.SampleToDo.Infrastructure | sample/tests/NimblePros.SampleToDo.IntegrationTests/NimblePros.SampleToDo.IntegrationTests.csproj:19 |  |  |
| project-reference | NimblePros.SampleToDo.IntegrationTests | NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.IntegrationTests/NimblePros.SampleToDo.IntegrationTests.csproj:20 |  |  |
| project-reference | NimblePros.SampleToDo.FunctionalTests | NimblePros.SampleToDo.Web | sample/tests/NimblePros.SampleToDo.FunctionalTests/NimblePros.SampleToDo.FunctionalTests.csproj:23 |  | sample/tests/NimblePros.SampleToDo.FunctionalTests/CustomWebApplicationFactory.cs:9 |
| project-reference | NimblePros.SampleToDo.FunctionalTests | NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/NimblePros.SampleToDo.FunctionalTests.csproj:24 |  |  |

## 8. External services and projects

| name | type | declared_in | registry | used_by | how |
| --- | --- | --- | --- | --- | --- |
| Microsoft SQL Server | database | src/Clean.Architecture.AspireHost/AppHost.cs:6, MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:6, src/Clean.Architecture.Web/appsettings.json:7, MinimalClean/src/MinimalClean.Architecture.Web/appsettings.json:3, src/Clean.Architecture.Infrastructure/Clean.Architecture.Infrastructure.csproj:13, MinimalClean/src/MinimalClean.Architecture.Web/MinimalClean.Architecture.Web.csproj:44, tests/Clean.Architecture.FunctionalTests/Clean.Architecture.FunctionalTests.csproj:18 | microsoft-sql-server | src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs::AddInfrastructureServices, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/InfrastructureServiceExtensions.cs::AddInfrastructureServices, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContextFactory.cs::AppDbContextFactory, tests/Clean.Architecture.FunctionalTests/CustomWebApplicationFactory.cs::CustomWebApplicationFactory, tests/Clean.Architecture.FunctionalTests/SqlServerOnLinuxTests.cs::SqlServerOnLinuxTests, tests/Clean.Architecture.FunctionalTests/DockerAvailabilityTests.cs::DockerAvailabilityTests | container started by the Aspire AppHost (persistent), LocalDB from appsettings.json, or a Testcontainers container in the functional tests |
| SQLite | database | src/Clean.Architecture.Web/appsettings.json:9, sample/src/NimblePros.SampleToDo.Web/appsettings.json:4, src/Clean.Architecture.Infrastructure/Clean.Architecture.Infrastructure.csproj:12, sample/src/NimblePros.SampleToDo.Infrastructure/NimblePros.SampleToDo.Infrastructure.csproj:8 | sqlite | src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs::AddInfrastructureServices, sample/src/NimblePros.SampleToDo.Infrastructure/InfrastructureServiceExtensions.cs::AddDbContextWithSqlite, sample/src/NimblePros.SampleToDo.Web/Program.cs::Main, tests/Clean.Architecture.FunctionalTests/CustomWebApplicationFactory.cs::CustomWebApplicationFactory | a local file (database.sqlite): the fallback of the Clean variant outside Aspire and off Windows, the only database of the sample |
| Papercut SMTP | servizio o API | src/Clean.Architecture.AspireHost/AppHost.cs:13, MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:13, sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:6, sample/tests/NimblePros.SampleToDo.FunctionalTests/Fixtures/SmtpServerFixture.cs:8 | papercut-smtp | src/Clean.Architecture.AspireHost/AppHost.cs, MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs, sample/src/NimblePros.SampleToDo.AspireHost/Program.cs, sample/tests/NimblePros.SampleToDo.FunctionalTests/Fixtures/SmtpServerFixture.cs::SmtpServerFixture | container jijiechen/papercut:latest declared in C# (AddContainer, or ContainerBuilder in the sample's functional tests), host ports 25 and 37408 |
| SMTP | servizio o API | src/Clean.Architecture.Web/appsettings.json:45, MinimalClean/src/MinimalClean.Architecture.Web/appsettings.json:25, src/Clean.Architecture.Infrastructure/Email/MailserverConfiguration.cs:5, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Email/MailserverConfiguration.cs:5, sample/src/NimblePros.SampleToDo.Infrastructure/Email/MailserverConfiguration.cs:7 |  | src/Clean.Architecture.Infrastructure/Email/MimeKitEmailSender.cs::MimeKitEmailSender.SendEmailAsync, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Email/MimeKitEmailSender.cs::MimeKitEmailSender.SendEmailAsync, sample/src/NimblePros.SampleToDo.Infrastructure/Email/MimeKitEmailSender.cs::MimeKitEmailSender.SendEmailAsync, sample/src/NimblePros.SampleToDo.Infrastructure/Email/SmtpEmailSender.cs::SmtpEmailSender.SendEmailAsync | MailKit SmtpClient to Mailserver:Hostname and Mailserver:Port, localhost:25 by default |
| Azure Application Insights | servizio o API | sample/src/NimblePros.SampleToDo.Web/NimblePros.SampleToDo.Web.csproj:26, sample/Directory.Packages.props:45, sample/src/NimblePros.SampleToDo.Web/appsettings.json:31, src/Clean.Architecture.Web/appsettings.json:37 | azure.applicationinsights |  | Serilog sink package of the sample's Web project; its configuration is commented out in both appsettings.json files, so nothing is sent |
| Aspire Dashboard | servizio o API | src/Clean.Architecture.AspireHost/Properties/launchSettings.json:12, MinimalClean/src/MinimalClean.Architecture.AspireHost/Properties/launchSettings.json:12, sample/src/NimblePros.SampleToDo.AspireHost/Properties/launchSettings.json:12 |  | src/Clean.Architecture.ServiceDefaults/Extensions.cs::AddOpenTelemetryExporters, MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/Extensions.cs::AddOpenTelemetryExporters, sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs::AddOpenTelemetryExporters | OTLP exporter, on when OTEL_EXPORTER_OTLP_ENDPOINT is set (Aspire sets it for the projects it starts) |
| Docker | altro | tests/Clean.Architecture.FunctionalTests/DockerEnvironment.cs:18, sample/src/NimblePros.SampleToDo.Infrastructure/Email/MimeKitEmailSender.cs:37 | docker | tests/Clean.Architecture.FunctionalTests/DockerEnvironment.cs::DockerEnvironment.EnsureLinuxContainersAvailableAsync, tests/Clean.Architecture.FunctionalTests/CustomWebApplicationFactory.cs::CustomWebApplicationFactory.InitializeAsync, sample/tests/NimblePros.SampleToDo.FunctionalTests/Fixtures/SmtpServerFixture.cs::SmtpServerFixture.InitializeAsync | container engine that Aspire and Testcontainers need; the Clean functional tests fall back to SQLite without it |
| GitHub Actions | servizio o API | .github/workflows/cross-platform-build-test.yml, .github/workflows/cross-platform-build-test-minimal.yml, .github/workflows/codeql-analysis.yml, .github/workflows/docs-build.yml, .github/workflows/hugo-docs.yml, .github/workflows/publish-templates.yml, .github/workflows/publish.yml, .github/workflows/repro-bug.yml | github.actions |  |  |
| NuGet | servizio o API | nuget.config:10, MinimalClean/nuget.config, .github/workflows/publish-templates.yml:144, .github/workflows/publish.yml:80, CleanArchitecture.nuspec:4, MinimalClean.nuspec:4 | nuget |  |  |
| Cloudflare Pages | servizio o API | docs/build.sh:4, docs/hugo.toml:5, .github/workflows/docs-build.yml:4 | cloudflare.pages |  |  |
| GitHub Pages | servizio o API | .github/workflows/hugo-docs.yml:78 | github.pages |  |  |
| Dependabot | servizio o API | .github/dependabot.yml:6 | dependabot |  |  |
| GitHub CodeQL | servizio o API | .github/workflows/codeql-analysis.yml:42, .github/workflows/codeql-analysis.yml:57 | github.codeql |  |  |

## 9. Entry points

### route

| module | method | path | handler | at | sends | handled_by | auth | verb_at | served_by | mapped_at | only_in | served_by_library | literal | path_from | note | cached |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Clean.Architecture.Web | GET | /Contributors | src/Clean.Architecture.Web/Contributors/List.cs::List | src/Clean.Architecture.Web/Contributors/List.cs:14 | `{"message": "ListContributorsQuery", "at": "src/Clean.Architecture.Web/Contributors/List.cs:51"}` | src/Clean.Architecture.UseCases/Contributors/List/ListContributorsHandler.cs::ListContributorsHandler | anonymous |  |  |  |  |  |  |  |  |  |
| Clean.Architecture.Web | POST | /Contributors | src/Clean.Architecture.Web/Contributors/Create.cs::Create | src/Clean.Architecture.Web/Contributors/Create.cs:64 | `{"message": "CreateContributorCommand", "at": "src/Clean.Architecture.Web/Contributors/Create.cs:54"}` | src/Clean.Architecture.UseCases/Contributors/Create/CreateContributorHandler.cs::CreateContributorHandler | anonymous | src/Clean.Architecture.Web/Contributors/Create.cs:25 |  |  |  |  |  |  |  |  |
| Clean.Architecture.Web | GET | /Contributors/{ContributorId:int} | src/Clean.Architecture.Web/Contributors/GetById.cs::GetById | src/Clean.Architecture.Web/Contributors/GetById.GetContributorByIdRequest.cs:5 | `{"message": "GetContributorByIdQuery", "at": "src/Clean.Architecture.Web/Contributors/GetById.cs:47"}` | src/Clean.Architecture.UseCases/Contributors/GetById/GetContributorByIdHandler.cs::GetContributorByIdHandler | anonymous | src/Clean.Architecture.Web/Contributors/GetById.cs:18 |  |  |  |  |  |  |  |  |
| Clean.Architecture.Web | PUT | /Contributors/{ContributorId:int} | src/Clean.Architecture.Web/Contributors/Update.cs::Update | src/Clean.Architecture.Web/Contributors/Update.UpdateContributorRequest.cs:7 | `{"message": "UpdateContributorCommand", "at": "src/Clean.Architecture.Web/Contributors/Update.cs:55"}` | src/Clean.Architecture.UseCases/Contributors/Update/UpdateContributorHandler.cs::UpdateContributorHandler | anonymous | src/Clean.Architecture.Web/Contributors/Update.cs:20 |  |  |  |  |  |  |  |  |
| Clean.Architecture.Web | DELETE | /Contributors/{ContributorId:int} | src/Clean.Architecture.Web/Contributors/Delete.cs::Delete | src/Clean.Architecture.Web/Contributors/Delete.DeleteContributorRequest.cs:5 | `{"message": "DeleteContributorCommand", "at": "src/Clean.Architecture.Web/Contributors/Delete.cs:48"}` | src/Clean.Architecture.UseCases/Contributors/Delete/DeleteContributorHandler.cs::DeleteContributorHandler | anonymous | src/Clean.Architecture.Web/Contributors/Delete.cs:19 |  |  |  |  |  |  |  |  |
| Clean.Architecture.ServiceDefaults | GET | /health | src/Clean.Architecture.ServiceDefaults/Extensions.cs::MapDefaultEndpoints | src/Clean.Architecture.ServiceDefaults/Extensions.cs:18 |  |  |  |  | Clean.Architecture.Web | src/Clean.Architecture.ServiceDefaults/Extensions.cs:116 | Development |  |  |  |  |  |
| Clean.Architecture.ServiceDefaults | GET | /alive | src/Clean.Architecture.ServiceDefaults/Extensions.cs::MapDefaultEndpoints | src/Clean.Architecture.ServiceDefaults/Extensions.cs:19 |  |  |  |  | Clean.Architecture.Web | src/Clean.Architecture.ServiceDefaults/Extensions.cs:119 | Development |  |  |  |  |  |
| Clean.Architecture.Web | GET | /openapi/{documentName}.json | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs::UseAppMiddlewareAndSeedDatabase | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs:28 |  |  |  |  |  |  | Development | FastEndpoints.Swagger |  |  |  |  |
| Clean.Architecture.Web | GET | /swagger | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs::UseAppMiddlewareAndSeedDatabase | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs:32 |  |  |  |  |  |  | Development | FastEndpoints.Swagger |  |  |  |  |
| Clean.Architecture.Web | GET | /scalar | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs::UseAppMiddlewareAndSeedDatabase | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs:36 |  |  |  |  |  |  | Development | Scalar.AspNetCore | MapScalarApiReference | the library's default; the project writes it only as launchUrl (src/Clean.Architecture.Web/Properties/launchSettings.json:14) |  |  |
| Clean.Architecture.Web | GET | /listservices | src/Clean.Architecture.Web/Configurations/OptionConfigs.cs::AddOptionConfigs | src/Clean.Architecture.Web/Configurations/OptionConfigs.cs:29 |  |  |  |  |  |  | Development | Ardalis.ListStartupServices |  |  |  |  |
| MinimalClean.Architecture.Web | GET | /Products | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/List/ListEndpoint.cs::ListEndpoint | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/List/ListEndpoint.cs:31 | `{"message": "ListProductsQuery", "at": "MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/List/ListEndpoint.cs:64"}` | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/List/ListProductsHandler.cs::ListProductsHandler | anonymous |  |  |  |  |  |  |  |  |  |
| MinimalClean.Architecture.Web | POST | /Products | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/Create/CreateEndpoint.cs::CreateEndpoint | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/Create/CreateEndpoint.cs:23 |  |  | anonymous |  |  |  |  |  |  |  | no Mediator message: the endpoint writes through IRepository<Product> itself |  |
| MinimalClean.Architecture.Web | GET | /Products/{ProductId} | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/GetById/GetByIdEndpoint.cs::GetByIdEndpoint | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/GetById/GetByIdEndpoint.cs:11 | `{"message": "GetProductQuery", "at": "MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/GetById/GetByIdEndpoint.cs:52"}` | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/GetById/GetProductHandler.cs::GetProductHandler | anonymous | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/GetById/GetByIdEndpoint.cs:24 |  |  |  |  |  |  |  |  |
| MinimalClean.Architecture.Web | POST | /cart | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartEndpoint.cs::AddToCartEndpoint | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartEndpoint.cs:9 | `{"message": "AddToCartCommand", "at": "MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartEndpoint.cs:70"}` | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartHandler.cs::AddToCartHandler | anonymous | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartEndpoint.cs:27 |  |  |  |  |  |  |  |  |
| MinimalClean.Architecture.Web | GET | /cart/{CartId} | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/GetById/GetByIdEndpoint.cs::GetByIdEndpoint | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/GetById/GetByIdEndpoint.cs:10 | `{"message": "GetCartQuery", "at": "MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/GetById/GetByIdEndpoint.cs:62"}` | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/GetById/GetCartHandler.cs::GetCartHandler | anonymous | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/GetById/GetByIdEndpoint.cs:24 |  |  |  |  |  |  |  |  |
| MinimalClean.Architecture.Web | POST | /cart/{CartId}/checkout | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutEndpoint.cs::CheckoutEndpoint | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutEndpoint.cs:10 | `{"message": "CheckoutCommand", "at": "MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutEndpoint.cs:65"}` | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutHandler.cs::CheckoutHandler | anonymous | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutEndpoint.cs:28 |  |  |  |  |  |  |  |  |
| MinimalClean.Architecture.ServiceDefaults | GET | /health | MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/Extensions.cs::MapDefaultEndpoints | MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/Extensions.cs:18 |  |  |  |  | MinimalClean.Architecture.Web | MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/Extensions.cs:116 | Development |  |  |  |  |  |
| MinimalClean.Architecture.ServiceDefaults | GET | /alive | MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/Extensions.cs::MapDefaultEndpoints | MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/Extensions.cs:19 |  |  |  |  | MinimalClean.Architecture.Web | MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/Extensions.cs:119 | Development |  |  |  |  |  |
| MinimalClean.Architecture.Web | GET | /openapi/{documentName}.json | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs::UseAppMiddlewareAndSeedDatabase | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs:32 |  |  |  |  |  |  | Development | FastEndpoints.Swagger |  |  |  |  |
| MinimalClean.Architecture.Web | GET | /scalar | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs::UseAppMiddlewareAndSeedDatabase | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs:34 |  |  |  |  |  |  | Development | Scalar.AspNetCore | MapScalarApiReference | the library's default; the project writes it only as launchUrl (MinimalClean/src/MinimalClean.Architecture.Web/Properties/launchSettings.json:6) |  |  |
| MinimalClean.Architecture.Web | GET | /listservices | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/OptionConfigs.cs::AddOptionConfigs | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/OptionConfigs.cs:30 |  |  |  |  |  |  | Development | Ardalis.ListStartupServices |  |  |  |  |
| NimblePros.SampleToDo.Web | GET | /Contributors | sample/src/NimblePros.SampleToDo.Web/Contributors/List.cs::List | sample/src/NimblePros.SampleToDo.Web/Contributors/List.cs:13 | `{"message": "ListContributorsQuery", "at": "sample/src/NimblePros.SampleToDo.Web/Contributors/List.cs:50"}` | sample/src/NimblePros.SampleToDo.UseCases/Contributors/Queries/List/ListContributorsHandler.cs::ListContributorsHandler | anonymous |  |  |  |  |  |  |  |  | yes |
| NimblePros.SampleToDo.Web | POST | /Contributors | sample/src/NimblePros.SampleToDo.Web/Contributors/Create.cs::Create | sample/src/NimblePros.SampleToDo.Web/Contributors/Create.cs:63 | `{"message": "CreateContributorCommand", "at": "sample/src/NimblePros.SampleToDo.Web/Contributors/Create.cs:53"}` | sample/src/NimblePros.SampleToDo.UseCases/Contributors/Commands/Create/CreateContributorHandler.cs::CreateContributorHandler | anonymous | sample/src/NimblePros.SampleToDo.Web/Contributors/Create.cs:24 |  |  |  |  |  |  |  |  |
| NimblePros.SampleToDo.Web | GET | /Contributors/{ContributorId:int} | sample/src/NimblePros.SampleToDo.Web/Contributors/GetById.cs::GetById | sample/src/NimblePros.SampleToDo.Web/Contributors/GetById.GetContributorByIdRequest.cs:5 | `{"message": "GetContributorByIdQuery", "at": "sample/src/NimblePros.SampleToDo.Web/Contributors/GetById.cs:45"}` | sample/src/NimblePros.SampleToDo.UseCases/Contributors/Queries/GetById/GetContributorByIdHandler.cs::GetContributorByIdHandler | anonymous | sample/src/NimblePros.SampleToDo.Web/Contributors/GetById.cs:16 |  |  |  |  |  |  |  | yes |
| NimblePros.SampleToDo.Web | PUT | /Contributors/{ContributorId:int} | sample/src/NimblePros.SampleToDo.Web/Contributors/Update.cs::Update | sample/src/NimblePros.SampleToDo.Web/Contributors/Update.UpdateContributorRequest.cs:7 | `{"message": "UpdateContributorCommand", "at": "sample/src/NimblePros.SampleToDo.Web/Contributors/Update.cs:53"}` | sample/src/NimblePros.SampleToDo.UseCases/Contributors/Commands/Update/UpdateContributorHandler.cs::UpdateContributorHandler | anonymous | sample/src/NimblePros.SampleToDo.Web/Contributors/Update.cs:18 |  |  |  |  |  |  |  |  |
| NimblePros.SampleToDo.Web | DELETE | /Contributors/{ContributorId:int} | sample/src/NimblePros.SampleToDo.Web/Contributors/Delete.cs::Delete | sample/src/NimblePros.SampleToDo.Web/Contributors/Delete.DeleteContributorRequest.cs:5 | `{"message": "DeleteContributorCommand", "at": "sample/src/NimblePros.SampleToDo.Web/Contributors/Delete.cs:47"}` | sample/src/NimblePros.SampleToDo.UseCases/Contributors/Commands/Delete/DeleteContributorHandler.cs::DeleteContributorHandler | anonymous | sample/src/NimblePros.SampleToDo.Web/Contributors/Delete.cs:18 |  |  |  |  |  |  |  |  |
| NimblePros.SampleToDo.Web | GET | /Projects | sample/src/NimblePros.SampleToDo.Web/Projects/List.cs::List | sample/src/NimblePros.SampleToDo.Web/Projects/List.cs:14 | `{"message": "ListProjectsShallowQuery", "at": "sample/src/NimblePros.SampleToDo.Web/Projects/List.cs:51"}` | sample/src/NimblePros.SampleToDo.UseCases/Projects/ListShallow/ListProjectsShallowHandler.cs::ListProjectsShallowHandler | anonymous |  |  |  |  |  | /{nameof(Project)}s |  |  | yes |
| NimblePros.SampleToDo.Web | POST | /Projects | sample/src/NimblePros.SampleToDo.Web/Projects/Create.cs::Create | sample/src/NimblePros.SampleToDo.Web/Projects/Create.CreateProjectRequest.cs:7 | `{"message": "CreateProjectCommand", "at": "sample/src/NimblePros.SampleToDo.Web/Projects/Create.cs:43"}` | sample/src/NimblePros.SampleToDo.UseCases/Projects/Create/CreateProjectHandler.cs::CreateProjectHandler | anonymous | sample/src/NimblePros.SampleToDo.Web/Projects/Create.cs:14 |  |  |  |  |  |  |  |  |
| NimblePros.SampleToDo.Web | GET | /Projects/{ProjectId:int} | sample/src/NimblePros.SampleToDo.Web/Projects/GetById.cs::GetById | sample/src/NimblePros.SampleToDo.Web/Projects/GetById.GetProjectByIdRequest.cs:6 | `{"message": "GetProjectWithAllItemsQuery", "at": "sample/src/NimblePros.SampleToDo.Web/Projects/GetById.cs:53"}` | sample/src/NimblePros.SampleToDo.UseCases/Projects/GetWithAllItems/GetProjectWithAllItemsHandler.cs::GetProjectWithAllItemsHandler | anonymous | sample/src/NimblePros.SampleToDo.Web/Projects/GetById.cs:16 |  |  |  |  |  |  |  | yes |
| NimblePros.SampleToDo.Web | PUT | /Projects/{ProjectId:int} | sample/src/NimblePros.SampleToDo.Web/Projects/Update.cs::Update | sample/src/NimblePros.SampleToDo.Web/Projects/Update.UpdateProjectRequest.cs:7 | `{"message": "UpdateProjectCommand", "at": "sample/src/NimblePros.SampleToDo.Web/Projects/Update.cs:53"}` | sample/src/NimblePros.SampleToDo.UseCases/Projects/Update/UpdateProjectHandler.cs::UpdateProjectHandler | anonymous | sample/src/NimblePros.SampleToDo.Web/Projects/Update.cs:18 |  |  |  |  |  |  |  |  |
| NimblePros.SampleToDo.Web | DELETE | /Projects/{ProjectId:int} | sample/src/NimblePros.SampleToDo.Web/Projects/Delete.cs::Delete | sample/src/NimblePros.SampleToDo.Web/Projects/Delete.DeleteProjectRequest.cs:5 | `{"message": "DeleteProjectCommand", "at": "sample/src/NimblePros.SampleToDo.Web/Projects/Delete.cs:47"}` | sample/src/NimblePros.SampleToDo.UseCases/Projects/Delete/DeleteProjectHandler.cs::DeleteProjectHandler | anonymous | sample/src/NimblePros.SampleToDo.Web/Projects/Delete.cs:18 |  |  |  |  |  |  |  |  |
| NimblePros.SampleToDo.Web | POST | /Projects/{ProjectId:int}/ToDoItems | sample/src/NimblePros.SampleToDo.Web/Projects/CreateToDoItem.cs::Create | sample/src/NimblePros.SampleToDo.Web/Projects/CreateToDoItem.CreateToDoItemRequest.cs:8 | `{"message": "AddToDoItemCommand", "at": "sample/src/NimblePros.SampleToDo.Web/Projects/CreateToDoItem.cs:60"}` | sample/src/NimblePros.SampleToDo.UseCases/Projects/AddToDoItem/AddToDoItemHandler.cs::AddToDoItemHandler | anonymous | sample/src/NimblePros.SampleToDo.Web/Projects/CreateToDoItem.cs:19 |  |  |  |  |  |  |  |  |
| NimblePros.SampleToDo.Web | POST | /Projects/{ProjectId:int}/ToDoItems/{ToDoItemId:int} | sample/src/NimblePros.SampleToDo.Web/Projects/MarkItemComplete.cs::MarkItemComplete | sample/src/NimblePros.SampleToDo.Web/Projects/MarkItemComplete.MarkItemCompleteRequest.cs:8 | `{"message": "MarkToDoItemCompleteCommand", "at": "sample/src/NimblePros.SampleToDo.Web/Projects/MarkItemComplete.cs:32"}` | sample/src/NimblePros.SampleToDo.UseCases/Projects/MarkToDoItemComplete/MarkToDoItemCompleteHandler.cs::MarkToDoItemCompleteHandler | anonymous | sample/src/NimblePros.SampleToDo.Web/Projects/MarkItemComplete.cs:15 |  |  |  |  |  |  |  |  |
| NimblePros.SampleToDo.Web | GET | /Projects/{ProjectId}/IncompleteItems | sample/src/NimblePros.SampleToDo.Web/Projects/ListIncompleteItems.cs::ListIncompleteItems | sample/src/NimblePros.SampleToDo.Web/Projects/ListIncompleteItems.ListIncompleteItemsRequest.cs:7 | `{"message": "ListIncompleteItemsByProjectQuery", "at": "sample/src/NimblePros.SampleToDo.Web/Projects/ListIncompleteItems.cs:27"}` | sample/src/NimblePros.SampleToDo.UseCases/Projects/ListIncompleteItems/ListIncompleteItemsByProjectHandler.cs::ListIncompleteItemsByProjectHandler | anonymous | sample/src/NimblePros.SampleToDo.Web/Projects/ListIncompleteItems.cs:19 |  |  |  |  |  |  |  | yes |
| NimblePros.SampleToDo.ServiceDefaults | GET | /health | sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs::MapDefaultEndpoints | sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs:18 |  |  |  |  | NimblePros.SampleToDo.Web | sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs:116 | Development |  |  |  |  |  |
| NimblePros.SampleToDo.ServiceDefaults | GET | /alive | sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs::MapDefaultEndpoints | sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs:19 |  |  |  |  | NimblePros.SampleToDo.Web | sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs:119 | Development |  |  |  |  |  |
| NimblePros.SampleToDo.Web | GET | /swagger | sample/src/NimblePros.SampleToDo.Web/Configurations/MiddlewareConfig.cs::UseAppMiddleware | sample/src/NimblePros.SampleToDo.Web/Configurations/MiddlewareConfig.cs:24 |  |  |  |  |  |  |  | FastEndpoints.Swagger | UseSwaggerGen | the library's default; the project writes it only as launchUrl (sample/src/NimblePros.SampleToDo.Web/Properties/launchSettings.json:14) |  |  |
| NimblePros.SampleToDo.Web | GET | /listservices | sample/src/NimblePros.SampleToDo.Web/Program.cs::Main | sample/src/NimblePros.SampleToDo.Web/Program.cs:59 |  |  |  |  |  |  | Development | Ardalis.ListStartupServices |  |  |  |  |

### page

None.

### action

None.

### main

| module | symbol | how | at | pointed_by |
| --- | --- | --- | --- | --- |
| Clean.Architecture.Web | src/Clean.Architecture.Web/Program.cs::Program | top-level statements; WebApplication.CreateBuilder, then app.Run() | src/Clean.Architecture.Web/Program.cs:34 |  |
| Clean.Architecture.AspireHost | src/Clean.Architecture.AspireHost/AppHost.cs | top-level statements; DistributedApplication.CreateBuilder: the entry that starts the Clean variant whole | src/Clean.Architecture.AspireHost/AppHost.cs:3 | aspire.config.json, .aspire/settings.json |
| MinimalClean.Architecture.Web | MinimalClean/src/MinimalClean.Architecture.Web/Program.cs::Program | top-level statements; WebApplication.CreateBuilder, then app.Run() | MinimalClean/src/MinimalClean.Architecture.Web/Program.cs:31 |  |
| MinimalClean.Architecture.AspireHost | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs | top-level statements; DistributedApplication.CreateBuilder: the entry that starts the MinimalClean variant whole | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:3 |  |
| NimblePros.SampleToDo.Web | sample/src/NimblePros.SampleToDo.Web/Program.cs::Program.Main | static async Main | sample/src/NimblePros.SampleToDo.Web/Program.cs:101 |  |
| NimblePros.SampleToDo.AspireHost | sample/src/NimblePros.SampleToDo.AspireHost/Program.cs | top-level statements; DistributedApplication.CreateBuilder: the entry that starts the sample whole (Papercut and the Web project, no database container) | sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:3 |  |
| MinimalClean.Architecture.Web | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContextFactory.cs::AppDbContextFactory.CreateDbContext | design-time entry of the EF Core tools (dotnet ef), not used at run time | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContextFactory.cs:21 |  |

### resource

| name | kind | module | at | read_at |
| --- | --- | --- | --- | --- |
| sqlserver | SQL Server container, persistent lifetime | Clean.Architecture.AspireHost | src/Clean.Architecture.AspireHost/AppHost.cs:6 |  |
| cleanarchitecture | database of sqlserver; its name is the connection string name the Web project reads | Clean.Architecture.AspireHost | src/Clean.Architecture.AspireHost/AppHost.cs:10 | src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:22 |
| papercut | container jijiechen/papercut:latest, endpoints smtp (25) and ui (37408) | Clean.Architecture.AspireHost | src/Clean.Architecture.AspireHost/AppHost.cs:13 |  |
| web | project Clean.Architecture.Web, with the database reference, waits for the database and papercut | Clean.Architecture.AspireHost | src/Clean.Architecture.AspireHost/AppHost.cs:29 |  |
| sqlserver | SQL Server container, persistent lifetime | MinimalClean.Architecture.AspireHost | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:6 |  |
| AppDb | database of sqlserver; its name is the connection string name the Web project reads | MinimalClean.Architecture.AspireHost | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:10 | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/InfrastructureServiceExtensions.cs:16 |
| papercut | container jijiechen/papercut:latest, endpoints smtp (25) and ui (37408) | MinimalClean.Architecture.AspireHost | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:13 |  |
| web | project MinimalClean.Architecture.Web, with the database reference, at https://localhost:57379 | MinimalClean.Architecture.AspireHost | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:29 |  |
| papercut | container jijiechen/papercut:latest, endpoints smtp (25) and ui (37408) | NimblePros.SampleToDo.AspireHost | sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:6 |  |
| web | project NimblePros.SampleToDo.Web, with an HTTP health check on /health | NimblePros.SampleToDo.AspireHost | sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:22 |  |

### hook

| module | what | at | symbol |
| --- | --- | --- | --- |
| Clean.Architecture.Web | Mediator pipeline behavior LoggingBehavior around every command and query (the class comes from a package, not from the repository) | src/Clean.Architecture.Web/Configurations/MediatorConfig.cs:32 |  |
| Clean.Architecture.Infrastructure | EF Core SaveChanges interceptor that dispatches the domain events of the saved entities | src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:45 | src/Clean.Architecture.Infrastructure/Data/EventDispatcherInterceptor.cs::EventDispatchInterceptor.SavedChangesAsync |
| Clean.Architecture.Web | at start: migrations (SQL Server) or EnsureCreated (SQLite), then the seed, in Development or with Database:ApplyMigrationsOnStartup | src/Clean.Architecture.Web/Program.cs:30 | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs::UseAppMiddlewareAndSeedDatabase |
| MinimalClean.Architecture.Web | Mediator pipeline behavior LoggingBehavior | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MediatorConfig.cs:24 | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/LoggingBehavior.cs::LoggingBehavior.Handle |
| MinimalClean.Architecture.Web | EF Core SaveChanges interceptor that dispatches domain events of saved entities | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/InfrastructureServiceExtensions.cs:27 | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/EventDispatcherInterceptor.cs::EventDispatchInterceptor.SavedChangesAsync |
| MinimalClean.Architecture.Web | at start: drop the database when DatabaseOptions:RecreateOnStartup is true in Development, apply the migrations, seed the products | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs:39 | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs::SeedDatabase |
| NimblePros.SampleToDo.Web | Mediator pipeline behavior LoggingBehavior around every command and query | sample/src/NimblePros.SampleToDo.Web/Configurations/MediatorConfig.cs:31 | sample/src/NimblePros.SampleToDo.Web/LoggingBehavior.cs::LoggingBehavior.Handle |
| NimblePros.SampleToDo.Web | Mediator pipeline behavior CachingBehavior (IMemoryCache for ICacheable queries) | sample/src/NimblePros.SampleToDo.Web/Configurations/MediatorConfig.cs:32 | sample/src/NimblePros.SampleToDo.Web/CachingBehavior.cs::CachingBehavior.Handle |
| NimblePros.SampleToDo.Infrastructure | EF Core SaveChanges interceptor that dispatches the domain events of the saved entities | sample/src/NimblePros.SampleToDo.Infrastructure/InfrastructureServiceExtensions.cs:51 | sample/src/NimblePros.SampleToDo.Infrastructure/Data/EventDispatchInterceptor.cs::EventDispatchInterceptor.SavedChangesAsync |
| NimblePros.SampleToDo.Web | global exception handler: every unhandled exception becomes a 500 problem document | sample/src/NimblePros.SampleToDo.Web/Configurations/OptionConfigs.cs:22 | sample/src/NimblePros.SampleToDo.Web/Configurations/GlobalExceptionHandler.cs::GlobalExceptionHandler.TryHandleAsync |
| NimblePros.SampleToDo.Web | request localization (en, fr, fa) with the JSON files of i18n/ | sample/src/NimblePros.SampleToDo.Web/Program.cs:96 |  |
| NimblePros.SampleToDo.Web | at start: EnsureCreated, then the seed when there is no ToDo item (the seed deletes what is there) | sample/src/NimblePros.SampleToDo.Web/Configurations/MiddlewareConfig.cs:28 | sample/src/NimblePros.SampleToDo.Web/Configurations/MiddlewareConfig.cs::SeedDatabase |

### scheduled

None.

### event

| kind | module | what | at | runs_in | event | raised_at | dispatched_at | handler | does |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  |  | Cross-Platform Build & Test (Clean Architecture): push to any branch on the listed paths, every pull request, or by hand; jobs build-and-test (three OS) and build-and-test-sample (Ubuntu) | .github/workflows/cross-platform-build-test.yml:4 | GitHub Actions |  |  |  |  |  |
|  |  | Cross-Platform Build & Test (MinimalClean): push or pull request that touches MinimalClean/, or by hand; build only | .github/workflows/cross-platform-build-test-minimal.yml:4 | GitHub Actions |  |  |  |  |  |
|  |  | CodeQL Analysis: monthly cron (0 8 1 * *) or by hand | .github/workflows/codeql-analysis.yml:15 | GitHub Actions |  |  |  |  |  |
|  |  | Docs: push to main or pull request that touches docs/, or by hand; runs docs/build.sh | .github/workflows/docs-build.yml:12 | GitHub Actions |  |  |  |  |  |
|  |  | Deploy docs redirect to GitHub Pages: push to main that touches the workflow, or by hand | .github/workflows/hugo-docs.yml:9 | GitHub Actions |  |  |  |  |  |
|  |  | Publish Templates to NuGet: tag v*, release published, or by hand with the choice of the templates | .github/workflows/publish-templates.yml:7 | GitHub Actions |  |  |  |  |  |
|  |  | Publish to Nuget: tag v*, release published, or by hand (the Clean template only) | .github/workflows/publish.yml:7 | GitHub Actions |  |  |  |  |  |
|  |  | Bug Reproduction Video: pull request labeled bug from a branch of the repository, or by hand | .github/workflows/repro-bug.yml:4 | GitHub Actions |  |  |  |  |  |
|  |  | Dependabot: daily NuGet updates for /, /MinimalClean and /sample | .github/dependabot.yml:6 | Dependabot |  |  |  |  |  |
|  |  | Cloudflare Pages Git integration: builds docs with build.sh and deploys (the configuration lives in Cloudflare, outside the repository) | docs/build.sh:4 | Cloudflare Pages |  |  |  |  |  |
| domain_event | Clean.Architecture.Core |  | src/Clean.Architecture.Core/ContributorAggregate/Handlers/ContributorNameUpdatedEmailNotificationHandler.cs:10 |  | ContributorNameUpdatedEvent | src/Clean.Architecture.Core/ContributorAggregate/Contributor.cs:21 | src/Clean.Architecture.Infrastructure/Data/EventDispatcherInterceptor.cs:27 | src/Clean.Architecture.Core/ContributorAggregate/Handlers/ContributorNameUpdatedEmailNotificationHandler.cs::ContributorNameUpdatedEmailNotificationHandler | sends an email through IEmailSender |
| domain_event | Clean.Architecture.Core |  | src/Clean.Architecture.Core/ContributorAggregate/Handlers/ContributorDeletedHandler.cs:9 |  | ContributorDeletedEvent | src/Clean.Architecture.Core/Services/DeleteContributorService.cs:26 | src/Clean.Architecture.Core/Services/DeleteContributorService.cs:26 | src/Clean.Architecture.Core/ContributorAggregate/Handlers/ContributorDeletedHandler.cs::ContributorDeletedHandler | sends an email through IEmailSender |
| domain_event | NimblePros.SampleToDo.Core |  | sample/src/NimblePros.SampleToDo.Core/ContributorAggregate/Handlers/ContributorNameUpdatedEventLoggingHandler.cs:11 |  | ContributorNameUpdatedEvent | sample/src/NimblePros.SampleToDo.Core/ContributorAggregate/Contributor.cs:18 | sample/src/NimblePros.SampleToDo.Infrastructure/Data/EventDispatchInterceptor.cs:28 | sample/src/NimblePros.SampleToDo.Core/ContributorAggregate/Handlers/ContributorNameUpdatedEventLoggingHandler.cs::ContributorNameUpdatedEventLoggingHandler | logs |
| domain_event | NimblePros.SampleToDo.Core |  | sample/src/NimblePros.SampleToDo.Core/ContributorAggregate/Handlers/ContributorDeletedHandler.cs:20 |  | ContributorDeletedEvent | sample/src/NimblePros.SampleToDo.Core/Services/DeleteContributorService.cs:31 | sample/src/NimblePros.SampleToDo.Core/Services/DeleteContributorService.cs:31 | sample/src/NimblePros.SampleToDo.Core/ContributorAggregate/Handlers/ContributorDeletedHandler.cs::ContributorDeletedHandler | removes the deleted contributor from the items of every project |
| domain_event | NimblePros.SampleToDo.Core |  | sample/src/NimblePros.SampleToDo.Core/ProjectAggregate/Handlers/NewItemAddedLoggingHandler.cs:11 |  | NewItemAddedEvent | sample/src/NimblePros.SampleToDo.Core/ProjectAggregate/Project.cs:24 | sample/src/NimblePros.SampleToDo.Infrastructure/Data/EventDispatchInterceptor.cs:28 | sample/src/NimblePros.SampleToDo.Core/ProjectAggregate/Handlers/NewItemAddedLoggingHandler.cs::NewItemAddedLoggingHandler | logs |
| domain_event | NimblePros.SampleToDo.Core |  | sample/src/NimblePros.SampleToDo.Core/ProjectAggregate/Handlers/ItemCompletedEmailNotificationHandler.cs:18 |  | ToDoItemCompletedEvent | sample/src/NimblePros.SampleToDo.Core/ProjectAggregate/ToDoItem.cs:36 | sample/src/NimblePros.SampleToDo.Infrastructure/Data/EventDispatchInterceptor.cs:28 | sample/src/NimblePros.SampleToDo.Core/ProjectAggregate/Handlers/ItemCompletedEmailNotificationHandler.cs::ItemCompletedEmailNotificationHandler | sends an email through IEmailSender |
| domain_event | NimblePros.SampleToDo.Core |  | sample/src/NimblePros.SampleToDo.Core/ProjectAggregate/Handlers/ContributorAddedToItemLoggingHandler.cs:11 |  | ContributorAddedToItemEvent | sample/src/NimblePros.SampleToDo.Core/ProjectAggregate/ToDoItem.cs:47 | sample/src/NimblePros.SampleToDo.Infrastructure/Data/EventDispatchInterceptor.cs:28 | sample/src/NimblePros.SampleToDo.Core/ProjectAggregate/Handlers/ContributorAddedToItemLoggingHandler.cs::ContributorAddedToItemLoggingHandler | logs |

### test

| module | at | runner | needs |
| --- | --- | --- | --- |
| Clean.Architecture.UnitTests | tests/Clean.Architecture.UnitTests/Core/ContributorAggregate/ContributorConstructor.cs | xunit |  |
| Clean.Architecture.UnitTests | tests/Clean.Architecture.UnitTests/Core/ContributorAggregate/ContributorIdFrom.cs | xunit |  |
| Clean.Architecture.UnitTests | tests/Clean.Architecture.UnitTests/Core/ContributorAggregate/ContributorNameFrom.cs | xunit |  |
| Clean.Architecture.UnitTests | tests/Clean.Architecture.UnitTests/Core/ContributorAggregate/ContributorUpdateName.cs | xunit |  |
| Clean.Architecture.UnitTests | tests/Clean.Architecture.UnitTests/Core/Services/DeleteContributorSevice_DeleteContributor.cs | xunit |  |
| Clean.Architecture.UnitTests | tests/Clean.Architecture.UnitTests/UseCases/Contributors/CreateContributorHandlerHandle.cs | xunit |  |
| Clean.Architecture.IntegrationTests | tests/Clean.Architecture.IntegrationTests/Data/EfRepositoryAdd.cs | xunit |  |
| Clean.Architecture.IntegrationTests | tests/Clean.Architecture.IntegrationTests/Data/EfRepositoryDelete.cs | xunit |  |
| Clean.Architecture.IntegrationTests | tests/Clean.Architecture.IntegrationTests/Data/EfRepositoryUpdate.cs | xunit |  |
| Clean.Architecture.IntegrationTests | tests/Clean.Architecture.IntegrationTests/Data/SqliteContributorPersistence.cs | xunit |  |
| Clean.Architecture.FunctionalTests | tests/Clean.Architecture.FunctionalTests/ApiEndpoints/ContributorGetById.cs:12 | xunit |  |
| Clean.Architecture.FunctionalTests | tests/Clean.Architecture.FunctionalTests/ApiEndpoints/ContributorList.cs:11 | xunit |  |
| Clean.Architecture.FunctionalTests | tests/Clean.Architecture.FunctionalTests/DockerAvailabilityTests.cs:8 | xunit |  |
| Clean.Architecture.FunctionalTests | tests/Clean.Architecture.FunctionalTests/SqlServerOnLinuxTests.cs:24 | xunit | Docker with Linux containers, or it is skipped unless REQUIRE_SQL_SERVER_TESTS is true |
| Clean.Architecture.FunctionalTests | tests/Clean.Architecture.FunctionalTests/SqliteFallbackTests.cs:10 | xunit |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/Core/ContributorAggregate/ContributorConstructor.cs | xunit |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/Core/ContributorAggregate/ContributorIdFrom.cs | xunit |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/Core/Handlers/ItemCompletedEmailNotificationHandlerHandle.cs | xunit |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/Core/ProjectAggregate/ProjectConstructor.cs | xunit |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/Core/ProjectAggregate/ProjectNameFrom.cs | xunit |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/Core/ProjectAggregate/Project_AddItem.cs | xunit |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/Core/ProjectAggregate/ToDoItemConstructor.cs | xunit |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/Core/ProjectAggregate/ToDoItemMarkComplete.cs | xunit |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/Core/Services/DeleteContributorSevice_DeleteContributor.cs | xunit |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/Core/Services/ToDoItemSearchServiceTests.cs | xunit |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/Core/Specifications/IncompleteItemSpecificationsConstructor.cs | xunit |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/UseCases/Contributors/CreateContributorHandlerHandle.cs | xunit |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/UseCases/Contributors/GetContributorByIdHandlerHandle.cs | xunit |  |
| NimblePros.SampleToDo.UnitTests | sample/tests/NimblePros.SampleToDo.UnitTests/UseCases/Contributors/UpdateContributorHandlerHandle.cs | xunit |  |
| NimblePros.SampleToDo.IntegrationTests | sample/tests/NimblePros.SampleToDo.IntegrationTests/Data/EfRepositoryAdd.cs | xunit |  |
| NimblePros.SampleToDo.IntegrationTests | sample/tests/NimblePros.SampleToDo.IntegrationTests/Data/EfRepositoryDelete.cs | xunit |  |
| NimblePros.SampleToDo.IntegrationTests | sample/tests/NimblePros.SampleToDo.IntegrationTests/Data/EfRepositoryUpdate.cs | xunit |  |
| NimblePros.SampleToDo.IntegrationTests | sample/tests/NimblePros.SampleToDo.IntegrationTests/Data/ListIncompleteItemsQueryServiceTests.cs | xunit |  |
| NimblePros.SampleToDo.IntegrationTests | sample/tests/NimblePros.SampleToDo.IntegrationTests/Data/SqliteContributorPersistence.cs | xunit |  |
| NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorCreate.cs | xunit |  |
| NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorDelete.cs | xunit |  |
| NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorGetById.cs | xunit |  |
| NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorList.cs:16 | xunit |  |
| NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorUpdate.cs | xunit |  |
| NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectAddToDoItem.cs | xunit |  |
| NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectCreate.cs | xunit |  |
| NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectGetById.cs | xunit |  |
| NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectItemMarkComplete.cs:26 | xunit | Docker: starts a Papercut container on host port 25 |
| NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectList.cs | xunit |  |

## 10. Routes and their callers

| kind | module | method | path | from | caller | handler | built_at | also | address | written_as | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| test, in-memory host | Clean.Architecture.Web | GET | /Contributors | Clean.Architecture.FunctionalTests | tests/Clean.Architecture.FunctionalTests/ApiEndpoints/ContributorList.cs:14 | src/Clean.Architecture.Web/Contributors/List.cs::List |  |  |  |  |  |
| test, in-memory host | Clean.Architecture.Web | GET | /Contributors/{ContributorId:int} | Clean.Architecture.FunctionalTests | tests/Clean.Architecture.FunctionalTests/ApiEndpoints/ContributorGetById.cs:15 | src/Clean.Architecture.Web/Contributors/GetById.cs::GetById | src/Clean.Architecture.Web/Contributors/GetById.GetContributorByIdRequest.cs:6 | tests/Clean.Architecture.FunctionalTests/ApiEndpoints/ContributorGetById.cs:25, tests/Clean.Architecture.FunctionalTests/SqliteFallbackTests.cs:20, tests/Clean.Architecture.FunctionalTests/SqliteFallbackTests.cs:80, tests/Clean.Architecture.FunctionalTests/SqlServerOnLinuxTests.cs:114 |  |  |  |
| http file | Clean.Architecture.Web | GET | /Contributors | api.http | src/Clean.Architecture.Web/api.http:6 | src/Clean.Architecture.Web/Contributors/List.cs::List |  |  | https://localhost:57679 |  |  |
| http file | Clean.Architecture.Web | GET | /Contributors/{ContributorId:int} | api.http | src/Clean.Architecture.Web/api.http:12 | src/Clean.Architecture.Web/Contributors/GetById.cs::GetById |  |  | https://localhost:57679 |  |  |
| http file | Clean.Architecture.Web | POST | /Contributors | api.http | src/Clean.Architecture.Web/api.http:17 | src/Clean.Architecture.Web/Contributors/Create.cs::Create |  |  | https://localhost:57679 |  |  |
| http file | Clean.Architecture.Web | PUT | /Contributors/{ContributorId:int} | api.http | src/Clean.Architecture.Web/api.http:30 | src/Clean.Architecture.Web/Contributors/Update.cs::Update |  |  | https://localhost:57679 |  |  |
| http file | Clean.Architecture.Web | DELETE | /Contributors/{ContributorId:int} | api.http | src/Clean.Architecture.Web/api.http:42 | src/Clean.Architecture.Web/Contributors/Delete.cs::Delete |  |  | https://localhost:57679 |  |  |
| ci, wait-on before Playwright | Clean.Architecture.ServiceDefaults | GET | /health | GitHub Actions | .github/workflows/repro-bug.yml:231 | src/Clean.Architecture.ServiceDefaults/Extensions.cs::MapDefaultEndpoints |  |  | http://127.0.0.1:5010 |  |  |
| http file | MinimalClean.Architecture.Web | GET | /Products | api.http | MinimalClean/src/MinimalClean.Architecture.Web/api.http:6 | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/List/ListEndpoint.cs::ListEndpoint |  |  | https://localhost:57379 | /products |  |
| http file | MinimalClean.Architecture.Web | GET | /Products/{ProductId} | api.http | MinimalClean/src/MinimalClean.Architecture.Web/api.http:10 | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/GetById/GetByIdEndpoint.cs::GetByIdEndpoint |  |  | https://localhost:57379 | /products/1 |  |
| http file | MinimalClean.Architecture.Web | POST | /Products | api.http | MinimalClean/src/MinimalClean.Architecture.Web/api.http:14 | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/Create/CreateEndpoint.cs::CreateEndpoint |  |  | https://localhost:57379 | /products |  |
| http file | MinimalClean.Architecture.Web | POST | /cart | api.http | MinimalClean/src/MinimalClean.Architecture.Web/api.http:23 | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartEndpoint.cs::AddToCartEndpoint |  | MinimalClean/src/MinimalClean.Architecture.Web/api.http:32 | https://localhost:57379 |  |  |
| http file | MinimalClean.Architecture.Web | GET | /cart/{CartId} | api.http | MinimalClean/src/MinimalClean.Architecture.Web/api.http:42 | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/GetById/GetByIdEndpoint.cs::GetByIdEndpoint |  |  | https://localhost:57379 |  |  |
| http file | MinimalClean.Architecture.Web | POST | /cart/{CartId}/checkout | api.http | MinimalClean/src/MinimalClean.Architecture.Web/api.http:46 | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutEndpoint.cs::CheckoutEndpoint |  |  | https://localhost:57379 |  |  |
| test, in-memory host | NimblePros.SampleToDo.Web | GET | /Contributors | NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorList.cs:19 | sample/src/NimblePros.SampleToDo.Web/Contributors/List.cs::List |  |  |  |  |  |
| test, in-memory host | NimblePros.SampleToDo.Web | POST | /Contributors | NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorCreate.cs:23 | sample/src/NimblePros.SampleToDo.Web/Contributors/Create.cs::Create |  |  |  |  |  |
| test, in-memory host | NimblePros.SampleToDo.Web | GET | /Contributors/{ContributorId:int} | NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorGetById.cs:19 | sample/src/NimblePros.SampleToDo.Web/Contributors/GetById.cs::GetById |  | sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorGetById.cs:29, sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorDelete.cs:23 |  |  |  |
| test, in-memory host | NimblePros.SampleToDo.Web | PUT | /Contributors/{ContributorId:int} | NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorUpdate.cs:26 | sample/src/NimblePros.SampleToDo.Web/Contributors/Update.cs::Update |  | sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorUpdate.cs:40, sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorUpdate.cs:52 |  |  |  |
| test, in-memory host | NimblePros.SampleToDo.Web | DELETE | /Contributors/{ContributorId:int} | NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorDelete.cs:20 | sample/src/NimblePros.SampleToDo.Web/Contributors/Delete.cs::Delete |  | sample/tests/NimblePros.SampleToDo.FunctionalTests/Contributors/ContributorDelete.cs:31 |  |  |  |
| test, in-memory host | NimblePros.SampleToDo.Web | GET | /Projects | NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectList.cs:19 | sample/src/NimblePros.SampleToDo.Web/Projects/List.cs::List |  |  |  |  |  |
| test, in-memory host | NimblePros.SampleToDo.Web | POST | /Projects | NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectCreate.cs:23 | sample/src/NimblePros.SampleToDo.Web/Projects/Create.cs::Create |  |  |  |  |  |
| test, in-memory host | NimblePros.SampleToDo.Web | GET | /Projects/{ProjectId:int} | NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectGetById.cs:21 | sample/src/NimblePros.SampleToDo.Web/Projects/GetById.cs::GetById |  | sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectGetById.cs:32, sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectAddToDoItem.cs:40, sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectItemMarkComplete.cs:44 |  |  |  |
| test, in-memory host | NimblePros.SampleToDo.Web | POST | /Projects/{ProjectId:int}/ToDoItems | NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectAddToDoItem.cs:30 | sample/src/NimblePros.SampleToDo.Web/Projects/CreateToDoItem.cs::Create |  | sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectAddToDoItem.cs:60, sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectAddToDoItem.cs:109, sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectAddToDoItem.cs:129, sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectAddToDoItem.cs:356 |  |  | fifteen calls in this file (ten in [Fact] tests, five in disabled private methods), five listed |
| test, in-memory host | NimblePros.SampleToDo.Web | POST | /Projects/{ProjectId:int}/ToDoItems/{ToDoItemId:int} | NimblePros.SampleToDo.FunctionalTests | sample/tests/NimblePros.SampleToDo.FunctionalTests/Projects/ProjectItemMarkComplete.cs:37 | sample/src/NimblePros.SampleToDo.Web/Projects/MarkItemComplete.cs::MarkItemComplete |  |  |  |  |  |
| http file | NimblePros.SampleToDo.Web | GET | /Contributors | api.http | sample/src/NimblePros.SampleToDo.Web/api.http:6 | sample/src/NimblePros.SampleToDo.Web/Contributors/List.cs::List |  |  | https://localhost:57678 |  |  |
| http file | NimblePros.SampleToDo.Web | GET | /Contributors/{ContributorId:int} | api.http | sample/src/NimblePros.SampleToDo.Web/api.http:12 | sample/src/NimblePros.SampleToDo.Web/Contributors/GetById.cs::GetById |  |  | https://localhost:57678 |  |  |
| http file | NimblePros.SampleToDo.Web | POST | /Contributors | api.http | sample/src/NimblePros.SampleToDo.Web/api.http:17 | sample/src/NimblePros.SampleToDo.Web/Contributors/Create.cs::Create |  |  | https://localhost:57678 |  |  |
| http file | NimblePros.SampleToDo.Web | PUT | /Contributors/{ContributorId:int} | api.http | sample/src/NimblePros.SampleToDo.Web/api.http:30 | sample/src/NimblePros.SampleToDo.Web/Contributors/Update.cs::Update |  |  | https://localhost:57678 |  |  |
| http file | NimblePros.SampleToDo.Web | DELETE | /Contributors/{ContributorId:int} | api.http | sample/src/NimblePros.SampleToDo.Web/api.http:42 | sample/src/NimblePros.SampleToDo.Web/Contributors/Delete.cs::Delete |  |  | https://localhost:57678 |  |  |
| http file | NimblePros.SampleToDo.Web | GET | /Projects | api.http | sample/src/NimblePros.SampleToDo.Web/api.http:48 | sample/src/NimblePros.SampleToDo.Web/Projects/List.cs::List |  |  | https://localhost:57678 |  |  |
| http file | NimblePros.SampleToDo.Web | GET | /Projects/{ProjectId:int} | api.http | sample/src/NimblePros.SampleToDo.Web/api.http:54 | sample/src/NimblePros.SampleToDo.Web/Projects/GetById.cs::GetById |  |  | https://localhost:57678 |  |  |
| http file | NimblePros.SampleToDo.Web | DELETE | /Projects/{ProjectId:int} | api.http | sample/src/NimblePros.SampleToDo.Web/api.http:60 | sample/src/NimblePros.SampleToDo.Web/Projects/Delete.cs::Delete |  |  | https://localhost:57678 |  |  |
| http file | NimblePros.SampleToDo.Web | POST | /Projects | api.http | sample/src/NimblePros.SampleToDo.Web/api.http:65 | sample/src/NimblePros.SampleToDo.Web/Projects/Create.cs::Create |  |  | https://localhost:57678 |  |  |
| http file | NimblePros.SampleToDo.Web | POST | /Projects/{ProjectId:int}/ToDoItems/{ToDoItemId:int} | api.http | sample/src/NimblePros.SampleToDo.Web/api.http:88 | sample/src/NimblePros.SampleToDo.Web/Projects/MarkItemComplete.cs::MarkItemComplete |  |  | https://localhost:57678 |  |  |
| Aspire HTTP health check | NimblePros.SampleToDo.ServiceDefaults | GET | /health | NimblePros.SampleToDo.AspireHost | sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:23 | sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs::MapDefaultEndpoints |  |  |  |  |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| microsoft-sql-server | EF Core UseSqlServer: with the Aspire connection string cleanarchitecture, or with DefaultConnection on Windows or when USE_SQL_SERVER is true | src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:38 |
| sqlite | EF Core UseSqlite with SqliteConnection (database.sqlite), otherwise | src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:42 |
| SMTP | MailKit ConnectAsync to Mailserver:Hostname and Port, without TLS | src/Clean.Architecture.Infrastructure/Email/MimeKitEmailSender.cs:16 |
| SMTP | MailKit SendAsync: the notification of a renamed or deleted contributor | src/Clean.Architecture.Infrastructure/Email/MimeKitEmailSender.cs:24 |
| microsoft-sql-server | Aspire starts the SQL Server container and creates the database cleanarchitecture | src/Clean.Architecture.AspireHost/AppHost.cs:6 |
| papercut-smtp | Aspire starts the Papercut container (ports 25 and 37408) | src/Clean.Architecture.AspireHost/AppHost.cs:13 |
| Aspire Dashboard | OTLP export of logs, metrics and traces, when OTEL_EXPORTER_OTLP_ENDPOINT is set | src/Clean.Architecture.ServiceDefaults/Extensions.cs:87 |
| microsoft-sql-server | Testcontainers starts mcr.microsoft.com/mssql/server:2025-latest for the functional tests | tests/Clean.Architecture.FunctionalTests/CustomWebApplicationFactory.cs:82 |
| microsoft-sql-server | Testcontainers starts a SQL Server container to run the real migrations | tests/Clean.Architecture.FunctionalTests/SqlServerOnLinuxTests.cs:37 |
| microsoft-sql-server | Testcontainers starts mcr.microsoft.com/mssql/server:2025-latest to verify Docker availability | tests/Clean.Architecture.FunctionalTests/DockerAvailabilityTests.cs:22 |
| docker | asks the Docker engine whether it runs Linux containers | tests/Clean.Architecture.FunctionalTests/DockerEnvironment.cs:34 |
| microsoft-sql-server | EF Core UseSqlServer with the connection string AppDb, always | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/InfrastructureServiceExtensions.cs:26 |
| microsoft-sql-server | design-time connection of the EF Core tools, from ConnectionStrings__AppDb or a default written in the source | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContextFactory.cs:29 |
| SMTP | MailKit ConnectAsync; registered, but no code of MinimalClean calls SendEmailAsync | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Email/MimeKitEmailSender.cs:18 |
| microsoft-sql-server | Aspire starts the SQL Server container and creates the database AppDb | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:6 |
| papercut-smtp | Aspire starts the Papercut container (ports 25 and 37408) | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:13 |
| Aspire Dashboard | OTLP export of logs, metrics and traces, when OTEL_EXPORTER_OTLP_ENDPOINT is set | MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/Extensions.cs:87 |
| sqlite | EF Core UseSqlite with SqliteConnection (database.sqlite), in Development and in production | sample/src/NimblePros.SampleToDo.Infrastructure/InfrastructureServiceExtensions.cs:49 |
| sqlite | a second AddDbContext with UseSqlite, outside the Testing environment | sample/src/NimblePros.SampleToDo.Web/Program.cs:48 |
| SMTP | MailKit ConnectAsync to Mailserver:Hostname and Port | sample/src/NimblePros.SampleToDo.Infrastructure/Email/MimeKitEmailSender.cs:21 |
| SMTP | MailKit SendAsync: the notification of a completed item | sample/src/NimblePros.SampleToDo.Infrastructure/Email/MimeKitEmailSender.cs:29 |
| SMTP | System.Net.Mail to localhost; obsolete class, registered nowhere | sample/src/NimblePros.SampleToDo.Infrastructure/Email/SmtpEmailSender.cs:25 |
| papercut-smtp | Aspire starts the Papercut container (ports 25 and 37408) | sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:6 |
| Aspire Dashboard | OTLP export of logs, metrics and traces, when OTEL_EXPORTER_OTLP_ENDPOINT is set | sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs:87 |
| Aspire Dashboard | Serilog OpenTelemetry sink, configured without an endpoint | sample/src/NimblePros.SampleToDo.Web/appsettings.json:26 |
| papercut-smtp | Testcontainers starts jijiechen/papercut:latest bound to host port 25 for one test class | sample/tests/NimblePros.SampleToDo.FunctionalTests/Fixtures/SmtpServerFixture.cs:24 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through | access | keys |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cleanarchitecture/Contributors | table (EF Core): SQL Server under Aspire or on Windows, SQLite file otherwise | src/Clean.Architecture.Infrastructure/Data/AppDbContext.cs:6, src/Clean.Architecture.Infrastructure/Data/Config/ContributorConfiguration.cs:5, src/Clean.Architecture.Infrastructure/Data/Migrations/20231218143922_PhoneNumber.cs:14 | entità | src/Clean.Architecture.UseCases/Contributors/Create/CreateContributorHandler.cs::CreateContributorHandler.Handle, src/Clean.Architecture.UseCases/Contributors/Update/UpdateContributorHandler.cs::UpdateContributorHandler.Handle, src/Clean.Architecture.Core/Services/DeleteContributorService.cs::DeleteContributorService.DeleteContributor, src/Clean.Architecture.Infrastructure/Data/SeedData.cs::SeedData.PopulateTestDataAsync | src/Clean.Architecture.UseCases/Contributors/GetById/GetContributorByIdHandler.cs::GetContributorByIdHandler.Handle, src/Clean.Architecture.Infrastructure/Data/Queries/ListContributorsQueryService.cs::ListContributorsQueryService.ListAsync, src/Clean.Architecture.UseCases/Contributors/Update/UpdateContributorHandler.cs::UpdateContributorHandler.Handle, src/Clean.Architecture.Core/Services/DeleteContributorService.cs::DeleteContributorService.DeleteContributor, src/Clean.Architecture.Infrastructure/Data/SeedData.cs::SeedData.InitializeAsync | `{"writes": ["src/Clean.Architecture.Web/Contributors/Create.cs::Create", "src/Clean.Architecture.Web/Contributors/Update.cs::Update", "src/Clean.Architecture.Web/Contributors/Delete.cs::Delete"], "reads": ["src/Clean.Architecture.Web/Contributors/GetById.cs::GetById", "src/Clean.Architecture.Web/Contributors/List.cs::List"]}` | generic repository EfRepository<Contributor> (Ardalis.Specification) and one raw SQL query |  |
| AppDb/Products | SQL Server table (EF Core) | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContext.cs:12, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/Migrations/20251020223304_Initial.cs:30 | entità | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/Create/CreateEndpoint.cs::CreateEndpoint.ExecuteAsync, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/SeedData.cs::SeedData.PopulateTestDataAsync, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/Config/ProductConfiguration.cs:24 | MinimalClean/src/MinimalClean.Architecture.Web/ProductFeatures/GetById/GetProductHandler.cs::GetProductHandler.Handle, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/Queries/ListProductsQueryService.cs::ListProductsQueryService.ListAsync, MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartHandler.cs::AddToCartHandler.Handle, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/SeedData.cs::SeedData.InitializeAsync |  |  |  |
| AppDb/Carts | SQL Server tables Carts and CartItems (EF Core) | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContext.cs:13, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContext.cs:14, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/Config/CartItemConfiguration.cs:11, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/Migrations/20251020223304_Initial.cs:17 | entità | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartHandler.cs::AddToCartHandler.Handle, MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutHandler.cs::CheckoutHandler.Handle | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/AddToCart/AddToCartHandler.cs::AddToCartHandler.Handle, MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutHandler.cs::CheckoutHandler.Handle, MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/GetById/GetCartHandler.cs::GetCartHandler.Handle |  |  |  |
| AppDb/GuestUsers | SQL Server table (EF Core) | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContext.cs:15 | entità | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutHandler.cs::CheckoutHandler.Handle | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutHandler.cs::CheckoutHandler.Handle |  |  |  |
| AppDb/Orders | SQL Server tables Orders and OrderItems (EF Core) | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContext.cs:16, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContext.cs:17, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/Config/OrderItemConfiguration.cs:13 | entità | MinimalClean/src/MinimalClean.Architecture.Web/CartFeatures/Checkout/CheckoutHandler.cs::CheckoutHandler.Handle |  |  |  |  |
| database.sqlite/Contributors | SQLite table (EF Core, created with EnsureCreated) | sample/src/NimblePros.SampleToDo.Infrastructure/Data/AppDbContext.cs:14, sample/src/NimblePros.SampleToDo.Infrastructure/Data/Config/ContributorConfiguration.cs:9 | entità | sample/src/NimblePros.SampleToDo.UseCases/Contributors/Commands/Create/CreateContributorHandler.cs::CreateContributorHandler.Handle, sample/src/NimblePros.SampleToDo.UseCases/Contributors/Commands/Update/UpdateContributorHandler.cs::UpdateContributorHandler.Handle, sample/src/NimblePros.SampleToDo.Core/Services/DeleteContributorService.cs::DeleteContributorService.DeleteContributor, sample/src/NimblePros.SampleToDo.Web/SeedData.cs::SeedData.PopulateTestDataAsync | sample/src/NimblePros.SampleToDo.UseCases/Contributors/Queries/GetById/GetContributorByIdHandler.cs::GetContributorByIdHandler.Handle, sample/src/NimblePros.SampleToDo.Infrastructure/Data/Queries/ListContributorsQueryService.cs::ListContributorsQueryService.ListAsync, sample/src/NimblePros.SampleToDo.UseCases/Contributors/Commands/Update/UpdateContributorHandler.cs::UpdateContributorHandler.Handle, sample/src/NimblePros.SampleToDo.Core/Services/DeleteContributorService.cs::DeleteContributorService.DeleteContributor, sample/src/NimblePros.SampleToDo.Web/SeedData.cs::SeedData.PopulateTestDataAsync |  |  |  |
| database.sqlite/Projects | SQLite table (EF Core, created with EnsureCreated) | sample/src/NimblePros.SampleToDo.Infrastructure/Data/AppDbContext.cs:13, sample/src/NimblePros.SampleToDo.Infrastructure/Data/Config/ProjectConfiguration.cs:9 | entità | sample/src/NimblePros.SampleToDo.UseCases/Projects/Create/CreateProjectHandler.cs::CreateProjectHandler.Handle, sample/src/NimblePros.SampleToDo.UseCases/Projects/Update/UpdateProjectHandler.cs::UpdateProjectHandler.Handle, sample/src/NimblePros.SampleToDo.UseCases/Projects/Delete/DeleteProjectHandler.cs::DeleteProjectHandler.Handle, sample/src/NimblePros.SampleToDo.Core/ContributorAggregate/Handlers/ContributorDeletedHandler.cs::ContributorDeletedHandler.Handle, sample/src/NimblePros.SampleToDo.Web/SeedData.cs::SeedData.PopulateTestDataAsync | sample/src/NimblePros.SampleToDo.UseCases/Projects/GetWithAllItems/GetProjectWithAllItemsHandler.cs::GetProjectWithAllItemsHandler.Handle, sample/src/NimblePros.SampleToDo.Infrastructure/Data/Queries/ListProjectsShallowQueryService.cs::ListProjectsShallowQueryService.ListAsync, sample/src/NimblePros.SampleToDo.UseCases/Projects/Update/UpdateProjectHandler.cs::UpdateProjectHandler.Handle, sample/src/NimblePros.SampleToDo.UseCases/Projects/Delete/DeleteProjectHandler.cs::DeleteProjectHandler.Handle, sample/src/NimblePros.SampleToDo.UseCases/Projects/AddToDoItem/AddToDoItemHandler.cs::AddToDoItemHandler.Handle, sample/src/NimblePros.SampleToDo.UseCases/Projects/MarkToDoItemComplete/MarkToDoItemCompleteHandler.cs::MarkToDoItemCompleteHandler.Handle, sample/src/NimblePros.SampleToDo.Core/ContributorAggregate/Handlers/ContributorDeletedHandler.cs::ContributorDeletedHandler.Handle, sample/src/NimblePros.SampleToDo.Core/Services/ToDoItemSearchService.cs::ToDoItemSearchService.GetAllIncompleteItemsAsync, sample/src/NimblePros.SampleToDo.Core/Services/ToDoItemSearchService.cs::ToDoItemSearchService.GetNextIncompleteItemAsync, sample/src/NimblePros.SampleToDo.Web/SeedData.cs::SeedData.PopulateTestDataAsync |  |  |  |
| database.sqlite/ToDoItems | SQLite table (EF Core, created with EnsureCreated), written through the Project aggregate | sample/src/NimblePros.SampleToDo.Infrastructure/Data/AppDbContext.cs:12, sample/src/NimblePros.SampleToDo.Infrastructure/Data/Config/ToDoItemConfiguration.cs:10 | entità | sample/src/NimblePros.SampleToDo.UseCases/Projects/AddToDoItem/AddToDoItemHandler.cs::AddToDoItemHandler.Handle, sample/src/NimblePros.SampleToDo.UseCases/Projects/MarkToDoItemComplete/MarkToDoItemCompleteHandler.cs::MarkToDoItemCompleteHandler.Handle, sample/src/NimblePros.SampleToDo.Core/ContributorAggregate/Handlers/ContributorDeletedHandler.cs::ContributorDeletedHandler.Handle, sample/src/NimblePros.SampleToDo.Web/SeedData.cs::SeedData.PopulateTestDataAsync | sample/src/NimblePros.SampleToDo.Infrastructure/Data/Queries/ListIncompleteItemsQueryService.cs::ListIncompleteItemsQueryService.ListAsync, sample/src/NimblePros.SampleToDo.UseCases/Projects/GetWithAllItems/GetProjectWithAllItemsHandler.cs::GetProjectWithAllItemsHandler.Handle, sample/src/NimblePros.SampleToDo.UseCases/Projects/MarkToDoItemComplete/MarkToDoItemCompleteHandler.cs::MarkToDoItemCompleteHandler.Handle, sample/src/NimblePros.SampleToDo.Core/ContributorAggregate/Handlers/ContributorDeletedHandler.cs::ContributorDeletedHandler.Handle, sample/src/NimblePros.SampleToDo.Core/Services/ToDoItemSearchService.cs::ToDoItemSearchService.GetAllIncompleteItemsAsync, sample/src/NimblePros.SampleToDo.Core/Services/ToDoItemSearchService.cs::ToDoItemSearchService.GetNextIncompleteItemAsync, sample/src/NimblePros.SampleToDo.Web/SeedData.cs::SeedData.InitializeAsync, sample/src/NimblePros.SampleToDo.Web/SeedData.cs::SeedData.PopulateTestDataAsync |  |  |  |
| memory cache/query result | IMemoryCache entry per ICacheable query, key from GetCacheKey, absolute expiration from the Caching section | sample/src/NimblePros.SampleToDo.Web/Program.cs:51, sample/src/NimblePros.SampleToDo.UseCases/ICacheable.cs:2 | entità | sample/src/NimblePros.SampleToDo.Web/CachingBehavior.cs::CachingBehavior.Handle | sample/src/NimblePros.SampleToDo.Web/CachingBehavior.cs::CachingBehavior.Handle |  |  | sample/src/NimblePros.SampleToDo.UseCases/Projects/GetWithAllItems/GetProjectWithAllItemsQuery.cs:12, sample/src/NimblePros.SampleToDo.UseCases/Projects/ListShallow/ListProjectsShallowQuery.cs:10, sample/src/NimblePros.SampleToDo.UseCases/Projects/ListIncompleteItems/ListIncompleteItemsByProjectQuery.cs:10, sample/src/NimblePros.SampleToDo.UseCases/Contributors/Queries/GetById/GetContributorByIdQuery.cs:11, sample/src/NimblePros.SampleToDo.UseCases/Contributors/Queries/List/ListContributorsQuery.cs:10 |
| file/log.txt | Serilog File sink, one file a day | sample/src/NimblePros.SampleToDo.Web/appsettings.json:21 | filesystem | sample/src/NimblePros.SampleToDo.Web/Configurations/LoggerConfig.cs::LoggerConfig.AddLoggerConfigs |  |  |  |  |
| file/i18n | JSON localization files read at run time (en, fa, fr) | sample/src/NimblePros.SampleToDo.Web/i18n/en/Project.json, sample/src/NimblePros.SampleToDo.Web/i18n/fa/Project.json, sample/src/NimblePros.SampleToDo.Web/i18n/fr/Project.json | filesystem |  | sample/src/NimblePros.SampleToDo.Web/Program.cs:69, sample/src/NimblePros.SampleToDo.Core/Localization.cs::Localization |  |  |  |

## 13. Configuration

| declared_in | key | reads | note |
| --- | --- | --- | --- |
| src/Clean.Architecture.AspireHost/AppHost.cs:10, src/Clean.Architecture.AspireHost/AppHost.cs:30 | ConnectionStrings:cleanarchitecture | src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:22, src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:35 | given by Aspire at run time from the name of the database resource |
| src/Clean.Architecture.Web/appsettings.json:7, tests/Clean.Architecture.FunctionalTests/CustomWebApplicationFactory.cs:183, sample/src/NimblePros.SampleToDo.Web/appsettings.json:3 | ConnectionStrings:DefaultConnection | src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:23, src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:36 | the sample declares it and never reads it |
| src/Clean.Architecture.Web/appsettings.json:9, src/Clean.Architecture.Web/appsettings.Testing.json:10, tests/Clean.Architecture.FunctionalTests/CustomWebApplicationFactory.cs:185, sample/src/NimblePros.SampleToDo.Web/appsettings.json:4 | ConnectionStrings:SqliteConnection | src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:24, sample/src/NimblePros.SampleToDo.Infrastructure/InfrastructureServiceExtensions.cs:45, sample/src/NimblePros.SampleToDo.Web/Program.cs:46 |  |
| MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:10, MinimalClean/src/MinimalClean.Architecture.Web/appsettings.json:3 | ConnectionStrings:AppDb | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/InfrastructureServiceExtensions.cs:16, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContextFactory.cs:26 | the design-time factory reads the environment form ConnectionStrings__AppDb |
|  | USE_SQL_SERVER | src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:20 |  |
| src/Clean.Architecture.Web/appsettings.json:14, src/Clean.Architecture.Web/appsettings.Development.json:10, src/Clean.Architecture.Web/appsettings.Testing.json:13 | Database:ApplyMigrationsOnStartup | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs:47 |  |
| MinimalClean/src/MinimalClean.Architecture.Web/appsettings.Development.json:3, MinimalClean/src/MinimalClean.Architecture.Web/Configurations/DatabaseOptions.cs:12 | DatabaseOptions:RecreateOnStartup | MinimalClean/src/MinimalClean.Architecture.Web/Configurations/OptionConfigs.cs:14, MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs:56 |  |
| src/Clean.Architecture.Web/appsettings.json:45, MinimalClean/src/MinimalClean.Architecture.Web/appsettings.json:25 | Mailserver | src/Clean.Architecture.Web/Configurations/OptionConfigs.cs:13, MinimalClean/src/MinimalClean.Architecture.Web/Configurations/OptionConfigs.cs:13, sample/src/NimblePros.SampleToDo.Web/Configurations/OptionConfigs.cs:12, src/Clean.Architecture.Infrastructure/Email/MimeKitEmailSender.cs:16, sample/src/NimblePros.SampleToDo.Infrastructure/Email/MimeKitEmailSender.cs:21 | the files write Server, the class binds Hostname: only Port matches |
| sample/src/NimblePros.SampleToDo.Web/appsettings.json:39 | Caching | sample/src/NimblePros.SampleToDo.Web/Configurations/OptionConfigs.cs:13, sample/src/NimblePros.SampleToDo.Web/CachingBehavior.cs:28 |  |
| src/Clean.Architecture.Web/appsettings.json:16, MinimalClean/src/MinimalClean.Architecture.Web/appsettings.json:5, sample/src/NimblePros.SampleToDo.Web/appsettings.json:6 | Serilog | src/Clean.Architecture.Web/Configurations/LoggerConfigs.cs:12, MinimalClean/src/MinimalClean.Architecture.Web/Configurations/LoggerConfigs.cs:12, sample/src/NimblePros.SampleToDo.Web/Configurations/LoggerConfig.cs:7 |  |
| src/Clean.Architecture.Web/Properties/launchSettings.json:16, MinimalClean/src/MinimalClean.Architecture.Web/Properties/launchSettings.json:8, sample/src/NimblePros.SampleToDo.Web/Properties/launchSettings.json:16, src/Clean.Architecture.AspireHost/Properties/launchSettings.json:10, MinimalClean/src/MinimalClean.Architecture.AspireHost/Properties/launchSettings.json:10, sample/src/NimblePros.SampleToDo.AspireHost/Properties/launchSettings.json:10, src/Clean.Architecture.AspireHost/AppHost.cs:31, MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:30, .vscode/launch.json:23, .github/workflows/repro-bug.yml:218 | ASPNETCORE_ENVIRONMENT | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs:11, MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs:15, sample/src/NimblePros.SampleToDo.Web/Program.cs:44, sample/src/NimblePros.SampleToDo.Infrastructure/InfrastructureServiceExtensions.cs:22, src/Clean.Architecture.ServiceDefaults/Extensions.cs:113, MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/Extensions.cs:113, sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs:113 | Development turns on migrations and seed, the API reference, /health and /alive; Testing is set by the functional tests |
|  | OTEL_EXPORTER_OTLP_ENDPOINT | src/Clean.Architecture.ServiceDefaults/Extensions.cs:83, MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/Extensions.cs:83, sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs:83 | set by Aspire for the projects it starts |
| src/Clean.Architecture.AspireHost/AppHost.cs:32, sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:25 | Papercut__Smtp__Url |  |  |
| sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:26 | Papercut__Ui__Url |  |  |
| .github/workflows/cross-platform-build-test.yml:88 | REQUIRE_SQL_SERVER_TESTS | tests/Clean.Architecture.FunctionalTests/SqlServerOnLinuxTests.cs:18 |  |
| .github/workflows/repro-bug.yml:217 | ASPNETCORE_URLS |  | read by ASP.NET Core itself |
| src/Clean.Architecture.AspireHost/Properties/launchSettings.json:11, MinimalClean/src/MinimalClean.Architecture.AspireHost/Properties/launchSettings.json:11, sample/src/NimblePros.SampleToDo.AspireHost/Properties/launchSettings.json:11 | DOTNET_ENVIRONMENT |  | read by Aspire and .NET hosting |
| src/Clean.Architecture.AspireHost/Properties/launchSettings.json:12, MinimalClean/src/MinimalClean.Architecture.AspireHost/Properties/launchSettings.json:12, sample/src/NimblePros.SampleToDo.AspireHost/Properties/launchSettings.json:12 | DOTNET_DASHBOARD_OTLP_ENDPOINT_URL |  | read by Aspire itself |
| src/Clean.Architecture.AspireHost/Properties/launchSettings.json:13, MinimalClean/src/MinimalClean.Architecture.AspireHost/Properties/launchSettings.json:13, sample/src/NimblePros.SampleToDo.AspireHost/Properties/launchSettings.json:13 | DOTNET_RESOURCE_SERVICE_ENDPOINT_URL |  | read by Aspire itself |
| docs/build.sh:20 | HUGO_BOOK_REF | docs/build.sh:29 |  |
|  | BASE_URL | docs/build.sh:36 |  |
|  | CF_PAGES_URL | docs/build.sh:38 | set by Cloudflare Pages |
|  | CF_PAGES_BRANCH | docs/build.sh:38 | set by Cloudflare Pages |
| docs/build.sh:34 | PRODUCTION_BRANCH | docs/build.sh:38 |  |
| .github/workflows/docs-build.yml:34 | HUGO_VERSION | .github/workflows/docs-build.yml:43 |  |
|  | NUGET_USER | .github/workflows/publish-templates.yml:135, .github/workflows/publish.yml:69 | a secret of the repository on GitHub |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | env | needs | note | in_daodan | shell | before | port | runner | framework | scope | covers | from_docs | also_in | launcher | interactive | configured_in | port_in | surface | targets | ports | starts_whole |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | Clean.Architecture |  |  | . | dotnet, restore, Clean.Architecture.slnx, --verbosity, normal | ci | dichiarato | .github/workflows/cross-platform-build-test.yml:55 | dotnet restore Clean.Architecture.slnx --verbosity normal | Restores the NuGet packages of the full template's solution. | `{"DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "true", "DOTNET_CLI_TELEMETRY_OPTOUT": "true"}` | `{"tools": [{"name": ".NET SDK 11.0.x", "at": ".github/workflows/cross-platform-build-test.yml:48"}], "env": [{"name": "DOTNET_SKIP_FIRST_TIME_EXPERIENCE", "at": ".github/workflows/cross-platform-build-test.yml:57"}, {"name": "DOTNET_CLI_TELEMETRY_OPTOUT", "at": ".github/workflows/cross-platform-build-test.yml:58"}]}` | codeql-analysis.yml:49 and publish.yml:40 restore the same solution with other words (./Clean.Architecture.slnx, no --verbosity). | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Clean.Architecture |  |  | . | dotnet, build, Clean.Architecture.slnx, --configuration, ${{ matrix.configuration }}, --no-restore, --verbosity, minimal | ci | dichiarato | .github/workflows/cross-platform-build-test.yml:63 | dotnet build Clean.Architecture.slnx --configuration ${{ matrix.configuration }} --no-restore --verbosity minimal | Builds the nine projects of the full template's solution, on Windows, Linux and macOS. |  | `{"tools": [{"name": ".NET SDK 11.0.x", "at": ".github/workflows/cross-platform-build-test.yml:48"}]}` | matrix.configuration is Release only (line 35). | not measured | yes | `[{"root": ".", "argv": ["dotnet", "restore", "Clean.Architecture.slnx", "--verbosity", "normal"], "declared_in": ".github/workflows/cross-platform-build-test.yml:55"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Clean.Architecture |  |  | . | dotnet, build, ./Clean.Architecture.slnx, --configuration, Release, --no-restore | ci | dichiarato | .github/workflows/codeql-analysis.yml:53 | dotnet build ./Clean.Architecture.slnx --configuration Release --no-restore | Builds the solution for the CodeQL analysis. |  |  | publish.yml:44 writes the same words with the solution in a variable (${{ env.SOLUTION_FILE }}). | not measured |  | `[{"root": ".", "argv": ["dotnet", "restore", "./Clean.Architecture.slnx"], "declared_in": ".github/workflows/codeql-analysis.yml:49"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Clean.Architecture |  |  | . | dotnet, build, ./Clean.Architecture.slnx, -c, Release | ci | dichiarato | .github/workflows/publish-templates.yml:46 | dotnet build ./Clean.Architecture.slnx -c Release | Builds the solution before the templates are packed. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Clean.Architecture |  |  | . | dotnet, build, ${workspaceFolder}/Clean.Architecture.slnx, /property:GenerateFullPaths=true, /consoleloggerparameters:NoSummary;ForceNoAlign | project | dichiarato | .vscode/tasks.json:5 | "label": "build" | The VS Code task «build»: builds the solution. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Clean.Architecture |  |  | . | dotnet, publish, ${workspaceFolder}/Clean.Architecture.slnx, /property:GenerateFullPaths=true, /consoleloggerparameters:NoSummary;ForceNoAlign | project | dichiarato | .vscode/tasks.json:17 | "label": "publish" | The VS Code task «publish»: publishes the projects of the solution. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | Clean.Architecture |  |  | . | dotnet, watch, run, --project, ${workspaceFolder}/Clean.Architecture.slnx | project | dichiarato | .vscode/tasks.json:29 | "label": "watch" | The VS Code task «watch»: a start that reloads at every change. |  |  | It passes the solution to --project, which wants a project: as written it does not start the Web project. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | Clean.Architecture |  |  | . | dotnet, test, ./Clean.Architecture.slnx, -c, Release, --no-build, --verbosity, normal | ci | dichiarato | .github/workflows/publish-templates.yml:49 | dotnet test ./Clean.Architecture.slnx -c Release --no-build --verbosity normal | Runs every test of the solution before the publication. |  |  | publish.yml:48 writes the same words with the solution in a variable. | not measured |  | `[{"root": ".", "argv": ["dotnet", "build", "./Clean.Architecture.slnx", "-c", "Release"], "declared_in": ".github/workflows/publish-templates.yml:46"}]` |  | dotnet test | xunit | integration | Clean.Architecture.UnitTests, Clean.Architecture.IntegrationTests, Clean.Architecture.FunctionalTests |  |  |  |  |  |  |  |  |  |  |
| tests | Clean.Architecture |  |  | . | dotnet, test, Clean.Architecture.slnx | project | dichiarato | docs/content/contributing.md:70 | dotnet test Clean.Architecture.slnx | Runs locally every test of the full template's solution. |  |  |  | not measured |  | `[{"root": ".", "argv": ["dotnet", "build", "Clean.Architecture.slnx"], "declared_in": "docs/content/contributing.md:69"}]` |  | dotnet test | xunit | integration | Clean.Architecture.UnitTests, Clean.Architecture.IntegrationTests, Clean.Architecture.FunctionalTests | yes | .github/copilot-instructions.md:61 |  |  |  |  |  |  |  |  |
| debug | Clean.Architecture |  |  | . |  | project | dichiarato | .vscode/launch.json:30 | .NET Core Attach | Attaches the VS Code debugger to a running .NET process, picked by hand. |  |  |  | not measured |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "name": ".NET Core Attach", "type": "coreclr", "request": "attach"}` | yes |  |  |  |  |  |  |
| tests | Clean.Architecture.UnitTests |  |  | . | dotnet, test, tests/Clean.Architecture.UnitTests/Clean.Architecture.UnitTests.csproj, --configuration, ${{ matrix.configuration }}, --no-build, --verbosity, normal, --logger, "trx", --collect:"XPlat Code Coverage" | ci | dichiarato | .github/workflows/cross-platform-build-test.yml:68 | dotnet test tests/Clean.Architecture.UnitTests/Clean.Architecture.UnitTests.csproj | Runs the unit tests of the domain and of the use cases, with TRX results and coverage. |  | `{"tools": [{"name": ".NET SDK 11.0.x", "at": ".github/workflows/cross-platform-build-test.yml:48"}]}` |  | not measured | yes | `[{"root": ".", "argv": ["dotnet", "restore", "Clean.Architecture.slnx", "--verbosity", "normal"], "declared_in": ".github/workflows/cross-platform-build-test.yml:55"}, {"root": ".", "argv": ["dotnet", "build", "Clean.Architecture.slnx", "--configuration", "${{ matrix.configuration }}", "--no-restore", "--verbosity", "minimal"], "declared_in": ".github/workflows/cross-platform-build-test.yml:63"}]` |  | dotnet test | xunit | unit | Clean.Architecture.Core, Clean.Architecture.UseCases |  |  |  |  |  |  |  |  |  |  |
| tests | Clean.Architecture.IntegrationTests |  |  | . | dotnet, test, tests/Clean.Architecture.IntegrationTests/Clean.Architecture.IntegrationTests.csproj, --configuration, ${{ matrix.configuration }}, --no-build, --verbosity, normal, --logger, "trx", --collect:"XPlat Code Coverage" | ci | dichiarato | .github/workflows/cross-platform-build-test.yml:75 | dotnet test tests/Clean.Architecture.IntegrationTests/Clean.Architecture.IntegrationTests.csproj | Runs the tests of the EF Core repositories, on the InMemory provider and on SQLite. |  | `{"tools": [{"name": ".NET SDK 11.0.x", "at": ".github/workflows/cross-platform-build-test.yml:48"}]}` |  | not measured | yes | `[{"root": ".", "argv": ["dotnet", "restore", "Clean.Architecture.slnx", "--verbosity", "normal"], "declared_in": ".github/workflows/cross-platform-build-test.yml:55"}, {"root": ".", "argv": ["dotnet", "build", "Clean.Architecture.slnx", "--configuration", "${{ matrix.configuration }}", "--no-restore", "--verbosity", "minimal"], "declared_in": ".github/workflows/cross-platform-build-test.yml:63"}]` |  | dotnet test | xunit | integration | Clean.Architecture.Infrastructure |  |  |  |  |  |  |  |  |  |  |
| tests | Clean.Architecture.FunctionalTests |  |  | . | dotnet, test, tests/Clean.Architecture.FunctionalTests/Clean.Architecture.FunctionalTests.csproj, --configuration, ${{ matrix.configuration }}, --no-build, --verbosity, normal, --logger, "trx", --filter, "FullyQualifiedName!~DockerAvailabilityTests&FullyQualifiedName!~SqlServerOnLinuxTests", --collect:"XPlat Code Coverage" | ci | dichiarato | .github/workflows/cross-platform-build-test.yml:82 | --filter "FullyQualifiedName!~DockerAvailabilityTests&FullyQualifiedName!~SqlServerOnLinuxTests" | Runs the functional tests: the API hosted in memory and called over HTTP, on SQL Server in a container or on SQLite. |  | `{"tools": [{"name": ".NET SDK 11.0.x", "at": ".github/workflows/cross-platform-build-test.yml:48"}, {"name": "Docker with Linux containers, optional: without it the tests use a temporary SQLite file", "at": "tests/Clean.Architecture.FunctionalTests/CustomWebApplicationFactory.cs:75"}]}` |  | not measured | yes | `[{"root": ".", "argv": ["dotnet", "restore", "Clean.Architecture.slnx", "--verbosity", "normal"], "declared_in": ".github/workflows/cross-platform-build-test.yml:55"}, {"root": ".", "argv": ["dotnet", "build", "Clean.Architecture.slnx", "--configuration", "${{ matrix.configuration }}", "--no-restore", "--verbosity", "minimal"], "declared_in": ".github/workflows/cross-platform-build-test.yml:63"}]` |  | dotnet test | xunit | integration | Clean.Architecture.Web |  |  |  |  |  |  |  |  |  |  |
| tests | Clean.Architecture.FunctionalTests |  |  | . | dotnet, test, tests/Clean.Architecture.FunctionalTests/Clean.Architecture.FunctionalTests.csproj, --configuration, ${{ matrix.configuration }}, --no-build, --verbosity, normal, --logger, "trx", --filter, "FullyQualifiedName~SqlServerOnLinuxTests" | ci | dichiarato | .github/workflows/cross-platform-build-test.yml:89 | --filter "FullyQualifiedName~SqlServerOnLinuxTests" | Runs only the tests that want a real SQL Server: the migrations and one endpoint on the container; in CI it runs on Ubuntu. | `{"REQUIRE_SQL_SERVER_TESTS": "true"}` | `{"env": [{"name": "REQUIRE_SQL_SERVER_TESTS", "at": ".github/workflows/cross-platform-build-test.yml:88"}], "services": [{"name": "Microsoft SQL Server in a Testcontainers container (mcr.microsoft.com/mssql/server:2025-latest)", "at": "tests/Clean.Architecture.FunctionalTests/SqlServerOnLinuxTests.cs:34"}], "tools": [{"name": "Docker with Linux containers", "at": "tests/Clean.Architecture.FunctionalTests/DockerEnvironment.cs:18"}]}` |  | not measured | yes | `[{"root": ".", "argv": ["dotnet", "restore", "Clean.Architecture.slnx", "--verbosity", "normal"], "declared_in": ".github/workflows/cross-platform-build-test.yml:55"}, {"root": ".", "argv": ["dotnet", "build", "Clean.Architecture.slnx", "--configuration", "${{ matrix.configuration }}", "--no-restore", "--verbosity", "minimal"], "declared_in": ".github/workflows/cross-platform-build-test.yml:63"}]` |  | dotnet test | xunit | integration | Clean.Architecture.Web, Clean.Architecture.Infrastructure |  |  |  |  |  |  |  |  |  |  |
| starts | Clean.Architecture.Web | Full template API reference |  | . | dotnet, run, --project, src/Clean.Architecture.Web | project | dichiarato | README.template.md:13 | dotnet run --project src/Clean.Architecture.Web | Starts the API of the full template alone, without Aspire, on https://localhost:57679 with the API reference on /scalar. |  | `{"services": [{"name": "a database: SQL Server LocalDB on Windows, none elsewhere (a SQLite file)", "at": "src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:23"}, {"name": "an SMTP server on localhost:25, only for the e-mails of rename and deletion", "at": "src/Clean.Architecture.Infrastructure/Email/MimeKitEmailSender.cs:16"}], "commands": [{"name": "dotnet dev-certs https --trust", "at": "docs/content/running.md:104"}], "tools": [{"name": ".NET SDK 11.0.100", "at": "global.json:3"}]}` | The https profile sets ASPNETCORE_ENVIRONMENT to Development: migrations, sample data and the API reference exist only then. | not measured |  |  | 57679 |  |  |  |  | yes |  |  |  | src/Clean.Architecture.Web/Properties/launchSettings.json:18 | src/Clean.Architecture.Web/Properties/launchSettings.json:18 | web |  |  |  |
| starts | Clean.Architecture.Web |  |  | . | dotnet, run, --project, src/Clean.Architecture.Web/Clean.Architecture.Web.csproj, --configuration, Release, --no-build, --no-launch-profile | ci | dichiarato | .github/workflows/repro-bug.yml:44 | dotnet run --project src/Clean.Architecture.Web/Clean.Architecture.Web.csproj --configuration Release --no-build --no-launch-profile | Starts the API on http://127.0.0.1:5010 in the workflow that reproduces bugs: on Linux, so on SQLite. | `{"ASPNETCORE_URLS": "${APP_URL}", "ASPNETCORE_ENVIRONMENT": "Development"}` | `{"env": [{"name": "ASPNETCORE_URLS", "at": ".github/workflows/repro-bug.yml:217"}, {"name": "ASPNETCORE_ENVIRONMENT", "at": ".github/workflows/repro-bug.yml:218"}, {"name": "APP_URL", "at": ".github/workflows/repro-bug.yml:42"}]}` | The workflow launches it in the background with setsid (line 221) and waits for /health with wait-on. | not measured |  | `[{"root": ".", "argv": ["dotnet", "restore", "\"${SOLUTION_FILE}\""], "declared_in": ".github/workflows/repro-bug.yml:195"}, {"root": ".", "argv": ["dotnet", "build", "\"${SOLUTION_FILE}\"", "--configuration", "\"${DOTNET_CONFIGURATION}\"", "--no-restore"], "declared_in": ".github/workflows/repro-bug.yml:207"}]` | 5010 |  |  |  |  |  |  |  |  |  | .github/workflows/repro-bug.yml:42 | web |  |  |  |
| tests | Clean.Architecture.Web |  |  | . | npx, playwright, test, --reporter=list | ci | dichiarato | .github/workflows/repro-bug.yml:279 | npx playwright test --reporter=list | Opens the address of the API with Playwright and records video and trace: it asserts nothing. |  | `{"env": [{"name": "APP_URL", "at": ".github/workflows/repro-bug.yml:263"}], "tools": [{"name": "Node.js 22", "at": ".github/workflows/repro-bug.yml:164"}]}` | The file tests/repro.spec.js is written by the workflow (line 253) and is not in the repository; it opens the root, where the API has no page. | not measured |  | `[{"root": ".", "argv": ["npm", "install", "--no-fund", "--no-audit", "@playwright/test", "wait-on"], "declared_in": ".github/workflows/repro-bug.yml:183"}, {"root": ".", "argv": ["dotnet", "run", "--project", "src/Clean.Architecture.Web/Clean.Architecture.Web.csproj", "--configuration", "Release", "--no-build", "--no-launch-profile"], "declared_in": ".github/workflows/repro-bug.yml:44"}]` | 5010 | playwright |  | ui |  |  |  |  |  |  | .github/workflows/repro-bug.yml:42 | web |  |  |  |
| debug | Clean.Architecture.Web | Full template API reference |  | src/Clean.Architecture.Web |  | project | dichiarato | .vscode/launch.json:8 | .NET Core Launch (web) | Builds the solution and starts the API under the VS Code debugger, opening the browser at the address the API announces. | `{"ASPNETCORE_ENVIRONMENT": "Development"}` | `{"commands": [{"name": "the VS Code task build", "at": ".vscode/tasks.json:5"}], "env": [{"name": "ASPNETCORE_ENVIRONMENT", "at": ".vscode/launch.json:23"}]}` |  | not measured |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "name": ".NET Core Launch (web)", "type": "coreclr", "request": "launch", "preLaunchTask": "build", "program": "${workspaceFolder}/src/Clean.Architecture.Web/bin/Debug/net11.0/Clean.Architecture.Web.dll", "cwd": "${workspaceFolder}/src/Clean.Architecture.Web"}` |  |  |  | web |  |  |  |
| prepares | Clean.Architecture.Web |  |  | . | dotnet, dev-certs, https, --trust | project | dichiarato | docs/content/running.md:104 | dotnet dev-certs https --trust | Installs and trusts the HTTPS development certificate that the https profiles want. |  |  |  | not measured |  |  |  |  |  |  |  | yes |  |  | yes |  |  |  | Clean.Architecture.Web, MinimalClean.Architecture.Web, NimblePros.SampleToDo.Web |  |  |
| prepares | Clean.Architecture.Infrastructure |  |  | . | dotnet, ef, database, update, -c, AppDbContext, -p, src/Clean.Architecture.Infrastructure/Clean.Architecture.Infrastructure.csproj, -s, src/Clean.Architecture.Web/Clean.Architecture.Web.csproj | project | dichiarato | README.template.md:17 | dotnet ef database update -c AppDbContext | Applies the EF Core migrations to the database of the full template. |  | `{"tools": [{"name": "dotnet-ef (dotnet tool install --global dotnet-ef)", "at": "docs/content/data-and-migrations.md:13"}]}` | In Development the API applies them by itself at start (MiddlewareConfig.cs:51). | not measured |  |  |  |  |  |  |  | yes |  |  |  |  |  |  | Clean.Architecture.Web |  |  |
| starts | Clean.Architecture.AspireHost | Full template API reference |  | . | dotnet, run, --project, src/Your.ProjectName.AspireHost | project | dichiarato | docs/content/running.md:13 | dotnet run --project src/Your.ProjectName.AspireHost | Starts the whole full template with Aspire: SQL Server container, Papercut container and Web project, with the dashboard. |  | `{"tools": [{"name": "Docker or another container engine", "at": "docs/content/running.md:8"}, {"name": ".NET SDK 11.0.100", "at": "global.json:3"}], "commands": [{"name": "dotnet dev-certs https --trust", "at": "docs/content/running.md:104"}]}` | Your.ProjectName is the name given to `dotnet new`: in this repository it is Clean.Architecture. It is the start of the whole variant. | not measured |  |  | 57679 |  |  |  |  | yes |  |  |  | src/Clean.Architecture.AspireHost/Properties/launchSettings.json:8 | src/Clean.Architecture.Web/Properties/launchSettings.json:18 | web |  | `[{"service": "Aspire dashboard", "port": 17143, "port_in": "src/Clean.Architecture.AspireHost/Properties/launchSettings.json:8"}, {"service": "web", "port": 57679, "port_in": "src/Clean.Architecture.Web/Properties/launchSettings.json:18"}, {"service": "papercut smtp", "port": 25, "port_in": "src/Clean.Architecture.AspireHost/AppHost.cs:17"}, {"service": "papercut ui", "port": 37408, "port_in": "src/Clean.Architecture.AspireHost/AppHost.cs:24"}]` | Clean.Architecture |
| starts | Clean.Architecture.AspireHost | Full template API reference |  | . | aspire, run | project | dichiarato | docs/content/running.md:16 | `aspire run` from the solution folder works too | Starts the whole full template with the Aspire CLI, which finds the AppHost from aspire.config.json. |  | `{"tools": [{"name": "Aspire CLI", "at": "docs/content/running.md:16"}, {"name": "Docker or another container engine", "at": "docs/content/running.md:8"}]}` |  | not measured |  |  | 57679 |  |  |  |  | yes |  |  |  | aspire.config.json:3 | src/Clean.Architecture.Web/Properties/launchSettings.json:18 | web |  | `[{"service": "Aspire dashboard", "port": 17143, "port_in": "src/Clean.Architecture.AspireHost/Properties/launchSettings.json:8"}, {"service": "web", "port": 57679, "port_in": "src/Clean.Architecture.Web/Properties/launchSettings.json:18"}, {"service": "papercut smtp", "port": 25, "port_in": "src/Clean.Architecture.AspireHost/AppHost.cs:17"}, {"service": "papercut ui", "port": 37408, "port_in": "src/Clean.Architecture.AspireHost/AppHost.cs:24"}]` | Clean.Architecture |
| prepares | MinimalClean.Architecture |  |  | . | dotnet, restore, MinimalClean/MinimalClean.Architecture.slnx, --verbosity, normal | ci | dichiarato | .github/workflows/cross-platform-build-test-minimal.yml:41 | dotnet restore MinimalClean/MinimalClean.Architecture.slnx --verbosity normal | Restores the NuGet packages of the minimal template's solution. | `{"DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "true", "DOTNET_CLI_TELEMETRY_OPTOUT": "true"}` | `{"tools": [{"name": ".NET SDK 11.0.x", "at": ".github/workflows/cross-platform-build-test-minimal.yml:35"}], "env": [{"name": "DOTNET_SKIP_FIRST_TIME_EXPERIENCE", "at": ".github/workflows/cross-platform-build-test-minimal.yml:43"}, {"name": "DOTNET_CLI_TELEMETRY_OPTOUT", "at": ".github/workflows/cross-platform-build-test-minimal.yml:44"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | MinimalClean.Architecture |  |  | . | dotnet, build, MinimalClean/MinimalClean.Architecture.slnx, --configuration, Release, --no-restore, --verbosity, minimal | ci | dichiarato | .github/workflows/cross-platform-build-test-minimal.yml:47 | dotnet build MinimalClean/MinimalClean.Architecture.slnx --configuration Release --no-restore --verbosity minimal | Builds the three projects of the minimal template, on Windows, Linux and macOS. |  |  |  | not measured |  | `[{"root": ".", "argv": ["dotnet", "restore", "MinimalClean/MinimalClean.Architecture.slnx", "--verbosity", "normal"], "declared_in": ".github/workflows/cross-platform-build-test-minimal.yml:41"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | MinimalClean.Architecture |  |  | . | dotnet, build, ./MinimalClean/MinimalClean.Architecture.slnx, -c, Release | ci | dichiarato | .github/workflows/publish-templates.yml:52 | dotnet build ./MinimalClean/MinimalClean.Architecture.slnx -c Release | Builds the minimal template before the templates are packed. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | MinimalClean.Architecture |  |  | . | dotnet, build, MinimalClean/MinimalClean.Architecture.slnx | project | dichiarato | docs/content/contributing.md:73 | dotnet build MinimalClean/MinimalClean.Architecture.slnx | Builds the minimal template solution locally. |  |  |  | not measured |  |  |  |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |
| starts | MinimalClean.Architecture.Web | Minimal template API reference |  | MinimalClean | dotnet, run, --project, src/MinimalClean.Architecture.Web | project | dichiarato | MinimalClean/README.template.md:16 | dotnet run --project src/MinimalClean.Architecture.Web | Starts the API of the minimal template alone on https://localhost:57379, with the API reference on /scalar. |  | `{"services": [{"name": "Microsoft SQL Server reachable with the AppDb connection string (LocalDB by default)", "at": "MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/InfrastructureServiceExtensions.cs:16"}], "commands": [{"name": "dotnet dev-certs https --trust", "at": "docs/content/running.md:104"}], "tools": [{"name": ".NET SDK 11.0.100", "at": "MinimalClean/global.json:3"}]}` | In Development it drops and recreates the database at every start (appsettings.Development.json:3). | not measured |  |  | 57379 |  |  |  |  | yes |  |  |  | MinimalClean/src/MinimalClean.Architecture.Web/Properties/launchSettings.json:10 | MinimalClean/src/MinimalClean.Architecture.Web/Properties/launchSettings.json:10 | web |  |  |  |
| starts | MinimalClean.Architecture.AspireHost | Minimal template API reference |  | MinimalClean | dotnet, run, --project, src/MinimalClean.Architecture.AspireHost | project | dichiarato | MinimalClean/README.template.md:19 | dotnet run --project src/MinimalClean.Architecture.AspireHost | Starts the whole minimal template with Aspire: SQL Server container, Papercut container and Web project, with the dashboard. |  | `{"tools": [{"name": "Docker or another container engine", "at": "docs/content/running.md:8"}, {"name": ".NET SDK 11.0.100", "at": "MinimalClean/global.json:3"}]}` | It is the start of the whole variant. | not measured |  |  | 57379 |  |  |  |  | yes | MinimalClean/README.template.md:29 |  |  | MinimalClean/src/MinimalClean.Architecture.AspireHost/Properties/launchSettings.json:8 | MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:34 | web |  | `[{"service": "Aspire dashboard", "port": 17143, "port_in": "MinimalClean/src/MinimalClean.Architecture.AspireHost/Properties/launchSettings.json:8"}, {"service": "web", "port": 57379, "port_in": "MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:34"}, {"service": "papercut smtp", "port": 25, "port_in": "MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:17"}, {"service": "papercut ui", "port": 37408, "port_in": "MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:24"}]` | MinimalClean.Architecture |
| prepares | MinimalClean.Architecture.Web |  |  | MinimalClean | dotnet, ef, database, update, -c, AppDbContext, -p, src/MinimalClean.Architecture.Web, -s, src/MinimalClean.Architecture.Web | project | dichiarato | MinimalClean/README.template.md:39 | dotnet ef database update -c AppDbContext -p src/MinimalClean.Architecture.Web -s src/MinimalClean.Architecture.Web | Applies the EF Core migrations to the database of the minimal template, through the connection of the design-time factory. |  | `{"env": [{"name": "ConnectionStrings__AppDb", "at": "MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContextFactory.cs:26"}], "tools": [{"name": "dotnet-ef (dotnet tool install --global dotnet-ef)", "at": "docs/content/data-and-migrations.md:13"}], "services": [{"name": "Microsoft SQL Server", "at": "MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContextFactory.cs:29"}]}` | The API applies them by itself at every start anyway (MiddlewareConfig.cs:65). | not measured |  |  |  |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |
| prepares | NimblePros.SampleToDo |  |  | . | dotnet, restore, sample/NimblePros.SampleToDo.slnx | ci | dichiarato | .github/workflows/cross-platform-build-test.yml:131 | dotnet restore sample/NimblePros.SampleToDo.slnx | Restores the NuGet packages of the sample's solution. | `{"DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "true", "DOTNET_CLI_TELEMETRY_OPTOUT": "true"}` | `{"tools": [{"name": ".NET SDK 11.0.x", "at": ".github/workflows/cross-platform-build-test.yml:125"}], "env": [{"name": "DOTNET_SKIP_FIRST_TIME_EXPERIENCE", "at": ".github/workflows/cross-platform-build-test.yml:133"}, {"name": "DOTNET_CLI_TELEMETRY_OPTOUT", "at": ".github/workflows/cross-platform-build-test.yml:134"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | NimblePros.SampleToDo |  |  | . | dotnet, build, sample/NimblePros.SampleToDo.slnx, --configuration, Release, --no-restore, --verbosity, minimal | ci | dichiarato | .github/workflows/cross-platform-build-test.yml:137 | dotnet build sample/NimblePros.SampleToDo.slnx --configuration Release --no-restore --verbosity minimal | Builds the nine projects of the sample, on Ubuntu. |  |  |  | not measured |  | `[{"root": ".", "argv": ["dotnet", "restore", "sample/NimblePros.SampleToDo.slnx"], "declared_in": ".github/workflows/cross-platform-build-test.yml:131"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | NimblePros.SampleToDo |  |  | . | dotnet, build, sample/NimblePros.SampleToDo.slnx | project | dichiarato | docs/content/contributing.md:76 | dotnet build sample/NimblePros.SampleToDo.slnx | Builds the sample solution locally. |  |  |  | not measured |  |  |  |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |
| tests | NimblePros.SampleToDo |  |  | . | dotnet, test, sample/NimblePros.SampleToDo.slnx | project | dichiarato | docs/content/contributing.md:77 | dotnet test sample/NimblePros.SampleToDo.slnx | Runs locally every test of the sample. |  | `{"tools": [{"name": "Docker with Linux containers, for the SMTP container of one functional test", "at": "sample/tests/NimblePros.SampleToDo.FunctionalTests/Fixtures/SmtpServerFixture.cs:15"}]}` |  | not measured |  | `[{"root": ".", "argv": ["dotnet", "build", "sample/NimblePros.SampleToDo.slnx"], "declared_in": "docs/content/contributing.md:76"}]` |  | dotnet test | xunit | integration | NimblePros.SampleToDo.UnitTests, NimblePros.SampleToDo.IntegrationTests, NimblePros.SampleToDo.FunctionalTests | yes |  |  |  |  |  |  |  |  |  |
| tests | NimblePros.SampleToDo.UnitTests |  |  | . | dotnet, test, sample/tests/NimblePros.SampleToDo.UnitTests/NimblePros.SampleToDo.UnitTests.csproj, --configuration, Release, --no-build, --logger, "trx" | ci | dichiarato | .github/workflows/cross-platform-build-test.yml:140 | dotnet test sample/tests/NimblePros.SampleToDo.UnitTests/NimblePros.SampleToDo.UnitTests.csproj | Runs the unit tests of the sample's domain and use cases. |  |  |  | not measured | yes | `[{"root": ".", "argv": ["dotnet", "restore", "sample/NimblePros.SampleToDo.slnx"], "declared_in": ".github/workflows/cross-platform-build-test.yml:131"}, {"root": ".", "argv": ["dotnet", "build", "sample/NimblePros.SampleToDo.slnx", "--configuration", "Release", "--no-restore", "--verbosity", "minimal"], "declared_in": ".github/workflows/cross-platform-build-test.yml:137"}]` |  | dotnet test | xunit | unit | NimblePros.SampleToDo.Core, NimblePros.SampleToDo.UseCases |  |  |  |  |  |  |  |  |  |  |
| tests | NimblePros.SampleToDo.IntegrationTests |  |  | . | dotnet, test, sample/tests/NimblePros.SampleToDo.IntegrationTests/NimblePros.SampleToDo.IntegrationTests.csproj, --configuration, Release, --no-build, --logger, "trx" | ci | dichiarato | .github/workflows/cross-platform-build-test.yml:143 | dotnet test sample/tests/NimblePros.SampleToDo.IntegrationTests/NimblePros.SampleToDo.IntegrationTests.csproj | Runs the tests of the sample's repositories and queries. |  |  |  | not measured | yes | `[{"root": ".", "argv": ["dotnet", "restore", "sample/NimblePros.SampleToDo.slnx"], "declared_in": ".github/workflows/cross-platform-build-test.yml:131"}, {"root": ".", "argv": ["dotnet", "build", "sample/NimblePros.SampleToDo.slnx", "--configuration", "Release", "--no-restore", "--verbosity", "minimal"], "declared_in": ".github/workflows/cross-platform-build-test.yml:137"}]` |  | dotnet test | xunit | integration | NimblePros.SampleToDo.Infrastructure |  |  |  |  |  |  |  |  |  |  |
| tests | NimblePros.SampleToDo.FunctionalTests |  |  | . | dotnet, test, sample/tests/NimblePros.SampleToDo.FunctionalTests/NimblePros.SampleToDo.FunctionalTests.csproj, --configuration, Release, --no-build, --logger, "trx" | ci | dichiarato | .github/workflows/cross-platform-build-test.yml:146 | dotnet test sample/tests/NimblePros.SampleToDo.FunctionalTests/NimblePros.SampleToDo.FunctionalTests.csproj | Runs the sample's functional tests: the API hosted in memory on an InMemory database and called over HTTP. |  | `{"services": [{"name": "Papercut SMTP in a Testcontainers container, on host port 25", "at": "sample/tests/NimblePros.SampleToDo.FunctionalTests/Fixtures/SmtpServerFixture.cs:15"}], "tools": [{"name": "Docker with Linux containers", "at": ".github/workflows/cross-platform-build-test.yml:114"}]}` |  | not measured | yes | `[{"root": ".", "argv": ["dotnet", "restore", "sample/NimblePros.SampleToDo.slnx"], "declared_in": ".github/workflows/cross-platform-build-test.yml:131"}, {"root": ".", "argv": ["dotnet", "build", "sample/NimblePros.SampleToDo.slnx", "--configuration", "Release", "--no-restore", "--verbosity", "minimal"], "declared_in": ".github/workflows/cross-platform-build-test.yml:137"}]` |  | dotnet test | xunit | integration | NimblePros.SampleToDo.Web |  |  |  |  |  |  |  |  |  |  |
| builds | docs | Documentation site |  | . | bash, docs/build.sh | ci | dichiarato | .github/workflows/docs-build.yml:48 | run: bash docs/build.sh | Builds the documentation site into docs/public. |  | `{"tools": [{"name": "Hugo 0.169.0", "at": ".github/workflows/docs-build.yml:41"}, {"name": "git and the network, to fetch the hugo-book theme", "at": "docs/build.sh:27"}], "env": [{"name": "HUGO_VERSION", "at": ".github/workflows/docs-build.yml:43"}]}` | Cloudflare Pages runs the same script. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | docs | Documentation site |  | . | bash, docs/build.sh | project | dichiarato | CONTRIBUTING.md:75 | bash docs/build.sh | Fetches the hugo-book theme and builds the documentation site locally into docs/public. |  | `{"tools": [{"name": "Hugo 0.158.0 or newer (0.169.0 in CI)", "at": "docs/README.md:18"}, {"name": "git and bash", "at": "docs/README.md:19"}]}` |  | not measured |  |  |  |  |  |  |  | yes | docs/README.md:27 |  |  |  |  |  |  |  |  |
| prepares | docs |  | docs/build.sh | docs | git, -C, "$THEME_DIR", fetch, -q, --depth, 1, origin, "$HUGO_BOOK_REF" | project | dichiarato | docs/build.sh:29 | fetch -q --depth 1 origin "$HUGO_BOOK_REF" | Fetches the hugo-book theme at the pinned commit, into docs/themes/hugo-book. |  | `{"env": [{"name": "HUGO_BOOK_REF", "at": "docs/build.sh:20"}]}` |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | docs |  | docs/build.sh | docs | hugo, "${HUGO_ARGS[@]}", "$@" | project | dichiarato | docs/build.sh:43 | hugo "${HUGO_ARGS[@]}" "$@" | The Hugo build inside build.sh: --minify --gc, with the base address chosen from the variables. |  | `{"env": [{"name": "BASE_URL", "at": "docs/build.sh:36"}, {"name": "CF_PAGES_URL", "at": "docs/build.sh:38"}, {"name": "CF_PAGES_BRANCH", "at": "docs/build.sh:38"}, {"name": "PRODUCTION_BRANCH", "at": "docs/build.sh:34"}]}` |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | docs | Documentation site |  | docs | hugo, server | project | dichiarato | docs/README.md:28 | hugo server | Serves the documentation site locally on http://localhost:1313/, reloading at every change. |  | `{"commands": [{"name": "./build.sh, which fetches the theme", "at": "docs/README.md:27"}]}` |  | not measured |  |  | 1313 |  |  |  |  | yes | docs/README.md:40, CONTRIBUTING.md:82 |  |  | docs/hugo.toml | docs/README.md:31 | web |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | port | port_in | surface | needs | in_daodan | ports | starts_whole | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | NimblePros.SampleToDo.Web | ToDo sample API reference | . | dotnet, run, --project, sample/src/NimblePros.SampleToDo.Web | proposal | proposto | Starts the sample's API alone on https://localhost:57678, on a SQLite file, with Swagger UI on /swagger. | No file gives the command for the sample: it is the same `dotnet run --project` that the template's README gives for its Web project, on the sample's Web project (Sdk Microsoft.NET.Sdk.Web, https profile on 57678). | sample/src/NimblePros.SampleToDo.Web/NimblePros.SampleToDo.Web.csproj:1, sample/src/NimblePros.SampleToDo.Web/Program.cs:101, sample/src/NimblePros.SampleToDo.Web/Properties/launchSettings.json:18, README.template.md:13 | 57678 | sample/src/NimblePros.SampleToDo.Web/Properties/launchSettings.json:18 | web | `{"services": [{"name": "an SMTP server on localhost:25, only for the e-mail of a completed item", "at": "sample/src/NimblePros.SampleToDo.Infrastructure/Email/MimeKitEmailSender.cs:21"}], "commands": [{"name": "dotnet dev-certs https --trust", "at": "docs/content/running.md:104"}]}` | not measured |  |  |  |
| starts | NimblePros.SampleToDo.AspireHost | ToDo sample API reference | . | dotnet, run, --project, sample/src/NimblePros.SampleToDo.AspireHost | proposal | proposto | Starts the whole sample with Aspire: Papercut container and Web project, with the dashboard. | No file gives the command for the sample: it is the same `dotnet run --project` that the documentation gives for the AppHost of the templates, on the sample's AppHost. | sample/src/NimblePros.SampleToDo.AspireHost/NimblePros.SampleToDo.AspireHost.csproj:3, sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:3, sample/src/NimblePros.SampleToDo.AspireHost/Properties/launchSettings.json:8, docs/content/running.md:13 | 57678 | sample/src/NimblePros.SampleToDo.Web/Properties/launchSettings.json:18 | web | `{"tools": [{"name": "Docker or another container engine", "at": "docs/content/running.md:8"}]}` | not measured | `[{"service": "Aspire dashboard", "port": 17143, "port_in": "sample/src/NimblePros.SampleToDo.AspireHost/Properties/launchSettings.json:8"}, {"service": "web", "port": 57678, "port_in": "sample/src/NimblePros.SampleToDo.Web/Properties/launchSettings.json:18"}, {"service": "papercut smtp", "port": 25, "port_in": "sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:10"}, {"service": "papercut ui", "port": 37408, "port_in": "sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:17"}]` | NimblePros.SampleToDo | It is the start of the whole variant; the sample has no database container. |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ASPNETCORE_ENVIRONMENT | The ASP.NET Core environment: Development turns on what a local run needs; the functional tests set Testing from code. | no | Clean.Architecture.Web, MinimalClean.Architecture.Web, NimblePros.SampleToDo.Web, NimblePros.SampleToDo.Infrastructure, Clean.Architecture.ServiceDefaults, MinimalClean.Architecture.ServiceDefaults, NimblePros.SampleToDo.ServiceDefaults | starts, debug, tests | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs:11, MinimalClean/src/MinimalClean.Architecture.Web/Configurations/MiddlewareConfig.cs:15, sample/src/NimblePros.SampleToDo.Web/Program.cs:44, sample/src/NimblePros.SampleToDo.Infrastructure/InfrastructureServiceExtensions.cs:22, src/Clean.Architecture.ServiceDefaults/Extensions.cs:113, MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/Extensions.cs:113, sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs:113 | no | migrations and sample data at start, API reference, /health and /alive |  | `[{"where": "script", "at": "src/Clean.Architecture.Web/Properties/launchSettings.json:16", "how": "literal"}, {"where": "script", "at": "MinimalClean/src/MinimalClean.Architecture.Web/Properties/launchSettings.json:8", "how": "literal"}, {"where": "script", "at": "sample/src/NimblePros.SampleToDo.Web/Properties/launchSettings.json:16", "how": "literal"}, {"where": "script", "at": "src/Clean.Architecture.AspireHost/Properties/launchSettings.json:10", "how": "literal"}, {"where": "script", "at": "MinimalClean/src/MinimalClean.Architecture.AspireHost/Properties/launchSettings.json:10", "how": "literal"}, {"where": "script", "at": "sample/src/NimblePros.SampleToDo.AspireHost/Properties/launchSettings.json:10", "how": "literal"}, {"where": "script", "at": "src/Clean.Architecture.AspireHost/AppHost.cs:31", "how": "reference"}, {"where": "script", "at": "MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:30", "how": "reference"}, {"where": "script", "at": ".vscode/launch.json:23", "how": "literal"}, {"where": "ci", "at": ".github/workflows/repro-bug.yml:218", "how": "literal"}]` |
| ASPNETCORE_URLS | The address Kestrel listens on when the API starts with no launch profile; ASP.NET Core reads it. | no | Clean.Architecture.Web | starts | .github/workflows/repro-bug.yml:217 | no |  |  | `[{"where": "ci", "at": ".github/workflows/repro-bug.yml:217", "how": "reference"}]` |
| APP_URL | The address of the API in the bug reproduction workflow: it becomes ASPNETCORE_URLS and the page Playwright opens. | no | Clean.Architecture.Web | starts, tests | .github/workflows/repro-bug.yml:217, .github/workflows/repro-bug.yml:263 | yes |  | .github/workflows/repro-bug.yml:42 | `[{"where": "ci", "at": ".github/workflows/repro-bug.yml:42", "how": "literal"}]` |
| USE_SQL_SERVER | With the value true it makes the API and EF Core migration tools use SQL Server on Linux and macOS too, when Aspire gives no connection. | no | Clean.Architecture.Infrastructure | starts, prepares | src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:20 | no | SQL Server with DefaultConnection off Windows |  | `[{"where": "docs", "at": "docs/content/running.md:52", "how": "literal"}, {"where": "docs", "at": "docs/content/data-and-migrations.md:46", "how": "literal"}]` |
| ConnectionStrings__cleanarchitecture | SQL Server connection string injected by Aspire for the cleanarchitecture database resource. | yes | Clean.Architecture.Infrastructure | starts | src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:22, src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:35 | no |  |  | `[{"where": "script", "at": "src/Clean.Architecture.AspireHost/AppHost.cs:30", "how": "reference"}, {"where": "docs", "at": "docs/content/running.md:48", "how": "reference"}]` |
| ConnectionStrings__DefaultConnection | Replaces the DefaultConnection connection string (LocalDB by default) with that of another SQL Server. | yes | Clean.Architecture.Infrastructure | starts, prepares | src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:23, src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:36 | no |  | src/Clean.Architecture.Web/appsettings.json:7 | `[{"where": "docs", "at": "docs/content/running.md:52", "how": "reference"}]` |
| ConnectionStrings__SqliteConnection | SQLite connection string used as fallback in the full template and as the database of the ToDo sample. | no | Clean.Architecture.Infrastructure, NimblePros.SampleToDo.Infrastructure, NimblePros.SampleToDo.Web | starts | src/Clean.Architecture.Infrastructure/InfrastructureServiceExtensions.cs:24, sample/src/NimblePros.SampleToDo.Infrastructure/InfrastructureServiceExtensions.cs:45, sample/src/NimblePros.SampleToDo.Web/Program.cs:46 | no |  | src/Clean.Architecture.Web/appsettings.json:9, sample/src/NimblePros.SampleToDo.Web/appsettings.json:4 | `[{"where": "docs", "at": "docs/content/running.md:50", "how": "literal"}]` |
| Database__ApplyMigrationsOnStartup | When true, runs EF Core migrations (or EnsureCreated for SQLite) and seeds contributors at startup outside Development. | no | Clean.Architecture.Web | starts | src/Clean.Architecture.Web/Configurations/MiddlewareConfig.cs:47 | no | applying migrations and seeding outside Development | src/Clean.Architecture.Web/appsettings.json:14 | `[{"where": "docs", "at": "docs/content/running.md:58", "how": "literal"}]` |
| ConnectionStrings__AppDb | The connection string to the SQL Server of the minimal template: the EF Core design-time factory reads it and, as ConnectionStrings:AppDb, so does the API; under Aspire the AppHost gives it. | yes | MinimalClean.Architecture.Web | prepares, starts | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContextFactory.cs:26, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/InfrastructureServiceExtensions.cs:16 | no |  | MinimalClean/src/MinimalClean.Architecture.Web/appsettings.json:3, MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContextFactory.cs:27 | `[{"where": "script", "at": "MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:31", "how": "reference"}, {"where": "docs", "at": "docs/content/data-and-migrations.md:90", "how": "reference"}]` |
| REQUIRE_SQL_SERVER_TESTS | With the value true the tests that want the SQL Server container cannot be skipped. | no | Clean.Architecture.FunctionalTests | tests | tests/Clean.Architecture.FunctionalTests/SqlServerOnLinuxTests.cs:18 | no | the SQL Server tests fail instead of being skipped when Docker is missing |  | `[{"where": "ci", "at": ".github/workflows/cross-platform-build-test.yml:88", "how": "literal"}]` |
| OTEL_EXPORTER_OTLP_ENDPOINT | The OTLP address the telemetry is sent to: Aspire sets it for the projects it starts. | no | Clean.Architecture.ServiceDefaults, MinimalClean.Architecture.ServiceDefaults, NimblePros.SampleToDo.ServiceDefaults | starts | src/Clean.Architecture.ServiceDefaults/Extensions.cs:83, MinimalClean/src/MinimalClean.Architecture.ServiceDefaults/Extensions.cs:83, sample/src/NimblePros.SampleToDo.ServiceDefaults/Extensions.cs:83 | no | export of logs, metrics and traces |  |  |
| DOTNET_ENVIRONMENT | The environment of the Aspire AppHost, which passes it to the Web project as ASPNETCORE_ENVIRONMENT. | no | Clean.Architecture.AspireHost, MinimalClean.Architecture.AspireHost, NimblePros.SampleToDo.AspireHost | starts | src/Clean.Architecture.AspireHost/AppHost.cs:31, MinimalClean/src/MinimalClean.Architecture.AspireHost/AppHost.cs:30, sample/src/NimblePros.SampleToDo.AspireHost/Properties/launchSettings.json:11 | no |  |  | `[{"where": "script", "at": "src/Clean.Architecture.AspireHost/Properties/launchSettings.json:11", "how": "literal"}, {"where": "script", "at": "MinimalClean/src/MinimalClean.Architecture.AspireHost/Properties/launchSettings.json:11", "how": "literal"}, {"where": "script", "at": "sample/src/NimblePros.SampleToDo.AspireHost/Properties/launchSettings.json:11", "how": "literal"}]` |
| DOTNET_DASHBOARD_OTLP_ENDPOINT_URL | The OTLP address of the Aspire dashboard; Aspire reads it. | no | Clean.Architecture.AspireHost, MinimalClean.Architecture.AspireHost, NimblePros.SampleToDo.AspireHost | starts | src/Clean.Architecture.AspireHost/Properties/launchSettings.json:12, MinimalClean/src/MinimalClean.Architecture.AspireHost/Properties/launchSettings.json:12, sample/src/NimblePros.SampleToDo.AspireHost/Properties/launchSettings.json:12 | no |  |  | `[{"where": "script", "at": "src/Clean.Architecture.AspireHost/Properties/launchSettings.json:12", "how": "literal"}, {"where": "script", "at": "MinimalClean/src/MinimalClean.Architecture.AspireHost/Properties/launchSettings.json:12", "how": "literal"}, {"where": "script", "at": "sample/src/NimblePros.SampleToDo.AspireHost/Properties/launchSettings.json:12", "how": "literal"}]` |
| DOTNET_RESOURCE_SERVICE_ENDPOINT_URL | The address of the resource service of the Aspire dashboard; Aspire reads it. | no | Clean.Architecture.AspireHost, MinimalClean.Architecture.AspireHost, NimblePros.SampleToDo.AspireHost | starts | src/Clean.Architecture.AspireHost/Properties/launchSettings.json:13, MinimalClean/src/MinimalClean.Architecture.AspireHost/Properties/launchSettings.json:13, sample/src/NimblePros.SampleToDo.AspireHost/Properties/launchSettings.json:13 | no |  |  | `[{"where": "script", "at": "src/Clean.Architecture.AspireHost/Properties/launchSettings.json:13", "how": "literal"}, {"where": "script", "at": "MinimalClean/src/MinimalClean.Architecture.AspireHost/Properties/launchSettings.json:13", "how": "literal"}, {"where": "script", "at": "sample/src/NimblePros.SampleToDo.AspireHost/Properties/launchSettings.json:13", "how": "literal"}]` |
| DOTNET_SKIP_FIRST_TIME_EXPERIENCE | Skips the welcome message of the .NET CLI during the restore in CI. | no |  | prepares | .github/workflows/cross-platform-build-test.yml:57 | no |  |  | `[{"where": "ci", "at": ".github/workflows/cross-platform-build-test.yml:57", "how": "literal"}, {"where": "ci", "at": ".github/workflows/cross-platform-build-test-minimal.yml:43", "how": "literal"}, {"where": "ci", "at": ".github/workflows/cross-platform-build-test.yml:133", "how": "literal"}]` |
| DOTNET_CLI_TELEMETRY_OPTOUT | Turns off the telemetry of the .NET CLI in CI. | no |  | prepares | .github/workflows/cross-platform-build-test.yml:58 | no |  |  | `[{"where": "ci", "at": ".github/workflows/cross-platform-build-test.yml:58", "how": "literal"}, {"where": "ci", "at": ".github/workflows/cross-platform-build-test-minimal.yml:44", "how": "literal"}, {"where": "ci", "at": ".github/workflows/cross-platform-build-test.yml:134", "how": "literal"}]` |
| HUGO_VERSION | The Hugo version the workflow installs; the Cloudflare Pages project must keep the same. | no | docs | builds | .github/workflows/docs-build.yml:43 | no |  |  | `[{"where": "ci", "at": ".github/workflows/docs-build.yml:34", "how": "literal"}, {"where": "docs", "at": "docs/README.md:104", "how": "literal"}]` |
| HUGO_BOOK_REF | The commit or tag of the hugo-book theme to fetch. | no | docs | builds, prepares | docs/build.sh:20 | no |  | docs/build.sh:20 |  |
| BASE_URL | Overrides the base address of the documentation site. | no | docs | builds | docs/build.sh:36 | no |  | docs/hugo.toml:5 |  |
| CF_PAGES_URL | The preview address, given by Cloudflare Pages: it is the base address of the builds of branches other than main. | no | docs | builds | docs/build.sh:38 | no |  |  |  |
| CF_PAGES_BRANCH | The branch Cloudflare Pages is building. | no | docs | builds | docs/build.sh:38 | no |  |  |  |
| PRODUCTION_BRANCH | The branch Cloudflare Pages deploys to production, main by default. | no | docs | builds | docs/build.sh:34 | no |  | docs/build.sh:34 |  |
| NUGET_USER | The nuget.org user with which the workflow gets, through OIDC, the key to publish the packages. | yes |  | release | .github/workflows/publish-templates.yml:135, .github/workflows/publish.yml:69 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/publish-templates.yml:135", "how": "secret"}, {"where": "ci", "at": ".github/workflows/publish.yml:69", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Who receives the e-mails of the API when it runs under Aspire: the Papercut container listens on host port 25 and the API connects to Mailserver (localhost:25), but no line links them. The variables Papercut__Smtp__Url and Papercut__Ui__Url that the Aspire hosts pass to the Web project are read by no file. | The link is only the same port number (flow «Mail server port»): no arrow from the API to Papercut SMTP can be cited, so the mail goes to the SMTP node. |
| appsettings.json writes Mailserver:Server while MailserverConfiguration has the property Hostname: the value of the file is not read and the default localhost holds. The ToDo sample has no Mailserver section. | Read in the code (src/Clean.Architecture.Web/appsettings.json:46, src/Clean.Architecture.Infrastructure/Email/MailserverConfiguration.cs:5); whether the configuration binder accepts anything else cannot be verified without running. |
| Azure Application Insights is not a node: it is a package of the sample's Web project (Serilog.Sinks.ApplicationInsights) whose configuration is commented out in appsettings.json, like the Azure Monitor exporter in ServiceDefaults. | No flow reaches it: it stays in graph.json among the declared externals. |
| The minimal template registers IEmailSender (MimeKitEmailSender) but no file calls SendEmailAsync: it has no mail flow, though its Aspire host starts Papercut. | Searched in the whole MinimalClean folder: only the interface and its two implementations. |
| ToDoItemSearchService of the sample's domain (search and next incomplete item) is registered but no endpoint calls it; two of its three unit-test files are excluded from compilation (ToDoItemSearchServiceTests.cs stays active). | It has no entry: it is not a flow. |
| Aspire Dashboard is the tool of Aspire that the AppHost starts: the OTLP address arrives in the environment at run time and the code cites only the name of the variable OTEL_EXPORTER_OTLP_ENDPOINT. The registry has .NET Aspire as a framework, not the dashboard, so the node has no registry id. | That the telemetry reaches the dashboard is seen only by running; without Aspire and without the variable nothing is exported. |
| On Windows without Aspire the full template uses DefaultConnection (SQL Server LocalDB) and the minimal template always uses AppDb, by default LocalDB: it is the same node Microsoft SQL Server, on a local instance instead of the container. | Which one runs depends on the operating system, on the variable USE_SQL_SERVER and on Aspire, decided at start. |
| The address /scalar of the API reference is the default of the Scalar library: the project writes it only as launchUrl. | MapScalarApiReference is called without a path. |
| The actors are inferred: every endpoint is AllowAnonymous and the code tells no role apart. | The system has no login. |
| The project tests/Clean.Architecture.AspireTests is in no solution, no workflow runs it and its only class has no test. | It is among the members of «Full template tests» with no flow of its own. |
| The workflow «Bug reproduction on video» opens the base address of the API, which has no page at its root. | What the video records cannot be established without running. |
| Folders and files outside the product nodes: .github (workflows, Copilot instructions, issue templates), .vscode (launch and tasks of the editor), .aspire (pointer to the AppHost for the Aspire CLI), the root files (README, licence, icon.png, nuget.config, .editorconfig, .runsettings). | Tooling and documentation of the repository: they belong to the node of the whole system and appear only as citations of the devops flows. |
| sample/src/NimblePros.SampleToDo.Web/wwwroot holds Bootstrap, jQuery and the style sheets of the MVC template, but the sample has no Razor page. | Vendored third-party files that no page of the project uses. |

### Of the graph

| what | class |
| --- | --- |
| nineteen of the routes take their path from a constant of the request class (Post(CreateContributorRequest.Route)): the verb is on one line of the endpoint, the path in the request class (in another file for thirteen of them, in the same file for six); GET /Projects is built with an expression ($"/{nameof(Project)}s") | route_from_constant |
| an endpoint does not call its handler: it sends a command or a query through Mediator (source-generated), so the join of a route to its handler holds by the type of the message; the handler class implements ICommandHandler<T,..> or IQueryHandler<T,..> | mediator_dispatch |
| writes and reads of a table go through the generic repository EfRepository<T> of Ardalis.Specification (AddAsync, UpdateAsync, FirstOrDefaultAsync): the table is known only from the type argument of IRepository<T> in the handler; ToDoItems and CartItems are written through their aggregate root | generic_repository |
| the database of the Clean variant is chosen at start among SQL Server (Aspire), SQL Server (DefaultConnection, on Windows or with USE_SQL_SERVER=true) and SQLite; the functional tests replace it again (Testcontainers SQL Server or a temporary SQLite file) and the integration tests use the EF Core InMemory provider | provider_chosen_at_start |
| the connection string of the Aspire database is not in the repository: Aspire gives ConnectionStrings:cleanarchitecture and ConnectionStrings:AppDb to the Web project at run time, by the name of the resource in AppHost.cs | address_from_environment |
| no line links the Web projects to Papercut: the container binds host port 25 and the mail sender connects to Mailserver (localhost:25 by default); Papercut__Smtp__Url and Papercut__Ui__Url are set by the AppHosts and read nowhere | set_never_read |
| appsettings.json writes Mailserver:Server while MailserverConfiguration binds Hostname; the sample has no Mailserver section and its DefaultConnection is never read | config_key_mismatch |
| /Contributors with its five routes exists in Clean.Architecture.Web and in NimblePros.SampleToDo.Web: two variants of the same product that never talk; a caller joins only the module whose host it uses (its own test project, its own api.http) | same_path_two_modules |
| the MinimalClean api.http calls /products in lower case while the routes are /Products: ASP.NET Core matches paths without case | case_insensitive_path |
| a test builds the path of a call with BuildRoute(id) of the request class (a Replace on the Route constant), or passes the Route constant: the literal path is not on the calling line | path_parameter |
| sample/src/NimblePros.SampleToDo.Web/api.http:75 sends PUT /Projects/ with the id in the body, while the route is PUT /Projects/{ProjectId:int}: it joins no route | caller_without_route |
| routes without any caller in the repository: PUT /Projects/{ProjectId:int} (no test; api.http:75 omits the id) and GET /Projects/{ProjectId}/IncompleteItems; routes missing either tests or api.http: POST/PUT/DELETE /Contributors in Clean.Architecture.Web (no tests), DELETE /Projects/{ProjectId:int} (no tests), POST /Projects/{ProjectId:int}/ToDoItems (no api.http), and every route of MinimalClean (api.http only, no test project) | route_without_caller |
| /scalar and the sample's /swagger are defaults of their libraries, /health and /alive are mapped by ServiceDefaults for the Web project that calls MapDefaultEndpoints, only in Development; /listservices comes from Ardalis.ListStartupServices | library_route |
| files excluded from compilation by the csproj: ToDoItemSearchService_GetAllIncompleteItems.cs and ToDoItemSearchService_GetNextIncompleteItem.cs in both UnitTests projects, and the folder Projects/AddContributorToItem of the sample's UseCases (which does not exist) | excluded_from_compilation |
| tests/Clean.Architecture.AspireTests is in no solution, no workflow runs it and its class has no test | module_outside_solution |
| the repository is a dotnet new template: Clean.Architecture and MinimalClean.Architecture in file names and namespaces are replaced by the name given to dotnet new, and the sources excluded by template.json (docs, sample, MinimalClean, .github) are not in a generated solution | template_symbols |
| LoggingBehavior of the Clean variant and MediatorDomainEventDispatcher, IRepository<T>, EntityBase are not in the repository: they come from the packages Ardalis.SharedKernel and NimblePros.SharedKernel | symbol_from_package |
| Azure Application Insights is only a package of the sample's Web project and a commented block of appsettings.json; MinimalClean registers an email sender that nothing calls; ToDoItemSearchService of the sample is registered and no endpoint uses it | declared_not_used |
| sample/src/NimblePros.SampleToDo.Web/wwwroot holds Bootstrap and jQuery (vendored) though the sample has no page; docs is a Hugo site whose theme is fetched by docs/build.sh from GitHub at a pinned commit | vendored |
| the 22 project modules, the three solution modules, the docs module, and their technologies are read directly from the manifests and code; external services carry registry ids where the service registry has one (SMTP and the Aspire Dashboard have none) | partial_premap |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | None of the three APIs has a login: every endpoint is AllowAnonymous and no authentication is configured. | Read in every endpoint (for example src/Clean.Architecture.Web/Contributors/List.cs:15). The Aspire dashboard, an external tool, asks for the token the AppHost prints at start (docs/content/running.md:27). | no_login |
|  | No command starts the whole system together, and none is proposed: the three solutions are alternative variants, each started whole by its own Aspire AppHost (entries with starts_whole). | The three AppHosts fix the same ports (25 and 37408 for Papercut, 17143 and 15258 for the dashboard): they cannot run together without a change to the code. | not_established |
| Clean.Architecture.AspireHost | The variables Papercut__Smtp__Url and Papercut__Ui__Url that the AppHosts pass to the Web project (src/Clean.Architecture.AspireHost/AppHost.cs:32, sample/src/NimblePros.SampleToDo.AspireHost/Program.cs:25) are not in `environment`. | No file reads them: there is no read_in to cite. | not_established |
| Clean.Architecture.AspireHost | The `dotnet run` command on the AppHost of the full template is written only with the placeholder Your.ProjectName (docs/content/running.md:13); README.template.md gives the Web project only. | The real name of the project, Clean.Architecture.AspireHost, is in no command of the repository. | not_established |
| MinimalClean.Architecture | MinimalClean/README.template.md:165 says `dotnet test`, but the solution has no test project and CI only builds it. | The command is declared for tests that do not exist: it is not an entry. | not_established |
| Clean.Architecture | The internal variables of the workflows (SOLUTION_FILE, PROJECT_FILE, NUSPEC_FILE, PACK_OUTPUT, DOTNET_VERSION, DOTNET_QUALITY, DOTNET_CONFIGURATION, APP_STARTUP_COMMAND, APP_HEALTH_PATH, NEW_DOCS_ORIGIN, ISSUE_NUMBER, ISSUE_TITLE, ISSUE_BODY) are not in `environment`. | They are names a workflow gives to its own values, not variables a person must set: left out by choice, except APP_URL which a test reads. | not_established |
| MinimalClean.Architecture.Web | MinimalClean/src/MinimalClean.Architecture.Web/Infrastructure/Data/AppDbContextFactory.cs:27 writes in the code a connection string with the password of the sa user, as the default of ConnectionStrings__AppDb. | It is the default of the EF Core design-time factory; the value is not copied here. | secret_in_source |
| Clean.Architecture.FunctionalTests | tests/Clean.Architecture.FunctionalTests/CustomWebApplicationFactory.cs:79, tests/Clean.Architecture.FunctionalTests/SqlServerOnLinuxTests.cs:35 and tests/Clean.Architecture.FunctionalTests/DockerAvailabilityTests.cs:19 write in the code the password of the test SQL Server container. | It holds only for the container the tests create and destroy; the value is not copied here. | secret_in_source |
| docs | The site is published by the Git integration of Cloudflare Pages: root directory, build command and HUGO_VERSION live in the Cloudflare project; the hugo-book theme is fetched from GitHub at every build. | docs/build.sh:4 and .github/workflows/docs-build.yml:33 say so; the configuration is not in the checkout. | outside_repository |
| Clean.Architecture | .github/workflows/README.md describes a workflow windows-build-test.yml and a file .github/NuGet.Config that are not in the repository; nuget.config names a local source (c:\LocalNuget). | No command is taken from that README; the local source belongs to whoever wrote the file. | outside_repository |
| Clean.Architecture | Release: nuget pack CleanArchitecture.nuspec and dotnet nuget push (publish-templates.yml:95 and 142, publish.yml:62 and 78); CodeQL analysis (codeql-analysis.yml:57); use of the product: dotnet new install and dotnet new clean-arch (README.md:33 and 41). | None of the five kinds. | other_kind |
| MinimalClean.Architecture | Release: nuget pack MinimalClean.nuspec and dotnet nuget push (publish-templates.yml:99 and 142); use of the product: dotnet new min-clean (README.md:44). | None of the five kinds. | other_kind |
| docs | Release of the redirect to GitHub Pages (hugo-docs.yml:78), which does not build the docs folder. | None of the five kinds. | other_kind |
| Clean.Architecture | The port of the VS Code task «watch». | The task passes the solution to --project: no launch profile matches it. | port_not_declared |
| Clean.Architecture.Web | «Full template API reference» has no interface test. | The functional tests call the endpoints over HTTP; Playwright in the bug workflow opens the root and asserts nothing. | no_ui_tests |
| MinimalClean.Architecture.Web | «Minimal template API reference» has no interface test. | The minimal template has no tests. | no_ui_tests |
| NimblePros.SampleToDo.Web | «ToDo sample API reference» has no interface test. | The functional tests call the endpoints over HTTP. | no_ui_tests |
| docs | «Documentation site» has no interface test. | The build fails only on Hugo errors and on broken internal links (BookPortableLinks). | no_ui_tests |
| Clean.Architecture.AspireTests | The test project of the AppHost has no test: its only class is empty, it is in no solution and no workflow runs it. | tests/Clean.Architecture.AspireTests/AspireIntegrationTests.cs:3. | no_tests |
| Clean.Architecture.AspireHost | No test covers the AppHost of the full template. | The only project that references it, AspireTests, is empty. | no_tests |
| Clean.Architecture.ServiceDefaults | No test of its own: it enters the functional tests only as a part of the API. | No test project references it. | no_tests |
| MinimalClean.Architecture.Web | The minimal template has no tests. | The solution has no test project. | no_tests |
| MinimalClean.Architecture.AspireHost | The minimal template has no tests. | The solution has no test project. | no_tests |
| MinimalClean.Architecture.ServiceDefaults | The minimal template has no tests. | The solution has no test project. | no_tests |
| NimblePros.SampleToDo.AspireHost | No test covers the AppHost of the sample. | No test project references it. | no_tests |
| NimblePros.SampleToDo.ServiceDefaults | No test of its own: it enters the functional tests only as a part of the API. | No test project references it. | no_tests |
| docs | The documentation site has no tests. | Only the build. | no_tests |
| Clean.Architecture | The solution is a virtual root: it is not started (the «watch» task that passes it to dotnet run is wrong). | It aggregates the projects. | not_started |
| Clean.Architecture.Core | Library of the domain. | Sdk Microsoft.NET.Sdk with no OutputType Exe. | not_started |
| Clean.Architecture.UseCases | Library of the use cases. | Sdk Microsoft.NET.Sdk with no OutputType Exe. | not_started |
| Clean.Architecture.Infrastructure | Library of the infrastructure. | Sdk Microsoft.NET.Sdk with no OutputType Exe. | not_started |
| Clean.Architecture.ServiceDefaults | Shared library of Aspire. | IsAspireSharedProject. | not_started |
| Clean.Architecture.UnitTests | Test project. | dotnet test runs it. | not_started |
| Clean.Architecture.IntegrationTests | Test project. | dotnet test runs it. | not_started |
| Clean.Architecture.FunctionalTests | Test project. | dotnet test runs it. | not_started |
| Clean.Architecture.AspireTests | Test project, empty. | It is not started. | not_started |
| MinimalClean.Architecture | The solution is a virtual root. | It aggregates the projects. | not_started |
| MinimalClean.Architecture.ServiceDefaults | Shared library of Aspire. | IsAspireSharedProject. | not_started |
| NimblePros.SampleToDo | The solution is a virtual root. | It aggregates the projects. | not_started |
| NimblePros.SampleToDo.Core | Library of the domain. | Sdk Microsoft.NET.Sdk with no OutputType Exe. | not_started |
| NimblePros.SampleToDo.UseCases | Library of the use cases. | Sdk Microsoft.NET.Sdk with no OutputType Exe. | not_started |
| NimblePros.SampleToDo.Infrastructure | Library of the infrastructure. | Sdk Microsoft.NET.Sdk with no OutputType Exe. | not_started |
| NimblePros.SampleToDo.ServiceDefaults | Shared library of Aspire. | IsAspireSharedProject. | not_started |
| NimblePros.SampleToDo.UnitTests | Test project. | dotnet test runs it. | not_started |
| NimblePros.SampleToDo.IntegrationTests | Test project. | dotnet test runs it. | not_started |
| NimblePros.SampleToDo.FunctionalTests | Test project. | dotnet test runs it. | not_started |
| Clean.Architecture.AspireHost | No debug configuration for the AppHost. | .vscode/launch.json starts only the Web project; .NET has no command-line attach option to propose. | no_debug |
| MinimalClean.Architecture.Web | No debug configuration. | The MinimalClean folder has no .vscode; .NET has no command-line attach option to propose. | no_debug |
| MinimalClean.Architecture.AspireHost | No debug configuration. | As above. | no_debug |
| NimblePros.SampleToDo.Web | No debug configuration. | The root launch.json points at the Web project of the full template only. | no_debug |
| NimblePros.SampleToDo.AspireHost | No debug configuration. | As above. | no_debug |
| docs | No debug: it is a static site. | There is no process of the project to attach to. | no_debug |
