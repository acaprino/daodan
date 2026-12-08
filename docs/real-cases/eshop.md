# eShop (`eshop`)

Written by `python tests/references/case_pages.py` from the references in `examples/eshop/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/dotnet/eShop |
| commit | 913acea66708a59595351174cee9b29f37179d29 |
| licence | MIT |
| why | real .NET service system: 28 projects in three solutions under central package management, an Aspire AppHost that launches services by folder path, RabbitMQ integration events, gRPC, Blazor and MAUI clients, Playwright tests in npm |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 104 |
| flows | 39 |
| flow steps | 200 |
| modules | 29 |
| entry points | 208 |
| routes joined to callers | 37 |
| external calls | 21 |
| stores | 24 |
| declared commands | 52 |
| proposed commands | 8 |
| environment variables | 32 |
| of which secret | 10 |
| logins | 10 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eShop | altro |  |  |  | The «AdventureWorks» reference online store: .NET services started by an Aspire AppHost, with web, mobile and hybrid clients. | . | `[{"at": "src/eShop.AppHost/AppHost.cs:4", "has": "DistributedApplication.CreateBuilder"}]` |  |  |  |  |  |  |
| Online store | applicazione |  | eShop | Browser | The Blazor site of the store: catalog, shopping bag, checkout, orders and chat assistant. | src/WebApp, src/WebAppComponents | `[{"at": "src/WebApp/Program.cs:30", "has": "MapRazorComponents<App>"}]` |  |  |  |  |  |  |
| Mobile app | applicazione |  | eShop | Android phone, iPhone, Mac, Windows PC | The .NET MAUI client of the store (XAML and view models), which runs on mock services until the settings turn them off. | src/ClientApp | `[{"at": "src/ClientApp/ClientApp.csproj:18", "has": "<UseMaui>true</UseMaui>"}]` |  |  |  |  |  |  |
| Hybrid app | applicazione |  | eShop | Android phone, iPhone, Mac, Windows PC | The MAUI client that hosts the catalog pages in a BlazorWebView. | src/HybridApp, src/WebAppComponents | `[{"at": "src/HybridApp/MauiProgram.cs:22", "has": "AddMauiBlazorWebView"}]` |  |  |  |  |  |  |
| Webhook client | applicazione |  | eShop | Browser | The Blazor site that registers a webhook and shows the messages received about paid orders. | src/WebhookClient | `[{"at": "src/WebhookClient/Program.cs:25", "has": "MapRazorComponents<App>"}]` |  |  |  |  |  |  |
| Identity service | autenticazione |  | eShop |  | The OpenID Connect server (Duende IdentityServer with ASP.NET Identity) that signs in the users of every client. | src/Identity.API | `[{"at": "src/Identity.API/Program.cs:18", "has": "AddIdentityServer"}]` |  |  |  |  |  |  |
| Catalog API | servizio o API |  | eShop |  | The HTTP service of the product catalog, with pictures, semantic search and the stock check. | src/Catalog.API | `[{"at": "src/Catalog.API/Program.cs:26", "has": "MapCatalogApi"}]` |  |  |  |  |  |  |
| Basket API | servizio o API |  | eShop |  | The gRPC service that keeps the basket of each customer in Redis. | src/Basket.API | `[{"at": "src/Basket.API/Program.cs:12", "has": "MapGrpcService<BasketService>"}]` |  |  |  |  |  |  |
| Ordering API | servizio o API |  | eShop |  | The HTTP service of the orders: commands, queries, order statuses and events for the other services. | src/Ordering.API, src/Ordering.Domain | `[{"at": "src/Ordering.API/Program.cs:21", "has": "MapOrdersApiV1"}]` |  |  |  |  |  |  |
| Order processor | servizio o API |  | eShop |  | The background process that confirms the orders once their grace period is over. | src/OrderProcessor | `[{"at": "src/OrderProcessor/Extensions/Extensions.cs:19", "has": "AddHostedService<GracePeriodManagerService>"}]` |  |  |  |  |  |  |
| Payment processor | servizio o API |  | eShop |  | The process that simulates the payment of an order when its stock is confirmed. | src/PaymentProcessor | `[{"at": "src/PaymentProcessor/Program.cs:6", "has": "OrderStatusChangedToStockConfirmedIntegrationEventHandler"}]` |  |  |  |  |  |  |
| Webhooks API | servizio o API |  | eShop |  | The HTTP service that keeps the webhook subscriptions and sends the webhooks when the events arrive. | src/Webhooks.API | `[{"at": "src/Webhooks.API/Program.cs:20", "has": "MapWebHooksApiV1"}]` |  |  |  |  |  |  |
| Mobile BFF | gateway |  | eShop |  | The YARP proxy «mobile-bff» that the AppHost starts and configures: it forwards /api/catalog, /api/orders and /identity to the services for the mobile clients. | src/eShop.AppHost/Extensions.cs::ConfigureMobileBffRoutes | `[{"at": "src/eShop.AppHost/AppHost.cs:62", "has": "AddYarp(\"mobile-bff\")"}]` |  |  |  |  |  |  |
| AppHost | altro |  | eShop |  | The Aspire orchestrator: it declares containers, databases and projects, starts them together and hands each one its addresses and connection strings. | src/eShop.AppHost, aspire.config.json, .aspire/settings.json | `[{"at": "src/eShop.AppHost/AppHost.cs:105", "has": "builder.Build().Run()"}]` |  |  |  |  |  |  |
| Event bus | coda |  | eShop | RabbitMQ | The integration event bus on RabbitMQ: one direct exchange, one queue per service and routing on the name of the event type. | src/EventBus, src/EventBusRabbitMQ | `[{"at": "src/EventBusRabbitMQ/RabbitMQEventBus.cs:20", "has": "eshop_event_bus"}]` |  |  |  |  |  |  |
| Service defaults | funzionalità |  | eShop |  | The code every service shares: health checks, telemetry, token validation, OpenAPI and the database migration at start. | src/eShop.ServiceDefaults, src/Shared | `[{"at": "src/eShop.ServiceDefaults/Extensions.cs:16", "has": "AddServiceDefaults"}]` |  |  |  |  |  |  |
| Catalog database | database |  | eShop | Postgres | The database «catalogdb» with items, brands, types and the integration event log. | src/Catalog.API/Infrastructure/CatalogContext.cs, src/Catalog.API/Infrastructure/EntityConfigurations, src/Catalog.API/Infrastructure/Migrations | `[{"at": "src/eShop.AppHost/AppHost.cs:17", "has": "AddDatabase(\"catalogdb\")"}]` |  |  |  |  |  |  |
| Ordering database | database |  | eShop | Postgres | The database «orderingdb», schema ordering: orders, order items, buyers, payment methods, card types and handled requests. | src/Ordering.Infrastructure | `[{"at": "src/eShop.AppHost/AppHost.cs:19", "has": "AddDatabase(\"orderingdb\")"}]` |  |  |  |  |  |  |
| Identity database | database |  | eShop | Postgres | The database «identitydb» with the tables of ASP.NET Identity. | src/Identity.API/Data | `[{"at": "src/eShop.AppHost/AppHost.cs:18", "has": "AddDatabase(\"identitydb\")"}]` |  |  |  |  |  |  |
| Webhooks database | database |  | eShop | Postgres | The database «webhooksdb» with the webhook subscriptions. | src/Webhooks.API/Infrastructure, src/Webhooks.API/Migrations | `[{"at": "src/eShop.AppHost/AppHost.cs:20", "has": "AddDatabase(\"webhooksdb\")"}]` |  |  |  |  |  |  |
| Basket store | database |  | eShop | Redis | The Redis keys /basket/{id}: the store of record of the baskets, not a cache. | src/Basket.API/Repositories | `[{"at": "src/Basket.API/Repositories/RedisBasketRepository.cs:13", "has": "\"/basket/\""}]` |  |  |  |  |  |  |
| Tests | altro |  | eShop |  | The test projects of the services and the Playwright journeys in a browser. | tests, e2e, playwright.config.ts, package.json, package-lock.json | `[{"at": ".github/workflows/pr-validation.yml:29", "has": "dotnet test --solution eShop.Web.slnf"}]` |  |  |  |  |  |  |
| Catalog | schermata |  | Online store | Browser | The home page with the paged list of products and the brand and type filters. | src/WebApp/Components/Pages/Catalog, src/WebAppComponents/Catalog | `[{"at": "src/WebApp/Components/Pages/Catalog/Catalog.razor:1", "has": "@page \"/\""}]` | GET / |  |  |  |  |  |
| Product page | schermata |  | Online store | Browser | The page of one product, with the button that puts it in the shopping bag. | src/WebApp/Components/Pages/Item, src/WebAppComponents/Item | `[{"at": "src/WebApp/Components/Pages/Item/ItemPage.razor:1", "has": "@page \"/item/{itemId:int}\""}]` | GET /item/{itemId}, POST /item/{itemId} |  |  |  |  |  |
| Shopping bag | schermata |  | Online store | Browser | The page with the lines of the basket, their quantities and the way to the checkout. | src/WebApp/Components/Pages/Cart, src/WebApp/Components/Layout/CartMenu.razor | `[{"at": "src/WebApp/Components/Pages/Cart/CartPage.razor:1", "has": "@page \"/cart\""}]` | GET /cart, POST /cart |  |  |  |  |  |
| Checkout | schermata |  | Online store | Browser | The page with the shipping address and the button that places the order. | src/WebApp/Components/Pages/Checkout | `[{"at": "src/WebApp/Components/Pages/Checkout/Checkout.razor:1", "has": "@page \"/checkout\""}]` | GET /checkout, POST /checkout |  |  |  |  |  |
| Orders | schermata |  | Online store | Browser | The page with the orders of the customer, reloaded when the status of an order changes. | src/WebApp/Components/Pages/User/Orders.razor, src/WebApp/Components/Pages/User/OrdersRefreshOnStatusChange.razor, src/WebApp/Services/OrderingService.cs | `[{"at": "src/WebApp/Components/Pages/User/Orders.razor:1", "has": "@page \"/user/orders\""}]` | GET /user/orders |  |  |  |  |  |
| Sign in and log out | autenticazione |  | Online store | Browser | The user menu and the two pages that start the OpenID Connect sign-in and the log-out, with the session in a cookie. | src/WebApp/Components/Pages/User/LogIn.razor, src/WebApp/Components/Pages/User/LogOut.razor, src/WebApp/Components/Layout/UserMenu.razor, src/WebApp/Services/LogOutService.cs, src/WebApp/Extensions/Extensions.cs::AddAuthenticationServices | `[{"at": "src/WebApp/Extensions/Extensions.cs:72", "has": ".AddOpenIdConnect("}]` | GET /user/login, POST /user/logout |  |  |  |  |  |
| Chat assistant | schermata |  | Online store | Browser | The chat pane that answers with a language model and can search the catalog and fill the basket; it exists only when a model is configured. | src/WebApp/Components/Chatbot | `[{"at": "src/WebApp/Components/Chatbot/ChatState.cs:78", "has": "_chatClient.GetResponseAsync"}]` |  |  |  |  |  |  |
| Basket state | funzionalità |  | Online store |  | The basket logic of the site: it reads and updates the basket over gRPC, completes it with catalog data and creates the order at checkout. | src/WebApp/Services/BasketState.cs, src/WebApp/Services/BasketService.cs, src/WebApp/Services/IBasketState.cs, src/WebApp/Services/BasketItem.cs, src/WebApp/Services/BasketCheckoutInfo.cs | `[{"at": "src/WebApp/Extensions/Extensions.cs:31", "has": "AddGrpcClient<Basket.BasketClient>"}]` |  |  |  |  |  |  |
| Order status notifications | coda |  | Online store |  | The consumers of the six order status events, which notify the open pages of the buyer. | src/WebApp/Services/OrderStatus | `[{"at": "src/WebApp/Extensions/Extensions.cs:45", "has": "AddSubscription<OrderStatusChangedToAwaitingValidationIntegrationEvent"}]` |  |  |  |  |  |  |
| Product image forwarder | gateway |  | Online store |  | The forwarder of /product-images/{id} to the picture of the product in the Catalog API. | src/WebApp/Program.cs, src/WebApp/Services/ProductImageUrlProvider.cs | `[{"at": "src/WebApp/Program.cs:32", "has": "MapForwarder(\"/product-images/{id}\""}]` |  |  |  |  |  |  |
| Login (mobile app) | schermata |  | Mobile app | Android phone, iPhone, Mac, Windows PC | The entry screen, which opens the login of the identity service in the system browser. | src/ClientApp/Views/LoginView.xaml, src/ClientApp/Views/LoginView.xaml.cs, src/ClientApp/ViewModels/LoginViewModel.cs, src/ClientApp/Services/Identity, src/ClientApp/Views/MauiAuthenticationBrowser.cs | `[{"at": "src/ClientApp/AppShell.xaml:36", "has": "Route=\"Login\""}]` |  |  |  |  |  |  |
| Catalog (mobile app) | schermata |  | Mobile app | Android phone, iPhone, Mac, Windows PC | The CATALOG tab with the products and the brand and type filters. | src/ClientApp/Views/CatalogView.xaml, src/ClientApp/Views/CatalogView.xaml.cs, src/ClientApp/Views/FiltersView.xaml, src/ClientApp/Views/FiltersView.xaml.cs, src/ClientApp/ViewModels/CatalogViewModel.cs, src/ClientApp/Services/Catalog | `[{"at": "src/ClientApp/AppShell.xaml:44", "has": "Route=\"Catalog\""}]` |  |  |  |  |  |  |
| Product page (mobile app) | schermata |  | Mobile app | Android phone, iPhone, Mac, Windows PC | The detail of one product, with the button that adds it to the basket. | src/ClientApp/Views/CatalogItemView.xaml, src/ClientApp/Views/CatalogItemView.xaml.cs, src/ClientApp/ViewModels/CatalogItemViewModel.cs | `[{"at": "src/ClientApp/AppShell.xaml.cs:32", "has": "\"ViewCatalogItem\""}]` |  |  |  |  |  |  |
| Cart (mobile app) | schermata |  | Mobile app | Android phone, iPhone, Mac, Windows PC | The CART screen with the lines of the basket, read and written over gRPC. | src/ClientApp/Views/BasketView.xaml, src/ClientApp/Views/BasketView.xaml.cs, src/ClientApp/ViewModels/BasketViewModel.cs, src/ClientApp/Services/Basket | `[{"at": "src/ClientApp/AppShell.xaml.cs:33", "has": "\"Basket\""}]` |  |  |  |  |  |  |
| Checkout (mobile app) | schermata |  | Mobile app | Android phone, iPhone, Mac, Windows PC | The CHECKOUT screen that sums up the order and places it. | src/ClientApp/Views/CheckoutView.xaml, src/ClientApp/Views/CheckoutView.xaml.cs, src/ClientApp/ViewModels/CheckoutViewModel.cs, src/ClientApp/Services/Order | `[{"at": "src/ClientApp/AppShell.xaml.cs:36", "has": "\"Checkout\""}]` |  |  |  |  |  |  |
| Orders (mobile app) | schermata |  | Mobile app | Android phone, iPhone, Mac, Windows PC | The ORDERS tab with the orders of the customer and the detail of one order, where it can be cancelled. | src/ClientApp/Views/ProfileView.xaml, src/ClientApp/Views/ProfileView.xaml.cs, src/ClientApp/ViewModels/ProfileViewModel.cs, src/ClientApp/Views/OrderDetailView.xaml, src/ClientApp/Views/OrderDetailView.xaml.cs, src/ClientApp/ViewModels/OrderDetailViewModel.cs, src/ClientApp/Services/Order | `[{"at": "src/ClientApp/AppShell.xaml:58", "has": "Route=\"Profile\""}]` |  |  |  |  |  |  |
| Map (mobile app) | schermata |  | Mobile app | Android phone, iPhone, Mac | The MAP tab with the map of the stores, hidden on Windows. | src/ClientApp/Views/MapView.xaml, src/ClientApp/Views/MapView.xaml.cs, src/ClientApp/ViewModels/MapViewModel.cs | `[{"at": "src/ClientApp/AppShell.xaml:53", "has": "Route=\"Map\""}]` |  |  |  |  |  |  |
| Settings (mobile app) | schermata |  | Mobile app | Android phone, iPhone, Mac, Windows PC | The SETTINGS screen: mock or real services, the addresses of identity, catalog, basket and orders, and the location. | src/ClientApp/Views/SettingsView.xaml, src/ClientApp/Views/SettingsView.xaml.cs, src/ClientApp/ViewModels/SettingsViewModel.cs, src/ClientApp/Services/Settings | `[{"at": "src/ClientApp/AppShell.xaml.cs:34", "has": "\"Settings\""}]` |  |  |  |  |  |  |
| Native shell (hybrid app) | altro |  | Hybrid app | Android phone, iPhone, Mac, Windows PC | The MAUI window with the BlazorWebView that hosts the pages. | src/HybridApp/MainPage.xaml, src/HybridApp/MainPage.xaml.cs, src/HybridApp/MauiProgram.cs, src/HybridApp/App.xaml.cs, src/HybridApp/Platforms | `[{"at": "src/HybridApp/MainPage.xaml:8", "has": "<BlazorWebView"}]` |  |  |  |  |  |  |
| Catalog (hybrid app) | schermata |  | Hybrid app | Native shell (hybrid app) | The catalog page inside the web view, built with the components shared with the site. | src/HybridApp/Components/Pages/Catalog, src/HybridApp/Services/CatalogService.cs | `[{"at": "src/HybridApp/Components/Pages/Catalog/Catalog.razor:1", "has": "@page \"/\""}]` |  |  |  |  |  |  |
| Product page (hybrid app) | schermata |  | Hybrid app | Native shell (hybrid app) | The page of one product inside the web view, without a basket. | src/HybridApp/Components/Pages/Item, src/HybridApp/Services/ProductImageUrlProvider.cs | `[{"at": "src/HybridApp/Components/Pages/Item/ItemPage.razor:1", "has": "@page \"/item/{itemId:int}\""}]` |  |  |  |  |  |  |
| Order management | schermata |  | Webhook client | Browser | The home page with the registered webhooks and the messages received. | src/WebhookClient/Components/Pages/Home, src/WebhookClient/Services/WebHooksClient.cs | `[{"at": "src/WebhookClient/Components/Pages/Home/Home.razor:4", "has": "Order management"}]` | GET / |  |  |  |  |  |
| Register a new webhook | schermata |  | Webhook client | Browser | The page that registers the «OrderPaid» webhook with a token. | src/WebhookClient/Components/Pages/AddWebhook.razor, src/WebhookClient/Services/WebHooksClient.cs | `[{"at": "src/WebhookClient/Components/Pages/AddWebhook.razor:1", "has": "@page \"/add-webhook\""}]` | GET /add-webhook |  |  |  |  |  |
| Webhook receiver | servizio o API |  | Webhook client |  | The two routes the Webhooks API calls: the check of the address and the delivery of the message, which is kept in memory. | src/WebhookClient/Endpoints/WebhookEndpoints.cs, src/WebhookClient/Services/HooksRepository.cs, src/WebhookClient/Services/WebHookReceived.cs | `[{"at": "src/WebhookClient/Endpoints/WebhookEndpoints.cs:31", "has": "MapPost(\"/webhook-received\""}]` | OPTIONS /check, POST /webhook-received |  |  |  |  |  |
| Log in and log out (webhook client) | autenticazione |  | Webhook client | Browser | The «Log in» button, the protected page that starts the OpenID Connect sign-in and the log-out route. | src/WebhookClient/Components/Pages/LogIn.razor, src/WebhookClient/Components/Layout/UserMenu.razor, src/WebhookClient/Endpoints/AuthenticationEndpoints.cs, src/WebhookClient/Extensions/Extensions.cs::AddAuthenticationServices | `[{"at": "src/WebhookClient/Extensions/Extensions.cs:48", "has": ".AddOpenIdConnect("}]` | GET /login, POST /logout |  |  |  |  |  |
| Login | schermata |  | Identity service | Browser | The login, logout and access denied pages of the identity service. | src/Identity.API/Quickstart/Account, src/Identity.API/Views/Account, src/Identity.API/Services/EFLoginService.cs | `[{"at": "src/Identity.API/Views/Account/Login.cshtml:15", "has": "Login</h1>"}]` | GET /Account/Login, POST /Account/Login, GET /Account/Logout, POST /Account/Logout, GET /Account/AccessDenied |  |  |  |  |  |
| Consent | schermata |  | Identity service | Browser | The page where the user grants or denies an application the scopes it asks for. | src/Identity.API/Quickstart/Consent, src/Identity.API/Views/Consent | `[{"at": "src/Identity.API/Quickstart/Consent/ConsentController.cs:11", "has": "class ConsentController"}]` | GET /Consent, POST /Consent |  |  |  |  |  |
| Client Application Permissions | schermata |  | Identity service | Browser | The page where the user revokes the access granted to an application. | src/Identity.API/Quickstart/Grants, src/Identity.API/Views/Grants | `[{"at": "src/Identity.API/Views/Grants/Index.cshtml:5", "has": "Client Application Permissions"}]` | GET /Grants, POST /Grants/Revoke |  |  |  |  |  |
| User Code | schermata |  | Identity service | Browser | The pages of the device code flow: typing the code and confirming it. | src/Identity.API/Quickstart/Device, src/Identity.API/Views/Device | `[{"at": "src/Identity.API/Views/Device/UserCodeCapture.cshtml:5", "has": "User Code"}]` | GET /Device, POST /Device/UserCodeCapture, POST /Device/Callback |  |  |  |  |  |
| Home and diagnostics | schermata |  | Identity service | Browser | The home page of the identity service, its error page and the page with the data of the session. | src/Identity.API/Quickstart/Home, src/Identity.API/Quickstart/Diagnostics, src/Identity.API/Views/Home, src/Identity.API/Views/Diagnostics, src/Identity.API/Views/Shared | `[{"at": "src/Identity.API/Quickstart/Home/HomeController.cs:8", "has": "class HomeController"}]` |  |  |  |  |  |  |
| OpenID Connect endpoints | servizio o API |  | Identity service |  | The OpenID Connect endpoints of IdentityServer (authorization, token, end of session) with the clients, scopes and resources declared in memory. | src/Identity.API/Configuration/Config.cs, src/Identity.API/Program.cs, src/Identity.API/Services/ProfileService.cs | `[{"at": "src/Identity.API/Program.cs:34", "has": "AddInMemoryClients"}]` |  |  |  |  |  |  |
| User seed | funzionalità |  | Identity service |  | The creation, at start, of the two test users alice and bob. | src/Identity.API/UsersSeed.cs | `[{"at": "src/Identity.API/UsersSeed.cs:8", "has": "FindByNameAsync(\"alice\")"}]` |  |  |  |  |  |  |
| Catalog queries | servizio o API |  | Catalog API |  | The read routes of the catalog: paged list, by id, by name, by brand and type, facet counts, brands and types. | src/Catalog.API/Apis/CatalogApi.cs::GetAllItemsV1, src/Catalog.API/Apis/CatalogApi.cs::GetAllItems, src/Catalog.API/Apis/CatalogApi.cs::GetItemsByIds, src/Catalog.API/Apis/CatalogApi.cs::GetItemById, src/Catalog.API/Apis/CatalogApi.cs::GetItemsByName, src/Catalog.API/Apis/CatalogApi.cs::GetCatalogFacets, src/Catalog.API/Apis/CatalogApi.cs::GetItemsByBrandAndTypeId, src/Catalog.API/Apis/CatalogApi.cs::GetItemsByBrandId, src/Catalog.API/Model | `[{"at": "src/Catalog.API/Apis/CatalogApi.cs:27", "has": "v2.MapGet(\"/items\", GetAllItems)"}]` | GET /api/catalog/items, GET /api/catalog/items/by, GET /api/catalog/items/{id}, GET /api/catalog/items/by/{name}, GET /api/catalog/items/facets, GET /api/catalog/items/type/{typeId}/brand/{brandId?}, GET /api/catalog/items/type/all/brand/{brandId?}, GET /api/catalog/catalogtypes, GET /api/catalog/catalogbrands |  |  |  |  |  |
| Product pictures | servizio o API |  | Catalog API |  | The route that returns the picture of a product from the pictures folder. | src/Catalog.API/Apis/CatalogApi.cs::GetItemPictureById | `[{"at": "src/Catalog.API/Apis/CatalogApi.cs:47", "has": "\"/items/{id:int}/pic\""}]` | GET /api/catalog/items/{id}/pic |  |  |  |  |  |
| Pictures folder | filesystem |  | Catalog API |  | The folder Pics with one .webp file per product, read at every picture request. | src/Catalog.API/Pics | `[{"at": "src/Catalog.API/Program.cs:9", "has": "\"Pics\""}]` |  |  |  |  |  |  |
| Semantic search | funzionalità |  | Catalog API |  | The search by closeness of meaning: it computes the embedding of the text and orders the products by distance; without a model it falls back to the search by name. | src/Catalog.API/Apis/CatalogApi.cs::GetItemsBySemanticRelevanceV1, src/Catalog.API/Apis/CatalogApi.cs::GetItemsBySemanticRelevance, src/Catalog.API/Services | `[{"at": "src/Catalog.API/Services/CatalogAI.cs:61", "has": "GenerateVectorAsync(text)"}]` | GET /api/catalog/items/withsemanticrelevance/{text}, GET /api/catalog/items/withsemanticrelevance |  |  |  |  |  |
| Catalog item changes | servizio o API |  | Catalog API |  | The routes that create, update and delete a product; a price change publishes an event. | src/Catalog.API/Apis/CatalogApi.cs::UpdateItemV1, src/Catalog.API/Apis/CatalogApi.cs::UpdateItem, src/Catalog.API/Apis/CatalogApi.cs::CreateItem, src/Catalog.API/Apis/CatalogApi.cs::DeleteItemById, src/Catalog.API/IntegrationEvents/CatalogIntegrationEventService.cs | `[{"at": "src/Catalog.API/Apis/CatalogApi.cs:110", "has": "api.MapPost(\"/items\", CreateItem)"}]` | PUT /api/catalog/items, PUT /api/catalog/items/{id}, POST /api/catalog/items, DELETE /api/catalog/items/{id} |  |  |  |  |  |
| Order event consumers (catalog) | coda |  | Catalog API |  | The consumers that check the stock of an order awaiting validation and remove it when the order is paid. | src/Catalog.API/IntegrationEvents/EventHandling, src/Catalog.API/IntegrationEvents/Events | `[{"at": "src/Catalog.API/Extensions/Extensions.cs:32", "has": "AddSubscription<OrderStatusChangedToAwaitingValidationIntegrationEvent"}]` |  |  |  |  |  |  |
| Catalog seed | funzionalità |  | Catalog API |  | The filling of the catalog at start, when the items table is empty. | src/Catalog.API/Infrastructure/CatalogContextSeed.cs | `[{"at": "src/Catalog.API/Infrastructure/CatalogContextSeed.cs:23", "has": "context.CatalogItems.Any()"}]` |  |  |  |  |  |  |
| Catalog seed data | filesystem |  | Catalog API |  | The file Setup/catalog.json with the sample products, read from disk at the first start. | src/Catalog.API/Setup | `[{"at": "src/Catalog.API/Infrastructure/CatalogContextSeed.cs:25", "has": "\"Setup\", \"catalog.json\""}]` |  |  |  |  |  |  |
| Basket gRPC service | servizio o API |  | Basket API |  | The gRPC service BasketApi.Basket: it reads, updates and deletes the basket of the user of the token. | src/Basket.API/Grpc, src/Basket.API/Proto, src/Basket.API/Model | `[{"at": "src/Basket.API/Proto/basket.proto:7", "has": "service Basket"}]` | POST /BasketApi.Basket/GetBasket, POST /BasketApi.Basket/UpdateBasket, POST /BasketApi.Basket/DeleteBasket |  |  |  |  |  |
| Order started consumer | coda |  | Basket API |  | The consumer that deletes the basket of a user when their order has started. | src/Basket.API/IntegrationEvents | `[{"at": "src/Basket.API/Extensions/Extensions.cs:19", "has": "AddSubscription<OrderStartedIntegrationEvent"}]` |  |  |  |  |  |  |
| Order queries | servizio o API |  | Ordering API |  | The read routes: one order, the orders of the user, the card types. | src/Ordering.API/Apis/OrdersApi.cs::GetOrderAsync, src/Ordering.API/Apis/OrdersApi.cs::GetOrdersByUserAsync, src/Ordering.API/Apis/OrdersApi.cs::GetCardTypesAsync, src/Ordering.API/Application/Queries | `[{"at": "src/Ordering.API/Apis/OrdersApi.cs:14", "has": "api.MapGet(\"/\", GetOrdersByUserAsync)"}]` | GET /api/orders/{orderId}, GET /api/orders, GET /api/orders/cardtypes |  |  |  |  |  |
| Order commands | servizio o API |  | Ordering API |  | The routes and commands that create an order, draft it, cancel it, ship it and change its status, each in one transaction. | src/Ordering.API/Apis/OrdersApi.cs::CreateOrderAsync, src/Ordering.API/Apis/OrdersApi.cs::CreateOrderDraftAsync, src/Ordering.API/Apis/OrdersApi.cs::CancelOrderAsync, src/Ordering.API/Apis/OrdersApi.cs::ShipOrderAsync, src/Ordering.API/Application/Commands, src/Ordering.API/Application/Validations, src/Ordering.API/Application/Behaviors | `[{"at": "src/Ordering.API/Apis/OrdersApi.cs:17", "has": "api.MapPost(\"/\", CreateOrderAsync)"}]` | POST /api/orders, POST /api/orders/draft, PUT /api/orders/cancel, PUT /api/orders/ship |  |  |  |  |  |
| Event consumers (ordering) | coda |  | Ordering API |  | The consumers of grace period, stock confirmed or rejected and payment succeeded or failed, which send the command that changes the status. | src/Ordering.API/Application/IntegrationEvents/EventHandling | `[{"at": "src/Ordering.API/Extensions/Extensions.cs:55", "has": "AddSubscription<GracePeriodConfirmedIntegrationEvent"}]` |  |  |  |  |  |  |
| Order event publishing | funzionalità |  | Ordering API |  | The domain event handlers that record an integration event at each status change, and the service that publishes them once the transaction is committed. | src/Ordering.API/Application/DomainEventHandlers, src/Ordering.API/Application/IntegrationEvents/OrderingIntegrationEventService.cs, src/Ordering.API/Application/IntegrationEvents/Events | `[{"at": "src/Ordering.API/Application/IntegrationEvents/OrderingIntegrationEventService.cs:24", "has": "_eventBus.PublishAsync(logEvt.IntegrationEvent)"}]` |  |  |  |  |  |  |
| Ordering domain | funzionalità |  | Ordering API |  | The Order and Buyer aggregates with the rules of the status changes and the domain events. | src/Ordering.Domain | `[{"at": "src/Ordering.Domain/AggregatesModel/OrderAggregate/Order.cs:99", "has": "SetAwaitingValidationStatus"}]` |  |  |  |  |  |  |
| Grace period check | lavoro a orario |  | Order processor |  | The loop that at intervals looks for the orders submitted longer ago than the grace period and publishes their confirmation. | src/OrderProcessor/Services | `[{"at": "src/OrderProcessor/Services/GracePeriodManagerService.cs:34", "has": "Task.Delay(delayTime"}]` |  |  |  |  |  |  |
| Simulated payment | coda |  | Payment processor |  | The consumer that, when the stock is confirmed, publishes payment succeeded or failed according to the option PaymentSucceeded: there is no real payment processor. | src/PaymentProcessor/IntegrationEvents | `[{"at": "src/PaymentProcessor/IntegrationEvents/EventHandling/OrderStatusChangedToStockConfirmedIntegrationEventHandler.cs:21", "has": "options.CurrentValue.PaymentSucceeded"}]` |  |  |  |  |  |  |
| Webhook subscription routes | servizio o API |  | Webhooks API |  | The routes that list, create and delete the subscriptions of the user. | src/Webhooks.API/Apis, src/Webhooks.API/Model | `[{"at": "src/Webhooks.API/Apis/WebHooksApi.cs:35", "has": "api.MapPost(\"/\""}]` | GET /api/webhooks, GET /api/webhooks/{id}, POST /api/webhooks, DELETE /api/webhooks/{id} |  |  |  |  |  |
| Event consumers (webhooks) | coda |  | Webhooks API |  | The consumers of order paid, order shipped and price changed; the third does nothing. | src/Webhooks.API/IntegrationEvents | `[{"at": "src/Webhooks.API/Extensions/Extensions.cs:23", "has": "AddSubscription<OrderStatusChangedToPaidIntegrationEvent"}]` |  |  |  |  |  |  |
| Webhook sender | funzionalità |  | Webhooks API |  | The check of the grant address with an OPTIONS request and the delivery of the messages with POST to the subscribed addresses. | src/Webhooks.API/Services | `[{"at": "src/Webhooks.API/Services/WebhooksSender.cs:32", "has": "client.SendAsync(request)"}]` |  |  |  |  |  |  |
| Integration event log entry | entità |  | Event bus | Catalog database, Ordering database | The row a service writes in the same transaction as its data, before it publishes the event, with the state of the publication. | src/IntegrationEventLogEF, store:catalogdb/IntegrationEventLog, store:orderingdb/ordering.IntegrationEventLog | `[{"at": "src/IntegrationEventLogEF/IntegrationLogExtensions.cs:9", "has": "ToTable(\"IntegrationEventLog\")"}]` |  |  |  |  |  |  |
| Catalog item | entità |  | Catalog database | Catalog database | A product of the catalog, with price, stock, picture and embedding. | src/Catalog.API/Model/CatalogItem.cs, store:catalogdb/Catalog | `[{"at": "src/Catalog.API/Infrastructure/EntityConfigurations/CatalogItemEntityTypeConfiguration.cs:8", "has": "ToTable(\"Catalog\")"}]` |  |  |  |  |  |  |
| Catalog brand | entità |  | Catalog database | Catalog database | The brand of a product. | src/Catalog.API/Model/CatalogBrand.cs, store:catalogdb/CatalogBrand | `[{"at": "src/Catalog.API/Infrastructure/EntityConfigurations/CatalogBrandEntityTypeConfiguration.cs:8", "has": "ToTable(\"CatalogBrand\")"}]` |  |  |  |  |  |  |
| Catalog type | entità |  | Catalog database | Catalog database | The type of a product. | src/Catalog.API/Model/CatalogType.cs, store:catalogdb/CatalogType | `[{"at": "src/Catalog.API/Infrastructure/EntityConfigurations/CatalogTypeEntityTypeConfiguration.cs:8", "has": "ToTable(\"CatalogType\")"}]` |  |  |  |  |  |  |
| Order | entità |  | Ordering database | Ordering database | An order with its items, its address and its status. | src/Ordering.Domain/AggregatesModel/OrderAggregate, store:orderingdb/ordering.orders, store:orderingdb/ordering.orderItems | `[{"at": "src/Ordering.Infrastructure/EntityConfigurations/OrderEntityTypeConfiguration.cs:7", "has": "ToTable(\"orders\")"}]` |  |  |  |  |  |  |
| Buyer | entità |  | Ordering database | Ordering database | Who placed at least one order, with their payment methods. | src/Ordering.Domain/AggregatesModel/BuyerAggregate/Buyer.cs, src/Ordering.Domain/AggregatesModel/BuyerAggregate/PaymentMethod.cs, store:orderingdb/ordering.buyers, store:orderingdb/ordering.paymentmethods | `[{"at": "src/Ordering.Infrastructure/EntityConfigurations/BuyerEntityTypeConfiguration.cs:8", "has": "ToTable(\"buyers\")"}]` |  |  |  |  |  |  |
| Card type | entità |  | Ordering database | Ordering database | The three card types accepted, written at start. | src/Ordering.Domain/AggregatesModel/BuyerAggregate/CardType.cs, store:orderingdb/ordering.cardtypes | `[{"at": "src/Ordering.Infrastructure/EntityConfigurations/CardTypeEntityTypeConfiguration.cs:8", "has": "ToTable(\"cardtypes\")"}]` |  |  |  |  |  |  |
| Client request | entità |  | Ordering database | Ordering database | The id of a command request already handled, so that it is not run twice. | src/Ordering.Infrastructure/Idempotency, store:orderingdb/ordering.requests | `[{"at": "src/Ordering.Infrastructure/EntityConfigurations/ClientRequestEntityTypeConfiguration.cs:8", "has": "ToTable(\"requests\")"}]` |  |  |  |  |  |  |
| User | entità |  | Identity database | Identity database | A user of the store, with credentials, address and card data. | src/Identity.API/Models/ApplicationUser.cs, store:identitydb/AspNetUsers | `[{"at": "src/Identity.API/Models/ApplicationUser.cs:4", "has": "class ApplicationUser : IdentityUser"}]` |  |  |  |  |  |  |
| Webhook subscription | entità |  | Webhooks database | Webhooks database | The address one kind of event is sent to, with the token and the user who registered it. | src/Webhooks.API/Model/WebhookSubscription.cs, store:webhooksdb/Subscriptions | `[{"at": "src/Webhooks.API/Migrations/20230925222606_Initial.cs:16", "has": "name: \"Subscriptions\""}]` |  |  |  |  |  |  |
| Customer basket | entità |  | Basket store | Basket store | The basket of one customer: the list of products and quantities, in JSON under the key of their id. | src/Basket.API/Model/CustomerBasket.cs, src/Basket.API/Model/BasketItem.cs, store:redis//basket/{id} | `[{"at": "src/Basket.API/Repositories/RedisBasketRepository.cs:37", "has": "StringSetAsync(GetBasketKey(basket.BuyerId)"}]` |  |  |  |  |  |  |
| Service tests | altro |  | Tests |  | The nine .NET test projects: unit tests with MSTest and functional tests with xUnit, which start containers with Aspire. | tests | `[{"at": "tests/Catalog.FunctionalTests/CatalogApiFixture.cs:10", "has": "class CatalogApiFixture"}]` |  |  |  |  |  |  |
| Browser tests | altro |  | Tests |  | The Playwright journeys on the online store: browsing, shopping bag and checkout, with the AppHost started by the runner. | e2e, playwright.config.ts, package.json, package-lock.json | `[{"at": "playwright.config.ts:11", "has": "testDir: './e2e'"}]` |  |  |  |  |  |  |
| Customer | attore | external |  |  | Who looks at the catalog, fills the basket and orders, from the site or the apps. |  | `[{"at": "src/WebApp/Components/Pages/Checkout/Checkout.razor:56", "has": "Place order"}]` |  | src/WebApp/Components/Pages/Catalog/Catalog.razor:1, src/ClientApp/AppShell.xaml:44 |  |  |  |  |
| Webhook operator | attore | external |  |  | Who registers a webhook and watches the messages about paid orders. |  | `[{"at": "src/WebhookClient/Components/Pages/AddWebhook.razor:7", "has": "Register a new webhook"}]` |  | src/WebhookClient/Components/Pages/AddWebhook.razor:7 |  |  |  |  |
| Developer | attore | external |  |  | Who starts the system locally, runs the tests and deploys it. |  | `[{"at": "README.md:52", "has": "aspire run"}]` |  | README.md:52 |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser where the online store, the webhook client and the pages of the identity service open. |  | `[{"at": "playwright.config.ts:28", "has": "devices['Desktop Chrome']"}]` |  | playwright.config.ts:28, src/WebApp/Program.cs:30 |  |  |  |  |
| Android phone | dispositivo | external |  |  | The Android device the mobile app and the hybrid app run on. |  | `[{"at": "src/ClientApp/ClientApp.csproj:4", "has": "net10.0-android"}]` |  | src/ClientApp/ClientApp.csproj:4, src/HybridApp/HybridApp.csproj:4 |  |  |  |  |
| iPhone | dispositivo | external |  |  | The iOS device the mobile app and the hybrid app run on. |  | `[{"at": "src/ClientApp/ClientApp.csproj:4", "has": "net10.0-ios"}]` |  | src/ClientApp/ClientApp.csproj:4, src/HybridApp/HybridApp.csproj:4 |  |  |  |  |
| Mac | dispositivo | external |  |  | The Mac the two apps run on with Mac Catalyst. |  | `[{"at": "src/ClientApp/ClientApp.csproj:4", "has": "net10.0-maccatalyst"}]` |  | src/ClientApp/ClientApp.csproj:4, src/HybridApp/HybridApp.csproj:4 |  |  |  |  |
| Windows PC | dispositivo | external |  |  | The Windows PC the two apps run on as an MSIX package; the target is added only when building on Windows. |  | `[{"at": "src/ClientApp/ClientApp.csproj:5", "has": "net10.0-windows10.0.19041.0"}]` |  | src/ClientApp/ClientApp.csproj:5, src/HybridApp/HybridApp.csproj:5 |  |  |  |  |
| Postgres | database | external |  |  | The PostgreSQL server (image ankane/pgvector) that hosts the four databases. |  | `[{"at": "src/eShop.AppHost/AppHost.cs:12", "has": "AddPostgres(\"postgres\")"}]` |  | src/eShop.AppHost/AppHost.cs:12, src/eShop.AppHost/eShop.AppHost.csproj:17 | postgresql | provider | relational database of the services | container started by the AppHost, Npgsql connection |
| Redis | database | external |  |  | The Redis server where the Basket API keeps the baskets. |  | `[{"at": "src/eShop.AppHost/AppHost.cs:9", "has": "AddRedis(\"redis\")"}]` |  | src/eShop.AppHost/AppHost.cs:9, src/Basket.API/Extensions/Extensions.cs:14 | redis | provider | store of the baskets | container started by the AppHost, StackExchange.Redis client |
| RabbitMQ | coda | external |  |  | The broker the event bus runs on. |  | `[{"at": "src/eShop.AppHost/AppHost.cs:10", "has": "AddRabbitMQ(\"eventbus\")"}]` |  | src/eShop.AppHost/AppHost.cs:10, src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs:21 | rabbitmq | provider | broker of the integration events | container started by the AppHost, AMQP protocol |
| Azure OpenAI | servizio o API | external |  |  | The deployments gpt-4.1-mini and text-embedding-3-small that the AppHost creates in Microsoft Foundry when the configuration asks for them. |  | `[{"at": "src/eShop.AppHost/Extensions.cs:55", "has": "gpt-4.1-mini"}]` |  | src/eShop.AppHost/Extensions.cs:55, src/Catalog.API/Extensions/Extensions.cs:45, src/WebApp/Extensions/Extensions.cs:104 | azure.openai | provider | chat and embedding models | API calls to Microsoft Foundry deployments, only with UseFoundry |
| Ollama | servizio o API | external |  |  | The local alternative to the Azure models, written in the code and not active. |  | `[{"at": "src/eShop.AppHost/Extensions.cs:71", "has": "AddOllama(\"ollama\")"}]` |  | src/eShop.AppHost/Extensions.cs:71, src/eShop.AppHost/AppHost.cs:88 | ollama | provider | local chat and embedding models | container with API calls, switched off by the constant useOllama = false |
| Azure Container Apps | servizio o API | external |  |  | The Azure environment the system is deployed to. |  | `[{"at": "src/eShop.AppHost/AppHost.cs:7", "has": "AddAzureContainerAppEnvironment(\"aca\")"}]` |  | src/eShop.AppHost/AppHost.cs:7, README.md:130 | azure.containerapps | provider | deployment environment | publication of the AppHost model with aspire deploy |
| Google Maps | servizio o API | external |  |  | The map service the MAP tab uses on Android; the manifest holds a placeholder in place of the key. |  | `[{"at": "src/ClientApp/Platforms/Android/AndroidManifest.xml:4", "has": "com.google.android.geo.API_KEY"}]` |  | src/ClientApp/Platforms/Android/AndroidManifest.xml:4, src/ClientApp/MauiProgram.cs:50 | gcp.maps | provider | maps in the mobile app | SDK on the device, with the key in the Android manifest |
| Github Actions | servizio o API | external |  |  | Where the build, the service tests, the browser tests and the Markdown check run. |  | `[{"at": ".github/workflows/pr-validation.yml:1", "has": "eShop Pull Request Validation"}]` |  | .github/workflows/pr-validation.yml:1, .github/workflows/pr-validation-maui.yml:1, .github/workflows/playwright.yml:1, .github/workflows/markdownlint.yml:1 | github.actions | provider | continuous integration | workflows started by pushes and pull requests |
| Azure Pipelines | servizio o API | external |  |  | The internal Microsoft pipeline that builds the solution at every push to main. |  | `[{"at": "ci.yml:20", "has": "1ES.Unofficial.PipelineTemplate.yml"}]` |  | ci.yml:20 | azure-pipelines | provider | internal build with compliance checks | 1ES pipeline started by pushes to main |

## 4. Flows

### Sign-in to the online store

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Customer, Sign in and log out, OpenID Connect endpoints, Login, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in and log out | the «Sign in» link of the user menu, or a protected page |

**Effects**

| node | what |
| --- | --- |
| Sign in and log out | the session cookie with the saved tokens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Sign in and log out | the click on «Sign in» | attiva | src/WebApp/Components/Layout/UserMenu.razor:25 | aria-label="Sign in" |
| 2 | Sign in and log out | OpenID Connect endpoints | the authorization request of the client webapp | chiama | src/WebApp/Extensions/Extensions.cs:75 | options.Authority = identityUrl |
| 3 | OpenID Connect endpoints | Login | the redirect to the login page | attiva | src/Identity.API/Quickstart/Account/AccountController.cs:40 | Login(string returnUrl) |
| 4 | Customer | Login | user name and password | attiva | src/Identity.API/Views/Account/Login.cshtml:48 | login-submit |
| 5 | User | Login | the check of the credentials | legge | src/Identity.API/Quickstart/Account/AccountController.cs:95 | PasswordSignInAsync |
| 6 | Login | OpenID Connect endpoints | the return to the authorization request | trasferisce | src/Identity.API/Quickstart/Account/AccountController.cs:111 | Redirect(model.ReturnUrl) |
| 7 | OpenID Connect endpoints | Sign in and log out | the authorization code and the tokens | trasferisce | src/Identity.API/Configuration/Config.cs:93 | signin-oidc |

### Log-out from the online store

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Customer, Sign in and log out, OpenID Connect endpoints, Login |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in and log out | the log out item of the user menu |

**Effects**

| node | what |
| --- | --- |
| Sign in and log out | the session cookie deleted |
| Login | the session of the identity service closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Sign in and log out | the submission of the log out form | attiva | src/WebApp/Components/Layout/UserMenu.razor:17 | action="user/logout" |
| 2 | Sign in and log out | OpenID Connect endpoints | the end of session request | chiama | src/WebApp/Services/LogOutService.cs:12 | SignOutAsync(OpenIdConnectDefaults.AuthenticationScheme) |
| 3 | OpenID Connect endpoints | Login | the redirect to the logout page | attiva | src/Identity.API/Quickstart/Account/AccountController.cs:147 | Logout(string logoutId) |

### Sign-in from the mobile app

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Customer, Login (mobile app), OpenID Connect endpoints, Login, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login (mobile app) | the «Login» button, with the real services switched on in the settings |

**Effects**

| node | what |
| --- | --- |
| Login (mobile app) | the token saved in the secure storage of the device and the move to the catalog |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Login (mobile app) | the tap on «Login» | attiva | src/ClientApp/Views/LoginView.xaml:73 | SignInCommand |
| 2 | Login (mobile app) | OpenID Connect endpoints | the authorization request of the client maui | chiama | src/ClientApp/Services/Identity/IdentityService.cs:137 | Authority = _settingsService.IdentityEndpointBase |
| 3 | OpenID Connect endpoints | Login | the redirect to the login page | attiva | src/Identity.API/Quickstart/Account/AccountController.cs:40 | Login(string returnUrl) |
| 4 | Customer | Login | user name and password | attiva | src/Identity.API/Views/Account/Login.cshtml:48 | login-submit |
| 5 | User | Login | the check of the credentials | legge | src/Identity.API/Quickstart/Account/AccountController.cs:95 | PasswordSignInAsync |
| 6 | Login | OpenID Connect endpoints | the return to the authorization request through the loading redirect page | trasferisce | src/Identity.API/Quickstart/Account/AccountController.cs:107 | LoadingPage("Redirect", model.ReturnUrl) |
| 7 | OpenID Connect endpoints | Login (mobile app) | the return to the app with the code and the tokens | trasferisce | src/Identity.API/Configuration/Config.cs:54 | MauiCallback |

### Log-in to the webhook client

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Webhook operator, Log in and log out (webhook client), OpenID Connect endpoints, Login, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in and log out (webhook client) | the «Log in» button |

**Effects**

| node | what |
| --- | --- |
| Log in and log out (webhook client) | the session cookie of the webhook client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Webhook operator | Log in and log out (webhook client) | the click on «Log in» | attiva | src/WebhookClient/Components/Layout/UserMenu.razor:14 | @onclick="@LogIn" |
| 2 | Log in and log out (webhook client) | OpenID Connect endpoints | the authorization request of the client webhooksclient | chiama | src/WebhookClient/Extensions/Extensions.cs:51 | options.Authority = identityUrl |
| 3 | OpenID Connect endpoints | Login | the redirect to the login page | attiva | src/Identity.API/Quickstart/Account/AccountController.cs:40 | Login(string returnUrl) |
| 4 | Webhook operator | Login | user name and password | attiva | src/Identity.API/Views/Account/Login.cshtml:48 | login-submit |
| 5 | User | Login | the check of the credentials | legge | src/Identity.API/Quickstart/Account/AccountController.cs:95 | PasswordSignInAsync |
| 6 | Login | OpenID Connect endpoints | the return to the authorization request | trasferisce | src/Identity.API/Quickstart/Account/AccountController.cs:111 | Redirect(model.ReturnUrl) |
| 7 | OpenID Connect endpoints | Log in and log out (webhook client) | the authorization code and the tokens | trasferisce | src/Identity.API/Configuration/Config.cs:128 | WebhooksWebClient |

### Token validation in the APIs

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Ordering API, Service defaults, OpenID Connect endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Ordering API | every route of /api/orders; the same holds for the Basket API and the Webhooks API |

**Effects**

| node | what |
| --- | --- |
| Ordering API | the request accepted with the identity of the user, or refused |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Ordering API | Service defaults | the token carried by the request | usa | src/Ordering.API/Extensions/Extensions.cs:10 | AddDefaultAuthentication |
| 2 | OpenID Connect endpoints | Service defaults | the metadata and the keys of the issuer | legge | src/eShop.ServiceDefaults/AuthenticationExtensions.cs:38 | options.Authority = identityUrl |

### Creation of the test users

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | User seed, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | User seed | the start of the identity service, after the migration |

**Effects**

| node | what |
| --- | --- |
| User | the users alice and bob, where they were missing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | User seed | the lookup of alice and bob | legge | src/Identity.API/UsersSeed.cs:8 | FindByNameAsync("alice") |
| 2 | User seed | User | the two test users | scrive | src/Identity.API/UsersSeed.cs:33 | userManager.CreateAsync(alice |

### Catalog browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Catalog, Catalog queries, Catalog item, Catalog brand, Catalog type, Product image forwarder, Product pictures, Pictures folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Catalog | the opening of /, a page number or a filter |

**Effects**

| node | what |
| --- | --- |
| Catalog | the paged list of products with their pictures |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Catalog | the opening of the page, the page number and the filters | attiva | src/WebApp/Components/Pages/Catalog/Catalog.razor:1 | @page "/" |
| 2 | Catalog | Catalog queries | the page, brands and types asked for | chiama | src/WebApp/Components/Pages/Catalog/Catalog.razor:198 | CatalogService.GetCatalogItems( |
| 3 | Catalog | Catalog queries | the request of brands, types and facet counts | chiama | src/WebAppComponents/Catalog/CatalogSearch.razor:103 | CatalogService.GetCatalogFacets |
| 4 | Catalog item | Catalog queries | the products of the page | legge | src/Catalog.API/Apis/CatalogApi.cs:141 | services.Context.CatalogItems |
| 5 | Catalog brand | Catalog queries | the list of brands | legge | src/Catalog.API/Apis/CatalogApi.cs:93 | context.CatalogBrands |
| 6 | Catalog type | Catalog queries | the list of types | legge | src/Catalog.API/Apis/CatalogApi.cs:86 | context.CatalogTypes |
| 7 | Catalog | Product image forwarder | the address of the picture of each product | chiama | src/WebAppComponents/Catalog/CatalogListItem.razor:10 | ProductImages.GetProductImageUrl(Item) |
| 8 | Product image forwarder | Product pictures | the picture request | chiama | src/WebApp/Program.cs:32 | /api/catalog/items/{id}/pic |
| 9 | Pictures folder | Product pictures | the picture file | legge | src/Catalog.API/Apis/CatalogApi.cs:263 | pictureFileProvider.GetFileInfo |

### Product view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Product page, Catalog queries, Catalog item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Product page | the click on a product of the catalog |

**Effects**

| node | what |
| --- | --- |
| Product page | name, description, price and picture of the product |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Product page | the product chosen | attiva | src/WebApp/Components/Pages/Item/ItemPage.razor:1 | @page "/item/{itemId:int}" |
| 2 | Product page | Catalog queries | the id of the product | chiama | src/WebApp/Components/Pages/Item/ItemPage.razor:114 | CatalogService.GetCatalogItem(ItemId) |
| 3 | Catalog item | Catalog queries | the product with its brand | legge | src/Catalog.API/Apis/CatalogApi.cs:229 | SingleOrDefaultAsync(ci => ci.Id == id) |

### Addition of a product to the shopping bag

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Product page, Basket state, Basket gRPC service, Customer basket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Product page | the «Add to shopping bag» button; without a session it leads to the login |

**Effects**

| node | what |
| --- | --- |
| Customer basket | the basket saved with one more product |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Product page | the click on «Add to shopping bag» | attiva | src/WebApp/Components/Pages/Item/ItemPage.razor:39 | @formname="add-to-cart" |
| 2 | Product page | Basket state | the product to add | chiama | src/WebApp/Components/Pages/Item/ItemPage.razor:155 | BasketState.AddAsync(item) |
| 3 | Basket state | Basket gRPC service | the updated list of products and quantities | chiama | src/WebApp/Services/BasketService.cs:34 | basketClient.UpdateBasketAsync(updatePayload) |
| 4 | Basket gRPC service | Customer basket | the basket of the user of the token | scrive | src/Basket.API/Grpc/BasketService.cs:50 | repository.UpdateBasketAsync(customerBasket) |

### Quantity change in the shopping bag

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Shopping bag, Basket state, Basket gRPC service, Customer basket, Catalog queries |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shopping bag | the plus, minus and «Remove» buttons of a line |

**Effects**

| node | what |
| --- | --- |
| Customer basket | the basket saved with the new quantity |
| Shopping bag | the lines and the total updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Shopping bag | the new quantity of a line, or zero to remove it | attiva | src/WebApp/Components/Pages/Cart/CartPage.razor:63 | name="UpdateQuantityValue" |
| 2 | Shopping bag | Basket state | product and quantity | chiama | src/WebApp/Components/Pages/Cart/CartPage.razor:137 | Basket.SetQuantityAsync(id, quantity) |
| 3 | Basket state | Basket gRPC service | the request of the current basket | chiama | src/WebApp/Services/BasketService.cs:11 | basketClient.GetBasketAsync |
| 4 | Basket state | Catalog queries | the ids of the products in the basket, for name and price | chiama | src/WebApp/Services/BasketState.cs:132 | catalogService.GetCatalogItems(productIds) |
| 5 | Basket state | Basket gRPC service | the updated list of products and quantities | chiama | src/WebApp/Services/BasketState.cs:73 | basketService.UpdateBasketAsync(existingItems |
| 6 | Basket gRPC service | Customer basket | the basket of the user of the token | scrive | src/Basket.API/Grpc/BasketService.cs:50 | repository.UpdateBasketAsync(customerBasket) |

### Order placement

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Checkout, Basket state, Order commands, Client request, Order, Integration event log entry, Order event publishing, Buyer, Basket gRPC service, Customer basket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Checkout | the «Place order» button |

**Effects**

| node | what |
| --- | --- |
| Order | the order saved in the status Submitted |
| Customer basket | the basket deleted |
| Checkout | the move to the orders page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Checkout | the shipping address and the click on «Place order» | attiva | src/WebApp/Components/Pages/Checkout/Checkout.razor:56 | Place order |
| 2 | Checkout | Basket state | the checkout data with the id of the request | chiama | src/WebApp/Components/Pages/Checkout/Checkout.razor:114 | Basket.CheckoutAsync(Info) |
| 3 | Basket state | Order commands | the order: buyer, address, card and items | chiama | src/WebApp/Services/BasketState.cs:107 | orderingService.CreateOrder(request, checkoutInfo.RequestId) |
| 4 | Order commands | Client request | the id of the request | scrive | src/Ordering.API/Application/Commands/IdentifiedCommandHandler.cs:48 | CreateRequestForCommandAsync |
| 5 | Order commands | Integration event log entry | the order started event | scrive | src/Ordering.API/Application/Commands/CreateOrderCommandHandler.cs:33 | AddAndSaveEventAsync(orderStartedIntegrationEvent) |
| 6 | Order commands | Order | the new order with its items | scrive | src/Ordering.API/Application/Commands/CreateOrderCommandHandler.cs:49 | _orderRepository.Add(order) |
| 7 | Order commands | Order event publishing | the domain event of the order started | attiva | src/Ordering.API/Application/Commands/CreateOrderCommandHandler.cs:51 | SaveEntitiesAsync(cancellationToken) |
| 8 | Order event publishing | Buyer | the buyer and the payment method | scrive | src/Ordering.API/Application/DomainEventHandlers/ValidateOrAddBuyerAggregateWhenOrderStartedDomainEventHandler.cs:44 | _buyerRepository.Add(buyer) |
| 9 | Basket state | Basket gRPC service | the request to delete the basket | chiama | src/WebApp/Services/BasketState.cs:108 | DeleteBasketAsync() |
| 10 | Basket gRPC service | Customer basket | the deletion of the basket | scrive | src/Basket.API/Grpc/BasketService.cs:67 | repository.DeleteBasketAsync(userId) |

### Order list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Orders, Order queries, Order |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Orders | the «My orders» item of the user menu |

**Effects**

| node | what |
| --- | --- |
| Orders | the list of orders with their status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Orders | the opening of «My orders» | attiva | src/WebApp/Components/Layout/UserMenu.razor:16 | href="user/orders" |
| 2 | Orders | Order queries | the request of the orders of the user | chiama | src/WebApp/Components/Pages/User/Orders.razor:66 | OrderingService.GetOrders() |
| 3 | Order | Order queries | number, date, status and total of each order | legge | src/Ordering.API/Application/Queries/OrderQueries.cs:39 | context.Orders |

### Basket clearing after an order

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Order event publishing, Event bus, Order started consumer, Customer basket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Order event publishing | the transaction that created the order committed |

**Effects**

| node | what |
| --- | --- |
| Customer basket | the basket deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Order event publishing | Event bus | OrderStartedIntegrationEvent with the id of the user | trasferisce | src/Ordering.API/Application/IntegrationEvents/OrderingIntegrationEventService.cs:24 | _eventBus.PublishAsync(logEvt.IntegrationEvent) |
| 2 | Event bus | Order started consumer | OrderStartedIntegrationEvent | attiva | src/Basket.API/Extensions/Extensions.cs:19 | AddSubscription<OrderStartedIntegrationEvent |
| 3 | Order started consumer | Customer basket | the deletion of the basket of the user | scrive | src/Basket.API/IntegrationEvents/EventHandling/OrderStartedIntegrationEventHandler.cs:14 | repository.DeleteBasketAsync(@event.UserId) |

### Grace period confirmation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Grace period check, Order, Event bus, Event consumers (ordering), Order commands |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Grace period check | every CheckUpdateTime seconds, 30 in the configuration |

**Effects**

| node | what |
| --- | --- |
| Order | the status AwaitingValidation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Order | Grace period check | the ids of the Submitted orders older than the grace period | legge | src/OrderProcessor/Services/GracePeriodOrdersRepository.cs:26 | FROM ordering.orders |
| 2 | Grace period check | Event bus | GracePeriodConfirmedIntegrationEvent with the id of the order | trasferisce | src/OrderProcessor/Services/GracePeriodManagerService.cs:60 | eventBus.PublishAsync(confirmGracePeriodEvent) |
| 3 | Event bus | Event consumers (ordering) | GracePeriodConfirmedIntegrationEvent | attiva | src/Ordering.API/Extensions/Extensions.cs:55 | AddSubscription<GracePeriodConfirmedIntegrationEvent |
| 4 | Event consumers (ordering) | Order commands | the command that moves the order to AwaitingValidation | chiama | src/Ordering.API/Application/IntegrationEvents/EventHandling/GracePeriodConfirmedIntegrationEventHandler.cs:19 | new SetAwaitingValidationOrderStatusCommand |
| 5 | Order commands | Order | the status AwaitingValidation | scrive | src/Ordering.API/Application/Commands/SetAwaitingValidationOrderStatusCommandHandler.cs:27 | SetAwaitingValidationStatus() |

### Stock check of an order

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Order event publishing, Event bus, Order event consumers (catalog), Catalog item, Integration event log entry, Event consumers (ordering), Order commands, Order |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Order event publishing | the order moved to AwaitingValidation |

**Effects**

| node | what |
| --- | --- |
| Order | the status StockConfirmed, or Cancelled where stock is missing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Order event publishing | Event bus | OrderStatusChangedToAwaitingValidationIntegrationEvent with products and quantities | trasferisce | src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToAwaitingValidationDomainEventHandler.cs:33 | new OrderStatusChangedToAwaitingValidationIntegrationEvent |
| 2 | Event bus | Order event consumers (catalog) | OrderStatusChangedToAwaitingValidationIntegrationEvent | attiva | src/Catalog.API/Extensions/Extensions.cs:32 | AddSubscription<OrderStatusChangedToAwaitingValidationIntegrationEvent |
| 3 | Catalog item | Order event consumers (catalog) | the available stock of each product of the order | legge | src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs:17 | catalogContext.CatalogItems.Find |
| 4 | Order event consumers (catalog) | Integration event log entry | the stock confirmed or rejected event | scrive | src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs:31 | SaveEventAndCatalogContextChangesAsync |
| 5 | Order event consumers (catalog) | Event bus | OrderStockConfirmedIntegrationEvent or OrderStockRejectedIntegrationEvent | trasferisce | src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs:32 | PublishThroughEventBusAsync(confirmedIntegrationEvent) |
| 6 | Event bus | Event consumers (ordering) | the outcome of the stock check | attiva | src/Ordering.API/Extensions/Extensions.cs:56 | AddSubscription<OrderStockConfirmedIntegrationEvent |
| 7 | Event consumers (ordering) | Order commands | the stock confirmed or stock rejected command | chiama | src/Ordering.API/Application/IntegrationEvents/EventHandling/OrderStockConfirmedIntegrationEventHandler.cs:12 | new SetStockConfirmedOrderStatusCommand |
| 8 | Order commands | Order | the status StockConfirmed | scrive | src/Ordering.API/Application/Commands/SetStockConfirmedOrderStatusCommandHandler.cs:30 | SetStockConfirmedStatus() |
| 9 | Order commands | Order | the status Cancelled, when stock is missing | scrive | src/Ordering.API/Application/Commands/SetStockRejectedOrderStatusCommandHandler.cs:30 | SetCancelledStatusWhenStockIsRejected |

### Order payment

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Order event publishing, Event bus, Simulated payment, Event consumers (ordering), Order commands, Order |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Order event publishing | the order moved to StockConfirmed |

**Effects**

| node | what |
| --- | --- |
| Order | the status Paid, or Cancelled where the simulated payment fails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Order event publishing | Event bus | OrderStatusChangedToStockConfirmedIntegrationEvent | trasferisce | src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToStockConfirmedDomainEventHandler.cs:30 | new OrderStatusChangedToStockConfirmedIntegrationEvent |
| 2 | Event bus | Simulated payment | OrderStatusChangedToStockConfirmedIntegrationEvent | attiva | src/PaymentProcessor/Program.cs:6 | AddSubscription<OrderStatusChangedToStockConfirmedIntegrationEvent |
| 3 | Simulated payment | Event bus | OrderPaymentSucceededIntegrationEvent or OrderPaymentFailedIntegrationEvent | trasferisce | src/PaymentProcessor/IntegrationEvents/EventHandling/OrderStatusChangedToStockConfirmedIntegrationEventHandler.cs:32 | eventBus.PublishAsync(orderPaymentIntegrationEvent) |
| 4 | Event bus | Event consumers (ordering) | the outcome of the payment | attiva | src/Ordering.API/Extensions/Extensions.cs:59 | AddSubscription<OrderPaymentSucceededIntegrationEvent |
| 5 | Event consumers (ordering) | Order commands | the order paid command, or the cancellation | chiama | src/Ordering.API/Application/IntegrationEvents/EventHandling/OrderPaymentSucceededIntegrationEventHandler.cs:12 | new SetPaidOrderStatusCommand |
| 6 | Order commands | Order | the status Paid | scrive | src/Ordering.API/Application/Commands/SetPaidOrderStatusCommandHandler.cs:30 | SetPaidStatus() |
| 7 | Order commands | Order | the status Cancelled, when the payment fails | scrive | src/Ordering.API/Application/Commands/CancelOrderCommandHandler.cs:27 | SetCancelledStatus() |

### Stock removal after payment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Order event publishing, Event bus, Order event consumers (catalog), Catalog item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Order event publishing | the order moved to Paid |

**Effects**

| node | what |
| --- | --- |
| Catalog item | the available stock lowered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Order event publishing | Event bus | OrderStatusChangedToPaidIntegrationEvent with products and quantities | trasferisce | src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToPaidDomainEventHandler.cs:32 | new OrderStatusChangedToPaidIntegrationEvent |
| 2 | Event bus | Order event consumers (catalog) | OrderStatusChangedToPaidIntegrationEvent | attiva | src/Catalog.API/Extensions/Extensions.cs:33 | AddSubscription<OrderStatusChangedToPaidIntegrationEvent |
| 3 | Order event consumers (catalog) | Catalog item | the stock lowered by the quantities ordered | scrive | src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToPaidIntegrationEventHandler.cs:17 | RemoveStock(orderStockItem.Units) |

### Order status refresh in open pages

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Order event publishing, Event bus, Order status notifications, Orders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Order event publishing | every status change of an order |

**Effects**

| node | what |
| --- | --- |
| Orders | the page reloaded with the new status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Order event publishing | Event bus | one of the six status change events, here the order submitted one | trasferisce | src/Ordering.API/Application/DomainEventHandlers/ValidateOrAddBuyerAggregateWhenOrderStartedDomainEventHandler.cs:50 | new OrderStatusChangedToSubmittedIntegrationEvent |
| 2 | Event bus | Order status notifications | the status change event with the id of the buyer | attiva | src/WebApp/Extensions/Extensions.cs:50 | AddSubscription<OrderStatusChangedToSubmittedIntegrationEvent |
| 3 | Order status notifications | Orders | the notice to the open pages of the buyer | attiva | src/WebApp/Services/OrderStatus/IntegrationEvents/EventHandling/OrderStatusChangedToSubmittedIntegrationEventHandler.cs:13 | NotifyOrderStatusChangedAsync(@event.BuyerIdentityGuid) |

### Catalog browsing from the mobile app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Catalog (mobile app), Mobile BFF, Catalog queries, Catalog item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Catalog (mobile app) | the CATALOG tab, with the real services switched on in the settings |

**Effects**

| node | what |
| --- | --- |
| Catalog (mobile app) | the list of products |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Catalog (mobile app) | the opening of the CATALOG tab | attiva | src/ClientApp/AppShell.xaml:44 | Route="Catalog" |
| 2 | Catalog (mobile app) | Mobile BFF | the request of the products, version 2.0 | chiama | src/ClientApp/Services/Catalog/CatalogService.cs:38 | /items?PageSize=100 |
| 3 | Mobile BFF | Catalog queries | the request forwarded to the Catalog API | chiama | src/eShop.AppHost/Extensions.cs:142 | "/api/catalog/{*any}" |
| 4 | Catalog item | Catalog queries | the products of the page | legge | src/Catalog.API/Apis/CatalogApi.cs:141 | services.Context.CatalogItems |

### Addition to the basket from the mobile app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Product page (mobile app), Cart (mobile app), Basket gRPC service, Customer basket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Product page (mobile app) | the add to basket button |

**Effects**

| node | what |
| --- | --- |
| Customer basket | the basket saved with one more product |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Product page (mobile app) | the tap on the add button | attiva | src/ClientApp/Views/CatalogItemView.xaml:96 | AddCatalogItemCommand |
| 2 | Product page (mobile app) | Cart (mobile app) | the basket with one more product | chiama | src/ClientApp/ViewModels/CatalogItemViewModel.cs:51 | BasketService.UpdateBasketAsync(basket) |
| 3 | Cart (mobile app) | Basket gRPC service | the list of products and quantities, with the token | chiama | src/ClientApp/Services/Basket/BasketService.cs:84 | UpdateBasketAsync(updateBasketRequest |
| 4 | Basket gRPC service | Customer basket | the basket of the user of the token | scrive | src/Basket.API/Grpc/BasketService.cs:50 | repository.UpdateBasketAsync(customerBasket) |

### Order placement from the mobile app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Checkout (mobile app), Mobile BFF, Order commands, Order, Cart (mobile app), Basket gRPC service, Customer basket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Checkout (mobile app) | the place order button of the CHECKOUT screen |

**Effects**

| node | what |
| --- | --- |
| Order | the order saved in the status Submitted |
| Customer basket | the basket deleted |
| Checkout (mobile app) | the return to the catalog |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Checkout (mobile app) | the tap on the place order button | attiva | src/ClientApp/Views/CheckoutView.xaml:149 | CheckoutCommand |
| 2 | Checkout (mobile app) | Mobile BFF | the order, with the token and the id of the request | chiama | src/ClientApp/Services/Order/OrderService.cs:39 | _requestProvider.PostAsync(uri, newOrder, authToken, "x-requestid") |
| 3 | Mobile BFF | Order commands | the request forwarded to the Ordering API | chiama | src/eShop.AppHost/Extensions.cs:146 | "/api/orders/{*any}" |
| 4 | Order commands | Order | the new order with its items | scrive | src/Ordering.API/Application/Commands/CreateOrderCommandHandler.cs:49 | _orderRepository.Add(order) |
| 5 | Checkout (mobile app) | Cart (mobile app) | the request to clear the basket | chiama | src/ClientApp/ViewModels/CheckoutViewModel.cs:115 | BasketService.ClearBasketAsync() |
| 6 | Cart (mobile app) | Basket gRPC service | the deletion of the basket, with the token | chiama | src/ClientApp/Services/Basket/BasketService.cs:108 | DeleteBasketAsync(new DeleteBasketRequest() |
| 7 | Basket gRPC service | Customer basket | the deletion of the basket | scrive | src/Basket.API/Grpc/BasketService.cs:67 | repository.DeleteBasketAsync(userId) |

### Order cancellation from the mobile app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Orders (mobile app), Mobile BFF, Order commands, Order |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Orders (mobile app) | the cancel command in the detail of an order |

**Effects**

| node | what |
| --- | --- |
| Order | the status Cancelled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Orders (mobile app) | the tap on the cancel command in the detail of the order | attiva | src/ClientApp/Views/OrderDetailView.xaml:78 | ToggleCancelOrderCommand |
| 2 | Orders (mobile app) | Mobile BFF | the number of the order to cancel | chiama | src/ClientApp/Services/Order/OrderService.cs:92 | {ApiUrlBase}/cancel |
| 3 | Mobile BFF | Order commands | the request forwarded to the Ordering API | chiama | src/eShop.AppHost/Extensions.cs:146 | "/api/orders/{*any}" |
| 4 | Order commands | Order | the status Cancelled | scrive | src/Ordering.API/Application/Commands/CancelOrderCommandHandler.cs:27 | SetCancelledStatus() |

### Catalog browsing from the hybrid app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Catalog (hybrid app), Product page (hybrid app), Mobile BFF, Catalog queries, Catalog item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Catalog (hybrid app) | the opening of the hybrid app |

**Effects**

| node | what |
| --- | --- |
| Catalog (hybrid app) | the list of products |
| Product page (hybrid app) | the detail of the product |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Catalog (hybrid app) | the opening of the app and the page number | attiva | src/HybridApp/Components/Pages/Catalog/Catalog.razor:1 | @page "/" |
| 2 | Catalog (hybrid app) | Mobile BFF | the page, brand and type asked for, version 2.0 | chiama | src/HybridApp/Components/Pages/Catalog/Catalog.razor:55 | CatalogService.GetCatalogItems( |
| 3 | Catalog (hybrid app) | Product page (hybrid app) | the tap on a product card | attiva | src/HybridApp/Components/Pages/Catalog/Catalog.razor:22 | <CatalogListItem |
| 4 | Customer | Product page (hybrid app) | the product chosen | attiva | src/HybridApp/Components/Pages/Item/ItemPage.razor:1 | @page "/item/{itemId:int}" |
| 5 | Product page (hybrid app) | Mobile BFF | the id of the product | chiama | src/HybridApp/Components/Pages/Item/ItemPage.razor:57 | CatalogService.GetCatalogItem(ItemId) |
| 6 | Mobile BFF | Catalog queries | the request forwarded to the Catalog API | chiama | src/eShop.AppHost/Extensions.cs:142 | "/api/catalog/{*any}" |
| 7 | Catalog item | Catalog queries | the products asked for | legge | src/Catalog.API/Apis/CatalogApi.cs:141 | services.Context.CatalogItems |

### Conversation with the store assistant

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Customer, Chat assistant, Azure OpenAI, Semantic search, Catalog item, Basket state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chat assistant | a message sent in the chat pane |

**Effects**

| node | what |
| --- | --- |
| Chat assistant | the answer of the model in the chat |
| Basket state | a product added to the basket, when the model uses the tool |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Chat assistant | the message typed in the chat | attiva | src/WebApp/Components/Chatbot/Chatbot.razor:71 | @onsubmit="SendMessageAsync" |
| 2 | Chat assistant | Azure OpenAI | the conversation and the tools available | chiama | src/WebApp/Components/Chatbot/ChatState.cs:78 | _chatClient.GetResponseAsync(Messages, _chatOptions) |
| 3 | Chat assistant | Semantic search | the description of the product looked for | chiama | src/WebApp/Components/Chatbot/ChatState.cs:122 | GetCatalogItemsWithSemanticRelevance |
| 4 | Semantic search | Azure OpenAI | the text whose embedding is computed | chiama | src/Catalog.API/Services/CatalogAI.cs:61 | GenerateVectorAsync(text) |
| 5 | Catalog item | Semantic search | the products closest to the text | legge | src/Catalog.API/Apis/CatalogApi.cs:331 | CosineDistance(vector) |
| 6 | Chat assistant | Basket state | the product the model asks to add | chiama | src/WebApp/Components/Chatbot/ChatState.cs:142 | _basketState.AddAsync(item!) |

### Webhook registration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Webhook operator, Register a new webhook, Webhook subscription routes, Webhook sender, Webhook receiver, Webhook subscription |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Register a new webhook | the «Register» button |

**Effects**

| node | what |
| --- | --- |
| Webhook subscription | the subscription saved, where the address answers with the same token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Webhook operator | Register a new webhook | the token and the click on «Register» | attiva | src/WebhookClient/Components/Pages/AddWebhook.razor:11 | @onsubmit="RegisterAsync" |
| 2 | Register a new webhook | Webhook subscription routes | the event OrderPaid, the delivery address, the grant address and the token | chiama | src/WebhookClient/Components/Pages/AddWebhook.razor:55 | WebhooksClient.AddWebHookAsync(payload) |
| 3 | Webhook subscription routes | Webhook sender | the grant address to check | chiama | src/Webhooks.API/Apis/WebHooksApi.cs:41 | grantUrlTester.TestGrantUrl |
| 4 | Webhook sender | Webhook receiver | the OPTIONS request with the token | chiama | src/Webhooks.API/Services/GrantUrlTesterService.cs:14 | HttpMethod.Options |
| 5 | Webhook subscription routes | Webhook subscription | the new subscription of the user | scrive | src/Webhooks.API/Apis/WebHooksApi.cs:54 | context.Add(subscription) |

### Paid order notification to the webhooks

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Order event publishing, Event bus, Event consumers (webhooks), Webhook subscription, Webhook sender, Webhook receiver, Order management |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Order event publishing | the order moved to Paid |

**Effects**

| node | what |
| --- | --- |
| Order management | one more row in the table of the messages received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Order event publishing | Event bus | OrderStatusChangedToPaidIntegrationEvent | trasferisce | src/Ordering.API/Application/DomainEventHandlers/OrderStatusChangedToPaidDomainEventHandler.cs:32 | new OrderStatusChangedToPaidIntegrationEvent |
| 2 | Event bus | Event consumers (webhooks) | OrderStatusChangedToPaidIntegrationEvent | attiva | src/Webhooks.API/Extensions/Extensions.cs:23 | AddSubscription<OrderStatusChangedToPaidIntegrationEvent |
| 3 | Webhook subscription | Event consumers (webhooks) | the subscriptions of the type OrderPaid | legge | src/Webhooks.API/IntegrationEvents/OrderStatusChangedToPaidIntegrationEventHandler.cs:10 | GetSubscriptionsOfType(WebhookType.OrderPaid) |
| 4 | Event consumers (webhooks) | Webhook sender | the receivers and the message | chiama | src/Webhooks.API/IntegrationEvents/OrderStatusChangedToPaidIntegrationEventHandler.cs:16 | sender.SendAll(subscriptions, whook) |
| 5 | Webhook sender | Webhook receiver | the message in JSON with the token in a header | chiama | src/Webhooks.API/Services/WebhooksSender.cs:32 | client.SendAsync(request) |
| 6 | Webhook receiver | Order management | the message received | attiva | src/WebhookClient/Endpoints/WebhookEndpoints.cs:46 | hooksRepository.AddNew(newHook) |

### Registered webhook list

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Webhook operator, Order management, Webhook subscription routes, Webhook subscription |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Order management | the opening of / after the log-in |

**Effects**

| node | what |
| --- | --- |
| Order management | the table with date, destination and token of each webhook |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Webhook operator | Order management | the opening of the page | attiva | src/WebhookClient/Components/Pages/Home/Home.razor:1 | @page "/" |
| 2 | Order management | Webhook subscription routes | the request of the subscriptions of the user | chiama | src/WebhookClient/Components/Pages/Home/RegisteredHooks.razor:25 | WebhooksClient.LoadWebhooks() |
| 3 | Webhook subscription | Webhook subscription routes | the subscriptions of the user | legge | src/Webhooks.API/Apis/WebHooksApi.cs:16 | context.Subscriptions.Where(s => s.UserId == userId) |

### Price change of a product

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Catalog item changes, Catalog item, Integration event log entry, Event bus, Event consumers (webhooks) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Catalog item changes | PUT /api/catalog/items/{id} (version 2) or PUT /api/catalog/items (version 1); no screen of the repository calls it |

**Effects**

| node | what |
| --- | --- |
| Catalog item | the price updated |
| Event consumers (webhooks) | the event received and ignored: the handler does nothing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Catalog item changes | Catalog item | the product with its new price | scrive | src/Catalog.API/Apis/CatalogApi.cs:402 | SaveEventAndCatalogContextChangesAsync(priceChangedEvent) |
| 2 | Catalog item changes | Integration event log entry | the price changed event, in the same transaction | scrive | src/Catalog.API/IntegrationEvents/CatalogIntegrationEventService.cs:38 | integrationEventLogService.SaveEventAsync(evt |
| 3 | Catalog item changes | Event bus | ProductPriceChangedIntegrationEvent with the old and the new price | trasferisce | src/Catalog.API/Apis/CatalogApi.cs:405 | PublishThroughEventBusAsync(priceChangedEvent) |
| 4 | Event bus | Event consumers (webhooks) | ProductPriceChangedIntegrationEvent | attiva | src/Webhooks.API/Extensions/Extensions.cs:21 | AddSubscription<ProductPriceChangedIntegrationEvent |

### Product creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Catalog item changes, Semantic search, Azure OpenAI, Catalog item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Catalog item changes | POST /api/catalog/items; no screen of the repository calls it |

**Effects**

| node | what |
| --- | --- |
| Catalog item | the product saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Catalog item changes | Semantic search | name and description of the product | chiama | src/Catalog.API/Apis/CatalogApi.cs:431 | services.CatalogAI.GetEmbeddingAsync(item) |
| 2 | Semantic search | Azure OpenAI | the text whose embedding is computed | chiama | src/Catalog.API/Services/CatalogAI.cs:61 | GenerateVectorAsync(text) |
| 3 | Catalog item changes | Catalog item | the new product with its embedding | scrive | src/Catalog.API/Apis/CatalogApi.cs:433 | services.Context.CatalogItems.Add(item) |

### Order shipment

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Order commands, Order, Order event publishing, Event bus, Event consumers (webhooks), Webhook subscription, Webhook sender |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Order commands | PUT /api/orders/ship with the number of the order; no client of the repository calls it |

**Effects**

| node | what |
| --- | --- |
| Order | the status Shipped |
| Webhook sender | one POST to each address subscribed to OrderShipped |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Order commands | Order | the status Shipped | scrive | src/Ordering.API/Application/Commands/ShipOrderCommandHandler.cs:27 | SetShippedStatus() |
| 2 | Order commands | Order event publishing | the domain event of the order shipped | attiva | src/Ordering.API/Application/Commands/ShipOrderCommandHandler.cs:28 | SaveEntitiesAsync(cancellationToken) |
| 3 | Order event publishing | Event bus | OrderStatusChangedToShippedIntegrationEvent | trasferisce | src/Ordering.API/Application/DomainEventHandlers/OrderShippedDomainEventHandler.cs:30 | new OrderStatusChangedToShippedIntegrationEvent |
| 4 | Event bus | Event consumers (webhooks) | OrderStatusChangedToShippedIntegrationEvent | attiva | src/Webhooks.API/Extensions/Extensions.cs:22 | AddSubscription<OrderStatusChangedToShippedIntegrationEvent |
| 5 | Webhook subscription | Event consumers (webhooks) | the subscriptions of the type OrderShipped | legge | src/Webhooks.API/IntegrationEvents/OrderStatusChangedToShippedIntegrationEventHandler.cs:10 | GetSubscriptionsOfType(WebhookType.OrderShipped) |
| 6 | Event consumers (webhooks) | Webhook sender | the receivers and the message | chiama | src/Webhooks.API/IntegrationEvents/OrderStatusChangedToShippedIntegrationEventHandler.cs:16 | sender.SendAll(subscriptions, whook) |

### Start of the whole system

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, AppHost, Postgres, Redis, RabbitMQ, Identity service, Basket API, Catalog API, Ordering API, Order processor, Payment processor, Webhooks API, Mobile BFF, Webhook client, Online store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | AppHost | aspire run from the root, or dotnet run on the AppHost project |

**Effects**

| node | what |
| --- | --- |
| Online store | the store listening, with every service and container started |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | AppHost | the start command | attiva | README.md:52 | aspire run |
| 2 | AppHost | Redis | the start of the container | attiva | src/eShop.AppHost/AppHost.cs:9 | AddRedis("redis") |
| 3 | AppHost | RabbitMQ | the start of the container | attiva | src/eShop.AppHost/AppHost.cs:10 | AddRabbitMQ("eventbus") |
| 4 | AppHost | Postgres | the start of the container and the four databases | attiva | src/eShop.AppHost/AppHost.cs:12 | AddPostgres("postgres") |
| 5 | AppHost | Identity service | the start of the project, with its database and the addresses of the clients | attiva | src/eShop.AppHost/AppHost.cs:25 | AddDotnetProject("identity-api", "../Identity.API" |
| 6 | AppHost | Basket API | the start of the project, with Redis, the bus and the identity address | attiva | src/eShop.AppHost/AppHost.cs:32 | AddDotnetProject("basket-api", "../Basket.API") |
| 7 | AppHost | Catalog API | the start of the project, with the bus and its database | attiva | src/eShop.AppHost/AppHost.cs:38 | AddDotnetProject("catalog-api", "../Catalog.API") |
| 8 | AppHost | Ordering API | the start of the project, with the bus, its database and the identity address | attiva | src/eShop.AppHost/AppHost.cs:42 | AddDotnetProject("ordering-api", "../Ordering.API") |
| 9 | AppHost | Order processor | the start of the project, after the Ordering API | attiva | src/eShop.AppHost/AppHost.cs:48 | AddDotnetProject("order-processor", "../OrderProcessor") |
| 10 | AppHost | Payment processor | the start of the project, with the bus | attiva | src/eShop.AppHost/AppHost.cs:53 | AddDotnetProject("payment-processor", "../PaymentProcessor") |
| 11 | AppHost | Webhooks API | the start of the project, with the bus, its database and the identity address | attiva | src/eShop.AppHost/AppHost.cs:56 | AddDotnetProject("webhooks-api", "../Webhooks.API") |
| 12 | AppHost | Mobile BFF | the start of the proxy with its routes | attiva | src/eShop.AppHost/AppHost.cs:62 | AddYarp("mobile-bff") |
| 13 | AppHost | Webhook client | the start of the project, with the addresses of the Webhooks API and of identity | attiva | src/eShop.AppHost/AppHost.cs:67 | AddDotnetProject("webhooksclient", "../WebhookClient" |
| 14 | AppHost | Online store | the start of the project, with the addresses of the services and the bus | attiva | src/eShop.AppHost/AppHost.cs:71 | AddDotnetProject("webapp", "../WebApp" |

### Database migration and seeding at start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Catalog API, Ordering API, Webhooks API, Identity service, Service defaults, Catalog database, Ordering database, Webhooks database, Identity database, Catalog seed, Catalog seed data, Catalog brand, Catalog type, Catalog item, Card type |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Catalog API | the start of the service |
| avvio di un processo | Ordering API | the start of the service |
| avvio di un processo | Webhooks API | the start of the service |
| avvio di un processo | Identity service | the start of the service |

**Effects**

| node | what |
| --- | --- |
| Catalog database | the schema up to date |
| Ordering database | the schema up to date |
| Webhooks database | the schema up to date |
| Identity database | the schema up to date |
| Catalog item | the sample catalog, where the table was empty |
| Card type | Amex, Visa and MasterCard, where they were missing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Catalog API | Service defaults | the catalog context to migrate and its seed | usa | src/Catalog.API/Extensions/Extensions.cs:24 | AddMigration<CatalogContext, CatalogContextSeed> |
| 2 | Ordering API | Service defaults | the ordering context to migrate and its seed | usa | src/Ordering.API/Extensions/Extensions.cs:21 | AddMigration<OrderingContext, OrderingContextSeed> |
| 3 | Webhooks API | Service defaults | the webhooks context to migrate | usa | src/Webhooks.API/Extensions/Extensions.cs:12 | AddMigration<WebhooksContext> |
| 4 | Identity service | Service defaults | the identity context to migrate and its seed | usa | src/Identity.API/Program.cs:12 | AddMigration<ApplicationDbContext, UsersSeed> |
| 5 | Service defaults | Catalog database | the migrations not yet applied | scrive | src/Shared/MigrateDbContextExtensions.cs:65 | context.Database.MigrateAsync() |
| 6 | Service defaults | Ordering database | the migrations not yet applied | scrive | src/Shared/MigrateDbContextExtensions.cs:65 | context.Database.MigrateAsync() |
| 7 | Service defaults | Webhooks database | the migrations not yet applied | scrive | src/Shared/MigrateDbContextExtensions.cs:65 | context.Database.MigrateAsync() |
| 8 | Service defaults | Identity database | the migrations not yet applied | scrive | src/Shared/MigrateDbContextExtensions.cs:65 | context.Database.MigrateAsync() |
| 9 | Service defaults | Catalog seed | the migrated context | attiva | src/Shared/MigrateDbContextExtensions.cs:28 | SeedAsync(context) |
| 10 | Catalog seed data | Catalog seed | the sample products | legge | src/Catalog.API/Infrastructure/CatalogContextSeed.cs:26 | File.ReadAllText(sourcePath) |
| 11 | Catalog seed | Catalog brand | the distinct brands | scrive | src/Catalog.API/Infrastructure/CatalogContextSeed.cs:30 | context.CatalogBrands.AddRangeAsync |
| 12 | Catalog seed | Catalog type | the distinct types | scrive | src/Catalog.API/Infrastructure/CatalogContextSeed.cs:36 | context.CatalogTypes.AddRangeAsync |
| 13 | Catalog seed | Catalog item | the products, with their embedding where a model is there | scrive | src/Catalog.API/Infrastructure/CatalogContextSeed.cs:71 | context.CatalogItems.AddRangeAsync(catalogItems) |
| 14 | Ordering API | Card type | the three card types | scrive | src/Ordering.API/Infrastructure/OrderingContextSeed.cs:11 | context.CardTypes.AddRange |

### Pull request validation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Service tests, Postgres, Redis, RabbitMQ |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a pull request or a push to main that touches more than the mobile app or the Markdown files |

**Effects**

| node | what |
| --- | --- |
| Service tests | the outcome of the unit and functional tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Service tests | the build and the run of the tests of the web solution | attiva | .github/workflows/pr-validation.yml:29 | dotnet test --solution eShop.Web.slnf |
| 2 | Service tests | Postgres | the container started for the functional tests | usa | tests/Catalog.FunctionalTests/CatalogApiFixture.cs:21 | AddPostgres("CatalogDB") |
| 3 | Service tests | Redis | the container started for the basket tests | usa | tests/Basket.FunctionalTests/RedisFixture.cs:22 | AddRedis("redis") |
| 4 | Service tests | RabbitMQ | the container started for the webhooks tests | usa | tests/Webhooks.FunctionalTests/WebhooksApiFixture.cs:25 | AddRabbitMQ("eventbus") |

### Mobile app validation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Mobile app, Service tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a pull request or a push to main that touches src/ClientApp or its tests |

**Effects**

| node | what |
| --- | --- |
| Service tests | the outcome of the unit tests of the mobile app |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Mobile app | the build of the project on Windows, with the MAUI workloads | attiva | .github/workflows/pr-validation-maui.yml:39 | dotnet build src/ClientApp/ClientApp.csproj |
| 2 | Github Actions | Service tests | the run of the unit tests of the mobile app | attiva | .github/workflows/pr-validation-maui.yml:42 | tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj |

### Browser tests of the online store

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Browser tests, AppHost, Catalog, Login, Shopping bag, Checkout |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a push or a pull request to main |

**Effects**

| node | what |
| --- | --- |
| Browser tests | the HTML report of Playwright |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Browser tests | the run of the Playwright journeys | attiva | .github/workflows/playwright.yml:34 | npm run test:e2e |
| 2 | Browser tests | AppHost | the start of the whole system before the tests | attiva | playwright.config.ts:87 | dotnet run --project src/eShop.AppHost/eShop.AppHost.csproj |
| 3 | Browser tests | Catalog | the opening of the home page and of a product | usa | e2e/BrowseItemTest.spec.ts:4 | page.goto('/') |
| 4 | Browser tests | Login | the credentials of the test user | usa | e2e/login.setup.ts:15 | getByPlaceholder('Username') |
| 5 | Browser tests | Shopping bag | the addition, quantity change and removal of a line | usa | e2e/CartTest.spec.ts:8 | page.goto('/cart') |
| 6 | Browser tests | Checkout | the placement of an order | usa | e2e/CheckoutTest.spec.ts:19 | Place order |

### Internal build on Azure Pipelines

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Azure Pipelines, eShop |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Azure Pipelines | a push to main |

**Effects**

| node | what |
| --- | --- |
| eShop | the solution built, with the compliance checks of the 1ES template |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Azure Pipelines | eShop | the build of the web solution on Windows | attiva | ci.yml:44 | dotnet build eShop.Web.slnf |

### Deployment to Azure Container Apps

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, AppHost, Azure Container Apps |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | AppHost | aspire deploy, written only in the README |

**Effects**

| node | what |
| --- | --- |
| Azure Container Apps | the system deployed to the environment «aca» |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | AppHost | the deploy command | attiva | README.md:130 | aspire deploy |
| 2 | AppHost | Azure Container Apps | the services and containers of the application model | trasferisce | src/eShop.AppHost/AppHost.cs:7 | AddAzureContainerAppEnvironment("aca") |

### Basket gRPC contract in several copies

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Basket gRPC service, Cart (mobile app), Basket state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Basket gRPC service | a change to the basket contract |

**Effects**

| node | what |
| --- | --- |
| Cart (mobile app) | the copy of the contract and the generated code kept in the repository, to realign by hand |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Basket gRPC service | Cart (mobile app) | the contract basket.proto, copied by hand with another namespace | stessa informazione | src/ClientApp/Services/Basket/Protos/basket.proto:7 | service Basket |
| 2 | Basket gRPC service | Basket state | the contract basket.proto, included by the project of the site | stessa informazione | src/WebApp/WebApp.csproj:31 | ..\Basket.API\Proto\basket.proto |

### Paid order event declared in four services

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Order event publishing, Order event consumers (catalog), Event consumers (webhooks), Order status notifications |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Order event publishing | a change to the fields of the event in src/Ordering.API |

**Effects**

| node | what |
| --- | --- |
| Order event consumers (catalog) | three copies of the record to realign by hand |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Order event publishing | Order event consumers (catalog) | the record OrderStatusChangedToPaidIntegrationEvent, tied only by the name of the type | stessa informazione | src/Catalog.API/IntegrationEvents/Events/OrderStatusChangedToPaidIntegrationEvent.cs:3 | record OrderStatusChangedToPaidIntegrationEvent |
| 2 | Order event publishing | Event consumers (webhooks) | the record OrderStatusChangedToPaidIntegrationEvent, tied only by the name of the type | stessa informazione | src/Webhooks.API/IntegrationEvents/OrderStatusChangedToPaidIntegrationEvent.cs:3 | record OrderStatusChangedToPaidIntegrationEvent |
| 3 | Order event publishing | Order status notifications | the record OrderStatusChangedToPaidIntegrationEvent, tied only by the name of the type | stessa informazione | src/WebApp/Services/OrderStatus/IntegrationEvents/Events/OrderStatusChangedToPaidIntegrationEvent.cs:5 | record OrderStatusChangedToPaidIntegrationEvent |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| dotnet-project | src/Basket.API | src/Basket.API/Basket.API.csproj |
| dotnet-project | src/Catalog.API | src/Catalog.API/Catalog.API.csproj |
| dotnet-project | src/ClientApp | src/ClientApp/ClientApp.csproj |
| dotnet-project | src/EventBus | src/EventBus/EventBus.csproj |
| dotnet-project | src/EventBusRabbitMQ | src/EventBusRabbitMQ/EventBusRabbitMQ.csproj |
| dotnet-project | src/HybridApp | src/HybridApp/HybridApp.csproj |
| dotnet-project | src/Identity.API | src/Identity.API/Identity.API.csproj |
| dotnet-project | src/IntegrationEventLogEF | src/IntegrationEventLogEF/IntegrationEventLogEF.csproj |
| dotnet-project | src/OrderProcessor | src/OrderProcessor/OrderProcessor.csproj |
| dotnet-project | src/Ordering.API | src/Ordering.API/Ordering.API.csproj |
| dotnet-project | src/Ordering.Domain | src/Ordering.Domain/Ordering.Domain.csproj |
| dotnet-project | src/Ordering.Infrastructure | src/Ordering.Infrastructure/Ordering.Infrastructure.csproj |
| dotnet-project | src/PaymentProcessor | src/PaymentProcessor/PaymentProcessor.csproj |
| dotnet-project | src/WebApp | src/WebApp/WebApp.csproj |
| dotnet-project | src/WebAppComponents | src/WebAppComponents/WebAppComponents.csproj |
| dotnet-project | src/WebhookClient | src/WebhookClient/WebhookClient.csproj |
| dotnet-project | src/Webhooks.API | src/Webhooks.API/Webhooks.API.csproj |
| dotnet-project | src/eShop.AppHost | src/eShop.AppHost/eShop.AppHost.csproj |
| dotnet-project | src/eShop.ServiceDefaults | src/eShop.ServiceDefaults/eShop.ServiceDefaults.csproj |
| dotnet-project | tests/Application.UnitTests | tests/Application.UnitTests/Application.UnitTests.csproj |
| dotnet-project | tests/Basket.FunctionalTests | tests/Basket.FunctionalTests/Basket.FunctionalTests.csproj |
| dotnet-project | tests/Basket.UnitTests | tests/Basket.UnitTests/Basket.UnitTests.csproj |
| dotnet-project | tests/Catalog.FunctionalTests | tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj |
| dotnet-project | tests/ClientApp.UnitTests | tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj |
| dotnet-project | tests/Ordering.FunctionalTests | tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj |
| dotnet-project | tests/Ordering.UnitTests | tests/Ordering.UnitTests/Ordering.UnitTests.csproj |
| dotnet-project | tests/Webhooks.FunctionalTests | tests/Webhooks.FunctionalTests/Webhooks.FunctionalTests.csproj |
| dotnet-project | tests/eShop.AppHost.UnitTests | tests/eShop.AppHost.UnitTests/eShop.AppHost.UnitTests.csproj |
| npm-package | . | package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | sdk | languages | toolchains | technologies | description | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eShop.AppHost | module | service |  | yes | src/eShop.AppHost | dotnet | src/eShop.AppHost/eShop.AppHost.csproj |  | Aspire.AppHost.Sdk/13.6.0 | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | dotnet-aspire, yarp, postgresql, redis, rabbitmq, azure.containerapps, azure.openai, ollama | Aspire AppHost that starts the whole system: the services, the web apps, the mobile BFF and their PostgreSQL, Redis and RabbitMQ containers. |  |
| Basket.API | module | service |  | yes | src/Basket.API | dotnet | src/Basket.API/Basket.API.csproj |  | Microsoft.NET.Sdk.Web | csharp, protobuf | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | aspnetcore, grpc, protobuf, redis, rabbitmq, jwt-bearer, dotnet-aspire | gRPC service that keeps the shopping baskets in Redis. |  |
| Catalog.API | module | service |  | yes | src/Catalog.API | dotnet | src/Catalog.API/Catalog.API.csproj |  | Microsoft.NET.Sdk.Web | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | aspnetcore, asp-versioning, entity-framework-core, postgresql, pgvector, rabbitmq, openapi, azure.openai, ollama, dotnet-aspire | HTTP API of the product catalog, with semantic search, backed by PostgreSQL. |  |
| eShop.ServiceDefaults | module | library |  | no | src/eShop.ServiceDefaults | dotnet | src/eShop.ServiceDefaults/eShop.ServiceDefaults.csproj |  | Microsoft.NET.Sdk | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | aspnetcore, asp-versioning, opentelemetry, openapi, scalar, jwt-bearer | Shared service defaults: health checks, OpenTelemetry, service discovery and authentication setup for every service. |  |
| EventBus | module | library |  | no | src/EventBus | dotnet | src/EventBus/EventBus.csproj |  | Microsoft.NET.Sdk | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | dotnet | Abstractions of the integration-event bus: events, handlers and subscriptions. |  |
| EventBusRabbitMQ | module | library |  | no | src/EventBusRabbitMQ | dotnet | src/EventBusRabbitMQ/EventBusRabbitMQ.csproj |  | Microsoft.NET.Sdk | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | rabbitmq, opentelemetry, polly, dotnet-aspire | RabbitMQ implementation of the integration-event bus. |  |
| Identity.API | module | app | web | yes | src/Identity.API | dotnet | src/Identity.API/Identity.API.csproj |  | Microsoft.NET.Sdk.Web | csharp, razor, css, javascript | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | aspnetcore, duende-identityserver, aspnetcore-identity, entity-framework-core, postgresql, libman, jquery, bootstrap, dotnet-aspire | Identity server with login pages, issuing OpenID Connect tokens to the apps and services. |  |
| IntegrationEventLogEF | module | library |  | no | src/IntegrationEventLogEF | dotnet | src/IntegrationEventLogEF/IntegrationEventLogEF.csproj |  | Microsoft.NET.Sdk | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | entity-framework-core, postgresql | Entity Framework log of integration events, for publishing them reliably with the service's transaction. |  |
| Ordering.API | module | service |  | yes | src/Ordering.API | dotnet | src/Ordering.API/Ordering.API.csproj |  | Microsoft.NET.Sdk.Web | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | aspnetcore, asp-versioning, mediatr, fluentvalidation, entity-framework-core, postgresql, rabbitmq, jwt-bearer, openapi, dotnet-aspire | HTTP API that creates and manages orders. |  |
| OrderProcessor | module | worker |  | yes | src/OrderProcessor | dotnet | src/OrderProcessor/OrderProcessor.csproj |  | Microsoft.NET.Sdk.Worker | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | aspnetcore, npgsql, postgresql, rabbitmq, dotnet-aspire | Background worker that moves orders through their grace period and publishes the resulting events. |  |
| Ordering.Domain | module | library |  | no | src/Ordering.Domain | dotnet | src/Ordering.Domain/Ordering.Domain.csproj |  | Microsoft.NET.Sdk | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | mediatr | Domain model of orders and buyers: aggregates, entities and domain events. |  |
| Ordering.Infrastructure | module | library |  | no | src/Ordering.Infrastructure | dotnet | src/Ordering.Infrastructure/Ordering.Infrastructure.csproj |  | Microsoft.NET.Sdk | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | entity-framework-core, postgresql | Entity Framework persistence of the ordering domain: context, repositories and migrations. |  |
| PaymentProcessor | module | worker |  | yes | src/PaymentProcessor | dotnet | src/PaymentProcessor/PaymentProcessor.csproj |  | Microsoft.NET.Sdk.Web | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | aspnetcore, rabbitmq | Event-driven worker that simulates payment of orders whose stock is confirmed. |  |
| WebApp | module | app | web | yes | src/WebApp | dotnet | src/WebApp/WebApp.csproj |  | Microsoft.NET.Sdk.Web | csharp, razor, css, javascript, protobuf | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | aspnetcore, asp-versioning, blazor, grpc, protobuf, yarp, rabbitmq, openid-connect, azure.openai, ollama, dotnet-aspire | Blazor online store: catalog, basket, checkout, orders and chat assistant. |  |
| WebhookClient | module | app | web | yes | src/WebhookClient | dotnet | src/WebhookClient/WebhookClient.csproj |  | Microsoft.NET.Sdk.Web | csharp, razor, css | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | aspnetcore, asp-versioning, blazor, openid-connect, quickgrid | Blazor web app that registers webhooks and shows the order notifications it receives. |  |
| Webhooks.API | module | service |  | yes | src/Webhooks.API | dotnet | src/Webhooks.API/Webhooks.API.csproj |  | Microsoft.NET.Sdk.Web | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | aspnetcore, asp-versioning, entity-framework-core, postgresql, rabbitmq, jwt-bearer, openapi, dotnet-aspire | HTTP API that stores webhook subscriptions and calls them on integration events. |  |
| WebAppComponents | module | library |  | no | src/WebAppComponents | dotnet | src/WebAppComponents/WebAppComponents.csproj |  | Microsoft.NET.Sdk.Razor | csharp, razor, css | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | blazor | Razor component library of the catalog, shared by the online store and the hybrid app. |  |
| HybridApp | module | app | android | yes | src/HybridApp | dotnet | src/HybridApp/HybridApp.csproj |  | Microsoft.NET.Sdk.Razor | csharp, razor, xaml, css, markup | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | dotnet-maui, blazor | .NET MAUI Blazor hybrid app that shows the store's catalog with the shared Razor components. | net10.0-android, net10.0-ios, net10.0-maccatalyst, net10.0-windows10.0.19041.0 |
| ClientApp | module | app | android | yes | src/ClientApp | dotnet | src/ClientApp/ClientApp.csproj |  | Microsoft.NET.Sdk | csharp, xaml, protobuf | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | dotnet-maui, grpc, protobuf, openid-connect, communitytoolkit-mvvm, communitytoolkit-maui, maui-maps | .NET MAUI mobile client of the store: catalog, basket, orders and campaigns. | net10.0-android, net10.0-ios, net10.0-maccatalyst, net10.0, net10.0-windows10.0.19041.0 |
| Basket.UnitTests | support | test |  | no | tests/Basket.UnitTests | dotnet | tests/Basket.UnitTests/Basket.UnitTests.csproj |  | MSTest.Sdk | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | mstest, nsubstitute | Unit tests of the basket service. |  |
| Basket.FunctionalTests | support | test |  | no | tests/Basket.FunctionalTests | dotnet | tests/Basket.FunctionalTests/Basket.FunctionalTests.csproj |  | Aspire.AppHost.Sdk/13.6.0 | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | xunit, dotnet-aspire, redis | Functional tests of the basket service against a Redis container started by Aspire. |  |
| Application.UnitTests | support | test |  | no | tests/Application.UnitTests | dotnet | tests/Application.UnitTests/Application.UnitTests.csproj |  | MSTest.Sdk | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | mstest, nsubstitute | Unit tests of the catalog AI, identity configuration, processors and webhooks. |  |
| Catalog.FunctionalTests | support | test |  | no | tests/Catalog.FunctionalTests | dotnet | tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj |  | Aspire.AppHost.Sdk/13.6.0 | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | xunit, dotnet-aspire, postgresql | Functional tests of the catalog API against a PostgreSQL container started by Aspire. |  |
| Ordering.FunctionalTests | support | test |  | no | tests/Ordering.FunctionalTests | dotnet | tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj |  | Aspire.AppHost.Sdk/13.6.0 | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | xunit, dotnet-aspire, postgresql | Functional tests of the ordering API against containers started by Aspire. |  |
| Ordering.UnitTests | support | test |  | no | tests/Ordering.UnitTests | dotnet | tests/Ordering.UnitTests/Ordering.UnitTests.csproj |  | MSTest.Sdk | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | mstest, nsubstitute | Unit tests of the ordering API, domain and infrastructure. |  |
| Webhooks.FunctionalTests | support | test |  | no | tests/Webhooks.FunctionalTests | dotnet | tests/Webhooks.FunctionalTests/Webhooks.FunctionalTests.csproj |  | Aspire.AppHost.Sdk/13.6.0 | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | xunit, dotnet-aspire, postgresql, rabbitmq | Functional tests of the webhooks API against containers started by Aspire. |  |
| eShop.AppHost.UnitTests | support | test |  | no | tests/eShop.AppHost.UnitTests | dotnet | tests/eShop.AppHost.UnitTests/eShop.AppHost.UnitTests.csproj |  | MSTest.Sdk | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | mstest, dotnet-aspire | Unit tests of the AppHost's resource model. |  |
| ClientApp.UnitTests | support | test |  | no | tests/ClientApp.UnitTests | dotnet | tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj |  | MSTest.Sdk | csharp | `[{"tool": "dotnet", "version": "10.0.302", "declared_in": "global.json"}]` | mstest, dotnet-maui | Unit tests of the mobile client's services and view models. |  |
| eshop | support | test |  | no | . | npm | package.json | package-lock.json |  | typescript | `[{"tool": "node", "version": "lts/*", "declared_in": ".github/workflows/playwright.yml"}, {"tool": "node", "version": "20.x", "declared_in": ".github/workflows/markdownlint.yml"}, {"tool": "dotnet", "version": "10.0.x", "declared_in": ".github/workflows/playwright.yml"}]` | playwright, typescript, dotenv | npm root of the Playwright end-to-end tests of the online store. |  |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| project-reference | Basket.API | eShop.ServiceDefaults |  | src/Basket.API/Basket.API.csproj:17 | project reference |
| project-reference | Basket.API | EventBusRabbitMQ |  | src/Basket.API/Basket.API.csproj:18 | project reference |
| project-reference | Catalog.API | EventBusRabbitMQ |  | src/Catalog.API/Catalog.API.csproj:40 | project reference |
| project-reference | Catalog.API | IntegrationEventLogEF |  | src/Catalog.API/Catalog.API.csproj:41 | project reference |
| project-reference | Catalog.API | eShop.ServiceDefaults |  | src/Catalog.API/Catalog.API.csproj:42 | project reference |
| project-reference | EventBusRabbitMQ | EventBus |  | src/EventBusRabbitMQ/EventBusRabbitMQ.csproj:19 | project reference |
| project-reference | IntegrationEventLogEF | EventBus |  | src/IntegrationEventLogEF/IntegrationEventLogEF.csproj:14 | project reference |
| project-reference | Identity.API | eShop.ServiceDefaults |  | src/Identity.API/Identity.API.csproj:45 | project reference |
| project-reference | OrderProcessor | eShop.ServiceDefaults |  | src/OrderProcessor/OrderProcessor.csproj:14 | project reference |
| project-reference | OrderProcessor | EventBusRabbitMQ |  | src/OrderProcessor/OrderProcessor.csproj:15 | project reference |
| project-reference | PaymentProcessor | eShop.ServiceDefaults |  | src/PaymentProcessor/PaymentProcessor.csproj:8 | project reference |
| project-reference | PaymentProcessor | EventBusRabbitMQ |  | src/PaymentProcessor/PaymentProcessor.csproj:9 | project reference |
| project-reference | Ordering.API | EventBusRabbitMQ |  | src/Ordering.API/Ordering.API.csproj:19 | project reference |
| project-reference | Ordering.API | IntegrationEventLogEF |  | src/Ordering.API/Ordering.API.csproj:20 | project reference |
| project-reference | Ordering.API | eShop.ServiceDefaults |  | src/Ordering.API/Ordering.API.csproj:21 | project reference |
| project-reference | Ordering.API | Ordering.Domain |  | src/Ordering.API/Ordering.API.csproj:22 | project reference |
| project-reference | Ordering.API | Ordering.Infrastructure |  | src/Ordering.API/Ordering.API.csproj:23 | project reference |
| project-reference | Ordering.Infrastructure | IntegrationEventLogEF |  | src/Ordering.Infrastructure/Ordering.Infrastructure.csproj:9 | project reference |
| project-reference | Ordering.Infrastructure | Ordering.Domain |  | src/Ordering.Infrastructure/Ordering.Infrastructure.csproj:10 | project reference |
| project-reference | WebApp | eShop.ServiceDefaults |  | src/WebApp/WebApp.csproj:14 | project reference |
| project-reference | WebApp | EventBusRabbitMQ |  | src/WebApp/WebApp.csproj:15 | project reference |
| project-reference | WebApp | WebAppComponents |  | src/WebApp/WebApp.csproj:16 | project reference |
| project-reference | WebhookClient | eShop.ServiceDefaults |  | src/WebhookClient/WebhookClient.csproj:11 | project reference |
| project-reference | Webhooks.API | EventBusRabbitMQ |  | src/Webhooks.API/Webhooks.API.csproj:22 | project reference |
| project-reference | Webhooks.API | IntegrationEventLogEF |  | src/Webhooks.API/Webhooks.API.csproj:23 | project reference |
| project-reference | Webhooks.API | eShop.ServiceDefaults |  | src/Webhooks.API/Webhooks.API.csproj:24 | project reference |
| project-reference | HybridApp | WebAppComponents |  | src/HybridApp/HybridApp.csproj:74 | project reference |
| project-reference | Application.UnitTests | Catalog.API |  | tests/Application.UnitTests/Application.UnitTests.csproj:22 | project reference |
| project-reference | Application.UnitTests | Identity.API |  | tests/Application.UnitTests/Application.UnitTests.csproj:23 | project reference |
| project-reference | Application.UnitTests | OrderProcessor |  | tests/Application.UnitTests/Application.UnitTests.csproj:24 | project reference |
| project-reference | Application.UnitTests | PaymentProcessor |  | tests/Application.UnitTests/Application.UnitTests.csproj:25 | project reference |
| project-reference | Application.UnitTests | WebhookClient |  | tests/Application.UnitTests/Application.UnitTests.csproj:26 | project reference |
| project-reference | Application.UnitTests | Webhooks.API |  | tests/Application.UnitTests/Application.UnitTests.csproj:27 | project reference |
| project-reference | Basket.FunctionalTests | Basket.API |  | tests/Basket.FunctionalTests/Basket.FunctionalTests.csproj:19 | project reference |
| project-reference | Basket.UnitTests | Basket.API |  | tests/Basket.UnitTests/Basket.UnitTests.csproj:22 | project reference |
| project-reference | Catalog.FunctionalTests | Catalog.API |  | tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj:20 | project reference |
| project-reference | ClientApp.UnitTests | ClientApp |  | tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj:22 | project reference |
| project-reference | Ordering.FunctionalTests | Ordering.API |  | tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:20 | project reference |
| project-reference | Ordering.FunctionalTests | Identity.API |  | tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:21 | project reference |
| project-reference | Ordering.FunctionalTests | Ordering.Domain |  | tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:22 | project reference |
| project-reference | Ordering.FunctionalTests | Ordering.Infrastructure |  | tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:23 | project reference |
| project-reference | Ordering.UnitTests | Ordering.API |  | tests/Ordering.UnitTests/Ordering.UnitTests.csproj:20 | project reference |
| project-reference | Ordering.UnitTests | Ordering.Domain |  | tests/Ordering.UnitTests/Ordering.UnitTests.csproj:21 | project reference |
| project-reference | Ordering.UnitTests | Ordering.Infrastructure |  | tests/Ordering.UnitTests/Ordering.UnitTests.csproj:22 | project reference |
| project-reference | Webhooks.FunctionalTests | Webhooks.API |  | tests/Webhooks.FunctionalTests/Webhooks.FunctionalTests.csproj:23 | project reference |
| project-reference | eShop.AppHost.UnitTests | eShop.AppHost |  | tests/eShop.AppHost.UnitTests/eShop.AppHost.UnitTests.csproj:13 | project reference |
| launches | eShop.AppHost | Identity.API |  | src/eShop.AppHost/AppHost.cs:25 | AddDotnetProject("identity-api", "../Identity.API"): a folder path, no project reference |
| launches | eShop.AppHost | Basket.API |  | src/eShop.AppHost/AppHost.cs:32 | AddDotnetProject("basket-api", "../Basket.API") |
| launches | eShop.AppHost | Catalog.API |  | src/eShop.AppHost/AppHost.cs:38 | AddDotnetProject("catalog-api", "../Catalog.API") |
| launches | eShop.AppHost | Ordering.API |  | src/eShop.AppHost/AppHost.cs:42 | AddDotnetProject("ordering-api", "../Ordering.API") |
| launches | eShop.AppHost | OrderProcessor |  | src/eShop.AppHost/AppHost.cs:48 | AddDotnetProject("order-processor", "../OrderProcessor"), after ordering-api |
| launches | eShop.AppHost | PaymentProcessor |  | src/eShop.AppHost/AppHost.cs:53 | AddDotnetProject("payment-processor", "../PaymentProcessor") |
| launches | eShop.AppHost | Webhooks.API |  | src/eShop.AppHost/AppHost.cs:56 | AddDotnetProject("webhooks-api", "../Webhooks.API") |
| launches | eShop.AppHost | WebhookClient |  | src/eShop.AppHost/AppHost.cs:67 | AddDotnetProject("webhooksclient", "../WebhookClient") |
| launches | eShop.AppHost | WebApp |  | src/eShop.AppHost/AppHost.cs:71 | AddDotnetProject("webapp", "../WebApp") |
| http | eShop.AppHost | Catalog.API |  | src/eShop.AppHost/Extensions.cs:95 | YARP resource mobile-bff, cluster of catalog-api |
| http | eShop.AppHost | Ordering.API |  | src/eShop.AppHost/Extensions.cs:146 | YARP resource mobile-bff, /api/orders/{*any} |
| http | eShop.AppHost | Identity.API |  | src/eShop.AppHost/Extensions.cs:150 | YARP resource mobile-bff, /identity/{*any} |
| rpc | WebApp | Basket.API | src/eShop.AppHost/AppHost.cs:74 | src/WebApp/Extensions/Extensions.cs:31 | http://basket-api, resolved by service discovery |
| http | WebApp | Catalog.API | src/eShop.AppHost/AppHost.cs:75 | src/WebApp/Extensions/Extensions.cs:34 | https+http://catalog-api, resolved by service discovery |
| http | WebApp | Ordering.API | src/eShop.AppHost/AppHost.cs:76 | src/WebApp/Extensions/Extensions.cs:38 | https+http://ordering-api, resolved by service discovery |
| dependency | WebApp | Identity.API | src/eShop.AppHost/AppHost.cs:79 | src/WebApp/Extensions/Extensions.cs:75 | IdentityUrl |
| http | WebhookClient | Webhooks.API | src/eShop.AppHost/AppHost.cs:68 | src/WebhookClient/Extensions/Extensions.cs:19 | http://webhooks-api, resolved by service discovery |
| dependency | WebhookClient | Identity.API | src/eShop.AppHost/AppHost.cs:69 | src/WebhookClient/Extensions/Extensions.cs:51 | IdentityUrl |
| http | Webhooks.API | WebhookClient | src/WebhookClient/Components/Pages/AddWebhook.razor:45 | src/Webhooks.API/Services/WebhooksSender.cs:32 | the DestUrl of a stored subscription, which WebhookClient registers with its own address |
| dependency | Basket.API | Identity.API | src/eShop.AppHost/AppHost.cs:35 | src/Basket.API/Extensions/Extensions.cs:12 | Identity__Url |
| dependency | Ordering.API | Identity.API | src/eShop.AppHost/AppHost.cs:46 | src/Ordering.API/Extensions/Extensions.cs:10 | Identity__Url |
| dependency | Webhooks.API | Identity.API | src/eShop.AppHost/AppHost.cs:59 | src/Webhooks.API/Extensions/Extensions.cs:5 | Identity__Url |
| http | ClientApp | eShop.AppHost | src/ClientApp/ViewModels/SettingsViewModel.cs:58, src/ClientApp/ViewModels/SettingsViewModel.cs:68 | src/ClientApp/Services/Catalog/CatalogService.cs:38 | the YARP resource mobile-bff at http://localhost:11632 (10.0.2.2 on Android), the default of the settings screen |
| rpc | ClientApp | Basket.API | src/ClientApp/ViewModels/SettingsViewModel.cs:63, src/Basket.API/Properties/launchSettings.json:6 | src/ClientApp/Services/Basket/BasketService.cs:125 | http://localhost:5221, the default of the settings screen and the http profile of Basket.API |
| dependency | ClientApp | Identity.API | src/ClientApp/ViewModels/SettingsViewModel.cs:53, src/Identity.API/Properties/launchSettings.json:14 | src/ClientApp/Services/Identity/IdentityService.cs:137 | https://localhost:5243, the default of the settings screen and the https profile of Identity.API |
| http | HybridApp | eShop.AppHost | src/HybridApp/MauiProgram.cs:9 | src/HybridApp/MauiProgram.cs:30 | the YARP resource mobile-bff at http://localhost:11632/ (10.0.2.2 on Android) |
| database | OrderProcessor | Ordering.Infrastructure | src/eShop.AppHost/AppHost.cs:50 | src/OrderProcessor/Services/GracePeriodOrdersRepository.cs:26 | SQL on ordering.orders in orderingdb, the table of OrderingContext, with no project reference |
| message | Ordering.API | Basket.API |  | src/Basket.API/Extensions/Extensions.cs:19 | OrderStartedIntegrationEvent |
| message | Ordering.API | Catalog.API |  | src/Catalog.API/Extensions/Extensions.cs:32 | OrderStatusChangedToAwaitingValidationIntegrationEvent |
| message | Ordering.API | Catalog.API |  | src/Catalog.API/Extensions/Extensions.cs:33 | OrderStatusChangedToPaidIntegrationEvent |
| message | Ordering.API | PaymentProcessor |  | src/PaymentProcessor/Program.cs:6 | OrderStatusChangedToStockConfirmedIntegrationEvent |
| message | Ordering.API | Webhooks.API |  | src/Webhooks.API/Extensions/Extensions.cs:22 | OrderStatusChangedToShippedIntegrationEvent |
| message | Ordering.API | Webhooks.API |  | src/Webhooks.API/Extensions/Extensions.cs:23 | OrderStatusChangedToPaidIntegrationEvent |
| message | Ordering.API | WebApp |  | src/WebApp/Extensions/Extensions.cs:45 | OrderStatusChangedToAwaitingValidationIntegrationEvent |
| message | Ordering.API | WebApp |  | src/WebApp/Extensions/Extensions.cs:46 | OrderStatusChangedToPaidIntegrationEvent |
| message | Ordering.API | WebApp |  | src/WebApp/Extensions/Extensions.cs:47 | OrderStatusChangedToStockConfirmedIntegrationEvent |
| message | Ordering.API | WebApp |  | src/WebApp/Extensions/Extensions.cs:48 | OrderStatusChangedToShippedIntegrationEvent |
| message | Ordering.API | WebApp |  | src/WebApp/Extensions/Extensions.cs:49 | OrderStatusChangedToCancelledIntegrationEvent |
| message | Ordering.API | WebApp |  | src/WebApp/Extensions/Extensions.cs:50 | OrderStatusChangedToSubmittedIntegrationEvent |
| message | Catalog.API | Ordering.API |  | src/Ordering.API/Extensions/Extensions.cs:56 | OrderStockConfirmedIntegrationEvent |
| message | Catalog.API | Ordering.API |  | src/Ordering.API/Extensions/Extensions.cs:57 | OrderStockRejectedIntegrationEvent |
| message | Catalog.API | Webhooks.API |  | src/Webhooks.API/Extensions/Extensions.cs:21 | ProductPriceChangedIntegrationEvent |
| message | PaymentProcessor | Ordering.API |  | src/Ordering.API/Extensions/Extensions.cs:58 | OrderPaymentFailedIntegrationEvent |
| message | PaymentProcessor | Ordering.API |  | src/Ordering.API/Extensions/Extensions.cs:59 | OrderPaymentSucceededIntegrationEvent |
| message | OrderProcessor | Ordering.API |  | src/Ordering.API/Extensions/Extensions.cs:55 | GracePeriodConfirmedIntegrationEvent |
| launches | eshop | eShop.AppHost |  | playwright.config.ts:87 | webServer: dotnet run --project src/eShop.AppHost/eShop.AppHost.csproj |
| http | eshop | WebApp | src/WebApp/Properties/launchSettings.json:8 | playwright.config.ts:24 | baseURL http://localhost:5045, the http profile of WebApp |

## 8. External services and projects

| name | type | declared_in | registry | used_by | note |
| --- | --- | --- | --- | --- | --- |
|  | database | src/eShop.AppHost/AppHost.cs:12, src/eShop.AppHost/eShop.AppHost.csproj:17, src/Catalog.API/Catalog.API.csproj:20, src/Ordering.API/Ordering.API.csproj:28, src/Webhooks.API/Webhooks.API.csproj:14, src/Identity.API/Identity.API.csproj:19, src/OrderProcessor/OrderProcessor.csproj:10, src/Ordering.Infrastructure/Ordering.Infrastructure.csproj:14, src/IntegrationEventLogEF/IntegrationEventLogEF.csproj:10 | postgresql | src/Catalog.API/Infrastructure/CatalogContext.cs::CatalogContext, src/Ordering.Infrastructure/OrderingContext.cs::OrderingContext, src/Identity.API/Data/ApplicationDbContext.cs::ApplicationDbContext, src/Webhooks.API/Infrastructure/WebhooksContext.cs::WebhooksContext, src/OrderProcessor/Services/GracePeriodOrdersRepository.cs::GracePeriodOrdersRepository | image ankane/pgvector:latest, one server with the databases catalogdb, identitydb, orderingdb and webhooksdb |
|  | database | src/eShop.AppHost/AppHost.cs:9, src/eShop.AppHost/eShop.AppHost.csproj:16, src/Basket.API/Basket.API.csproj:8 | redis | src/Basket.API/Repositories/RedisBasketRepository.cs::RedisBasketRepository |  |
|  | coda | src/eShop.AppHost/AppHost.cs:10, src/eShop.AppHost/eShop.AppHost.csproj:15, src/EventBusRabbitMQ/EventBusRabbitMQ.csproj:15 | rabbitmq | src/EventBusRabbitMQ/RabbitMQEventBus.cs::RabbitMQEventBus |  |
|  | servizio o API | src/eShop.AppHost/Extensions.cs:54, src/eShop.AppHost/eShop.AppHost.csproj:18, src/Catalog.API/Catalog.API.csproj:34, src/WebApp/WebApp.csproj:21 | azure.openai | src/Catalog.API/Services/CatalogAI.cs::CatalogAI, src/WebApp/Components/Chatbot/ChatState.cs::ChatState | Microsoft Foundry deployments gpt-4.1-mini and text-embedding-3-small, only when the configuration key UseFoundry is true |
|  | servizio o API | src/eShop.AppHost/Extensions.cs:71, src/eShop.AppHost/eShop.AppHost.csproj:20, src/Catalog.API/Catalog.API.csproj:21, src/WebApp/WebApp.csproj:22 | ollama | src/Catalog.API/Extensions/Extensions.cs:40, src/WebApp/Extensions/Extensions.cs:99 | behind the constant useOllama = false of AppHost.cs: never started as the code stands |
|  | servizio o API | src/eShop.AppHost/AppHost.cs:7, src/eShop.AppHost/eShop.AppHost.csproj:14, README.md:130 | azure.containerapps |  |  |
| Google Maps | servizio o API | src/ClientApp/Platforms/Android/AndroidManifest.xml:4, src/ClientApp/ClientApp.csproj:73 | gcp.maps | src/ClientApp/MauiProgram.cs:50, src/ClientApp/Views/MapView.xaml:13 | the manifest holds a placeholder in place of the key |
| OTLP endpoint | servizio o API | src/eShop.ServiceDefaults/Extensions.cs:87, src/eShop.ServiceDefaults/eShop.ServiceDefaults.csproj:21 |  | src/eShop.ServiceDefaults/Extensions.cs::AddOpenTelemetryExporters | the Aspire dashboard when the AppHost starts the services; the address comes from OTEL_EXPORTER_OTLP_ENDPOINT |
|  | servizio o API | .github/workflows/pr-validation.yml, .github/workflows/pr-validation-maui.yml, .github/workflows/playwright.yml, .github/workflows/markdownlint.yml | github.actions |  |  |
|  | servizio o API | ci.yml | azure-pipelines |  |  |
|  | servizio o API | .github/dependabot.yml | dependabot |  |  |
|  | servizio o API | nuget.config:6, Directory.Packages.props, .github/dependabot.yml:5 | nuget |  |  |

## 9. Entry points

### route

| module | method | path | version | handler | at | literal | auth | forwards_to | note | also |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Catalog.API | GET | /api/catalog/items | 1.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetAllItemsV1 | src/Catalog.API/Apis/CatalogApi.cs:22 | "/items" |  |  |  |  |
| Catalog.API | GET | /api/catalog/items | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetAllItems | src/Catalog.API/Apis/CatalogApi.cs:27 | "/items" |  |  |  |  |
| Catalog.API | GET | /api/catalog/items/by | 1.0, 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemsByIds | src/Catalog.API/Apis/CatalogApi.cs:32 | "/items/by" |  |  |  |  |
| Catalog.API | GET | /api/catalog/items/{id:int} | 1.0, 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemById | src/Catalog.API/Apis/CatalogApi.cs:37 | "/items/{id:int}" |  |  |  |  |
| Catalog.API | GET | /api/catalog/items/by/{name:minlength(1)} | 1.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemsByName | src/Catalog.API/Apis/CatalogApi.cs:42 | "/items/by/{name:minlength(1)}" |  |  |  |  |
| Catalog.API | GET | /api/catalog/items/{id:int}/pic | 1.0, 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemPictureById | src/Catalog.API/Apis/CatalogApi.cs:47 | "/items/{id:int}/pic" |  |  |  |  |
| Catalog.API | GET | /api/catalog/items/facets | 1.0, 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetCatalogFacets | src/Catalog.API/Apis/CatalogApi.cs:53 | "/items/facets" |  |  |  |  |
| Catalog.API | GET | /api/catalog/items/withsemanticrelevance/{text:minlength(1)} | 1.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemsBySemanticRelevanceV1 | src/Catalog.API/Apis/CatalogApi.cs:60 | "/items/withsemanticrelevance/{text:minlength(1)}" |  |  |  |  |
| Catalog.API | GET | /api/catalog/items/withsemanticrelevance | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemsBySemanticRelevance | src/Catalog.API/Apis/CatalogApi.cs:67 | "/items/withsemanticrelevance" |  |  |  |  |
| Catalog.API | GET | /api/catalog/items/type/{typeId}/brand/{brandId?} | 1.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemsByBrandAndTypeId | src/Catalog.API/Apis/CatalogApi.cs:74 | "/items/type/{typeId}/brand/{brandId?}" |  |  |  |  |
| Catalog.API | GET | /api/catalog/items/type/all/brand/{brandId:int?} | 1.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemsByBrandId | src/Catalog.API/Apis/CatalogApi.cs:79 | "/items/type/all/brand/{brandId:int?}" |  |  |  |  |
| Catalog.API | GET | /api/catalog/catalogtypes | 1.0, 2.0 | src/Catalog.API/Apis/CatalogApi.cs:86 | src/Catalog.API/Apis/CatalogApi.cs:84 | "/catalogtypes" |  |  |  |  |
| Catalog.API | GET | /api/catalog/catalogbrands | 1.0, 2.0 | src/Catalog.API/Apis/CatalogApi.cs:93 | src/Catalog.API/Apis/CatalogApi.cs:91 | "/catalogbrands" |  |  |  |  |
| Catalog.API | PUT | /api/catalog/items | 1.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.UpdateItemV1 | src/Catalog.API/Apis/CatalogApi.cs:100 | "/items" |  |  |  |  |
| Catalog.API | PUT | /api/catalog/items/{id:int} | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.UpdateItem | src/Catalog.API/Apis/CatalogApi.cs:105 | "/items/{id:int}" |  |  |  |  |
| Catalog.API | POST | /api/catalog/items | 1.0, 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.CreateItem | src/Catalog.API/Apis/CatalogApi.cs:110 | "/items" |  |  |  |  |
| Catalog.API | DELETE | /api/catalog/items/{id:int} | 1.0, 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.DeleteItemById | src/Catalog.API/Apis/CatalogApi.cs:114 | "/items/{id:int}" |  |  |  |  |
| Ordering.API | PUT | /api/orders/cancel | 1.0 | src/Ordering.API/Apis/OrdersApi.cs::OrdersApi.CancelOrderAsync | src/Ordering.API/Apis/OrdersApi.cs:11 | "/cancel" | bearer token |  |  |  |
| Ordering.API | PUT | /api/orders/ship | 1.0 | src/Ordering.API/Apis/OrdersApi.cs::OrdersApi.ShipOrderAsync | src/Ordering.API/Apis/OrdersApi.cs:12 | "/ship" | bearer token |  |  |  |
| Ordering.API | GET | /api/orders/{orderId:int} | 1.0 | src/Ordering.API/Apis/OrdersApi.cs::OrdersApi.GetOrderAsync | src/Ordering.API/Apis/OrdersApi.cs:13 | "{orderId:int}" | bearer token |  |  |  |
| Ordering.API | GET | /api/orders | 1.0 | src/Ordering.API/Apis/OrdersApi.cs::OrdersApi.GetOrdersByUserAsync | src/Ordering.API/Apis/OrdersApi.cs:14 | MapGet("/" | bearer token |  |  |  |
| Ordering.API | GET | /api/orders/cardtypes | 1.0 | src/Ordering.API/Apis/OrdersApi.cs::OrdersApi.GetCardTypesAsync | src/Ordering.API/Apis/OrdersApi.cs:15 | "/cardtypes" | bearer token |  |  |  |
| Ordering.API | POST | /api/orders/draft | 1.0 | src/Ordering.API/Apis/OrdersApi.cs::OrdersApi.CreateOrderDraftAsync | src/Ordering.API/Apis/OrdersApi.cs:16 | "/draft" | bearer token |  |  |  |
| Ordering.API | POST | /api/orders | 1.0 | src/Ordering.API/Apis/OrdersApi.cs::OrdersApi.CreateOrderAsync | src/Ordering.API/Apis/OrdersApi.cs:17 | MapPost("/" | bearer token |  |  |  |
| Webhooks.API | GET | /api/webhooks | 1.0 | src/Webhooks.API/Apis/WebHooksApi.cs:13 | src/Webhooks.API/Apis/WebHooksApi.cs:13 | MapGet("/" | bearer token |  |  |  |
| Webhooks.API | GET | /api/webhooks/{id:int} | 1.0 | src/Webhooks.API/Apis/WebHooksApi.cs:20 | src/Webhooks.API/Apis/WebHooksApi.cs:20 | "/{id:int}" | bearer token |  |  |  |
| Webhooks.API | POST | /api/webhooks | 1.0 | src/Webhooks.API/Apis/WebHooksApi.cs:35 | src/Webhooks.API/Apis/WebHooksApi.cs:35 | MapPost("/" | bearer token |  |  |  |
| Webhooks.API | DELETE | /api/webhooks/{id:int} | 1.0 | src/Webhooks.API/Apis/WebHooksApi.cs:66 | src/Webhooks.API/Apis/WebHooksApi.cs:66 | "/{id:int}" | bearer token |  |  |  |
| WebhookClient | OPTIONS | /check |  | src/WebhookClient/Endpoints/WebhookEndpoints.cs:16 | src/WebhookClient/Endpoints/WebhookEndpoints.cs:16 |  |  |  |  |  |
| WebhookClient | POST | /webhook-received |  | src/WebhookClient/Endpoints/WebhookEndpoints.cs:31 | src/WebhookClient/Endpoints/WebhookEndpoints.cs:31 |  |  |  |  |  |
| WebhookClient | POST | /logout |  | src/WebhookClient/Endpoints/AuthenticationEndpoints.cs:12 | src/WebhookClient/Endpoints/AuthenticationEndpoints.cs:12 |  |  |  |  |  |
| WebApp | * | /product-images/{id} |  | src/WebApp/Program.cs:32 | src/WebApp/Program.cs:32 |  |  | https+http://catalog-api/api/catalog/items/{id}/pic | MapForwarder: every method is forwarded; the pages ask it with GET and api-version=2.0 |  |
| Identity.API | GET | /Account/Login |  | src/Identity.API/Quickstart/Account/AccountController.cs::AccountController.Login | src/Identity.API/Quickstart/Account/AccountController.cs:40 | Login(string returnUrl) |  |  |  |  |
| Identity.API | POST | /Account/Login |  | src/Identity.API/Quickstart/Account/AccountController.cs::AccountController.Login | src/Identity.API/Quickstart/Account/AccountController.cs:61 | Login(LoginInputModel |  |  |  |  |
| Identity.API | GET | /Account/Logout |  | src/Identity.API/Quickstart/Account/AccountController.cs::AccountController.Logout | src/Identity.API/Quickstart/Account/AccountController.cs:147 | Logout(string logoutId) |  |  |  |  |
| Identity.API | POST | /Account/Logout |  | src/Identity.API/Quickstart/Account/AccountController.cs::AccountController.Logout | src/Identity.API/Quickstart/Account/AccountController.cs:167 | Logout(LogoutInputModel |  |  |  |  |
| Identity.API | GET | /Account/AccessDenied |  | src/Identity.API/Quickstart/Account/AccountController.cs::AccountController.AccessDenied | src/Identity.API/Quickstart/Account/AccountController.cs:197 | AccessDenied() |  |  |  |  |
| Identity.API | GET | /External/Challenge |  | src/Identity.API/Quickstart/Account/ExternalController.cs::ExternalController.Challenge | src/Identity.API/Quickstart/Account/ExternalController.cs:34 | Challenge( |  |  |  |  |
| Identity.API | GET | /External/Callback |  | src/Identity.API/Quickstart/Account/ExternalController.cs::ExternalController.Callback | src/Identity.API/Quickstart/Account/ExternalController.cs:64 | Callback() |  |  |  |  |
| Identity.API | GET | /Consent |  | src/Identity.API/Quickstart/Consent/ConsentController.cs::ConsentController.Index | src/Identity.API/Quickstart/Consent/ConsentController.cs:33 | Index(string returnUrl) | signed-in user |  |  |  |
| Identity.API | POST | /Consent |  | src/Identity.API/Quickstart/Consent/ConsentController.cs::ConsentController.Index | src/Identity.API/Quickstart/Consent/ConsentController.cs:49 | Index(ConsentInputModel | signed-in user |  |  |  |
| Identity.API | GET | /Device |  | src/Identity.API/Quickstart/Device/DeviceController.cs::DeviceController.Index | src/Identity.API/Quickstart/Device/DeviceController.cs:28 | Index() | signed-in user |  |  |  |
| Identity.API | POST | /Device/UserCodeCapture |  | src/Identity.API/Quickstart/Device/DeviceController.cs::DeviceController.UserCodeCapture | src/Identity.API/Quickstart/Device/DeviceController.cs:43 | UserCodeCapture( | signed-in user |  |  |  |
| Identity.API | POST | /Device/Callback |  | src/Identity.API/Quickstart/Device/DeviceController.cs::DeviceController.Callback | src/Identity.API/Quickstart/Device/DeviceController.cs:53 | Callback(DeviceAuthorizationInputModel | signed-in user |  |  |  |
| Identity.API | * | /Diagnostics |  | src/Identity.API/Quickstart/Diagnostics/DiagnosticsController.cs::DiagnosticsController.Index | src/Identity.API/Quickstart/Diagnostics/DiagnosticsController.cs:11 | Index() | signed-in user |  |  |  |
| Identity.API | GET | /Grants |  | src/Identity.API/Quickstart/Grants/GrantsController.cs::GrantsController.Index | src/Identity.API/Quickstart/Grants/GrantsController.cs:33 | Index() | signed-in user |  |  |  |
| Identity.API | POST | /Grants/Revoke |  | src/Identity.API/Quickstart/Grants/GrantsController.cs::GrantsController.Revoke | src/Identity.API/Quickstart/Grants/GrantsController.cs:43 | Revoke( | signed-in user |  |  |  |
| Identity.API | * | / |  | src/Identity.API/Quickstart/Home/HomeController.cs::HomeController.Index | src/Identity.API/Quickstart/Home/HomeController.cs:24 | Index() |  |  |  | /Home and /Home/Index |
| Identity.API | * | /Home/Error |  | src/Identity.API/Quickstart/Home/HomeController.cs::HomeController.Error | src/Identity.API/Quickstart/Home/HomeController.cs:39 | Error(string errorId) |  |  |  |  |
| eShop.ServiceDefaults | GET | /health |  | src/eShop.ServiceDefaults/Extensions.cs::Extensions.MapDefaultEndpoints | src/eShop.ServiceDefaults/Extensions.cs:118 |  |  |  | in the Development environment, in every service that calls MapDefaultEndpoints |  |
| eShop.ServiceDefaults | GET | /alive |  | src/eShop.ServiceDefaults/Extensions.cs::Extensions.MapDefaultEndpoints | src/eShop.ServiceDefaults/Extensions.cs:121 |  |  |  | in the Development environment, in every service that calls MapDefaultEndpoints |  |
| eShop.ServiceDefaults | GET | /openapi/{documentName}.json |  | src/eShop.ServiceDefaults/OpenApi.Extensions.cs::Extensions.UseDefaultOpenApi | src/eShop.ServiceDefaults/OpenApi.Extensions.cs:24 | MapOpenApi() |  |  | in Catalog.API, Ordering.API and Webhooks.API, which have the OpenApi section and call UseDefaultOpenApi |  |
| eShop.ServiceDefaults | GET | /scalar/{documentName} |  | src/eShop.ServiceDefaults/OpenApi.Extensions.cs::Extensions.UseDefaultOpenApi | src/eShop.ServiceDefaults/OpenApi.Extensions.cs:31 | MapScalarApiReference |  |  | in the Development environment |  |
| eShop.ServiceDefaults | GET | / |  | src/eShop.ServiceDefaults/OpenApi.Extensions.cs::Extensions.UseDefaultOpenApi | src/eShop.ServiceDefaults/OpenApi.Extensions.cs:41 | MapGet("/" |  |  | in the Development environment: a redirect to the Scalar page of the three HTTP APIs |  |

### proxy_route

| module | path | to | at | transform | api_versions |
| --- | --- | --- | --- | --- | --- |
| eShop.AppHost | /catalog-api/api/catalog/items | Catalog.API | src/eShop.AppHost/Extensions.cs:97 | removes the prefix /catalog-api | 1.0, 1, 2.0 |
| eShop.AppHost | /catalog-api/api/catalog/items/by | Catalog.API | src/eShop.AppHost/Extensions.cs:101 | removes the prefix /catalog-api | 1.0, 1, 2.0 |
| eShop.AppHost | /catalog-api/api/catalog/items/{id} | Catalog.API | src/eShop.AppHost/Extensions.cs:105 | removes the prefix /catalog-api | 1.0, 1, 2.0 |
| eShop.AppHost | /catalog-api/api/catalog/items/by/{name} | Catalog.API | src/eShop.AppHost/Extensions.cs:109 | removes the prefix /catalog-api | 1.0, 1 |
| eShop.AppHost | /catalog-api/api/catalog/items/withsemanticrelevance/{text} | Catalog.API | src/eShop.AppHost/Extensions.cs:113 | removes the prefix /catalog-api | 1.0, 1 |
| eShop.AppHost | /catalog-api/api/catalog/items/withsemanticrelevance | Catalog.API | src/eShop.AppHost/Extensions.cs:117 | removes the prefix /catalog-api | 2.0 |
| eShop.AppHost | /catalog-api/api/catalog/items/type/{typeId}/brand/{brandId?} | Catalog.API | src/eShop.AppHost/Extensions.cs:121 | removes the prefix /catalog-api | 1.0, 1 |
| eShop.AppHost | /catalog-api/api/catalog/items/type/all/brand/{brandId?} | Catalog.API | src/eShop.AppHost/Extensions.cs:125 | removes the prefix /catalog-api | 1.0, 1 |
| eShop.AppHost | /catalog-api/api/catalog/catalogTypes | Catalog.API | src/eShop.AppHost/Extensions.cs:129 | removes the prefix /catalog-api | 1.0, 1, 2.0 |
| eShop.AppHost | /catalog-api/api/catalog/catalogBrands | Catalog.API | src/eShop.AppHost/Extensions.cs:133 | removes the prefix /catalog-api | 1.0, 1, 2.0 |
| eShop.AppHost | /catalog-api/api/catalog/items/{id}/pic | Catalog.API | src/eShop.AppHost/Extensions.cs:137 | removes the prefix /catalog-api | 1.0, 1, 2.0 |
| eShop.AppHost | /api/catalog/{*any} | Catalog.API | src/eShop.AppHost/Extensions.cs:142 | none | 1.0, 1, 2.0 |
| eShop.AppHost | /api/orders/{*any} | Ordering.API | src/eShop.AppHost/Extensions.cs:146 | none | 1.0, 1 |
| eShop.AppHost | /identity/{*any} | Identity.API | src/eShop.AppHost/Extensions.cs:150 | removes the prefix /identity |  |

### grpc

| module | method | service | handler | at | auth |
| --- | --- | --- | --- | --- | --- |
| Basket.API | GetBasket | BasketApi.Basket | src/Basket.API/Grpc/BasketService.cs::BasketService.GetBasket | src/Basket.API/Proto/basket.proto:8 | anonymous allowed: an empty basket without a user |
| Basket.API | UpdateBasket | BasketApi.Basket | src/Basket.API/Grpc/BasketService.cs::BasketService.UpdateBasket | src/Basket.API/Proto/basket.proto:9 | bearer token |
| Basket.API | DeleteBasket | BasketApi.Basket | src/Basket.API/Grpc/BasketService.cs::BasketService.DeleteBasket | src/Basket.API/Proto/basket.proto:10 | bearer token |

### subscription

| module | event | handler | at | queue | note |
| --- | --- | --- | --- | --- | --- |
| Basket.API | OrderStartedIntegrationEvent | src/Basket.API/IntegrationEvents/EventHandling/OrderStartedIntegrationEventHandler.cs::OrderStartedIntegrationEventHandler.Handle | src/Basket.API/Extensions/Extensions.cs:19 | Basket |  |
| Catalog.API | OrderStatusChangedToAwaitingValidationIntegrationEvent | src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs::OrderStatusChangedToAwaitingValidationIntegrationEventHandler.Handle | src/Catalog.API/Extensions/Extensions.cs:32 |  |  |
| Catalog.API | OrderStatusChangedToPaidIntegrationEvent | src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToPaidIntegrationEventHandler.cs::OrderStatusChangedToPaidIntegrationEventHandler.Handle | src/Catalog.API/Extensions/Extensions.cs:33 |  |  |
| Ordering.API | GracePeriodConfirmedIntegrationEvent | src/Ordering.API/Application/IntegrationEvents/EventHandling/GracePeriodConfirmedIntegrationEventHandler.cs::GracePeriodConfirmedIntegrationEventHandler.Handle | src/Ordering.API/Extensions/Extensions.cs:55 |  |  |
| Ordering.API | OrderStockConfirmedIntegrationEvent | src/Ordering.API/Application/IntegrationEvents/EventHandling/OrderStockConfirmedIntegrationEventHandler.cs::OrderStockConfirmedIntegrationEventHandler.Handle | src/Ordering.API/Extensions/Extensions.cs:56 |  |  |
| Ordering.API | OrderStockRejectedIntegrationEvent | src/Ordering.API/Application/IntegrationEvents/EventHandling/OrderStockRejectedIntegrationEventHandler.cs::OrderStockRejectedIntegrationEventHandler.Handle | src/Ordering.API/Extensions/Extensions.cs:57 |  |  |
| Ordering.API | OrderPaymentFailedIntegrationEvent | src/Ordering.API/Application/IntegrationEvents/EventHandling/OrderPaymentFailedIntegrationEventHandler.cs::OrderPaymentFailedIntegrationEventHandler.Handle | src/Ordering.API/Extensions/Extensions.cs:58 |  |  |
| Ordering.API | OrderPaymentSucceededIntegrationEvent | src/Ordering.API/Application/IntegrationEvents/EventHandling/OrderPaymentSucceededIntegrationEventHandler.cs::OrderPaymentSucceededIntegrationEventHandler.Handle | src/Ordering.API/Extensions/Extensions.cs:59 |  |  |
| PaymentProcessor | OrderStatusChangedToStockConfirmedIntegrationEvent | src/PaymentProcessor/IntegrationEvents/EventHandling/OrderStatusChangedToStockConfirmedIntegrationEventHandler.cs::OrderStatusChangedToStockConfirmedIntegrationEventHandler.Handle | src/PaymentProcessor/Program.cs:6 | PaymentProcessor |  |
| Webhooks.API | ProductPriceChangedIntegrationEvent | src/Webhooks.API/IntegrationEvents/ProductPriceChangedIntegrationEventHandler.cs::ProductPriceChangedIntegrationEventHandler.Handle | src/Webhooks.API/Extensions/Extensions.cs:21 |  | the handler returns without doing anything |
| Webhooks.API | OrderStatusChangedToShippedIntegrationEvent | src/Webhooks.API/IntegrationEvents/OrderStatusChangedToShippedIntegrationEventHandler.cs::OrderStatusChangedToShippedIntegrationEventHandler.Handle | src/Webhooks.API/Extensions/Extensions.cs:22 |  |  |
| Webhooks.API | OrderStatusChangedToPaidIntegrationEvent | src/Webhooks.API/IntegrationEvents/OrderStatusChangedToPaidIntegrationEventHandler.cs::OrderStatusChangedToPaidIntegrationEventHandler.Handle | src/Webhooks.API/Extensions/Extensions.cs:23 |  |  |
| WebApp | OrderStatusChangedToAwaitingValidationIntegrationEvent | src/WebApp/Services/OrderStatus/IntegrationEvents/EventHandling/OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs::OrderStatusChangedToAwaitingValidationIntegrationEventHandler.Handle | src/WebApp/Extensions/Extensions.cs:45 |  |  |
| WebApp | OrderStatusChangedToPaidIntegrationEvent | src/WebApp/Services/OrderStatus/IntegrationEvents/EventHandling/OrderStatusChangedToPaidIntegrationEventHandler.cs::OrderStatusChangedToPaidIntegrationEventHandler.Handle | src/WebApp/Extensions/Extensions.cs:46 |  |  |
| WebApp | OrderStatusChangedToStockConfirmedIntegrationEvent | src/WebApp/Services/OrderStatus/IntegrationEvents/EventHandling/OrderStatusChangedToStockConfirmedIntegrationEventHandler.cs::OrderStatusChangedToStockConfirmedIntegrationEventHandler.Handle | src/WebApp/Extensions/Extensions.cs:47 |  |  |
| WebApp | OrderStatusChangedToShippedIntegrationEvent | src/WebApp/Services/OrderStatus/IntegrationEvents/EventHandling/OrderStatusChangedToShippedIntegrationEventHandler.cs::OrderStatusChangedToShippedIntegrationEventHandler.Handle | src/WebApp/Extensions/Extensions.cs:48 |  |  |
| WebApp | OrderStatusChangedToCancelledIntegrationEvent | src/WebApp/Services/OrderStatus/IntegrationEvents/EventHandling/OrderStatusChangedToCancelledIntegrationEventHandler.cs::OrderStatusChangedToCancelledIntegrationEventHandler.Handle | src/WebApp/Extensions/Extensions.cs:49 |  |  |
| WebApp | OrderStatusChangedToSubmittedIntegrationEvent | src/WebApp/Services/OrderStatus/IntegrationEvents/EventHandling/OrderStatusChangedToSubmittedIntegrationEventHandler.cs::OrderStatusChangedToSubmittedIntegrationEventHandler.Handle | src/WebApp/Extensions/Extensions.cs:50 |  |  |

### page

| module | template | title | route | at | auth | note | hosted_by | rendered_by |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WebApp | src/WebApp/Components/Pages/Catalog/Catalog.razor | AdventureWorks | / | src/WebApp/Components/Pages/Catalog/Catalog.razor:1 |  |  |  |  |
| WebApp | src/WebApp/Components/Pages/Item/ItemPage.razor | {item name} \| AdventureWorks | /item/{itemId:int} | src/WebApp/Components/Pages/Item/ItemPage.razor:1 |  |  |  |  |
| WebApp | src/WebApp/Components/Pages/Cart/CartPage.razor | Shopping Bag \| AdventureWorks | /cart | src/WebApp/Components/Pages/Cart/CartPage.razor:1 | signed-in user |  |  |  |
| WebApp | src/WebApp/Components/Pages/Checkout/Checkout.razor | Checkout \| AdventureWorks | /checkout | src/WebApp/Components/Pages/Checkout/Checkout.razor:1 | signed-in user |  |  |  |
| WebApp | src/WebApp/Components/Pages/User/Orders.razor | Orders \| AdventureWorks | /user/orders | src/WebApp/Components/Pages/User/Orders.razor:1 | signed-in user |  |  |  |
| WebApp | src/WebApp/Components/Pages/User/LogIn.razor |  | /user/login | src/WebApp/Components/Pages/User/LogIn.razor:1 | signed-in user: opening it starts the OpenID Connect challenge |  |  |  |
| WebApp | src/WebApp/Components/Pages/User/LogOut.razor |  | /user/logout | src/WebApp/Components/Pages/User/LogOut.razor:1 |  | exists only to receive the log out form of UserMenu.razor |  |  |
| WebhookClient | src/WebhookClient/Components/Pages/Home/Home.razor | Order management | / | src/WebhookClient/Components/Pages/Home/Home.razor:1 |  |  |  |  |
| WebhookClient | src/WebhookClient/Components/Pages/AddWebhook.razor | Register a new webhook | /add-webhook | src/WebhookClient/Components/Pages/AddWebhook.razor:1 |  |  |  |  |
| WebhookClient | src/WebhookClient/Components/Pages/LogIn.razor |  | /login | src/WebhookClient/Components/Pages/LogIn.razor:1 | signed-in user: opening it starts the OpenID Connect challenge |  |  |  |
| WebhookClient | src/WebhookClient/Components/Pages/Error.razor |  | /Error | src/WebhookClient/Components/Pages/Error.razor:1 |  |  |  |  |
| HybridApp | src/HybridApp/Components/Pages/Catalog/Catalog.razor | AdventureWorks | / | src/HybridApp/Components/Pages/Catalog/Catalog.razor:1 |  |  | BlazorWebView of src/HybridApp/MainPage.xaml |  |
| HybridApp | src/HybridApp/Components/Pages/Item/ItemPage.razor | {item name} \| AdventureWorks | /item/{itemId:int} | src/HybridApp/Components/Pages/Item/ItemPage.razor:1 |  |  | BlazorWebView of src/HybridApp/MainPage.xaml |  |
| Identity.API | src/Identity.API/Views/Account/Login.cshtml | Login | /Account/Login | src/Identity.API/Quickstart/Account/AccountController.cs:53 |  |  |  | src/Identity.API/Quickstart/Account/AccountController.cs::AccountController.Login |
| Identity.API | src/Identity.API/Views/Account/Logout.cshtml | Logout | /Account/Logout | src/Identity.API/Quickstart/Account/AccountController.cs:159 |  |  |  | src/Identity.API/Quickstart/Account/AccountController.cs::AccountController.Logout |
| Identity.API | src/Identity.API/Views/Account/LoggedOut.cshtml |  | /Account/Logout | src/Identity.API/Quickstart/Account/AccountController.cs:193 |  |  |  | src/Identity.API/Quickstart/Account/AccountController.cs::AccountController.Logout |
| Identity.API | src/Identity.API/Views/Account/AccessDenied.cshtml | Access Denied | /Account/AccessDenied | src/Identity.API/Quickstart/Account/AccountController.cs:199 |  |  |  | src/Identity.API/Quickstart/Account/AccountController.cs::AccountController.AccessDenied |
| Identity.API | src/Identity.API/Views/Consent/Index.cshtml |  | /Consent | src/Identity.API/Quickstart/Consent/ConsentController.cs:33 |  |  |  | src/Identity.API/Quickstart/Consent/ConsentController.cs::ConsentController.Index |
| Identity.API | src/Identity.API/Views/Grants/Index.cshtml | Client Application Permissions | /Grants | src/Identity.API/Quickstart/Grants/GrantsController.cs:33 |  |  |  | src/Identity.API/Quickstart/Grants/GrantsController.cs::GrantsController.Index |
| Identity.API | src/Identity.API/Views/Device/UserCodeCapture.cshtml | User Code | /Device | src/Identity.API/Quickstart/Device/DeviceController.cs:28 |  |  |  | src/Identity.API/Quickstart/Device/DeviceController.cs::DeviceController.Index |
| Identity.API | src/Identity.API/Views/Device/UserCodeConfirmation.cshtml |  | /Device/UserCodeCapture | src/Identity.API/Quickstart/Device/DeviceController.cs:43 |  |  |  | src/Identity.API/Quickstart/Device/DeviceController.cs::DeviceController.UserCodeCapture |
| Identity.API | src/Identity.API/Views/Device/Success.cshtml | Success | /Device/Callback | src/Identity.API/Quickstart/Device/DeviceController.cs:53 |  |  |  | src/Identity.API/Quickstart/Device/DeviceController.cs::DeviceController.Callback |
| Identity.API | src/Identity.API/Views/Diagnostics/Index.cshtml | Authentication Cookie | /Diagnostics | src/Identity.API/Quickstart/Diagnostics/DiagnosticsController.cs:11 |  |  |  | src/Identity.API/Quickstart/Diagnostics/DiagnosticsController.cs::DiagnosticsController.Index |
| Identity.API | src/Identity.API/Views/Home/Index.cshtml |  | / | src/Identity.API/Quickstart/Home/HomeController.cs:24 |  |  |  | src/Identity.API/Quickstart/Home/HomeController.cs::HomeController.Index |
| Identity.API | src/Identity.API/Views/Shared/Error.cshtml | Error | /Home/Error | src/Identity.API/Quickstart/Home/HomeController.cs:39 |  |  |  | src/Identity.API/Quickstart/Home/HomeController.cs::HomeController.Error |
| ClientApp | src/ClientApp/Views/LoginView.xaml |  | Login | src/ClientApp/AppShell.xaml:36 |  |  |  |  |
| ClientApp | src/ClientApp/Views/CatalogView.xaml | CATALOG | //Main/Catalog | src/ClientApp/AppShell.xaml:44 |  |  |  |  |
| ClientApp | src/ClientApp/Views/MapView.xaml | MAP | //Main/Map | src/ClientApp/AppShell.xaml:53 |  | hidden on Windows |  |  |
| ClientApp | src/ClientApp/Views/ProfileView.xaml | ORDERS | //Main/Profile | src/ClientApp/AppShell.xaml:58 |  |  |  |  |
| ClientApp | src/ClientApp/Views/FiltersView.xaml |  | Filter | src/ClientApp/AppShell.xaml.cs:31 |  |  |  |  |
| ClientApp | src/ClientApp/Views/CatalogItemView.xaml |  | ViewCatalogItem | src/ClientApp/AppShell.xaml.cs:32 |  |  |  |  |
| ClientApp | src/ClientApp/Views/BasketView.xaml | CART | Basket | src/ClientApp/AppShell.xaml.cs:33 |  |  |  |  |
| ClientApp | src/ClientApp/Views/SettingsView.xaml | SETTINGS | Settings | src/ClientApp/AppShell.xaml.cs:34 |  |  |  |  |
| ClientApp | src/ClientApp/Views/OrderDetailView.xaml | ORDER {number} | OrderDetail | src/ClientApp/AppShell.xaml.cs:35 |  |  |  |  |
| ClientApp | src/ClientApp/Views/CheckoutView.xaml | CHECKOUT | Checkout | src/ClientApp/AppShell.xaml.cs:36 |  |  |  |  |

### action

| label | in | at | does | handler | form |
| --- | --- | --- | --- | --- | --- |
| Sign in | src/WebApp/Components/Layout/UserMenu.razor | src/WebApp/Components/Layout/UserMenu.razor:25 | GET /user/login, a page behind [Authorize]: the OpenID Connect challenge sends the browser to the login of Identity.API |  |  |
| My orders | src/WebApp/Components/Layout/UserMenu.razor | src/WebApp/Components/Layout/UserMenu.razor:16 | GET /user/orders |  |  |
| Log out | src/WebApp/Components/Layout/UserMenu.razor | src/WebApp/Components/Layout/UserMenu.razor:17 | POST /user/logout (form logout): signs out of the cookie and of OpenID Connect | src/WebApp/Components/Layout/UserMenu.razor:33 |  |
| Add to shopping bag | src/WebApp/Components/Pages/Item/ItemPage.razor | src/WebApp/Components/Pages/Item/ItemPage.razor:39 | POST /item/{itemId} (form add-to-cart): gRPC UpdateBasket; without a session it goes to /user/login | src/WebApp/Components/Pages/Item/ItemPage.razor:145 |  |
| Increase quantity / Decrease quantity / Remove | src/WebApp/Components/Pages/Cart/CartPage.razor | src/WebApp/Components/Pages/Cart/CartPage.razor:50 | POST /cart (form update-cart): gRPC UpdateBasket with the new quantity | src/WebApp/Components/Pages/Cart/CartPage.razor:133 | src/WebApp/Components/Pages/Cart/CartPage.razor:107 |
| Check out | src/WebApp/Components/Pages/Cart/CartPage.razor | src/WebApp/Components/Pages/Cart/CartPage.razor:97 | GET /checkout |  |  |
| Place order | src/WebApp/Components/Pages/Checkout/Checkout.razor | src/WebApp/Components/Pages/Checkout/Checkout.razor:56 | POST /checkout (form checkout): POST /api/orders, gRPC DeleteBasket, then /user/orders | src/WebApp/Components/Pages/Checkout/Checkout.razor:101 | src/WebApp/Components/Pages/Checkout/Checkout.razor:12 |
| Ask the assistant (send a message) | src/WebApp/Components/Chatbot/Chatbot.razor | src/WebApp/Components/Chatbot/Chatbot.razor:71 | interactive server event: the conversation goes to the chat model, which may call SearchCatalog, AddToCart, GetCartContents and GetUserInfo | src/WebApp/Components/Chatbot/Chatbot.razor:115 |  |
| Log in | src/WebhookClient/Components/Layout/UserMenu.razor | src/WebhookClient/Components/Layout/UserMenu.razor:14 | GET /login?returnUrl=…, a page behind [Authorize] | src/WebhookClient/Components/Layout/UserMenu.razor:19 |  |
| Log out | src/WebhookClient/Components/Layout/UserMenu.razor | src/WebhookClient/Components/Layout/UserMenu.razor:10 | POST /logout |  | src/WebhookClient/Components/Layout/UserMenu.razor:8 |
| Add webhook registration | src/WebhookClient/Components/Pages/Home/Home.razor | src/WebhookClient/Components/Pages/Home/Home.razor:11 | GET /add-webhook |  |  |
| Register | src/WebhookClient/Components/Pages/AddWebhook.razor | src/WebhookClient/Components/Pages/AddWebhook.razor:16 | interactive server event: POST /api/webhooks with the event OrderPaid, the grant address /check and the delivery address /webhook-received | src/WebhookClient/Components/Pages/AddWebhook.razor:33 | src/WebhookClient/Components/Pages/AddWebhook.razor:11 |
| Login | src/Identity.API/Views/Account/Login.cshtml | src/Identity.API/Views/Account/Login.cshtml:48 | POST /Account/Login with Username, Password and the button value login |  | src/Identity.API/Views/Account/Login.cshtml:18 |
| Yes, Allow / No, Do Not Allow | src/Identity.API/Views/Consent/Index.cshtml | src/Identity.API/Views/Consent/Index.cshtml:90 | POST /Consent with the scopes granted |  | src/Identity.API/Views/Consent/Index.cshtml:22 |
| Revoke Access | src/Identity.API/Views/Grants/Index.cshtml | src/Identity.API/Views/Grants/Index.cshtml:37 | POST /Grants/Revoke with the client id |  | src/Identity.API/Views/Grants/Index.cshtml:35 |
| Login | src/ClientApp/Views/LoginView.xaml | src/ClientApp/Views/LoginView.xaml:73 | SignInCommand: OpenID Connect login in the system browser, or a mock login when mocks are on | src/ClientApp/ViewModels/LoginViewModel.cs:84 |  |
| Settings | src/ClientApp/Views/LoginView.xaml | src/ClientApp/Views/LoginView.xaml:63 | SettingsCommand: navigates to Settings |  |  |
| a product of the list | src/ClientApp/Views/CatalogView.xaml | src/ClientApp/Views/CatalogView.xaml:75 | ViewCatalogItemCommand: navigates to ViewCatalogItem | src/ClientApp/ViewModels/CatalogViewModel.cs:91 |  |
| Filter | src/ClientApp/Views/CatalogView.xaml | src/ClientApp/Views/CatalogView.xaml:30 | FilterCommand: opens the filters |  |  |
| Apply | src/ClientApp/Views/CatalogView.xaml | src/ClientApp/Views/CatalogView.xaml:219 | ApplyFilterCommand: GET api/catalog/items by brand and type | src/ClientApp/ViewModels/CatalogViewModel.cs:162 |  |
| Clear | src/ClientApp/Views/CatalogView.xaml | src/ClientApp/Views/CatalogView.xaml:215 | ClearFilterCommand: GET api/catalog/items | src/ClientApp/ViewModels/CatalogViewModel.cs:179 |  |
| basket badge | src/ClientApp/Views/CatalogView.xaml | src/ClientApp/Views/CatalogView.xaml:126 | ViewBasketCommand: navigates to Basket | src/ClientApp/ViewModels/CatalogViewModel.cs:193 |  |
| add to basket | src/ClientApp/Views/CatalogItemView.xaml | src/ClientApp/Views/CatalogItemView.xaml:96 | AddCatalogItemCommand: gRPC GetBasket then UpdateBasket | src/ClientApp/ViewModels/CatalogItemViewModel.cs:31 |  |
| checkout | src/ClientApp/Views/BasketView.xaml | src/ClientApp/Views/BasketView.xaml:93 | CheckoutCommand: navigates to Checkout | src/ClientApp/ViewModels/BasketViewModel.cs:105 |  |
| place order | src/ClientApp/Views/CheckoutView.xaml | src/ClientApp/Views/CheckoutView.xaml:149 | CheckoutCommand: POST api/orders, gRPC DeleteBasket, then //Main/Catalog | src/ClientApp/ViewModels/CheckoutViewModel.cs:105 |  |
| an order of the list | src/ClientApp/Views/ProfileView.xaml | src/ClientApp/Views/ProfileView.xaml:42 | OrderDetailCommand: navigates to OrderDetail | src/ClientApp/ViewModels/ProfileViewModel.cs:67 |  |
| LOGOUT | src/ClientApp/Views/ProfileView.xaml | src/ClientApp/Views/ProfileView.xaml:26 | LogoutCommand: back to Login with the Logout parameter | src/ClientApp/ViewModels/ProfileViewModel.cs:36 |  |
| cancel order | src/ClientApp/Views/OrderDetailView.xaml | src/ClientApp/Views/OrderDetailView.xaml:78 | ToggleCancelOrderCommand: PUT api/orders/cancel | src/ClientApp/ViewModels/OrderDetailViewModel.cs:44 |  |
| use mock services | src/ClientApp/Views/SettingsView.xaml | src/ClientApp/Views/SettingsView.xaml:116 | ToggleMockServicesCommand: switches every service between its mock and the real one |  |  |

### main

| module | symbol | how |
| --- | --- | --- |
| eShop.AppHost | src/eShop.AppHost/AppHost.cs:4 | top-level statements: builds the distributed application and runs it; aspire.config.json points the Aspire CLI at this project |
| Basket.API | src/Basket.API/Program.cs:1 | top-level statements, WebApplication |
| Catalog.API | src/Catalog.API/Program.cs:3 | top-level statements, WebApplication |
| Identity.API | src/Identity.API/Program.cs:1 | top-level statements, WebApplication |
| Ordering.API | src/Ordering.API/Program.cs:1 | top-level statements, WebApplication |
| OrderProcessor | src/OrderProcessor/Program.cs:1 | top-level statements, WebApplication with one hosted service |
| PaymentProcessor | src/PaymentProcessor/Program.cs:1 | top-level statements, WebApplication with one event subscription |
| Webhooks.API | src/Webhooks.API/Program.cs:1 | top-level statements, WebApplication |
| WebApp | src/WebApp/Program.cs:4 | top-level statements, WebApplication with interactive server components |
| WebhookClient | src/WebhookClient/Program.cs:1 | top-level statements, WebApplication with interactive server components |
| ClientApp | src/ClientApp/MauiProgram.cs::MauiProgram.CreateMauiApp | called by the entry point of each target: Platforms/Android/MainApplication.cs, Platforms/iOS/Program.cs, Platforms/MacCatalyst/Program.cs, Platforms/Windows/App.xaml.cs |
| HybridApp | src/HybridApp/MauiProgram.cs::MauiProgram.CreateMauiApp | called by the entry point of each target: Platforms/Android/MainApplication.cs, Platforms/iOS/Program.cs, Platforms/MacCatalyst/Program.cs, Platforms/Windows/App.xaml.cs |

### scheduled

| module | what | symbol | at | every | started_at |
| --- | --- | --- | --- | --- | --- |
| OrderProcessor | grace period check: the Submitted orders older than GracePeriodTime minutes get a GracePeriodConfirmedIntegrationEvent | src/OrderProcessor/Services/GracePeriodManagerService.cs::GracePeriodManagerService.ExecuteAsync | src/OrderProcessor/Services/GracePeriodManagerService.cs:34 | CheckUpdateTime seconds, 30 in appsettings.json | src/OrderProcessor/Extensions/Extensions.cs:19 |

### startup

| module | what | symbol | at |
| --- | --- | --- | --- |
| Catalog.API | migrates catalogdb and seeds the catalog from Setup/catalog.json when the table is empty | src/Catalog.API/Infrastructure/CatalogContextSeed.cs::CatalogContextSeed.SeedAsync | src/Catalog.API/Extensions/Extensions.cs:24 |
| Ordering.API | migrates orderingdb and seeds the three card types | src/Ordering.API/Infrastructure/OrderingContextSeed.cs::OrderingContextSeed.SeedAsync | src/Ordering.API/Extensions/Extensions.cs:21 |
| Identity.API | migrates identitydb and seeds the users alice and bob | src/Identity.API/UsersSeed.cs::UsersSeed.SeedAsync | src/Identity.API/Program.cs:12 |
| Webhooks.API | migrates webhooksdb | src/Shared/MigrateDbContextExtensions.cs::MigrationHostedService | src/Webhooks.API/Extensions/Extensions.cs:12 |
| EventBusRabbitMQ | in every service that calls AddRabbitMqEventBus: declares the exchange and the queue of the service, binds one routing key per subscribed event and starts consuming | src/EventBusRabbitMQ/RabbitMQEventBus.cs::RabbitMQEventBus.StartAsync | src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs:37 |

### event

| what | at | runs_in |
| --- | --- | --- |
| eShop Pull Request Validation: build and tests of eShop.Web.slnf, on a pull request or a push to main outside src/ClientApp and the Markdown files | .github/workflows/pr-validation.yml:3 | Github Actions |
| eShop Pull Request Validation - .NET MAUI: build of ClientApp and its unit tests on Windows, on a pull request or a push to main that touches them | .github/workflows/pr-validation-maui.yml:3 | Github Actions |
| Playwright Tests for eShop: browser journeys with the AppHost started by the runner, on a push or a pull request to main | .github/workflows/playwright.yml:2 | Github Actions |
| Markdownlint, on every pull request | .github/workflows/markdownlint.yml:8 | Github Actions |
| internal build of eShop.Web.slnf with the 1ES template, on a push to main | ci.yml:2 | Azure Pipelines |
| weekly NuGet updates in groups | .github/dependabot.yml:11 | Dependabot |

### test

| module | at | runner | needs | project |
| --- | --- | --- | --- | --- |
| Application.UnitTests | tests/Application.UnitTests/CatalogAITests.cs:11 | mstest |  |  |
| Application.UnitTests | tests/Application.UnitTests/IdentityConfigurationTests.cs:10 | mstest |  |  |
| Application.UnitTests | tests/Application.UnitTests/OrderProcessorTests.cs:15 | mstest |  |  |
| Application.UnitTests | tests/Application.UnitTests/PaymentProcessorTests.cs:13 | mstest |  |  |
| Application.UnitTests | tests/Application.UnitTests/WebhookClientTests.cs:17 | mstest |  |  |
| Application.UnitTests | tests/Application.UnitTests/WebhookTests.cs:15 | mstest |  |  |
| Basket.FunctionalTests | tests/Basket.FunctionalTests/RedisBasketRepositoryTests.cs:5 | xunit | a container runtime: the fixture starts Redis with Aspire |  |
| Basket.UnitTests | tests/Basket.UnitTests/BasketServiceTests.cs:19 | mstest |  |  |
| Catalog.FunctionalTests | tests/Catalog.FunctionalTests/CatalogApiTests.cs:29 | xunit | a container runtime: the fixture starts PostgreSQL with Aspire |  |
| ClientApp.UnitTests | tests/ClientApp.UnitTests/Services/BasketServiceTests.cs:6 | mstest |  |  |
| ClientApp.UnitTests | tests/ClientApp.UnitTests/Services/CatalogServiceTests.cs:6 | mstest |  |  |
| ClientApp.UnitTests | tests/ClientApp.UnitTests/Services/OrdersServiceTests.cs:15 | mstest |  |  |
| ClientApp.UnitTests | tests/ClientApp.UnitTests/ViewModels/CatalogItemViewModelTests.cs:33 | mstest |  |  |
| ClientApp.UnitTests | tests/ClientApp.UnitTests/ViewModels/CatalogViewModelTests.cs:31 | mstest |  |  |
| ClientApp.UnitTests | tests/ClientApp.UnitTests/ViewModels/MainViewModelTests.cs:15 | mstest |  |  |
| ClientApp.UnitTests | tests/ClientApp.UnitTests/ViewModels/MockViewModelTests.cs:15 | mstest |  |  |
| ClientApp.UnitTests | tests/ClientApp.UnitTests/ViewModels/OrderViewModelTests.cs:33 | mstest |  |  |
| Ordering.FunctionalTests | tests/Ordering.FunctionalTests/OrderingApiTests.cs:26 | xunit | a container runtime: the fixture starts two PostgreSQL servers with Aspire |  |
| Ordering.UnitTests | tests/Ordering.UnitTests/Application/IdentifiedCommandHandlerTest.cs:17 | mstest |  |  |
| Ordering.UnitTests | tests/Ordering.UnitTests/Application/NewOrderCommandHandlerTest.cs:23 | mstest |  |  |
| Ordering.UnitTests | tests/Ordering.UnitTests/Application/OrdersWebApiTest.cs:24 | mstest |  |  |
| Ordering.UnitTests | tests/Ordering.UnitTests/Application/SetStockRejectedOrderStatusCommandTest.cs:8 | mstest |  |  |
| Ordering.UnitTests | tests/Ordering.UnitTests/Domain/BuyerAggregateTest.cs:9 | mstest |  |  |
| Ordering.UnitTests | tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs:12 | mstest |  |  |
| Ordering.UnitTests | tests/Ordering.UnitTests/Domain/SeedWork/ValueObjectTests.cs:6 | mstest |  |  |
| Webhooks.FunctionalTests | tests/Webhooks.FunctionalTests/WebhooksApiTests.cs:18 | xunit | a container runtime: the fixture starts PostgreSQL and RabbitMQ with Aspire |  |
| eShop.AppHost.UnitTests | tests/eShop.AppHost.UnitTests/AppHostConfigurationTests.cs:18 | mstest |  |  |
| eshop | e2e/login.setup.ts:8 | playwright |  | setup |
| eshop | e2e/BrowseItemTest.spec.ts:3 | playwright |  | e2e tests without logged in |
| eshop | e2e/CartTest.spec.ts:4 | playwright |  | e2e tests logged in |
| eshop | e2e/CheckoutTest.spec.ts:4 | playwright |  | e2e tests logged in |

## 10. Routes and their callers

| module | method | path | from | caller | version | handler | address | resolves_to | built_at | note | through | protocol |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Catalog.API | GET | /api/catalog/items/{id:int} | WebApp | src/WebAppComponents/Services/CatalogService.cs:14 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemById | https+http://catalog-api/api/catalog/items/{id} | catalog-api | src/WebApp/Extensions/Extensions.cs:34 |  |  |  |
| Catalog.API | GET | /api/catalog/items | WebApp | src/WebAppComponents/Services/CatalogService.cs:20 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetAllItems | https+http://catalog-api/api/catalog/items?pageIndex=…&pageSize=… | catalog-api | src/WebApp/Extensions/Extensions.cs:34 |  |  |  |
| Catalog.API | GET | /api/catalog/items/by | WebApp | src/WebAppComponents/Services/CatalogService.cs:27 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemsByIds | https+http://catalog-api/api/catalog/items/by?ids=… | catalog-api | src/WebApp/Extensions/Extensions.cs:34 |  |  |  |
| Catalog.API | GET | /api/catalog/items/withsemanticrelevance | WebApp | src/WebAppComponents/Services/CatalogService.cs:34 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemsBySemanticRelevance | https+http://catalog-api/api/catalog/items/withsemanticrelevance?text=… | catalog-api | src/WebApp/Extensions/Extensions.cs:34 |  |  |  |
| Catalog.API | GET | /api/catalog/catalogbrands | WebApp | src/WebAppComponents/Services/CatalogService.cs:41 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs:93 | https+http://catalog-api/api/catalog/catalogBrands | catalog-api | src/WebApp/Extensions/Extensions.cs:34 |  |  |  |
| Catalog.API | GET | /api/catalog/catalogtypes | WebApp | src/WebAppComponents/Services/CatalogService.cs:48 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs:86 | https+http://catalog-api/api/catalog/catalogTypes | catalog-api | src/WebApp/Extensions/Extensions.cs:34 |  |  |  |
| Catalog.API | GET | /api/catalog/items/facets | WebApp | src/WebAppComponents/Services/CatalogService.cs:65 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetCatalogFacets | https+http://catalog-api/api/catalog/items/facets | catalog-api | src/WebApp/Extensions/Extensions.cs:34 |  |  |  |
| Catalog.API | GET | /api/catalog/items/{id:int}/pic | WebApp | src/WebApp/Program.cs:32 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemPictureById | https+http://catalog-api/api/catalog/items/{id}/pic | catalog-api | src/WebApp/Services/ProductImageUrlProvider.cs:8 | a forwarder: the browser asks /product-images/{id}?api-version=2.0 and WebApp passes it on |  |  |
| Ordering.API | GET | /api/orders | WebApp | src/WebApp/Services/OrderingService.cs:9 | 1.0 | src/Ordering.API/Apis/OrdersApi.cs::OrdersApi.GetOrdersByUserAsync | https+http://ordering-api/api/Orders/ | ordering-api | src/WebApp/Extensions/Extensions.cs:38 |  |  |  |
| Ordering.API | POST | /api/orders | WebApp | src/WebApp/Services/OrderingService.cs:17 | 1.0 | src/Ordering.API/Apis/OrdersApi.cs::OrdersApi.CreateOrderAsync | https+http://ordering-api/api/Orders/ | ordering-api | src/WebApp/Extensions/Extensions.cs:38 |  |  |  |
| Catalog.API | GET | /api/catalog/items/{id:int} | HybridApp | src/HybridApp/Services/CatalogService.cs:16 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemById | http://localhost:11632/api/catalog/items/{id}?api-version=2.0 | mobile-bff, then catalog-api | src/HybridApp/MauiProgram.cs:30 |  | src/eShop.AppHost/Extensions.cs:142 |  |
| Catalog.API | GET | /api/catalog/items | HybridApp | src/HybridApp/Services/CatalogService.cs:22 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetAllItems | http://localhost:11632/api/catalog/items?…&api-version=2.0 | mobile-bff, then catalog-api | src/HybridApp/MauiProgram.cs:30 |  | src/eShop.AppHost/Extensions.cs:142 |  |
| Catalog.API | GET | /api/catalog/items/by | HybridApp | src/HybridApp/Services/CatalogService.cs:29 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemsByIds | http://localhost:11632/api/catalog/items/by?ids=…&api-version=2.0 | mobile-bff, then catalog-api | src/HybridApp/MauiProgram.cs:30 |  | src/eShop.AppHost/Extensions.cs:142 |  |
| Catalog.API | GET | /api/catalog/items/withsemanticrelevance | HybridApp | src/HybridApp/Services/CatalogService.cs:36 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemsBySemanticRelevance | http://localhost:11632/api/catalog/items/withsemanticrelevance?text=…&api-version=2.0 | mobile-bff, then catalog-api | src/HybridApp/MauiProgram.cs:30 |  | src/eShop.AppHost/Extensions.cs:142 |  |
| Catalog.API | GET | /api/catalog/catalogbrands | HybridApp | src/HybridApp/Services/CatalogService.cs:43 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs:93 | http://localhost:11632/api/catalog/catalogBrands?api-version=2.0 | mobile-bff, then catalog-api | src/HybridApp/MauiProgram.cs:30 |  | src/eShop.AppHost/Extensions.cs:142 |  |
| Catalog.API | GET | /api/catalog/catalogtypes | HybridApp | src/HybridApp/Services/CatalogService.cs:50 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs:86 | http://localhost:11632/api/catalog/catalogTypes?api-version=2.0 | mobile-bff, then catalog-api | src/HybridApp/MauiProgram.cs:30 |  | src/eShop.AppHost/Extensions.cs:142 |  |
| Catalog.API | GET | /api/catalog/items/{id:int}/pic | HybridApp | src/HybridApp/Services/ProductImageUrlProvider.cs:8 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemPictureById | http://localhost:11632/api/catalog/items/{id}/pic?api-version=2.0 | mobile-bff, then catalog-api | src/HybridApp/MauiProgram.cs:9 | the address of an img element: the web view asks it, not C# code | src/eShop.AppHost/Extensions.cs:142 |  |
| Catalog.API | GET | /api/catalog/items | ClientApp | src/ClientApp/Services/Catalog/CatalogService.cs:31 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetAllItems | {GatewayCatalogEndpointBase}/api/catalog//items?type=…&brand=…&PageSize=100&PageIndex=0&api-version=2.0 | mobile-bff at :11632, then catalog-api | src/ClientApp/Services/Catalog/CatalogService.cs:29 | the address is written with a double slash before items | src/eShop.AppHost/Extensions.cs:142 |  |
| Catalog.API | GET | /api/catalog/items | ClientApp | src/ClientApp/Services/Catalog/CatalogService.cs:40 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetAllItems | {GatewayCatalogEndpointBase}/api/catalog/items?PageSize=100&api-version=2.0 | mobile-bff at :11632, then catalog-api | src/ClientApp/Services/Catalog/CatalogService.cs:38 |  | src/eShop.AppHost/Extensions.cs:142 |  |
| Catalog.API | GET | /api/catalog/items/{id:int} | ClientApp | src/ClientApp/Services/Catalog/CatalogService.cs:56 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemById | {GatewayCatalogEndpointBase}/api/catalog/items/{catalogItemId}?api-version=2.0 | mobile-bff at :11632, then catalog-api | src/ClientApp/Services/Catalog/CatalogService.cs:54 |  | src/eShop.AppHost/Extensions.cs:142 |  |
| Catalog.API | GET | /api/catalog/catalogbrands | ClientApp | src/ClientApp/Services/Catalog/CatalogService.cs:71 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs:93 | {GatewayCatalogEndpointBase}/api/catalog/catalogbrands?api-version=2.0 | mobile-bff at :11632, then catalog-api | src/ClientApp/Services/Catalog/CatalogService.cs:69 |  | src/eShop.AppHost/Extensions.cs:142 |  |
| Catalog.API | GET | /api/catalog/catalogtypes | ClientApp | src/ClientApp/Services/Catalog/CatalogService.cs:80 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs:86 | {GatewayCatalogEndpointBase}/api/catalog/catalogtypes?api-version=2.0 | mobile-bff at :11632, then catalog-api | src/ClientApp/Services/Catalog/CatalogService.cs:78 |  | src/eShop.AppHost/Extensions.cs:142 |  |
| Catalog.API | GET | /api/catalog/items/{id:int}/pic | ClientApp | src/ClientApp/Services/FixUri/FixUriService.cs:36 | 2.0 | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemPictureById | {GatewayCatalogEndpointBase}/api/catalog/items/{id}/pic?api-version=2.0 | mobile-bff at :11632, then catalog-api | src/ClientApp/Services/FixUri/FixUriService.cs:36 | the picture URI bound to XAML Image elements: loaded by the MAUI image loader | src/eShop.AppHost/Extensions.cs:142 |  |
| Ordering.API | POST | /api/orders | ClientApp | src/ClientApp/Services/Order/OrderService.cs:39 | 1.0 | src/Ordering.API/Apis/OrdersApi.cs::OrdersApi.CreateOrderAsync | {GatewayOrdersEndpointBase}/api/orders?api-version=1.0 | mobile-bff at :11632, then ordering-api | src/ClientApp/Services/Order/OrderService.cs:37 |  | src/eShop.AppHost/Extensions.cs:146 |  |
| Ordering.API | GET | /api/orders | ClientApp | src/ClientApp/Services/Order/OrderService.cs:54 | 1.0 | src/Ordering.API/Apis/OrdersApi.cs::OrdersApi.GetOrdersByUserAsync | {GatewayOrdersEndpointBase}/api/orders?api-version=1.0 | mobile-bff at :11632, then ordering-api | src/ClientApp/Services/Order/OrderService.cs:51 |  | src/eShop.AppHost/Extensions.cs:146 |  |
| Ordering.API | GET | /api/orders/{orderId:int} | ClientApp | src/ClientApp/Services/Order/OrderService.cs:73 | 1.0 | src/Ordering.API/Apis/OrdersApi.cs::OrdersApi.GetOrderAsync | {GatewayOrdersEndpointBase}/api/orders/{orderId}?api-version=1.0 | mobile-bff at :11632, then ordering-api | src/ClientApp/Services/Order/OrderService.cs:70 |  | src/eShop.AppHost/Extensions.cs:146 |  |
| Ordering.API | PUT | /api/orders/cancel | ClientApp | src/ClientApp/Services/Order/OrderService.cs:100 | 1.0 | src/Ordering.API/Apis/OrdersApi.cs::OrdersApi.CancelOrderAsync | {GatewayOrdersEndpointBase}/api/orders/cancel?api-version=1.0 | mobile-bff at :11632, then ordering-api | src/ClientApp/Services/Order/OrderService.cs:92 |  | src/eShop.AppHost/Extensions.cs:146 |  |
| Webhooks.API | POST | /api/webhooks | WebhookClient | src/WebhookClient/Services/WebHooksClient.cs:7 | 1.0 | src/Webhooks.API/Apis/WebHooksApi.cs:35 | http://webhooks-api/api/webhooks | webhooks-api | src/WebhookClient/Extensions/Extensions.cs:19 |  |  |  |
| Webhooks.API | GET | /api/webhooks | WebhookClient | src/WebhookClient/Services/WebHooksClient.cs:12 | 1.0 | src/Webhooks.API/Apis/WebHooksApi.cs:13 | http://webhooks-api/api/webhooks | webhooks-api | src/WebhookClient/Extensions/Extensions.cs:19 |  |  |  |
| WebhookClient | OPTIONS | /check | Webhooks.API | src/Webhooks.API/Services/GrantUrlTesterService.cs:21 |  | src/WebhookClient/Endpoints/WebhookEndpoints.cs:16 | the GrantUrl of the subscription request | the address WebhookClient gives for itself: SelfUrl, or the base address of the page | src/WebhookClient/Components/Pages/AddWebhook.razor:44 |  |  |  |
| WebhookClient | POST | /webhook-received | Webhooks.API | src/Webhooks.API/Services/WebhooksSender.cs:32 |  | src/WebhookClient/Endpoints/WebhookEndpoints.cs:31 | the DestUrl of each stored subscription | the address WebhookClient gave when it registered | src/WebhookClient/Components/Pages/AddWebhook.razor:45 |  |  |  |
| Basket.API | POST | /BasketApi.Basket/GetBasket | WebApp | src/WebApp/Services/BasketService.cs:11 |  | src/Basket.API/Grpc/BasketService.cs::BasketService.GetBasket | http://basket-api | basket-api | src/WebApp/Extensions/Extensions.cs:31 |  |  | grpc |
| Basket.API | POST | /BasketApi.Basket/UpdateBasket | WebApp | src/WebApp/Services/BasketService.cs:34 |  | src/Basket.API/Grpc/BasketService.cs::BasketService.UpdateBasket | http://basket-api | basket-api | src/WebApp/Extensions/Extensions.cs:31 |  |  | grpc |
| Basket.API | POST | /BasketApi.Basket/DeleteBasket | WebApp | src/WebApp/Services/BasketService.cs:17 |  | src/Basket.API/Grpc/BasketService.cs::BasketService.DeleteBasket | http://basket-api | basket-api | src/WebApp/Extensions/Extensions.cs:31 |  |  | grpc |
| Basket.API | POST | /BasketApi.Basket/GetBasket | ClientApp | src/ClientApp/Services/Basket/BasketService.cs:46 |  | src/Basket.API/Grpc/BasketService.cs::BasketService.GetBasket | {GatewayBasketEndpointBase} | http://localhost:5221 by default | src/ClientApp/Services/Basket/BasketService.cs:125 |  |  | grpc |
| Basket.API | POST | /BasketApi.Basket/UpdateBasket | ClientApp | src/ClientApp/Services/Basket/BasketService.cs:84 |  | src/Basket.API/Grpc/BasketService.cs::BasketService.UpdateBasket | {GatewayBasketEndpointBase} | http://localhost:5221 by default | src/ClientApp/Services/Basket/BasketService.cs:125 |  |  | grpc |
| Basket.API | POST | /BasketApi.Basket/DeleteBasket | ClientApp | src/ClientApp/Services/Basket/BasketService.cs:108 |  | src/Basket.API/Grpc/BasketService.cs::BasketService.DeleteBasket | {GatewayBasketEndpointBase} | http://localhost:5221 by default | src/ClientApp/Services/Basket/BasketService.cs:125 |  |  | grpc |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| redis | StringGetLease of /basket/{id} | src/Basket.API/Repositories/RedisBasketRepository.cs:25 |
| redis | StringSet of /basket/{id} with the basket in JSON | src/Basket.API/Repositories/RedisBasketRepository.cs:37 |
| redis | KeyDelete of /basket/{id} | src/Basket.API/Repositories/RedisBasketRepository.cs:20 |
| rabbitmq | BasicPublish to the direct exchange eshop_event_bus, routing key the name of the event type | src/EventBusRabbitMQ/RabbitMQEventBus.cs:97 |
| rabbitmq | BasicConsume on the queue named by EventBus:SubscriptionClientName, bound once per subscribed event | src/EventBusRabbitMQ/RabbitMQEventBus.cs:274 |
| postgresql | Entity Framework Core on catalogdb, with the vector extension | src/Catalog.API/Extensions/Extensions.cs:15 |
| postgresql | Entity Framework Core on orderingdb | src/Ordering.API/Extensions/Extensions.cs:17 |
| postgresql | Entity Framework Core on identitydb | src/Identity.API/Program.cs:7 |
| postgresql | Entity Framework Core on webhooksdb | src/Webhooks.API/Extensions/Extensions.cs:10 |
| postgresql | a SELECT on ordering.orders of orderingdb with Npgsql, at every check | src/OrderProcessor/Services/GracePeriodOrdersRepository.cs:33 |
| azure.openai | embeddings of every seeded product, when a model is configured (textEmbeddingModel) | src/Catalog.API/Services/CatalogAI.cs:40 |
| azure.openai | the embedding of a search text or of a created or updated product | src/Catalog.API/Services/CatalogAI.cs:61 |
| azure.openai | chat completion with four tools, when a model is configured (chatModel) | src/WebApp/Components/Chatbot/ChatState.cs:78 |
| ollama | embedding client, only when OllamaEnabled is true | src/Catalog.API/Extensions/Extensions.cs:40 |
| ollama | chat client, only when OllamaEnabled is true | src/WebApp/Extensions/Extensions.cs:99 |
| OTLP endpoint | traces, metrics and logs, when OTEL_EXPORTER_OTLP_ENDPOINT is set | src/eShop.ServiceDefaults/Extensions.cs:87 |
| Identity.API | OpenID Connect metadata and signing keys of the authority, to validate bearer tokens in Basket.API, Ordering.API and Webhooks.API | src/eShop.ServiceDefaults/AuthenticationExtensions.cs:38 |
| Google Maps | the map control of the MAP tab, on every target but Windows | src/ClientApp/MauiProgram.cs:50 |
| Identity.API | the login page opened in the system browser with WebAuthenticator, back through maui://authcallback | src/ClientApp/Views/MauiAuthenticationBrowser.cs:13 |
| azure.containerapps | the publish and deploy target of the application model | src/eShop.AppHost/AppHost.cs:7 |
| azure.openai | provisions the Foundry resource and two deployments when UseFoundry is true | src/eShop.AppHost/Extensions.cs:54 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| catalogdb/Catalog | postgres table of CatalogItem, with a vector column for the embedding | src/Catalog.API/Infrastructure/EntityConfigurations/CatalogItemEntityTypeConfiguration.cs:8, src/Catalog.API/Infrastructure/CatalogContext.cs:14 | entità | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.UpdateItem, src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.CreateItem, src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.DeleteItemById, src/Catalog.API/Infrastructure/CatalogContextSeed.cs::CatalogContextSeed.SeedAsync, src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToPaidIntegrationEventHandler.cs::OrderStatusChangedToPaidIntegrationEventHandler.Handle | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetAllItems, src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetCatalogFacets, src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemsByIds, src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemById, src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemPictureById, src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemsBySemanticRelevance, src/Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs::OrderStatusChangedToAwaitingValidationIntegrationEventHandler.Handle |  |  |
| catalogdb/CatalogBrand | postgres table | src/Catalog.API/Infrastructure/EntityConfigurations/CatalogBrandEntityTypeConfiguration.cs:8, src/Catalog.API/Infrastructure/CatalogContext.cs:15 | entità | src/Catalog.API/Infrastructure/CatalogContextSeed.cs::CatalogContextSeed.SeedAsync | src/Catalog.API/Apis/CatalogApi.cs:93, src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetAllItems, src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemById |  |  |
| catalogdb/CatalogType | postgres table | src/Catalog.API/Infrastructure/EntityConfigurations/CatalogTypeEntityTypeConfiguration.cs:8, src/Catalog.API/Infrastructure/CatalogContext.cs:16 | entità | src/Catalog.API/Infrastructure/CatalogContextSeed.cs::CatalogContextSeed.SeedAsync | src/Catalog.API/Apis/CatalogApi.cs:86 |  |  |
| catalogdb/IntegrationEventLog | postgres table, the outbox of Catalog.API | src/IntegrationEventLogEF/IntegrationLogExtensions.cs:9, src/Catalog.API/Infrastructure/CatalogContext.cs:26 | entità | src/IntegrationEventLogEF/Services/IntegrationEventLogService.cs::IntegrationEventLogService.SaveEventAsync, src/IntegrationEventLogEF/Services/IntegrationEventLogService.cs::IntegrationEventLogService.UpdateEventStatus |  | `{"writes": ["src/Catalog.API/IntegrationEvents/CatalogIntegrationEventService.cs::CatalogIntegrationEventService.SaveEventAndCatalogContextChangesAsync", "src/Catalog.API/IntegrationEvents/CatalogIntegrationEventService.cs::CatalogIntegrationEventService.PublishThroughEventBusAsync"]}` |  |
| orderingdb/ordering.orders | postgres table of Order, with the status as text | src/Ordering.Infrastructure/EntityConfigurations/OrderEntityTypeConfiguration.cs:7, src/Ordering.Infrastructure/OrderingContext.cs:12 | entità | src/Ordering.Infrastructure/Repositories/OrderRepository.cs::OrderRepository.Add, src/Ordering.Infrastructure/Repositories/OrderRepository.cs::OrderRepository.Update | src/Ordering.Infrastructure/Repositories/OrderRepository.cs::OrderRepository.GetAsync, src/Ordering.API/Application/Queries/OrderQueries.cs::OrderQueries.GetOrderAsync, src/Ordering.API/Application/Queries/OrderQueries.cs::OrderQueries.GetOrdersFromUserAsync, src/OrderProcessor/Services/GracePeriodOrdersRepository.cs::GracePeriodOrdersRepository.GetConfirmedGracePeriodOrdersAsync |  | OrderProcessor reads it with its own SQL: a second module on the same table |
| orderingdb/ordering.orderItems | postgres table of OrderItem | src/Ordering.Infrastructure/EntityConfigurations/OrderItemEntityTypeConfiguration.cs:8, src/Ordering.Infrastructure/OrderingContext.cs:13 | entità | src/Ordering.Infrastructure/Repositories/OrderRepository.cs::OrderRepository.Add | src/Ordering.API/Application/Queries/OrderQueries.cs::OrderQueries.GetOrderAsync, src/Ordering.API/Application/Queries/OrderQueries.cs::OrderQueries.GetOrdersFromUserAsync |  |  |
| orderingdb/ordering.buyers | postgres table of Buyer | src/Ordering.Infrastructure/EntityConfigurations/BuyerEntityTypeConfiguration.cs:8, src/Ordering.Infrastructure/OrderingContext.cs:15 | entità | src/Ordering.Infrastructure/Repositories/BuyerRepository.cs::BuyerRepository.Add, src/Ordering.Infrastructure/Repositories/BuyerRepository.cs::BuyerRepository.Update | src/Ordering.Infrastructure/Repositories/BuyerRepository.cs::BuyerRepository.FindAsync, src/Ordering.Infrastructure/Repositories/BuyerRepository.cs::BuyerRepository.FindByIdAsync |  |  |
| orderingdb/ordering.paymentmethods | postgres table of PaymentMethod | src/Ordering.Infrastructure/EntityConfigurations/PaymentMethodEntityTypeConfiguration.cs:8, src/Ordering.Infrastructure/OrderingContext.cs:14 | entità | src/Ordering.Infrastructure/Repositories/BuyerRepository.cs::BuyerRepository.Add, src/Ordering.Infrastructure/Repositories/BuyerRepository.cs::BuyerRepository.Update | src/Ordering.Infrastructure/Repositories/BuyerRepository.cs::BuyerRepository.FindAsync |  |  |
| orderingdb/ordering.cardtypes | postgres table of CardType, three rows seeded at start | src/Ordering.Infrastructure/EntityConfigurations/CardTypeEntityTypeConfiguration.cs:8, src/Ordering.Infrastructure/OrderingContext.cs:16 | entità | src/Ordering.API/Infrastructure/OrderingContextSeed.cs::OrderingContextSeed.SeedAsync | src/Ordering.API/Application/Queries/OrderQueries.cs::OrderQueries.GetCardTypesAsync |  |  |
| orderingdb/ordering.requests | postgres table of ClientRequest: the ids of the commands already handled | src/Ordering.Infrastructure/EntityConfigurations/ClientRequestEntityTypeConfiguration.cs:8 | entità | src/Ordering.Infrastructure/Idempotency/RequestManager.cs::RequestManager.CreateRequestForCommandAsync | src/Ordering.Infrastructure/Idempotency/RequestManager.cs::RequestManager.ExistAsync |  |  |
| orderingdb/ordering.IntegrationEventLog | postgres table, the outbox of Ordering.API | src/IntegrationEventLogEF/IntegrationLogExtensions.cs:9, src/Ordering.Infrastructure/OrderingContext.cs:44 | entità | src/IntegrationEventLogEF/Services/IntegrationEventLogService.cs::IntegrationEventLogService.SaveEventAsync, src/IntegrationEventLogEF/Services/IntegrationEventLogService.cs::IntegrationEventLogService.UpdateEventStatus | src/IntegrationEventLogEF/Services/IntegrationEventLogService.cs::IntegrationEventLogService.RetrieveEventLogsPendingToPublishAsync | `{"writes": ["src/Ordering.API/Application/IntegrationEvents/OrderingIntegrationEventService.cs::OrderingIntegrationEventService.AddAndSaveEventAsync"], "reads": ["src/Ordering.API/Application/IntegrationEvents/OrderingIntegrationEventService.cs::OrderingIntegrationEventService.PublishEventsThroughEventBusAsync"]}` |  |
| identitydb/AspNetUsers | postgres table of ApplicationUser, written through ASP.NET Identity | src/Identity.API/Data/Migrations/20230925223402_InitialMigration.cs:30, src/Identity.API/Models/ApplicationUser.cs:4 | entità | src/Identity.API/UsersSeed.cs::UsersSeed.SeedAsync | src/Identity.API/Quickstart/Account/AccountController.cs::AccountController.Login, src/Identity.API/Services/ProfileService.cs::ProfileService.GetProfileDataAsync, src/Identity.API/Services/ProfileService.cs::ProfileService.IsActiveAsync |  |  |
| webhooksdb/Subscriptions | postgres table of WebhookSubscription | src/Webhooks.API/Migrations/20230925222606_Initial.cs:16, src/Webhooks.API/Infrastructure/WebhooksContext.cs:10 | entità | src/Webhooks.API/Apis/WebHooksApi.cs:54, src/Webhooks.API/Apis/WebHooksApi.cs:76 | src/Webhooks.API/Apis/WebHooksApi.cs:16, src/Webhooks.API/Apis/WebHooksApi.cs:26, src/Webhooks.API/Apis/WebHooksApi.cs:72, src/Webhooks.API/Services/WebhooksRetriever.cs::WebhooksRetriever.GetSubscriptionsOfType |  |  |
| redis//basket/{id} | redis string per user id, the basket in JSON: the store of record, not a cache | src/Basket.API/Repositories/RedisBasketRepository.cs:13 | entità | src/Basket.API/Repositories/RedisBasketRepository.cs::RedisBasketRepository.UpdateBasketAsync, src/Basket.API/Repositories/RedisBasketRepository.cs::RedisBasketRepository.DeleteBasketAsync | src/Basket.API/Repositories/RedisBasketRepository.cs::RedisBasketRepository.GetBasketAsync | `{"writes": ["src/Basket.API/Grpc/BasketService.cs::BasketService.UpdateBasket", "src/Basket.API/Grpc/BasketService.cs::BasketService.DeleteBasket", "src/Basket.API/IntegrationEvents/EventHandling/OrderStartedIntegrationEventHandler.cs::OrderStartedIntegrationEventHandler.Handle"], "reads": ["src/Basket.API/Grpc/BasketService.cs::BasketService.GetBasket"]}` |  |
| rabbitmq/eshop_event_bus | direct exchange, one queue per service named by EventBus:SubscriptionClientName, routing key the event type name | src/EventBusRabbitMQ/RabbitMQEventBus.cs:20 | coda | src/EventBusRabbitMQ/RabbitMQEventBus.cs::RabbitMQEventBus.PublishAsync | src/EventBusRabbitMQ/RabbitMQEventBus.cs::RabbitMQEventBus.OnMessageReceived |  |  |
| WebhookClient memory/received hooks | in-memory queue of the process, lost at restart | src/WebhookClient/Services/HooksRepository.cs:7 | entità | src/WebhookClient/Services/HooksRepository.cs::HooksRepository.AddNew | src/WebhookClient/Services/HooksRepository.cs::HooksRepository.GetAll |  |  |
| WebApp memory/order status subscriptions | in-memory dictionary, buyer id to the callbacks of the open pages | src/WebApp/Services/OrderStatus/OrderStatusNotificationService.cs:7 | entità | src/WebApp/Services/OrderStatus/OrderStatusNotificationService.cs::OrderStatusNotificationService.SubscribeToOrderStatusNotifications | src/WebApp/Services/OrderStatus/OrderStatusNotificationService.cs::OrderStatusNotificationService.NotifyOrderStatusChangedAsync |  |  |
| WebApp cookies/session | authentication cookie with the saved tokens, lifetime SessionCookieLifetimeMinutes | src/WebApp/Extensions/Extensions.cs:71 | entità | src/WebApp/Extensions/Extensions.cs::Extensions.AddAuthenticationServices, src/WebApp/Services/LogOutService.cs::LogOutService.LogOutAsync | src/eShop.ServiceDefaults/HttpClientExtensions.cs:40 |  |  |
| WebhookClient cookies/.AspNetCore.WebHooksClientIdentity | authentication cookie with the saved tokens | src/WebhookClient/Extensions/Extensions.cs:46 | entità | src/WebhookClient/Extensions/Extensions.cs::Extensions.AddAuthenticationServices, src/WebhookClient/Endpoints/AuthenticationEndpoints.cs:15 | src/eShop.ServiceDefaults/HttpClientExtensions.cs:40 |  |  |
| ClientApp SecureStorage/user_token | secure storage of the device: access, id and refresh token in JSON | src/ClientApp/Services/Settings/SettingsService.cs:11 | entità | src/ClientApp/Services/Settings/SettingsService.cs::SettingsService.SetUserTokenAsync | src/ClientApp/Services/Settings/SettingsService.cs::SettingsService.GetUserTokenAsync |  |  |
| ClientApp Preferences/settings | device preferences: use_mocks, url_base, url_shopping, url_orders, url_basket, client id and callback, location flags | src/ClientApp/Services/Settings/SettingsService.cs:12 | entità | src/ClientApp/ViewModels/SettingsViewModel.cs:259, src/ClientApp/ViewModels/SettingsViewModel.cs:265, src/ClientApp/ViewModels/SettingsViewModel.cs:270, src/ClientApp/ViewModels/SettingsViewModel.cs:275, src/ClientApp/ViewModels/SettingsViewModel.cs:280 | src/ClientApp/Services/Catalog/CatalogService.cs:38, src/ClientApp/Services/Order/OrderService.cs:37, src/ClientApp/Services/Basket/BasketService.cs:125, src/ClientApp/Services/Identity/IdentityService.cs:137 |  |  |
| Catalog.API files/Pics | folder of .webp pictures copied beside the binaries, one per product id | src/Catalog.API/Program.cs:9, src/Catalog.API/Catalog.API.csproj:46 | filesystem |  | src/Catalog.API/Apis/CatalogApi.cs::CatalogApi.GetItemPictureById |  |  |
| Catalog.API files/Setup/catalog.json | JSON file of the sample products, read from the content root at the first start | src/Catalog.API/Infrastructure/CatalogContextSeed.cs:25 | filesystem |  | src/Catalog.API/Infrastructure/CatalogContextSeed.cs::CatalogContextSeed.SeedAsync |  |  |
| playwright/.auth/user.json | browser storage state of the logged-in test user, written by the setup project and not tracked | playwright.config.ts:5 | filesystem | e2e/login.setup.ts:19 | playwright.config.ts:42 |  |  |

## 13. Configuration

| declared_in | key | reads | note |
| --- | --- | --- | --- |
| src/eShop.AppHost/AppHost.cs:33, src/Basket.API/appsettings.json:14 | ConnectionStrings:redis | src/Basket.API/Extensions/Extensions.cs:14 |  |
| src/eShop.AppHost/AppHost.cs:34, src/eShop.AppHost/AppHost.cs:39, src/eShop.AppHost/AppHost.cs:43, src/eShop.AppHost/AppHost.cs:49, src/eShop.AppHost/AppHost.cs:54, src/eShop.AppHost/AppHost.cs:57, src/eShop.AppHost/AppHost.cs:77, src/Basket.API/appsettings.json:15, src/Catalog.API/appsettings.json:19, src/Ordering.API/appsettings.json:24, src/OrderProcessor/appsettings.json:9, src/PaymentProcessor/appsettings.json:9, src/Webhooks.API/appsettings.json:24 | ConnectionStrings:eventbus | src/Basket.API/Extensions/Extensions.cs:18, src/Catalog.API/Extensions/Extensions.cs:31, src/Ordering.API/Extensions/Extensions.cs:28, src/OrderProcessor/Extensions/Extensions.cs:10, src/PaymentProcessor/Program.cs:5, src/Webhooks.API/Extensions/Extensions.cs:7, src/WebApp/Extensions/Extensions.cs:17 | PaymentProcessor and WebApp ask it as EventBus: configuration keys are case-insensitive |
| src/eShop.AppHost/AppHost.cs:40, src/Catalog.API/appsettings.Development.json:3 | ConnectionStrings:catalogdb | src/Catalog.API/Extensions/Extensions.cs:15 |  |
| src/eShop.AppHost/AppHost.cs:27, src/Identity.API/appsettings.Development.json:3 | ConnectionStrings:identitydb | src/Identity.API/Program.cs:7 |  |
| src/eShop.AppHost/AppHost.cs:44, src/eShop.AppHost/AppHost.cs:50, src/Ordering.API/appsettings.Development.json:3 | ConnectionStrings:orderingdb | src/Ordering.API/Extensions/Extensions.cs:17, src/OrderProcessor/Extensions/Extensions.cs:13 |  |
| src/eShop.AppHost/AppHost.cs:58, src/Webhooks.API/appsettings.Development.json:10 | ConnectionStrings:webhooksdb | src/Webhooks.API/Extensions/Extensions.cs:10 |  |
| src/eShop.AppHost/Extensions.cs:58 | ConnectionStrings:textEmbeddingModel | src/Catalog.API/Extensions/Extensions.cs:43 |  |
| src/eShop.AppHost/Extensions.cs:59 | ConnectionStrings:chatModel | src/WebApp/Extensions/Extensions.cs:102 |  |
| src/eShop.AppHost/Extensions.cs:78 | ConnectionStrings:embedding | src/Catalog.API/Extensions/Extensions.cs:40 |  |
| src/eShop.AppHost/Extensions.cs:81 | ConnectionStrings:chat | src/WebApp/Extensions/Extensions.cs:99 |  |
| src/eShop.AppHost/AppHost.cs:35, src/eShop.AppHost/AppHost.cs:46, src/eShop.AppHost/AppHost.cs:59, src/Basket.API/Properties/launchSettings.json:8, src/Webhooks.API/appsettings.json:30 | Identity:Url | src/eShop.ServiceDefaults/AuthenticationExtensions.cs:35, src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs:169 |  |
| src/Basket.API/appsettings.json:18, src/Ordering.API/appsettings.json:30, src/Webhooks.API/appsettings.json:31 | Identity:Audience | src/eShop.ServiceDefaults/AuthenticationExtensions.cs:36 |  |
| src/eShop.AppHost/AppHost.cs:69, src/eShop.AppHost/AppHost.cs:79 | IdentityUrl | src/WebApp/Extensions/Extensions.cs:60, src/WebhookClient/Extensions/Extensions.cs:29 |  |
| src/eShop.AppHost/AppHost.cs:95, src/eShop.AppHost/AppHost.cs:96 | CallBackUrl | src/WebApp/Extensions/Extensions.cs:61, src/WebhookClient/Extensions/Extensions.cs:30 |  |
| src/eShop.AppHost/AppHost.cs:99 | BasketApiClient | src/Identity.API/Configuration/Config.cs:151 |  |
| src/eShop.AppHost/AppHost.cs:100 | OrderingApiClient | src/Identity.API/Configuration/Config.cs:166 |  |
| src/eShop.AppHost/AppHost.cs:101 | WebhooksApiClient | src/Identity.API/Configuration/Config.cs:181 |  |
| src/eShop.AppHost/AppHost.cs:102 | WebhooksWebClient | src/Identity.API/Configuration/Config.cs:120, src/Identity.API/Configuration/Config.cs:128 |  |
| src/eShop.AppHost/AppHost.cs:103 | WebAppClient | src/Identity.API/Configuration/Config.cs:84, src/Identity.API/Configuration/Config.cs:93 |  |
| src/Identity.API/appsettings.json:8 | MauiCallback | src/Identity.API/Configuration/Config.cs:54 |  |
| README.md:107 | UseFoundry | src/eShop.AppHost/Extensions.cs:15 |  |
| src/eShop.AppHost/Extensions.cs:79, src/eShop.AppHost/Extensions.cs:82 | OllamaEnabled | src/Catalog.API/Extensions/Extensions.cs:38, src/WebApp/Extensions/Extensions.cs:97 |  |
| .github/workflows/playwright.yml:36 | ESHOP_USE_HTTP_ENDPOINTS | src/eShop.AppHost/AppHost.cs:113 |  |
| src/eShop.AppHost/Extensions.cs:36 | ASPNETCORE_FORWARDEDHEADERS_ENABLED |  |  |
|  | OTEL_EXPORTER_OTLP_ENDPOINT | src/eShop.ServiceDefaults/Extensions.cs:87 |  |
| src/Basket.API/appsettings.json:21, src/Catalog.API/appsettings.json:22, src/Ordering.API/appsettings.json:27, src/OrderProcessor/appsettings.json:12, src/PaymentProcessor/appsettings.json:12, src/WebApp/appsettings.json:10, src/Webhooks.API/appsettings.json:27 | EventBus:SubscriptionClientName | src/EventBusRabbitMQ/RabbitMQEventBus.cs:25 |  |
|  | EventBus:RetryCount | src/EventBusRabbitMQ/RabbitMQEventBus.cs:22 |  |
| src/OrderProcessor/appsettings.json:15 | BackgroundTaskOptions:GracePeriodTime | src/OrderProcessor/Services/GracePeriodManagerService.cs:51 |  |
| src/OrderProcessor/appsettings.json:16 | BackgroundTaskOptions:CheckUpdateTime | src/OrderProcessor/Services/GracePeriodManagerService.cs:17 |  |
| src/PaymentProcessor/appsettings.json:15 | PaymentOptions:PaymentSucceeded | src/PaymentProcessor/IntegrationEvents/EventHandling/OrderStatusChangedToStockConfirmedIntegrationEventHandler.cs:21 |  |
| src/Catalog.API/appsettings.json:25 | CatalogOptions:UseCustomizationData | src/Catalog.API/Infrastructure/CatalogContextSeed.cs:15 |  |
| src/Catalog.API/appsettings.json:8, src/Ordering.API/appsettings.json:9, src/Webhooks.API/appsettings.json:9 | OpenApi | src/eShop.ServiceDefaults/OpenApi.Extensions.cs:17, src/eShop.ServiceDefaults/OpenApi.Extensions.cs:51 |  |
| src/WebApp/appsettings.json:12 | SessionCookieLifetimeMinutes | src/WebApp/Extensions/Extensions.cs:62, src/WebhookClient/Extensions/Extensions.cs:31 |  |
| src/WebhookClient/appsettings.json:10 | WebhookClientOptions:Token | src/WebhookClient/Endpoints/WebhookEndpoints.cs:14, src/WebhookClient/Components/Pages/AddWebhook.razor:30 |  |
|  | WebhookClientOptions:SelfUrl | src/WebhookClient/Components/Pages/AddWebhook.razor:41 |  |
|  | ValidateToken | src/WebhookClient/Endpoints/WebhookEndpoints.cs:13 |  |
| src/Basket.API/appsettings.json:10 | Kestrel:EndpointDefaults:Protocols |  |  |
| .github/workflows/playwright.yml:37 | USERNAME1 | e2e/login.setup.ts:15 |  |
| .github/workflows/playwright.yml:38 | PASSWORD | e2e/login.setup.ts:16 |  |
|  | CI | playwright.config.ts:15, playwright.config.ts:17, playwright.config.ts:89, playwright.config.ts:92 |  |
| src/eShop.AppHost/Properties/launchSettings.json:8, src/Basket.API/Properties/launchSettings.json:6, src/Catalog.API/Properties/launchSettings.json:6, src/Identity.API/Properties/launchSettings.json:6, src/Identity.API/Properties/launchSettings.json:14, src/Ordering.API/Properties/launchSettings.json:6, src/OrderProcessor/Properties/launchSettings.json:8, src/PaymentProcessor/Properties/launchSettings.json:6, src/Webhooks.API/Properties/launchSettings.json:6, src/WebApp/Properties/launchSettings.json:8, src/WebApp/Properties/launchSettings.json:17, src/WebhookClient/Properties/launchSettings.json:16, src/WebhookClient/Properties/launchSettings.json:25 | applicationUrl (launch profiles) | src/eShop.AppHost/AppHost.cs:22 | the AppHost starts Identity.API, WebApp and WebhookClient with the profile https, or http when ESHOP_USE_HTTP_ENDPOINTS is 1; the others with their first profile |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | whole_system | port | port_in | surface | ports | needs | note | in_daodan | from_docs | configured_in | also_in | runner | scope | before | env | targets | framework | interactive | launcher | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Online store | . | dotnet, run, --project, src/eShop.AppHost/eShop.AppHost.csproj | project | dichiarato | playwright.config.ts:87 | dotnet run --project src/eShop.AppHost/eShop.AppHost.csproj | Starts the AppHost, which launches the containers and every service together: the command Playwright uses as its web server. | yes | 5045 | playwright.config.ts:88 | web | `[{"service": "webapp", "port": 5045, "port_in": "src/WebApp/Properties/launchSettings.json:8"}, {"service": "identity-api", "port": 5223, "port_in": "src/Identity.API/Properties/launchSettings.json:6"}, {"service": "basket-api", "port": 5221, "port_in": "src/Basket.API/Properties/launchSettings.json:6"}, {"service": "catalog-api", "port": 5222, "port_in": "src/Catalog.API/Properties/launchSettings.json:6"}, {"service": "ordering-api", "port": 5224, "port_in": "src/Ordering.API/Properties/launchSettings.json:6"}, {"service": "order-processor", "port": 16888, "port_in": "src/OrderProcessor/Properties/launchSettings.json:8"}, {"service": "payment-processor", "port": 5226, "port_in": "src/PaymentProcessor/Properties/launchSettings.json:6"}, {"service": "webhooks-api", "port": 5227, "port_in": "src/Webhooks.API/Properties/launchSettings.json:6"}, {"service": "webhooksclient", "port": 5062, "port_in": "src/WebhookClient/Properties/launchSettings.json:16"}, {"service": "mobile-bff", "port": 11632, "port_in": "src/ClientApp/ViewModels/SettingsViewModel.cs:58"}, {"service": "Aspire dashboard", "port": 18848, "port_in": "src/eShop.AppHost/Properties/launchSettings.json:8"}]` | `{"tools": [{"name": ".NET SDK 10.0.302", "at": "global.json:3"}, {"name": "a container runtime (Docker Desktop or Podman), running", "at": "README.md:26"}], "services": [{"name": "redis", "at": "src/eShop.AppHost/AppHost.cs:9"}, {"name": "rabbitmq", "at": "src/eShop.AppHost/AppHost.cs:10"}, {"name": "postgres (ankane/pgvector)", "at": "src/eShop.AppHost/AppHost.cs:12"}]}` | The AppHost itself starts Redis, RabbitMQ and PostgreSQL as containers. Without ESHOP_USE_HTTP_ENDPOINTS=1, identity-api, webapp and webhooksclient use the https profile (5243, 7298 and 7260 beside the http ports). The port 11632 of mobile-bff is written only in the clients. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  | Online store | . | aspire, run | project | dichiarato | README.md:52 | aspire run | Starts the whole system with the Aspire CLI, which reads the AppHost project from aspire.config.json. | yes | 5045 | src/WebApp/Properties/launchSettings.json:8 | web |  | `{"tools": [{"name": ".NET SDK 10.0.302", "at": "global.json:3"}, {"name": "Aspire CLI", "at": "README.md:20"}, {"name": "a container runtime (Docker Desktop or Podman), running", "at": "README.md:26"}]}` | It stays in the foreground until Ctrl+C and prints the address of the dashboard with a token. With UseFoundry=true it also creates the models on Azure. | not measured | yes | aspire.config.json:3 |  |  |  |  |  |  |  |  |  |  |
| starts |  | Online store | . | aspire, start | project | dichiarato | README.md:66 | aspire start | Starts the whole system in the background with the Aspire CLI. | yes | 5045 | src/WebApp/Properties/launchSettings.json:8 | web |  | `{"tools": [{"name": ".NET SDK 10.0.302", "at": "global.json:3"}, {"name": "Aspire CLI", "at": "README.md:20"}, {"name": "a container runtime (Docker Desktop or Podman), running", "at": "README.md:26"}]}` | The README pairs it with aspire ps to see the state and aspire stop to stop it. | not measured | yes | aspire.config.json:3 |  |  |  |  |  |  |  |  |  |  |
| starts | eShop.AppHost |  | src/eShop.AppHost | dotnet, run | convention | dichiarato | src/eShop.AppHost/eShop.AppHost.csproj:1 | Sdk="Aspire.AppHost.Sdk/13.6.0" | Starts the AppHost from its own folder: the same start of the whole system, seen from the module. |  | 18848 | src/eShop.AppHost/Properties/launchSettings.json:8 |  |  | `{"tools": [{"name": ".NET SDK 10.0.302", "at": "global.json:3"}, {"name": "a container runtime (Docker Desktop or Podman), running", "at": "README.md:26"}]}` | The port is the http one of the Aspire dashboard in the launch profile; the services listen on the ports of the whole-system entry. | not measured |  | src/eShop.AppHost/Properties/launchSettings.json:4 |  |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | dotnet, build, eShop.Web.slnf | ci | dichiarato | .github/workflows/pr-validation.yml:27 | dotnet build eShop.Web.slnf | Builds the 25 projects of the web solution filter: everything but HybridApp, ClientApp and its tests. | yes |  |  |  |  | `{"tools": [{"name": "actions/setup-dotnet@v3 with global.json", "at": ".github/workflows/pr-validation.yml:25"}]}` |  | not measured |  |  | ci.yml:44 |  |  |  |  |  |  |  |  |  |
| tests |  |  | . | dotnet, test, --solution, eShop.Web.slnf, --no-build, --no-progress, --output, detailed | ci | dichiarato | .github/workflows/pr-validation.yml:29 | dotnet test --solution eShop.Web.slnf --no-build --no-progress --output detailed | Runs the eight test projects of the web solution: MSTest unit tests and xUnit functional tests. | yes |  |  |  |  | `{"tools": [{"name": "actions/setup-dotnet@v3 with global.json", "at": ".github/workflows/pr-validation.yml:25"}], "services": [{"name": "a container runtime: the functional tests start PostgreSQL, Redis and RabbitMQ with Aspire", "at": "tests/README.md:5"}]}` | The runner is chosen in global.json (test.runner). The workflow has no service container: the fixtures start the containers. | not measured |  |  |  | dotnet test | integration | `[{"root": ".", "argv": ["dotnet", "build", "eShop.Web.slnf"], "declared_in": ".github/workflows/pr-validation.yml:27"}]` |  |  |  |  |  |  |
| tests |  |  | . | dotnet, test, --solution, eShop.Web.slnf | project | dichiarato | README.md:83 | dotnet test --solution eShop.Web.slnf | Runs the tests of the services as the README writes it, building first. | yes |  |  |  |  | `{"tools": [{"name": ".NET SDK 10.0.302", "at": "global.json:3"}], "services": [{"name": "a container runtime: the functional tests start PostgreSQL, Redis and RabbitMQ with Aspire", "at": "tests/README.md:5"}]}` |  | not measured | yes | global.json:8 |  | dotnet test | integration |  |  |  |  |  |  |  |
| tests | eshop | Online store | . | npm, run, test:e2e | ci | dichiarato | .github/workflows/playwright.yml:34 | npm run test:e2e | Runs the browser journeys on the online store: login, browsing, shopping bag and checkout. |  | 5045 | playwright.config.ts:24 | web |  | `{"env": [{"name": "USERNAME1", "at": "e2e/login.setup.ts:5"}, {"name": "PASSWORD", "at": "e2e/login.setup.ts:6"}, {"name": "ESHOP_USE_HTTP_ENDPOINTS", "at": ".github/workflows/playwright.yml:36"}], "tools": [{"name": "actions/setup-dotnet@v4, 10.0.x", "at": ".github/workflows/playwright.yml:23"}, {"name": "actions/setup-node@v4, lts/*", "at": ".github/workflows/playwright.yml:26"}], "services": [{"name": "a container runtime: Playwright starts the AppHost, which starts the containers", "at": "README.md:86"}], "commands": [{"name": "dotnet run --project src/eShop.AppHost/eShop.AppHost.csproj, started by Playwright itself", "at": "playwright.config.ts:87"}]}` | PASSWORD is written in clear in the env block of the step and is not copied here. In CI the server has up to five minutes to answer on http://localhost:5045. | not measured |  |  |  | playwright | ui | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/playwright.yml:30"}, {"root": ".", "argv": ["npx", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/playwright.yml:32"}]` | `{"ESHOP_USE_HTTP_ENDPOINTS": "1", "USERNAME1": "bob"}` | WebApp |  |  |  |  |
| tests | eshop | Online store | . | playwright, test | project | dichiarato | package.json:9 | "test:e2e": "playwright test" | The script test:e2e: the three Playwright projects, with the login saved by the setup project. |  | 5045 | playwright.config.ts:24 | web |  | `{"env": [{"name": "USERNAME1", "at": "e2e/login.setup.ts:5"}, {"name": "PASSWORD", "at": "e2e/login.setup.ts:6"}], "commands": [{"name": "npm ci", "at": "README.md:89"}, {"name": "npx playwright install chromium", "at": "README.md:90"}], "services": [{"name": "a container runtime: Playwright starts the AppHost, which starts the containers", "at": "README.md:86"}]}` | Outside CI it reuses a server already listening on :5045 and gives a new one a minute to start. Without ESHOP_USE_HTTP_ENDPOINTS=1 the AppHost uses the https profile. | not measured |  | playwright.config.ts:10 |  | playwright | ui |  |  | WebApp |  |  |  |  |
| tests | eshop | Online store | . | playwright, test, --headed | project | dichiarato | package.json:10 | "test:e2e:headed": "playwright test --headed" | The script test:e2e:headed: the same journeys with the browser visible. |  | 5045 | playwright.config.ts:24 | web |  | `{"env": [{"name": "USERNAME1", "at": "e2e/login.setup.ts:5"}, {"name": "PASSWORD", "at": "e2e/login.setup.ts:6"}]}` |  | not measured |  | playwright.config.ts:10 |  | playwright | ui |  |  | WebApp |  |  |  |  |
| prepares | eshop |  | . | npm, ci | ci | dichiarato | .github/workflows/playwright.yml:30 | npm ci | Installs the three development dependencies from the lockfile. |  |  |  |  |  |  | The lockfile resolves the packages from an Azure Artifacts feed of Microsoft, not from registry.npmjs.org. | not measured |  |  | README.md:89 |  |  |  |  |  |  |  |  |  |
| prepares | eshop |  | . | npx, playwright, install, --with-deps, chromium | ci | dichiarato | .github/workflows/playwright.yml:32 | npx playwright install --with-deps chromium | Downloads Chromium for Playwright with its system libraries. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | eshop |  | . | npx, playwright, install, chromium | project | dichiarato | README.md:90 | npx playwright install chromium | Downloads Chromium for Playwright, as the README writes it. |  |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |
| builds | ClientApp |  | . | dotnet, build, src/ClientApp/ClientApp.csproj | ci | dichiarato | .github/workflows/pr-validation-maui.yml:39 | dotnet build src/ClientApp/ClientApp.csproj | Builds the mobile app for all its targets, on Windows. |  |  |  |  |  | `{"tools": [{"name": "actions/setup-dotnet@v3 with global.json, on windows-latest", "at": ".github/workflows/pr-validation-maui.yml:25"}]}` |  | not measured |  |  |  |  |  | `[{"root": ".", "argv": ["dotnet", "workload", "update"], "declared_in": ".github/workflows/pr-validation-maui.yml:28"}, {"root": ".", "argv": ["dotnet", "workload", "install", "android"], "declared_in": ".github/workflows/pr-validation-maui.yml:33"}, {"root": ".", "argv": ["dotnet", "workload", "install", "ios"], "declared_in": ".github/workflows/pr-validation-maui.yml:34"}, {"root": ".", "argv": ["dotnet", "workload", "install", "maccatalyst"], "declared_in": ".github/workflows/pr-validation-maui.yml:35"}, {"root": ".", "argv": ["dotnet", "workload", "install", "maui"], "declared_in": ".github/workflows/pr-validation-maui.yml:36"}]` |  |  |  |  |  |  |
| tests | ClientApp.UnitTests |  | . | dotnet, test, --project, tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj, --no-progress, --output, detailed | ci | dichiarato | .github/workflows/pr-validation-maui.yml:42 | dotnet test --project tests/ClientApp.UnitTests/ClientApp.UnitTests.csproj --no-progress --output detailed | Runs the unit tests of the services and view models of the mobile app. |  |  |  |  |  | `{"tools": [{"name": "actions/setup-dotnet@v3 with global.json, on windows-latest", "at": ".github/workflows/pr-validation-maui.yml:25"}]}` |  | not measured |  |  |  | dotnet test | unit | `[{"root": ".", "argv": ["dotnet", "workload", "update"], "declared_in": ".github/workflows/pr-validation-maui.yml:28"}, {"root": ".", "argv": ["dotnet", "workload", "install", "maui"], "declared_in": ".github/workflows/pr-validation-maui.yml:36"}, {"root": ".", "argv": ["dotnet", "build", "src/ClientApp/ClientApp.csproj"], "declared_in": ".github/workflows/pr-validation-maui.yml:39"}]` |  | ClientApp | mstest |  |  |  |
| prepares | ClientApp |  | . | dotnet, workload, update | ci | dichiarato | .github/workflows/pr-validation-maui.yml:28 | dotnet workload update | Updates the workloads of the SDK before the MAUI ones are installed. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | ClientApp, ClientApp.UnitTests |  |  |  |  |
| prepares | ClientApp |  | . | dotnet, workload, install, android | ci | dichiarato | .github/workflows/pr-validation-maui.yml:33 | dotnet workload install android | Installs the Android workload. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | ClientApp, ClientApp.UnitTests |  |  |  |  |
| prepares | ClientApp |  | . | dotnet, workload, install, ios | ci | dichiarato | .github/workflows/pr-validation-maui.yml:34 | dotnet workload install ios | Installs the iOS workload. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | ClientApp, ClientApp.UnitTests |  |  |  |  |
| prepares | ClientApp |  | . | dotnet, workload, install, maccatalyst | ci | dichiarato | .github/workflows/pr-validation-maui.yml:35 | dotnet workload install maccatalyst | Installs the Mac Catalyst workload. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | ClientApp, ClientApp.UnitTests |  |  |  |  |
| prepares | ClientApp |  | . | dotnet, workload, install, maui | ci | dichiarato | .github/workflows/pr-validation-maui.yml:36 | dotnet workload install maui | Installs the MAUI workload. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  | ClientApp, ClientApp.UnitTests |  |  |  |  |
| prepares | eShop.AppHost |  | . | az, login | project | dichiarato | README.md:99 | az login | Signs in to Azure, only for the chat assistant with Microsoft Foundry or for a deployment. |  |  |  |  |  |  | An optional step: it asks for an Azure account in a browser. | not measured | yes |  |  |  |  |  |  |  |  | yes |  |  |
| prepares | eShop.AppHost |  | . | aspire, secret, set, Azure:SubscriptionId, <subscription-id> | project | dichiarato | README.md:100 | aspire secret set "Azure:SubscriptionId" | Saves the Azure subscription in the user secrets of the AppHost, only for Microsoft Foundry. |  |  |  |  |  |  | An optional step; the value is a placeholder of the README. | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |
| prepares | eShop.AppHost |  | . | aspire, secret, set, Azure:Location, eastus | project | dichiarato | README.md:101 | aspire secret set "Azure:Location" "eastus" | Saves the Azure region in the user secrets of the AppHost, only for Microsoft Foundry. |  |  |  |  |  |  | An optional step. | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |
| starts | WebApp | Online store | src/WebApp | dotnet, run | convention | dichiarato | src/WebApp/WebApp.csproj:1 | Sdk="Microsoft.NET.Sdk.Web" | Starts the online store alone with its first launch profile, http. |  | 5045 | src/WebApp/Properties/launchSettings.json:8 | web |  | `{"env": [{"name": "IdentityUrl", "at": "src/WebApp/Extensions/Extensions.cs:60"}, {"name": "CallBackUrl", "at": "src/WebApp/Extensions/Extensions.cs:61"}, {"name": "ConnectionStrings__eventbus", "at": "src/WebApp/Extensions/Extensions.cs:17"}], "services": [{"name": "rabbitmq", "at": "src/WebApp/Extensions/Extensions.cs:17"}, {"name": "Identity.API", "at": "src/WebApp/Extensions/Extensions.cs:75"}, {"name": "Basket.API as basket-api", "at": "src/WebApp/Extensions/Extensions.cs:31"}, {"name": "Catalog.API as catalog-api", "at": "src/WebApp/Extensions/Extensions.cs:34"}, {"name": "Ordering.API as ordering-api", "at": "src/WebApp/Extensions/Extensions.cs:38"}]}` | Alone it does not start: IdentityUrl, CallBackUrl and the bus connection string have no default, and the names basket-api, catalog-api and ordering-api resolve only with what the AppHost injects. The declared way is the AppHost (AppHost.cs:71). | not measured |  | src/WebApp/Properties/launchSettings.json:4 |  |  |  |  |  |  |  |  |  |  |
| starts | WebhookClient | Webhook client | src/WebhookClient | dotnet, run | convention | dichiarato | src/WebhookClient/WebhookClient.csproj:1 | Sdk="Microsoft.NET.Sdk.Web" | Starts the webhook client alone with its first launch profile, http. |  | 5062 | src/WebhookClient/Properties/launchSettings.json:16 | web |  | `{"env": [{"name": "IdentityUrl", "at": "src/WebhookClient/Extensions/Extensions.cs:29"}, {"name": "CallBackUrl", "at": "src/WebhookClient/Extensions/Extensions.cs:30"}], "services": [{"name": "Identity.API", "at": "src/WebhookClient/Extensions/Extensions.cs:51"}, {"name": "Webhooks.API as webhooks-api", "at": "src/WebhookClient/Extensions/Extensions.cs:19"}]}` | Alone it does not start without IdentityUrl and CallBackUrl; the declared way is the AppHost (AppHost.cs:67). | not measured |  | src/WebhookClient/Properties/launchSettings.json:12 |  |  |  |  |  |  |  |  |  |  |
| starts | Identity.API | Login | src/Identity.API | dotnet, run | convention | dichiarato | src/Identity.API/Identity.API.csproj:1 | Sdk="Microsoft.NET.Sdk.Web" | Starts the identity service alone with its first launch profile, http; at start it migrates the database and creates the test users. |  | 5223 | src/Identity.API/Properties/launchSettings.json:6 | web |  | `{"env": [{"name": "ConnectionStrings__identitydb", "at": "src/Identity.API/Program.cs:7"}], "services": [{"name": "postgres with the database identitydb", "at": "src/Identity.API/Program.cs:7"}]}` | Without the addresses of the clients (WebAppClient and the others) the redirect addresses stay empty: the declared way is the AppHost (AppHost.cs:25). | not measured |  | src/Identity.API/Properties/launchSettings.json:3 |  |  |  |  |  |  |  |  |  |  |
| starts | Basket.API |  | src/Basket.API | dotnet, run | convention | dichiarato | src/Basket.API/Basket.API.csproj:1 | Sdk="Microsoft.NET.Sdk.Web" | Starts the basket gRPC service alone, on HTTP/2. |  | 5221 | src/Basket.API/Properties/launchSettings.json:6 |  |  | `{"env": [{"name": "ConnectionStrings__redis", "at": "src/Basket.API/Extensions/Extensions.cs:14"}, {"name": "ConnectionStrings__eventbus", "at": "src/Basket.API/Extensions/Extensions.cs:18"}, {"name": "Identity__Url", "at": "src/Basket.API/Properties/launchSettings.json:8"}], "services": [{"name": "redis", "at": "src/Basket.API/Extensions/Extensions.cs:14"}, {"name": "rabbitmq", "at": "src/Basket.API/Extensions/Extensions.cs:18"}, {"name": "Identity.API on :5223", "at": "src/Basket.API/Properties/launchSettings.json:8"}]}` | The connection strings have a local default in appsettings.json; the declared way is the AppHost (AppHost.cs:32). | not measured |  | src/Basket.API/Properties/launchSettings.json:3 |  |  |  |  |  |  |  |  |  |  |
| starts | Catalog.API |  | src/Catalog.API | dotnet, run | convention | dichiarato | src/Catalog.API/Catalog.API.csproj:1 | Sdk="Microsoft.NET.Sdk.Web" | Starts the catalog API alone; at start it migrates the database and fills it from Setup/catalog.json. |  | 5222 | src/Catalog.API/Properties/launchSettings.json:6 |  |  | `{"env": [{"name": "ConnectionStrings__catalogdb", "at": "src/Catalog.API/Extensions/Extensions.cs:15"}, {"name": "ConnectionStrings__eventbus", "at": "src/Catalog.API/Extensions/Extensions.cs:31"}], "services": [{"name": "postgres with pgvector and the database catalogdb", "at": "src/Catalog.API/Extensions/Extensions.cs:15"}, {"name": "rabbitmq", "at": "src/Catalog.API/Extensions/Extensions.cs:31"}]}` | The declared way is the AppHost (AppHost.cs:38). | not measured |  | src/Catalog.API/Properties/launchSettings.json:3 |  |  |  |  |  |  |  |  |  |  |
| starts | Ordering.API |  | src/Ordering.API | dotnet, run | convention | dichiarato | src/Ordering.API/Ordering.API.csproj:1 | Sdk="Microsoft.NET.Sdk.Web" | Starts the ordering API alone; at start it migrates the database and writes the card types. |  | 5224 | src/Ordering.API/Properties/launchSettings.json:6 |  |  | `{"env": [{"name": "ConnectionStrings__orderingdb", "at": "src/Ordering.API/Extensions/Extensions.cs:17"}, {"name": "ConnectionStrings__eventbus", "at": "src/Ordering.API/Extensions/Extensions.cs:28"}, {"name": "Identity__Url", "at": "src/eShop.ServiceDefaults/AuthenticationExtensions.cs:35"}], "services": [{"name": "postgres with the database orderingdb", "at": "src/Ordering.API/Extensions/Extensions.cs:17"}, {"name": "rabbitmq", "at": "src/Ordering.API/Extensions/Extensions.cs:28"}, {"name": "Identity.API", "at": "src/eShop.ServiceDefaults/AuthenticationExtensions.cs:38"}]}` | Identity:Url has no default in this project; the declared way is the AppHost (AppHost.cs:42). | not measured |  | src/Ordering.API/Properties/launchSettings.json:3 |  |  |  |  |  |  |  |  |  |  |
| starts | OrderProcessor |  | src/OrderProcessor | dotnet, run | convention | dichiarato | src/OrderProcessor/OrderProcessor.csproj:1 | Sdk="Microsoft.NET.Sdk.Worker" | Starts alone the process that checks the grace period of the orders. |  | 16888 | src/OrderProcessor/Properties/launchSettings.json:8 |  |  | `{"env": [{"name": "ConnectionStrings__orderingdb", "at": "src/OrderProcessor/Extensions/Extensions.cs:13"}, {"name": "ConnectionStrings__eventbus", "at": "src/OrderProcessor/Extensions/Extensions.cs:10"}], "services": [{"name": "postgres with the database orderingdb", "at": "src/OrderProcessor/Extensions/Extensions.cs:13"}, {"name": "rabbitmq", "at": "src/OrderProcessor/Extensions/Extensions.cs:10"}], "commands": [{"name": "Ordering.API started first: it runs the migrations of orderingdb", "at": "src/eShop.AppHost/AppHost.cs:51"}]}` | The declared way is the AppHost (AppHost.cs:48). | not measured |  | src/OrderProcessor/Properties/launchSettings.json:3 |  |  |  |  |  |  |  |  |  |  |
| starts | PaymentProcessor |  | src/PaymentProcessor | dotnet, run | convention | dichiarato | src/PaymentProcessor/PaymentProcessor.csproj:1 | Sdk="Microsoft.NET.Sdk.Web" | Starts alone the process that simulates the payments. |  | 5226 | src/PaymentProcessor/Properties/launchSettings.json:6 |  |  | `{"env": [{"name": "ConnectionStrings__eventbus", "at": "src/PaymentProcessor/Program.cs:5"}], "services": [{"name": "rabbitmq", "at": "src/PaymentProcessor/Program.cs:5"}]}` | The declared way is the AppHost (AppHost.cs:53). | not measured |  | src/PaymentProcessor/Properties/launchSettings.json:3 |  |  |  |  |  |  |  |  |  |  |
| starts | Webhooks.API |  | src/Webhooks.API | dotnet, run | convention | dichiarato | src/Webhooks.API/Webhooks.API.csproj:1 | Sdk="Microsoft.NET.Sdk.Web" | Starts the webhooks API alone; at start it migrates the database. |  | 5227 | src/Webhooks.API/Properties/launchSettings.json:6 |  |  | `{"env": [{"name": "ConnectionStrings__webhooksdb", "at": "src/Webhooks.API/Extensions/Extensions.cs:10"}, {"name": "ConnectionStrings__eventbus", "at": "src/Webhooks.API/Extensions/Extensions.cs:7"}, {"name": "Identity__Url", "at": "src/Webhooks.API/appsettings.json:30"}], "services": [{"name": "postgres with the database webhooksdb", "at": "src/Webhooks.API/Extensions/Extensions.cs:10"}, {"name": "rabbitmq", "at": "src/Webhooks.API/Extensions/Extensions.cs:7"}, {"name": "Identity.API", "at": "src/Webhooks.API/appsettings.json:30"}]}` | The declared way is the AppHost (AppHost.cs:56). | not measured |  | src/Webhooks.API/Properties/launchSettings.json:3 |  |  |  |  |  |  |  |  |  |  |
| debug | eShop.AppHost |  | src/eShop.AppHost |  | project | dichiarato | src/eShop.AppHost/Properties/launchSettings.json:4 | "https" | The launch profile of the AppHost, which an IDE uses to start the whole system under a debugger and open the dashboard. |  | 18848 | src/eShop.AppHost/Properties/launchSettings.json:8 |  |  |  | The README names Visual Studio with eShop.Web.slnf and the AppHost as startup project (README.md:74-76). The port is the http one of the dashboard; the https one is 19888. | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "launchSettings.json", "type": "Project", "profiles": ["https"], "launchBrowser": true}` |  |
| debug | WebApp | Online store | src/WebApp |  | project | dichiarato | src/WebApp/Properties/launchSettings.json:4 | "http" | The two launch profiles of the online store. |  | 5045 | src/WebApp/Properties/launchSettings.json:8 | web |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "launchSettings.json", "type": "Project", "profiles": ["http", "https"], "launchBrowser": true}` |  |
| debug | WebhookClient | Webhook client | src/WebhookClient |  | project | dichiarato | src/WebhookClient/Properties/launchSettings.json:12 | "http" | The launch profiles of the webhook client; the third uses IIS Express. |  | 5062 | src/WebhookClient/Properties/launchSettings.json:16 | web |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "launchSettings.json", "type": "Project", "profiles": ["http", "https", "IIS Express"], "launchBrowser": true}` |  |
| debug | Identity.API | Login | src/Identity.API |  | project | dichiarato | src/Identity.API/Properties/launchSettings.json:3 | "http" | The two launch profiles of the identity service. |  | 5223 | src/Identity.API/Properties/launchSettings.json:6 | web |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "launchSettings.json", "type": "Project", "profiles": ["http", "https"], "launchBrowser": true}` |  |
| debug | Basket.API |  | src/Basket.API |  | project | dichiarato | src/Basket.API/Properties/launchSettings.json:3 | "http" | The launch profile of the basket API, with the address of identity. |  | 5221 | src/Basket.API/Properties/launchSettings.json:6 |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "launchSettings.json", "type": "Project", "profiles": ["http"], "launchBrowser": true}` |  |
| debug | Catalog.API |  | src/Catalog.API |  | project | dichiarato | src/Catalog.API/Properties/launchSettings.json:3 | "http" | The launch profile of the catalog API. |  | 5222 | src/Catalog.API/Properties/launchSettings.json:6 |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "launchSettings.json", "type": "Project", "profiles": ["http"], "launchBrowser": true}` |  |
| debug | Ordering.API |  | src/Ordering.API |  | project | dichiarato | src/Ordering.API/Properties/launchSettings.json:3 | "http" | The launch profile of the ordering API. |  | 5224 | src/Ordering.API/Properties/launchSettings.json:6 |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "launchSettings.json", "type": "Project", "profiles": ["http"], "launchBrowser": true}` |  |
| debug | OrderProcessor |  | src/OrderProcessor |  | project | dichiarato | src/OrderProcessor/Properties/launchSettings.json:3 | "OrderProcessor" | The launch profile of the order processor. |  | 16888 | src/OrderProcessor/Properties/launchSettings.json:8 |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "launchSettings.json", "type": "Project", "profiles": ["OrderProcessor"]}` |  |
| debug | PaymentProcessor |  | src/PaymentProcessor |  | project | dichiarato | src/PaymentProcessor/Properties/launchSettings.json:3 | "PaymentProcessor" | The launch profile of the payment processor. |  | 5226 | src/PaymentProcessor/Properties/launchSettings.json:6 |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "launchSettings.json", "type": "Project", "profiles": ["PaymentProcessor"], "launchBrowser": false}` |  |
| debug | Webhooks.API |  | src/Webhooks.API |  | project | dichiarato | src/Webhooks.API/Properties/launchSettings.json:3 | "http" | The launch profile of the webhooks API. |  | 5227 | src/Webhooks.API/Properties/launchSettings.json:6 |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "launchSettings.json", "type": "Project", "profiles": ["http"], "launchBrowser": true}` |  |
| debug | ClientApp | Mobile app | src/ClientApp |  | project | dichiarato | src/ClientApp/Properties/launchSettings.json:3 | "Windows Machine" | The launch profile of the mobile app on Windows as an MSIX package, from Visual Studio. |  |  |  | windows |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "launchSettings.json", "type": "MsixPackage", "profiles": ["Windows Machine"], "nativeDebugging": false}` |  |
| debug | HybridApp | Hybrid app | src/HybridApp |  | project | dichiarato | src/HybridApp/Properties/launchSettings.json:3 | "Windows Machine" | The launch profile of the hybrid app on Windows as an MSIX package, from Visual Studio. |  |  |  | windows |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | `{"tool": "launchSettings.json", "type": "MsixPackage", "profiles": ["Windows Machine"], "nativeDebugging": false}` |  |
| tests | Application.UnitTests |  | tests/Application.UnitTests | dotnet, test | convention | dichiarato | tests/Application.UnitTests/Application.UnitTests.csproj:1 | Sdk="MSTest.Sdk" | Runs the unit tests of catalog, identity, the two processors and the webhooks. |  |  |  |  |  |  | In CI it runs inside the solution-wide command. | not measured |  | global.json:8 |  | dotnet test | unit |  |  | Catalog.API, Identity.API, OrderProcessor, PaymentProcessor, WebhookClient, Webhooks.API | mstest |  |  | tests/Application.UnitTests/WebhookTests.cs:15 |
| tests | Basket.UnitTests |  | tests/Basket.UnitTests | dotnet, test | convention | dichiarato | tests/Basket.UnitTests/Basket.UnitTests.csproj:1 | Sdk="MSTest.Sdk" | Runs the unit tests of the basket gRPC service. |  |  |  |  |  |  | In CI it runs inside the solution-wide command. | not measured |  | global.json:8 |  | dotnet test | unit |  |  | Basket.API | mstest |  |  | tests/Basket.UnitTests/BasketServiceTests.cs:19 |
| tests | Basket.FunctionalTests |  | tests/Basket.FunctionalTests | dotnet, test | convention | dichiarato | tests/Basket.FunctionalTests/Basket.FunctionalTests.csproj:1 | Sdk="Aspire.AppHost.Sdk/13.6.0" | Runs the tests of the basket repository against a real Redis. |  |  |  |  |  | `{"services": [{"name": "a container runtime: the fixture starts Redis with Aspire", "at": "tests/Basket.FunctionalTests/RedisFixture.cs:22"}]}` | In CI it runs inside the solution-wide command. | not measured |  | global.json:8 |  | dotnet test | integration |  |  | Basket.API | xunit |  |  | tests/Basket.FunctionalTests/RedisBasketRepositoryTests.cs:5 |
| tests | Catalog.FunctionalTests |  | tests/Catalog.FunctionalTests | dotnet, test | convention | dichiarato | tests/Catalog.FunctionalTests/Catalog.FunctionalTests.csproj:1 | Sdk="Aspire.AppHost.Sdk/13.6.0" | Runs the tests of the catalog API in memory against a real PostgreSQL. |  |  |  |  |  | `{"services": [{"name": "a container runtime: the fixture starts PostgreSQL (ankane/pgvector) with Aspire", "at": "tests/Catalog.FunctionalTests/CatalogApiFixture.cs:21"}]}` | In CI it runs inside the solution-wide command. | not measured |  | global.json:8 |  | dotnet test | integration |  |  | Catalog.API | xunit |  |  | tests/Catalog.FunctionalTests/CatalogApiTests.cs:29 |
| tests | Ordering.UnitTests |  | tests/Ordering.UnitTests | dotnet, test | convention | dichiarato | tests/Ordering.UnitTests/Ordering.UnitTests.csproj:1 | Sdk="MSTest.Sdk" | Runs the unit tests of the domain, the commands and the routes of the orders. |  |  |  |  |  |  | In CI it runs inside the solution-wide command. | not measured |  | global.json:8 |  | dotnet test | unit |  |  | Ordering.API, Ordering.Domain, Ordering.Infrastructure | mstest |  |  | tests/Ordering.UnitTests/Domain/OrderAggregateTest.cs:12 |
| tests | Ordering.FunctionalTests |  | tests/Ordering.FunctionalTests | dotnet, test | convention | dichiarato | tests/Ordering.FunctionalTests/Ordering.FunctionalTests.csproj:1 | Sdk="Aspire.AppHost.Sdk/13.6.0" | Runs the tests of the ordering API in memory against a real PostgreSQL, with a fake user. |  |  |  |  |  | `{"services": [{"name": "a container runtime: the fixture starts two PostgreSQL servers with Aspire", "at": "tests/Ordering.FunctionalTests/OrderingApiFixture.cs:23"}]}` | In CI it runs inside the solution-wide command. | not measured |  | global.json:8 |  | dotnet test | integration |  |  | Ordering.API, Ordering.Domain, Ordering.Infrastructure | xunit |  |  | tests/Ordering.FunctionalTests/OrderingApiTests.cs:26 |
| tests | Webhooks.FunctionalTests |  | tests/Webhooks.FunctionalTests | dotnet, test | convention | dichiarato | tests/Webhooks.FunctionalTests/Webhooks.FunctionalTests.csproj:1 | Sdk="Aspire.AppHost.Sdk/13.6.0" | Runs the tests of the webhooks API in memory against a real PostgreSQL and RabbitMQ, with a fake user. |  |  |  |  |  | `{"services": [{"name": "a container runtime: the fixture starts PostgreSQL and RabbitMQ with Aspire", "at": "tests/Webhooks.FunctionalTests/WebhooksApiFixture.cs:24"}]}` | In CI it runs inside the solution-wide command. | not measured |  | global.json:8 |  | dotnet test | integration |  |  | Webhooks.API | xunit |  |  | tests/Webhooks.FunctionalTests/WebhooksApiTests.cs:18 |
| tests | eShop.AppHost.UnitTests |  | tests/eShop.AppHost.UnitTests | dotnet, test | convention | dichiarato | tests/eShop.AppHost.UnitTests/eShop.AppHost.UnitTests.csproj:1 | Sdk="MSTest.Sdk" | Runs the unit tests of the configuration of the AppHost. |  |  |  |  |  |  | In CI it runs inside the solution-wide command. | not measured |  | global.json:8 |  | dotnet test | unit |  |  | eShop.AppHost | mstest |  |  | tests/eShop.AppHost.UnitTests/AppHostConfigurationTests.cs:18 |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | surface | before | needs | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | ClientApp | Mobile app | src/ClientApp | dotnet, build, -t:Run, -f, net10.0-android | proposal | proposto | Builds and launches the mobile app on an Android emulator or device. | The project declares no way to launch a target: for a MAUI app the documented command is the Run target of MSBuild with the chosen framework. | src/ClientApp/ClientApp.csproj:4, src/ClientApp/Platforms/Android/MainApplication.cs:14, .github/workflows/pr-validation-maui.yml:33 | android | `[{"root": ".", "argv": ["dotnet", "workload", "install", "maui"], "declared_in": ".github/workflows/pr-validation-maui.yml:36"}]` | `{"tools": [{"name": "Android SDK with an emulator or a device", "at": "src/ClientApp/ClientApp.csproj:4"}]}` | It starts on mock services: the real ones need the system started and the 10.0.2.2 addresses of the settings screen. | not measured |
| starts | ClientApp | Mobile app | src/ClientApp | dotnet, build, -t:Run, -f, net10.0-ios | proposal | proposto | Builds and launches the mobile app on the iOS simulator, on macOS only. | The project declares no way to launch a target: for a MAUI app the documented command is the Run target of MSBuild with the chosen framework. | src/ClientApp/ClientApp.csproj:4, src/ClientApp/Platforms/iOS/Program.cs:12, .github/workflows/pr-validation-maui.yml:34 | ios | `[{"root": ".", "argv": ["dotnet", "workload", "install", "maui"], "declared_in": ".github/workflows/pr-validation-maui.yml:36"}]` | `{"tools": [{"name": "macOS with Xcode and an iOS simulator", "at": "src/ClientApp/ClientApp.csproj:4"}]}` | No surface: Daodan's list has no iOS. | not measured |
| starts | ClientApp | Mobile app | src/ClientApp | dotnet, build, -t:Run, -f, net10.0-maccatalyst | proposal | proposto | Builds and launches the mobile app as a Mac Catalyst app, on macOS only. | The project declares no way to launch a target: for a MAUI app the documented command is the Run target of MSBuild with the chosen framework. | src/ClientApp/ClientApp.csproj:4, src/ClientApp/Platforms/MacCatalyst/Program.cs:12, .github/workflows/pr-validation-maui.yml:35 | desktop | `[{"root": ".", "argv": ["dotnet", "workload", "install", "maui"], "declared_in": ".github/workflows/pr-validation-maui.yml:36"}]` | `{"tools": [{"name": "macOS with Xcode", "at": "src/ClientApp/ClientApp.csproj:4"}]}` | No surface: Daodan's list has no macOS. | not measured |
| starts | ClientApp | Mobile app | src/ClientApp | dotnet, build, -t:Run, -f, net10.0-windows10.0.19041.0 | proposal | proposto | Builds and launches the mobile app on Windows. | The project declares no way to launch a target: for a MAUI app the documented command is the Run target of MSBuild with the chosen framework. | src/ClientApp/ClientApp.csproj:5, src/ClientApp/Platforms/Windows/App.xaml.cs:17, src/ClientApp/Properties/launchSettings.json:3 | windows | `[{"root": ".", "argv": ["dotnet", "workload", "install", "maui"], "declared_in": ".github/workflows/pr-validation-maui.yml:36"}]` | `{"tools": [{"name": "Windows: the target exists only when building on Windows", "at": "src/ClientApp/ClientApp.csproj:5"}]}` | The only launch the project declares for Windows is the MsixPackage profile that Visual Studio runs: whether the Run target starts the packaged app from the command line was not verified. | not measured |
| starts | HybridApp | Hybrid app | src/HybridApp | dotnet, build, -t:Run, -f, net10.0-windows10.0.19041.0 | proposal | proposto | Builds and launches the hybrid app on Windows. | The project declares no way to launch a target: for a MAUI app the documented command is the Run target of MSBuild with the chosen framework. | src/HybridApp/HybridApp.csproj:5, src/HybridApp/Platforms/Windows/App.xaml.cs:22, src/HybridApp/Properties/launchSettings.json:3 | windows |  | `{"tools": [{"name": "Windows with the MAUI workload: the target exists only when building on Windows", "at": "src/HybridApp/HybridApp.csproj:5"}], "services": [{"name": "the whole system: the pages ask mobile-bff on localhost:11632", "at": "src/HybridApp/MauiProgram.cs:9"}]}` | The only launch the project declares for Windows is the MsixPackage profile that Visual Studio runs: whether the Run target starts the packaged app from the command line was not verified. | not measured |
| starts | HybridApp | Hybrid app | src/HybridApp | dotnet, build, -t:Run, -f, net10.0-android | proposal | proposto | Builds and launches the hybrid app on an Android emulator or device. | The project declares no way to launch a target: for a MAUI app the documented command is the Run target of MSBuild with the chosen framework. | src/HybridApp/HybridApp.csproj:4, src/HybridApp/Platforms/Android/MainApplication.cs:14, src/HybridApp/MauiProgram.cs:9 | android |  | `{"tools": [{"name": "Android SDK with an emulator or a device, and the MAUI workload", "at": "src/HybridApp/HybridApp.csproj:4"}], "services": [{"name": "the whole system: the pages ask mobile-bff on 10.0.2.2:11632", "at": "src/HybridApp/MauiProgram.cs:9"}]}` | The surface is that of the native shell; the pages run in a web view inside it. No workflow builds this project. | not measured |
| starts | HybridApp | Hybrid app | src/HybridApp | dotnet, build, -t:Run, -f, net10.0-ios | proposal | proposto | Builds and launches the hybrid app on the iOS simulator, on macOS only. | The project declares no way to launch a target: for a MAUI app the documented command is the Run target of MSBuild with the chosen framework. | src/HybridApp/HybridApp.csproj:4, src/HybridApp/Platforms/iOS/Program.cs:13, src/HybridApp/MauiProgram.cs:9 | ios |  | `{"tools": [{"name": "macOS with Xcode, an iOS simulator and the MAUI workload", "at": "src/HybridApp/HybridApp.csproj:4"}], "services": [{"name": "the whole system: the pages ask mobile-bff on localhost:11632", "at": "src/HybridApp/MauiProgram.cs:9"}]}` | No surface: Daodan's list has no iOS. | not measured |
| starts | HybridApp | Hybrid app | src/HybridApp | dotnet, build, -t:Run, -f, net10.0-maccatalyst | proposal | proposto | Builds and launches the hybrid app as a Mac Catalyst app, on macOS only. | The project declares no way to launch a target: for a MAUI app the documented command is the Run target of MSBuild with the chosen framework. | src/HybridApp/HybridApp.csproj:4, src/HybridApp/Platforms/MacCatalyst/Program.cs:13, src/HybridApp/MauiProgram.cs:9 | desktop |  | `{"tools": [{"name": "macOS with Xcode and the MAUI workload", "at": "src/HybridApp/HybridApp.csproj:4"}], "services": [{"name": "the whole system: the pages ask mobile-bff on localhost:11632", "at": "src/HybridApp/MauiProgram.cs:9"}]}` | No surface: Daodan's list has no macOS. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ESHOP_USE_HTTP_ENDPOINTS | With the value 1 the AppHost starts identity, the store and the webhook client with their http profile instead of https. | no | eShop.AppHost | starts, tests | src/eShop.AppHost/AppHost.cs:113 | no | http endpoints for the browser tests |  | `[{"where": "ci", "at": ".github/workflows/playwright.yml:36", "how": "literal"}]` |
| USERNAME1 | The name of the user the Playwright setup project logs in with. | no | eshop | tests | e2e/login.setup.ts:5 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/playwright.yml:37", "how": "literal"}, {"where": "script", "at": "playwright.config.ts:2", "how": "reference"}]` |
| PASSWORD | The password of the test user for the login of the browser tests. | yes | eshop | tests | e2e/login.setup.ts:6 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/playwright.yml:38", "how": "literal"}, {"where": "script", "at": "playwright.config.ts:2", "how": "reference"}]` |
| CI | In CI Playwright forbids test.only, retries twice, does not reuse a running server and waits up to five minutes for the start. | no | eshop | tests | playwright.config.ts:15, playwright.config.ts:17, playwright.config.ts:89, playwright.config.ts:92 | no |  |  |  |
| UseFoundry | With true the AppHost creates the chat and embedding models on Microsoft Foundry and wires them to the store and the catalog. | no | eShop.AppHost | starts | src/eShop.AppHost/Extensions.cs:15 | no | chat assistant and catalog embeddings |  | `[{"where": "docs", "at": "README.md:107", "how": "literal"}]` |
| Azure__SubscriptionId | The Azure subscription for a non-interactive aspire deploy; the Azure integration of Aspire reads it, not a line of the repository. | no | eShop.AppHost | release | src/eShop.AppHost/AppHost.cs:7 | no | deployment to Azure without prompts |  | `[{"where": "docs", "at": "README.md:136", "how": "literal"}]` |
| Azure__Location | The Azure region for a non-interactive aspire deploy; the Azure integration of Aspire reads it. | no | eShop.AppHost | release | src/eShop.AppHost/AppHost.cs:7 | no | deployment to Azure without prompts |  | `[{"where": "docs", "at": "README.md:137", "how": "literal"}]` |
| Azure__ResourceGroup | The Azure resource group for a non-interactive aspire deploy; the Azure integration of Aspire reads it. | no | eShop.AppHost | release | src/eShop.AppHost/AppHost.cs:7 | no | deployment to Azure without prompts |  | `[{"where": "docs", "at": "README.md:138", "how": "literal"}]` |
| OTEL_EXPORTER_OTLP_ENDPOINT | The OTLP address every service sends traces, metrics and logs to; the AppHost sets it by itself to its dashboard. | no | Basket.API, Catalog.API, Identity.API, Ordering.API, OrderProcessor, PaymentProcessor, WebApp, WebhookClient, Webhooks.API | starts | src/eShop.ServiceDefaults/Extensions.cs:87 | no | telemetry export |  |  |
| ASPNETCORE_ENVIRONMENT | The ASP.NET Core environment: only in Development do the services offer /health, which the AppHost checks for identity and ordering. | no | eShop.AppHost, Basket.API, Catalog.API, Identity.API, Ordering.API, PaymentProcessor, WebApp, WebhookClient, Webhooks.API | starts, debug | src/eShop.ServiceDefaults/Extensions.cs:115 | no | the /health and /alive routes and the Scalar page of the APIs |  | `[{"where": "script", "at": "src/eShop.AppHost/Properties/launchSettings.json:10", "how": "literal"}, {"where": "script", "at": "src/Basket.API/Properties/launchSettings.json:9", "how": "literal"}, {"where": "script", "at": "src/Catalog.API/Properties/launchSettings.json:8", "how": "literal"}, {"where": "script", "at": "src/Identity.API/Properties/launchSettings.json:8", "how": "literal"}, {"where": "script", "at": "src/Ordering.API/Properties/launchSettings.json:8", "how": "literal"}, {"where": "script", "at": "src/PaymentProcessor/Properties/launchSettings.json:8", "how": "literal"}, {"where": "script", "at": "src/WebApp/Properties/launchSettings.json:10", "how": "literal"}, {"where": "script", "at": "src/WebhookClient/Properties/launchSettings.json:18", "how": "literal"}, {"where": "script", "at": "src/Webhooks.API/Properties/launchSettings.json:8", "how": "literal"}]` |
| Identity__Url | The address of the identity service that validates the tokens of the three APIs (key Identity:Url); only the webhooks API has a default. | no | Basket.API, Ordering.API, Webhooks.API | starts | src/eShop.ServiceDefaults/AuthenticationExtensions.cs:35, src/eShop.ServiceDefaults/OpenApiOptionsExtensions.cs:169 | yes |  | src/Webhooks.API/appsettings.json:30 | `[{"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:35", "how": "reference"}, {"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:46", "how": "reference"}, {"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:59", "how": "reference"}, {"where": "script", "at": "src/Basket.API/Properties/launchSettings.json:8", "how": "literal"}]` |
| IdentityUrl | The address of the identity service for the OpenID Connect sign-in of the two sites. | no | WebApp, WebhookClient | starts | src/WebApp/Extensions/Extensions.cs:60, src/WebhookClient/Extensions/Extensions.cs:29 | yes |  |  | `[{"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:79", "how": "reference"}, {"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:69", "how": "reference"}]` |
| CallBackUrl | The public address of the site itself, to come back to after the log-out. | no | WebApp, WebhookClient | starts | src/WebApp/Extensions/Extensions.cs:61, src/WebhookClient/Extensions/Extensions.cs:30 | yes |  |  | `[{"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:95", "how": "reference"}, {"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:96", "how": "reference"}]` |
| WebAppClient | The address of the online store, from which the identity service builds the redirect addresses of the client webapp. | no | Identity.API | starts | src/Identity.API/Configuration/Config.cs:93 | no | sign-in from the online store |  | `[{"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:103", "how": "reference"}]` |
| WebhooksWebClient | The address of the webhook client, for the redirect addresses of the client webhooksclient. | no | Identity.API | starts | src/Identity.API/Configuration/Config.cs:128 | no | log-in from the webhook client |  | `[{"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:102", "how": "reference"}]` |
| BasketApiClient | The address of the basket API, for the redirect addresses of the client basketswaggerui. | no | Identity.API | starts | src/Identity.API/Configuration/Config.cs:151 | no | sign-in from the Swagger page of the basket API |  | `[{"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:99", "how": "reference"}]` |
| OrderingApiClient | The address of the ordering API, for the redirect addresses of the client orderingswaggerui. | no | Identity.API | starts | src/Identity.API/Configuration/Config.cs:166 | no | sign-in from the Swagger page of the ordering API |  | `[{"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:100", "how": "reference"}]` |
| WebhooksApiClient | The address of the webhooks API, for the redirect addresses of the client webhooksswaggerui. | no | Identity.API | starts | src/Identity.API/Configuration/Config.cs:181 | no | sign-in from the Swagger page of the webhooks API |  | `[{"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:101", "how": "reference"}]` |
| OllamaEnabled | With true the catalog and the store use the models of Ollama; the AppHost sets it only in the branch the constant useOllama switches off. | no | Catalog.API, WebApp | starts | src/Catalog.API/Extensions/Extensions.cs:38, src/WebApp/Extensions/Extensions.cs:97 | no | local models with Ollama |  | `[{"where": "deployment", "at": "src/eShop.AppHost/Extensions.cs:79", "how": "literal"}, {"where": "deployment", "at": "src/eShop.AppHost/Extensions.cs:82", "how": "literal"}]` |
| ConnectionStrings__redis | The connection string of Redis (key ConnectionStrings:redis); the AppHost injects it with WithReference. | yes | Basket.API | starts | src/Basket.API/Extensions/Extensions.cs:14 | no |  | src/Basket.API/appsettings.json:14 | `[{"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:33", "how": "reference"}]` |
| ConnectionStrings__eventbus | The AMQP address of RabbitMQ (key ConnectionStrings:eventbus); every service but the online store has a local default in its appsettings.json. | yes | Basket.API, Catalog.API, Ordering.API, OrderProcessor, PaymentProcessor, WebApp, Webhooks.API | starts | src/EventBusRabbitMQ/RabbitMqDependencyInjectionExtensions.cs:21 | yes |  | src/Basket.API/appsettings.json:15 | `[{"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:34", "how": "reference"}, {"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:39", "how": "reference"}, {"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:43", "how": "reference"}, {"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:49", "how": "reference"}, {"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:54", "how": "reference"}, {"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:57", "how": "reference"}, {"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:77", "how": "reference"}]` |
| ConnectionStrings__catalogdb | The connection string of the catalog database; the default holds only in Development. | yes | Catalog.API | starts | src/Catalog.API/Extensions/Extensions.cs:15 | no |  | src/Catalog.API/appsettings.Development.json:3 | `[{"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:40", "how": "reference"}]` |
| ConnectionStrings__identitydb | The connection string of the identity database; the default holds only in Development. | yes | Identity.API | starts | src/Identity.API/Program.cs:7 | no |  | src/Identity.API/appsettings.Development.json:3 | `[{"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:27", "how": "reference"}]` |
| ConnectionStrings__orderingdb | The connection string of the ordering database; the default is that of the ordering API in Development, and the order processor has none under this name. | yes | Ordering.API, OrderProcessor | starts | src/Ordering.API/Extensions/Extensions.cs:17, src/OrderProcessor/Extensions/Extensions.cs:13 | yes |  | src/Ordering.API/appsettings.Development.json:3 | `[{"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:44", "how": "reference"}, {"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:50", "how": "reference"}]` |
| ConnectionStrings__webhooksdb | The connection string of the webhooks database; the default holds only in Development. | yes | Webhooks.API | starts | src/Webhooks.API/Extensions/Extensions.cs:10 | no |  | src/Webhooks.API/appsettings.Development.json:10 | `[{"where": "deployment", "at": "src/eShop.AppHost/AppHost.cs:58", "how": "reference"}]` |
| ConnectionStrings__textEmbeddingModel | The endpoint and key of the embedding model; without it the semantic search falls back to the name. | yes | Catalog.API | starts | src/Catalog.API/Extensions/Extensions.cs:43 | no | semantic search and product embeddings |  | `[{"where": "deployment", "at": "src/eShop.AppHost/Extensions.cs:58", "how": "reference"}]` |
| ConnectionStrings__chatModel | The endpoint and key of the chat model; without it the assistant does not exist. | yes | WebApp | starts | src/WebApp/Extensions/Extensions.cs:102 | no | chat assistant |  | `[{"where": "deployment", "at": "src/eShop.AppHost/Extensions.cs:59", "how": "reference"}]` |
| ConnectionStrings__embedding | The Ollama embedding endpoint, used only when OllamaEnabled is true. | no | Catalog.API | starts | src/Catalog.API/Extensions/Extensions.cs:40 | no | local catalog embeddings with Ollama |  | `[{"where": "deployment", "at": "src/eShop.AppHost/Extensions.cs:78", "how": "reference"}]` |
| ConnectionStrings__chat | The Ollama chat endpoint, used only when OllamaEnabled is true. | no | WebApp | starts | src/WebApp/Extensions/Extensions.cs:99 | no | local chat assistant with Ollama |  | `[{"where": "deployment", "at": "src/eShop.AppHost/Extensions.cs:81", "how": "reference"}]` |
| WebhookClientOptions__Token | The shared token expected in the X-eshop-whtoken header when ValidateToken is true and pre-filled in the webhook registration form. | yes | WebhookClient | starts | src/WebhookClient/Endpoints/WebhookEndpoints.cs:14, src/WebhookClient/Components/Pages/AddWebhook.razor:30 | no | webhook token verification and default registration token | src/WebhookClient/appsettings.json:10 |  |
| ValidateToken | With true the webhook receiver endpoints check the X-eshop-whtoken header against WebhookClientOptions:Token. | no | WebhookClient | starts | src/WebhookClient/Endpoints/WebhookEndpoints.cs:13 | no | webhook token validation on /check and /webhook-received |  |  |
| WebhookClientOptions__SelfUrl | Base URL used instead of NavigationManager.BaseUri when building the /check and /webhook-received URLs during webhook registration. | no | WebhookClient | starts | src/WebhookClient/Components/Pages/AddWebhook.razor:41 | no | override of the callback base URL for webhook registration |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Identity.API | Online store | form | login-submit | The store sends to the login form of the identity service (OpenID Connect, client webapp); the user bob is created at start and is the one of the browser tests. | src/Identity.API/Views/Account/Login.cshtml:48 | src/Identity.API/Quickstart/Account/AccountController.cs:95 | `{"from": "seed", "env": ["USERNAME1", "PASSWORD"], "at": "src/Identity.API/UsersSeed.cs:59", "user": "bob"}` | tests of eshop (project «e2e tests logged in»), Sign-in to the online store, Addition of a product to the shopping bag, Quantity change in the shopping bag, Order placement, Order list |
| Identity.API | Online store | form | login-submit | The same form with the second user created at start, alice, whose password is written in the seed. | src/Identity.API/Views/Account/Login.cshtml:48 | src/Identity.API/Quickstart/Account/AccountController.cs:95 | `{"from": "seed", "env": [], "at": "src/Identity.API/UsersSeed.cs:14", "user": "alice"}` | Sign-in to the online store, Order placement |
| Identity.API | Webhook client | form | login-submit | The webhook client sends to the same form (client webhooksclient); either user created at start works. | src/Identity.API/Views/Account/Login.cshtml:48 | src/Identity.API/Quickstart/Account/AccountController.cs:95 | `{"from": "seed", "env": [], "at": "src/Identity.API/UsersSeed.cs:59", "user": "bob"}` | Log-in to the webhook client, Webhook registration, Registered webhook list |
| Identity.API | Mobile app | form | SignInCommand | With the real services the Login button opens the form of the identity service in the system browser (client maui) and comes back to the app through maui://authcallback. | src/ClientApp/Views/LoginView.xaml:73 | src/Identity.API/Quickstart/Account/AccountController.cs:95 | `{"from": "seed", "env": [], "at": "src/Identity.API/UsersSeed.cs:59", "user": "bob"}` | Sign-in from the mobile app, Addition to the basket from the mobile app, Order placement from the mobile app, Order cancellation from the mobile app |
| ClientApp | Mobile app | form | SignInCommand | With the mock services, the default, the Login button lets in without credentials: the identity service is replaced by its mock. | src/ClientApp/Views/LoginView.xaml:73 | src/ClientApp/MauiProgram.cs:112 | `{"from": "none", "env": []}` | starts of ClientApp |
| Ordering.API |  | token | .RequireAuthorization() | Every route of /api/orders wants a JWT issued by the identity service for a user. | src/Ordering.API/Program.cs:22 | src/eShop.ServiceDefaults/AuthenticationExtensions.cs:33 | `{"from": "seed", "env": [], "at": "src/Identity.API/UsersSeed.cs:59", "user": "bob"}` | Order placement, Order list, Order shipment |
| Ordering.API |  | token | .RequireAuthorization() | In the functional tests a middleware puts a fake user in every request in place of the token. | src/Ordering.API/Program.cs:22 | tests/Ordering.FunctionalTests/OrderingApiFixture.cs:72 | `{"from": "fixture", "env": [], "at": "tests/Ordering.FunctionalTests/AutoAuthorizeMiddleware.cs:16"}` | tests of Ordering.FunctionalTests |
| Webhooks.API |  | token | .RequireAuthorization() | Every route of /api/webhooks wants a JWT issued by the identity service for a user. | src/Webhooks.API/Program.cs:21 | src/eShop.ServiceDefaults/AuthenticationExtensions.cs:33 | `{"from": "seed", "env": [], "at": "src/Identity.API/UsersSeed.cs:59", "user": "bob"}` | Webhook registration, Registered webhook list |
| Webhooks.API |  | token | .RequireAuthorization() | In the functional tests a middleware puts a fake user in every request in place of the token. | src/Webhooks.API/Program.cs:21 | tests/Webhooks.FunctionalTests/WebhooksApiFixture.cs:75 | `{"from": "fixture", "env": [], "at": "tests/Webhooks.FunctionalTests/TestAuthenticationMiddleware.cs:10"}` | tests of Webhooks.FunctionalTests |
| Basket.API |  | token | ThrowNotAuthenticated() | UpdateBasket and DeleteBasket want a JWT with the id of the user; GetBasket without a user returns an empty basket. | src/Basket.API/Grpc/BasketService.cs:41 | src/Basket.API/Extensions/Extensions.cs:12 | `{"from": "seed", "env": [], "at": "src/Identity.API/UsersSeed.cs:59", "user": "bob"}` | Addition of a product to the shopping bag, Quantity change in the shopping bag, Addition to the basket from the mobile app |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The OpenID Connect routes of the identity service (/connect/authorize, /connect/token, /connect/endsession, /.well-known) are not written in the repository. | Duende IdentityServer adds them with UseIdentityServer: the node «OpenID Connect endpoints» has no «routes», and the arrows that reach it cite the line of the client that names the authority. |
| The redirect from «OpenID Connect endpoints» to the login page has no line that declares it. | /Account/Login is the default address of IdentityServer; the arrow cites the declaration of the action that receives it. |
| The producer and the consumer of an event are tied only by the name of the type: each service declares its own record. | RabbitMQEventBus routes on @event.GetType().Name (src/EventBusRabbitMQ/RabbitMQEventBus.cs:33); the arrows to and from the bus cite the creation of the event and the AddSubscription line. |
| In the Ordering API an integration event is created in one handler and published elsewhere, after the transaction is committed. | The handlers call AddAndSaveEventAsync; the only line that publishes is OrderingIntegrationEventService.cs:24, the same for every event: the arrows cite the line that creates the event. |
| The address the Webhooks API sends the check and the message to is not in the code of the API. | It comes from the subscription request and from the stored row (DestUrl); the webhook client builds it from its own address (AddWebhook.razor:44-45). The arrows to «Webhook receiver» hold for the subscriptions made by that client. |
| The mobile app starts on mock services: the flows «from the mobile app» hold only after the settings turn them off. | UseMocksDefault = true in src/ClientApp/Services/Settings/SettingsService.cs:25; the real addresses are defaults of the settings view model. |
| The port 11632 of the Mobile BFF is written only in the two clients. | The AppHost declares AddYarp("mobile-bff") without a port; ClientApp/ViewModels/SettingsViewModel.cs:58 and HybridApp/MauiProgram.cs:9 take it for known. |
| The mobile app declares l/api/v1/locations, which no service of the repository offers. | src/ClientApp/Services/Location/LocationService.cs:9 declares the path and the call is commented out: no node and no arrow. |
| «Azure OpenAI» and «Ollama» depend on the configuration: without UseFoundry no model is wired, and Ollama is behind a false constant. | src/eShop.AppHost/AppHost.cs:82-92; the chat assistant and the embeddings do not exist in a default start. |
| The OpenTelemetry export to the OTLP endpoint (the Aspire dashboard) is not in the map. | The endpoint comes from the variable OTEL_EXPORTER_OTLP_ENDPOINT, which the AppHost sets at run time: no line of the repository names the receiver. |
| src/Identity.API/tempkey.jwk was not opened. | It is a tracked development signing key: a file of secrets. |
| build/acr-build and build/multiarch-manifests have no node. | They are PowerShell scripts inherited from eShopOnContainers: they name Dockerfiles and services this repository does not have (src/Services/..., webspa, webmvc). |
| .github/skills, .github/workflows, .github/dependabot.yml, ci.yml, .config, .devcenter, img, es-metadata.yml and the documentation files at the root have no node of their own. | Documentation for agents and people, the CI workflows and the dependency updates (the evidence of «Github Actions» and «Azure Pipelines», which own no file), configuration of development machines and of internal compliance, pictures of the README. |
| eShop.slnx, eShop.Web.slnf, Directory.Build.props, Directory.Build.targets, Directory.Packages.props, global.json and nuget.config have no node. | Files of the .NET toolchain: solutions, build properties and the central package versions. |
| The folder src/Identity.API/wwwroot/lib is not in the repository. | jQuery and Bootstrap are restored at build from libman.json: the pages of the identity service use them, and they are not code of the project. |
| No flow for the registration of a user, the password recovery and the profile. | The identity service has the view models (Models/AccountViewModels, Models/ManageViewModels) and no controller or view that uses them. |
| No flow for the order draft and for the card types. | POST /api/orders/draft and GET /api/orders/cardtypes have no caller in the repository; they stay in the «routes» of their nodes. |
| The device of the identity pages opened from the mobile app is given as «Browser». | The app opens the login with WebAuthenticator in the system browser of the device (src/ClientApp/Views/MauiAuthenticationBrowser.cs:13): it is not a node of its own. |

