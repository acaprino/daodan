# Clean Architecture Solution Template (`jasontaylor-cleanarchitecture`)

Written by `python tests/references/case_pages.py` from the references in `examples/jasontaylor-cleanarchitecture/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/jasontaylordev/CleanArchitecture |
| commit | 57c9d5d4a61aa44bdc6471bac9c7ddb03b4497d8 |
| licence | MIT |
| why | dotnet new template whose committed files hold every option at once: three databases, an Angular and a React client, Aspire hosting on Azure |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 60 |
| flows | 40 |
| flow steps | 189 |
| modules | 17 |
| entry points | 176 |
| routes joined to callers | 50 |
| external calls | 19 |
| stores | 6 |
| declared commands | 51 |
| proposed commands | 0 |
| environment variables | 20 |
| of which secret | 2 |
| logins | 6 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | when | where | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Clean Architecture Solution Template | altro |  |  |  | A dotnet new template that holds, all at once, a to-do sample application in every option: an ASP.NET Core Web API, an Angular or a React client, one of three databases, and Aspire orchestration with deployment to Azure Container Apps. | . | `[{"at": "CleanArchitecture.nuspec:7", "has": "Clean Architecture Solution Template"}, {"at": ".template.config/template.json:20", "has": "\"shortName\": \"ca-sln\""}]` |  |  |  |  |  |  |  |  |
| Angular client | applicazione |  | Clean Architecture Solution Template | Browser | The single-page application written with Angular: home, counter, weather, tasks, log in and register. | src/Web/ClientApp | `[{"at": "src/Web/ClientApp/src/app/app.module.ts:44", "has": "RouterModule.forRoot"}, {"at": "src/Web/ClientApp/angular.json:18", "has": "@angular/build:application"}]` | ClientFramework=Angular (UseAngular, the default) |  |  |  |  |  |  |  |
| Home (Angular) | schermata |  | Angular client | Browser | The start page at /, headed Welcome, that describes the stack. | src/Web/ClientApp/src/app/home | `[{"at": "src/Web/ClientApp/src/app/app.module.ts:45", "has": "component: HomeComponent"}, {"at": "src/Web/ClientApp/src/app/home/home.component.html:1", "has": "<h1>Welcome</h1>"}]` | ClientFramework=Angular (UseAngular, the default) |  |  |  |  |  |  |  |
| Counter (Angular) | schermata |  | Angular client | Browser | The page at /counter: a count kept in the component and a button that increments it. | src/Web/ClientApp/src/app/counter | `[{"at": "src/Web/ClientApp/src/app/app.module.ts:46", "has": "path: 'counter'"}]` | ClientFramework=Angular (UseAngular, the default) |  |  |  |  |  |  |  |
| Weather (Angular) | schermata |  | Angular client | Browser | The page at /weather, for a signed-in user: the table of the forecasts the API returns. | src/Web/ClientApp/src/app/weather | `[{"at": "src/Web/ClientApp/src/app/app.module.ts:47", "has": "path: 'weather'"}]` | ClientFramework=Angular (UseAngular, the default) |  |  |  |  |  |  |  |
| Tasks (Angular) | schermata |  | Angular client | Browser | The page at /todo, for a signed-in user: the to-do lists, their items and the dialogs New List, List Options, Delete and Item Details. | src/Web/ClientApp/src/app/todo | `[{"at": "src/Web/ClientApp/src/app/app.module.ts:48", "has": "path: 'todo'"}, {"at": "src/Web/ClientApp/src/app/todo/todo.component.html:2", "has": "<h1>Tasks</h1>"}]` | ClientFramework=Angular (UseAngular, the default) |  |  |  |  |  |  |  |
| Log in (Angular) | schermata |  | Angular client | Browser | The page at /login: the form with e-mail and password. | src/Web/ClientApp/src/api-authorization/login | `[{"at": "src/Web/ClientApp/src/app/app.module.ts:49", "has": "path: 'login'"}, {"at": "src/Web/ClientApp/src/api-authorization/login/login.component.html:2", "has": "<h2>Log in</h2>"}]` | ClientFramework=Angular (UseAngular, the default) |  |  |  |  |  |  |  |
| Register (Angular) | schermata |  | Angular client | Browser | The page at /register: the form that creates an account. | src/Web/ClientApp/src/api-authorization/register | `[{"at": "src/Web/ClientApp/src/app/app.module.ts:50", "has": "path: 'register'"}]` | ClientFramework=Angular (UseAngular, the default) |  |  |  |  |  |  |  |
| Navigation menu (Angular) | schermata |  | Angular client | Browser | The header on every page: links to the pages, Log in, Register or Log out, and the theme toggle. | src/Web/ClientApp/src/app/nav-menu, src/Web/ClientApp/src/app/theme-toggle, src/Web/ClientApp/src/app/theme.service.ts | `[{"at": "src/Web/ClientApp/src/app/app.component.html:1", "has": "<app-nav-menu>"}]` | ClientFramework=Angular (UseAngular, the default) |  |  |  |  |  |  |  |
| Authentication state (Angular) | autenticazione |  | Angular client | Browser | The service that knows whether the user is signed in, the guard of /weather and /todo and the HTTP interceptor that sends cookies and redirects to /login on 401. | src/Web/ClientApp/src/api-authorization/auth.service.ts, src/Web/ClientApp/src/api-authorization/auth.guard.ts, src/Web/ClientApp/src/api-authorization/authorize.interceptor.ts | `[{"at": "src/Web/ClientApp/src/app/app.module.ts:57", "has": "inject(AuthService).initialize()"}]` | ClientFramework=Angular (UseAngular, the default) |  |  |  |  |  |  |  |
| Generated API client (Angular) | altro | unseen | Angular client |  | The TypeScript client classes (TodoListsClient, TodoItemsClient, UsersClient, WeatherForecastsClient) that NSwag generates from the OpenAPI document of the Web API. |  | `[{"at": "src/Web/ClientApp/nswag.json:72", "has": "src/app/web-api-client.ts"}, {"at": ".gitignore:43", "has": "src/Web/ClientApp/src/app/web-api-client.ts"}]` | ClientFramework=Angular (UseAngular, the default) | src/Web/ClientApp/src/app/web-api-client.ts, written by `nswag run` before start and build and ignored by git (.gitignore:43) |  |  |  |  |  |  |
| React client | applicazione |  | Clean Architecture Solution Template | Browser | The single-page application written with React and Vite: the same six pages as the Angular client. | src/Web/ClientApp-React | `[{"at": "src/Web/ClientApp-React/src/AppRoutes.jsx:9", "has": "const AppRoutes = ["}, {"at": ".template.config/template.json:342", "has": "\"ClientApp-React\": \"ClientApp\""}]` | ClientFramework=React (UseReact); the folder is renamed ClientApp in the generated solution |  |  |  |  |  |  |  |
| Home (React) | schermata |  | React client | Browser | The start page at /, headed Welcome, that describes the stack. | src/Web/ClientApp-React/src/components/Home.jsx | `[{"at": "src/Web/ClientApp-React/src/AppRoutes.jsx:12", "has": "element: <Home />"}]` | ClientFramework=React (UseReact) |  |  |  |  |  |  |  |
| Counter (React) | schermata |  | React client | Browser | The page at /counter: a count kept in the component and a button that increments it. | src/Web/ClientApp-React/src/components/Counter.jsx | `[{"at": "src/Web/ClientApp-React/src/AppRoutes.jsx:15", "has": "path: '/counter'"}]` | ClientFramework=React (UseReact) |  |  |  |  |  |  |  |
| Weather (React) | schermata |  | React client | Browser | The page at /weather, for a signed-in user: the table of the forecasts the API returns. | src/Web/ClientApp-React/src/components/Weather.jsx | `[{"at": "src/Web/ClientApp-React/src/AppRoutes.jsx:19", "has": "path: '/weather'"}]` | ClientFramework=React (UseReact) |  |  |  |  |  |  |  |
| Tasks (React) | schermata |  | React client | Browser | The page at /todo, for a signed-in user: the to-do lists, their items and the dialogs New List, List Options, Delete and Item Details. | src/Web/ClientApp-React/src/components/Todo.jsx | `[{"at": "src/Web/ClientApp-React/src/AppRoutes.jsx:23", "has": "path: '/todo'"}, {"at": "src/Web/ClientApp-React/src/components/Todo.jsx:229", "has": "<h1>Tasks</h1>"}]` | ClientFramework=React (UseReact) |  |  |  |  |  |  |  |
| Log in (React) | schermata |  | React client | Browser | The page at /login: the form with e-mail and password. | src/Web/ClientApp-React/src/components/api-authorization/LoginPage.jsx | `[{"at": "src/Web/ClientApp-React/src/AppRoutes.jsx:27", "has": "path: '/login'"}]` | ClientFramework=React (UseReact) |  |  |  |  |  |  |  |
| Register (React) | schermata |  | React client | Browser | The page at /register: the form that creates an account. | src/Web/ClientApp-React/src/components/api-authorization/RegisterPage.jsx | `[{"at": "src/Web/ClientApp-React/src/AppRoutes.jsx:31", "has": "path: '/register'"}]` | ClientFramework=React (UseReact) |  |  |  |  |  |  |  |
| Navigation menu (React) | schermata |  | React client | Browser | The header on every page: links to the pages, Log in, Register or Log out, and the theme toggle. | src/Web/ClientApp-React/src/components/NavMenu.jsx, src/Web/ClientApp-React/src/components/Layout.jsx, src/Web/ClientApp-React/src/components/ThemeToggle.jsx, src/Web/ClientApp-React/src/components/ThemeContext.jsx | `[{"at": "src/Web/ClientApp-React/src/components/Layout.jsx:6", "has": "<NavMenu />"}]` | ClientFramework=React (UseReact) |  |  |  |  |  |  |  |
| Authentication state (React) | autenticazione |  | React client | Browser | The context that knows whether the user is signed in and the wrapper that sends an anonymous visitor of /weather and /todo to /login. | src/Web/ClientApp-React/src/components/api-authorization/AuthContext.jsx, src/Web/ClientApp-React/src/components/api-authorization/ProtectedRoute.jsx | `[{"at": "src/Web/ClientApp-React/src/App.jsx:14", "has": "<AuthProvider>"}]` | ClientFramework=React (UseReact) |  |  |  |  |  |  |  |
| Generated API client (React) | altro | unseen | React client |  | The TypeScript fetch client classes that NSwag generates from the OpenAPI document of the Web API. |  | `[{"at": "src/Web/ClientApp-React/nswag.json:72", "has": "src/web-api-client.ts"}, {"at": ".gitignore:44", "has": "src/Web/ClientApp-React/src/web-api-client.ts"}]` | ClientFramework=React (UseReact) | src/Web/ClientApp-React/src/web-api-client.ts, written by `nswag run` before start and build and ignored by git (.gitignore:44) |  |  |  |  |  |  |
| Web API | servizio o API |  | Clean Architecture Solution Template | Azure Container Apps | The ASP.NET Core back end (Aspire resource webapi): minimal API endpoints under /api that send MediatR requests to the Application layer, ASP.NET Core Identity, and EF Core persistence. | src/Web/Program.cs, src/Web/DependencyInjection.cs, src/Web/GlobalUsings.cs, src/Web/Web.csproj, src/Web/Endpoints, src/Web/Infrastructure, src/Web/Services, src/Web/Properties, src/Web/Web.http, src/Web/Web-webapi.http, src/Application, src/Domain, src/Infrastructure, src/ServiceDefaults, src/Shared | `[{"at": "src/Web/Program.cs:45", "has": "app.MapEndpoints(typeof(Program).Assembly)"}, {"at": "src/Shared/Services.cs:15", "has": "WebApi = \"webapi\""}]` |  |  |  |  |  |  |  |  |
| Todo lists endpoints | servizio o API |  | Web API |  | The route group /api/TodoLists with the query and the commands behind it: all lists with their items, create, update and delete a list. | src/Web/Endpoints/TodoLists.cs, src/Application/TodoLists | `[{"at": "src/Web/Endpoints/TodoLists.cs:9", "has": "public class TodoLists : IEndpointGroup"}]` |  |  | GET /api/TodoLists, POST /api/TodoLists, PUT /api/TodoLists/{id}, DELETE /api/TodoLists/{id} |  |  |  |  |  |
| Todo items endpoints | servizio o API |  | Web API |  | The route group /api/TodoItems with the commands behind it: create, update, update the details of and delete an item. | src/Web/Endpoints/TodoItems.cs, src/Application/TodoItems/Commands | `[{"at": "src/Web/Endpoints/TodoItems.cs:9", "has": "public class TodoItems : IEndpointGroup"}]` |  |  | POST /api/TodoItems, PUT /api/TodoItems/{id}, PATCH /api/TodoItems/UpdateDetail/{id}, DELETE /api/TodoItems/{id} |  |  |  |  |  |
| Weather forecasts endpoints | servizio o API |  | Web API |  | The route /api/WeatherForecasts and its query, which makes five random forecasts. | src/Web/Endpoints/WeatherForecasts.cs, src/Application/WeatherForecasts | `[{"at": "src/Web/Endpoints/WeatherForecasts.cs:6", "has": "public class WeatherForecasts : IEndpointGroup"}]` |  |  | GET /api/WeatherForecasts |  |  |  |  |  |
| Users endpoints | autenticazione |  | Web API |  | The route group /api/Users: the ASP.NET Core Identity API (register, login, refresh, account info and the others MapIdentityApi adds) and the project's own logout, with the identity service and the current user the Application layer reads. | src/Web/Endpoints/Users.cs, src/Infrastructure/Identity, src/Web/Services/CurrentUser.cs, src/Application/Common/Interfaces/IIdentityService.cs, src/Application/Common/Interfaces/IUser.cs | `[{"at": "src/Web/Endpoints/Users.cs:12", "has": "MapIdentityApi<ApplicationUser>"}, {"at": "src/Web/Endpoints/Users.cs:14", "has": "MapPost(Logout, \"logout\")"}]` |  |  | POST /api/Users/register, POST /api/Users/login, POST /api/Users/refresh, GET /api/Users/confirmEmail, POST /api/Users/resendConfirmationEmail, POST /api/Users/forgotPassword, POST /api/Users/resetPassword, POST /api/Users/manage/2fa, GET /api/Users/manage/info, POST /api/Users/manage/info, POST /api/Users/logout |  |  |  |  |  |
| Scalar API Reference | schermata |  | Web API | Browser | The interactive API documentation at /scalar and the OpenAPI document under /openapi that it reads, with the transformers that complete the document. | src/Web/Infrastructure/ApiExceptionOperationTransformer.cs, src/Web/Infrastructure/IdentityApiOperationTransformer.cs, src/Web/Infrastructure/BearerSecuritySchemeTransformer.cs | `[{"at": "src/Web/Program.cs:36", "has": "app.MapScalarApiReference()"}, {"at": "src/AppHost/Program.cs:32", "has": "Scalar API Reference"}]` |  |  | GET /scalar, GET /openapi/v1.json |  |  |  |  |  |
| Static files and SPA fallback | servizio o API |  | Web API |  | The file server over wwwroot and the fallback to index.html: how the Web API serves the built client outside the Aspire run mode. | src/Web/wwwroot | `[{"at": "src/Web/Program.cs:48", "has": "app.MapFallbackToFile(\"index.html\")"}, {"at": "src/Web/Program.cs:33", "has": "app.UseFileServer()"}]` | client selected (!UseApiOnly); with UseApiOnly / redirects to /scalar instead |  | GET /* |  |  |  |  |  |
| Health checks | servizio o API |  | Web API |  | The readiness and liveness endpoints, mapped only in development. | src/ServiceDefaults/Extensions.cs::MapDefaultEndpoints, src/ServiceDefaults/Extensions.cs::AddDefaultHealthChecks | `[{"at": "src/ServiceDefaults/Extensions.cs:108", "has": "app.MapHealthChecks(\"/health\")"}]` | ASPNETCORE_ENVIRONMENT=Development |  | GET /health, GET /alive |  |  |  |  |  |
| Telemetry | funzionalità |  | Web API |  | OpenTelemetry logs, metrics and traces of the Web API, exported over OTLP when OTEL_EXPORTER_OTLP_ENDPOINT is set. | src/ServiceDefaults/Extensions.cs::ConfigureOpenTelemetry, src/ServiceDefaults/Extensions.cs::AddOpenTelemetryExporters | `[{"at": "src/ServiceDefaults/Extensions.cs:75", "has": "OTEL_EXPORTER_OTLP_ENDPOINT"}]` |  |  |  |  |  |  |  |  |
| Request pipeline | funzionalità |  | Web API |  | The MediatR behaviours every request passes through (logging, unhandled exception, authorization, validation, performance) and the handler that turns their exceptions into problem details. | src/Application/Common/Behaviours, src/Application/Common/Security, src/Application/Common/Exceptions, src/Web/Infrastructure/ProblemDetailsExceptionHandler.cs, src/Application/DependencyInjection.cs | `[{"at": "src/Application/DependencyInjection.cs:20", "has": "AuthorizationBehaviour<,>"}]` |  |  |  |  |  |  |  |  |
| Save interceptors | funzionalità |  | Web API |  | The two EF Core interceptors that run on every save: the audit stamps and the dispatch of the domain events, with the handler that logs a completed item. | src/Infrastructure/Data/Interceptors, src/Application/TodoItems/EventHandlers, src/Domain/Events, src/Domain/Common | `[{"at": "src/Infrastructure/DependencyInjection.cs:21", "has": "DispatchDomainEventsInterceptor"}]` |  |  |  |  |  |  |  |  |
| Database initialiser | funzionalità |  | Web API |  | The code that, at every start in development, deletes and creates the database and seeds the Administrator role, the administrator account and a first list. | src/Infrastructure/Data/ApplicationDbContextInitialiser.cs | `[{"at": "src/Web/Program.cs:19", "has": "app.InitialiseDatabaseAsync()"}]` | ASPNETCORE_ENVIRONMENT=Development |  |  |  |  |  |  |  |
| Database | database |  | Clean Architecture Solution Template | Postgres, Microsoft SQL Server, SQLite | The relational database CleanArchitectureDb, reached through the EF Core context, on the engine the template option chose. | src/Infrastructure/Data/ApplicationDbContext.cs, src/Infrastructure/Data/Configurations, src/Application/Common/Interfaces/IApplicationDbContext.cs, src/Web/appsettings.json, src/Web/appsettings.PostgreSQL.json, src/Web/appsettings.SQLServer.json, src/Web/appsettings.SQLite.json | `[{"at": "src/Infrastructure/Data/ApplicationDbContext.cs:10", "has": "class ApplicationDbContext : IdentityDbContext<ApplicationUser>"}, {"at": "src/Shared/Services.cs:27", "has": "Database = \"CleanArchitectureDb\""}]` |  |  |  |  |  |  |  |  |
| Todo list | entità |  | Database | Database | A named list of items with a colour. | src/Domain/Entities/TodoList.cs, src/Infrastructure/Data/Configurations/TodoListConfiguration.cs, src/Domain/ValueObjects/Colour.cs, store:CleanArchitectureDb/TodoLists | `[{"at": "src/Infrastructure/Data/ApplicationDbContext.cs:14", "has": "DbSet<TodoList> TodoLists"}]` |  |  |  |  |  |  |  |  |
| Todo item | entità |  | Database | Database | A task of a list: title, note, priority and whether it is done. | src/Domain/Entities/TodoItem.cs, src/Infrastructure/Data/Configurations/TodoItemConfiguration.cs, src/Domain/Enums/PriorityLevel.cs, store:CleanArchitectureDb/TodoItems | `[{"at": "src/Infrastructure/Data/ApplicationDbContext.cs:16", "has": "DbSet<TodoItem> TodoItems"}]` |  |  |  |  |  |  |  |  |
| User account | entità |  | Database | Database | An ASP.NET Core Identity user: the account a person registers or the seeded administrator. | src/Infrastructure/Identity/ApplicationUser.cs, store:CleanArchitectureDb/Users | `[{"at": "src/Infrastructure/Identity/ApplicationUser.cs:5", "has": "class ApplicationUser : IdentityUser"}]` |  |  |  |  |  |  |  |  |
| Role | entità |  | Database | Database | An ASP.NET Core Identity role; the only one is Administrator. | src/Domain/Constants/Roles.cs, store:CleanArchitectureDb/Roles | `[{"at": "src/Domain/Constants/Roles.cs:5", "has": "Administrator = nameof(Administrator)"}]` |  |  |  |  |  |  |  |  |
| App host | altro |  | Clean Architecture Solution Template |  | The Aspire app host: the program that describes the database, the Web API and the front end as resources, starts them together on a developer's machine and is the model published to Azure Container Apps. | src/AppHost, aspire.config.json, src/Shared/Services.cs | `[{"at": "src/AppHost/Program.cs:3", "has": "DistributedApplication.CreateBuilder(args)"}, {"at": "aspire.config.json:3", "has": "src/AppHost/AppHost.csproj"}]` |  |  |  |  |  |  |  |  |
| Tests | altro |  | Clean Architecture Solution Template |  | The six test projects of the solution. | tests | `[{"at": "CleanArchitecture.slnx:19", "has": "<Folder Name=\"/tests/\">"}]` |  |  |  |  |  |  |  |  |
| Acceptance tests | altro |  | Tests | Browser | The Reqnroll features (Home, Counter, Login, Weather) that drive the pages of the client in Chromium with Playwright, against the whole system started by the app host. | tests/Web.AcceptanceTests | `[{"at": "tests/Web.AcceptanceTests/AspireSetup.cs:20", "has": "CreateAsync<Projects.AppHost>"}]` | client selected (!UseApiOnly) |  |  |  |  |  |  |  |
| Functional tests | altro |  | Tests |  | The NUnit tests that send the commands and the query of the to-do lists and items (not the weather query) through the real pipeline to a real database, which a small test app host starts. | tests/Application.FunctionalTests, tests/TestAppHost | `[{"at": "tests/Application.FunctionalTests/FunctionalTestSetup.cs:21", "has": "CreateAsync<Projects.TestAppHost>"}]` |  |  |  |  |  |  |  |  |
| Unit tests | altro |  | Tests |  | The isolated tests: Application behaviours, mappings and exceptions, the Colour value object, the two specs of the Angular client, and an integration test project that has no test yet. | tests/Application.UnitTests, tests/Domain.UnitTests, tests/Infrastructure.IntegrationTests, src/Web/ClientApp/src/app/counter/counter.component.spec.ts, src/Web/ClientApp/src/api-authorization/authorize.interceptor.spec.ts | `[{"at": "tests/Domain.UnitTests/ValueObjects/ColourTests.cs:8", "has": "public class ColourTests"}]` |  |  |  |  |  |  |  |  |
| Solution template | altro |  | Clean Architecture Solution Template |  | The dotnet new template ca-sln and its NuGet package: the symbols ClientFramework and Database and the rules that keep, exclude and rename files for the chosen option. | .template.config, CleanArchitecture.nuspec, README-template.md, templates | `[{"at": ".template.config/template.json:228", "has": "\"ClientFramework\""}, {"at": "CleanArchitecture.nuspec:5", "has": "Clean.Architecture.Solution.Template"}]` |  |  |  |  |  |  |  |  |
| Use case item template | altro |  | Solution template |  | The dotnet new item template ca-usecase, which writes a new command or query with its validator and its handler into the Application project. | templates/ca-use-case | `[{"at": "templates/ca-use-case/.template.config/template.json:11", "has": "\"shortName\": \"ca-usecase\""}]` |  |  |  |  |  |  |  |  |
| Build and CI scripts | altro |  | Clean Architecture Solution Template |  | The four GitHub workflows (build, template matrix, CodeQL, release), the PowerShell scripts that do the same locally, and the solution-wide build settings. | .github/workflows, build, renovate.json, global.json, Directory.Build.props, Directory.Packages.props, CleanArchitecture.slnx | `[{"at": ".github/workflows/build.yml:66", "has": "dotnet test --no-build --configuration Release"}, {"at": "build/test.ps1:27", "has": "dotnet new ca-sln"}]` |  |  |  |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that runs either client and the Scalar page. |  | `[{"at": "src/Web/ClientApp/angular.json:22", "has": "\"browser\": \"src/main.ts\""}]` |  |  |  | src/Web/ClientApp/angular.json:22, src/Web/ClientApp-React/index.html:25, tests/Web.AcceptanceTests/PlaywrightSetup.cs:20 |  |  |  |  |
| User | attore | external |  |  | A person who uses the application: registers, signs in and keeps to-do lists. |  | `[{"at": "src/Web/ClientApp/src/api-authorization/login/login.component.html:3", "has": "(ngSubmit)=\"login()\""}]` |  |  |  | src/Web/ClientApp/src/api-authorization/login/login.component.html:3, src/Web/ClientApp-React/src/components/api-authorization/LoginPage.jsx:32 |  |  |  |  |
| Developer | attore | external |  |  | A person who creates a solution from the template, scaffolds use cases, runs it locally and deploys it. |  | `[{"at": "README.md:34", "has": "dotnet new ca-sln"}]` |  |  |  | README.md:34, README-template.md:40 |  |  |  |  |
| Postgres | database | external |  |  | The PostgreSQL server that holds the database when the template is created with --database postgresql. |  | `[{"at": "src/AppHost/Program.cs:9", "has": "AddAzurePostgresFlexibleServer"}]` | Database=postgresql (UsePostgreSQL) |  |  | src/AppHost/Program.cs:9, src/Infrastructure/DependencyInjection.cs:27, src/Infrastructure/Infrastructure.csproj:19, tests/TestAppHost/Program.cs:12 | postgresql | provider | database engine of the application | EF Core through Npgsql; a container when run locally, an Azure Database for PostgreSQL flexible server when deployed |
| Microsoft SQL Server | database | external |  |  | The SQL Server that holds the database when the template is created with --database sqlserver. |  | `[{"at": "src/AppHost/Program.cs:16", "has": "AddAzureSqlServer"}]` | Database=sqlserver (UseSqlServer) |  |  | src/AppHost/Program.cs:16, src/Infrastructure/DependencyInjection.cs:29, src/Infrastructure/Infrastructure.csproj:11, tests/TestAppHost/Program.cs:15 | microsoft-sql-server | provider | database engine of the application | EF Core SQL Server provider; a container when run locally, an Azure SQL server when deployed |
| SQLite | database | external |  |  | The embedded SQLite engine and its file, which hold the database with the default option: CleanArchitecture.db beside the Web API when it is started alone, a file Aspire places when the app host starts it. |  | `[{"at": "src/Web/appsettings.json:3", "has": "DataSource=CleanArchitecture.db"}]` | Database=sqlite (UseSqlite, the default) |  |  | src/Web/appsettings.json:3, src/Infrastructure/DependencyInjection.cs:31, src/Infrastructure/Infrastructure.csproj:22, src/AppHost/Program.cs:22, tests/TestAppHost/Program.cs:19 | sqlite | provider | database engine of the application | EF Core SQLite provider inside the process of the Web API; the data is one file on disk |
| Azure Container Apps | servizio o API | external |  |  | The Azure service the app host names as the place where the resources are deployed. |  | `[{"at": "src/AppHost/Program.cs:5", "has": "AddAzureContainerAppEnvironment(\"aca-env\")"}]` |  |  |  | src/AppHost/Program.cs:5, src/AppHost/AppHost.csproj:11 | azure.containerapps | provider | hosting of the deployed application | the Aspire app host publishes its resources to a container app environment |
| Azure Key Vault | servizio o API | external |  |  | The vault whose secrets join the configuration of the Web API when its address is configured. |  | `[{"at": "src/Web/DependencyInjection.cs:44", "has": "AddAzureKeyVault"}]` |  |  |  | src/Web/DependencyInjection.cs:41, src/Web/Web.csproj:20 | azure.keyvault | provider | source of configuration secrets | configuration provider read at start with DefaultAzureCredential, only when AZURE_KEY_VAULT_ENDPOINT is set |
| .NET Aspire dashboard | servizio o API | external |  |  | The dashboard Aspire opens when the app host runs. |  | `[{"at": "src/AppHost/Properties/launchSettings.json:12", "has": "DOTNET_DASHBOARD_OTLP_ENDPOINT_URL"}]` |  |  |  | src/AppHost/Properties/launchSettings.json:12, tests/Web.AcceptanceTests/AspireSetup.cs:24 |  | provider | development dashboard of resources, logs, traces and metrics | started with the app host; receives OTLP telemetry on the endpoint the launch profile names |
| Google Fonts | servizio o API | external |  |  | The font service both clients link from their index.html. |  | `[{"at": "src/Web/ClientApp/src/index.html:11", "has": "fonts.googleapis.com/css2"}]` |  |  |  | src/Web/ClientApp/src/index.html:11, src/Web/ClientApp-React/index.html:12 |  | provider | web fonts of the pages | stylesheet the browser loads from fonts.googleapis.com |
| Github Actions | servizio o API | external |  |  | The service that runs the four workflows of the repository. |  | `[{"at": ".github/workflows/build.yml:26", "has": "runs-on: ubuntu-latest"}]` |  |  |  | .github/workflows/build.yml:26, .github/workflows/test-templates.yml:14, .github/workflows/release.yml:14, .github/workflows/codeql.yml:21 | github.actions | provider | continuous integration and release | workflows started by pull requests, pushes to main, a published release and a weekly schedule |
| GitHub CodeQL | servizio o API | external |  |  | The code scanning the CodeQL workflow runs. |  | `[{"at": ".github/workflows/codeql.yml:35", "has": "github/codeql-action/init"}]` |  |  |  | .github/workflows/codeql.yml:35 | github.codeql | provider | static security analysis of the code | actions of a workflow that build the solution and upload the analysis |
| NuGet | servizio o API | external |  |  | nuget.org, which holds the package Clean.Architecture.Solution.Template. |  | `[{"at": ".github/workflows/release.yml:76", "has": "https://api.nuget.org/v3/index.json"}]` |  |  |  | .github/workflows/release.yml:76, README.md:26 | nuget | provider | gallery where the template package is published and installed from | package push from the release workflow with a key issued through OIDC |
| Renovate | servizio o API | external |  |  | The bot that proposes dependency updates. |  | `[{"at": "renovate.json:2", "has": "renovate-schema.json"}]` |  |  |  | renovate.json:2 | renovate | provider | dependency update pull requests | reads renovate.json and the manifests on its Monday schedule |

## 4. Flows

### Registration of a user

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Register (Angular), Authentication state (Angular), Register (React), Authentication state (React), Users endpoints, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Register (Angular) | the Register form is submitted |
| controllo dell'interfaccia | Register (React) | the Register form is submitted |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User account | a user is created |
| value shown | Register (Angular) | the page goes to /login, or shows that the registration failed |
| value shown | Register (React) | the page goes to /login, or shows that the registration failed |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Register (Angular) | e-mail and password | attiva | src/Web/ClientApp/src/api-authorization/register/register.component.html:6 | (ngSubmit)="register()" | UseAngular |
| 2 | Register (Angular) | Authentication state (Angular) | e-mail and password | chiama | src/Web/ClientApp/src/api-authorization/register/register.component.ts:34 | this.authService.register(this.email, this.password) | UseAngular |
| 3 | Authentication state (Angular) | Users endpoints | POST /api/Users/register with the e-mail and the password | chiama | src/Web/ClientApp/src/api-authorization/auth.service.ts:31 | this.usersClient.register( | UseAngular |
| 4 | User | Register (React) | e-mail and password | attiva | src/Web/ClientApp-React/src/components/api-authorization/RegisterPage.jsx:44 | onSubmit={handleSubmit} | UseReact |
| 5 | Register (React) | Authentication state (React) | e-mail and password | chiama | src/Web/ClientApp-React/src/components/api-authorization/RegisterPage.jsx:33 | await register(email, password) | UseReact |
| 6 | Authentication state (React) | Users endpoints | POST /api/Users/register with the e-mail and the password | chiama | src/Web/ClientApp-React/src/components/api-authorization/AuthContext.jsx:24 | client.register( | UseReact |
| 7 | Users endpoints | User account | the new user | scrive | src/Web/Endpoints/Users.cs:12 | MapIdentityApi<ApplicationUser> |  |

### Login of a user

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Log in (Angular), Authentication state (Angular), Log in (React), Authentication state (React), Users endpoints, User account, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in (Angular) | the Log in form is submitted |
| controllo dell'interfaccia | Log in (React) | the Log in form is submitted |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser | the identity cookie is kept and sent with the next requests |
| value shown | Log in (Angular) | the page goes to the return URL or /, or shows Invalid email or password |
| value shown | Log in (React) | the page goes to the return URL or /, or shows Invalid email or password |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Log in (Angular) | e-mail and password | attiva | src/Web/ClientApp/src/api-authorization/login/login.component.html:3 | (ngSubmit)="login()" | UseAngular |
| 2 | Log in (Angular) | Authentication state (Angular) | e-mail and password | chiama | src/Web/ClientApp/src/api-authorization/login/login.component.ts:27 | this.authService.login(this.email, this.password) | UseAngular |
| 3 | Authentication state (Angular) | Users endpoints | POST /api/Users/login?useCookies=true with the credentials | chiama | src/Web/ClientApp/src/api-authorization/auth.service.ts:24 | this.usersClient.login(true | UseAngular |
| 4 | User | Log in (React) | e-mail and password | attiva | src/Web/ClientApp-React/src/components/api-authorization/LoginPage.jsx:32 | onSubmit={handleSubmit} | UseReact |
| 5 | Log in (React) | Authentication state (React) | e-mail and password | chiama | src/Web/ClientApp-React/src/components/api-authorization/LoginPage.jsx:16 | await login(email, password) | UseReact |
| 6 | Authentication state (React) | Users endpoints | POST /api/Users/login?useCookies=true with the credentials | chiama | src/Web/ClientApp-React/src/components/api-authorization/AuthContext.jsx:20 | client.login(true | UseReact |
| 7 | User account | Users endpoints | the user and the password hash to check | legge | src/Infrastructure/DependencyInjection.cs:70 | AddEntityFrameworkStores<ApplicationDbContext> |  |
| 8 | Users endpoints | Browser | the identity cookie | trasferisce | src/Infrastructure/DependencyInjection.cs:63 | AddIdentityCookies | client selected (!UseApiOnly); with UseApiOnly the answer is a bearer token |

### Logout of a user

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Navigation menu (Angular), Authentication state (Angular), Navigation menu (React), Authentication state (React), Users endpoints, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation menu (Angular) | the Log out link |
| controllo dell'interfaccia | Navigation menu (React) | the Log out link |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser | the identity cookie is cleared |
| value shown | Navigation menu (Angular) | the page goes to /login and the menu shows Log in and Register |
| value shown | Navigation menu (React) | the page goes to /login and the menu shows Log in and Register |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Navigation menu (Angular) | click on Log out | attiva | src/Web/ClientApp/src/app/nav-menu/nav-menu.component.html:14 | (click)="logout($event)" | UseAngular |
| 2 | Navigation menu (Angular) | Authentication state (Angular) | logout request | chiama | src/Web/ClientApp/src/app/nav-menu/nav-menu.component.ts:19 | this.authService.logout() | UseAngular |
| 3 | Authentication state (Angular) | Users endpoints | POST /api/Users/logout with an empty object | chiama | src/Web/ClientApp/src/api-authorization/auth.service.ts:35 | this.usersClient.logout({}) | UseAngular |
| 4 | User | Navigation menu (React) | click on Log out | attiva | src/Web/ClientApp-React/src/components/NavMenu.jsx:16 | onClick={handleLogout} | UseReact |
| 5 | Navigation menu (React) | Authentication state (React) | logout request | chiama | src/Web/ClientApp-React/src/components/NavMenu.jsx:11 | await logout() | UseReact |
| 6 | Authentication state (React) | Users endpoints | POST /api/Users/logout with an empty object | chiama | src/Web/ClientApp-React/src/components/api-authorization/AuthContext.jsx:27 | client.logout({}) | UseReact |
| 7 | Users endpoints | Browser | the cleared identity cookie | trasferisce | src/Web/Endpoints/Users.cs:23 | signInManager.SignOutAsync() |  |

### Session check of the client

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Authentication state (Angular), Authentication state (React), Users endpoints, Log in (Angular), Log in (React) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Authentication state (Angular) | the application initializer, when the page loads |
| avvio di un processo | Authentication state (React) | the effect of AuthProvider, when the page loads |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Users endpoints | the account info, or 401 |
| value shown | Log in (Angular) | the login page instead of a protected page |
| value shown | Log in (React) | the login page instead of a protected page |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Authentication state (Angular) | Users endpoints | GET /api/Users/manage/info with the cookie | chiama | src/Web/ClientApp/src/api-authorization/auth.service.ts:16 | this.usersClient.infoGET() | UseAngular |
| 2 | Authentication state (Angular) | Log in (Angular) | redirect to /login with the return URL, when the visitor of /weather or /todo is not signed in | attiva | src/Web/ClientApp/src/api-authorization/auth.guard.ts:18 | this.router.navigate(['/login'] | UseAngular |
| 3 | Authentication state (Angular) | Log in (Angular) | redirect to /login with the return URL, when a request other than the account info answers 401 | attiva | src/Web/ClientApp/src/api-authorization/authorize.interceptor.ts:21 | this.router.navigate(['/login'] | UseAngular |
| 4 | Authentication state (React) | Users endpoints | GET /api/Users/manage/info with the cookie | chiama | src/Web/ClientApp-React/src/components/api-authorization/AuthContext.jsx:13 | client.infoGET() | UseReact |
| 5 | Authentication state (React) | Log in (React) | redirect to /login with the return URL, when the visitor of /weather or /todo is not signed in | attiva | src/Web/ClientApp-React/src/components/api-authorization/ProtectedRoute.jsx:9 | <Navigate to="/login" | UseReact |

### Display of the todo lists

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Navigation menu (Angular), Tasks (Angular), Navigation menu (React), Tasks (React), Todo lists endpoints, Todo list, Todo item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation menu (Angular) | the Tasks link |
| controllo dell'interfaccia | Navigation menu (React) | the Tasks link |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Tasks (Angular) | the lists with their items, the colours and the priority levels |
| value shown | Tasks (React) | the lists with their items, the colours and the priority levels |
| value returned | Todo list | the lists read |
| value returned | Todo item | the items read |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Navigation menu (Angular) | click on Tasks | attiva | src/Web/ClientApp/src/app/nav-menu/nav-menu.component.html:10 | [routerLink]="['/todo']" | UseAngular |
| 2 | Navigation menu (Angular) | Tasks (Angular) | navigation to /todo | attiva | src/Web/ClientApp/src/app/app.module.ts:48 | path: 'todo', component: TasksComponent | UseAngular |
| 3 | Tasks (Angular) | Todo lists endpoints | GET /api/TodoLists | chiama | src/Web/ClientApp/src/app/todo/todo.component.ts:44 | this.listsClient.getTodoLists() | UseAngular |
| 4 | User | Navigation menu (React) | click on Tasks | attiva | src/Web/ClientApp-React/src/components/NavMenu.jsx:37 | <Link to="/todo">Tasks</Link> | UseReact |
| 5 | Navigation menu (React) | Tasks (React) | navigation to /todo | attiva | src/Web/ClientApp-React/src/AppRoutes.jsx:24 | <ProtectedRoute><Tasks /></ProtectedRoute> | UseReact |
| 6 | Tasks (React) | Todo lists endpoints | GET /api/TodoLists | chiama | src/Web/ClientApp-React/src/components/Todo.jsx:34 | listsClient.getTodoLists() | UseReact |
| 7 | Todo list | Todo lists endpoints | every list, ordered by title | legge | src/Application/TodoLists/Queries/GetTodos/GetTodos.cs:43 | _context.TodoLists |  |
| 8 | Todo item | Todo lists endpoints | the items of each list, projected with it | legge | src/Application/TodoLists/Queries/GetTodos/TodoListDto.cs:18 | IReadOnlyCollection<TodoItemDto> Items |  |

### Creation of a todo list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tasks (Angular), Tasks (React), Todo lists endpoints, Todo list |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tasks (Angular) | the Create button of the New List dialog, or Enter in its title |
| controllo dell'interfaccia | Tasks (React) | the Create button of the New List dialog, or Enter in its title |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Todo list | a list is added; a title that is empty, too long or not unique is refused |
| value shown | Tasks (Angular) | the new list selected, or the validation message under the title |
| value shown | Tasks (React) | the new list selected, or the validation message under the title |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tasks (Angular) | title and colour in the New List dialog | attiva | src/Web/ClientApp/src/app/todo/todo.component.html:101 | (click)="addList()" | UseAngular |
| 2 | Tasks (Angular) | Todo lists endpoints | POST /api/TodoLists with title and colour | chiama | src/Web/ClientApp/src/app/todo/todo.component.ts:83 | this.listsClient.createTodoList( | UseAngular |
| 3 | User | Tasks (React) | title and colour in the New List dialog | attiva | src/Web/ClientApp-React/src/components/Todo.jsx:339 | onClick={commitNewList} | UseReact |
| 4 | Tasks (React) | Todo lists endpoints | POST /api/TodoLists with title and colour | chiama | src/Web/ClientApp-React/src/components/Todo.jsx:72 | listsClient.createTodoList( | UseReact |
| 5 | Todo list | Todo lists endpoints | whether a list has the same title already | legge | src/Application/TodoLists/Commands/CreateTodoList/CreateTodoListCommandValidator.cs:23 | _context.TodoLists |  |
| 6 | Todo lists endpoints | Todo list | the new list | scrive | src/Application/TodoLists/Commands/CreateTodoList/CreateTodoList.cs:31 | _context.TodoLists.Add(entity) |  |

### Update of a todo list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tasks (Angular), Tasks (React), Todo lists endpoints, Todo list |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tasks (Angular) | the Update button of the List Options dialog, or Enter in its title |
| controllo dell'interfaccia | Tasks (React) | the Update button of the List Options dialog, or Enter in its title |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Todo list | the list has the new title and colour; a title that is empty, too long or not unique is refused, and the pages write the refusal only to the console |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tasks (Angular) | new title and colour in the List Options dialog | attiva | src/Web/ClientApp/src/app/todo/todo.component.html:129 | (click)="updateListOptions()" | UseAngular |
| 2 | Tasks (Angular) | Todo lists endpoints | PUT /api/TodoLists/{id} with title and colour | chiama | src/Web/ClientApp/src/app/todo/todo.component.ts:120 | this.listsClient.updateTodoList( | UseAngular |
| 3 | User | Tasks (React) | new title and colour in the List Options dialog | attiva | src/Web/ClientApp-React/src/components/Todo.jsx:368 | onClick={updateListOptions} | UseReact |
| 4 | Tasks (React) | Todo lists endpoints | PUT /api/TodoLists/{id} with title and colour | chiama | src/Web/ClientApp-React/src/components/Todo.jsx:98 | listsClient.updateTodoList( | UseReact |
| 5 | Todo list | Todo lists endpoints | whether another list has the same title | legge | src/Application/TodoLists/Commands/UpdateTodoList/UpdateTodoListCommandValidator.cs:23 | _context.TodoLists |  |
| 6 | Todo lists endpoints | Todo list | the title and the colour | scrive | src/Application/TodoLists/Commands/UpdateTodoList/UpdateTodoList.cs:31 | entity.Title = request.Title |  |

### Deletion of a todo list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tasks (Angular), Tasks (React), Todo lists endpoints, Todo list |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tasks (Angular) | the Delete button of the confirmation dialog |
| controllo dell'interfaccia | Tasks (React) | the Delete button of the confirmation dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Todo list | the list is deleted |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tasks (Angular) | confirmation in the Delete dialog | attiva | src/Web/ClientApp/src/app/todo/todo.component.html:144 | (click)="deleteListConfirmed()" | UseAngular |
| 2 | Tasks (Angular) | Todo lists endpoints | DELETE /api/TodoLists/{id} | chiama | src/Web/ClientApp/src/app/todo/todo.component.ts:140 | this.listsClient.deleteTodoList(deletedId) | UseAngular |
| 3 | User | Tasks (React) | confirmation in the Delete dialog | attiva | src/Web/ClientApp-React/src/components/Todo.jsx:385 | onClick={deleteListConfirmed} | UseReact |
| 4 | Tasks (React) | Todo lists endpoints | DELETE /api/TodoLists/{id} | chiama | src/Web/ClientApp-React/src/components/Todo.jsx:113 | listsClient.deleteTodoList(selectedList.id) | UseReact |
| 5 | Todo lists endpoints | Todo list | the list removed | scrive | src/Application/TodoLists/Commands/DeleteTodoList/DeleteTodoList.cs:24 | _context.TodoLists.Remove(entity) |  |

### Creation of a todo item

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tasks (Angular), Tasks (React), Todo items endpoints, Todo item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tasks (Angular) | Enter or leaving the New task field |
| controllo dell'interfaccia | Tasks (React) | Enter or leaving the New task field |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Todo item | an item is added to the selected list |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tasks (Angular) | title typed in the New task row | attiva | src/Web/ClientApp/src/app/todo/todo.component.html:61 | (keyup.enter)="commitNewItem()" | UseAngular |
| 2 | Tasks (Angular) | Todo items endpoints | POST /api/TodoItems with the title and the list id | chiama | src/Web/ClientApp/src/app/todo/todo.component.ts:209 | this.itemsClient.createTodoItem( | UseAngular |
| 3 | User | Tasks (React) | title typed in the New task row | attiva | src/Web/ClientApp-React/src/components/Todo.jsx:298 | if (e.key === 'Enter') commitNewItem() | UseReact |
| 4 | Tasks (React) | Todo items endpoints | POST /api/TodoItems with the title and the list id | chiama | src/Web/ClientApp-React/src/components/Todo.jsx:218 | itemsClient.createTodoItem( | UseReact |
| 5 | Todo items endpoints | Todo item | the new item, not done | scrive | src/Application/TodoItems/Commands/CreateTodoItem/CreateTodoItem.cs:31 | _context.TodoItems.Add(entity) |  |

### Update of a todo item

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tasks (Angular), Tasks (React), Todo items endpoints, Todo item, Save interceptors |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tasks (Angular) | the checkbox of an item, or Enter or leaving its title while editing |
| controllo dell'interfaccia | Tasks (React) | the checkbox of an item, or Enter or leaving its title while editing |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Todo item | the item has the new title and done state |
| event emitted | Save interceptors | the completion is written to the log |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tasks (Angular) | the checkbox of an item, or its edited title | attiva | src/Web/ClientApp/src/app/todo/todo.component.html:39 | (change)="updateItem(item)" | UseAngular |
| 2 | Tasks (Angular) | Todo items endpoints | PUT /api/TodoItems/{id} with title and done | chiama | src/Web/ClientApp/src/app/todo/todo.component.ts:254 | this.itemsClient.updateTodoItem( | UseAngular |
| 3 | User | Tasks (React) | the checkbox of an item, or its edited title | attiva | src/Web/ClientApp-React/src/components/Todo.jsx:265 | updateCheckbox(item, e.target.checked) | UseReact |
| 4 | Tasks (React) | Todo items endpoints | PUT /api/TodoItems/{id} with title and done | chiama | src/Web/ClientApp-React/src/components/Todo.jsx:165 | itemsClient.updateTodoItem(item.id, updated) | UseReact |
| 5 | Todo items endpoints | Todo item | the title and whether it is done | scrive | src/Application/TodoItems/Commands/UpdateTodoItem/UpdateTodoItem.cs:31 | entity.Done = request.Done |  |
| 6 | Todo item | Save interceptors | TodoItemCompletedEvent, raised when done becomes true and published at the save | attiva | src/Infrastructure/Data/Interceptors/DispatchDomainEventsInterceptor.cs:48 | _mediator.Publish(domainEvent) |  |

### Update of the details of a todo item

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tasks (Angular), Tasks (React), Todo items endpoints, Todo item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tasks (Angular) | the Update button of the Item Details dialog |
| controllo dell'interfaccia | Tasks (React) | the Update button of the Item Details dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Todo item | the item has the new list, priority and note |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tasks (Angular) | list, priority and note in the Item Details dialog | attiva | src/Web/ClientApp/src/app/todo/todo.component.html:173 | (click)="updateItemDetails()" | UseAngular |
| 2 | Tasks (Angular) | Todo items endpoints | PATCH /api/TodoItems/UpdateDetail/{id} with list id, priority and note | chiama | src/Web/ClientApp/src/app/todo/todo.component.ts:167 | this.itemsClient.updateTodoItemDetail( | UseAngular |
| 3 | User | Tasks (React) | list, priority and note in the Item Details dialog | attiva | src/Web/ClientApp-React/src/components/Todo.jsx:417 | onClick={updateItemDetails} | UseReact |
| 4 | Tasks (React) | Todo items endpoints | PATCH /api/TodoItems/UpdateDetail/{id} with list id, priority and note | chiama | src/Web/ClientApp-React/src/components/Todo.jsx:138 | itemsClient.updateTodoItemDetail( | UseReact |
| 5 | Todo items endpoints | Todo item | the list it belongs to, the priority and the note | scrive | src/Application/TodoItems/Commands/UpdateTodoItemDetail/UpdateTodoItemDetail.cs:33 | entity.ListId = request.ListId |  |

### Deletion of a todo item

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tasks (Angular), Tasks (React), Todo items endpoints, Todo item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tasks (Angular) | the Delete button of the Item Details dialog, or the title of an item confirmed while empty |
| controllo dell'interfaccia | Tasks (React) | the Delete button of the Item Details dialog, or the title of an item confirmed while empty |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Todo item | the item is deleted |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tasks (Angular) | click on Delete in the Item Details dialog, or a title left empty | attiva | src/Web/ClientApp/src/app/todo/todo.component.html:171 | (click)="deleteItem(selectedItem()!)" | UseAngular |
| 2 | Tasks (Angular) | Todo items endpoints | DELETE /api/TodoItems/{id} | chiama | src/Web/ClientApp/src/app/todo/todo.component.ts:277 | this.itemsClient.deleteTodoItem(item.id) | UseAngular |
| 3 | User | Tasks (React) | click on Delete in the Item Details dialog, or a title left empty | attiva | src/Web/ClientApp-React/src/components/Todo.jsx:415 | onClick={() => deleteItem(selectedItem)} | UseReact |
| 4 | Tasks (React) | Todo items endpoints | DELETE /api/TodoItems/{id} | chiama | src/Web/ClientApp-React/src/components/Todo.jsx:155 | itemsClient.deleteTodoItem(item.id) | UseReact |
| 5 | Todo items endpoints | Todo item | the item removed | scrive | src/Application/TodoItems/Commands/DeleteTodoItem/DeleteTodoItem.cs:23 | _context.TodoItems.Remove(entity) |  |

### Display of the weather forecast

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Navigation menu (Angular), Weather (Angular), Navigation menu (React), Weather (React), Weather forecasts endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation menu (Angular) | the Weather link |
| controllo dell'interfaccia | Navigation menu (React) | the Weather link |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Weather forecasts endpoints | five forecasts made at random, read from no store |
| value shown | Weather (Angular) | the table of the forecasts |
| value shown | Weather (React) | the table of the forecasts |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Navigation menu (Angular) | click on Weather | attiva | src/Web/ClientApp/src/app/nav-menu/nav-menu.component.html:9 | [routerLink]="['/weather']" | UseAngular |
| 2 | Navigation menu (Angular) | Weather (Angular) | navigation to /weather | attiva | src/Web/ClientApp/src/app/app.module.ts:47 | path: 'weather', component: WeatherComponent | UseAngular |
| 3 | Weather (Angular) | Weather forecasts endpoints | GET /api/WeatherForecasts | chiama | src/Web/ClientApp/src/app/weather/weather.component.ts:16 | client.getWeatherForecasts() | UseAngular |
| 4 | User | Navigation menu (React) | click on Weather | attiva | src/Web/ClientApp-React/src/components/NavMenu.jsx:36 | <Link to="/weather">Weather</Link> | UseReact |
| 5 | Navigation menu (React) | Weather (React) | navigation to /weather | attiva | src/Web/ClientApp-React/src/AppRoutes.jsx:20 | <ProtectedRoute><Weather /></ProtectedRoute> | UseReact |
| 6 | Weather (React) | Weather forecasts endpoints | GET /api/WeatherForecasts | chiama | src/Web/ClientApp-React/src/components/Weather.jsx:13 | client.getWeatherForecasts() | UseReact |

### Counter increment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Counter (Angular), Counter (React) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Counter (Angular) | the Increment button |
| controllo dell'interfaccia | Counter (React) | the Increment button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Counter (Angular) | the count, kept only in the component, grows by one |
| value shown | Counter (React) | the count, kept only in the component, grows by one |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Counter (Angular) | click on Increment | attiva | src/Web/ClientApp/src/app/counter/counter.component.html:7 | (click)="incrementCounter()" | UseAngular |
| 2 | User | Counter (React) | click on Increment | attiva | src/Web/ClientApp-React/src/components/Counter.jsx:11 | onClick={() => setCount(c => c + 1)} | UseReact |

### Theme switch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Navigation menu (Angular), Navigation menu (React), Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation menu (Angular) | the theme toggle button |
| controllo dell'interfaccia | Navigation menu (React) | the theme toggle button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser | the theme is kept in the local storage and applied to the page, also at the next load |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Navigation menu (Angular) | click on the theme toggle | attiva | src/Web/ClientApp/src/app/theme-toggle/theme-toggle.component.html:1 | (click)="cycle()" | UseAngular |
| 2 | Navigation menu (Angular) | Browser | the theme (auto, light or dark) under the local storage key picoColorScheme | scrive | src/Web/ClientApp/src/app/theme.service.ts:20 | localStorage.setItem(this.STORAGE_KEY, value) | UseAngular |
| 3 | User | Navigation menu (React) | click on the theme toggle | attiva | src/Web/ClientApp-React/src/components/ThemeToggle.jsx:18 | onClick={() => setTheme(next[theme])} | UseReact |
| 4 | Navigation menu (React) | Browser | the theme (auto, light or dark) under the local storage key picoColorScheme | scrive | src/Web/ClientApp-React/src/components/ThemeContext.jsx:22 | localStorage.setItem(STORAGE_KEY, theme) | UseReact |
| 5 | Browser | Navigation menu (Angular) | the theme kept, at the next load | legge | src/Web/ClientApp/src/app/theme.service.ts:12 | localStorage.getItem(this.STORAGE_KEY) | UseAngular |
| 6 | Browser | Navigation menu (React) | the theme kept, at the next load | legge | src/Web/ClientApp-React/src/components/ThemeContext.jsx:13 | localStorage.getItem(STORAGE_KEY) | UseReact |

### Creation of a solution from the template

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, devops |
| nodes | Developer, Solution template, Angular client, React client, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Solution template | dotnet new ca-sln --client-framework [angular\|react\|none] --database [postgresql\|sqlite\|sqlserver] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Angular client | present in the generated solution only with Angular |
| state change | React client | present in the generated solution, as ClientApp, only with React |
| state change | Database | the generated solution has the provider and the connection string of one engine |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Solution template | dotnet new ca-sln with the client framework, the database and the name | attiva | .template.config/template.json:20 | "shortName": "ca-sln" |
| 2 | Solution template | Angular client | kept as src/Web/ClientApp with Angular; excluded with React or None | usa | .template.config/template.json:338 | "src/Web/ClientApp/**" |
| 3 | Solution template | React client | renamed to src/Web/ClientApp with React; excluded with Angular or None | usa | .template.config/template.json:342 | "ClientApp-React": "ClientApp" |
| 4 | Solution template | Database | the appsettings file of the chosen database renamed to appsettings.json, and the code between the matching #if kept | usa | .template.config/template.json:367 | "src/Web/appsettings.PostgreSQL.json": "src/Web/appsettings.json" |

### Scaffolding of a use case

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, devops |
| nodes | Developer, Use case item template, Web API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Use case item template | dotnet new ca-usecase --name … --feature-name … --usecase-type command\|query --return-type …, run in src/Application |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web API | a file with the request record, its empty validator and a handler that throws NotImplementedException is written under the feature's Commands or Queries folder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Use case item template | dotnet new ca-usecase with the name, the feature name, command or query and the return type | attiva | templates/ca-use-case/.template.config/template.json:11 | "shortName": "ca-usecase" |
| 2 | Use case item template | Web API | the new file of the use case, in the namespace of the Application project and the feature | scrive | templates/ca-use-case/.template.config/template.json:22 | "defaultValue": "CleanArchitecture.Application" |

### Secrets from the key vault at start

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Web API, Azure Key Vault |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web API | the start of the Web API with AZURE_KEY_VAULT_ENDPOINT set |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Azure Key Vault | the secrets are part of the configuration of the Web API |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Azure Key Vault | Web API | the secrets of the vault, as configuration values | legge | src/Web/DependencyInjection.cs:44 | builder.Configuration.AddAzureKeyVault( |

### Authorization, validation and logging of a request

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Todo lists endpoints, Todo items endpoints, Weather forecasts endpoints, Request pipeline, Users endpoints, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Todo lists endpoints | any route of /api/TodoLists |
| rotta | Todo items endpoints | any route of /api/TodoItems |
| rotta | Weather forecasts endpoints | GET /api/WeatherForecasts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Request pipeline | the handler runs, or the request ends as a 400, 401, 403 or 404 problem details answer; the request is logged, and logged as slow above 500 ms |
| value returned | Users endpoints | the user name and the result of the policy |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Todo lists endpoints | Request pipeline | the query or command of the list | chiama | src/Web/Endpoints/TodoLists.cs:25 | sender.Send(new GetTodosQuery()) |
| 2 | Todo items endpoints | Request pipeline | the command of the item | chiama | src/Web/Endpoints/TodoItems.cs:25 | sender.Send(command) |
| 3 | Weather forecasts endpoints | Request pipeline | the weather query | chiama | src/Web/Endpoints/WeatherForecasts.cs:19 | sender.Send(new GetWeatherForecastsQuery()) |
| 4 | Users endpoints | Request pipeline | the id of the current user | legge | src/Application/Common/Behaviours/AuthorizationBehaviour.cs:29 | _user.Id == null |
| 5 | Users endpoints | Request pipeline | the name of the current user, for the log | legge | src/Application/Common/Behaviours/LoggingBehaviour.cs:29 | _identityService.GetUserNameAsync(userId) |
| 6 | Request pipeline | Users endpoints | the check of a policy, for a request that names one (none does) | chiama | src/Application/Common/Behaviours/AuthorizationBehaviour.cs:67 | _identityService.AuthorizeAsync(_user.Id, policy) |
| 7 | User account | Users endpoints | the user with that id | legge | src/Infrastructure/Identity/IdentityService.cs:27 | _userManager.FindByIdAsync(userId) |

### Audit stamps on saved entities

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, dati |
| nodes | Save interceptors, Users endpoints, Todo list, Todo item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Save interceptors | every save of the EF Core context |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Todo list | the audit columns of an added or changed list are set |
| state change | Todo item | the audit columns of an added or changed item are set |
| value returned | Users endpoints | the id of the signed-in user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Users endpoints | Save interceptors | the id of the current user | legge | src/Infrastructure/Data/Interceptors/AuditableEntityInterceptor.cs:47 | entry.Entity.CreatedBy = _user.Id |
| 2 | Save interceptors | Todo list | Created, CreatedBy, LastModified and LastModifiedBy | scrive | src/Infrastructure/Data/Interceptors/AuditableEntityInterceptor.cs:50 | entry.Entity.LastModifiedBy = _user.Id |
| 3 | Save interceptors | Todo item | Created, CreatedBy, LastModified and LastModifiedBy | scrive | src/Infrastructure/Data/Interceptors/AuditableEntityInterceptor.cs:40 | Entries<BaseAuditableEntity>() |

### Database creation and seed at start

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Database initialiser, Database, Role, User account, Todo list, Todo item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Database initialiser | the start of the Web API in the Development environment |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Database | an empty database with the current model: what was there is lost at every start |
| state change | Role | the Administrator role exists |
| state change | User account | the administrator account exists |
| state change | Todo list | one list is there |
| state change | Todo item | four items are there |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database initialiser | Database | the database deleted and created again from the model | scrive | src/Infrastructure/Data/ApplicationDbContextInitialiser.cs:46 | _context.Database.EnsureCreatedAsync() |
| 2 | Database initialiser | Role | the Administrator role | scrive | src/Infrastructure/Data/ApplicationDbContextInitialiser.cs:75 | _roleManager.CreateAsync(administratorRole) |
| 3 | Database initialiser | User account | the administrator account, in the Administrator role | scrive | src/Infrastructure/Data/ApplicationDbContextInitialiser.cs:83 | _userManager.CreateAsync(administrator |
| 4 | Database initialiser | Todo list | the list Tasks | scrive | src/Infrastructure/Data/ApplicationDbContextInitialiser.cs:94 | _context.TodoLists.Add(new TodoList |
| 5 | Database initialiser | Todo item | four items of the list | scrive | src/Infrastructure/Data/ApplicationDbContextInitialiser.cs:100 | new TodoItem { Title = "Make a todo list |

### Telemetry export

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Telemetry, .NET Aspire dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Telemetry | the start of the Web API with OTEL_EXPORTER_OTLP_ENDPOINT set |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | .NET Aspire dashboard | the logs, traces and metrics of the Web API |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Telemetry | .NET Aspire dashboard | logs, metrics and traces over OTLP | trasferisce | src/ServiceDefaults/Extensions.cs:79 | UseOtlpExporter() |

### Local run of the whole system

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, App host, Postgres, Microsoft SQL Server, SQLite, Web API, Angular client, React client, .NET Aspire dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | App host | aspire run, or dotnet run --project src/AppHost |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web API | listening, with the database ready |
| state change | Postgres | a container is running |
| state change | Microsoft SQL Server | a container is running |
| state change | SQLite | the database file is there |
| value shown | .NET Aspire dashboard | the addresses and the logs of the resources |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | App host | aspire run, or dotnet run on the app host project | attiva | aspire.config.json:3 | src/AppHost/AppHost.csproj |  |
| 2 | App host | Postgres | the server dbserver as a persistent container, with the database CleanArchitectureDb | attiva | src/AppHost/Program.cs:9 | AddAzurePostgresFlexibleServer(Services.DatabaseServer) | UsePostgreSQL |
| 3 | App host | Microsoft SQL Server | the server dbserver as a persistent container, with the database CleanArchitectureDb | attiva | src/AppHost/Program.cs:16 | AddAzureSqlServer(Services.DatabaseServer) | UseSqlServer |
| 4 | App host | SQLite | the SQLite resource CleanArchitectureDb | attiva | src/AppHost/Program.cs:22 | AddSqlite(Services.Database) | UseSqlite |
| 5 | App host | Web API | the start of the project webapi, with the connection string of the database and ASPNETCORE_ENVIRONMENT | attiva | src/AppHost/Program.cs:25 | AddProject<Projects.Web>(Services.WebApi) |  |
| 6 | App host | Angular client | npm run start in src/Web/ClientApp, with PORT and the address of webapi | attiva | src/AppHost/Program.cs:39 | AddJavaScriptApp(Services.WebFrontend, "./../Web/ClientApp") | UseAngular, in run mode |
| 7 | App host | React client | npm run start in src/Web/ClientApp (the renamed React folder), with PORT and the address of webapi | attiva | src/AppHost/Program.cs:40 | WithRunScript("start") | UseReact, in run mode |
| 8 | Angular client | Web API | the requests under /api, /openapi and /scalar, proxied by the dev server | chiama | src/Web/ClientApp/proxy.conf.js:16 | target: target | UseAngular |
| 9 | React client | Web API | the requests under /api, /openapi and /scalar, proxied by the dev server | chiama | src/Web/ClientApp-React/vite.config.ts:19 | '/api': proxyOptions | UseReact |
| 10 | App host | .NET Aspire dashboard | the resources and the OTLP endpoint of the dashboard | usa | src/AppHost/Properties/launchSettings.json:12 | DOTNET_DASHBOARD_OTLP_ENDPOINT_URL |  |

### Deployment to Azure Container Apps

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, App host, Web API, Azure Container Apps, Postgres, Microsoft SQL Server, Angular client, React client, Static files and SPA fallback |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | App host | a publish or deploy run of the app host (outside run mode the front end is not a resource of its own) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Azure Container Apps | the Web API is deployed to the container app environment |
| state change | Postgres | the Azure server and its database exist, with UsePostgreSQL |
| state change | Microsoft SQL Server | the Azure server and its database exist, with UseSqlServer |
| state change | Static files and SPA fallback | the published Web API serves the built client |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | App host | the publish or deploy of the app host (the manifest launch profile writes aspire-manifest.json) | attiva | src/AppHost/Properties/launchSettings.json:31 | --publisher manifest --output-path aspire-manifest.json |  |
| 2 | App host | Azure Container Apps | the container app environment aca-env and the resources placed in it | usa | src/AppHost/Program.cs:5 | AddAzureContainerAppEnvironment("aca-env") |  |
| 3 | App host | Web API | the Web project published as a container app | usa | src/AppHost/Program.cs:25 | AddProject<Projects.Web>(Services.WebApi) |  |
| 4 | App host | Postgres | the Azure flexible server dbserver with its database, outside the run mode that replaces it with a container | usa | src/AppHost/Program.cs:9 | AddAzurePostgresFlexibleServer(Services.DatabaseServer) | UsePostgreSQL |
| 5 | App host | Microsoft SQL Server | the Azure SQL server dbserver with its database, outside the run mode that replaces it with a container | usa | src/AppHost/Program.cs:16 | AddAzureSqlServer(Services.DatabaseServer) | UseSqlServer |
| 6 | Web API | Angular client | npm install and production build during dotnet publish (target PublishRunWebpack) | attiva | src/Web/Web.csproj:44 | npm run build -- --configuration production | UseAngular |
| 7 | Web API | React client | npm install and production build during dotnet publish (target PublishRunWebpack) | attiva | src/Web/Web.csproj:46 | Command="npm run build" Condition= | UseReact |
| 8 | Angular client | Static files and SPA fallback | the production build (dist/browser), copied to wwwroot when the Web project is published | trasferisce | src/Web/Web.csproj:51 | $(SpaRoot)dist\browser\** | UseAngular |
| 9 | React client | Static files and SPA fallback | the production build (build), copied to wwwroot when the Web project is published | trasferisce | src/Web/Web.csproj:53 | $(SpaRoot)build\** | UseReact |

### Generation of the API client

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Web API, Angular client, Generated API client (Angular), React client, Generated API client (React) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Web API | the build of the Web project, which writes the OpenAPI document (OpenApiDocumentsDirectory in Web.csproj) |
| comando | Angular client | npm run generate-api, run before start and build |
| comando | React client | npm run generate-api, run before start and build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated API client (Angular) | web-api-client.ts is written |
| state change | Generated API client (React) | web-api-client.ts is written |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Web API | Angular client | the OpenAPI document wwwroot/openapi/v1.json, written when the Web project is built | trasferisce | src/Web/ClientApp/nswag.json:7 | ../wwwroot/openapi/v1.json | UseAngular |
| 2 | Angular client | Generated API client (Angular) | the TypeScript client classes, with the Angular template | scrive | src/Web/ClientApp/nswag.json:72 | src/app/web-api-client.ts | UseAngular |
| 3 | Web API | React client | the OpenAPI document wwwroot/openapi/v1.json, written when the Web project is built | trasferisce | src/Web/ClientApp-React/nswag.json:7 | ../wwwroot/openapi/v1.json | UseReact |
| 4 | React client | Generated API client (React) | the TypeScript client classes, with the Fetch template | scrive | src/Web/ClientApp-React/nswag.json:72 | src/web-api-client.ts | UseReact |

### Build and test on a pull request

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Build and CI scripts, Tests, Acceptance tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a pull request to main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Tests | the result of every test project |
| state change | Acceptance tests | Chromium is there for the acceptance tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build and CI scripts | a pull request to main (or a call from another workflow) | attiva | .github/workflows/build.yml:4 | pull_request: |
| 2 | Build and CI scripts | Acceptance tests | the Chromium browser, installed with the Playwright script of the built test project | usa | .github/workflows/build.yml:62 | playwright.ps1 install --with-deps chromium |
| 3 | Build and CI scripts | Tests | dotnet test of the built solution | attiva | .github/workflows/build.yml:66 | dotnet test --no-build --configuration Release |

### Test of every template combination

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Developer, Build and CI scripts, Solution template, Tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a push to main, or workflow_dispatch |
| comando | Developer | build/test.ps1 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Tests | one result per combination |
| value returned | Solution template | nine generated solutions, thrown away after the run |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build and CI scripts | a push to main, or a manual start | attiva | .github/workflows/test-templates.yml:4 | push: |
| 2 | Developer | Build and CI scripts | build/test.ps1, with the client frameworks and the databases to try | attiva | build/test.ps1:2 | [string[]]$ClientFramework = @("angular", "react", "none") |
| 3 | Build and CI scripts | Solution template | the template installed from the checkout, then one solution generated for each of the nine client and database pairs | attiva | .github/workflows/test-templates.yml:52 | dotnet new ca-sln |
| 4 | Build and CI scripts | Tests | the generated solution built, its client built and its tests run | attiva | .github/workflows/test-templates.yml:77 | dotnet test --no-build --configuration Release |

### Release of the template package

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Build and CI scripts, Solution template, NuGet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a release is published |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | NuGet | a new version of the template package is on nuget.org |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build and CI scripts | a release published on GitHub, whose tag gives the version | attiva | .github/workflows/release.yml:5 | types: [published] |
| 2 | Build and CI scripts | Solution template | the version written in template.json, the release notes written in the nuspec, then nuget pack | scrive | .github/workflows/release.yml:56 | nuget pack CleanArchitecture.nuspec |
| 3 | Build and CI scripts | NuGet | the package Clean.Architecture.Solution.Template | trasferisce | .github/workflows/release.yml:76 | dotnet nuget push *.nupkg |

### Code scanning

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Github Actions, Build and CI scripts, GitHub CodeQL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | cron 00 0 * * 1 |
| evento del repository | Github Actions | a push to main or a pull request to main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | GitHub CodeQL | the security alerts of the repository |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build and CI scripts | every Monday at 00:00 UTC, a push to main or a pull request to main | attiva | .github/workflows/codeql.yml:16 | cron: '00 0 * * 1' |
| 2 | Build and CI scripts | GitHub CodeQL | the database of the autobuilt solution and its analysis | trasferisce | .github/workflows/codeql.yml:44 | github/codeql-action/analyze |

### Dependency updates

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Renovate, Build and CI scripts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Renovate | on Monday, Australia/Brisbane time |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Build and CI scripts | Directory.Packages.props, the package.json files and the workflows have newer versions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Renovate | Build and CI scripts | pull requests that raise the NuGet, npm and GitHub Actions versions, grouped as renovate.json says; minor and patch ones merge by themselves | scrive | renovate.json:12 | "schedule": ["on monday"] |

### Acceptance test of the pages

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Acceptance tests, App host, Browser, Home (Angular), Counter (Angular), Log in (Angular), Weather (Angular), Home (React), Counter (React), Log in (React), Weather (React) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Acceptance tests | dotnet test, on the solution or on tests/Web.AcceptanceTests |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App host | the system runs for the length of the test run |
| state change | Browser | one browser context per feature |
| value shown | Home (Angular) | the heading is checked |
| value shown | Counter (Angular) | the count is checked before and after the click |
| value shown | Log in (Angular) | Log out appears, or the error with wrong credentials |
| value shown | Weather (Angular) | the table has five rows |
| value shown | Home (React) | the heading is checked |
| value shown | Counter (React) | the count is checked before and after the click |
| value shown | Log in (React) | Log out appears, or the error with wrong credentials |
| value shown | Weather (React) | the table has five rows |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Acceptance tests | App host | the whole distributed application started in the test process, until webapi and webfrontend are healthy | attiva | tests/Web.AcceptanceTests/AspireSetup.cs:20 | CreateAsync<Projects.AppHost> |  |
| 2 | Acceptance tests | Browser | a Chromium instance, headless unless a debugger is attached | usa | tests/Web.AcceptanceTests/PlaywrightSetup.cs:20 | _playwright.Chromium.LaunchAsync |  |
| 3 | Acceptance tests | Home (Angular) | a visit of the address of webfrontend, and the heading Welcome | attiva | tests/Web.AcceptanceTests/Pages/HomePage.cs:5 | PagePath => BaseUrl | UseAngular |
| 4 | Acceptance tests | Counter (Angular) | a visit of /counter and a click on Increment | attiva | tests/Web.AcceptanceTests/Pages/CounterPage.cs:5 | {BaseUrl}/counter | UseAngular |
| 5 | Acceptance tests | Log in (Angular) | the seeded administrator's credentials, and wrong ones | attiva | tests/Web.AcceptanceTests/Pages/LoginPage.cs:5 | {BaseUrl}/login | UseAngular |
| 6 | Acceptance tests | Weather (Angular) | a visit of /weather after signing in, and the five rows of the table | attiva | tests/Web.AcceptanceTests/Pages/WeatherPage.cs:5 | {BaseUrl}/weather | UseAngular |
| 7 | Acceptance tests | Home (React) | a visit of the address of webfrontend, and the heading Welcome | attiva | tests/Web.AcceptanceTests/Pages/HomePage.cs:8 | Page.Locator("h1") | UseReact |
| 8 | Acceptance tests | Counter (React) | a visit of /counter and a click on Increment | attiva | tests/Web.AcceptanceTests/Pages/CounterPage.cs:14 | button:has-text('Increment') | UseReact |
| 9 | Acceptance tests | Log in (React) | the seeded administrator's credentials, and wrong ones | attiva | tests/Web.AcceptanceTests/Pages/LoginPage.cs:14 | button[type='submit'] | UseReact |
| 10 | Acceptance tests | Weather (React) | a visit of /weather after signing in, and the five rows of the table | attiva | tests/Web.AcceptanceTests/Pages/WeatherPage.cs:14 | tbody tr | UseReact |

### Functional test of the use cases

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Functional tests, Database, Web API, Request pipeline, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Functional tests | dotnet test, on the solution or on tests/Application.FunctionalTests |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Request pipeline | the result or the exception each test asserts |
| state change | Database | the rows each test writes, removed before the next |
| state change | Web API | an in-process host for the length of the run |
| state change | User account | a test user per test that needs one |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Functional tests | Database | the database resource of the test app host, started and waited for | attiva | tests/Application.FunctionalTests/FunctionalTestSetup.cs:21 | CreateAsync<Projects.TestAppHost> |
| 2 | Functional tests | Database | its tables emptied before each test | scrive | tests/Application.FunctionalTests/Infrastructure/DatabaseResetter.cs:43 | _respawner.ResetAsync(_connection) |
| 3 | Functional tests | Web API | the Web API hosted in the test process, with the connection string of the test database and a mocked current user | usa | tests/Application.FunctionalTests/Infrastructure/WebApiFactory.cs:15 | UseSetting("ConnectionStrings:CleanArchitectureDb", connectionString) |
| 4 | Functional tests | Request pipeline | the seven commands and the query of the to-do lists and items, sent through MediatR | chiama | tests/Application.FunctionalTests/Infrastructure/TestApp.cs:22 | mediator.Send(request) |
| 5 | Functional tests | User account | the test users the tests run as | scrive | tests/Application.FunctionalTests/Infrastructure/TestApp.cs:56 | userManager.CreateAsync(user, password) |

### Names of the Aspire resources

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | App host, Angular client, React client, Database, Acceptance tests, Functional tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | App host | a change of a constant of src/Shared/Services.cs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Angular client | the proxy finds the API only while the name stays webapi |
| state change | React client | the proxy finds the API only while the name stays webapi |
| state change | Acceptance tests | the tests find the front end by its name |
| state change | Functional tests | the tests override the connection string by its key |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App host | Angular client | the resource name webapi, inside the name of the variable that carries its address | stessa informazione | src/Web/ClientApp/proxy.conf.js:4 | services__webapi__https__0 |
| 2 | App host | React client | the resource name webapi, inside the name of the variable that carries its address | stessa informazione | src/Web/ClientApp-React/vite.config.ts:5 | services__webapi__https__0 |
| 3 | App host | Database | the name CleanArchitectureDb: the Aspire resource, the connection string and the key of appsettings.json | stessa informazione | src/Web/appsettings.json:3 | "CleanArchitectureDb" |
| 4 | App host | Acceptance tests | the resource names webapi and webfrontend the tests wait for and address | stessa informazione | tests/Web.AcceptanceTests/Pages/BasePage.cs:5 | GetEndpoint(Services.WebFrontend) |
| 5 | Database | Functional tests | the configuration key ConnectionStrings:CleanArchitectureDb, written as text | stessa informazione | tests/Application.FunctionalTests/Infrastructure/WebApiFactory.cs:15 | ConnectionStrings:CleanArchitectureDb |

### Maximum length of a title

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Tasks (Angular), Tasks (React), Todo lists endpoints, Todo items endpoints, Todo list, Todo item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Todo lists endpoints | MaximumLength(200) in the validators of the list commands |
| cambio di un dato | Todo items endpoints | MaximumLength(200) in the validators of CreateTodoItemCommand and UpdateTodoItemCommand |
| cambio di un dato | Tasks (Angular) | maxlength of the title inputs |
| cambio di un dato | Tasks (React) | maxLength of the title inputs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Todo list | the column Title holds at most 200 characters |
| state change | Todo item | the column Title holds at most 200 characters |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Tasks (Angular) | Todo lists endpoints | 200 characters for the title of a list: the input and the validator | stessa informazione | src/Web/ClientApp/src/app/todo/todo.component.html:85 | maxlength="200" | UseAngular |
| 2 | Tasks (Angular) | Todo items endpoints | 200 characters for the title of an item: the input and the validator | stessa informazione | src/Web/ClientApp/src/app/todo/todo.component.html:64 | maxlength="200" | UseAngular |
| 3 | Tasks (React) | Todo lists endpoints | 200 characters for the title of a list: the input and the validator | stessa informazione | src/Web/ClientApp-React/src/components/Todo.jsx:327 | maxLength={200} | UseReact |
| 4 | Tasks (React) | Todo items endpoints | 200 characters for the title of an item: the input and the validator | stessa informazione | src/Web/ClientApp-React/src/components/Todo.jsx:305 | maxLength={200} | UseReact |
| 5 | Todo lists endpoints | Todo list | 200 characters: the validator of the command and the column | stessa informazione | src/Infrastructure/Data/Configurations/TodoListConfiguration.cs:12 | HasMaxLength(200) |  |
| 6 | Todo items endpoints | Todo item | 200 characters: the validator of the command and the column | stessa informazione | src/Infrastructure/Data/Configurations/TodoItemConfiguration.cs:12 | HasMaxLength(200) |  |

### Seeded administrator account

| field | value |
| --- | --- |
| area | accesso e identità |
| types | dati |
| nodes | Database initialiser, Acceptance tests, Web API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Database initialiser | the account created at src/Infrastructure/Data/ApplicationDbContextInitialiser.cs:79 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Acceptance tests | the Login and Weather features sign in only while the two copies agree |
| state change | Web API | the request files sign in only while the copies agree |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database initialiser | Acceptance tests | the e-mail and the password of the seeded administrator, written again in the steps that sign in | stessa informazione | tests/Web.AcceptanceTests/StepDefinitions/LoginStepDefinitions.cs:28 | loginPage.SetEmail("administrator@localhost") |
| 2 | Database initialiser | Web API | the same e-mail and password, written again as variables of the request files | stessa informazione | src/Web/Web-webapi.http:4 | @Email=administrator@localhost |

### Consultation of the API reference

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Developer, App host, Scalar API Reference, Static files and SPA fallback |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Scalar API Reference | GET /scalar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Scalar API Reference | the endpoints of the OpenAPI document, with the summaries the transformers add |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Scalar API Reference | the address /scalar, opened by the launch profile of the Web project | attiva | src/Web/Properties/launchSettings.json:8 | "launchUrl": "scalar" |  |
| 2 | App host | Scalar API Reference | the link Scalar API Reference on the resource webapi of the dashboard | attiva | src/AppHost/Program.cs:33 | url.Url = "/scalar" |  |
| 3 | Static files and SPA fallback | Scalar API Reference | redirect from / to /scalar | attiva | src/Web/Program.cs:41 | Results.Redirect("/scalar") | UseApiOnly |

### Delivery of the built client

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Static files and SPA fallback |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Static files and SPA fallback | GET of a path outside the API |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Browser | the client, which then routes the path by itself |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Static files and SPA fallback | the request of a page or of one of its files | chiama | src/Web/Program.cs:33 | app.UseFileServer() | !UseApiOnly, published Web API |
| 2 | Static files and SPA fallback | Browser | index.html for every path that no file and no endpoint answers | trasferisce | src/Web/Program.cs:48 | app.MapFallbackToFile("index.html") | !UseApiOnly, published Web API |

### Loading of the web fonts

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Angular client, React client, Google Fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Angular client | the page loads |
| avvio di un processo | React client | the page loads |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Google Fonts | the stylesheet and the font files |

**Steps**

| # | from | to | data | kind | cite | has | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Google Fonts | Angular client | the stylesheet of Inter, JetBrains Mono and Outfit | legge | src/Web/ClientApp/src/index.html:11 | fonts.googleapis.com/css2 | UseAngular |
| 2 | Google Fonts | React client | the stylesheet of Inter, JetBrains Mono and Outfit | legge | src/Web/ClientApp-React/index.html:12 | fonts.googleapis.com/css2 | UseReact |

### Local build and test of the solution

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build and CI scripts, Web API, Angular client, React client, Tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build and CI scripts | build/build.ps1 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web API | the solution is built |
| state change | Angular client | its dependencies are installed and it is built |
| state change | React client | its dependencies are installed and it is built |
| value returned | Tests | the result of the tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build and CI scripts | build/build.ps1, with the target (Default or Basic) and the configuration | attiva | build/build.ps1:2 | [string]$Target = "Default" |
| 2 | Build and CI scripts | Web API | dotnet build of the whole solution | attiva | build/build.ps1:12 | dotnet build $solution |
| 3 | Build and CI scripts | Angular client | npm ci and npm run build in src/Web/ClientApp | attiva | build/build.ps1:22 | npm run build |
| 4 | Build and CI scripts | React client | npm ci and npm run build in src/Web/ClientApp-React | attiva | build/build.ps1:9 | ./src/Web/ClientApp-React |
| 5 | Build and CI scripts | Tests | dotnet test of the solution, or, with the target Basic, of every test project but the acceptance tests | attiva | build/build.ps1:39 | dotnet test $solution --no-build |

### Local packing of the template

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build and CI scripts, Solution template |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build and CI scripts | build/repack.ps1 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Solution template | dotnet new ca-sln and ca-usecase come from the checkout on this machine |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build and CI scripts | build/repack.ps1 | attiva | build/repack.ps1:4 | Clean.Architecture.Solution.Template.0.0.0.nupkg |
| 2 | Build and CI scripts | Solution template | the template packed into a NuGet package | usa | build/repack.ps1:10 | nuget pack "CleanArchitecture.nuspec" |
| 3 | Build and CI scripts | Solution template | the package installed as a dotnet new template in place of the one installed before | attiva | build/repack.ps1:11 | dotnet new install $pkg --force |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| dotnet-solution | . | CleanArchitecture.slnx |
| nuget-package | . | CleanArchitecture.nuspec |
| dotnet-template | . | .template.config/template.json |
| dotnet-template | templates/ca-use-case | templates/ca-use-case/.template.config/template.json |
| dotnet-project | src/AppHost | src/AppHost/AppHost.csproj |
| dotnet-project | src/ServiceDefaults | src/ServiceDefaults/ServiceDefaults.csproj |
| dotnet-project | src/Application | src/Application/Application.csproj |
| dotnet-project | src/Domain | src/Domain/Domain.csproj |
| dotnet-project | src/Infrastructure | src/Infrastructure/Infrastructure.csproj |
| dotnet-project | src/Shared | src/Shared/Shared.csproj |
| dotnet-project | src/Web | src/Web/Web.csproj |
| npm-package | src/Web/ClientApp | src/Web/ClientApp/package.json |
| npm-package | src/Web/ClientApp-React | src/Web/ClientApp-React/package.json |
| dotnet-project | tests/Application.FunctionalTests | tests/Application.FunctionalTests/Application.FunctionalTests.csproj |
| dotnet-project | tests/TestAppHost | tests/TestAppHost/TestAppHost.csproj |
| dotnet-project | tests/Application.UnitTests | tests/Application.UnitTests/Application.UnitTests.csproj |
| dotnet-project | tests/Domain.UnitTests | tests/Domain.UnitTests/Domain.UnitTests.csproj |
| dotnet-project | tests/Infrastructure.IntegrationTests | tests/Infrastructure.IntegrationTests/Infrastructure.IntegrationTests.csproj |
| dotnet-project | tests/Web.AcceptanceTests | tests/Web.AcceptanceTests/Web.AcceptanceTests.csproj |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | what | lockfile | languages | toolchains | technologies | description | assembly | libraries | declared_name | when | workspace_project |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Clean.Architecture.Solution.Template | support | config |  | no | . | nuget | CleanArchitecture.nuspec | the NuGet package of the dotnet new templates ca-sln (.template.config/template.json) and ca-usecase (templates/ca-use-case); no build of its own beyond the packing |  | csharp, powershell | `[{"tool": "dotnet", "version": "10.0.x", "declared_in": ".github/workflows/release.yml:67"}]` | dotnet, nuget | NuGet manifest that packs the repository as the dotnet new templates ca-sln and ca-usecase. |  |  |  |  |  |
| CleanArchitecture | support | workspace |  | no | . | dotnet | CleanArchitecture.slnx | virtual root: the solution of the thirteen .NET projects, with central package versions in Directory.Packages.props |  |  | `[{"tool": "dotnet", "version": "10.0.100, rollForward latestMajor", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net10.0", "declared_in": "Directory.Build.props:4"}, {"tool": "node", "version": "26.x", "declared_in": ".github/workflows/build.yml:44"}]` | dotnet | Solution that groups the thirteen .NET projects, with central package versions. |  |  |  |  |  |
| AppHost | module | service |  | yes | src/AppHost | dotnet | src/AppHost/AppHost.csproj |  |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Directory.Build.props:4"}, {"tool": "Aspire.AppHost.Sdk", "version": "13.6.5", "declared_in": "src/AppHost/AppHost.csproj:1"}]` | dotnet-aspire, azure.containerapps, azure.postgres, postgresql, azure.sql, microsoft-sql-server, sqlite, dotnet | Aspire app host that starts the database, the Web API and the client, and describes their Azure deployment. | CleanArchitecture.AppHost |  |  |  |  |
| ServiceDefaults | module | library |  | no | src/ServiceDefaults | dotnet | src/ServiceDefaults/ServiceDefaults.csproj |  |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Directory.Build.props:4"}]` | aspnetcore, dotnet-aspire, opentelemetry, dotnet | Aspire service defaults: OpenTelemetry, health checks, service discovery and resilience for the Web project. | CleanArchitecture.ServiceDefaults |  |  |  |  |
| Application | module | library |  | no | src/Application | dotnet | src/Application/Application.csproj |  |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Directory.Build.props:4"}]` | entity-framework-core, dotnet | Application layer: MediatR commands, queries, validators and mappings of the todo lists and items. | CleanArchitecture.Application | MediatR, AutoMapper, FluentValidation, Ardalis.GuardClauses |  |  |  |
| Domain | module | library |  | no | src/Domain | dotnet | src/Domain/Domain.csproj |  |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Directory.Build.props:4"}]` | dotnet | Domain layer: entities, value objects, enums and domain events of the todo lists. | CleanArchitecture.Domain | MediatR.Contracts |  |  |  |
| Infrastructure | module | library |  | no | src/Infrastructure | dotnet | src/Infrastructure/Infrastructure.csproj |  |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Directory.Build.props:4"}]` | entity-framework-core, aspnetcore, dotnet-aspire, postgresql, microsoft-sql-server, sqlite, dotnet | Infrastructure layer: Entity Framework Core persistence, ASP.NET Core Identity and the database initialiser. | CleanArchitecture.Infrastructure | ASP.NET Core Identity |  |  |  |
| Shared | module | library |  | no | src/Shared | dotnet | src/Shared/Shared.csproj |  |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "src/Shared/Shared.csproj:9"}]` | dotnet | Constants of service and resource names shared by the hosts, Infrastructure and the tests. | CleanArchitecture.Shared |  |  |  |  |
| Web | module | service |  | yes | src/Web | dotnet | src/Web/Web.csproj |  |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Directory.Build.props:4"}]` | aspnetcore, entity-framework-core, openapi, azure.keyvault, azure, dotnet | ASP.NET Core Web API with minimal-API endpoints, Identity and the Scalar API reference, that serves the built SPA client once published. | CleanArchitecture.Web | Scalar.AspNetCore, Microsoft.AspNetCore.OpenApi, ASP.NET Core Identity, Azure.Identity, Azure.Extensions.AspNetCore.Configuration.Secrets |  |  |  |
|  | module | app | web | yes | src/Web/ClientApp | npm | src/Web/ClientApp/package.json |  | src/Web/ClientApp/package-lock.json | typescript, javascript, markup, scss | `[{"tool": "node", "version": "26.x", "declared_in": ".github/workflows/build.yml:44"}, {"tool": "typescript", "version": "~6.0.3", "declared_in": "src/Web/ClientApp/package.json:39"}]` | angular, vitest, pico-css, scss, typescript, lucideicons | Angular client of the todo app, with the API client generated by NSwag. |  | nswag, rxjs, zone.js, run-script-os, jsdom | cleanarchitecture.web | UseAngular | CleanArchitecture.Web in src/Web/ClientApp/angular.json |
|  | module | app | web | yes | src/Web/ClientApp-React | npm | src/Web/ClientApp-React/package.json |  | src/Web/ClientApp-React/package-lock.json | javascript, typescript, markup, scss | `[{"tool": "node", "version": "26.x", "declared_in": ".github/workflows/build.yml:44"}, {"tool": "typescript", "version": "~7.0.0", "declared_in": "src/Web/ClientApp-React/package.json:24"}]` | react, react-dom, reactrouterdom, vite, pico-css, scss, eslint, typescript, lucideicons | React and Vite client of the todo app, with the API client generated by NSwag, used when the template is generated with React. |  | nswag, sass | cleanarchitecture.web | UseReact; the folder is renamed src/Web/ClientApp in the generated solution |  |
| Application.FunctionalTests | support | test |  | no | tests/Application.FunctionalTests | dotnet | tests/Application.FunctionalTests/Application.FunctionalTests.csproj |  |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Directory.Build.props:4"}]` | nunit, dotnet-aspire, aspnetcore, entity-framework-core, postgresql, microsoft-sql-server, sqlite, dotnet | NUnit functional tests that run the application's commands and queries against a real database through the Web host. | CleanArchitecture.Application.FunctionalTests | Microsoft.AspNetCore.Mvc.Testing, Moq, Respawn, Shouldly, System.IdentityModel.Tokens.Jwt |  |  |  |
| TestAppHost | support | test |  | no | tests/TestAppHost | dotnet | tests/TestAppHost/TestAppHost.csproj |  |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Directory.Build.props:4"}, {"tool": "Aspire.AppHost.Sdk", "version": "13.6.5", "declared_in": "tests/TestAppHost/TestAppHost.csproj:1"}]` | dotnet-aspire, azure.postgres, postgresql, azure.sql, microsoft-sql-server, sqlite, dotnet | Aspire app host that provides the database for the functional tests. | CleanArchitecture.TestAppHost |  |  |  |  |
| Application.UnitTests | support | test |  | no | tests/Application.UnitTests | dotnet | tests/Application.UnitTests/Application.UnitTests.csproj |  |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Directory.Build.props:4"}]` | nunit, azure, dotnet | NUnit unit tests of the application layer's behaviours, exceptions and mappings. | CleanArchitecture.Application.UnitTests | Moq, Shouldly, Azure.Identity |  |  |  |
| Domain.UnitTests | support | test |  | no | tests/Domain.UnitTests | dotnet | tests/Domain.UnitTests/Domain.UnitTests.csproj |  |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Directory.Build.props:4"}]` | nunit, dotnet | NUnit unit tests of the domain's value objects. | CleanArchitecture.Domain.UnitTests | Shouldly |  |  |  |
| Infrastructure.IntegrationTests | support | test |  | no | tests/Infrastructure.IntegrationTests | dotnet | tests/Infrastructure.IntegrationTests/Infrastructure.IntegrationTests.csproj | an empty test project: one global using and no project reference |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Directory.Build.props:4"}]` | nunit, dotnet | Empty NUnit test project reserved for infrastructure integration tests. | CleanArchitecture.Infrastructure.IntegrationTests |  |  |  |  |
| Web.AcceptanceTests | support | test |  | no | tests/Web.AcceptanceTests | dotnet | tests/Web.AcceptanceTests/Web.AcceptanceTests.csproj |  |  | csharp, gherkin | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "Directory.Build.props:4"}]` | nunit, playwright, reqnroll, dotnet-aspire, dotnet | Reqnroll and Playwright acceptance tests that start the app host and drive the client in Chromium. | CleanArchitecture.Web.AcceptanceTests | Shouldly |  | !UseApiOnly |  |

## 7. Edges between modules

| kind | from | to | declared_in | at | via | when |
| --- | --- | --- | --- | --- | --- | --- |
| project-reference | AppHost | Shared |  | src/AppHost/AppHost.csproj:25 | project reference |  |
| project-reference | AppHost | Web |  | src/AppHost/AppHost.csproj:26 | project reference |  |
| project-reference | Application | Domain |  | src/Application/Application.csproj:18 | project reference |  |
| project-reference | Infrastructure | Application |  | src/Infrastructure/Infrastructure.csproj:27 | project reference |  |
| project-reference | Infrastructure | Shared |  | src/Infrastructure/Infrastructure.csproj:28 | project reference |  |
| project-reference | Web | Application |  | src/Web/Web.csproj:14 | project reference |  |
| project-reference | Web | Infrastructure |  | src/Web/Web.csproj:15 | project reference |  |
| project-reference | Web | ServiceDefaults |  | src/Web/Web.csproj:16 | project reference |  |
| project-reference | Application.FunctionalTests | Shared |  | tests/Application.FunctionalTests/Application.FunctionalTests.csproj:35 | project reference |  |
| project-reference | Application.FunctionalTests | Web |  | tests/Application.FunctionalTests/Application.FunctionalTests.csproj:36 | project reference |  |
| project-reference | Application.FunctionalTests | TestAppHost |  | tests/Application.FunctionalTests/Application.FunctionalTests.csproj:37 | project reference |  |
| project-reference | Application.UnitTests | Application |  | tests/Application.UnitTests/Application.UnitTests.csproj:26 | project reference |  |
| project-reference | Application.UnitTests | Infrastructure |  | tests/Application.UnitTests/Application.UnitTests.csproj:27 | project reference |  |
| project-reference | Domain.UnitTests | Domain |  | tests/Domain.UnitTests/Domain.UnitTests.csproj:24 | project reference |  |
| project-reference | TestAppHost | Shared |  | tests/TestAppHost/TestAppHost.csproj:23 | project reference |  |
| project-reference | Web.AcceptanceTests | AppHost |  | tests/Web.AcceptanceTests/Web.AcceptanceTests.csproj:28 | project reference |  |
| project-reference | Web.AcceptanceTests | Shared |  | tests/Web.AcceptanceTests/Web.AcceptanceTests.csproj:29 | project reference |  |
| launches | AppHost | Web |  | src/AppHost/Program.cs:25 | Aspire resource webapi |  |
| launches | AppHost | src/Web/ClientApp |  | src/AppHost/Program.cs:39 | Aspire resource webfrontend, npm script start | !UseApiOnly, in run mode |
| launches | AppHost | src/Web/ClientApp-React |  | src/AppHost/Program.cs:39 | Aspire resource webfrontend, npm script start | UseReact, where the React folder is renamed ClientApp: no start in the checkout as it is |
| build-dependency | Web | src/Web/ClientApp |  | src/Web/Web.csproj:44 | publish target PublishRunWebpack | UseAngular |
| build-dependency | Web | src/Web/ClientApp-React |  | src/Web/Web.csproj:46 | publish target PublishRunWebpack | UseReact, where the React folder is renamed ClientApp |
| codegen | src/Web/ClientApp | Web |  | src/Web/ClientApp/nswag.json:7 | OpenAPI document written by the build of Web | UseAngular |
| codegen | src/Web/ClientApp-React | Web |  | src/Web/ClientApp-React/nswag.json:7 | OpenAPI document written by the build of Web | UseReact |
| http | src/Web/ClientApp | Web | src/Web/ClientApp/proxy.conf.js:4, src/Web/ClientApp/proxy.conf.js:5 | src/Web/ClientApp/proxy.conf.js:16 | services__webapi__https__0 or services__webapi__http__0 | UseAngular, dev server |
| http | src/Web/ClientApp-React | Web | src/Web/ClientApp-React/vite.config.ts:5, src/Web/ClientApp-React/vite.config.ts:6 | src/Web/ClientApp-React/vite.config.ts:19 | services__webapi__https__0 or services__webapi__http__0 | UseReact, dev server |
| dependency | Clean.Architecture.Solution.Template | CleanArchitecture |  | CleanArchitecture.nuspec:33 | every file of the repository but the excluded ones |  |

## 8. External services and projects

| name | type | declared_in | registry | when | used_by | url |
| --- | --- | --- | --- | --- | --- | --- |
|  | database | src/AppHost/AppHost.csproj:14, src/Infrastructure/Infrastructure.csproj:14, src/Infrastructure/Infrastructure.csproj:19, tests/TestAppHost/TestAppHost.csproj:12, src/Web/appsettings.PostgreSQL.json:3 | postgresql | UsePostgreSQL | src/AppHost/Program.cs:9, src/Infrastructure/DependencyInjection.cs:27, src/Infrastructure/DependencyInjection.cs:37, tests/TestAppHost/Program.cs:12, tests/Application.FunctionalTests/Infrastructure/DatabaseResetter.cs:27 |  |
|  | database | src/AppHost/AppHost.csproj:17, src/Infrastructure/Infrastructure.csproj:11, tests/TestAppHost/TestAppHost.csproj:15, src/Web/appsettings.SQLServer.json:3 | microsoft-sql-server | UseSqlServer | src/AppHost/Program.cs:16, src/Infrastructure/DependencyInjection.cs:29, src/Infrastructure/DependencyInjection.cs:39, tests/TestAppHost/Program.cs:15, tests/Application.FunctionalTests/Infrastructure/DatabaseResetter.cs:29 |  |
|  | database | src/AppHost/AppHost.csproj:20, src/Infrastructure/Infrastructure.csproj:22, tests/TestAppHost/TestAppHost.csproj:18, src/Web/appsettings.json:3, src/Web/appsettings.SQLite.json:3 | sqlite | UseSqlite (the default, and what the checkout is when built as it is) | src/AppHost/Program.cs:22, src/Infrastructure/DependencyInjection.cs:31, tests/TestAppHost/Program.cs:19, tests/Application.FunctionalTests/Infrastructure/DatabaseResetter.cs:31 |  |
|  | servizio o API | src/Web/Web.csproj:20, src/Web/Web.csproj:21 | azure.keyvault | AZURE_KEY_VAULT_ENDPOINT is set | src/Web/DependencyInjection.cs::AddKeyVaultIfConfigured |  |
|  | servizio o API | src/AppHost/AppHost.csproj:11 | azure.containerapps |  | src/AppHost/Program.cs:5 |  |
| .NET Aspire OTLP Dashboard | servizio o API | src/AppHost/Properties/launchSettings.json:12 |  |  | src/ServiceDefaults/Extensions.cs::AddOpenTelemetryExporters, tests/Web.AcceptanceTests/AspireSetup.cs:24 |  |
| Google Fonts | servizio o API | src/Web/ClientApp/src/index.html:11, src/Web/ClientApp-React/index.html:12 |  |  | src/Web/ClientApp/src/index.html:11, src/Web/ClientApp-React/index.html:12 | https://fonts.googleapis.com |
|  | servizio o API | .github/workflows/build.yml, .github/workflows/codeql.yml, .github/workflows/release.yml, .github/workflows/test-templates.yml | github.actions |  |  |  |
|  | servizio o API | .github/workflows/codeql.yml:35 | github.codeql |  |  |  |
|  | servizio o API | .github/workflows/release.yml:76 | nuget |  |  |  |
|  | servizio o API | renovate.json | renovate |  |  |  |

## 9. Entry points

### route

| kind | module | method | path | literal | handler | at | middleware | operation | when |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Web | GET | /api/TodoLists | MapGet(GetTodoLists) | src/Web/Endpoints/TodoLists.cs::GetTodoLists | src/Web/Endpoints/TodoLists.cs:15 | src/Web/Endpoints/TodoLists.cs:13 | GetTodoLists |  |
|  | Web | POST | /api/TodoLists | MapPost(CreateTodoList) | src/Web/Endpoints/TodoLists.cs::CreateTodoList | src/Web/Endpoints/TodoLists.cs:16 | src/Web/Endpoints/TodoLists.cs:13 | CreateTodoList |  |
|  | Web | PUT | /api/TodoLists/{id} | MapPut(UpdateTodoList, "{id}") | src/Web/Endpoints/TodoLists.cs::UpdateTodoList | src/Web/Endpoints/TodoLists.cs:17 | src/Web/Endpoints/TodoLists.cs:13 | UpdateTodoList |  |
|  | Web | DELETE | /api/TodoLists/{id} | MapDelete(DeleteTodoList, "{id}") | src/Web/Endpoints/TodoLists.cs::DeleteTodoList | src/Web/Endpoints/TodoLists.cs:18 | src/Web/Endpoints/TodoLists.cs:13 | DeleteTodoList |  |
|  | Web | POST | /api/TodoItems | MapPost(CreateTodoItem) | src/Web/Endpoints/TodoItems.cs::CreateTodoItem | src/Web/Endpoints/TodoItems.cs:15 | src/Web/Endpoints/TodoItems.cs:13 | CreateTodoItem |  |
|  | Web | PUT | /api/TodoItems/{id} | MapPut(UpdateTodoItem, "{id}") | src/Web/Endpoints/TodoItems.cs::UpdateTodoItem | src/Web/Endpoints/TodoItems.cs:16 | src/Web/Endpoints/TodoItems.cs:13 | UpdateTodoItem |  |
|  | Web | PATCH | /api/TodoItems/UpdateDetail/{id} | MapPatch(UpdateTodoItemDetail, "UpdateDetail/{id}") | src/Web/Endpoints/TodoItems.cs::UpdateTodoItemDetail | src/Web/Endpoints/TodoItems.cs:17 | src/Web/Endpoints/TodoItems.cs:13 | UpdateTodoItemDetail |  |
|  | Web | DELETE | /api/TodoItems/{id} | MapDelete(DeleteTodoItem, "{id}") | src/Web/Endpoints/TodoItems.cs::DeleteTodoItem | src/Web/Endpoints/TodoItems.cs:18 | src/Web/Endpoints/TodoItems.cs:13 | DeleteTodoItem |  |
|  | Web | GET | /api/WeatherForecasts | MapGet(GetWeatherForecasts) | src/Web/Endpoints/WeatherForecasts.cs::GetWeatherForecasts | src/Web/Endpoints/WeatherForecasts.cs:12 | src/Web/Endpoints/WeatherForecasts.cs:10 | GetWeatherForecasts |  |
|  | Web | POST | /api/Users/logout | MapPost(Logout, "logout") | src/Web/Endpoints/Users.cs::Logout | src/Web/Endpoints/Users.cs:14 | src/Web/Endpoints/Users.cs:14 | Logout |  |
| added by the framework | Web | POST | /api/Users/register | MapIdentityApi<ApplicationUser>() |  | src/Web/Endpoints/Users.cs:12 |  |  |  |
| added by the framework | Web | POST | /api/Users/login | MapIdentityApi<ApplicationUser>() |  | src/Web/Endpoints/Users.cs:12 |  |  |  |
| added by the framework | Web | POST | /api/Users/refresh | MapIdentityApi<ApplicationUser>() |  | src/Web/Endpoints/Users.cs:12 |  |  |  |
| added by the framework | Web | GET | /api/Users/confirmEmail | MapIdentityApi<ApplicationUser>() |  | src/Web/Endpoints/Users.cs:12 |  |  |  |
| added by the framework | Web | POST | /api/Users/resendConfirmationEmail | MapIdentityApi<ApplicationUser>() |  | src/Web/Endpoints/Users.cs:12 |  |  |  |
| added by the framework | Web | POST | /api/Users/forgotPassword | MapIdentityApi<ApplicationUser>() |  | src/Web/Endpoints/Users.cs:12 |  |  |  |
| added by the framework | Web | POST | /api/Users/resetPassword | MapIdentityApi<ApplicationUser>() |  | src/Web/Endpoints/Users.cs:12 |  |  |  |
| added by the framework | Web | POST | /api/Users/manage/2fa | MapIdentityApi<ApplicationUser>() |  | src/Web/Endpoints/Users.cs:12 |  |  |  |
| added by the framework | Web | GET | /api/Users/manage/info | MapIdentityApi<ApplicationUser>() |  | src/Web/Endpoints/Users.cs:12 |  |  |  |
| added by the framework | Web | POST | /api/Users/manage/info | MapIdentityApi<ApplicationUser>() |  | src/Web/Endpoints/Users.cs:12 |  |  |  |
| added by the framework | Web | GET | /openapi/{documentName}.json | app.MapOpenApi() |  | src/Web/Program.cs:35 |  |  |  |
| added by the library | Web | GET | /scalar | app.MapScalarApiReference() |  | src/Web/Program.cs:36 |  |  |  |
| redirect to /scalar, inline lambda | Web | ANY | / | app.Map("/" |  | src/Web/Program.cs:41 |  |  | UseApiOnly |
| fallback to wwwroot/index.html, after the file server of src/Web/Program.cs:33 | Web | GET | /* | app.MapFallbackToFile("index.html") |  | src/Web/Program.cs:48 |  |  | !UseApiOnly |
| health check, served by Web | ServiceDefaults | ANY | /health | "/health" |  | src/ServiceDefaults/Extensions.cs:108 |  |  | Development |
| health check, served by Web | ServiceDefaults | ANY | /alive | "/alive" |  | src/ServiceDefaults/Extensions.cs:111 |  |  | Development |

### page

| module | route | title | template | rendered_by | at | used_by | middleware |
| --- | --- | --- | --- | --- | --- | --- | --- |
| src/Web/ClientApp | / | Welcome | src/Web/ClientApp/src/app/home/home.component.html | src/Web/ClientApp/src/app/home/home.component.ts::HomeComponent | src/Web/ClientApp/src/app/app.module.ts:45 | src/Web/ClientApp/src/app/nav-menu/nav-menu.component.html:4, src/Web/ClientApp/src/app/nav-menu/nav-menu.component.html:7, src/Web/ClientApp/src/api-authorization/login/login.component.ts:28 |  |
| src/Web/ClientApp | /counter | Counter | src/Web/ClientApp/src/app/counter/counter.component.html | src/Web/ClientApp/src/app/counter/counter.component.ts::CounterComponent | src/Web/ClientApp/src/app/app.module.ts:46 | src/Web/ClientApp/src/app/nav-menu/nav-menu.component.html:8 |  |
| src/Web/ClientApp | /weather | Weather | src/Web/ClientApp/src/app/weather/weather.component.html | src/Web/ClientApp/src/app/weather/weather.component.ts::WeatherComponent | src/Web/ClientApp/src/app/app.module.ts:47 | src/Web/ClientApp/src/app/nav-menu/nav-menu.component.html:9 | src/Web/ClientApp/src/api-authorization/auth.guard.ts::AuthGuard |
| src/Web/ClientApp | /todo | Tasks | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent | src/Web/ClientApp/src/app/app.module.ts:48 | src/Web/ClientApp/src/app/nav-menu/nav-menu.component.html:10 | src/Web/ClientApp/src/api-authorization/auth.guard.ts::AuthGuard |
| src/Web/ClientApp | /login | Log in | src/Web/ClientApp/src/api-authorization/login/login.component.html | src/Web/ClientApp/src/api-authorization/login/login.component.ts::LoginComponent | src/Web/ClientApp/src/app/app.module.ts:49 | src/Web/ClientApp/src/app/nav-menu/nav-menu.component.html:16, src/Web/ClientApp/src/app/nav-menu/nav-menu.component.ts:20, src/Web/ClientApp/src/api-authorization/register/register.component.html:26, src/Web/ClientApp/src/api-authorization/register/register.component.ts:35, src/Web/ClientApp/src/api-authorization/auth.guard.ts:18, src/Web/ClientApp/src/api-authorization/authorize.interceptor.ts:21 |  |
| src/Web/ClientApp | /register | Register | src/Web/ClientApp/src/api-authorization/register/register.component.html | src/Web/ClientApp/src/api-authorization/register/register.component.ts::RegisterComponent | src/Web/ClientApp/src/app/app.module.ts:50 | src/Web/ClientApp/src/app/nav-menu/nav-menu.component.html:17, src/Web/ClientApp/src/api-authorization/login/login.component.html:20 |  |
| src/Web/ClientApp-React | / | Welcome |  | src/Web/ClientApp-React/src/components/Home.jsx::Home | src/Web/ClientApp-React/src/AppRoutes.jsx:11 | src/Web/ClientApp-React/src/components/NavMenu.jsx:31, src/Web/ClientApp-React/src/components/NavMenu.jsx:34, src/Web/ClientApp-React/src/components/api-authorization/LoginPage.jsx:17 |  |
| src/Web/ClientApp-React | /counter | Counter |  | src/Web/ClientApp-React/src/components/Counter.jsx::Counter | src/Web/ClientApp-React/src/AppRoutes.jsx:15 | src/Web/ClientApp-React/src/components/NavMenu.jsx:35 |  |
| src/Web/ClientApp-React | /weather | Weather |  | src/Web/ClientApp-React/src/components/Weather.jsx::Weather | src/Web/ClientApp-React/src/AppRoutes.jsx:19 | src/Web/ClientApp-React/src/components/NavMenu.jsx:36 | src/Web/ClientApp-React/src/components/api-authorization/ProtectedRoute.jsx::ProtectedRoute |
| src/Web/ClientApp-React | /todo | Tasks |  | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks | src/Web/ClientApp-React/src/AppRoutes.jsx:23 | src/Web/ClientApp-React/src/components/NavMenu.jsx:37 | src/Web/ClientApp-React/src/components/api-authorization/ProtectedRoute.jsx::ProtectedRoute |
| src/Web/ClientApp-React | /login | Log in |  | src/Web/ClientApp-React/src/components/api-authorization/LoginPage.jsx::LoginPage | src/Web/ClientApp-React/src/AppRoutes.jsx:27 | src/Web/ClientApp-React/src/components/NavMenu.jsx:20, src/Web/ClientApp-React/src/components/NavMenu.jsx:12, src/Web/ClientApp-React/src/components/api-authorization/RegisterPage.jsx:34, src/Web/ClientApp-React/src/components/api-authorization/RegisterPage.jsx:68, src/Web/ClientApp-React/src/components/api-authorization/ProtectedRoute.jsx:9 |  |
| src/Web/ClientApp-React | /register | Register |  | src/Web/ClientApp-React/src/components/api-authorization/RegisterPage.jsx::RegisterPage | src/Web/ClientApp-React/src/AppRoutes.jsx:31 | src/Web/ClientApp-React/src/components/NavMenu.jsx:21, src/Web/ClientApp-React/src/components/api-authorization/LoginPage.jsx:45 |  |

### action

| module | label | in | at | handler | does |
| --- | --- | --- | --- | --- | --- |
| src/Web/ClientApp | Log in (submit) | src/Web/ClientApp/src/api-authorization/login/login.component.html | src/Web/ClientApp/src/api-authorization/login/login.component.html:3 | src/Web/ClientApp/src/api-authorization/login/login.component.ts::LoginComponent.login | POST /api/Users/login, then goes to the return URL or / |
| src/Web/ClientApp | Register (submit) | src/Web/ClientApp/src/api-authorization/register/register.component.html | src/Web/ClientApp/src/api-authorization/register/register.component.html:6 | src/Web/ClientApp/src/api-authorization/register/register.component.ts::RegisterComponent.register | POST /api/Users/register, then goes to /login |
| src/Web/ClientApp | Log out | src/Web/ClientApp/src/app/nav-menu/nav-menu.component.html | src/Web/ClientApp/src/app/nav-menu/nav-menu.component.html:14 | src/Web/ClientApp/src/app/nav-menu/nav-menu.component.ts::NavMenuComponent.logout | POST /api/Users/logout, then goes to /login |
| src/Web/ClientApp | theme toggle | src/Web/ClientApp/src/app/theme-toggle/theme-toggle.component.html | src/Web/ClientApp/src/app/theme-toggle/theme-toggle.component.html:1 | src/Web/ClientApp/src/app/theme-toggle/theme-toggle.component.ts::ThemeToggleComponent.cycle | next theme, kept in local storage |
| src/Web/ClientApp | Increment | src/Web/ClientApp/src/app/counter/counter.component.html | src/Web/ClientApp/src/app/counter/counter.component.html:7 | src/Web/ClientApp/src/app/counter/counter.component.ts::CounterComponent.incrementCounter | count plus one |
| src/Web/ClientApp | new list (plus) | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:15 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.showNewListDialog | opens the New List dialog |
| src/Web/ClientApp | a list of the sidebar | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:20 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.selectedListId | selects the list |
| src/Web/ClientApp | list options (settings) | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:34 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.showListOptionsDialog | opens the List Options dialog |
| src/Web/ClientApp | checkbox of an item | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:39 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.updateItem | PUT /api/TodoItems/{id} |
| src/Web/ClientApp | title of an item: Enter | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:42 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.updateItem | PUT /api/TodoItems/{id}; DELETE /api/TodoItems/{id} when the title is empty; POST /api/TodoItems for an item with id 0 |
| src/Web/ClientApp | title of an item: Escape | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:43 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.cancelEdit | restores the title |
| src/Web/ClientApp | title of an item: blur | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:44 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.updateItem | as Enter |
| src/Web/ClientApp | title of an item: click | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:48 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.editItem | makes the title editable |
| src/Web/ClientApp | item details (more) | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:51 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.showItemDetailsDialog | opens the Item Details dialog |
| src/Web/ClientApp | New task: Enter | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:61 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.commitNewItem | POST /api/TodoItems |
| src/Web/ClientApp | New task: Escape | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:62 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.cancelNewItem | drops the new item |
| src/Web/ClientApp | New task: blur | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:63 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.commitNewItem | POST /api/TodoItems |
| src/Web/ClientApp | New task… | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:66 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.startAddingItem | shows the input of the new item |
| src/Web/ClientApp | New List: Close | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:80 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.newListCancelled | closes the dialog |
| src/Web/ClientApp | New List: Enter in the title | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:85 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.addList | POST /api/TodoLists |
| src/Web/ClientApp | New List: a colour | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:96 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.newListEditor | chooses the colour |
| src/Web/ClientApp | New List: Cancel | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:100 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.newListCancelled | closes the dialog |
| src/Web/ClientApp | New List: Create | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:101 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.addList | POST /api/TodoLists |
| src/Web/ClientApp | List Options: Close | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:111 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.closeListOptionsDialog | closes the dialog |
| src/Web/ClientApp | List Options: Enter in the title | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:115 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.updateListOptions | PUT /api/TodoLists/{id} |
| src/Web/ClientApp | List Options: a colour | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:123 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.listOptionsEditor | chooses the colour |
| src/Web/ClientApp | List Options: Delete | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:127 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.confirmDeleteList | opens the confirmation dialog |
| src/Web/ClientApp | List Options: Cancel | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:128 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.closeListOptionsDialog | closes the dialog |
| src/Web/ClientApp | List Options: Update | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:129 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.updateListOptions | PUT /api/TodoLists/{id} |
| src/Web/ClientApp | Delete list: Close | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:139 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.closeDeleteListDialog | closes the dialog |
| src/Web/ClientApp | Delete list: Cancel | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:143 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.closeDeleteListDialog | closes the dialog |
| src/Web/ClientApp | Delete list: Delete | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:144 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.deleteListConfirmed | DELETE /api/TodoLists/{id} |
| src/Web/ClientApp | Item Details: Close | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:154 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.closeItemDetailsDialog | closes the dialog |
| src/Web/ClientApp | Item Details: Delete | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:171 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.deleteItem | DELETE /api/TodoItems/{id} |
| src/Web/ClientApp | Item Details: Cancel | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:172 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.closeItemDetailsDialog | closes the dialog |
| src/Web/ClientApp | Item Details: Update | src/Web/ClientApp/src/app/todo/todo.component.html | src/Web/ClientApp/src/app/todo/todo.component.html:173 | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.updateItemDetails | PATCH /api/TodoItems/UpdateDetail/{id} |
| src/Web/ClientApp-React | Log in (submit) | src/Web/ClientApp-React/src/components/api-authorization/LoginPage.jsx | src/Web/ClientApp-React/src/components/api-authorization/LoginPage.jsx:32 | src/Web/ClientApp-React/src/components/api-authorization/LoginPage.jsx::LoginPage.handleSubmit | POST /api/Users/login, then goes to the return URL or / |
| src/Web/ClientApp-React | Register (submit) | src/Web/ClientApp-React/src/components/api-authorization/RegisterPage.jsx | src/Web/ClientApp-React/src/components/api-authorization/RegisterPage.jsx:44 | src/Web/ClientApp-React/src/components/api-authorization/RegisterPage.jsx::RegisterPage.handleSubmit | POST /api/Users/register, then goes to /login |
| src/Web/ClientApp-React | Log out | src/Web/ClientApp-React/src/components/NavMenu.jsx | src/Web/ClientApp-React/src/components/NavMenu.jsx:16 | src/Web/ClientApp-React/src/components/NavMenu.jsx::AuthLinks.handleLogout | POST /api/Users/logout, then goes to /login |
| src/Web/ClientApp-React | theme toggle | src/Web/ClientApp-React/src/components/ThemeToggle.jsx | src/Web/ClientApp-React/src/components/ThemeToggle.jsx:18 | src/Web/ClientApp-React/src/components/ThemeContext.jsx::ThemeProvider.setTheme | next theme, kept in local storage |
| src/Web/ClientApp-React | Increment | src/Web/ClientApp-React/src/components/Counter.jsx | src/Web/ClientApp-React/src/components/Counter.jsx:11 | src/Web/ClientApp-React/src/components/Counter.jsx::Counter.setCount | count plus one |
| src/Web/ClientApp-React | new list (plus) | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:239 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.showNewListDialog | opens the New List dialog |
| src/Web/ClientApp-React | a list of the sidebar | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:245 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.setSelectedListId | selects the list |
| src/Web/ClientApp-React | list options (settings) | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:259 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.showListOptionsDialog | opens the List Options dialog |
| src/Web/ClientApp-React | checkbox of an item | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:265 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.updateCheckbox | PUT /api/TodoItems/{id} |
| src/Web/ClientApp-React | title of an item: Escape (Enter only leaves the field) | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:270 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.cancelEdit | restores the title |
| src/Web/ClientApp-React | title of an item: blur | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:274 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.commitEdit | PUT /api/TodoItems/{id}; DELETE /api/TodoItems/{id} when the title is empty |
| src/Web/ClientApp-React | title of an item: click | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:281 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.editItem | makes the title editable |
| src/Web/ClientApp-React | item details (more) | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:286 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.showItemDetailsDialog | opens the Item Details dialog |
| src/Web/ClientApp-React | New task: Enter | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:298 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.commitNewItem | POST /api/TodoItems |
| src/Web/ClientApp-React | New task: Escape | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:299 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.cancelNewItem | drops the new item |
| src/Web/ClientApp-React | New task: blur | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:301 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.commitNewItem | POST /api/TodoItems |
| src/Web/ClientApp-React | New task… | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:308 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.startAddingItem | shows the input of the new item |
| src/Web/ClientApp-React | New List: Close | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:320 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.closeNewListDialog | closes the dialog |
| src/Web/ClientApp-React | New List: Enter in the title | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:326 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.commitNewList | POST /api/TodoLists |
| src/Web/ClientApp-React | New List: a colour | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:334 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.setNewListColour | chooses the colour |
| src/Web/ClientApp-React | New List: Cancel | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:338 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.closeNewListDialog | closes the dialog |
| src/Web/ClientApp-React | New List: Create | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:339 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.commitNewList | POST /api/TodoLists |
| src/Web/ClientApp-React | List Options: Close | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:349 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.closeListOptionsDialog | closes the dialog |
| src/Web/ClientApp-React | List Options: Enter in the title | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:355 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.updateListOptions | PUT /api/TodoLists/{id} |
| src/Web/ClientApp-React | List Options: a colour | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:362 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.setListOptionsEditor | chooses the colour |
| src/Web/ClientApp-React | List Options: Delete | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:366 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.confirmDeleteList | opens the confirmation dialog |
| src/Web/ClientApp-React | List Options: Cancel | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:367 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.closeListOptionsDialog | closes the dialog |
| src/Web/ClientApp-React | List Options: Update | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:368 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.updateListOptions | PUT /api/TodoLists/{id} |
| src/Web/ClientApp-React | Delete list: Close | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:378 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.closeDeleteListDialog | closes the dialog |
| src/Web/ClientApp-React | Delete list: Cancel | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:382 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.closeDeleteListDialog | closes the dialog |
| src/Web/ClientApp-React | Delete list: Delete | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:385 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.deleteListConfirmed | DELETE /api/TodoLists/{id} |
| src/Web/ClientApp-React | Item Details: Close | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:395 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.closeItemDetailsDialog | closes the dialog |
| src/Web/ClientApp-React | Item Details: Delete | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:415 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.deleteItem | DELETE /api/TodoItems/{id} |
| src/Web/ClientApp-React | Item Details: Cancel | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:416 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.closeItemDetailsDialog | closes the dialog |
| src/Web/ClientApp-React | Item Details: Update | src/Web/ClientApp-React/src/components/Todo.jsx | src/Web/ClientApp-React/src/components/Todo.jsx:417 | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks.updateItemDetails | PATCH /api/TodoItems/UpdateDetail/{id} |

### request

| module | what | handler | at | caller | middleware |
| --- | --- | --- | --- | --- | --- |
| Application | GetTodosQuery | src/Application/TodoLists/Queries/GetTodos/GetTodos.cs::GetTodosQueryHandler.Handle | src/Application/TodoLists/Queries/GetTodos/GetTodos.cs:10 | src/Web/Endpoints/TodoLists.cs:25 | src/Application/TodoLists/Queries/GetTodos/GetTodos.cs:9 |
| Application | CreateTodoListCommand | src/Application/TodoLists/Commands/CreateTodoList/CreateTodoList.cs::CreateTodoListCommandHandler.Handle | src/Application/TodoLists/Commands/CreateTodoList/CreateTodoList.cs:7 | src/Web/Endpoints/TodoLists.cs:34 | src/Application/TodoLists/Commands/CreateTodoList/CreateTodoListCommandValidator.cs::CreateTodoListCommandValidator |
| Application | UpdateTodoListCommand | src/Application/TodoLists/Commands/UpdateTodoList/UpdateTodoList.cs::UpdateTodoListCommandHandler.Handle | src/Application/TodoLists/Commands/UpdateTodoList/UpdateTodoList.cs:6 | src/Web/Endpoints/TodoLists.cs:45 | src/Application/TodoLists/Commands/UpdateTodoList/UpdateTodoListCommandValidator.cs::UpdateTodoListCommandValidator |
| Application | DeleteTodoListCommand | src/Application/TodoLists/Commands/DeleteTodoList/DeleteTodoList.cs::DeleteTodoListCommandHandler.Handle | src/Application/TodoLists/Commands/DeleteTodoList/DeleteTodoList.cs:5 | src/Web/Endpoints/TodoLists.cs:54 |  |
| Application | CreateTodoItemCommand | src/Application/TodoItems/Commands/CreateTodoItem/CreateTodoItem.cs::CreateTodoItemCommandHandler.Handle | src/Application/TodoItems/Commands/CreateTodoItem/CreateTodoItem.cs:6 | src/Web/Endpoints/TodoItems.cs:25 | src/Application/TodoItems/Commands/CreateTodoItem/CreateTodoItemCommandValidator.cs::CreateTodoItemCommandValidator |
| Application | UpdateTodoItemCommand | src/Application/TodoItems/Commands/UpdateTodoItem/UpdateTodoItem.cs::UpdateTodoItemCommandHandler.Handle | src/Application/TodoItems/Commands/UpdateTodoItem/UpdateTodoItem.cs:5 | src/Web/Endpoints/TodoItems.cs:37 | src/Application/TodoItems/Commands/UpdateTodoItem/UpdateTodoItemCommandValidator.cs::UpdateTodoItemCommandValidator |
| Application | UpdateTodoItemDetailCommand | src/Application/TodoItems/Commands/UpdateTodoItemDetail/UpdateTodoItemDetail.cs::UpdateTodoItemDetailCommandHandler.Handle | src/Application/TodoItems/Commands/UpdateTodoItemDetail/UpdateTodoItemDetail.cs:6 | src/Web/Endpoints/TodoItems.cs:48 |  |
| Application | DeleteTodoItemCommand | src/Application/TodoItems/Commands/DeleteTodoItem/DeleteTodoItem.cs::DeleteTodoItemCommandHandler.Handle | src/Application/TodoItems/Commands/DeleteTodoItem/DeleteTodoItem.cs:5 | src/Web/Endpoints/TodoItems.cs:57 |  |
| Application | GetWeatherForecastsQuery | src/Application/WeatherForecasts/Queries/GetWeatherForecasts/GetWeatherForecastsQuery.cs::GetWeatherForecastsQueryHandler.Handle | src/Application/WeatherForecasts/Queries/GetWeatherForecasts/GetWeatherForecastsQuery.cs:3 | src/Web/Endpoints/WeatherForecasts.cs:19 |  |

### hook

| module | what | symbol | at | when |
| --- | --- | --- | --- | --- |
| Application | MediatR pre-processor: log of every request | src/Application/Common/Behaviours/LoggingBehaviour.cs::LoggingBehaviour.Process | src/Application/DependencyInjection.cs:18 |  |
| Application | MediatR behaviour: log of an unhandled exception | src/Application/Common/Behaviours/UnhandledExceptionBehaviour.cs::UnhandledExceptionBehaviour.Handle | src/Application/DependencyInjection.cs:19 |  |
| Application | MediatR behaviour: authorization of a request with [Authorize] | src/Application/Common/Behaviours/AuthorizationBehaviour.cs::AuthorizationBehaviour.Handle | src/Application/DependencyInjection.cs:20 |  |
| Application | MediatR behaviour: FluentValidation validators of the request | src/Application/Common/Behaviours/ValidationBehaviour.cs::ValidationBehaviour.Handle | src/Application/DependencyInjection.cs:21 |  |
| Application | MediatR behaviour: warning above 500 ms | src/Application/Common/Behaviours/PerformanceBehaviour.cs::PerformanceBehaviour.Handle | src/Application/DependencyInjection.cs:22 |  |
| Infrastructure | EF Core interceptor: audit stamps at every save | src/Infrastructure/Data/Interceptors/AuditableEntityInterceptor.cs::AuditableEntityInterceptor.SavingChangesAsync | src/Infrastructure/DependencyInjection.cs:20 |  |
| Infrastructure | EF Core interceptor: domain events published at every save | src/Infrastructure/Data/Interceptors/DispatchDomainEventsInterceptor.cs::DispatchDomainEventsInterceptor.SavingChangesAsync | src/Infrastructure/DependencyInjection.cs:21 |  |
| Web | exception handler: problem details 400, 401, 403, 404 | src/Web/Infrastructure/ProblemDetailsExceptionHandler.cs::ProblemDetailsExceptionHandler.TryHandleAsync | src/Web/DependencyInjection.cs:19 |  |
| Web | OpenAPI operation transformer: standard error responses | src/Web/Infrastructure/ApiExceptionOperationTransformer.cs::ApiExceptionOperationTransformer.TransformAsync | src/Web/DependencyInjection.cs:29 |  |
| Web | OpenAPI operation transformer: summaries of the Identity routes | src/Web/Infrastructure/IdentityApiOperationTransformer.cs::IdentityApiOperationTransformer.TransformAsync | src/Web/DependencyInjection.cs:30 |  |
| Web | OpenAPI document transformer: bearer security scheme | src/Web/Infrastructure/BearerSecuritySchemeTransformer.cs::BearerSecuritySchemeTransformer.TransformAsync | src/Web/DependencyInjection.cs:32 | UseApiOnly |
| src/Web/ClientApp | HTTP interceptor: cookies on every request, redirect to /login on 401 | src/Web/ClientApp/src/api-authorization/authorize.interceptor.ts::AuthorizeInterceptor.intercept | src/Web/ClientApp/src/app/app.module.ts:55 |  |
| src/Web/ClientApp | route guard of /weather and /todo | src/Web/ClientApp/src/api-authorization/auth.guard.ts::AuthGuard.canActivate | src/Web/ClientApp/src/app/app.module.ts:47 |  |
| src/Web/ClientApp | application initializer: session check | src/Web/ClientApp/src/api-authorization/auth.service.ts::AuthService.initialize | src/Web/ClientApp/src/app/app.module.ts:57 |  |
| src/Web/ClientApp | page load of /todo: ngOnInit | src/Web/ClientApp/src/app/todo/todo.component.ts::TasksComponent.ngOnInit | src/Web/ClientApp/src/app/todo/todo.component.ts:43 |  |
| src/Web/ClientApp | page load of /weather: the component's constructor | src/Web/ClientApp/src/app/weather/weather.component.ts::WeatherComponent | src/Web/ClientApp/src/app/weather/weather.component.ts:15 |  |
| src/Web/ClientApp-React | effect of AuthProvider: session check | src/Web/ClientApp-React/src/components/api-authorization/AuthContext.jsx::AuthProvider | src/Web/ClientApp-React/src/components/api-authorization/AuthContext.jsx:12 |  |
| src/Web/ClientApp-React | effect of ThemeProvider: theme applied and kept | src/Web/ClientApp-React/src/components/ThemeContext.jsx::ThemeProvider | src/Web/ClientApp-React/src/components/ThemeContext.jsx:16 |  |
| src/Web/ClientApp-React | page load of /todo: effect of Tasks | src/Web/ClientApp-React/src/components/Todo.jsx::Tasks | src/Web/ClientApp-React/src/components/Todo.jsx:33 |  |
| src/Web/ClientApp-React | page load of /weather: effect of Weather | src/Web/ClientApp-React/src/components/Weather.jsx::Weather.fetchData | src/Web/ClientApp-React/src/components/Weather.jsx:9 |  |
| src/Web/ClientApp-React | wrapper of /weather and /todo | src/Web/ClientApp-React/src/components/api-authorization/ProtectedRoute.jsx::ProtectedRoute | src/Web/ClientApp-React/src/AppRoutes.jsx:20 |  |

### main

| module | symbol | how |
| --- | --- | --- |
| Web | src/Web/Program.cs | top-level statements; the Web API |
| Web | src/Infrastructure/Data/ApplicationDbContextInitialiser.cs::InitialiserExtensions.InitialiseDatabaseAsync | called at start in Development (src/Web/Program.cs:19): deletes, creates and seeds the database |
| AppHost | src/AppHost/Program.cs | top-level statements; the Aspire app host |
| TestAppHost | tests/TestAppHost/Program.cs::Program.Main | Aspire app host of the functional tests, started in the test process |
| src/Web/ClientApp | src/Web/ClientApp/src/main.ts | entry of the browser bundle (angular.json, browser) |
| src/Web/ClientApp-React | src/Web/ClientApp-React/src/main.jsx | module script of index.html |
| src/Web/ClientApp-React | src/Web/ClientApp-React/aspnetcore-https.cjs | node script that exports the HTTPS development certificate; no script calls it |

### scheduled

| module | what | symbol | at | every | runs_in |
| --- | --- | --- | --- | --- | --- |
|  | CodeQL analysis | .github/workflows/codeql.yml | .github/workflows/codeql.yml:16 | Monday at 00:00 UTC | Github Actions |
|  | dependency updates | renovate.json | renovate.json:12 | Monday, Australia/Brisbane time | Renovate |

### event

| module | what | symbol | at | runs_in |
| --- | --- | --- | --- | --- |
| Application | TodoItemCompletedEvent, raised when Done becomes true: the completion is logged | src/Application/TodoItems/EventHandlers/LogTodoItemCompleted.cs::LogTodoItemCompleted.Handle | src/Domain/Entities/TodoItem.cs:21 |  |
|  | Build, on a pull request to main or a call from another workflow |  | .github/workflows/build.yml:4 | Github Actions |
|  | Test Templates, on a push to main or by hand |  | .github/workflows/test-templates.yml:4 | Github Actions |
|  | CodeQL, on a push to main or a pull request to main |  | .github/workflows/codeql.yml:4 | Github Actions |
|  | Release, on a published release |  | .github/workflows/release.yml:4 | Github Actions |

### command

| module | what | at |
| --- | --- | --- |
| Clean.Architecture.Solution.Template | dotnet new ca-sln: creates a solution | .template.config/template.json:20 |
| Clean.Architecture.Solution.Template | dotnet new ca-usecase: adds a command or a query | templates/ca-use-case/.template.config/template.json:11 |
| CleanArchitecture | build/build.ps1: local build and test | build/build.ps1:1 |
| Clean.Architecture.Solution.Template | build/test.ps1: local test of every template combination | build/test.ps1:1 |
| Clean.Architecture.Solution.Template | build/repack.ps1: local packing and installation of the template | build/repack.ps1:1 |

### test

| module | at | runner | tests |
| --- | --- | --- | --- |
| Application.FunctionalTests | tests/Application.FunctionalTests/TodoItems/Commands/CreateTodoItemTests.cs:8 | nunit | 2 |
| Application.FunctionalTests | tests/Application.FunctionalTests/TodoItems/Commands/DeleteTodoItemTests.cs:8 | nunit | 2 |
| Application.FunctionalTests | tests/Application.FunctionalTests/TodoItems/Commands/UpdateTodoItemDetailTests.cs:10 | nunit | 2 |
| Application.FunctionalTests | tests/Application.FunctionalTests/TodoItems/Commands/UpdateTodoItemTests.cs:8 | nunit | 2 |
| Application.FunctionalTests | tests/Application.FunctionalTests/TodoLists/Commands/CreateTodoListTests.cs:7 | nunit | 3 |
| Application.FunctionalTests | tests/Application.FunctionalTests/TodoLists/Commands/DeleteTodoListTests.cs:7 | nunit | 2 |
| Application.FunctionalTests | tests/Application.FunctionalTests/TodoLists/Commands/UpdateTodoListTests.cs:8 | nunit | 3 |
| Application.FunctionalTests | tests/Application.FunctionalTests/TodoLists/Queries/GetTodosTests.cs:7 | nunit | 3 |
| Application.UnitTests | tests/Application.UnitTests/Common/Behaviours/RequestLoggerTests.cs:10 | nunit | 2 |
| Application.UnitTests | tests/Application.UnitTests/Common/Exceptions/ValidationExceptionTests.cs:8 | nunit | 3 |
| Application.UnitTests | tests/Application.UnitTests/Common/Mappings/MappingTests.cs:11 | nunit | 3 |
| Domain.UnitTests | tests/Domain.UnitTests/ValueObjects/ColourTests.cs:8 | nunit | 6 |
| Web.AcceptanceTests | tests/Web.AcceptanceTests/Features/Counter.feature:2 | nunit | 2 |
| Web.AcceptanceTests | tests/Web.AcceptanceTests/Features/Home.feature:2 | nunit | 1 |
| Web.AcceptanceTests | tests/Web.AcceptanceTests/Features/Login.feature:2 | nunit | 2 |
| Web.AcceptanceTests | tests/Web.AcceptanceTests/Features/Weather.feature:2 | nunit | 1 |
| src/Web/ClientApp | src/Web/ClientApp/src/app/counter/counter.component.spec.ts:5 | vitest | 2 |
| src/Web/ClientApp | src/Web/ClientApp/src/api-authorization/authorize.interceptor.spec.ts:6 | vitest | 1 |

## 10. Routes and their callers

| module | method | path | from | caller | handler | through | joined | when |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Web | GET | /api/Users/manage/info | src/Web/ClientApp | src/Web/ClientApp/src/api-authorization/auth.service.ts:16 |  | UsersClient.infoGET | name given by NSwag to a framework route | UseAngular |
| Web | POST | /api/Users/login | src/Web/ClientApp | src/Web/ClientApp/src/api-authorization/auth.service.ts:24 |  | UsersClient.login | name given by NSwag to a framework route | UseAngular |
| Web | POST | /api/Users/register | src/Web/ClientApp | src/Web/ClientApp/src/api-authorization/auth.service.ts:31 |  | UsersClient.register | name given by NSwag to a framework route | UseAngular |
| Web | POST | /api/Users/logout | src/Web/ClientApp | src/Web/ClientApp/src/api-authorization/auth.service.ts:35 | src/Web/Endpoints/Users.cs::Logout | UsersClient.logout | group tag and operation id | UseAngular |
| Web | GET | /api/TodoLists | src/Web/ClientApp | src/Web/ClientApp/src/app/todo/todo.component.ts:44 | src/Web/Endpoints/TodoLists.cs::GetTodoLists | TodoListsClient.getTodoLists | group tag and operation id | UseAngular |
| Web | POST | /api/TodoLists | src/Web/ClientApp | src/Web/ClientApp/src/app/todo/todo.component.ts:83 | src/Web/Endpoints/TodoLists.cs::CreateTodoList | TodoListsClient.createTodoList | group tag and operation id | UseAngular |
| Web | PUT | /api/TodoLists/{id} | src/Web/ClientApp | src/Web/ClientApp/src/app/todo/todo.component.ts:120 | src/Web/Endpoints/TodoLists.cs::UpdateTodoList | TodoListsClient.updateTodoList | group tag and operation id | UseAngular |
| Web | DELETE | /api/TodoLists/{id} | src/Web/ClientApp | src/Web/ClientApp/src/app/todo/todo.component.ts:140 | src/Web/Endpoints/TodoLists.cs::DeleteTodoList | TodoListsClient.deleteTodoList | group tag and operation id | UseAngular |
| Web | PATCH | /api/TodoItems/UpdateDetail/{id} | src/Web/ClientApp | src/Web/ClientApp/src/app/todo/todo.component.ts:167 | src/Web/Endpoints/TodoItems.cs::UpdateTodoItemDetail | TodoItemsClient.updateTodoItemDetail | group tag and operation id | UseAngular |
| Web | POST | /api/TodoItems | src/Web/ClientApp | src/Web/ClientApp/src/app/todo/todo.component.ts:209 | src/Web/Endpoints/TodoItems.cs::CreateTodoItem | TodoItemsClient.createTodoItem | group tag and operation id | UseAngular |
| Web | POST | /api/TodoItems | src/Web/ClientApp | src/Web/ClientApp/src/app/todo/todo.component.ts:243 | src/Web/Endpoints/TodoItems.cs::CreateTodoItem | TodoItemsClient.createTodoItem | group tag and operation id | UseAngular |
| Web | PUT | /api/TodoItems/{id} | src/Web/ClientApp | src/Web/ClientApp/src/app/todo/todo.component.ts:254 | src/Web/Endpoints/TodoItems.cs::UpdateTodoItem | TodoItemsClient.updateTodoItem | group tag and operation id | UseAngular |
| Web | DELETE | /api/TodoItems/{id} | src/Web/ClientApp | src/Web/ClientApp/src/app/todo/todo.component.ts:277 | src/Web/Endpoints/TodoItems.cs::DeleteTodoItem | TodoItemsClient.deleteTodoItem | group tag and operation id | UseAngular |
| Web | GET | /api/WeatherForecasts | src/Web/ClientApp | src/Web/ClientApp/src/app/weather/weather.component.ts:16 | src/Web/Endpoints/WeatherForecasts.cs::GetWeatherForecasts | WeatherForecastsClient.getWeatherForecasts | group tag and operation id | UseAngular |
| Web | GET | /api/WeatherForecasts | src/Web/ClientApp | src/Web/ClientApp/src/app/fetch-data/fetch-data.component.ts:13 | src/Web/Endpoints/WeatherForecasts.cs::GetWeatherForecasts | WeatherForecastsClient.getWeatherForecasts | group tag and operation id | UseAngular; a component no module declares, never reached |
| Web | GET | /api/Users/manage/info | src/Web/ClientApp-React | src/Web/ClientApp-React/src/components/api-authorization/AuthContext.jsx:13 |  | UsersClient.infoGET | name given by NSwag to a framework route | UseReact |
| Web | POST | /api/Users/login | src/Web/ClientApp-React | src/Web/ClientApp-React/src/components/api-authorization/AuthContext.jsx:20 |  | UsersClient.login | name given by NSwag to a framework route | UseReact |
| Web | POST | /api/Users/register | src/Web/ClientApp-React | src/Web/ClientApp-React/src/components/api-authorization/AuthContext.jsx:24 |  | UsersClient.register | name given by NSwag to a framework route | UseReact |
| Web | POST | /api/Users/logout | src/Web/ClientApp-React | src/Web/ClientApp-React/src/components/api-authorization/AuthContext.jsx:27 | src/Web/Endpoints/Users.cs::Logout | UsersClient.logout | group tag and operation id | UseReact |
| Web | GET | /api/TodoLists | src/Web/ClientApp-React | src/Web/ClientApp-React/src/components/Todo.jsx:34 | src/Web/Endpoints/TodoLists.cs::GetTodoLists | TodoListsClient.getTodoLists | group tag and operation id | UseReact |
| Web | POST | /api/TodoLists | src/Web/ClientApp-React | src/Web/ClientApp-React/src/components/Todo.jsx:72 | src/Web/Endpoints/TodoLists.cs::CreateTodoList | TodoListsClient.createTodoList | group tag and operation id | UseReact |
| Web | PUT | /api/TodoLists/{id} | src/Web/ClientApp-React | src/Web/ClientApp-React/src/components/Todo.jsx:98 | src/Web/Endpoints/TodoLists.cs::UpdateTodoList | TodoListsClient.updateTodoList | group tag and operation id | UseReact |
| Web | DELETE | /api/TodoLists/{id} | src/Web/ClientApp-React | src/Web/ClientApp-React/src/components/Todo.jsx:113 | src/Web/Endpoints/TodoLists.cs::DeleteTodoList | TodoListsClient.deleteTodoList | group tag and operation id | UseReact |
| Web | PATCH | /api/TodoItems/UpdateDetail/{id} | src/Web/ClientApp-React | src/Web/ClientApp-React/src/components/Todo.jsx:138 | src/Web/Endpoints/TodoItems.cs::UpdateTodoItemDetail | TodoItemsClient.updateTodoItemDetail | group tag and operation id | UseReact |
| Web | DELETE | /api/TodoItems/{id} | src/Web/ClientApp-React | src/Web/ClientApp-React/src/components/Todo.jsx:155 | src/Web/Endpoints/TodoItems.cs::DeleteTodoItem | TodoItemsClient.deleteTodoItem | group tag and operation id | UseReact |
| Web | PUT | /api/TodoItems/{id} | src/Web/ClientApp-React | src/Web/ClientApp-React/src/components/Todo.jsx:165 | src/Web/Endpoints/TodoItems.cs::UpdateTodoItem | TodoItemsClient.updateTodoItem | group tag and operation id | UseReact |
| Web | PUT | /api/TodoItems/{id} | src/Web/ClientApp-React | src/Web/ClientApp-React/src/components/Todo.jsx:195 | src/Web/Endpoints/TodoItems.cs::UpdateTodoItem | TodoItemsClient.updateTodoItem | group tag and operation id | UseReact |
| Web | POST | /api/TodoItems | src/Web/ClientApp-React | src/Web/ClientApp-React/src/components/Todo.jsx:218 | src/Web/Endpoints/TodoItems.cs::CreateTodoItem | TodoItemsClient.createTodoItem | group tag and operation id | UseReact |
| Web | GET | /api/WeatherForecasts | src/Web/ClientApp-React | src/Web/ClientApp-React/src/components/Weather.jsx:13 | src/Web/Endpoints/WeatherForecasts.cs::GetWeatherForecasts | WeatherForecastsClient.getWeatherForecasts | group tag and operation id | UseReact |
| Web | GET | /scalar | AppHost | src/AppHost/Program.cs:33 |  | link of the Aspire dashboard | written path |  |
| Web | GET | /scalar | Web | src/Web/Program.cs:41 |  | redirect from / | written path | UseApiOnly |
| Web | GET | /api/WeatherForecasts | Web | src/Web/Web.http:25 | src/Web/Endpoints/WeatherForecasts.cs::GetWeatherForecasts | request file | written method and path | !UseApiOnly |
| Web | GET | /api/TodoLists | Web | src/Web/Web.http:31 | src/Web/Endpoints/TodoLists.cs::GetTodoLists | request file | written method and path | !UseApiOnly |
| Web | POST | /api/TodoLists | Web | src/Web/Web.http:43 | src/Web/Endpoints/TodoLists.cs::CreateTodoList | request file | written method and path | !UseApiOnly |
| Web | PUT | /api/TodoLists/{id} | Web | src/Web/Web.http:55 | src/Web/Endpoints/TodoLists.cs::UpdateTodoList | request file | written method and path | !UseApiOnly |
| Web | DELETE | /api/TodoLists/{id} | Web | src/Web/Web.http:68 | src/Web/Endpoints/TodoLists.cs::DeleteTodoList | request file | written method and path | !UseApiOnly |
| Web | POST | /api/TodoItems | Web | src/Web/Web.http:82 | src/Web/Endpoints/TodoItems.cs::CreateTodoItem | request file | written method and path | !UseApiOnly |
| Web | PUT | /api/TodoItems/{id} | Web | src/Web/Web.http:110 | src/Web/Endpoints/TodoItems.cs::UpdateTodoItem | request file | written method and path | !UseApiOnly |
| Web | DELETE | /api/TodoItems/{id} | Web | src/Web/Web.http:124 | src/Web/Endpoints/TodoItems.cs::DeleteTodoItem | request file | written method and path | !UseApiOnly |
| Web | POST | /api/Users/register | Web | src/Web/Web-webapi.http:9 |  | request file | written method and path, in another case | UseApiOnly |
| Web | POST | /api/Users/login | Web | src/Web/Web-webapi.http:20 |  | request file | written method and path, in another case | UseApiOnly |
| Web | POST | /api/Users/refresh | Web | src/Web/Web-webapi.http:31 |  | request file | written method and path, in another case | UseApiOnly |
| Web | GET | /api/WeatherForecasts | Web | src/Web/Web-webapi.http:42 | src/Web/Endpoints/WeatherForecasts.cs::GetWeatherForecasts | request file | written method and path | UseApiOnly |
| Web | GET | /api/TodoLists | Web | src/Web/Web-webapi.http:48 | src/Web/Endpoints/TodoLists.cs::GetTodoLists | request file | written method and path | UseApiOnly |
| Web | POST | /api/TodoLists | Web | src/Web/Web-webapi.http:54 | src/Web/Endpoints/TodoLists.cs::CreateTodoList | request file | written method and path | UseApiOnly |
| Web | PUT | /api/TodoLists/{id} | Web | src/Web/Web-webapi.http:66 | src/Web/Endpoints/TodoLists.cs::UpdateTodoList | request file | written method and path | UseApiOnly |
| Web | DELETE | /api/TodoLists/{id} | Web | src/Web/Web-webapi.http:79 | src/Web/Endpoints/TodoLists.cs::DeleteTodoList | request file | written method and path | UseApiOnly |
| Web | POST | /api/TodoItems | Web | src/Web/Web-webapi.http:94 | src/Web/Endpoints/TodoItems.cs::CreateTodoItem | request file | written method and path | UseApiOnly |
| Web | PUT | /api/TodoItems/{id} | Web | src/Web/Web-webapi.http:122 | src/Web/Endpoints/TodoItems.cs::UpdateTodoItem | request file | written method and path | UseApiOnly |
| Web | DELETE | /api/TodoItems/{id} | Web | src/Web/Web-webapi.http:136 | src/Web/Endpoints/TodoItems.cs::DeleteTodoItem | request file | written method and path | UseApiOnly |

## 11. Calls to external services

| to | what | caller | when |
| --- | --- | --- | --- |
| azure.keyvault | the secrets of the vault, as configuration, with DefaultAzureCredential; only when AZURE_KEY_VAULT_ENDPOINT is set | src/Web/DependencyInjection.cs:44 |  |
| .NET Aspire OTLP Dashboard | logs, metrics and traces over OTLP, when OTEL_EXPORTER_OTLP_ENDPOINT is set; the endpoint is the dashboard's when the app host starts the Web API | src/ServiceDefaults/Extensions.cs:79 |  |
| postgresql | EF Core context through Npgsql | src/Infrastructure/DependencyInjection.cs:27 | UsePostgreSQL |
| microsoft-sql-server | EF Core context through the SQL Server provider | src/Infrastructure/DependencyInjection.cs:29 | UseSqlServer |
| sqlite | EF Core context through the SQLite provider, a file | src/Infrastructure/DependencyInjection.cs:31 | UseSqlite |
| azure.containerapps | the container app environment aca-env, at publish or deploy | src/AppHost/Program.cs:5 |  |
| postgresql | the server resource dbserver: a container in run mode, an Azure flexible server when deployed | src/AppHost/Program.cs:9 | UsePostgreSQL |
| microsoft-sql-server | the server resource dbserver: a container in run mode, an Azure SQL server when deployed | src/AppHost/Program.cs:16 | UseSqlServer |
| sqlite | the SQLite resource CleanArchitectureDb | src/AppHost/Program.cs:22 | UseSqlite |
| postgresql | the server container of the functional tests | tests/TestAppHost/Program.cs:12 | UsePostgreSQL |
| microsoft-sql-server | the server container of the functional tests | tests/TestAppHost/Program.cs:15 | UseSqlServer |
| sqlite | the SQLite resource of the functional tests | tests/TestAppHost/Program.cs:19 | UseSqlite |
| postgresql | connection that empties the tables between the tests | tests/Application.FunctionalTests/Infrastructure/DatabaseResetter.cs:27 | UsePostgreSQL |
| microsoft-sql-server | connection that empties the tables between the tests | tests/Application.FunctionalTests/Infrastructure/DatabaseResetter.cs:29 | UseSqlServer |
| sqlite | connection that empties the tables between the tests | tests/Application.FunctionalTests/Infrastructure/DatabaseResetter.cs:31 | UseSqlite |
| Google Fonts | stylesheet of the fonts, loaded by the browser | src/Web/ClientApp/src/index.html:11 | UseAngular |
| Google Fonts | stylesheet of the fonts, loaded by the browser | src/Web/ClientApp-React/index.html:12 | UseReact |
| nuget | push of the template package | .github/workflows/release.yml:76 |  |
| github.codeql | upload of the analysis | .github/workflows/codeql.yml:44 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | tests | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CleanArchitectureDb/TodoLists | EF Core DbSet | src/Infrastructure/Data/ApplicationDbContext.cs:14, src/Domain/Entities/TodoList.cs:3, src/Infrastructure/Data/Configurations/TodoListConfiguration.cs:7 | entità | src/Application/TodoLists/Commands/CreateTodoList/CreateTodoList.cs::CreateTodoListCommandHandler.Handle, src/Application/TodoLists/Commands/UpdateTodoList/UpdateTodoList.cs::UpdateTodoListCommandHandler.Handle, src/Application/TodoLists/Commands/DeleteTodoList/DeleteTodoList.cs::DeleteTodoListCommandHandler.Handle, src/Infrastructure/Data/Interceptors/AuditableEntityInterceptor.cs::AuditableEntityInterceptor.UpdateEntities, src/Infrastructure/Data/ApplicationDbContextInitialiser.cs::ApplicationDbContextInitialiser.TrySeedAsync | src/Application/TodoLists/Queries/GetTodos/GetTodos.cs::GetTodosQueryHandler.Handle, src/Application/TodoLists/Commands/CreateTodoList/CreateTodoListCommandValidator.cs::CreateTodoListCommandValidator.BeUniqueTitle, src/Application/TodoLists/Commands/UpdateTodoList/UpdateTodoListCommandValidator.cs::UpdateTodoListCommandValidator.BeUniqueTitle, src/Application/TodoLists/Commands/UpdateTodoList/UpdateTodoList.cs::UpdateTodoListCommandHandler.Handle, src/Application/TodoLists/Commands/DeleteTodoList/DeleteTodoList.cs::DeleteTodoListCommandHandler.Handle, src/Infrastructure/Data/ApplicationDbContextInitialiser.cs::ApplicationDbContextInitialiser.TrySeedAsync | `{"writes": ["tests/Application.FunctionalTests/Infrastructure/TestApp.cs::TestApp.AddAsync"], "reads": ["tests/Application.FunctionalTests/Infrastructure/TestApp.cs::TestApp.FindAsync"]}` |  |
| CleanArchitectureDb/TodoItems | EF Core DbSet | src/Infrastructure/Data/ApplicationDbContext.cs:16, src/Domain/Entities/TodoItem.cs:3, src/Infrastructure/Data/Configurations/TodoItemConfiguration.cs:7 | entità | src/Application/TodoItems/Commands/CreateTodoItem/CreateTodoItem.cs::CreateTodoItemCommandHandler.Handle, src/Application/TodoItems/Commands/UpdateTodoItem/UpdateTodoItem.cs::UpdateTodoItemCommandHandler.Handle, src/Application/TodoItems/Commands/UpdateTodoItemDetail/UpdateTodoItemDetail.cs::UpdateTodoItemDetailCommandHandler.Handle, src/Application/TodoItems/Commands/DeleteTodoItem/DeleteTodoItem.cs::DeleteTodoItemCommandHandler.Handle, src/Infrastructure/Data/Interceptors/AuditableEntityInterceptor.cs::AuditableEntityInterceptor.UpdateEntities, src/Infrastructure/Data/ApplicationDbContextInitialiser.cs::ApplicationDbContextInitialiser.TrySeedAsync | src/Application/TodoLists/Queries/GetTodos/GetTodos.cs::GetTodosQueryHandler.Handle, src/Application/TodoItems/Commands/UpdateTodoItem/UpdateTodoItem.cs::UpdateTodoItemCommandHandler.Handle, src/Application/TodoItems/Commands/UpdateTodoItemDetail/UpdateTodoItemDetail.cs::UpdateTodoItemDetailCommandHandler.Handle, src/Application/TodoItems/Commands/DeleteTodoItem/DeleteTodoItem.cs::DeleteTodoItemCommandHandler.Handle | `{"writes": ["tests/Application.FunctionalTests/Infrastructure/TestApp.cs::TestApp.AddAsync"], "reads": ["tests/Application.FunctionalTests/Infrastructure/TestApp.cs::TestApp.FindAsync"]}` |  |
| CleanArchitectureDb/Users | ASP.NET Core Identity user store | src/Infrastructure/Data/ApplicationDbContext.cs:10, src/Infrastructure/Identity/ApplicationUser.cs:5 | entità | src/Web/Endpoints/Users.cs:12, src/Infrastructure/Data/ApplicationDbContextInitialiser.cs::ApplicationDbContextInitialiser.TrySeedAsync, src/Infrastructure/Identity/IdentityService.cs::IdentityService.CreateUserAsync, src/Infrastructure/Identity/IdentityService.cs::IdentityService.DeleteUserAsync | src/Web/Endpoints/Users.cs:12, src/Infrastructure/Data/ApplicationDbContextInitialiser.cs::ApplicationDbContextInitialiser.TrySeedAsync, src/Infrastructure/Identity/IdentityService.cs::IdentityService.GetUserNameAsync, src/Infrastructure/Identity/IdentityService.cs::IdentityService.IsInRoleAsync, src/Infrastructure/Identity/IdentityService.cs::IdentityService.AuthorizeAsync, src/Infrastructure/Identity/IdentityService.cs::IdentityService.DeleteUserAsync | `{"writes": ["tests/Application.FunctionalTests/Infrastructure/TestApp.cs::TestApp.RunAsUserAsync"]}` |  |
| CleanArchitectureDb/Roles | ASP.NET Core Identity role store, with the membership of the users | src/Infrastructure/Data/ApplicationDbContext.cs:10, src/Domain/Constants/Roles.cs:5, src/Infrastructure/DependencyInjection.cs:69 | entità | src/Infrastructure/Data/ApplicationDbContextInitialiser.cs::ApplicationDbContextInitialiser.TrySeedAsync | src/Infrastructure/Data/ApplicationDbContextInitialiser.cs::ApplicationDbContextInitialiser.TrySeedAsync, src/Infrastructure/Identity/IdentityService.cs::IdentityService.IsInRoleAsync | `{"writes": ["tests/Application.FunctionalTests/Infrastructure/TestApp.cs::TestApp.RunAsUserAsync"]}` |  |
| cookies/.AspNetCore.Identity.Application | authentication cookie of the browser | src/Infrastructure/DependencyInjection.cs:60, src/Infrastructure/DependencyInjection.cs:63, src/Web/Web.http:3 | entità | src/Web/Endpoints/Users.cs:12, src/Web/Endpoints/Users.cs::Logout | src/Infrastructure/DependencyInjection.cs:63, src/Web/Services/CurrentUser.cs::CurrentUser.Id, src/Web/Services/CurrentUser.cs::CurrentUser.Roles |  | !UseApiOnly |
| localStorage/picoColorScheme | local storage of the browser | src/Web/ClientApp/src/app/theme.service.ts:7, src/Web/ClientApp-React/src/components/ThemeContext.jsx:3 | entità | src/Web/ClientApp/src/app/theme.service.ts::ThemeService.setTheme, src/Web/ClientApp-React/src/components/ThemeContext.jsx::ThemeProvider | src/Web/ClientApp/src/app/theme.service.ts::ThemeService, src/Web/ClientApp/src/index.html:14, src/Web/ClientApp-React/src/components/ThemeContext.jsx::ThemeProvider, src/Web/ClientApp-React/index.html:16 |  |  |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
|  | src/Web/appsettings.json:3, src/Web/appsettings.SQLite.json:3, src/Web/appsettings.PostgreSQL.json:3, src/Web/appsettings.SQLServer.json:3, src/AppHost/Program.cs:26, tests/Application.FunctionalTests/Infrastructure/WebApiFactory.cs:15 | ConnectionStrings:CleanArchitectureDb | src/Infrastructure/DependencyInjection.cs:17 |  |
|  |  | AZURE_KEY_VAULT_ENDPOINT | src/Web/DependencyInjection.cs:41 |  |
|  |  | OTEL_EXPORTER_OTLP_ENDPOINT | src/ServiceDefaults/Extensions.cs:75 |  |
|  | src/Web/Properties/launchSettings.json:11, src/Web/Properties/launchSettings.json:21, src/AppHost/Properties/launchSettings.json:10, src/AppHost/Properties/launchSettings.json:23, src/AppHost/Properties/launchSettings.json:34, src/AppHost/Extensions.cs:13 | ASPNETCORE_ENVIRONMENT | src/AppHost/Extensions.cs:10, src/Web/Program.cs:17, src/ServiceDefaults/Extensions.cs:105 |  |
|  | src/AppHost/Properties/launchSettings.json:11, src/AppHost/Properties/launchSettings.json:24, src/AppHost/Properties/launchSettings.json:35 | DOTNET_ENVIRONMENT |  |  |
|  | src/AppHost/Properties/launchSettings.json:12, src/AppHost/Properties/launchSettings.json:25 | DOTNET_DASHBOARD_OTLP_ENDPOINT_URL |  |  |
|  | src/AppHost/Properties/launchSettings.json:13, src/AppHost/Properties/launchSettings.json:26 | DOTNET_RESOURCE_SERVICE_ENDPOINT_URL |  |  |
|  | src/AppHost/Properties/launchSettings.json:22, tests/Application.FunctionalTests/FunctionalTestSetup.cs:28, tests/Web.AcceptanceTests/AspireSetup.cs:27 | ASPIRE_ALLOW_UNSECURED_TRANSPORT |  |  |
|  | src/AppHost/Program.cs:41 | services__webapi__https__0 | src/Web/ClientApp/proxy.conf.js:4, src/Web/ClientApp-React/vite.config.ts:5 |  |
|  | src/AppHost/Program.cs:41 | services__webapi__http__0 | src/Web/ClientApp/proxy.conf.js:5, src/Web/ClientApp-React/vite.config.ts:6 |  |
|  | src/AppHost/Program.cs:43 | PORT | src/Web/ClientApp/package.json:8, src/Web/ClientApp/package.json:9, src/Web/ClientApp-React/vite.config.ts:16 |  |
|  |  | NODE_ENV | src/Web/ClientApp/proxy.conf.js:17 |  |
| option of the template (Angular, React, None) | .template.config/template.json:228 | ClientFramework | .template.config/template.json:250, .template.config/template.json:254, .template.config/template.json:258 |  |
| option of the template (postgresql, sqlite, sqlserver) | .template.config/template.json:260 | Database | .template.config/template.json:282, .template.config/template.json:286, .template.config/template.json:290 |  |
| literal constant, not an environment key | src/Shared/Services.cs:27 | Services.Database | src/AppHost/Program.cs:13, src/AppHost/Program.cs:19, src/AppHost/Program.cs:22, src/Infrastructure/DependencyInjection.cs:17, tests/TestAppHost/Program.cs:13, tests/TestAppHost/Program.cs:16, tests/TestAppHost/Program.cs:19, tests/Application.FunctionalTests/FunctionalTestSetup.cs:39, tests/Application.FunctionalTests/FunctionalTestSetup.cs:41 | CleanArchitectureDb |
| literal constant | src/Shared/Services.cs:21 | Services.DatabaseServer | src/AppHost/Program.cs:9, src/AppHost/Program.cs:16, tests/TestAppHost/Program.cs:12, tests/TestAppHost/Program.cs:15 | dbserver |
| literal constant | src/Shared/Services.cs:15 | Services.WebApi | src/AppHost/Program.cs:25, tests/Web.AcceptanceTests/AspireSetup.cs:51 | webapi |
| literal constant | src/Shared/Services.cs:9 | Services.WebFrontend | src/AppHost/Program.cs:39, tests/Web.AcceptanceTests/AspireSetup.cs:52, tests/Web.AcceptanceTests/Pages/BasePage.cs:5 | webfrontend |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | targets | needs | in_daodan | before | note | whole_system | runner | scope | shell | also_in | from_docs | configured_in | port | port_in | ports | surface | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | CleanArchitecture |  |  | . | dotnet, restore | ci | dichiarato | .github/workflows/build.yml:55 | dotnet restore | Restores the NuGet packages of the whole solution. | AppHost, ServiceDefaults, Application, Domain, Infrastructure, Shared, Web, Application.FunctionalTests, TestAppHost, Application.UnitTests, Domain.UnitTests, Infrastructure.IntegrationTests, Web.AcceptanceTests | `{"tools": [{"name": "dotnet", "at": ".github/workflows/build.yml:52"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | CleanArchitecture |  |  | . | dotnet, build, --no-restore, --configuration, Release | ci | dichiarato | .github/workflows/build.yml:58 | dotnet build --no-restore --configuration Release | Builds the whole solution; the build of Web also writes the OpenAPI document the clients are generated from. |  | `{"tools": [{"name": "dotnet", "at": ".github/workflows/build.yml:52"}, {"name": "node", "at": ".github/workflows/build.yml:42"}]}` | not measured | `[{"root": ".", "argv": ["dotnet", "restore"], "declared_in": ".github/workflows/build.yml:55"}]` | Warnings are errors (Directory.Build.props:5). In the checkout as it is no template symbol is defined, so this builds the SQLite, cookie login and Angular variant. |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Web.AcceptanceTests |  |  | . | pwsh, artifacts/bin/Web.AcceptanceTests/release/playwright.ps1, install, --with-deps, chromium | ci | dichiarato | .github/workflows/build.yml:62 | playwright.ps1 install --with-deps chromium | Installs the Chromium browser of Playwright; the script is written by the build of the test project. |  | `{"commands": [{"name": "dotnet build --no-restore --configuration Release", "at": ".github/workflows/build.yml:58"}]}` | not measured | `[{"root": ".", "argv": ["dotnet", "restore"], "declared_in": ".github/workflows/build.yml:55"}, {"root": ".", "argv": ["dotnet", "build", "--no-restore", "--configuration", "Release"], "declared_in": ".github/workflows/build.yml:58"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | dotnet, test, --no-build, --configuration, Release | ci | dichiarato | .github/workflows/build.yml:66 | dotnet test --no-build --configuration Release | Runs every NUnit test project of the solution. |  | `{"tools": [{"name": "dotnet", "at": ".github/workflows/build.yml:52"}, {"name": "node", "at": ".github/workflows/build.yml:42"}]}` | not measured | `[{"root": ".", "argv": ["dotnet", "restore"], "declared_in": ".github/workflows/build.yml:55"}, {"root": ".", "argv": ["dotnet", "build", "--no-restore", "--configuration", "Release"], "declared_in": ".github/workflows/build.yml:58"}, {"root": ".", "argv": ["pwsh", "artifacts/bin/Web.AcceptanceTests/release/playwright.ps1", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/build.yml:62"}]` | One run of three scopes: unit (Domain.UnitTests, Application.UnitTests), integration (Application.FunctionalTests) and ui (Web.AcceptanceTests). The two specs of the Angular client are not in it. | yes | dotnet test | integration |  |  |  |  |  |  |  |  |  |
| tests |  |  | build/build.ps1 | . | dotnet, test, $solution, --no-build, --configuration, $Configuration | project | dichiarato | build/build.ps1:39 | dotnet test $solution --no-build | The same run of the whole solution, from the local build script with its default target. |  |  | not measured | `[{"root": ".", "argv": ["dotnet", "build", "$solution", "--configuration", "$Configuration"], "declared_in": "build/build.ps1:12"}, {"root": "src/Web/ClientApp", "argv": ["npm", "ci"], "declared_in": "build/build.ps1:20"}, {"root": "src/Web/ClientApp", "argv": ["npm", "run", "build"], "declared_in": "build/build.ps1:22"}, {"root": "src/Web/ClientApp-React", "argv": ["npm", "ci"], "declared_in": "build/build.ps1:20"}, {"root": "src/Web/ClientApp-React", "argv": ["npm", "run", "build"], "declared_in": "build/build.ps1:22"}]` | $solution is CleanArchitecture.slnx and $Configuration defaults to Release (build/build.ps1:3 and :8). The script does not install the Playwright browser. | yes | dotnet test | integration | yes |  |  |  |  |  |  |  |  |
| tests |  |  | build/build.ps1 | . | dotnet, test, $project.FullName, --no-build, --configuration, $Configuration | project | dichiarato | build/build.ps1:35 | dotnet test $project.FullName | Each test project but the acceptance tests, with the target Basic of the local build script. |  |  | not measured | `[{"root": ".", "argv": ["dotnet", "build", "$solution", "--configuration", "$Configuration"], "declared_in": "build/build.ps1:12"}, {"root": "src/Web/ClientApp", "argv": ["npm", "ci"], "declared_in": "build/build.ps1:20"}, {"root": "src/Web/ClientApp", "argv": ["npm", "run", "build"], "declared_in": "build/build.ps1:22"}, {"root": "src/Web/ClientApp-React", "argv": ["npm", "ci"], "declared_in": "build/build.ps1:20"}, {"root": "src/Web/ClientApp-React", "argv": ["npm", "run", "build"], "declared_in": "build/build.ps1:22"}]` | Run once for every .csproj under tests whose name does not hold AcceptanceTests. | yes | dotnet test | integration | yes |  |  |  |  |  |  |  |  |
| builds | CleanArchitecture |  | build/build.ps1 | . | dotnet, build, $solution, --configuration, $Configuration | project | dichiarato | build/build.ps1:12 | dotnet build $solution | Builds the whole solution from the local build script. |  |  | not measured |  |  |  |  |  | yes |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | aspire, run | project | dichiarato | README.md:66 | aspire run | Starts the app host: the database, the Web API and the Angular client together, with the Aspire dashboard. |  | `{"tools": [{"name": "Aspire CLI", "at": "README.md:63"}, {"name": ".NET 10 SDK", "at": "README.md:19"}, {"name": "Node.js, for a client", "at": "README.md:20"}, {"name": "a container runtime, only with PostgreSQL or SQL Server", "at": "README.md:21"}]}` | not measured |  | The port of the client (resource webfrontend) is given by Aspire at run time. In the checkout as it is the database is SQLite. | yes |  |  |  | README-template.md:16 | yes | aspire.config.json:3 | 17000 | src/AppHost/Properties/launchSettings.json:8 | `[{"service": "Aspire dashboard (https)", "port": 17000, "port_in": "src/AppHost/Properties/launchSettings.json:8"}, {"service": "Aspire dashboard (http)", "port": 15000, "port_in": "src/AppHost/Properties/launchSettings.json:8"}, {"service": "webapi (https)", "port": 5001, "port_in": "src/Web/Properties/launchSettings.json:19"}, {"service": "webapi (http)", "port": 5000, "port_in": "src/Web/Properties/launchSettings.json:19"}]` |  |  |
| starts |  |  |  | . | dotnet, run, --project, .\src\AppHost | project | dichiarato | README.md:72 | dotnet run --project .\src\AppHost | The same start without the Aspire CLI. |  | `{"tools": [{"name": ".NET 10 SDK", "at": "README.md:19"}, {"name": "Node.js, for a client", "at": "README.md:20"}, {"name": "a container runtime, only with PostgreSQL or SQL Server", "at": "README.md:21"}]}` | not measured |  | The path is written with backslashes, as on Windows. | yes |  |  |  | README-template.md:22 | yes | src/AppHost/Properties/launchSettings.json:4 | 17000 | src/AppHost/Properties/launchSettings.json:8 | `[{"service": "Aspire dashboard (https)", "port": 17000, "port_in": "src/AppHost/Properties/launchSettings.json:8"}, {"service": "Aspire dashboard (http)", "port": 15000, "port_in": "src/AppHost/Properties/launchSettings.json:8"}, {"service": "webapi (https)", "port": 5001, "port_in": "src/Web/Properties/launchSettings.json:19"}, {"service": "webapi (http)", "port": 5000, "port_in": "src/Web/Properties/launchSettings.json:19"}]` |  |  |
| starts | AppHost |  |  | src/AppHost | dotnet, run | convention | dichiarato | src/AppHost/AppHost.csproj:4 | <OutputType>Exe</OutputType> | Starts the app host from its folder, with its first launch profile (https). |  |  | not measured |  |  |  |  |  |  |  |  |  | 17000 | src/AppHost/Properties/launchSettings.json:8 |  |  |  |
| starts | Web | Scalar API Reference |  | src/Web | dotnet, run | convention | dichiarato | src/Web/Web.csproj:1 | Microsoft.NET.Sdk.Web | Starts the Web API alone with its first launch profile (http), which opens /scalar; in Development it creates and seeds the SQLite database. |  | `{"env": [{"name": "ConnectionStrings__CleanArchitectureDb", "at": "src/Infrastructure/DependencyInjection.cs:17"}]}` | not measured |  | The connection string has a value in src/Web/appsettings.json:3. The second profile (https) adds https://localhost:5001 (src/Web/Properties/launchSettings.json:19). wwwroot holds no client in the checkout: the pages come from a dev server or from a published build. |  |  |  |  |  |  |  | 5000 | src/Web/Properties/launchSettings.json:9 |  |  |  |
| prepares | Web |  |  | src/Web/ClientApp | npm, install | project | dichiarato | src/Web/Web.csproj:42 | Command="npm install" | Installs the dependencies of the client while the Web project is published. | src/Web/ClientApp |  | not measured |  | $(SpaRoot) is ClientApp\ (src/Web/Web.csproj:7). |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Web |  |  | src/Web/ClientApp | npm, run, build, --, --configuration, production | project | dichiarato | src/Web/Web.csproj:44 | npm run build -- --configuration production | Builds the Angular client into the publish output of the Web project, with UseAngular. |  |  | not measured | `[{"root": "src/Web/ClientApp", "argv": ["npm", "install"], "declared_in": "src/Web/Web.csproj:42"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Web |  |  | src/Web/ClientApp | npm, run, build | project | dichiarato | src/Web/Web.csproj:46 | Command="npm run build" Condition= | Builds the React client, renamed ClientApp in the generated solution, into the publish output of the Web project, with UseReact. |  |  | not measured | `[{"root": "src/Web/ClientApp", "argv": ["npm", "install"], "declared_in": "src/Web/Web.csproj:42"}]` | Conditioned on an MSBuild property UseReact that no file sets: it never runs in the checkout as it is. |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | src/Web/ClientApp |  | build/build.ps1 | src/Web/ClientApp | npm, ci | project | dichiarato | build/build.ps1:20 | npm ci | Installs the dependencies of the Angular client from its lock file. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | src/Web/ClientApp |  | build/build.ps1 | src/Web/ClientApp | npm, run, build | project | dichiarato | build/build.ps1:22 | npm run build | Builds the Angular client from the local build script. |  |  | not measured | `[{"root": ".", "argv": ["dotnet", "build", "$solution", "--configuration", "$Configuration"], "declared_in": "build/build.ps1:12"}, {"root": "src/Web/ClientApp", "argv": ["npm", "ci"], "declared_in": "build/build.ps1:20"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | src/Web/ClientApp | Angular client |  | src/Web/ClientApp | npm, run, start | project | dichiarato | src/Web/ClientApp/package.json:6 | "start": "run-script-os" | Starts the dev server of the Angular client, through the script of the operating system; it generates the API client first. |  | `{"env": [{"name": "PORT", "at": "src/Web/ClientApp/package.json:9"}, {"name": "services__webapi__https__0", "at": "src/Web/ClientApp/proxy.conf.js:4"}], "services": [{"name": "Web API (webapi)", "at": "src/Web/ClientApp/proxy.conf.js:16"}], "files": [{"name": "src/Web/wwwroot/openapi/v1.json, written by the build of Web", "at": "src/Web/ClientApp/nswag.json:7"}]}` | not measured | `[{"root": ".", "argv": ["dotnet", "build", "$solution", "--configuration", "$Configuration"], "declared_in": "build/build.ps1:12"}, {"root": "src/Web/ClientApp", "argv": ["npm", "ci"], "declared_in": "build/build.ps1:20"}]` | The app host runs this script (src/AppHost/Program.cs:40) and gives PORT and the address of the API. The client's README names 4200, the default of ng serve without --port. |  |  |  |  |  |  |  |  |  |  | web |  |
| starts | src/Web/ClientApp | Angular client | src/Web/ClientApp/package.json | src/Web/ClientApp | ng, serve, --port, $PORT | project | dichiarato | src/Web/ClientApp/package.json:9 | ng serve --port $PORT | The dev server itself, everywhere but on Windows (script start:default). |  | `{"env": [{"name": "PORT", "at": "src/Web/ClientApp/package.json:9"}]}` | not measured |  |  |  |  |  | yes |  |  |  |  |  |  | web |  |
| starts | src/Web/ClientApp | Angular client | src/Web/ClientApp/package.json | src/Web/ClientApp | ng, serve, --port, %PORT% | project | dichiarato | src/Web/ClientApp/package.json:8 | ng serve --port %PORT% | The dev server itself on Windows (script start:windows). |  | `{"env": [{"name": "PORT", "at": "src/Web/ClientApp/package.json:8"}]}` | not measured |  |  |  |  |  | yes |  |  |  |  |  |  | web |  |
| prepares | src/Web/ClientApp |  |  | src/Web/ClientApp | npm, run, generate-api | project | dichiarato | src/Web/ClientApp/package.json:7 | npm run generate-api | Generates the API client before start and before build. |  |  | not measured |  |  |  |  |  |  | src/Web/ClientApp/package.json:10 |  |  |  |  |  |  |  |
| prepares | src/Web/ClientApp |  | src/Web/ClientApp/package.json | src/Web/ClientApp | nswag, run, /runtime:Net100 | project | dichiarato | src/Web/ClientApp/package.json:14 | nswag run /runtime:Net100 | Writes src/app/web-api-client.ts from the OpenAPI document. |  | `{"files": [{"name": "src/Web/wwwroot/openapi/v1.json, written by the build of Web", "at": "src/Web/ClientApp/nswag.json:7"}], "tools": [{"name": ".NET 10 runtime", "at": "src/Web/ClientApp/nswag.json:2"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | src/Web/ClientApp |  |  | src/Web/ClientApp | npm, run, build | project | dichiarato | src/Web/ClientApp/package.json:11 | "build": "ng build" | Builds the Angular client into dist (ng build, after generating the API client). |  | `{"files": [{"name": "src/Web/wwwroot/openapi/v1.json, written by the build of Web", "at": "src/Web/ClientApp/nswag.json:7"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | src/Web/ClientApp |  |  | src/Web/ClientApp | npm, run, watch | project | dichiarato | src/Web/ClientApp/package.json:12 | ng build --watch --configuration development | Builds the Angular client again at every change. |  |  | not measured |  | It does not end by itself, and it does not generate the API client first. |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | src/Web/ClientApp |  |  | src/Web/ClientApp | npm, run, test | project | dichiarato | src/Web/ClientApp/package.json:13 | "test": "ng test" | Runs the two specs of the Angular client with Vitest in jsdom. |  |  | not measured |  | No workflow and no script runs it. |  | vitest | unit |  |  |  | src/Web/ClientApp/angular.json:117 |  |  |  |  |  |
| prepares | src/Web/ClientApp-React |  | build/build.ps1 | src/Web/ClientApp-React | npm, ci | project | dichiarato | build/build.ps1:20 | npm ci | Installs the dependencies of the React client from its lock file. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | src/Web/ClientApp-React |  | build/build.ps1 | src/Web/ClientApp-React | npm, run, build | project | dichiarato | build/build.ps1:22 | npm run build | Builds the React client from the local build script. |  |  | not measured | `[{"root": ".", "argv": ["dotnet", "build", "$solution", "--configuration", "$Configuration"], "declared_in": "build/build.ps1:12"}, {"root": "src/Web/ClientApp-React", "argv": ["npm", "ci"], "declared_in": "build/build.ps1:20"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | src/Web/ClientApp-React | React client |  | src/Web/ClientApp-React | npm, run, start | project | dichiarato | src/Web/ClientApp-React/package.json:29 | "start": "vite" | Starts the Vite dev server of the React client; it generates the API client first. |  | `{"env": [{"name": "PORT", "at": "src/Web/ClientApp-React/vite.config.ts:16"}, {"name": "services__webapi__https__0", "at": "src/Web/ClientApp-React/vite.config.ts:5"}], "services": [{"name": "Web API (webapi)", "at": "src/Web/ClientApp-React/vite.config.ts:19"}], "files": [{"name": "src/Web/wwwroot/openapi/v1.json, written by the build of Web", "at": "src/Web/ClientApp-React/nswag.json:7"}]}` | not measured | `[{"root": ".", "argv": ["dotnet", "build", "$solution", "--configuration", "$Configuration"], "declared_in": "build/build.ps1:12"}, {"root": "src/Web/ClientApp-React", "argv": ["npm", "ci"], "declared_in": "build/build.ps1:20"}]` | The app host of the checkout starts src/Web/ClientApp, the Angular client; only in a generated React solution, where this folder has that name, does it run this script. The client's README names 44447, which no configuration holds. |  |  |  |  |  |  |  |  |  |  | web |  |
| starts | src/Web/ClientApp-React | React client |  | src/Web/ClientApp-React | npm, run, preview | project | dichiarato | src/Web/ClientApp-React/package.json:32 | vite preview | Serves the built React client locally. |  |  | not measured | `[{"root": "src/Web/ClientApp-React", "argv": ["npm", "run", "build"], "declared_in": "src/Web/ClientApp-React/package.json:31"}]` | The proxy is written for the dev server only (server.proxy); Vite's preview takes it by default when it has none of its own. |  |  |  |  |  |  |  |  |  |  | web |  |
| prepares | src/Web/ClientApp-React |  |  | src/Web/ClientApp-React | npm, run, generate-api | project | dichiarato | src/Web/ClientApp-React/package.json:28 | npm run generate-api | Generates the API client before start and before build. |  |  | not measured |  |  |  |  |  |  | src/Web/ClientApp-React/package.json:30 |  |  |  |  |  |  |  |
| prepares | src/Web/ClientApp-React |  | src/Web/ClientApp-React/package.json | src/Web/ClientApp-React | nswag, run, /runtime:Net100 | project | dichiarato | src/Web/ClientApp-React/package.json:34 | nswag run /runtime:Net100 | Writes src/web-api-client.ts from the OpenAPI document. |  | `{"files": [{"name": "src/Web/wwwroot/openapi/v1.json, written by the build of Web", "at": "src/Web/ClientApp-React/nswag.json:7"}], "tools": [{"name": ".NET 10 runtime", "at": "src/Web/ClientApp-React/nswag.json:2"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | src/Web/ClientApp-React |  |  | src/Web/ClientApp-React | npm, run, build | project | dichiarato | src/Web/ClientApp-React/package.json:31 | "build": "vite build" | Builds the React client into build (vite build, after generating the API client). |  | `{"files": [{"name": "src/Web/wwwroot/openapi/v1.json, written by the build of Web", "at": "src/Web/ClientApp-React/nswag.json:7"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | Domain.UnitTests |  |  | tests/Domain.UnitTests | dotnet, test | convention | dichiarato | tests/Domain.UnitTests/Domain.UnitTests.csproj:10 | Include="nunit" | Runs the tests of the Colour value object. | Domain |  | not measured |  |  |  | nunit | unit |  |  |  |  |  |  |  |  | tests/Domain.UnitTests/ValueObjects/ColourTests.cs:8 |
| tests | Application.UnitTests |  |  | tests/Application.UnitTests | dotnet, test | convention | dichiarato | tests/Application.UnitTests/Application.UnitTests.csproj:11 | Include="nunit" | Runs the tests of the behaviours, the exceptions and the mappings of the Application project. | Application |  | not measured |  |  |  | nunit | unit |  |  |  |  |  |  |  |  | tests/Application.UnitTests/Common/Behaviours/RequestLoggerTests.cs:10 |
| tests | Application.FunctionalTests |  |  | tests/Application.FunctionalTests | dotnet, test | convention | dichiarato | tests/Application.FunctionalTests/Application.FunctionalTests.csproj:12 | Include="nunit" | Runs the use cases against a real database, started in the test process. | Application, Infrastructure, Web | `{"services": [{"name": "the database resource, started by the tests through TestAppHost", "at": "tests/Application.FunctionalTests/FunctionalTestSetup.cs:21"}], "tools": [{"name": "a container runtime, only with PostgreSQL or SQL Server", "at": "README.md:21"}]}` | not measured |  | In the checkout as it is the database is a SQLite file. |  | nunit | integration |  |  |  |  |  |  |  |  | tests/Application.FunctionalTests/TodoLists/Queries/GetTodosTests.cs:7 |
| tests | Web.AcceptanceTests | Angular client |  | tests/Web.AcceptanceTests | dotnet, test | convention | dichiarato | tests/Web.AcceptanceTests/Web.AcceptanceTests.csproj:15 | Include="nunit" | Runs the Reqnroll features Home, Counter, Login and Weather in Chromium against the system the app host starts. | AppHost, Web, src/Web/ClientApp | `{"commands": [{"name": "playwright.ps1 install --with-deps chromium", "at": ".github/workflows/build.yml:62"}], "services": [{"name": "the whole system, started by the tests through AppHost", "at": "tests/Web.AcceptanceTests/AspireSetup.cs:20"}], "tools": [{"name": "node", "at": ".github/workflows/build.yml:42"}]}` | not measured |  | The address of the page is the endpoint of webfrontend, given by Aspire at run time (tests/Web.AcceptanceTests/Pages/BasePage.cs:5). In the checkout webfrontend is the Angular client. |  | nunit | ui |  |  |  |  |  |  |  | web | tests/Web.AcceptanceTests/Features/Login.feature:2 |
| prepares | Clean.Architecture.Solution.Template |  |  | . | dotnet, new, install, . | ci | dichiarato | .github/workflows/test-templates.yml:48 | dotnet new install . | Installs the templates from the checkout. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Clean.Architecture.Solution.Template |  |  | . | dotnet, new, ca-sln, --client-framework, ${{ matrix.client-framework }}, --database, ${{ matrix.database }}, --name, CleanArchitecture, --output, generated, --no-update-check | ci | dichiarato | .github/workflows/test-templates.yml:52 | dotnet new ca-sln | Generates one solution for each client framework and database into generated. |  |  | not measured | `[{"root": ".", "argv": ["dotnet", "new", "install", "."], "declared_in": ".github/workflows/test-templates.yml:48"}]` |  |  |  |  | yes |  |  |  |  |  |  |  |  |
| builds | Clean.Architecture.Solution.Template |  |  | generated | dotnet, build, --configuration, Release | ci | dichiarato | .github/workflows/test-templates.yml:61 | dotnet build --configuration Release | Builds the generated solution. |  |  | not measured | `[{"root": ".", "argv": ["dotnet", "new", "ca-sln", "--client-framework", "${{ matrix.client-framework }}", "--database", "${{ matrix.database }}", "--name", "CleanArchitecture", "--output", "generated", "--no-update-check"], "declared_in": ".github/workflows/test-templates.yml:52"}]` | The folder generated is not in the checkout. |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Clean.Architecture.Solution.Template |  |  | generated/src/Web/ClientApp | npm, ci | ci | dichiarato | .github/workflows/test-templates.yml:67 | npm ci | Installs the dependencies of the client of the generated solution, Angular or React. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Clean.Architecture.Solution.Template |  |  | generated/src/Web/ClientApp | npm, run, build | ci | dichiarato | .github/workflows/test-templates.yml:68 | npm run build | Builds the client of the generated solution, Angular or React. |  |  | not measured | `[{"root": "generated/src/Web/ClientApp", "argv": ["npm", "ci"], "declared_in": ".github/workflows/test-templates.yml:67"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Clean.Architecture.Solution.Template |  |  | generated | pwsh, artifacts/bin/Web.AcceptanceTests/release/playwright.ps1, install, --with-deps, chromium | ci | dichiarato | .github/workflows/test-templates.yml:73 | playwright.ps1 install --with-deps chromium | Installs Chromium for the acceptance tests of the generated solution. |  |  | not measured | `[{"root": "generated", "argv": ["dotnet", "build", "--configuration", "Release"], "declared_in": ".github/workflows/test-templates.yml:61"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | Clean.Architecture.Solution.Template | React client |  | generated | dotnet, test, --no-build, --configuration, Release | ci | dichiarato | .github/workflows/test-templates.yml:77 | dotnet test --no-build --configuration Release | Runs the tests of the generated solution; with the client framework react it is the only run that drives the React pages. |  |  | not measured | `[{"root": ".", "argv": ["dotnet", "new", "install", "."], "declared_in": ".github/workflows/test-templates.yml:48"}, {"root": ".", "argv": ["dotnet", "new", "ca-sln", "--client-framework", "${{ matrix.client-framework }}", "--database", "${{ matrix.database }}", "--name", "CleanArchitecture", "--output", "generated", "--no-update-check"], "declared_in": ".github/workflows/test-templates.yml:52"}, {"root": "generated", "argv": ["dotnet", "build", "--configuration", "Release"], "declared_in": ".github/workflows/test-templates.yml:61"}, {"root": "generated/src/Web/ClientApp", "argv": ["npm", "ci"], "declared_in": ".github/workflows/test-templates.yml:67"}, {"root": "generated/src/Web/ClientApp", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/test-templates.yml:68"}, {"root": "generated", "argv": ["pwsh", "artifacts/bin/Web.AcceptanceTests/release/playwright.ps1", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/test-templates.yml:73"}]` | Nine runs, one for each client framework (angular, react, none) and database (sqlite, sqlserver, postgresql); it also runs the unit and functional tests, and with none no interface test. |  | dotnet test | ui |  |  |  |  |  |  |  | web |  |
| prepares | Clean.Architecture.Solution.Template |  | build/test.ps1 | . | dotnet, new, ca-sln, --client-framework, $clientFramework, --database, $database, --name, CleanArchitecture, --output, $projectPath, --no-update-check | project | dichiarato | build/test.ps1:27 | dotnet new ca-sln --client-framework $clientFramework | Generates one solution under artifacts/template-tests from the installed template. |  | `{"commands": [{"name": "dotnet new install $pkg --force", "at": "build/repack.ps1:11"}]}` | not measured |  |  |  |  |  | yes |  |  |  |  |  |  |  |  |
| builds | Clean.Architecture.Solution.Template |  | build/test.ps1 | artifacts/template-tests | dotnet, build, --configuration, Release | project | dichiarato | build/test.ps1:34 | dotnet build --configuration Release | Builds one generated solution, in its folder under artifacts/template-tests. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Clean.Architecture.Solution.Template |  | build/test.ps1 | artifacts/template-tests | npm, ci | project | dichiarato | build/test.ps1:41 | npm ci | Installs the dependencies of the generated client, in src/Web/ClientApp of the generated solution. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Clean.Architecture.Solution.Template |  | build/test.ps1 | artifacts/template-tests | npm, run, build | project | dichiarato | build/test.ps1:43 | npm run build | Builds the generated client, in src/Web/ClientApp of the generated solution. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Clean.Architecture.Solution.Template |  | build/test.ps1 | artifacts/template-tests | pwsh, artifacts/bin/Web.AcceptanceTests/release/playwright.ps1, install, --with-deps, chromium | project | dichiarato | build/test.ps1:52 | playwright.ps1 install --with-deps chromium | Installs Chromium for the acceptance tests of one generated solution. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | Clean.Architecture.Solution.Template |  | build/test.ps1 | artifacts/template-tests | dotnet, test, --no-build, --configuration, Release | project | dichiarato | build/test.ps1:57 | dotnet test --no-build --configuration Release | Runs the tests of each generated solution on this machine. |  |  | not measured | `[{"root": ".", "argv": ["dotnet", "new", "ca-sln", "--client-framework", "$clientFramework", "--database", "$database", "--name", "CleanArchitecture", "--output", "$projectPath", "--no-update-check"], "declared_in": "build/test.ps1:27"}, {"root": "artifacts/template-tests", "argv": ["dotnet", "build", "--configuration", "Release"], "declared_in": "build/test.ps1:34"}, {"root": "artifacts/template-tests", "argv": ["npm", "ci"], "declared_in": "build/test.ps1:41"}, {"root": "artifacts/template-tests", "argv": ["npm", "run", "build"], "declared_in": "build/test.ps1:43"}, {"root": "artifacts/template-tests", "argv": ["pwsh", "artifacts/bin/Web.AcceptanceTests/release/playwright.ps1", "install", "--with-deps", "chromium"], "declared_in": "build/test.ps1:52"}]` | The folder is artifacts/template-tests/<client>-<database>, one for each chosen pair. |  | dotnet test | ui |  |  |  |  |  |  |  |  |  |
| builds | Clean.Architecture.Solution.Template |  | build/repack.ps1 | . | nuget, pack, CleanArchitecture.nuspec, -NoDefaultExcludes, -OutputDirectory, artifacts | project | dichiarato | build/repack.ps1:10 | nuget pack "CleanArchitecture.nuspec" -NoDefaultExcludes | Packs the templates into a local NuGet package. |  | `{"tools": [{"name": "nuget", "at": "build/repack.ps1:10"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Clean.Architecture.Solution.Template |  | build/repack.ps1 | . | dotnet, new, install, $pkg, --force | project | dichiarato | build/repack.ps1:11 | dotnet new install $pkg --force | Installs the templates from the local package. |  |  | not measured | `[{"root": ".", "argv": ["dotnet", "new", "uninstall", "Clean.Architecture.Solution.Template"], "declared_in": "build/repack.ps1:9"}, {"root": ".", "argv": ["nuget", "pack", "CleanArchitecture.nuspec", "-NoDefaultExcludes", "-OutputDirectory", "artifacts"], "declared_in": "build/repack.ps1:10"}]` |  |  |  |  | yes |  |  |  |  |  |  |  |  |
| builds | Clean.Architecture.Solution.Template |  |  | . | nuget, pack, CleanArchitecture.nuspec, -NoDefaultExcludes, -Version, ${{ steps.version.outputs.value }} | ci | dichiarato | .github/workflows/release.yml:56 | nuget pack CleanArchitecture.nuspec -NoDefaultExcludes -Version | Packs the templates into the NuGet package of a release, with the version of the tag. |  | `{"tools": [{"name": "nuget", "at": ".github/workflows/release.yml:23"}, {"name": "mono", "at": ".github/workflows/release.yml:29"}], "env": [{"name": "GITHUB_REF_NAME", "at": ".github/workflows/release.yml:33"}]}` | not measured | `[{"root": ".", "argv": ["sudo", "apt-get", "update", "&&", "sudo", "apt-get", "install", "-y", "mono-complete"], "declared_in": ".github/workflows/release.yml:29"}]` | Two steps before it rewrite template.json and the nuspec with jq and Python. |  |  |  | yes |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ConnectionStrings__CleanArchitectureDb | The configuration key ConnectionStrings:CleanArchitectureDb, in the form of a variable: the connection string of the database, which holds a password with PostgreSQL. | yes | Infrastructure, Web, Application.FunctionalTests | starts, tests | src/Infrastructure/DependencyInjection.cs:17 | yes | src/Web/appsettings.json:3 | `[{"where": "deployment", "at": "src/AppHost/Program.cs:26", "how": "reference"}, {"where": "script", "at": "tests/Application.FunctionalTests/Infrastructure/WebApiFactory.cs:15", "how": "reference"}]` |  |
| AZURE_KEY_VAULT_ENDPOINT | The address of the key vault whose secrets join the configuration. | no | Web | starts | src/Web/DependencyInjection.cs:41 | no |  |  | secrets from Azure Key Vault |
| OTEL_EXPORTER_OTLP_ENDPOINT | The endpoint the logs, metrics and traces are sent to; Aspire gives it when the app host starts the Web API. | no | ServiceDefaults | starts | src/ServiceDefaults/Extensions.cs:75 | no |  |  | telemetry export |
| ASPNETCORE_ENVIRONMENT | The environment name; in Development the Web API deletes, creates and seeds its database at start. | no | AppHost, Web, ServiceDefaults | starts, tests | src/AppHost/Extensions.cs:10, src/Web/Program.cs:17, src/ServiceDefaults/Extensions.cs:105 | no | src/AppHost/Extensions.cs:11 | `[{"where": "script", "at": "src/Web/Properties/launchSettings.json:11", "how": "literal"}, {"where": "script", "at": "src/Web/Properties/launchSettings.json:21", "how": "literal"}, {"where": "script", "at": "src/AppHost/Properties/launchSettings.json:10", "how": "literal"}, {"where": "script", "at": "src/AppHost/Properties/launchSettings.json:23", "how": "literal"}, {"where": "script", "at": "src/AppHost/Properties/launchSettings.json:34", "how": "literal"}, {"where": "deployment", "at": "src/AppHost/Extensions.cs:13", "how": "reference"}]` | creation and seed of the database, health endpoints |
| DOTNET_ENVIRONMENT | The environment name of the app host, read by .NET. | no | AppHost | starts | src/AppHost/Properties/launchSettings.json:11 | no |  | `[{"where": "script", "at": "src/AppHost/Properties/launchSettings.json:11", "how": "literal"}, {"where": "script", "at": "src/AppHost/Properties/launchSettings.json:24", "how": "literal"}, {"where": "script", "at": "src/AppHost/Properties/launchSettings.json:35", "how": "literal"}]` |  |
| DOTNET_DASHBOARD_OTLP_ENDPOINT_URL | The address where the Aspire dashboard receives telemetry, read by Aspire. | no | AppHost | starts | src/AppHost/Properties/launchSettings.json:12 | no |  | `[{"where": "script", "at": "src/AppHost/Properties/launchSettings.json:12", "how": "literal"}, {"where": "script", "at": "src/AppHost/Properties/launchSettings.json:25", "how": "literal"}]` |  |
| DOTNET_RESOURCE_SERVICE_ENDPOINT_URL | The address of the resource service the Aspire dashboard reads, read by Aspire. | no | AppHost | starts | src/AppHost/Properties/launchSettings.json:13 | no |  | `[{"where": "script", "at": "src/AppHost/Properties/launchSettings.json:13", "how": "literal"}, {"where": "script", "at": "src/AppHost/Properties/launchSettings.json:26", "how": "literal"}]` |  |
| ASPIRE_ALLOW_UNSECURED_TRANSPORT | Lets Aspire run without https, read by Aspire; the tests set it as a configuration key. | no | AppHost, Application.FunctionalTests, Web.AcceptanceTests | starts, tests | src/AppHost/Properties/launchSettings.json:22 | no |  | `[{"where": "script", "at": "src/AppHost/Properties/launchSettings.json:22", "how": "literal"}, {"where": "script", "at": "tests/Application.FunctionalTests/FunctionalTestSetup.cs:28", "how": "literal"}, {"where": "script", "at": "tests/Web.AcceptanceTests/AspireSetup.cs:27", "how": "literal"}]` | start of the app host over plain http |
| PORT | The port of the client's dev server. | no | src/Web/ClientApp, src/Web/ClientApp-React | starts | src/Web/ClientApp/package.json:8, src/Web/ClientApp/package.json:9, src/Web/ClientApp-React/vite.config.ts:16 | yes |  | `[{"where": "deployment", "at": "src/AppHost/Program.cs:43", "how": "reference"}]` |  |
| services__webapi__https__0 | The https address of the Web API the dev server proxies to. | no | src/Web/ClientApp, src/Web/ClientApp-React | starts | src/Web/ClientApp/proxy.conf.js:4, src/Web/ClientApp-React/vite.config.ts:5 | no |  | `[{"where": "deployment", "at": "src/AppHost/Program.cs:41", "how": "reference"}]` | calls of the pages to the API |
| services__webapi__http__0 | The http address of the Web API, when there is no https one. | no | src/Web/ClientApp, src/Web/ClientApp-React | starts | src/Web/ClientApp/proxy.conf.js:5, src/Web/ClientApp-React/vite.config.ts:6 | no |  | `[{"where": "deployment", "at": "src/AppHost/Program.cs:41", "how": "reference"}]` | calls of the pages to the API |
| NODE_ENV | With development, the Angular proxy does not check the certificate of the Web API. | no | src/Web/ClientApp | starts | src/Web/ClientApp/proxy.conf.js:17 | no |  |  | proxy that accepts the development certificate of the API |
| APPDATA | The folder of the certificate on Windows. | no | src/Web/ClientApp-React | prepares | src/Web/ClientApp-React/aspnetcore-https.cjs:7 | no |  |  | export of the HTTPS development certificate, in a script nothing calls |
| HOME | The folder of the certificate elsewhere. | no | src/Web/ClientApp-React | prepares | src/Web/ClientApp-React/aspnetcore-https.cjs:9 | no |  |  | export of the HTTPS development certificate, in a script nothing calls |
| npm_package_name | The name of the certificate, given by npm to the scripts it runs. | no | src/Web/ClientApp-React | prepares | src/Web/ClientApp-React/aspnetcore-https.cjs:14 | no |  |  | export of the HTTPS development certificate, in a script nothing calls |
| npm_config_legacy_peer_deps | An option of npm set for the autobuild of CodeQL. | no |  | builds | .github/workflows/codeql.yml:41 | no |  | `[{"where": "ci", "at": ".github/workflows/codeql.yml:41", "how": "literal"}]` |  |
| GITHUB_REF_NAME | The tag of the release, which gives the version; set by GitHub Actions. | no | Clean.Architecture.Solution.Template | release | .github/workflows/release.yml:33 | yes |  |  |  |
| GITHUB_OUTPUT | The file where a step writes its outputs; set by GitHub Actions. | no | Clean.Architecture.Solution.Template | release | .github/workflows/release.yml:33 | yes |  |  |  |
| RELEASE_NOTES | The text of the GitHub release, written into the nuspec. | no | Clean.Architecture.Solution.Template | release | .github/workflows/release.yml:51 | no | .github/workflows/release.yml:51 | `[{"where": "ci", "at": ".github/workflows/release.yml:43", "how": "reference"}]` | release notes of the package |
| NUGET_API_KEY | The short-lived key of nuget.org, an output of the OIDC login step used on the command line of the push. | yes | Clean.Architecture.Solution.Template | release | .github/workflows/release.yml:76 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:71", "how": "reference"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Web | Log in (Angular) | form | (ngSubmit)="login()" | The seeded administrator signs in to the Angular client; the account is created at every start in Development. | src/Web/ClientApp/src/api-authorization/login/login.component.html:3 | src/Web/Endpoints/Users.cs:12 | `{"from": "seed", "env": [], "at": "src/Infrastructure/Data/ApplicationDbContextInitialiser.cs:79", "user": "administrator@localhost"}` | tests of Web.AcceptanceTests, Display of the todo lists, Creation of a todo list, Update of a todo list, Deletion of a todo list, Creation of a todo item, Update of a todo item, Update of the details of a todo item, Deletion of a todo item, Display of the weather forecast, Logout of a user |
| Web | Log in (Angular) | form | (ngSubmit)="login()" | A person registers at /register and signs in to the Angular client; no confirmation is asked for. | src/Web/ClientApp/src/api-authorization/login/login.component.html:3 | src/Web/Endpoints/Users.cs:12 | `{"from": "registration", "env": [], "at": "src/Web/ClientApp/src/api-authorization/register/register.component.html:6"}` | Registration of a user, Login of a user |
| Web | Log in (React) | form | onSubmit={handleSubmit} | The seeded administrator signs in to the React client. | src/Web/ClientApp-React/src/components/api-authorization/LoginPage.jsx:32 | src/Web/Endpoints/Users.cs:12 | `{"from": "seed", "env": [], "at": "src/Infrastructure/Data/ApplicationDbContextInitialiser.cs:79", "user": "administrator@localhost"}` | tests of Clean.Architecture.Solution.Template, Display of the todo lists, Creation of a todo list, Update of a todo list, Deletion of a todo list, Creation of a todo item, Update of a todo item, Update of the details of a todo item, Deletion of a todo item, Display of the weather forecast, Logout of a user |
| Web | Log in (React) | form | onSubmit={handleSubmit} | A person registers at /register and signs in to the React client. | src/Web/ClientApp-React/src/components/api-authorization/LoginPage.jsx:32 | src/Web/Endpoints/Users.cs:12 | `{"from": "registration", "env": [], "at": "src/Web/ClientApp-React/src/components/api-authorization/RegisterPage.jsx:44"}` | Registration of a user, Login of a user |
| Web |  | token | AddBearerToken(IdentityConstants.BearerScheme) | With UseApiOnly a client posts its credentials to /api/Users/login and sends the bearer token it gets; the request file Web-webapi.http shows it. | src/Infrastructure/DependencyInjection.cs:48 | src/Infrastructure/DependencyInjection.cs:48 | `{"from": "seed", "env": [], "at": "src/Infrastructure/Data/ApplicationDbContextInitialiser.cs:79", "user": "administrator@localhost"}` | Authorization, validation and logging of a request |
| Web |  | form | AddIdentityCookies() | With a client, an API caller posts its credentials to /api/Users/login?useCookies=true and sends the identity cookie it gets. | src/Infrastructure/DependencyInjection.cs:63 | src/Web/Endpoints/Users.cs:12 | `{"from": "seed", "env": [], "at": "src/Infrastructure/Data/ApplicationDbContextInitialiser.cs:79", "user": "administrator@localhost"}` | Authorization, validation and logging of a request |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Every option of the template is in the checkout at once: both clients, the three database branches, the cookie and the bearer branch. A generated solution holds one client (or none) and one database; the nodes and arrows of an option carry `when`. | The conditions are template directives (`#if (UsePostgreSQL)` in C#, `<!--#if ...-->` in XML, `modifiers` in .template.config/template.json) that only `dotnet new` resolves. Built as it is, the C# sees none of the symbols defined: the `#else` branches hold, which are SQLite and, since `#if (!UseApiOnly)` is then true, the cookie login and the Angular folder src/Web/ClientApp. The two React lines of the publish target (src/Web/Web.csproj:46 and :53) are MSBuild conditions on a property UseReact that no tracked file sets: in the checkout only the Angular client is built at publish. |
| .template.config/template.json excludes, includes and renames files that are not in the repository (tests/Application.FunctionalTests/PostgreSQLTestDatabase.cs and its siblings, the appsettings files of that project, src/Web/Pages). | Rules left from an earlier layout of the tests; they match nothing at this commit. |
| No CI step runs the two specs of the Angular client, and no test of the client exists for React beyond the acceptance tests. | The workflows run only dotnet test (build.yml:66, test-templates.yml:77); ng test is declared in src/Web/ClientApp/package.json:13 and called by no workflow and no script. |
| The calls of the two clients are joined to the routes through the generated client web-api-client.ts, which is not in the checkout: that `listsClient.getTodoLists()` is GET /api/TodoLists, and that `usersClient.infoGET()` is GET /api/Users/manage/info, is not written in any tracked file. | NSwag writes the file from the OpenAPI document at start and build (nswag.json of each client; .gitignore:41-44). The project's own endpoints take their operation id from the handler's method name (EndpointRouteBuilderExtensions.cs, `WithName(handler.Method.Name)`) and nswag.json names clients by tag, so those joins follow a stated rule; the names for the Identity endpoints (infoGET, login, register) are NSwag's own. |
| The ten routes of the Identity API under /api/Users have no handler and no path in the project's code; they are listed from the summaries in src/Web/Infrastructure/IdentityApiOperationTransformer.cs:17-26. | `MapIdentityApi<ApplicationUser>()` (src/Web/Endpoints/Users.cs:12) adds them inside ASP.NET Core; what they read and write is the framework's. |
| The prefix /api/TodoLists, /api/TodoItems, /api/Users, /api/WeatherForecasts of each route group is not written: it is `/api/{ClassName}` built by reflection over the IEndpointGroup classes. | src/Web/Infrastructure/WebApplicationExtensions.cs:22 builds the prefix from `type.Name`; only the tail of a route (`{id}`, `UpdateDetail/{id}`, `logout`) is a literal. |
| The tables and columns of the database are not written anywhere: there are no migrations and no SQL. The store keys TodoLists, TodoItems, Users and Roles are the DbSet names; the Identity tables and the cascade that deletes the items of a deleted list are conventions of EF Core and ASP.NET Core Identity. | The schema is created from the model at start with EnsureCreatedAsync (ApplicationDbContextInitialiser.cs:46); the UI text "All items will be permanently deleted" has no line of code behind it. |
| No outgoing e-mail: the area communications is absent although the Identity API has confirmEmail, resendConfirmationEmail, forgotPassword and resetPassword. | No IEmailSender is registered in the project (src/Infrastructure/DependencyInjection.cs), so the framework's default sender, which sends nothing, is what those routes use. |
| No administration function: the Administrator role is seeded and the pipeline can check roles and policies, but no request asks for a role or a policy. | The only `[Authorize]` on a request is the bare one on GetTodosQuery (src/Application/TodoLists/Queries/GetTodos/GetTodos.cs:9); the endpoint groups only call RequireAuthorization(). |
| That the OTLP telemetry of the Web API reaches the Aspire dashboard, and that the Web API gets its connection string, and the client its PORT and `services__webapi__*` variables, from the app host is Aspire's behaviour: the arrows cite the declaration (WithReference, WithHttpEndpoint, UseOtlpExporter), not the values. | The app host builds those environment variables at run time; none of their values is in a file. |
| What is deployed to Azure, and how, is not established beyond the container app environment the app host names: no azure.yaml, no infrastructure files, no deployment workflow. | Aspire generates the deployment from the app host when it is published; .template.config/template.json:298 even excludes a local `.azure` folder from the template. |
| The health endpoints /health and /alive have no caller in the repository and are in no flow. | The app host and the tests wait for resources with Aspire's own health (WaitFor, WaitForResourceHealthyAsync) and no line names those paths. |
| Parts that are in the checkout and nothing uses: the Angular component src/Web/ClientApp/src/app/fetch-data (not declared in the module and without a route), src/Web/ClientApp/src/app/app.server.module.ts (no server build in angular.json), src/Web/ClientApp/src/polyfills.ts (angular.json names zone.js instead), src/Web/ClientApp-React/aspnetcore-https.cjs (no script calls it, though the React README says so). | No import, route, script or configuration refers to them. |
| src/Web/Web.http asks for routes the Web API does not have (/Identity/Account/Login, GET /api/TodoLists/1, GET /api/TodoItems with paging, PUT /api/TodoItems/UpdateItemDetails); src/Web/Web-webapi.http repeats two of them. | The request files were not updated when the endpoints changed; they are requests a person sends by hand, not code. |
| The folders .devcontainer, docs and .github (issue templates, funding, icon) and the root files of the repository (README.md, AGENTS.md, LICENSE, CODE_OF_CONDUCT.md, .editorconfig, .gitattributes, .gitignore) belong to no node below the whole system. | Tooling and documentation: the dev container only names an image and two editor extensions, docs holds the architecture decision records. |
| The two unseen nodes Generated API client stand for one generated file each; the OpenAPI document src/Web/wwwroot/openapi/v1.json, also generated and ignored, has no node. | It is a build output read once by NSwag, not something the running program reads or writes. |
| The two .env files of the React client (src/Web/ClientApp-React/.env and .env.development) were not opened. | Files of values are not read; no line of the client's code reads a variable from them (vite.config.ts reads only PORT and services__webapi__*, which the app host gives). |

### Of the graph

| what | class |
| --- | --- |
| every option of the template is in the checkout at once; nodes, routes and callers of one option carry `when`. Built as it is, the C# has no symbol defined, so the #else branches hold: SQLite, cookie login, the Angular folder | template_conditions |
| the prefix of every route of the project is not written: WebApplicationExtensions.MapEndpoints finds the IEndpointGroup classes by reflection and prefixes /api/{ClassName} (src/Web/Infrastructure/WebApplicationExtensions.cs:22); only the tail is a literal, so each route carries the piece of its line in `literal` | computed_path |
| the endpoint helpers MapGet, MapPost, MapPut, MapPatch and MapDelete are overloads of the project with the handler first and the pattern second (src/Web/Infrastructure/EndpointRouteBuilderExtensions.cs), the reverse of the framework's | wrapped_framework_call |
| ten routes under /api/Users are added by MapIdentityApi inside ASP.NET Core: no handler in the project, paths read from src/Web/Infrastructure/IdentityApiOperationTransformer.cs:17-26; methods of the eight unambiguous ones are the framework's | framework_route |
| /openapi/{documentName}.json, /scalar and the health endpoints take their path or their methods from the framework's and the library's defaults; MapScalarApiReference may add more than one path (the document name) | framework_route |
| 29 callers of the two clients go through a generated client (web-api-client.ts of each) that NSwag writes from the OpenAPI document before start and build and that git ignores: the join is client class = tag of the group (the endpoint class) and method = operation id (handler name, WithName), by the operationGenerationMode of nswag.json:43; the six joins to Identity routes (infoGET, login, register in each client) rest on NSwag's own naming and no tracked file proves them | generated_client |
| the generated files web-api-client.ts, wwwroot/openapi/v1.json, aspire-manifest.json and the SQLite file are stores of the build or of the run with no tracked file: named here, cited nowhere | generated_file |
| seven requests of Web.http and Web-webapi.http join no route: GET and POST /Identity/Account/Login, GET /api/TodoLists/1, GET /api/TodoItems with paging (twice), PUT /api/TodoItems/UpdateItemDetails (twice); the proxied prefixes /weatherforecast and /WeatherForecast of both dev servers join none either | stale_request |
| the address of the API is http(s) from services__webapi__* at run time, set by Aspire from WithReference (src/AppHost/Program.cs:41); the join of a page's call to the Web module holds by path and by that resource name | address_from_environment |
| the 17 handlers that only copy a field's value or its touched state are not listed as actions: login.component.html:9 and :15, register.component.html:12 and :21 (4, Angular), LoginPage.jsx (2), RegisterPage.jsx (4) and Todo.jsx (7, the change of an input, a select or the textarea); nor are the two-way ngModel bindings | not_enumerated |
| SyntheticEvent handlers of React are arrow functions inside the component: an action's handler names the inner function, or the state setter an inline arrow calls | anonymous_handler |
| the MediatR joins (sender.Send to the handler of the request type, Publish to the notification handler) are made by the library from the assembly scan of src/Application/DependencyInjection.cs:17; validators likewise by src/Application/DependencyInjection.cs:14 | dependency_injection |
| the event of the domain (TodoItemCompletedEvent) is raised in the setter of Done and published by the save interceptor: the link passes through BaseEntity.DomainEvents at run time | indirect_call |
| tables and columns are not written: no migration, no SQL; the schema comes from the model at start (EnsureCreatedAsync); the cascade that deletes the items of a list is a convention of EF Core | schema_from_model |
| no caller of /health, /alive, /openapi, of the routes refresh, confirmEmail, resendConfirmationEmail, forgotPassword, resetPassword, manage/2fa and POST manage/info in the clients; refresh has one in Web-webapi.http | no_caller |
| IdentityService.IsInRoleAsync, CreateUserAsync and DeleteUserAsync have no caller in the repository; AuthorizeAsync is reached only by a request with a policy, and none has one | unused_code |
| unused parts: src/Web/ClientApp/src/app/fetch-data, app.server.module.ts and polyfills.ts of the Angular client, aspnetcore-https.cjs of the React client | unused_code |
| the two clients declare the same npm name cleanarchitecture.web: `name` is null and the root names them; `declared_name` holds the npm name | ambiguous_name |
| two modules share the root `.`: the solution file and the NuGet package of the templates; the item template templates/ca-use-case is part of that package and has no module of its own | modules_of_one_folder |
| libraries without an entry in the service registry (MediatR, AutoMapper, FluentValidation, Scalar, NSwag, Moq, Respawn, Shouldly and the others) are in `libraries`, not in `technologies` | registry_entry_missing |
| the configuration files src/Web/ClientApp-React/.env and .env.development were not opened, and the listing of their names printed none; no code of the client reads a variable of theirs (no import.meta.env, only process.env.PORT and services__webapi__* in vite.config.ts) | file_of_values |
| the variables DOTNET_ENVIRONMENT, DOTNET_DASHBOARD_OTLP_ENDPOINT_URL, DOTNET_RESOURCE_SERVICE_ENDPOINT_URL and ASPIRE_ALLOW_UNSECURED_TRANSPORT are read by .NET and Aspire, not by a line of the project | framework_configuration |
| Google Fonts and the Scalar reference have no entry in the service registry: Google Fonts is named by its own name | registry_entry_missing |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| ServiceDefaults | no test file in src/ServiceDefaults | no test project references it | no_tests |
| Shared | no test file in src/Shared | only constants | no_tests |
| src/Web/ClientApp-React | no test file and no test script in the React client | only the acceptance tests of a generated React solution reach it | no_tests |
| src/Web/ClientApp-React | only interface tests reach the React client | package.json has no test script | no_unit_tests |
| src/Web/ClientApp | the screens Tasks and Register, the theme toggle and the click on Log out of the Angular client have no interface test | the features are Home, Counter, Login and Weather | no_ui_tests |
| src/Web/ClientApp-React | the screens Tasks and Register, the theme toggle and the click on Log out of the React client have no interface test; none runs in the checkout as it is | the features are Home, Counter, Login and Weather, and webfrontend is src/Web/ClientApp, the Angular client, until the template renames the React folder | no_ui_tests |
| AppHost | no debug command | no .vscode folder; src/AppHost/Properties/launchSettings.json holds launch profiles for dotnet run and for an IDE, with no debugger option | no_debug |
| Web | no debug command | no .vscode folder; src/Web/Properties/launchSettings.json holds launch profiles for dotnet run and for an IDE, with no debugger option | no_debug |
| src/Web/ClientApp | no debug command | no script and no configuration of a debugger; the code runs in the browser | no_debug |
| src/Web/ClientApp-React | no debug command | no script and no configuration of a debugger; the code runs in the browser | no_debug |
| src/Web/ClientApp-React | lint (eslint ./src/, package.json:33) | lint is none of the five kinds; there is no tracked eslint configuration either | other_kind |
| src/Web/ClientApp | the script ng (package.json:5) | it only forwards to the Angular CLI | other_kind |
| AppHost | the launch profile manifest (--publisher manifest --output-path aspire-manifest.json, launchSettings.json:31) | it writes the deployment manifest | other_kind |
| Clean.Architecture.Solution.Template | dotnet nuget push (release.yml:76), the rewriting of template.json and of the nuspec (release.yml:37 and :45), dotnet new uninstall (repack.ps1:9), dotnet new ca-usecase (README-template.md:40 and :46) and the dotnet new install of the published package (README.md:26, README-template.md:52) | release, removal, scaffolding and use of the product | other_kind |
| CleanArchitecture | the CodeQL autobuild and analysis (codeql.yml:38 and :44) | security analysis; the action holds its own commands | other_kind |
| src/Web/ClientApp | the port of the Angular dev server | package.json passes $PORT, which Aspire chooses (src/AppHost/Program.cs:43); 4200 is written only in the client's README, for a command without --port | port_not_declared |
| src/Web/ClientApp-React | the ports of vite and vite preview | vite.config.ts:16 reads PORT, which Aspire chooses; the README names 44447, which no configuration holds; vite preview has its own default | port_not_declared |
| Web.AcceptanceTests | the port of the page under test | GetEndpoint(Services.WebFrontend) gives the address at run time | port_not_declared |
| src/Web/ClientApp-React | src/Web/ClientApp-React/.env is a tracked file of values: its values were not read | the listing of its names, ^[A-Za-z_][A-Za-z0-9_]*=, printed none | environment_file |
| src/Web/ClientApp-React | src/Web/ClientApp-React/.env.development is a tracked file of values: its values were not read | the listing of its names, ^[A-Za-z_][A-Za-z0-9_]*=, printed none | environment_file |
| Web | the password in the PostgreSQL connection string, src/Web/appsettings.PostgreSQL.json:3 | a literal of the configuration, renamed to appsettings.json with the database postgresql | secret_in_source |
| Infrastructure | the password of the seeded administrator, src/Infrastructure/Data/ApplicationDbContextInitialiser.cs:83 | a literal of the code, used only in Development | secret_in_source |
| Web | the password of the seeded administrator, src/Web/Web.http:15 and src/Web/Web-webapi.http:5 | variables of the request files | secret_in_source |
| Web.AcceptanceTests | the password of the seeded administrator, LoginStepDefinitions.cs:29 and WeatherStepDefinitions.cs:15, and a wrong one, LoginStepDefinitions.cs:46 | literals of the steps that sign in | secret_in_source |
| Application.FunctionalTests | the passwords of the two test users, tests/Application.FunctionalTests/Infrastructure/TestApp.cs:40 and :45 | literals of the fixture; the tests create the users and mock the current user, they do not sign in | secret_in_source |
| Web | Azure Key Vault needs an Azure identity | DefaultAzureCredential (src/Web/DependencyInjection.cs:46); only when AZURE_KEY_VAULT_ENDPOINT is set | external_account_required |
| AppHost | a deployment needs an Azure subscription | the container app environment and the Azure databases of src/AppHost/Program.cs | external_account_required |
| Clean.Architecture.Solution.Template | the release needs the nuget.org account the OIDC login names | .github/workflows/release.yml:71 | external_account_required |
|  | what Renovate runs, and the presets it extends | renovate.json:4-7 names presets of the service | outside_repository |
| Web | no file declares the publish of the Web project, nor the start of the published Web API that serves the built client | the target PublishRunWebpack hangs on dotnet publish, which no script, workflow or document writes; Aspire runs it when it deploys | not_established |
| AppHost | whether the app host installs the npm packages of the client before its start script | the CI job starts it through the acceptance tests with no npm ci of its own; the installation would be a behaviour of AddJavaScriptApp, not a line of the project | not_established |
| AppHost | whether Aspire needs the three variables of the launch profile when it is started without a profile, and how the dashboard asks for its login | Aspire reads them and makes the dashboard's token; no line of the project does | not_established |
| Web | the variables DefaultAzureCredential reads | read inside Azure.Identity, named nowhere in the project | not_established |
|  | SkipNSwag, set for the CodeQL autobuild (codeql.yml:40), is in no environment entry | no tracked file reads it | not_established |
| CleanArchitecture | commands of a client or of a database other than Angular and SQLite in the checkout as it is | the conditions are resolved only by dotnet new: the commands of the other options hold in a generated solution | not_established |