### Of the graph

| what | class |
| --- | --- |
| the host of a service-to-service call is a resource name (http://basket-api, https+http://catalog-api, https+http://ordering-api, http://webhooks-api) that Microsoft.Extensions.ServiceDiscovery resolves from what the AppHost injects with WithReference: the join of a call to a route holds by method and path plus the resource name written in AppHost.cs | address_from_service_discovery |
| Catalog.API declares the same method and path twice for two versions (GET /api/catalog/items at CatalogApi.cs:22 and :27, PUT /items and PUT /items/{id}): the handler is chosen by the api-version query value, which WebApp adds with AddApiVersion(2.0) and the mobile clients write in the address; a join by method and path alone picks the wrong handler | api_version |
| callers and routes differ in case: /api/Orders/ in WebApp against api/orders, catalogBrands and catalogTypes against /catalogbrands and /catalogtypes; ASP.NET Core routing ignores case | path_case |
| a path ends with a value against a constrained placeholder: items/{id} joins /items/{id:int}, {orderId} joins {orderId:int} | path_parameter |
| the path of a minimal API route is split between MapGroup (api/catalog, api/orders, /api/webhooks) and the Map call: no line holds the whole path, so every such route has a literal | group_prefix |
| Identity.API has no route template in its controllers: MapDefaultControllerRoute gives /{controller}/{action}, so each route is the controller and action names, and its literal is the action's signature | conventional_route |
| the OpenID Connect endpoints of Identity.API (/connect/authorize, /connect/token, /connect/userinfo, /connect/endsession, /.well-known/openid-configuration) and the signin-oidc and signout-callback-oidc callbacks of WebApp and WebhookClient come from Duende IdentityServer and from the OpenID Connect handler: no line of the repository declares them and they are not in entry_points | library_routes |
| ClientApp and HybridApp reach Catalog.API and Ordering.API through the YARP resource mobile-bff, whose routes are declared in C# in the AppHost (entry_points.proxy_route): a call joins a route only through the catch-all /api/catalog/{*any} or /api/orders/{*any}; the eleven /catalog-api/... routes have no caller in the repository | proxy_route |
| the port 11632 of mobile-bff is written only in the two clients (SettingsViewModel.cs:58, HybridApp/MauiProgram.cs:9): AddYarp("mobile-bff") declares none | port_not_declared |
| Webhooks.API calls OPTIONS {GrantUrl} and POST {DestUrl}: addresses that come from the subscription request and from the stored row; they join /check and /webhook-received of WebhookClient only because AddWebhook.razor builds them from its own address | callback_address_from_data |
| integration events have no shared contract: each service declares its own record with the same name and RabbitMQEventBus routes on @event.GetType().Name, so publisher and subscriber are joined by that string alone (module_edges of kind event, entry_points.subscription) | event_by_type_name |
| in Ordering.API the event is created in a domain event handler and saved with AddAndSaveEventAsync; the only PublishAsync is OrderingIntegrationEventService.cs:24, after the transaction, for whatever the outbox holds: the publisher of an event is the line that creates it | indirect_publish |
| the gRPC clients are generated at build from basket.proto (WebApp includes the file of Basket.API; ClientApp has a copy with another csharp_namespace and its generated Basket.cs and BasketGrpc.cs checked in): a call joins a handler by service and method name | generated_client |
| src/Shared has no project: ActivityExtensions.cs and MigrateDbContextExtensions.cs are compiled into Catalog.API, Identity.API, Ordering.API, Webhooks.API and EventBusRabbitMQ with Compile Include; the migration at start belongs to each of them | linked_sources |
| eShop.AppHost has no project reference: it starts each service with AddDotnetProject(name, "../Folder"), so its edges to the services are of kind launches and exist only in AppHost.cs | launch_by_path |
| OrderProcessor reads ordering.orders with its own SQL and no reference to Ordering.Infrastructure, comparing the status with the text Submitted | shared_table |
| ClientApp starts with mock services (UseMocksDefault = true): its calls to the real services run only after the settings screen turns the mocks off | mock_by_default |
| POST /api/orders/draft, PUT /api/orders/ship, GET /api/orders/cardtypes, the write routes of Catalog.API, DELETE and GET by id of /api/webhooks have no caller in the repository; ClientApp also declares l/api/v1/locations, which no service offers and whose call is commented out | dead_route |
| the pages of WebApp and WebhookClient are Blazor server components: a click runs C# on the server (a form post of a static page, or an event over the SignalR circuit), so no browser code calls the APIs and every caller of a route is server-side | interactive_server |
| src/Identity.API/tempkey.jwk, a tracked development signing key, was not opened; the client secrets, seeded passwords, development database connection strings and webhook token written in Config.cs, UsersSeed.cs, Login.cshtml, the two Extensions.cs, SettingsService.cs, appsettings.Development.json files and WebhookClient/appsettings.json are not copied | secret_file |
| src/Ordering.API/Application/IntegrationEvents/Events has a file whose name ends with a space before .cs (the OrderPaymentFailedIntegrationEvent record): it compiles, and it cannot be cited as a place | space_in_path |
| Identity.API restores jQuery and Bootstrap into wwwroot/lib at build with libman.json; Catalog.API writes Catalog.API.json and Catalog.API_v2.json at build: the first folder is not in the repository and the two documents are generated | restored_at_build |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| WebApp | The online store has only the browser tests of the module eshop. | No test project references WebApp. | no_unit_tests |
| WebAppComponents | No tests. | No test project references it; its components are seen only in the Playwright journeys of the store. | no_tests |
| HybridApp | No tests. | No test project references it and no workflow builds it. | no_tests |
| EventBus | No tests. | No test project references it directly. | no_tests |
| EventBusRabbitMQ | No tests. | No test project references it directly. | no_tests |
| IntegrationEventLogEF | No tests. | No test project references it directly. | no_tests |
| eShop.ServiceDefaults | No tests. | No test project references it directly. | no_tests |
| eShop.AppHost | The port 11632 of mobile-bff is not declared by the AppHost. | AddYarp("mobile-bff") gives no port; only the two clients write it, taking it for known. | port_not_declared |
| ClientApp | No debug configuration for Android, iOS and Mac Catalyst. | launchSettings.json has only the Windows Machine profile; .NET has no command-line attach option to propose. | no_debug |
| HybridApp | No debug configuration for Android, iOS and Mac Catalyst. | launchSettings.json has only the Windows Machine profile. | no_debug |
| WebhookClient | No interface test of the webhook client. | The Playwright journeys open only the online store and the login. | no_ui_tests |
| ClientApp | No interface test of the mobile app. | ClientApp.UnitTests tests services and view models with mocks, without a device. | no_ui_tests |
| HybridApp | No interface test of the hybrid app. | No test concerns it. | no_ui_tests |
| eshop | playwright.config.ts loads ./.env with dotenv, a file that is not tracked. | The file is not in the checkout and was not looked for: USERNAME1 and PASSWORD can be put there locally, and their names come from e2e/login.setup.ts. | outside_repository |
|  | ci.yml extends the template v1/1ES.Unofficial.PipelineTemplate.yml of the repository 1ESPipelineTemplates. | The steps the template adds around the build (compliance checks) are not in the checkout. | outside_repository |
| Identity.API | The password of the two seeded users, at src/Identity.API/UsersSeed.cs:33 and :78, and printed in the login page hint at src/Identity.API/Views/Account/Login.cshtml:46. | It is a literal of the seed and of the login view; the logins cite the line that names the user. | secret_in_source |
| Identity.API | The development database password in the connection string at src/Identity.API/appsettings.Development.json:3. | It is written in clear in the committed development settings file. | secret_in_source |
| Identity.API | The secrets of the OpenID Connect clients maui, webapp and webhooksclient, at src/Identity.API/Configuration/Config.cs:50, :80 and :116. | They are literals of the client list. | secret_in_source |
| Identity.API | src/Identity.API/tempkey.jwk, a tracked development signing key. | It is a file of secrets: it was not opened. | secret_in_source |
| Catalog.API | The development database password in the connection string at src/Catalog.API/appsettings.Development.json:3. | It is written in clear in the committed development settings file. | secret_in_source |
| Ordering.API | The development database password in the connection string at src/Ordering.API/appsettings.Development.json:3. | It is written in clear in the committed development settings file. | secret_in_source |
| OrderProcessor | The development database password in the connection string at src/OrderProcessor/appsettings.Development.json:10. | It is written in clear in the committed development settings file. | secret_in_source |
| Webhooks.API | The development database password in the connection string at src/Webhooks.API/appsettings.Development.json:10. | It is written in clear in the committed development settings file. | secret_in_source |
| WebApp | The client secret of webapp, at src/WebApp/Extensions/Extensions.cs:78. | It is a literal of the OpenID Connect options. | secret_in_source |
| WebhookClient | The client secret of webhooksclient, at src/WebhookClient/Extensions/Extensions.cs:54, and the default webhook token at src/WebhookClient/appsettings.json:10. | They are literals of the OpenID Connect options and of appsettings.json. | secret_in_source |
| ClientApp | The default client secret of the mobile app, at src/ClientApp/Services/Settings/SettingsService.cs:15. | It is a constant used when the preferences hold none. | secret_in_source |
| eshop | The value of PASSWORD in the workflow, at .github/workflows/playwright.yml:38. | It is written in clear in the env block of the step instead of coming from a secret of the CI. | secret_in_source |
| eShop.AppHost | The chat assistant, the semantic search and the deployment ask for an Azure subscription. | UseFoundry creates resources on Microsoft Foundry and aspire deploy on Azure Container Apps; the default start and the tests need none. | external_account_required |
| eshop | playwright show-report (the script test:e2e:report of package.json) and markdownlint --ignore '.dotnet/' '**/*.md' (the workflow Markdownlint, after npm i -g markdownlint-cli). | The first opens the HTML report of the last run, the second is a style check of the Markdown files. | other_kind |
| eShop.AppHost | aspire deploy, aspire deploy --list-steps, aspire deploy --non-interactive, aspire publish and aspire destroy, and aspire ps and aspire stop, all written in the README. | They deploy, publish and remove the system on Azure, or show the state and stop it. | other_kind |
| Catalog.API | dotnet ef migrations add --context CatalogContext [migration-name], in a comment of CatalogContext.cs. | It creates a new migration during development: it prepares no start, since the existing migrations apply themselves at start. | other_kind |
| Ordering.Infrastructure | dotnet ef migrations add --startup-project Ordering.API --context OrderingContext [migration-name], in a comment of OrderingContext.cs. | It creates a new migration during development: it prepares no start, since the existing migrations apply themselves at start. | other_kind |
| Identity.API | dotnet ef migrations add [migration-name], in a comment of ApplicationDbContext.cs. | It creates a new migration during development: it prepares no start, since the existing migrations apply themselves at start. | other_kind |
| Webhooks.API | dotnet ef migrations add [migration-name], in a comment of WebhooksContext.cs. | It creates a new migration during development. | other_kind |
|  | What build/acr-build/queue-all.ps1 and build/multiarch-manifests/create-manifests.ps1 build. | They name Dockerfiles and images of eShopOnContainers that this repository does not have: they have no entry. | not_established |
| eShop.AppHost | Whether the start of the whole system and the functional tests work inside a container. | The AppHost and the fixtures start PostgreSQL, Redis and RabbitMQ as containers through Aspire: inside a container that needs nested Docker or a shared socket. | not_established |
