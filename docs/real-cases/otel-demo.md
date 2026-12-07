# OpenTelemetry Demo (`otel-demo`)

Written by `python tests/references/case_pages.py` from the references in `examples/otel-demo/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/open-telemetry/opentelemetry-demo |
| commit | b825c7c257268081dcfeff52d0f053fce1ef2561 |
| licence | Apache-2.0 |
| why | widest real polyglot system: 27 units in C#, Java, Kotlin, Go, C++, Ruby, Elixir, TypeScript, JavaScript, PHP, Rust and Python joined by one shared demo.proto, a Kafka topic, HTTP routes and Compose addresses |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 85 |
| flows | 36 |
| flow steps | 195 |
| modules | 27 |
| entry points | 174 |
| routes joined to callers | 67 |
| external calls | 33 |
| stores | 15 |
| declared commands | 140 |
| proposed commands | 10 |
| environment variables | 191 |
| of which secret | 11 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OpenTelemetry Demo | altro |  |  |  | The demo astronomy shop: a polyglot system of microservices with its observability stack, started as a whole by Docker Compose. | . | `[{"at": "README.md:2", "has": "OpenTelemetry Demo"}, {"at": "Makefile:314", "has": "up --force-recreate"}]` |  |  |  |  |  |  |
| Shopper | attore | external |  |  | Who visits the shop, fills the cart and orders, from the site, from the app or by talking to the agent. |  | `[{"at": "src/frontend/pages/index.tsx:34", "has": "Hot Products"}]` | src/frontend/pages/index.tsx |  |  |  |  |  |
| Operator | attore | external |  |  | Who runs the demo: changes the feature flags, looks at traces, metrics and logs, reads the telemetry documentation. |  | `[{"at": "Makefile:321", "has": "to change feature flags"}]` | Makefile:321 |  |  |  |  |  |
| Maintainer | attore | external |  |  | Who develops and releases the project: publishes a release, regenerates the protobuf code, runs the tests. |  | `[{"at": ".github/workflows/release.yml:7", "has": "types: [published]"}]` | .github/workflows/release.yml:7 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser in which the shop, the Flagd UI, the chatbot, Grafana and the documentation run. |  | `[{"at": "src/frontend/package.json:7", "has": "next build"}]` | src/frontend/next.config.js, src/frontend/package.json:7 |  |  |  |  |  |
| Android phone | dispositivo | external |  |  | The Android phone or emulator on which the mobile app runs. |  | `[{"at": "src/react-native-app/app.json:14", "has": "android"}]` | src/react-native-app/app.json:14 |  |  |  |  |  |
| iPhone | dispositivo | external |  |  | The iOS device or simulator on which the mobile app runs. |  | `[{"at": "src/react-native-app/app.json:12", "has": "bundleIdentifier"}]` | src/react-native-app/app.json:10 |  |  |  |  |  |
| OpenAI | servizio o API | external |  |  | The language model the agent asks for its answers, through ChatOpenAI. |  | `[{"at": "src/agent/src/agents/llm.py:22", "has": "class ChatLLM(ChatOpenAI)"}, {"at": "src/agent/src/agents/llm.py:32", "has": "LLM_BASE_URL"}]` | src/agent/src/agents/llm.py:32 | openai | provider | language model of the agent | OpenAI-compatible API calls to LLM_BASE_URL, replayed from recordings when USE_VCR is on |  |
| GitHub Actions | servizio o API | external |  |  | Runs the checks, builds the images, runs the telemetry tests and the build of the mobile app. |  | `[{"at": ".github/workflows/component-build-images.yml:7", "has": "workflow_call"}]` | .github/workflows/checks.yml, .github/workflows/component-build-images.yml | github.actions | provider | continuous integration and release | workflows started by repository events and by a schedule |  |
| GitHub Container Registry | servizio o API | external |  |  | The registry ghcr.io/open-telemetry/demo from which Compose takes the images. |  | `[{"at": ".github/workflows/component-build-images.yml:269", "has": "registry: ghcr.io"}]` | .github/workflows/component-build-images.yml:269 |  | provider | registry of the demo's images | image push from the build workflow |  |
| Docker Hub | servizio o API | external |  |  | The Docker Hub registry to which the workflow publishes the same images. |  | `[{"at": ".github/workflows/component-build-images.yml:273", "has": "Log in to Docker Hub"}]` | .github/workflows/component-build-images.yml:273 | docker-hub | provider | second registry of the images | image push from the build workflow |  |
| Google Fonts | servizio o API | external |  |  | The service from which the shop's page loads the Open Sans font. |  | `[{"at": "src/frontend/pages/_document.tsx:50", "has": "fonts.googleapis.com"}]` | src/frontend/pages/_document.tsx:53 |  | provider | fonts of the shop | stylesheet loaded by the browser |  |
| Frontend | applicazione |  | OpenTelemetry Demo | Browser | The web shop in Next.js: the pages the shopper opens and the /api routes that talk to the services. | src/frontend | `[{"at": "src/frontend/package.json:7", "has": "next build"}, {"at": "compose.yaml:260", "has": "FRONTEND_DOCKERFILE"}]` |  |  |  |  |  |  |
| Home | schermata |  | Frontend | Browser | The first page, with the list of hot products. | src/frontend/pages/index.tsx, src/frontend/components/ProductList, src/frontend/components/ProductCard, src/frontend/components/Banner | `[{"at": "src/frontend/pages/index.tsx:25", "has": "Otel Demo - Home"}]` |  |  |  |  |  |  |
| Product detail | schermata |  | Frontend | Browser | The page of one product with the quantity, the Add To Cart button, the recommendations and an ad. | src/frontend/pages/product/[productId]/index.tsx, src/frontend/components/Recommendations, src/frontend/components/Ad, src/frontend/providers/Ad.provider.tsx | `[{"at": "src/frontend/pages/product/[productId]/index.tsx:68", "has": "Otel Demo - Product"}]` |  |  |  |  |  |  |
| Cart and checkout | schermata |  | Frontend | Browser | The Shopping Cart page: the items, the shipping cost and the order form. | src/frontend/pages/cart/index.tsx, src/frontend/components/Cart, src/frontend/components/CartItems, src/frontend/components/CheckoutForm, src/frontend/providers/Cart.provider.tsx | `[{"at": "src/frontend/pages/cart/index.tsx:25", "has": "Otel Demo - Cart"}, {"at": "src/frontend/components/Cart/CartDetail.tsx:69", "has": "Shopping Cart"}]` |  |  |  |  |  |  |
| Order confirmation | schermata |  | Frontend | Browser | The page that shows the order just placed, read from the page's query. | src/frontend/pages/cart/checkout/[orderId]/index.tsx, src/frontend/components/CheckoutItem | `[{"at": "src/frontend/pages/cart/checkout/[orderId]/index.tsx:48", "has": "Otel Demo - Checkout"}]` |  |  |  |  |  |  |
| Error pages | schermata |  | Frontend | Browser | The 404 and 500 pages with the way back to the home. | src/frontend/pages/404.tsx, src/frontend/pages/500.tsx | `[{"at": "src/frontend/pages/404.tsx:15", "has": "Page Not Found"}]` |  |  |  |  |  |  |
| Shop header | schermata |  | Frontend | Browser | The frame of every page: currency selector, cart icon and dropdown, footer with the session id. | src/frontend/components/Header, src/frontend/components/CurrencySwitcher, src/frontend/components/CartIcon, src/frontend/components/CartDropdown, src/frontend/components/Footer, src/frontend/components/Layout, src/frontend/providers/Currency.provider.tsx | `[{"at": "src/frontend/components/CurrencySwitcher/CurrencySwitcher.tsx:21", "has": "setSelectedCurrency"}, {"at": "src/frontend/components/Footer/Footer.tsx:26", "has": "session-id"}]` |  |  |  |  |  |  |
| Shop API | servizio o API |  | Frontend |  | The /api routes of Next.js: they take the requests of the pages, the app, the load generator and the agent's tools and pass them to the services over gRPC or HTTP. | src/frontend/pages/api, src/frontend/gateways/rpc, src/frontend/gateways/http, src/frontend/services | `[{"at": "src/frontend/gateways/Api.gateway.ts:13", "has": "const basePath = '/api'"}]` |  |  |  |  |  | GET /api/cart, POST /api/cart, DELETE /api/cart, POST /api/checkout, GET /api/currency, GET /api/data, GET /api/products, GET /api/products/[productId], GET /api/recommendations, GET /api/shipping |
| Cart API | servizio o API |  | Shop API |  | Reads, fills and empties the cart of a session. | src/frontend/pages/api/cart.ts, src/frontend/gateways/rpc/Cart.gateway.ts | `[{"at": "src/frontend/pages/api/cart.ts:17", "has": "CartGateway.getCart"}]` |  |  |  |  |  | GET /api/cart, POST /api/cart, DELETE /api/cart |
| Checkout API | servizio o API |  | Shop API |  | Sends the order to the checkout service and tells a declined payment from the other errors. | src/frontend/pages/api/checkout.ts, src/frontend/gateways/rpc/Checkout.gateway.ts | `[{"at": "src/frontend/pages/api/checkout.ts:28", "has": "CheckoutGateway.placeOrder"}]` |  |  |  |  |  | POST /api/checkout |
| Products API | servizio o API |  | Shop API |  | List and detail of the products, with the price converted to the chosen currency. | src/frontend/pages/api/products, src/frontend/gateways/rpc/ProductCatalog.gateway.ts, src/frontend/services/ProductCatalog.service.ts | `[{"at": "src/frontend/pages/api/products/index.ts:15", "has": "ProductCatalogService.listProducts"}]` |  |  |  |  |  | GET /api/products, GET /api/products/[productId] |
| Currency API | servizio o API |  | Shop API |  | The list of the supported currencies. | src/frontend/pages/api/currency.ts, src/frontend/gateways/rpc/Currency.gateway.ts | `[{"at": "src/frontend/pages/api/currency.ts:14", "has": "getSupportedCurrencies"}]` |  |  |  |  |  | GET /api/currency |
| Shipping API | servizio o API |  | Shop API |  | The shipping cost of the items to an address, converted to the chosen currency. | src/frontend/pages/api/shipping.ts, src/frontend/gateways/http/Shipping.gateway.ts | `[{"at": "src/frontend/pages/api/shipping.ts:16", "has": "ShippingGateway.getShippingCost"}]` |  |  |  |  |  | GET /api/shipping |
| Recommendations API | servizio o API |  | Shop API |  | Up to four products recommended for those already seen. | src/frontend/pages/api/recommendations.ts, src/frontend/gateways/rpc/Recommendations.gateway.ts | `[{"at": "src/frontend/pages/api/recommendations.ts:16", "has": "RecommendationsGateway.listRecommendations"}]` |  |  |  |  |  | GET /api/recommendations |
| Ads API | servizio o API |  | Shop API |  | The ads for the categories of the products shown. | src/frontend/pages/api/data.ts, src/frontend/gateways/rpc/Ad.gateway.ts | `[{"at": "src/frontend/pages/api/data.ts:15", "has": "AdGateway.listAds"}]` |  |  |  |  |  | GET /api/data |
| Browser session | entità |  | Frontend | Browser | The anonymous user id and the chosen currency, in the localStorage key session. | src/frontend/gateways/Session.gateway.ts, store:localStorage/session | `[{"at": "src/frontend/gateways/Session.gateway.ts:11", "has": "const sessionKey = 'session'"}, {"at": "src/frontend/gateways/Session.gateway.ts:32", "has": "localStorage.setItem"}]` |  |  |  |  |  |  |
| Mobile app | applicazione |  | OpenTelemetry Demo | Android phone, iPhone | The Expo and React Native app Astronomy Shop App: products, cart with the order, and settings, through the frontend proxy. | src/react-native-app | `[{"at": "src/react-native-app/app.json:3", "has": "Astronomy Shop App"}]` |  |  |  |  |  |  |
| Products (app) | schermata |  | Mobile app | Android phone, iPhone | The Products tab: the list of products with the add-to-cart button. | src/react-native-app/app/(tabs)/index.tsx, src/react-native-app/components/ProductList, src/react-native-app/components/ProductCard | `[{"at": "src/react-native-app/app/(tabs)/_layout.tsx:23", "has": "Products"}]` |  |  |  |  |  |  |
| Cart (app) | schermata |  | Mobile app | Android phone, iPhone | The Cart tab: the items, the emptying and the order form. | src/react-native-app/app/(tabs)/cart.tsx, src/react-native-app/components/CheckoutForm, src/react-native-app/components/EmptyCart, src/react-native-app/providers/Cart.provider.tsx | `[{"at": "src/react-native-app/app/(tabs)/_layout.tsx:36", "has": "Cart"}]` |  |  |  |  |  |  |
| Settings (app) | schermata |  | Mobile app | Android phone, iPhone | The Settings tab: the URL of the frontend proxy the app connects to. | src/react-native-app/app/(tabs)/settings.tsx, src/react-native-app/components/Setting.tsx | `[{"at": "src/react-native-app/app/(tabs)/settings.tsx:28", "has": "Frontend Proxy URL"}]` |  |  |  |  |  |  |
| Frontend proxy URL | entità |  | Mobile app | Android phone, iPhone | The proxy URL saved on the device; without it the app uses localhost and the port of EXPO_PUBLIC_FRONTEND_PROXY_PORT. | src/react-native-app/utils/Settings.ts, store:AsyncStorage/frontend_proxy_url | `[{"at": "src/react-native-app/utils/Settings.ts:6", "has": "frontend_proxy_url"}]` |  |  |  |  |  |  |
| App session | entità |  | Mobile app | Android phone, iPhone | The anonymous user id of the app, saved in AsyncStorage. | src/react-native-app/gateways/Session.gateway.ts, store:AsyncStorage/session | `[{"at": "src/react-native-app/gateways/Session.gateway.ts:23", "has": "AsyncStorage.getItem(sessionKey)"}]` |  |  |  |  |  |  |
| Frontend proxy | gateway |  | OpenTelemetry Demo |  | Envoy on port 8080: the one way in for the browser and the app, routing by prefix to the shop, the images, flagd, the Flagd UI, the load generator, Jaeger, Grafana, OpAMP, the documentation, the chatbot and the collector. | src/frontend-proxy | `[{"at": "src/frontend-proxy/envoy.tmpl.yaml:96", "has": "cluster: frontend"}, {"at": "src/frontend-proxy/Dockerfile:17", "has": "ENVOY_PORT=8080"}]` |  |  |  |  |  |  |
| Image provider | servizio o API |  | OpenTelemetry Demo |  | nginx serving the static images of the products and of the banner. | src/image-provider | `[{"at": "src/image-provider/nginx.conf.template:31", "has": "root /static"}]` |  |  |  |  |  |  |
| Ad service | servizio o API |  | OpenTelemetry Demo |  | The ad service in Java: ads by category or at random, from a table in memory. | src/ad | `[{"at": "src/ad/src/main/java/oteldemo/AdService.java:179", "has": "public void getAds"}, {"at": "pb/demo.proto:243", "has": "service AdService"}]` |  |  |  |  |  | POST /oteldemo.AdService/GetAds, GET /metrics |
| Cart service | servizio o API |  | OpenTelemetry Demo |  | The cart service in C#: adds to, reads and empties a user's cart on Valkey. | src/cart | `[{"at": "src/cart/src/Program.cs:122", "has": "MapGrpcService<CartService>"}]` |  |  |  |  |  | POST /oteldemo.CartService/AddItem, POST /oteldemo.CartService/GetCart, POST /oteldemo.CartService/EmptyCart |
| Checkout service | servizio o API |  | OpenTelemetry Demo |  | The checkout service in Go: orchestrates the order across cart, catalog, currency, shipping, payment and e-mail, then publishes it to Kafka. | src/checkout | `[{"at": "src/checkout/main.go:269", "has": "RegisterCheckoutServiceServer"}, {"at": "src/checkout/main.go:306", "has": "PlaceOrder"}]` |  |  |  |  |  | POST /oteldemo.CheckoutService/PlaceOrder |
| Currency service | servizio o API |  | OpenTelemetry Demo |  | The currency service in C++: the list of currencies and the conversion of amounts with a table of rates in memory. | src/currency | `[{"at": "src/currency/src/server.cpp:141", "has": "class CurrencyService"}]` |  |  |  |  |  | POST /oteldemo.CurrencyService/GetSupportedCurrencies, POST /oteldemo.CurrencyService/Convert |
| Email service | servizio o API |  | OpenTelemetry Demo |  | The email service in Ruby and Sinatra: composes the order confirmation and hands it to Pony's test transport, with no SMTP server. | src/email | `[{"at": "src/email/email_server.rb:43", "has": "/send_order_confirmation"}, {"at": "src/email/email_server.rb:78", "has": ":test"}]` |  |  |  |  |  | POST /send_order_confirmation |
| Payment service | servizio o API |  | OpenTelemetry Demo |  | The payment service in Node.js: validates the card and returns a transaction id, with no real processor. | src/payment | `[{"at": "src/payment/index.js:46", "has": "PaymentService.service"}, {"at": "src/payment/charge.js:61", "has": "cardValidator(number)"}]` |  |  |  |  |  | POST /oteldemo.PaymentService/Charge |
| Product catalog | servizio o API |  | OpenTelemetry Demo |  | The product-catalog service in Go: list, detail and search of the products, read from PostgreSQL. | src/product-catalog | `[{"at": "src/product-catalog/main.go:205", "has": "RegisterProductCatalogServiceServer"}]` |  |  |  |  |  | POST /oteldemo.ProductCatalogService/ListProducts, POST /oteldemo.ProductCatalogService/GetProduct, POST /oteldemo.ProductCatalogService/SearchProducts |
| Lock contention simulation | lavoro a orario |  | Product catalog |  | Every ten seconds, while the flag productCatalogLockContention is on, it locks the products table inside a transaction. | src/product-catalog/main.go::triggerLockContentionLoop | `[{"at": "src/product-catalog/main.go:447", "has": "time.NewTicker(10 * time.Second)"}]` |  |  |  |  |  |  |
| Quote service | servizio o API |  | OpenTelemetry Demo |  | The quote service in PHP and Slim: computes the shipping cost from the number of items. | src/quote | `[{"at": "src/quote/app/routes.php:52", "has": "/getquote"}]` |  |  |  |  |  | POST /getquote |
| Recommendation service | servizio o API |  | OpenTelemetry Demo |  | The recommendation service in Java and Spring Boot: picks products of the catalog other than those already seen. | src/recommendation | `[{"at": "src/recommendation/src/main/java/oteldemo/recommendation/RecommendationService.java:79", "has": "public void listRecommendations"}]` |  |  |  |  |  | POST /oteldemo.RecommendationService/ListRecommendations |
| Shipping service | servizio o API |  | OpenTelemetry Demo |  | The shipping service in Rust and Actix: asks the quote service for the cost and makes the tracking number. | src/shipping | `[{"at": "src/shipping/src/shipping_service.rs:20", "has": "/get-quote"}, {"at": "src/shipping/src/shipping_service.rs:49", "has": "/ship-order"}]` |  |  |  |  |  | POST /get-quote, POST /ship-order, GET /health |
| Orders queue | coda |  | OpenTelemetry Demo |  | The Kafka topic orders (KAFKA_TOPIC) to which checkout publishes every placed order; the broker is the apache/kafka image with the Java agent. | src/kafka, store:kafka/orders | `[{"at": "src/checkout/kafka/producer.go:19", "has": "KAFKA_TOPIC"}, {"at": "src/kafka/Dockerfile:22", "has": "KAFKA_AUTO_CREATE_TOPICS_ENABLE=true"}]` |  |  |  |  |  |  |
| Accounting | coda |  | OpenTelemetry Demo |  | The accounting service in C#: consumes the orders from Kafka and writes them to the accounting schema of PostgreSQL. | src/accounting | `[{"at": "src/accounting/Consumer.cs:46", "has": "_consumer.Subscribe(TopicName)"}]` |  |  |  |  |  |  |
| Fraud detection | coda |  | OpenTelemetry Demo |  | The fraud-detection service in Kotlin: consumes the orders from Kafka and counts them in the log, taking no decision. | src/fraud-detection | `[{"at": "src/fraud-detection/src/main/kotlin/frauddetection/main.kt:57", "has": "subscribe(listOf(topic))"}]` |  |  |  |  |  |  |
| Database astronomy_db | database |  | OpenTelemetry Demo |  | The shop's PostgreSQL database, created by init.sql in the container astronomy-db: schema catalog and schema accounting. | src/postgresql/init.sql | `[{"at": "src/postgresql/init.sql:11", "has": "CREATE DATABASE astronomy_db"}, {"at": "compose.yaml:816", "has": "init.sql"}]` |  |  |  |  |  |  |
| Product | entità |  | Database astronomy_db | Database astronomy_db | A product of the shop: name, description, picture, price and categories; the ten products are inserted by init.sql. | store:astronomy_db/catalog.products | `[{"at": "src/postgresql/init.sql:65", "has": "CREATE TABLE catalog.products"}]` |  |  |  |  |  |  |
| Order | entità |  | Database astronomy_db | Database astronomy_db | An order recorded by accounting. | src/accounting/Entities.cs::OrderEntity, store:astronomy_db/accounting.order | `[{"at": "src/accounting/Entities.cs:54", "has": "OrderEntity"}, {"at": "src/postgresql/init.sql:28", "has": "CREATE TABLE accounting."}]` |  |  |  |  |  |  |
| Order item | entità |  | Database astronomy_db | Database astronomy_db | One item of an order with its cost. | src/accounting/Entities.cs::OrderItemEntity, store:astronomy_db/accounting.orderitem | `[{"at": "src/accounting/Entities.cs:37", "has": "OrderItemEntity"}, {"at": "src/postgresql/init.sql:46", "has": "CREATE TABLE accounting.orderitem"}]` |  |  |  |  |  |  |
| Shipment | entità |  | Database astronomy_db | Database astronomy_db | The shipment of an order: tracking number, cost and address. | src/accounting/Entities.cs::ShippingEntity, store:astronomy_db/accounting.shipping | `[{"at": "src/accounting/Entities.cs:11", "has": "ShippingEntity"}, {"at": "src/postgresql/init.sql:32", "has": "CREATE TABLE accounting.shipping"}]` |  |  |  |  |  |  |
| Valkey cart store | database |  | OpenTelemetry Demo |  | The Valkey instance valkey-cart in which the cart service keeps the carts, reached with StackExchange.Redis. | src/cart/src/cartstore/ValkeyCartStore.cs | `[{"at": "src/cart/src/cartstore/ValkeyCartStore.cs:103", "has": "ConnectionMultiplexer.Connect"}, {"at": "compose.yaml:820", "has": "valkey-cart"}]` |  |  |  |  |  |  |
| Cart | entità |  | Valkey cart store | Valkey cart store | A user's cart: a hash keyed by the user id with the field cart, expiring after sixty minutes. | src/cart/src/cartstore/ValkeyCartStore.cs::CartFieldName, store:valkey-cart/cart | `[{"at": "src/cart/src/cartstore/ValkeyCartStore.cs:23", "has": "CartFieldName"}, {"at": "src/cart/src/cartstore/ValkeyCartStore.cs:177", "has": "TimeSpan.FromMinutes(60)"}]` |  |  |  |  |  |  |
| flagd | servizio o API |  | OpenTelemetry Demo |  | The feature flag service: the flagd image that reads demo.flagd.json and answers the evaluations of the services and of the browser. | src/flagd | `[{"at": "compose.yaml:702", "has": "FLAGD_IMAGE"}, {"at": "compose.yaml:718", "has": "demo.flagd.json"}]` |  |  |  |  |  |  |
| Feature flag file | filesystem |  | flagd |  | The file demo.flagd.json: mounted in flagd, which reads it, and in the Flagd UI, which rewrites it. | src/flagd/demo.flagd.json | `[{"at": "compose.yaml:724", "has": "./src/flagd:/etc/flagd"}, {"at": "src/flagd-ui/config/prod.exs:22", "has": "/app/data/demo.flagd.json"}]` |  |  |  |  |  |  |
| Flagd UI | applicazione |  | OpenTelemetry Demo | Browser | The Phoenix LiveView app, under /feature, with which the operator changes the demo's feature flags. | src/flagd-ui | `[{"at": "src/flagd-ui/lib/flagd_ui_web/router.ex:23", "has": "Dashboard"}, {"at": "src/flagd-ui/config/config.exs:18", "has": "/feature"}]` |  |  |  |  |  |  |
| Feature flags | schermata |  | Flagd UI | Browser | The first page of the Flagd UI, Basic: every flag with its variant to choose. | src/flagd-ui/lib/flagd_ui_web/live/dashboard.ex | `[{"at": "src/flagd-ui/lib/flagd_ui_web/live/dashboard.ex:49", "has": "flag_changed"}]` |  |  |  |  |  |  |
| Advanced flag editor | schermata |  | Flagd UI | Browser | The page /advanced: the whole JSON of the flags to edit and save. | src/flagd-ui/lib/flagd_ui_web/live/advanced_editor.ex | `[{"at": "src/flagd-ui/lib/flagd_ui_web/router.ex:24", "has": "AdvancedEditor"}]` |  |  |  |  |  |  |
| Flag scheduling | schermata |  | Flagd UI | Browser | The page /scheduler: interval, durations, flags and variants to activate at random, with start and stop. | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex | `[{"at": "src/flagd-ui/lib/flagd_ui_web/router.ex:25", "has": "Scheduler"}, {"at": "src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:95", "has": "scheduler-form"}]` |  |  |  |  |  |  |
| Flags API | servizio o API |  | Flagd UI |  | The JSON routes of the Flagd UI that read and replace the flag configuration. | src/flagd-ui/lib/flagd_ui_web/controllers/feature_controller.ex | `[{"at": "src/flagd-ui/lib/flagd_ui_web/router.ex:34", "has": "FeatureController, :write"}]` |  |  |  |  |  | GET /api/read, GET /api/read-file, POST /api/write, POST /api/write-to-file |
| Flag scheduler | lavoro a orario |  | Flagd UI |  | The GenServer that at every interval activates flags picked at random for a duration and then puts back the earlier variant. | src/flagd-ui/lib/flagd_ui/scheduler.ex | `[{"at": "src/flagd-ui/lib/flagd_ui/scheduler.ex:249", "has": "Process.send_after"}]` |  |  |  |  |  |  |
| Flag storage | funzionalità |  | Flagd UI |  | The GenServer that puts reads and writes of the flag file in a queue and tells the pages at every write. | src/flagd-ui/lib/flagd_ui/storage.ex | `[{"at": "src/flagd-ui/lib/flagd_ui/storage.ex:109", "has": "File.write!"}]` |  |  |  |  |  |  |
| Load generator | altro |  | OpenTelemetry Demo |  | Locust with its interface under /loadgen: simulated users that browse the shop with no person. | src/load-generator | `[{"at": "src/load-generator/Dockerfile:22", "has": "locust"}]` |  |  |  |  |  |  |
| Simulated HTTP users | funzionalità |  | Load generator |  | The Locust users that call the shop's routes and, where it runs, the agent. | src/load-generator/locustfile.py::WebsiteUser | `[{"at": "src/load-generator/locustfile.py:141", "has": "class WebsiteUser(HttpUser)"}]` |  |  |  |  |  |  |
| Simulated browser users | funzionalità |  | Load generator |  | The Playwright users that open the pages in Chromium when LOCUST_BROWSER_TRAFFIC_ENABLED is on. | src/load-generator/locustfile.py::WebsiteBrowserUser | `[{"at": "src/load-generator/locustfile.py:266", "has": "class WebsiteBrowserUser(PlaywrightUser)"}]` |  |  |  |  |  |  |
| Simulated customers file | filesystem |  | Load generator |  | The file people.json with the fake people used for the orders. | src/load-generator/people.json | `[{"at": "src/load-generator/locustfile.py:127", "has": "people.json"}]` |  |  |  |  |  |  |
| Agent | servizio o API |  | OpenTelemetry Demo |  | The agent service in FastAPI and LangChain: takes a question and answers using the model and the shop tools. | src/agent | `[{"at": "src/agent/src/agents/agents.py:43", "has": "/prompt"}]` |  |  |  |  |  | POST /prompt |
| Model answer recordings | filesystem |  | Agent |  | The VCR cassettes mounted in the agent, from which the model's answers are replayed when USE_VCR is on. | src/agent/fixtures/vcr_cassettes | `[{"at": "src/agent/src/agents/patch_vcr.py:200", "has": "fixtures/vcr_cassettes"}, {"at": "compose.agent.yaml:30", "has": "./src/agent/fixtures:/app/fixtures"}]` |  |  |  |  |  |  |
| MCP server | servizio o API |  | OpenTelemetry Demo |  | The FastMCP server astronomy-shop-mcp that offers the shop tools to the agent on /mcp. | src/mcp, src/shared | `[{"at": "src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:20", "has": "astronomy-shop-mcp"}]` |  |  |  |  |  |  |
| Shop tools | funzionalità |  | MCP server |  | The ten functions that call the shop's /api routes; the Dockerfiles copy them into the MCP server and into the agent. | src/shared/tools.py | `[{"at": "src/shared/tools.py:16", "has": "APPLICATION_ENDPOINT"}, {"at": "src/mcp/Dockerfile:19", "has": "src/shared/tools.py"}]` |  |  |  |  |  |  |
| Chatbot | applicazione |  | OpenTelemetry Demo | Browser | The Gradio app under /chatbot with which one talks to the agent. | src/chatbot | `[{"at": "src/chatbot/src/chat_interface/chat_interface.py:138", "has": "chatbot_ui.launch"}]` |  |  |  |  |  |  |
| Agent chat | schermata |  | Chatbot | Browser | The page Astronomy Shop agent: the conversation, the message box and the sample questions. | src/chatbot/src/chat_interface/chat_interface.py::ChatAgentUI | `[{"at": "src/chatbot/src/chat_interface/chat_interface.py:69", "has": "Astronomy Shop agent"}]` |  |  |  |  |  |  |
| Observability stack | altro |  | OpenTelemetry Demo |  | The collector and the backends of traces, metrics and logs with their dashboards, added by compose.observability.yaml. | src/otel-collector, src/jaeger, src/prometheus, src/grafana, src/opensearch, src/opamp-server | `[{"at": "compose.observability.yaml:4", "has": "Observability stack layer"}]` |  |  |  |  |  |  |
| OpenTelemetry Collector | servizio o API |  | Observability stack |  | Receives the OTLP telemetry of every service, cleans it and forwards it to the backends; it also collects the metrics of Valkey, PostgreSQL, Kafka, nginx, Envoy and Docker. | src/otel-collector | `[{"at": "src/otel-collector/otelcol-config.yml:15", "has": "OTEL_COLLECTOR_PORT_GRPC"}, {"at": "compose.yaml:847", "has": "COLLECTOR_CONTRIB_IMAGE"}]` |  |  |  |  |  |  |
| Jaeger | servizio o API |  | Observability stack |  | The backend and the interface of the traces, in memory, under /jaeger. | src/jaeger | `[{"at": "src/jaeger/config.yml:62", "has": "memory_backend"}, {"at": "compose.observability.yaml:14", "has": "JAEGERTRACING_IMAGE"}]` |  |  |  |  |  |  |
| Prometheus | database |  | Observability stack |  | The store of the metrics, which receives them over OTLP from the collector. | src/prometheus | `[{"at": "compose.observability.yaml:76", "has": "--web.enable-otlp-receiver"}]` |  |  |  |  |  |  |
| OpenSearch | database |  | Observability stack |  | The store of the logs, an OpenSearch image with its plugins removed. | src/opensearch | `[{"at": "src/opensearch/Dockerfile:5", "has": "opensearchproject/opensearch"}]` |  |  |  |  |  |  |
| Grafana | applicazione |  | Observability stack | Browser | The dashboards and alerts of the demo, under /grafana, on the Prometheus, Jaeger and OpenSearch data sources. | src/grafana | `[{"at": "src/grafana/provisioning/datasources/default.yaml:10", "has": "type: prometheus"}]` |  |  |  |  |  |  |
| OpAMP server | servizio o API |  | Observability stack |  | The example OpAMP server of opamp-go, built by the Dockerfile, to which the collector and some services report their state; interface under /opamp. | src/opamp-server | `[{"at": "src/opamp-server/Dockerfile:31", "has": "-o /opamp-server"}]` |  |  |  |  |  |  |
| Telemetry documentation | applicazione |  | OpenTelemetry Demo | Browser | The static site under /telemetry: generated by Weaver and MkDocs from the schema telemetry-schema and served by nginx. | src/telemetry-docs, telemetry-schema | `[{"at": "src/telemetry-docs/Dockerfile:15", "has": "weaver registry generate"}, {"at": "src/telemetry-docs/Dockerfile:40", "has": "mkdocs build"}]` |  |  |  |  |  |  |
| Telemetry tests | funzionalità |  | OpenTelemetry Demo |  | The pytest suite that, in a container on the demo's network, checks that every service produces traces, metrics and logs. | test/telemetry | `[{"at": "test/telemetry/Dockerfile:12", "has": "pytest"}, {"at": "Makefile:235", "has": "opentelemetry-demo-telemetry-tests"}]` |  |  |  |  |  |  |

## 4. Flows

### Catalog browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shopper, Home, Products API, Product catalog, Product, Currency service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home | opening of the page / |

**Effects**

| node | what |
| --- | --- |
| Home | list of the products with prices in the chosen currency |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shopper | Home | opening of the shop | attiva | src/frontend/pages/index.tsx:15 | const Home: NextPage |
| 2 | Home | Products API | chosen currency | chiama | src/frontend/pages/index.tsx:19 | ApiGateway.listProducts |
| 3 | Products API | Product catalog | request for the product list | chiama | src/frontend/gateways/rpc/ProductCatalog.gateway.ts:14 | client.listProducts |
| 4 | Product | Product catalog | product rows | legge | src/product-catalog/main.go:234 | FROM catalog.products |
| 5 | Products API | Currency service | price to convert | chiama | src/frontend/services/ProductCatalog.service.ts:13 | CurrencyGateway.convert |

### Product detail view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shopper, Product detail, Products API, Product catalog, Product, Currency service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Product detail | click on a product card, /product/[productId] |

**Effects**

| node | what |
| --- | --- |
| Product detail | product detail shown with price in the chosen currency |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shopper | Product detail | click on a product | attiva | src/frontend/components/ProductCard/ProductCard.tsx:72 | /product/${id} |
| 2 | Product detail | Products API | product id and currency | chiama | src/frontend/pages/product/[productId]/index.tsx:49 | ApiGateway.getProduct |
| 3 | Products API | Product catalog | product id | chiama | src/frontend/gateways/rpc/ProductCatalog.gateway.ts:19 | client.getProduct |
| 4 | Product | Product catalog | product row | legge | src/product-catalog/main.go:286 | FROM catalog.products |
| 5 | Products API | Currency service | price to convert | chiama | src/frontend/services/ProductCatalog.service.ts:13 | CurrencyGateway.convert |

### Related product recommendations

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Product detail, Recommendations API, Recommendation service, Product catalog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Product detail | opening of a page that shows recommendations (product detail, order confirmation) |

**Effects**

| node | what |
| --- | --- |
| Product detail | up to four recommended products |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Product detail | Recommendations API | ids of the products seen and session | chiama | src/frontend/providers/Ad.provider.tsx:43 | ApiGateway.listRecommendations |
| 2 | Recommendations API | Recommendation service | ids of the products seen | chiama | src/frontend/gateways/rpc/Recommendations.gateway.ts:14 | client.listRecommendations |
| 3 | Recommendation service | Product catalog | request for the product list | chiama | src/recommendation/src/main/java/oteldemo/recommendation/RecommendationService.java:163 | .listProducts(Empty.getDefaultInstance()) |
| 4 | Recommendations API | Product catalog | ids of the recommended products | chiama | src/frontend/pages/api/recommendations.ts:21 | ProductCatalogService.getProduct |

### Ads by category

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Product detail, Ads API, Ad service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Product detail | opening of a page that shows an ad |

**Effects**

| node | what |
| --- | --- |
| Product detail | one ad with its link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Product detail | Ads API | categories of the product | chiama | src/frontend/providers/Ad.provider.tsx:36 | ApiGateway.listAds |
| 2 | Ads API | Ad service | categories | chiama | src/frontend/gateways/rpc/Ad.gateway.ts:14 | client.getAds |

### Addition to the cart

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shopper, Product detail, Cart API, Cart service, Cart, Cart and checkout |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Product detail | Add To Cart button |

**Effects**

| node | what |
| --- | --- |
| Cart | item in the user's cart |
| Cart and checkout | cart page opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shopper | Product detail | click on Add To Cart | attiva | src/frontend/pages/product/[productId]/index.tsx:97 | onClick={onAddItem} |
| 2 | Product detail | Cart API | product, quantity and user id | chiama | src/frontend/providers/Cart.provider.tsx:50 | ApiGateway.addCartItem |
| 3 | Cart API | Cart service | item to add | chiama | src/frontend/pages/api/cart.ts:37 | CartGateway.addItem |
| 4 | Cart service | Cart | updated cart | scrive | src/cart/src/cartstore/ValkeyCartStore.cs:176 | HashSetAsync |
| 5 | Product detail | Cart and checkout | move to the cart page | attiva | src/frontend/pages/product/[productId]/index.tsx:59 | push('/cart') |

### Cart view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shopper, Shop header, Cart and checkout, Cart API, Cart service, Cart, Product catalog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shop header | cart icon and Go to Shopping Cart |

**Effects**

| node | what |
| --- | --- |
| Cart and checkout | items of the cart with name and price |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shopper | Shop header | click on the cart icon | attiva | src/frontend/components/CartIcon/CartIcon.tsx:18 | setIsOpen(true) |
| 2 | Shop header | Cart and checkout | opening of the cart page | attiva | src/frontend/components/CartDropdown/CartDropdown.tsx:59 | Go to Shopping Cart |
| 3 | Cart and checkout | Cart API | session id and currency | chiama | src/frontend/providers/Cart.provider.tsx:47 | ApiGateway.getCart |
| 4 | Cart API | Cart service | user id | chiama | src/frontend/pages/api/cart.ts:17 | CartGateway.getCart |
| 5 | Cart | Cart service | items of the cart | legge | src/cart/src/cartstore/ValkeyCartStore.cs:222 | HashGetAsync |
| 6 | Cart API | Product catalog | id of every item | chiama | src/frontend/pages/api/cart.ts:21 | ProductCatalogService.getProduct |

### Shipping quote

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cart and checkout, Shipping API, Shipping service, Quote service, Currency service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Cart and checkout | opening of the cart with items |

**Effects**

| node | what |
| --- | --- |
| Cart and checkout | shipping cost in the chosen currency |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cart and checkout | Shipping API | items, address and currency | chiama | src/frontend/components/CartItems/CartItems.tsx:32 | ApiGateway.getShippingCost |
| 2 | Shipping API | Shipping service | items and address | chiama | src/frontend/gateways/http/Shipping.gateway.ts:31 | /get-quote |
| 3 | Shipping service | Quote service | number of items | chiama | src/shipping/src/shipping_service/quote.rs:56 | /getquote |
| 4 | Shipping API | Currency service | cost in dollars to convert | chiama | src/frontend/pages/api/shipping.ts:18 | CurrencyGateway.convert |

### Cart emptying

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shopper, Cart and checkout, Cart API, Cart service, Cart |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Cart and checkout | Empty Cart button |

**Effects**

| node | what |
| --- | --- |
| Cart | user's cart emptied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shopper | Cart and checkout | click on Empty Cart | attiva | src/frontend/components/Cart/CartDetail.tsx:70 | onClick={emptyCart} |
| 2 | Cart and checkout | Cart API | user id | chiama | src/frontend/providers/Cart.provider.tsx:55 | ApiGateway.emptyCart |
| 3 | Cart API | Cart service | user id | chiama | src/frontend/pages/api/cart.ts:45 | CartGateway.emptyCart |
| 4 | Cart service | Cart | empty cart | scrive | src/cart/src/cartstore/ValkeyCartStore.cs:198 | HashSetAsync |

### Currency change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shopper, Shop header, Currency API, Currency service, Browser session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shop header | currency selector |

**Effects**

| node | what |
| --- | --- |
| Browser session | chosen currency remembered |
| Shop header | prices computed again in the chosen currency |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shop header | Currency API | request for the supported currencies | chiama | src/frontend/providers/Currency.provider.tsx:32 | ApiGateway.getSupportedCurrencyList |
| 2 | Currency API | Currency service | request for the supported currencies | chiama | src/frontend/gateways/rpc/Currency.gateway.ts:19 | client.getSupportedCurrencies |
| 3 | Shopper | Shop header | choice of a currency | attiva | src/frontend/components/CurrencySwitcher/CurrencySwitcher.tsx:21 | setSelectedCurrency |
| 4 | Shop header | Browser session | code of the chosen currency | scrive | src/frontend/providers/Currency.provider.tsx:42 | setSessionValue('currencyCode' |

### Order placement

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shopper, Cart and checkout, Checkout API, Checkout service, Cart service, Product catalog, Currency service, Shipping service, Payment service, Email service, Orders queue, Order confirmation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Cart and checkout | Place Order button of the form |

**Effects**

| node | what |
| --- | --- |
| Order confirmation | order shown with items, shipping and total |
| Orders queue | order published to the topic, when KAFKA_ADDR is set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shopper | Cart and checkout | form with e-mail, address and card | attiva | src/frontend/components/CheckoutForm/CheckoutForm.tsx:196 | Place Order |
| 2 | Cart and checkout | Checkout API | order to place | chiama | src/frontend/providers/Cart.provider.tsx:60 | ApiGateway.placeOrder |
| 3 | Checkout API | Checkout service | user, currency, address, e-mail and card | chiama | src/frontend/pages/api/checkout.ts:28 | CheckoutGateway.placeOrder |
| 4 | Checkout service | Cart service | request for the user's cart | chiama | src/checkout/main.go:528 | cartSvcClient.GetCart |
| 5 | Checkout service | Product catalog | id of every item | chiama | src/checkout/main.go:546 | productCatalogSvcClient.GetProduct |
| 6 | Checkout service | Currency service | prices and shipping cost to convert | chiama | src/checkout/main.go:563 | currencySvcClient.Convert |
| 7 | Checkout service | Shipping service | items and address for the quote | chiama | src/checkout/main.go:494 | /get-quote |
| 8 | Checkout service | Payment service | amount and card | chiama | src/checkout/main.go:582 | paymentService.Charge |
| 9 | Checkout service | Shipping service | items and address to ship | chiama | src/checkout/main.go:631 | /ship-order |
| 10 | Checkout service | Cart service | emptying of the cart | chiama | src/checkout/main.go:536 | cartSvcClient.EmptyCart |
| 11 | Checkout service | Email service | e-mail address and order | chiama | src/checkout/main.go:604 | /send_order_confirmation |
| 12 | Checkout service | Orders queue | placed order | scrive | src/checkout/main.go:672 | Topic: kafka.Topic |
| 13 | Checkout API | Product catalog | ids of the order's items | chiama | src/frontend/pages/api/checkout.ts:54 | ProductCatalogService.getProduct |
| 14 | Cart and checkout | Order confirmation | placed order | attiva | src/frontend/components/Cart/CartDetail.tsx:58 | /cart/checkout/${order.orderId} |

### Purchase from the mobile app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shopper, Products (app), Cart (app), Frontend proxy, Products API, Cart API, Checkout API, Checkout service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Products (app) | opening of the app and tap on a product |
| controllo dell'interfaccia | Cart (app) | submission of the order form |

**Effects**

| node | what |
| --- | --- |
| Cart (app) | toast Your order is Complete! and return to the products |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Products (app) | Frontend proxy | every /api request and every image | chiama | src/react-native-app/utils/Request.ts:26 | ${proxyURL}${url} |
| 2 | Products (app) | Products API | request for the list in dollars | chiama | src/react-native-app/app/(tabs)/index.tsx:14 | ApiGateway.listProducts |
| 3 | Shopper | Products (app) | tap on add to cart | attiva | src/react-native-app/components/ProductCard/ProductCard.tsx:59 | onPress={onClickAdd} |
| 4 | Products (app) | Cart API | product and user id | chiama | src/react-native-app/providers/Cart.provider.tsx:50 | ApiGateway.addCartItem |
| 5 | Cart (app) | Cart API | session id | chiama | src/react-native-app/providers/Cart.provider.tsx:47 | ApiGateway.getCart |
| 6 | Shopper | Cart (app) | order form | attiva | src/react-native-app/components/CheckoutForm/CheckoutForm.tsx:193 | handleSubmit(onSubmit) |
| 7 | Cart (app) | Checkout API | order in dollars | chiama | src/react-native-app/providers/Cart.provider.tsx:58 | ApiGateway.placeOrder |
| 8 | Checkout API | Checkout service | order | chiama | src/frontend/pages/api/checkout.ts:28 | CheckoutGateway.placeOrder |

### Proxy URL setting in the app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Shopper, Settings (app), Frontend proxy URL, Products (app) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings (app) | field Frontend Proxy URL and its apply button |

**Effects**

| node | what |
| --- | --- |
| Frontend proxy URL | URL saved on the device |
| Products (app) | requests sent to the new URL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shopper | Settings (app) | new URL | attiva | src/react-native-app/components/Setting.tsx:51 | onPress={onApply} |
| 2 | Settings (app) | Frontend proxy URL | proxy URL | scrive | src/react-native-app/utils/Settings.ts:19 | AsyncStorage.setItem |
| 3 | Frontend proxy URL | Products (app) | proxy URL | legge | src/react-native-app/utils/Settings.ts:9 | AsyncStorage.getItem |

### Product images

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Home, Products (app), Frontend proxy, Image provider |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home | a product card enters the page |
| controllo dell'interfaccia | Products (app) | a product card enters the list |

**Effects**

| node | what |
| --- | --- |
| Home | product image shown |
| Image provider | static file returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Home | Frontend proxy | request for a product's image | chiama | src/frontend/components/ProductCard/ProductCard.tsx:51 | /images/products/ |
| 2 | Products (app) | Frontend proxy | request for a product's image | chiama | src/react-native-app/components/ProductCard/ProductCard.tsx:21 | /images/products/ |
| 3 | Frontend proxy | Image provider | path of the image without the /images prefix | chiama | src/frontend-proxy/envoy.tmpl.yaml:68 | cluster: image-provider |

### Conversation with the agent

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shopper, Agent chat, Agent, MCP server, Shop tools, Products API, Cart API, Checkout API, Currency API, Recommendations API, Shipping API, Ads API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Agent chat | sending of a message or click on a sample question |
| rotta | Agent | POST /prompt |

**Effects**

| node | what |
| --- | --- |
| Agent chat | answer of the agent in the conversation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shopper | Agent chat | message | attiva | src/chatbot/src/chat_interface/chat_interface.py:117 | gr.Textbox |
| 2 | Agent chat | Agent | message and history of the conversation | chiama | src/chatbot/src/chat_interface/chat_interface.py:50 | requests.post |
| 3 | Agent | MCP server | MCP session and list of the tools | chiama | src/agent/src/agents/agents.py:45 | /mcp |
| 4 | MCP server | Shop tools | call of a tool | chiama | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:26 | tools.add_to_cart |
| 5 | Agent | Shop tools | direct call of a tool, without MCP | chiama | src/agent/src/agents/agents.py:20 | from src.agents.tools import |
| 6 | Shop tools | Products API | request for the products | chiama | src/shared/tools.py:105 | /api/products |
| 7 | Shop tools | Cart API | read, addition to or emptying of the cart | chiama | src/shared/tools.py:56 | /api/cart |
| 8 | Shop tools | Checkout API | order to place | chiama | src/shared/tools.py:135 | /api/checkout |
| 9 | Shop tools | Currency API | request for the currencies | chiama | src/shared/tools.py:156 | /api/currency |
| 10 | Shop tools | Recommendations API | id of a product | chiama | src/shared/tools.py:169 | /api/recommendations |
| 11 | Shop tools | Shipping API | items, currency and address | chiama | src/shared/tools.py:187 | /api/shipping |
| 12 | Shop tools | Ads API | category | chiama | src/shared/tools.py:42 | /api/data |

### Language model query

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | Agent, OpenAI, Model answer recordings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Agent | POST /prompt |

**Effects**

| node | what |
| --- | --- |
| Agent | answer of the model, from the service or from a cassette |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Agent | OpenAI | messages and available tools | chiama | src/agent/src/agents/llm.py:32 | LLM_BASE_URL |
| 2 | Model answer recordings | Agent | recorded answer closest to the request | legge | src/agent/src/agents/llm.py:60 | VCR.use_cassette |

### Card charge

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Checkout service, Payment service, flagd |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Payment service | RPC oteldemo.PaymentService/Charge |

**Effects**

| node | what |
| --- | --- |
| Payment service | transaction id, or an error when the card is not valid or the flag makes it fail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Checkout service | Payment service | amount and card details | chiama | src/checkout/main.go:582 | paymentService.Charge |
| 2 | Payment service | flagd | flags paymentFailure and emitRawPii | chiama | src/payment/charge.js:38 | paymentFailure |

### Order confirmation e-mail

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Checkout service, Email service, flagd |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Email service | POST /send_order_confirmation |

**Effects**

| node | what |
| --- | --- |
| Email service | e-mail composed from the template confirmation.erb and handed to the test transport |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Checkout service | Email service | e-mail address and order | chiama | src/checkout/main.go:604 | /send_order_confirmation |
| 2 | Email service | flagd | flag emailMemoryLeak | chiama | src/email/email_server.rb:67 | emailMemoryLeak |

### Order accounting

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Checkout service, Orders queue, Accounting, Order, Order item, Shipment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Accounting | message on the topic orders, group accounting |

**Effects**

| node | what |
| --- | --- |
| Order | order, items and shipment saved |
| Order item | items saved |
| Shipment | shipment saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Checkout service | Orders queue | placed order | scrive | src/checkout/main.go:683 | KafkaProducerClient.Input() |
| 2 | Orders queue | Accounting | order message | attiva | src/accounting/Consumer.cs:64 | _consumer.Consume |
| 3 | Accounting | Order | order id | scrive | src/accounting/Consumer.cs:100 | dbContext.Add(orderEntity) |
| 4 | Accounting | Order item | items with their cost | scrive | src/accounting/Consumer.cs:113 | dbContext.Add(orderItem) |
| 5 | Accounting | Shipment | tracking number, cost and address | scrive | src/accounting/Consumer.cs:129 | dbContext.Add(shipping) |

### Order fraud check

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Orders queue, Fraud detection, flagd |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Fraud detection | message on the topic orders |

**Effects**

| node | what |
| --- | --- |
| Fraud detection | order read and counted in the log |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Orders queue | Fraud detection | order message | attiva | src/fraud-detection/src/main/kotlin/frauddetection/main.kt:83 | .poll(ofMillis(100)) |
| 2 | Fraud detection | flagd | flags kafkaQueueProblems and kafkaConsumerDead | chiama | src/fraud-detection/src/main/kotlin/frauddetection/main.kt:87 | kafkaQueueProblems |

### Copies of the order

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Checkout service, Orders queue, Order, Order confirmation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Checkout service | RPC oteldemo.CheckoutService/PlaceOrder |

**Effects**

| node | what |
| --- | --- |
| Order | the order in the accounting database |
| Order confirmation | the order in the page's query |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Checkout service | Orders queue | order | stessa informazione | src/checkout/main.go:665 | proto.Marshal(result) |
| 2 | Orders queue | Order | order | stessa informazione | src/accounting/Consumer.cs:87 | OrderResult.Parser.ParseFrom |
| 3 | Checkout service | Order confirmation | order | stessa informazione | src/frontend/components/Cart/CartDetail.tsx:59 | JSON.stringify(order) |

### Anonymous shopper session

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, funzionale |
| nodes | Shop header, Browser session, Cart (app), App session, Cart API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shop header | first opening of the shop in the browser |
| controllo dell'interfaccia | Cart (app) | first API call or order in the mobile app |

**Effects**

| node | what |
| --- | --- |
| Browser session | user id and currency in the key session |
| App session | user id and currency in AsyncStorage |
| Cart API | cart requests carry the session id |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shop header | Browser session | user id made at the first visit | scrive | src/frontend/gateways/Session.gateway.ts:32 | localStorage.setItem |
| 2 | Browser session | Shop header | session id shown in the footer | legge | src/frontend/components/Footer/Footer.tsx:12 | SessionGateway.getSession() |
| 3 | Browser session | Cart API | session id as the user id | trasferisce | src/frontend/gateways/Api.gateway.ts:19 | sessionId: userId |
| 4 | Cart (app) | App session | user id made at the first session read | scrive | src/react-native-app/gateways/Session.gateway.ts:26 | AsyncStorage.setItem |
| 5 | App session | Cart API | session id as the user id | trasferisce | src/react-native-app/gateways/Api.gateway.ts:33 | sessionId: userId |

### Feature flag change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operator, Feature flags, Flag storage, Feature flag file, flagd |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Feature flags | variant menu of a flag |
| cambio di un dato | flagd | change of the flag file it watches |

**Effects**

| node | what |
| --- | --- |
| Feature flag file | default variant of the flag changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Feature flags | variant chosen for a flag | attiva | src/flagd-ui/lib/flagd_ui_web/live/dashboard.ex:49 | flag_changed |
| 2 | Feature flags | Flag storage | flag and variant | chiama | src/flagd-ui/lib/flagd_ui_web/live/dashboard.ex:67 | GenServer.cast(Storage, {:write |
| 3 | Flag storage | Feature flag file | updated flag configuration | scrive | src/flagd-ui/lib/flagd_ui/storage.ex:109 | File.write! |
| 4 | Feature flag file | flagd | flag configuration | legge | compose.yaml:718 | file:./etc/flagd/demo.flagd.json |

### Flag configuration replacement

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operator, Advanced flag editor, Flags API, Flag storage, Feature flag file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Advanced flag editor | save button of the editor |
| rotta | Flags API | POST /api/write and POST /api/write-to-file |

**Effects**

| node | what |
| --- | --- |
| Feature flag file | whole file rewritten |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Advanced flag editor | edited JSON of the flags | attiva | src/flagd-ui/lib/flagd_ui_web/live/advanced_editor.ex:43 | save |
| 2 | Advanced flag editor | Flag storage | JSON of the flags | chiama | src/flagd-ui/lib/flagd_ui_web/live/advanced_editor.ex:78 | {:replace, trimmed_content} |
| 3 | Flags API | Flag storage | JSON of the flags | chiama | src/flagd-ui/lib/flagd_ui_web/controllers/feature_controller.ex:15 | {:replace, payload} |
| 4 | Flag storage | Feature flag file | replaced flag configuration | scrive | src/flagd-ui/lib/flagd_ui/storage.ex:110 | File.rename! |

### Scheduled flag activation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Operator, Flag scheduling, Flag scheduler, Flag storage, Feature flag file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Flag scheduling | start and stop of the schedule |
| orario | Flag scheduler | every interval_ms, fifteen minutes unless changed |

**Effects**

| node | what |
| --- | --- |
| Feature flag file | flags activated and then put back to the earlier variant |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Flag scheduling | interval, durations, flags and variants | attiva | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:95 | phx-submit= |
| 2 | Flag scheduling | Flag scheduler | configuration of the schedule | chiama | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:301 | FlagdUi.Scheduler.start_schedule |
| 3 | Flag scheduler | Flag storage | flag and variant to activate or revert | chiama | src/flagd-ui/lib/flagd_ui/scheduler.ex:199 | {:write, flag, variant} |
| 4 | Flag storage | Feature flag file | updated flag configuration | scrive | src/flagd-ui/lib/flagd_ui/storage.ex:109 | File.write! |

### Feature flag evaluation

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Checkout service, Cart service, Product catalog, Recommendation service, Ad service, Shipping service, Payment service, Email service, Fraud detection, Agent, Simulated HTTP users, Home, Frontend proxy, flagd |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | flagd | evaluation of a flag on the port FLAGD_PORT, over OFREP or from /flagservice |

**Effects**

| node | what |
| --- | --- |
| flagd | variant of the flag returned to who asks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Checkout service | flagd | flags paymentUnreachable, emitRawPii and kafkaQueueProblems | chiama | src/checkout/main.go:575 | flags.PaymentUnreachable |
| 2 | Cart service | flagd | flags cartFailure, cartMetricCardinalityOverflow and failedReadinessProbe | chiama | src/cart/src/services/CartService.cs:82 | cartFailure |
| 3 | Product catalog | flagd | flags productCatalogFailure and productCatalogLockContention | chiama | src/product-catalog/main.go:443 | flags.ProductCatalogFailure |
| 4 | Recommendation service | flagd | flag recommendationCacheFailure | chiama | src/recommendation/src/main/java/oteldemo/recommendation/RecommendationService.java:96 | CACHE_FAILURE_FLAG |
| 5 | Ad service | flagd | flags adFailure, adHighCpu and adManualGc | chiama | src/ad/src/main/java/oteldemo/AdService.java:238 | AD_FAILURE |
| 6 | Shipping service | flagd | flag intlShippingSlowdown | chiama | src/shipping/src/shipping_service.rs:72 | intlShippingSlowdown |
| 7 | Payment service | flagd | flags paymentFailure and emitRawPii | chiama | src/payment/charge.js:38 | paymentFailure |
| 8 | Email service | flagd | flag emailMemoryLeak | chiama | src/email/email_server.rb:67 | emailMemoryLeak |
| 9 | Fraud detection | flagd | flags kafkaConsumerDead and kafkaQueueProblems | chiama | src/fraud-detection/src/main/kotlin/frauddetection/main.kt:67 | kafkaConsumerDead |
| 10 | Agent | flagd | flags aiRunawayAgent and aiSlowResponse | chiama | src/agent/src/agents/feature_flags.py:16 | FLAGD_HOST |
| 11 | Simulated HTTP users | flagd | flag loadGeneratorFloodHomepage, over OFREP | chiama | src/load-generator/locustfile.py:96 | OFREPProvider |
| 12 | Home | Frontend proxy | flag imageSlowLoad, from the browser | chiama | src/frontend/pages/_app.tsx:48 | flagservice |
| 13 | Frontend proxy | flagd | evaluation asked by the browser | chiama | src/frontend-proxy/envoy.tmpl.yaml:72 | cluster: flagservice |

### Request routing

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Frontend proxy, Frontend, flagd, Flagd UI, Load generator, Jaeger, Grafana, OpAMP server, Telemetry documentation, Chatbot, OpenTelemetry Collector, Image provider, Google Fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Frontend proxy | any HTTP request to the port ENVOY_PORT |

**Effects**

| node | what |
| --- | --- |
| Frontend | request delivered to the shop |
| Image provider | request delivered |
| flagd | request delivered |
| Flagd UI | request delivered |
| Load generator | request delivered |
| Jaeger | request delivered |
| Grafana | request delivered |
| OpAMP server | request delivered |
| Telemetry documentation | request delivered |
| Chatbot | request delivered |
| OpenTelemetry Collector | request delivered |
| Google Fonts | font loaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Frontend proxy | every request to port 8080 | chiama | src/frontend-proxy/envoy.tmpl.yaml:9 | port_value: ${ENVOY_PORT} |
| 2 | Frontend proxy | Frontend | requests with no known prefix | chiama | src/frontend-proxy/envoy.tmpl.yaml:96 | cluster: frontend |
| 3 | Frontend proxy | Image provider | requests to /images/ | chiama | src/frontend-proxy/envoy.tmpl.yaml:68 | cluster: image-provider |
| 4 | Frontend proxy | flagd | requests to /flagservice/ | chiama | src/frontend-proxy/envoy.tmpl.yaml:72 | cluster: flagservice |
| 5 | Frontend proxy | Flagd UI | requests to /feature | chiama | src/frontend-proxy/envoy.tmpl.yaml:78 | cluster: flagd-ui |
| 6 | Frontend proxy | Load generator | requests to /loadgen/ | chiama | src/frontend-proxy/envoy.tmpl.yaml:42 | cluster: loadgen |
| 7 | Frontend proxy | Jaeger | requests to /jaeger/ | chiama | src/frontend-proxy/envoy.tmpl.yaml:52 | cluster: jaeger |
| 8 | Frontend proxy | Grafana | requests to /grafana/ | chiama | src/frontend-proxy/envoy.tmpl.yaml:56 | cluster: grafana |
| 9 | Frontend proxy | OpAMP server | requests to /opamp/ | chiama | src/frontend-proxy/envoy.tmpl.yaml:60 | cluster: opamp |
| 10 | Frontend proxy | Telemetry documentation | requests to /telemetry/ | chiama | src/frontend-proxy/envoy.tmpl.yaml:65 | cluster: telemetry-docs |
| 11 | Frontend proxy | Chatbot | requests to /chatbot/ | chiama | src/frontend-proxy/envoy.tmpl.yaml:90 | cluster: chatbot |
| 12 | Frontend proxy | OpenTelemetry Collector | requests to /otlp-http/ | chiama | src/frontend-proxy/envoy.tmpl.yaml:46 | cluster: opentelemetry_collector_http |
| 13 | Browser | Google Fonts | request for the font stylesheet | usa | src/frontend/pages/_document.tsx:53 | fonts.googleapis.com/css2 |

### Synthetic traffic

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Simulated HTTP users, Simulated browser users, Simulated customers file, Frontend proxy, Products API, Recommendations API, Ads API, Cart API, Checkout API, Agent, Home, Cart and checkout |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Simulated HTTP users | start of Locust, which begins by itself with LOCUST_AUTOSTART |
| avvio di un processo | Simulated browser users | start of Locust with LOCUST_BROWSER_TRAFFIC_ENABLED |

**Effects**

| node | what |
| --- | --- |
| Checkout API | test orders |
| Products API | test reads |
| Recommendations API | test reads |
| Ads API | test reads |
| Cart API | test carts |
| Agent | test questions |
| Home | test browsing |
| Cart and checkout | test browsing |
| Frontend proxy | test requests |
| Simulated customers file | people read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Simulated HTTP users | Frontend proxy | request for the home, at the address LOCUST_HOST | chiama | src/load-generator/locustfile.py:153 | self.client.get( |
| 2 | Simulated HTTP users | Products API | id of a random product | chiama | src/load-generator/locustfile.py:160 | /api/products/ |
| 3 | Simulated HTTP users | Recommendations API | id of a random product | chiama | src/load-generator/locustfile.py:170 | /api/recommendations |
| 4 | Simulated HTTP users | Ads API | random category | chiama | src/load-generator/locustfile.py:180 | /api/data/ |
| 5 | Simulated HTTP users | Cart API | item to add | chiama | src/load-generator/locustfile.py:204 | /api/cart |
| 6 | Simulated customers file | Simulated HTTP users | fake person for the order | legge | src/load-generator/locustfile.py:127 | people.json |
| 7 | Simulated HTTP users | Checkout API | order of a fake person | chiama | src/load-generator/locustfile.py:213 | /api/checkout |
| 8 | Simulated HTTP users | Agent | test question | chiama | src/load-generator/locustfile.py:245 | /prompt |
| 9 | Simulated browser users | Cart and checkout | opening of the page and change of the currency | attiva | src/load-generator/locustfile.py:278 | /cart |
| 10 | Simulated browser users | Home | opening of the page and click on a product | attiva | src/load-generator/locustfile.py:299 | page.goto( |

### Telemetry collection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Checkout service, Cart service, Frontend, Home, Products (app), Frontend proxy, OpenTelemetry Collector, Jaeger, Prometheus, OpenSearch, Database astronomy_db, Valkey cart store, Orders queue, Image provider, Ad service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OpenTelemetry Collector | OTLP receiver, gRPC and HTTP |
| orario | OpenTelemetry Collector | periodic collection of the receivers' metrics |

**Effects**

| node | what |
| --- | --- |
| Jaeger | traces stored |
| Prometheus | metrics stored |
| OpenSearch | logs stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Checkout service | OpenTelemetry Collector | traces, metrics and logs over OTLP | trasferisce | compose.yaml:144 | OTEL_EXPORTER_OTLP_ENDPOINT=http://${OTEL_COLLECTOR_HOST} |
| 2 | Cart service | OpenTelemetry Collector | traces, metrics and logs over OTLP | trasferisce | compose.yaml:102 | OTEL_EXPORTER_OTLP_ENDPOINT |
| 3 | Frontend | OpenTelemetry Collector | traces, metrics and logs of the server side | trasferisce | compose.yaml:280 | OTEL_EXPORTER_OTLP_ENDPOINT |
| 4 | Home | Frontend proxy | traces of the browser | trasferisce | src/frontend/utils/telemetry/FrontendTracer.ts:37 | OTLPTraceExporter |
| 5 | Products (app) | Frontend proxy | traces of the app | trasferisce | src/react-native-app/hooks/useTracer.ts:68 | /otlp-http/v1/traces |
| 6 | Frontend proxy | OpenTelemetry Collector | traces of browser and app, from /otlp-http/ | trasferisce | src/frontend-proxy/envoy.tmpl.yaml:46 | cluster: opentelemetry_collector_http |
| 7 | Database astronomy_db | OpenTelemetry Collector | metrics and logs of PostgreSQL | legge | src/otel-collector/otelcol-config.yml:54 | POSTGRES_HOST |
| 8 | Valkey cart store | OpenTelemetry Collector | metrics of Valkey | legge | src/otel-collector/otelcol-config.yml:50 | valkey-cart:6379 |
| 9 | Orders queue | OpenTelemetry Collector | metrics of Kafka | legge | src/otel-collector/otelcol-config-full.yml:16 | brokers |
| 10 | Image provider | OpenTelemetry Collector | status of nginx | legge | src/otel-collector/otelcol-config.yml:30 | /status |
| 11 | Ad service | OpenTelemetry Collector | Prometheus metrics of the service | legge | src/otel-collector/otelcol-config.yml:89 | AD_PROMETHEUS_PORT |
| 12 | OpenTelemetry Collector | Jaeger | traces | trasferisce | src/otel-collector/otelcol-config-observability.yml:21 | jaeger:4317 |
| 13 | OpenTelemetry Collector | Prometheus | metrics | trasferisce | src/otel-collector/otelcol-config-observability.yml:27 | prometheus:9090/api/v1/otlp |
| 14 | OpenTelemetry Collector | OpenSearch | logs | trasferisce | src/otel-collector/otelcol-config-observability.yml:36 | opensearch:9200 |

### Trace, metric and log viewing

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Operator, Grafana, Jaeger, Prometheus, OpenSearch, Telemetry documentation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Grafana | opening of a dashboard under /grafana/ |
| controllo dell'interfaccia | Jaeger | search under /jaeger/ui |
| controllo dell'interfaccia | Telemetry documentation | opening of /telemetry/ |

**Effects**

| node | what |
| --- | --- |
| Grafana | metrics, traces and logs shown |
| Jaeger | trace shown |
| Telemetry documentation | documentation page shown |
| Prometheus | metrics read |
| OpenSearch | logs read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Grafana | opening of the dashboards | attiva | Makefile:319 | for the Grafana UI |
| 2 | Prometheus | Grafana | metrics | legge | src/grafana/provisioning/datasources/default.yaml:11 | http://prometheus:9090 |
| 3 | Jaeger | Grafana | traces | legge | src/grafana/provisioning/datasources/jaeger.yaml:11 | http://jaeger:16686/jaeger/ui |
| 4 | OpenSearch | Grafana | logs | legge | src/grafana/provisioning/datasources/opensearch.yaml:10 | http://opensearch:9200/ |
| 5 | Operator | Jaeger | search for a trace | attiva | Makefile:318 | for the Jaeger UI |
| 6 | Prometheus | Jaeger | span metrics | legge | src/jaeger/config.yml:47 | PROMETHEUS_ADDR |
| 7 | Operator | Telemetry documentation | reading of the telemetry of a service | attiva | Makefile:322 | Weaver generated telemetry documentation |

### OpAMP server connection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Cart service, Product catalog, Chatbot, OpenTelemetry Collector, OpAMP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Cart service | start with OPAMP_SERVER_ENDPOINT set |
| avvio di un processo | Product catalog | start with OPAMP_SERVER_ENDPOINT set |
| avvio di un processo | Chatbot | start with OPAMP_SERVER_ENDPOINT set |
| avvio di un processo | OpenTelemetry Collector | start with the opamp extension |

**Effects**

| node | what |
| --- | --- |
| OpAMP server | agents listed in the interface under /opamp |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cart service | OpAMP server | identity and state of the agent | chiama | src/cart/src/Program.cs:107 | OpAmpClientSetup.StartAsync |
| 2 | Product catalog | OpAMP server | identity and state of the agent | chiama | src/product-catalog/opamp.go:79 | opAMPServerEndpointEnv |
| 3 | Chatbot | OpAMP server | identity and state of the agent | chiama | src/chatbot/src/opamp.py:136 | OPAMP_SERVER_ENDPOINT_ENV |
| 4 | OpenTelemetry Collector | OpAMP server | state of the collector | chiama | src/otel-collector/otelcol-config-observability.yml:50 | wss://opamp-server:4320/v1/opamp |

### Catalog lock contention simulation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Lock contention simulation, flagd, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Lock contention simulation | every ten seconds |

**Effects**

| node | what |
| --- | --- |
| Product | table locked for the length of the transaction |
| flagd | flag read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Lock contention simulation | flagd | flag productCatalogLockContention | chiama | src/product-catalog/main.go:456 | flags.ProductCatalogLockContention |
| 2 | Lock contention simulation | Product | exclusive lock of the table | usa | src/product-catalog/main.go:475 | LOCK TABLE catalog.products |

### Image build and publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, GitHub Actions, GitHub Container Registry, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | published release, or push to main |
| orario | GitHub Actions | every night, cron 0 0 * * * |

**Effects**

| node | what |
| --- | --- |
| GitHub Container Registry | images published |
| Docker Hub | images published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | GitHub Actions | published release | attiva | .github/workflows/release.yml:6 | release: |
| 2 | GitHub Actions | GitHub Container Registry | one image per Dockerfile, tagged with the version and latest | trasferisce | .github/workflows/component-build-images.yml:306 | inputs.ghcr_repo |
| 3 | GitHub Actions | Docker Hub | the same images | trasferisce | .github/workflows/component-build-images.yml:304 | inputs.dockerhub_repo |

### Protobuf code generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, GitHub Actions, Checkout service, Product catalog, Currency service, Frontend |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | make docker-generate-protobuf |
| evento del repository | GitHub Actions | job protobufcheck of the build workflow |

**Effects**

| node | what |
| --- | --- |
| Checkout service | genproto generated again |
| Product catalog | genproto generated again |
| Currency service | build/generated generated again |
| Frontend | protos/demo.ts generated again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Checkout service | Go code generated from demo.proto | scrive | docker-gen-proto.sh:43 | gen_proto_go checkout |
| 2 | Maintainer | Currency service | C++ code generated from demo.proto | scrive | docker-gen-proto.sh:44 | gen_proto_cpp currency |
| 3 | Maintainer | Frontend | TypeScript code generated from demo.proto | scrive | docker-gen-proto.sh:46 | gen_proto_ts frontend |
| 4 | Maintainer | Product catalog | Go code generated from demo.proto | scrive | docker-gen-proto.sh:48 | gen_proto_go product-catalog |
| 5 | GitHub Actions | Checkout service | check that the generated code is up to date | usa | .github/workflows/component-build-images.yml:53 | make clean docker-generate-protobuf |

### Telemetry tests of the demo

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, Telemetry tests, Frontend proxy, Jaeger, Prometheus, OpenSearch, OpenTelemetry Collector, Agent, MCP server, Chatbot |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | approved review, pull request of dependabot, push to main |
| comando | Telemetry tests | make run-telemetry-tests, -minimal or -agentic |

**Effects**

| node | what |
| --- | --- |
| Telemetry tests | outcome of the tests on traces, metrics and logs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Telemetry tests | start of the demo and of the suite | attiva | .github/workflows/run-telemetry-tests.yml:164 | make run-telemetry-tests |
| 2 | Telemetry tests | Frontend proxy | test cart and order | chiama | test/telemetry/conftest.py:232 | /api/checkout |
| 3 | Jaeger | Telemetry tests | services and traces | legge | test/telemetry/conftest.py:30 | /jaeger/ui/api/v3/services |
| 4 | Prometheus | Telemetry tests | metrics per service | legge | test/telemetry/conftest.py:52 | PROMETHEUS_URL |
| 5 | OpenSearch | Telemetry tests | count of the logs per service | legge | test/telemetry/conftest.py:139 | otel-logs |
| 6 | Telemetry tests | OpenTelemetry Collector | connection to the gRPC port | chiama | test/telemetry/test_collector.py:14 | socket.create_connection |
| 7 | Telemetry tests | Agent | test question | chiama | test/telemetry/conftest.py:309 | /prompt |
| 8 | Telemetry tests | MCP server | test MCP session | chiama | test/telemetry/conftest.py:337 | /mcp |
| 9 | Telemetry tests | Chatbot | test message | chiama | test/telemetry/conftest.py:377 | /gradio_api/call/respond |

### Mobile app build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, Mobile app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | change under src/react-native-app in a pull request or on main |

**Effects**

| node | what |
| --- | --- |
| Mobile app | reactnativeapp.apk and a build for the iOS simulator |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Mobile app | source of the app to build for Android | usa | .github/workflows/react-native-build.yml:27 | make build-react-native-android |
| 2 | GitHub Actions | Mobile app | source of the app to build for iOS Simulator | usa | .github/workflows/react-native-build.yml:75 | xcodebuild |

### Telemetry schema check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, Telemetry documentation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions | push to main or pull request |

**Effects**

| node | what |
| --- | --- |
| Telemetry documentation | schema accepted or refused |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Telemetry documentation | schema telemetry-schema to verify with Weaver | usa | .github/workflows/checks.yml:165 | registry check |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| go-module | internal/tools | internal/tools/go.mod |
| dotnet-project | src/accounting | src/accounting/Accounting.csproj |
| gradle-project | src/ad | src/ad/build.gradle |
| python-project | src/agent | src/agent/requirements.in |
| dotnet-project | src/cart/src | src/cart/src/cart.csproj |
| dotnet-project | src/cart/tests | src/cart/tests/cart.tests.csproj |
| python-project | src/chatbot | src/chatbot/requirements.in |
| go-module | src/checkout | src/checkout/go.mod |
| cmake-target | src/currency | src/currency/CMakeLists.txt |
| cmake-target | src/currency/genproto | src/currency/genproto/CMakeLists.txt |
| bundler-project | src/email | src/email/Gemfile |
| mix-project | src/flagd-ui | src/flagd-ui/mix.exs |
| gradle-project | src/fraud-detection | src/fraud-detection/build.gradle.kts |
| npm-package | src/frontend | src/frontend/package.json |
| python-project | src/load-generator | src/load-generator/requirements.in |
| python-project | src/mcp | src/mcp/requirements.in |
| npm-package | src/payment | src/payment/package.json |
| go-module | src/product-catalog | src/product-catalog/go.mod |
| composer-package | src/quote | src/quote/composer.json |
| npm-package | src/react-native-app | src/react-native-app/package.json |
| bundler-project | src/react-native-app | src/react-native-app/Gemfile |
| gradle-project | src/recommendation | src/recommendation/build.gradle |
| cargo-crate | src/shipping | src/shipping/Cargo.toml |
| python-project | src/telemetry-docs | src/telemetry-docs/requirements.in |
| python-project | test/telemetry | test/telemetry/requirements.in |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| opentelemetry-demo |  | . | npm | package.json | package-lock.json |  |  | markdownlint, docker compose, make | no | Repository root: the Makefile, the Compose files and the Markdown lint dependency that build, start and test the whole demo. |
| github.com/open-telemetry/opentelemetry-specification/internal/tools |  | internal/tools | go | internal/tools/go.mod | internal/tools/go.sum | go, python | `[{"tool": "go", "version": "1.12", "declared_in": "internal/tools/go.mod"}, {"tool": "go", "version": "1.27.1", "declared_in": ".github/workflows/checks.yml:143"}]` | misspell, addlicense | no | Go module that pins the lint tools misspell and addlicense, beside two Python repository checks. |
| Accounting | worker | src/accounting | dotnet | src/accounting/Accounting.csproj |  | csharp | `[{"tool": "dotnet", "version": "10.0.403", "declared_in": "src/accounting/Dockerfile:4"}, {"tool": "dotnet", "version": "10.0.14", "declared_in": "src/accounting/Dockerfile:24"}, {"tool": "dotnet", "version": "net10.0", "declared_in": "src/accounting/Accounting.csproj:5"}]` | efcore, npgsql, confluent kafka, protobuf, opentelemetry | yes | Accounting service: consumes new orders from a Kafka topic and stores them in PostgreSQL. |
|  | service | src/ad | gradle | src/ad/build.gradle |  | java | `[{"tool": "java", "version": "24.0.2_12", "declared_in": "src/ad/Dockerfile:5"}, {"tool": "java", "version": "21.0", "declared_in": "src/ad/.java-version"}, {"tool": "java", "version": "21", "declared_in": "src/ad/build.gradle:30"}, {"tool": "gradle", "version": "9.9.0", "declared_in": "src/ad/gradle/wrapper/gradle-wrapper.properties"}]` | grpc, protobuf, openfeature, opentelemetry, log4j, prometheus | yes | Ad service: a gRPC server that returns advertisements for the given context keys. |
|  | service | src/agent | pip | src/agent/requirements.in | src/agent/requirements.txt | python | `[{"tool": "python", "version": "3.14", "declared_in": "src/agent/Dockerfile:4"}]` | fastapi, uvicorn, langchain, langgraph, mcp, fastmcp, httpx, python-dotenv, pydantic, traceloop, vcrpy, openfeature, opentelemetry | yes | Agent service: a FastAPI endpoint that routes user prompts through a LangGraph ReAct agent with shop or MCP tools. |
| cart | service | src/cart/src | dotnet | src/cart/src/cart.csproj |  | csharp | `[{"tool": "dotnet", "version": "10.0.403", "declared_in": "src/cart/src/Dockerfile:18"}, {"tool": "dotnet", "version": "10.0.12", "declared_in": "src/cart/src/Dockerfile:45"}, {"tool": "dotnet", "version": "net10.0", "declared_in": "src/cart/src/cart.csproj:4"}]` | aspnetcore, grpc, protobuf, stackexchange redis, openfeature, opentelemetry, opamp | yes | Cart service: a gRPC server that stores user shopping carts in Valkey. |
| cart.tests |  | src/cart/tests | dotnet | src/cart/tests/cart.tests.csproj |  | csharp | `[{"tool": "dotnet", "version": "net10.0", "declared_in": "src/cart/tests/cart.tests.csproj:4"}]` | xunit, aspnetcore testhost, grpc | no | xUnit tests of the cart service. |
|  | web | src/chatbot | pip | src/chatbot/requirements.in | src/chatbot/requirements.txt | python | `[{"tool": "python", "version": "3.14", "declared_in": "src/chatbot/Dockerfile:4"}]` | gradio, fastapi, requests, httpx, python-dotenv, websocket-client, opentelemetry, opamp | yes | Chatbot service: a Gradio chat interface in the browser that forwards user messages to the agent service. |
| github.com/open-telemetry/opentelemetry-demo/src/checkout | service | src/checkout | go | src/checkout/go.mod | src/checkout/go.sum | go | `[{"tool": "go", "version": "1.26.0", "declared_in": "src/checkout/go.mod"}, {"tool": "go", "version": "1.27.3", "declared_in": "src/checkout/Dockerfile:5"}]` | grpc, protobuf, sarama, openfeature, opentelemetry | yes | Checkout service: a gRPC server that places an order through the other services and publishes it to Kafka. |
| currency | service | src/currency | cmake | src/currency/CMakeLists.txt |  | cpp, cmake | `[{"tool": "cmake", "version": "3.26", "declared_in": "src/currency/CMakeLists.txt"}]` | grpc, protobuf, opentelemetry-cpp | yes | Currency service: a C++ gRPC server that converts an amount from one currency to another. |
| demo-proto | library | src/currency/genproto | cmake | src/currency/genproto/CMakeLists.txt |  | cmake, protobuf | `[{"tool": "cmake", "version": "3.26", "declared_in": "src/currency/genproto/CMakeLists.txt"}]` | grpc, protobuf | no | Static library of the C++ code generated from demo.proto, linked into the currency service. |
|  | service | src/email | bundler | src/email/Gemfile | src/email/Gemfile.lock | ruby, erb | `[{"tool": "ruby", "version": "4.0.5", "declared_in": "src/email/Dockerfile:5"}]` | sinatra, puma, pony, protobuf, openfeature, opentelemetry | yes | Email service: a Sinatra server that renders the order confirmation email as a log message. |
| flagd_ui | web | src/flagd-ui | mix | src/flagd-ui/mix.exs | src/flagd-ui/mix.lock | elixir, heex, javascript, css | `[{"tool": "elixir", "version": "1.20.1", "declared_in": "src/flagd-ui/Dockerfile:17"}, {"tool": "erlang", "version": "28.5", "declared_in": "src/flagd-ui/Dockerfile:17"}, {"tool": "elixir", "version": "~> 1.20", "declared_in": "src/flagd-ui/mix.exs"}]` | phoenix, phoenix liveview, bandit, tailwind, esbuild, daisyui, jason, gettext, swoosh, opentelemetry | yes | Phoenix LiveView interface to configure the feature flags of the flagd service. |
|  | worker | src/fraud-detection | gradle | src/fraud-detection/build.gradle.kts |  | kotlin | `[{"tool": "gradle", "version": "9.8.2", "declared_in": "src/fraud-detection/Dockerfile:5"}, {"tool": "java", "version": "17", "declared_in": "src/fraud-detection/Dockerfile:5"}, {"tool": "java", "version": "17", "declared_in": "src/fraud-detection/build.gradle.kts:74"}, {"tool": "gradle", "version": "9.9.0", "declared_in": "src/fraud-detection/gradle/wrapper/gradle-wrapper.properties"}]` | kafka clients, grpc, protobuf, openfeature, opentelemetry, shadow jar, log4j | yes | Fraud detection service: consumes new orders from a Kafka topic and reports the ones suspected of fraud. |
| frontend | web | src/frontend | npm | src/frontend/package.json | src/frontend/package-lock.json | typescript, tsx, javascript, css | `[{"tool": "node", "version": "26.12.1", "declared_in": "src/frontend/Dockerfile:4"}, {"tool": "node", "version": "24", "declared_in": "src/frontend/Dockerfile:45"}, {"tool": "cypress", "version": "16.2.1", "declared_in": "src/frontend/Dockerfile.cypress:1"}]` | nextjs, react, grpc-js, ts-proto, styled-components, tanstack query, openfeature, opentelemetry, pino, cypress | yes | Next.js web store of the demo, with the API routes that connect the browser to the backend services. |
|  | worker | src/load-generator | pip | src/load-generator/requirements.in | src/load-generator/requirements.txt | python | `[{"tool": "python", "version": "3.15.0", "declared_in": "src/load-generator/Dockerfile:5"}]` | locust, flask, playwright, openfeature, opentelemetry | yes | Load generator: Locust users that send simulated HTTP and browser traffic to the demo. |
|  | service | src/mcp | pip | src/mcp/requirements.in | src/mcp/requirements.txt | python | `[{"tool": "python", "version": "3.14", "declared_in": "src/mcp/Dockerfile:4"}]` | fastmcp, mcp, fastapi, langchain, traceloop, httpx, requests, python-dotenv, opentelemetry | yes | MCP service: a FastMCP server that exposes the shop's tools over the Model Context Protocol. |
| payment | service | src/payment | npm | src/payment/package.json | src/payment/package-lock.json | javascript | `[{"tool": "node", "version": "26.12.1", "declared_in": "src/payment/Dockerfile:9"}, {"tool": "node", "version": "24", "declared_in": "src/payment/Dockerfile:20"}]` | grpc-js, proto-loader, openfeature, opentelemetry, pino, simple-card-validator | yes | Payment service: a Node.js gRPC server that validates and charges a payment. |
| github.com/opentelemetry/opentelemetry-demo/src/product-catalog | service | src/product-catalog | go | src/product-catalog/go.mod | src/product-catalog/go.sum | go | `[{"tool": "go", "version": "1.26.0", "declared_in": "src/product-catalog/go.mod"}, {"tool": "go", "version": "1.27.3", "declared_in": "src/product-catalog/Dockerfile:5"}]` | grpc, protobuf, otelsql, postgresql, openfeature, opentelemetry, opamp | yes | Product catalog service: a gRPC server that lists, gets and searches the products. |
| openteletry-demo/quote | service | src/quote | composer | src/quote/composer.json |  | php | `[{"tool": "php", "version": "8.5.12", "declared_in": "src/quote/Dockerfile:21"}, {"tool": "composer", "version": "2.11.1", "declared_in": "src/quote/Dockerfile:7"}, {"tool": "php", "version": ">= 8.5", "declared_in": "src/quote/composer.json"}]` | slim, reactphp http, php-di, guzzle, monolog, opentelemetry | yes | Quote service: a PHP HTTP server that calculates the shipping cost from the number of items. |
| react-native-app | android | src/react-native-app | npm | src/react-native-app/package.json | src/react-native-app/package-lock.json | typescript, tsx, javascript | `[{"tool": "node", "version": "24", "declared_in": ".github/workflows/react-native-build.yml:50"}, {"tool": "npm", "version": "11", "declared_in": "src/react-native-app/android.Dockerfile:20"}]` | expojs, react native, expo router, tanstack query, react-hook-form, async storage, ts-proto, opentelemetry | yes | Expo React Native app of the shop, taken from the web frontend. |
|  |  | src/react-native-app | bundler | src/react-native-app/Gemfile | src/react-native-app/Gemfile.lock |  | `[{"tool": "ruby", "version": "4.0.5", "declared_in": "src/react-native-app/.ruby-version"}]` | cocoapods | no | Gemfile that brings CocoaPods for the iOS build of the React Native app. |
|  | service | src/recommendation | gradle | src/recommendation/build.gradle |  | java | `[{"tool": "java", "version": "24.0.2_12", "declared_in": "src/recommendation/Dockerfile:5"}, {"tool": "java", "version": "21", "declared_in": "src/recommendation/build.gradle:29"}, {"tool": "gradle", "version": "9.9.0", "declared_in": "src/recommendation/gradle/wrapper/gradle-wrapper.properties"}]` | spring boot, spring grpc, protobuf, openfeature, opentelemetry, junit | yes | Recommendation service: a Spring Boot gRPC server that recommends other products for the selected one. |
|  | library | src/shared |  |  |  | python |  | httpx, opentelemetry | no | Python tools of the shop (products, cart, checkout) copied into the agent and MCP images. |
| shipping | service | src/shipping | cargo | src/shipping/Cargo.toml | src/shipping/Cargo.lock | rust | `[{"tool": "rust", "version": "1.99.1", "declared_in": "src/shipping/Dockerfile:5"}]` | actixweb, awc, tonic, serde, tracing, openfeature, opentelemetry | yes | Shipping service: an Actix HTTP server that asks quote for the price and gives tracking ids. |
|  | web | src/telemetry-docs | pip | src/telemetry-docs/requirements.in | src/telemetry-docs/requirements.txt | jinja, yaml | `[{"tool": "python", "version": "3.15.0", "declared_in": "src/telemetry-docs/Dockerfile:28"}, {"tool": "weaver", "version": "0.28.0", "declared_in": "src/telemetry-docs/Dockerfile:7"}]` | mkdocs, weaver, nginx | yes | Documentation site of the demo's telemetry schema, generated with Weaver and MkDocs and served by nginx. |
|  |  | test/telemetry | pip | test/telemetry/requirements.in | test/telemetry/requirements.txt | python | `[{"tool": "python", "version": "3.12", "declared_in": "test/telemetry/Dockerfile:4"}]` | pytest, requests | no | Pytest suite that checks each service sends the expected telemetry to the backends. |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| grpc | frontend | src/ad | compose.yaml:273 | src/frontend/gateways/rpc/Ad.gateway.ts:9 | AD_ADDR |
| grpc | frontend | cart | compose.yaml:274 | src/frontend/gateways/rpc/Cart.gateway.ts:9 | CART_ADDR |
| grpc | frontend | github.com/open-telemetry/opentelemetry-demo/src/checkout | compose.yaml:275 | src/frontend/gateways/rpc/Checkout.gateway.ts:9 | CHECKOUT_ADDR |
| grpc | frontend | currency | compose.yaml:276 | src/frontend/gateways/rpc/Currency.gateway.ts:9 | CURRENCY_ADDR |
| grpc | frontend | github.com/opentelemetry/opentelemetry-demo/src/product-catalog | compose.yaml:277 | src/frontend/gateways/rpc/ProductCatalog.gateway.ts:9 | PRODUCT_CATALOG_ADDR |
| grpc | frontend | src/recommendation | compose.yaml:278 | src/frontend/gateways/rpc/Recommendations.gateway.ts:9 | RECOMMENDATION_ADDR |
| http | frontend | shipping | compose.yaml:279 | src/frontend/gateways/http/Shipping.gateway.ts:31 | SHIPPING_ADDR |
| grpc | github.com/open-telemetry/opentelemetry-demo/src/checkout | cart | compose.yaml:137 | src/checkout/main.go:230 | CART_ADDR |
| grpc | github.com/open-telemetry/opentelemetry-demo/src/checkout | currency | compose.yaml:138 | src/checkout/main.go:235 | CURRENCY_ADDR |
| http | github.com/open-telemetry/opentelemetry-demo/src/checkout | src/email | compose.yaml:139 | src/checkout/main.go:604 | EMAIL_ADDR |
| grpc | github.com/open-telemetry/opentelemetry-demo/src/checkout | payment | compose.yaml:140 | src/checkout/main.go:245 | PAYMENT_ADDR |
| grpc | github.com/open-telemetry/opentelemetry-demo/src/checkout | github.com/opentelemetry/opentelemetry-demo/src/product-catalog | compose.yaml:141 | src/checkout/main.go:225 | PRODUCT_CATALOG_ADDR |
| http | github.com/open-telemetry/opentelemetry-demo/src/checkout | shipping | compose.yaml:142 | src/checkout/main.go:494 | SHIPPING_ADDR |
| queue | github.com/open-telemetry/opentelemetry-demo/src/checkout | Accounting | compose.full.yaml:132, compose.full.yaml:26 | src/checkout/main.go:672 | Kafka topic KAFKA_TOPIC (orders), message oteldemo.OrderResult |
| queue | github.com/open-telemetry/opentelemetry-demo/src/checkout | src/fraud-detection | compose.full.yaml:132, compose.full.yaml:65 | src/checkout/main.go:672 | Kafka topic KAFKA_TOPIC (orders), message oteldemo.OrderResult |
| http | shipping | openteletry-demo/quote | compose.yaml:671 | src/shipping/src/shipping_service/quote.rs:69 | QUOTE_ADDR |
| grpc | src/recommendation | github.com/opentelemetry/opentelemetry-demo/src/product-catalog | src/recommendation/src/main/resources/application.yaml:13, compose.yaml:624 | src/recommendation/src/main/java/oteldemo/recommendation/RecommendationService.java:163 | PRODUCT_CATALOG_ADDR |
| http | react-native-app | frontend | src/react-native-app/utils/Settings.ts:14, src/frontend-proxy/envoy.tmpl.yaml:95 | src/react-native-app/utils/Request.ts:26 | frontend proxy URL (AsyncStorage frontend_proxy_url, or localhost and EXPO_PUBLIC_FRONTEND_PROXY_PORT), then the proxy's catch-all route |
| http | src/load-generator | frontend | compose.yaml:440, src/frontend-proxy/envoy.tmpl.yaml:95 | src/load-generator/locustfile.py:160 | LOCUST_HOST (the frontend proxy), then the proxy's catch-all route |
| http | src/load-generator | src/agent | compose.agent.yaml:146, compose.agent.yaml:147 | src/load-generator/locustfile.py:245 | AGENT_ENDPOINT and AGENT_PORT |
| http | src/chatbot | src/agent | compose.agent.yaml:115, compose.agent.yaml:116 | src/chatbot/src/chat_interface/chat_interface.py:50 | AGENT_ENDPOINT and AGENT_PORT |
| mcp over http | src/agent | src/mcp | compose.agent.yaml:34, compose.agent.yaml:35, compose.agent.yaml:36 | src/agent/src/agents/agents.py:45 | MCP_ENDPOINT and MCP_PORT, when MCP_ENABLED is True |
| files | src/agent | src/shared | src/agent/Dockerfile:19 | src/agent/src/agents/agents.py:20 | tools.py copied into src/agents by the Dockerfile |
| files | src/mcp | src/shared | src/mcp/Dockerfile:19 | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:10 | tools.py copied into src/mcp_server by the Dockerfile |
| http | src/shared | frontend | compose.agent.yaml:46, compose.agent.yaml:87 | src/shared/tools.py:16 | APPLICATION_ENDPOINT |
| project reference | cart.tests | cart | src/cart/cart.slnx | src/cart/tests/cart.tests.csproj:19 | ProjectReference |
| cmake target | currency | demo-proto | src/currency/genproto/CMakeLists.txt | src/currency/CMakeLists.txt | add_subdirectory and target_link_libraries |
| http | test/telemetry | frontend | test/telemetry/conftest.py:81 | test/telemetry/conftest.py:224 | FRONTEND_PROXY_URL, then the proxy's catch-all route |
| http | test/telemetry | src/agent | test/telemetry/conftest.py:63 | test/telemetry/conftest.py:309 | AGENT_ENDPOINT and AGENT_PORT |
| mcp over http | test/telemetry | src/mcp | test/telemetry/conftest.py:67 | test/telemetry/conftest.py:337 | MCP_ENDPOINT and MCP_PORT |
| http | test/telemetry | src/chatbot | test/telemetry/conftest.py:71 | test/telemetry/conftest.py:377 | CHATBOT_HOST and CHATBOT_PORT |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | compose.yaml:797, src/postgresql/init.sql, compose.yaml:548, compose.full.yaml:33 | postgresql | src/product-catalog/main.go::initDatabase, src/accounting/Consumer.cs::DBContext, src/otel-collector/otelcol-config.yml:53 |
|  | database | compose.yaml:821, compose.yaml:99 | valkey | src/cart/src/cartstore/ValkeyCartStore.cs::ValkeyCartStore, src/otel-collector/otelcol-config.yml:49 |
| Apache Kafka | coda | src/kafka/Dockerfile:5, compose.full.yaml:89 | apache_kafka | src/checkout/kafka/producer.go::CreateKafkaProducer, src/accounting/Consumer.cs::Consumer, src/fraud-detection/src/main/kotlin/frauddetection/main.kt::main, src/otel-collector/otelcol-config-full.yml:11 |
|  | servizio o API | compose.yaml:702, src/flagd/demo.flagd.json | flagd | src/checkout/main.go::main, src/product-catalog/main.go::main, src/cart/src/Program.cs, src/ad/src/main/java/oteldemo/AdService.java::AdService, src/recommendation/src/main/java/oteldemo/recommendation/FeatureFlagConfiguration.java::FeatureFlagConfiguration, src/fraud-detection/src/main/kotlin/frauddetection/main.kt::main, src/payment/charge.js, src/email/email_server.rb, src/shipping/src/main.rs::main, src/agent/src/agents/feature_flags.py::init_feature_flags, src/load-generator/locustfile.py, src/frontend/pages/_app.tsx, src/flagd-ui/lib/flagd_ui/storage.ex::write_state |
| OpenTelemetry Collector | servizio o API | compose.yaml:847, src/otel-collector/otelcol-config.yml, src/otel-collector/otelcol-config-full.yml, src/otel-collector/otelcol-config-observability.yml, src/otel-collector/otelcol-config-extras.yml | otel-collector | src/frontend/utils/telemetry/Instrumentation.js, src/frontend/utils/telemetry/FrontendTracer.ts, src/react-native-app/hooks/useTracer.ts, src/checkout/main.go::initTracerProvider, src/product-catalog/main.go, src/shipping/src/telemetry_conf.rs, src/chatbot/run.py::_configure_telemetry, src/quote/public/index.php, src/currency/src/tracer_common.h |
|  | gateway | src/frontend-proxy/Dockerfile:4, src/frontend-proxy/envoy.tmpl.yaml, compose.yaml:323 | envoy | src/react-native-app/utils/Request.ts, src/load-generator/locustfile.py, test/telemetry/conftest.py |
|  | servizio o API | src/image-provider/Dockerfile:4, src/image-provider/nginx.conf.template, src/telemetry-docs/Dockerfile:43, src/telemetry-docs/nginx.conf.template | nginx | src/frontend/components/ProductCard/ProductCard.tsx, src/react-native-app/components/ProductCard/ProductCard.tsx |
|  | servizio o API | compose.observability.yaml:14, src/jaeger/config.yml, src/jaeger/ui-config.json | jaeger | src/otel-collector/otelcol-config-observability.yml:20, src/grafana/provisioning/datasources/jaeger.yaml, test/telemetry/conftest.py |
|  | database | compose.observability.yaml:66, src/prometheus/prometheus-config.yaml | prometheus | src/otel-collector/otelcol-config-observability.yml:26, src/grafana/provisioning/datasources/default.yaml, src/jaeger/config.yml:47, test/telemetry/conftest.py |
|  | database | compose.observability.yaml:95, src/opensearch/Dockerfile:5 | opensearch | src/otel-collector/otelcol-config-observability.yml:32, src/grafana/provisioning/datasources/opensearch.yaml, test/telemetry/conftest.py |
|  | applicazione | compose.observability.yaml:44, src/grafana/grafana.ini, src/grafana/provisioning | grafana |  |
| OpAMP server | servizio o API | compose.observability.yaml:142, src/opamp-server/Dockerfile |  | src/cart/src/OpAmpClientSetup.cs, src/product-catalog/opamp.go::startOpAMPClient, src/chatbot/src/opamp.py::start_opamp_agent, src/otel-collector/otelcol-config-observability.yml:47 |
| OpenTelemetry eBPF Profiler | servizio o API | compose.profiling.yaml:11, src/otel-collector/otelcol-ebpf-profiling.yml | otel-ebpf-profiler |  |
| Firepit | servizio o API | compose.profiling.yaml:32 | firepit | src/otel-collector/otelcol-config-observability.yml:41, src/frontend-proxy/envoy.tmpl.yaml:85 |
|  | servizio o API | src/agent/requirements.in, compose.agent.yaml:39 | openai | src/agent/src/agents/llm.py::ChatLLM |
|  | servizio o API | compose.yaml, compose.full.yaml, compose.observability.yaml, compose.agent.yaml, compose.profiling.yaml, compose.tests.yaml, compose.extras.yaml, Makefile:16 | docker | src/otel-collector/otelcol-config.yml:32 |
|  | servizio o API | .github/workflows | github.actions |  |
| GitHub Container Registry | servizio o API | .github/workflows/component-build-images.yml:269, .github/workflows/component-build-images.yml:31 |  |  |
| Docker Hub | servizio o API | .github/workflows/component-build-images.yml:273 | docker-hub |  |
| Google Fonts | servizio o API | src/frontend/pages/_document.tsx:53 |  | src/frontend/pages/_document.tsx::MyDocument |
|  | servizio o API | .github/workflows/fossa.yml | fossa |  |
|  | servizio o API | .github/workflows/codeql-analysis.yml | github.codeql |  |
|  | servizio o API | .github/dependabot.yml, .github/workflows/dependabot-auto-update-protobuf-diff.yml | dependabot |  |

## 9. Entry points

### route

| kind | module | method | path | literal | handler | at |
| --- | --- | --- | --- | --- | --- | --- |
|  | frontend | GET | /api/cart | 'GET' | src/frontend/pages/api/cart.ts::handler | src/frontend/pages/api/cart.ts:15 |
|  | frontend | POST | /api/cart | 'POST' | src/frontend/pages/api/cart.ts::handler | src/frontend/pages/api/cart.ts:34 |
|  | frontend | DELETE | /api/cart | 'DELETE' | src/frontend/pages/api/cart.ts::handler | src/frontend/pages/api/cart.ts:43 |
|  | frontend | POST | /api/checkout | 'POST' | src/frontend/pages/api/checkout.ts::handler | src/frontend/pages/api/checkout.ts:22 |
|  | frontend | GET | /api/currency | 'GET' | src/frontend/pages/api/currency.ts::handler | src/frontend/pages/api/currency.ts:13 |
|  | frontend | GET | /api/data | 'GET' | src/frontend/pages/api/data.ts::handler | src/frontend/pages/api/data.ts:13 |
|  | frontend | GET | /api/products | 'GET' | src/frontend/pages/api/products/index.ts::handler | src/frontend/pages/api/products/index.ts:13 |
|  | frontend | GET | /api/products/[productId] | 'GET' | src/frontend/pages/api/products/[productId]/index.ts::handler | src/frontend/pages/api/products/[productId]/index.ts:13 |
|  | frontend | GET | /api/recommendations | 'GET' | src/frontend/pages/api/recommendations.ts::handler | src/frontend/pages/api/recommendations.ts:14 |
|  | frontend | GET | /api/shipping | 'GET' | src/frontend/pages/api/shipping.ts::handler | src/frontend/pages/api/shipping.ts:14 |
|  | shipping | POST | /get-quote |  | src/shipping/src/shipping_service.rs::get_quote | src/shipping/src/shipping_service.rs:20 |
|  | shipping | POST | /ship-order |  | src/shipping/src/shipping_service.rs::ship_order | src/shipping/src/shipping_service.rs:49 |
|  | shipping | GET | /health |  | src/shipping/src/main.rs:68 | src/shipping/src/main.rs:67 |
|  | openteletry-demo/quote | POST | /getquote |  | src/quote/app/routes.php:52 | src/quote/app/routes.php:52 |
|  | src/email | POST | /send_order_confirmation |  | src/email/email_server.rb:43 | src/email/email_server.rb:43 |
|  | src/agent | POST | /prompt |  | src/agent/src/agents/agents.py::Agent.handle_prompt | src/agent/src/agents/agents.py:43 |
| mcp streamable http, the path is FastMCP's default | src/mcp | POST | /mcp | self.mcp.run | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py::AstronomyShopMcp.run | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:40 |
|  | flagd_ui | GET | /api/read | /read | src/flagd-ui/lib/flagd_ui_web/controllers/feature_controller.ex::read | src/flagd-ui/lib/flagd_ui_web/router.ex:32 |
|  | flagd_ui | GET | /api/read-file | /read-file | src/flagd-ui/lib/flagd_ui_web/controllers/feature_controller.ex::read | src/flagd-ui/lib/flagd_ui_web/router.ex:33 |
|  | flagd_ui | POST | /api/write | /write | src/flagd-ui/lib/flagd_ui_web/controllers/feature_controller.ex::write | src/flagd-ui/lib/flagd_ui_web/router.ex:34 |
|  | flagd_ui | POST | /api/write-to-file | /write-to-file | src/flagd-ui/lib/flagd_ui_web/controllers/feature_controller.ex::write | src/flagd-ui/lib/flagd_ui_web/router.ex:35 |
| plain text notice that the service speaks gRPC | cart | GET | / |  | src/cart/src/Program.cs:125 | src/cart/src/Program.cs:125 |
| grpc | cart | RPC | /oteldemo.CartService/AddItem | AddItem | src/cart/src/services/CartService.cs::CartService.AddItem | src/cart/src/services/CartService.cs:27 |
| grpc | cart | RPC | /oteldemo.CartService/GetCart | GetCart | src/cart/src/services/CartService.cs::CartService.GetCart | src/cart/src/services/CartService.cs:48 |
| grpc | cart | RPC | /oteldemo.CartService/EmptyCart | EmptyCart | src/cart/src/services/CartService.cs::CartService.EmptyCart | src/cart/src/services/CartService.cs:74 |
| grpc | github.com/open-telemetry/opentelemetry-demo/src/checkout | RPC | /oteldemo.CheckoutService/PlaceOrder | PlaceOrder | src/checkout/main.go::checkout.PlaceOrder | src/checkout/main.go:306 |
| grpc | currency | RPC | /oteldemo.CurrencyService/GetSupportedCurrencies | GetSupportedCurrencies | src/currency/src/server.cpp::CurrencyService.GetSupportedCurrencies | src/currency/src/server.cpp:143 |
| grpc | currency | RPC | /oteldemo.CurrencyService/Convert | Convert | src/currency/src/server.cpp::CurrencyService.Convert | src/currency/src/server.cpp:203 |
| grpc | payment | RPC | /oteldemo.PaymentService/Charge | charge | src/payment/index.js::chargeServiceHandler | src/payment/index.js:46 |
| grpc | github.com/opentelemetry/opentelemetry-demo/src/product-catalog | RPC | /oteldemo.ProductCatalogService/ListProducts | ListProducts | src/product-catalog/main.go::productCatalog.ListProducts | src/product-catalog/main.go:374 |
| grpc | github.com/opentelemetry/opentelemetry-demo/src/product-catalog | RPC | /oteldemo.ProductCatalogService/GetProduct | GetProduct | src/product-catalog/main.go::productCatalog.GetProduct | src/product-catalog/main.go:389 |
| grpc | github.com/opentelemetry/opentelemetry-demo/src/product-catalog | RPC | /oteldemo.ProductCatalogService/SearchProducts | SearchProducts | src/product-catalog/main.go::productCatalog.SearchProducts | src/product-catalog/main.go:427 |
| grpc | src/recommendation | RPC | /oteldemo.RecommendationService/ListRecommendations | listRecommendations | src/recommendation/src/main/java/oteldemo/recommendation/RecommendationService.java::RecommendationService.listRecommendations | src/recommendation/src/main/java/oteldemo/recommendation/RecommendationService.java:79 |
| grpc | src/ad | RPC | /oteldemo.AdService/GetAds | getAds | src/ad/src/main/java/oteldemo/AdService.java::AdServiceImpl.getAds | src/ad/src/main/java/oteldemo/AdService.java:179 |
|  | src/ad | GET | /metrics |  | src/ad/src/main/java/oteldemo/AdService.java::AdService.start | src/ad/src/main/java/oteldemo/AdService.java:109 |

### page

| module | template | title | rendered_by | route | note |
| --- | --- | --- | --- | --- | --- |
| frontend | src/frontend/pages/index.tsx | Otel Demo - Home | src/frontend/pages/index.tsx::Home | / |  |
| frontend | src/frontend/pages/product/[productId]/index.tsx | Otel Demo - Product | src/frontend/pages/product/[productId]/index.tsx::ProductDetail | /product/[productId] |  |
| frontend | src/frontend/pages/cart/index.tsx | Otel Demo - Cart | src/frontend/pages/cart/index.tsx::Cart | /cart | shows EmptyCart when the cart has no items, CartDetail with the checkout form otherwise |
| frontend | src/frontend/pages/cart/checkout/[orderId]/index.tsx | Otel Demo - Checkout | src/frontend/pages/cart/checkout/[orderId]/index.tsx::Checkout | /cart/checkout/[orderId] | the order is read from the query parameter order, not from a service |
| frontend | src/frontend/pages/404.tsx | Otel Demo - Page Not Found | src/frontend/pages/404.tsx::NotFoundPage | /404 |  |
| frontend | src/frontend/pages/500.tsx | Otel Demo - Server Error | src/frontend/pages/500.tsx::ServerErrorPage | /500 |  |
| flagd_ui | src/flagd-ui/lib/flagd_ui_web/live/dashboard.ex | Flagd-ui (Basic) | src/flagd-ui/lib/flagd_ui_web/live/dashboard.ex::render | / | LiveView, declared at router.ex:23; under the proxy the app is at /feature |
| flagd_ui | src/flagd-ui/lib/flagd_ui_web/live/advanced_editor.ex | Flagd-ui (Advanced) | src/flagd-ui/lib/flagd_ui_web/live/advanced_editor.ex::render | /advanced | LiveView, declared at router.ex:24 |
| flagd_ui | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex | Flagd-ui (Scheduler) | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex::render | /scheduler | LiveView, declared at router.ex:25 |
| react-native-app | src/react-native-app/app/(tabs)/index.tsx | Products | src/react-native-app/app/(tabs)/index.tsx::Index | / | expo-router tab, titled at app/(tabs)/_layout.tsx:23 |
| react-native-app | src/react-native-app/app/(tabs)/cart.tsx | Cart | src/react-native-app/app/(tabs)/cart.tsx::Cart | /cart | expo-router tab, titled at app/(tabs)/_layout.tsx:36 |
| react-native-app | src/react-native-app/app/(tabs)/settings.tsx | Settings | src/react-native-app/app/(tabs)/settings.tsx::Settings | /settings | expo-router tab, titled at app/(tabs)/_layout.tsx:50 |
| src/chatbot | src/chatbot/src/chat_interface/chat_interface.py | Astronomy Shop agent | src/chatbot/src/chat_interface/chat_interface.py::ChatAgentUI.launch | / | Gradio Blocks page; under the proxy it is at CHATBOT_ROOT_PATH (/chatbot) |

### action

| label | in | at | does | handler | form |
| --- | --- | --- | --- | --- | --- |
| product card | src/frontend/components/ProductCard/ProductCard.tsx | src/frontend/components/ProductCard/ProductCard.tsx:72 | GET /product/[productId] |  |  |
| Go Shopping | src/frontend/components/Banner/Banner.tsx | src/frontend/components/Banner/Banner.tsx:15 | scrolls to #hot-products |  |  |
| currency selector | src/frontend/components/CurrencySwitcher/CurrencySwitcher.tsx | src/frontend/components/CurrencySwitcher/CurrencySwitcher.tsx:21 | sets the selected currency, stored in localStorage session; every price query is fetched again | src/frontend/providers/Currency.provider.tsx:42 |  |
| cart icon | src/frontend/components/CartIcon/CartIcon.tsx | src/frontend/components/CartIcon/CartIcon.tsx:18 | opens the cart dropdown |  |  |
| Close | src/frontend/components/CartDropdown/CartDropdown.tsx | src/frontend/components/CartDropdown/CartDropdown.tsx:40 | closes the cart dropdown |  |  |
| Go to Shopping Cart | src/frontend/components/CartDropdown/CartDropdown.tsx | src/frontend/components/CartDropdown/CartDropdown.tsx:59 | GET /cart |  |  |
| header brand | src/frontend/components/Header/Header.tsx | src/frontend/components/Header/Header.tsx:13 | GET / |  |  |
| quantity | src/frontend/pages/product/[productId]/index.tsx | src/frontend/pages/product/[productId]/index.tsx:88 | sets the quantity to add |  |  |
| Add To Cart | src/frontend/pages/product/[productId]/index.tsx | src/frontend/pages/product/[productId]/index.tsx:97 | POST /api/cart, then GET /cart | src/frontend/providers/Cart.provider.tsx:50 |  |
| ad link | src/frontend/components/Ad/Ad.tsx | src/frontend/components/Ad/Ad.tsx:14 | GET the ad's redirect url, a product page |  |  |
| cart item link | src/frontend/components/CartItems/CartItem.tsx | src/frontend/components/CartItems/CartItem.tsx:32 | GET /product/[productId] |  |  |
| cart item quantity | src/frontend/components/CartItems/CartItem.tsx | src/frontend/components/CartItems/CartItem.tsx:39 | POST /api/cart with the quantity delta | src/frontend/providers/Cart.provider.tsx:74 |  |
| Empty Cart | src/frontend/components/Cart/CartDetail.tsx | src/frontend/components/Cart/CartDetail.tsx:70 | DELETE /api/cart | src/frontend/providers/Cart.provider.tsx:55 |  |
| Place Order | src/frontend/components/CheckoutForm/CheckoutForm.tsx | src/frontend/components/CheckoutForm/CheckoutForm.tsx:196 | POST /api/checkout, then GET /cart/checkout/[orderId] with the order in the query | src/frontend/components/Cart/CartDetail.tsx:38 | src/frontend/components/CheckoutForm/CheckoutForm.tsx:67 |
| Continue Shopping | src/frontend/components/CheckoutForm/CheckoutForm.tsx | src/frontend/components/CheckoutForm/CheckoutForm.tsx:194 | GET / |  |  |
| Continue Shopping | src/frontend/components/Cart/EmptyCart.tsx | src/frontend/components/Cart/EmptyCart.tsx:16 | GET / |  |  |
| Continue Shopping | src/frontend/pages/cart/checkout/[orderId]/index.tsx | src/frontend/pages/cart/checkout/[orderId]/index.tsx:114 | GET / |  |  |
| See More | src/frontend/components/CheckoutItem/CheckoutItem.tsx | src/frontend/components/CheckoutItem/CheckoutItem.tsx:44 | expands the shipping details of an order item |  |  |
| Go to homepage | src/frontend/pages/404.tsx | src/frontend/pages/404.tsx:20 | GET / |  |  |
| Go to homepage | src/frontend/pages/500.tsx | src/frontend/pages/500.tsx:20 | GET / |  |  |
| flag variant select | src/flagd-ui/lib/flagd_ui_web/live/dashboard.ex | src/flagd-ui/lib/flagd_ui_web/live/dashboard.ex:49 | LiveView event flag_changed: writes the flag's default variant to the flag file | src/flagd-ui/lib/flagd_ui_web/live/dashboard.ex:64 |  |
| JSON editor | src/flagd-ui/lib/flagd_ui_web/live/advanced_editor.ex | src/flagd-ui/lib/flagd_ui_web/live/advanced_editor.ex:35 | LiveView event edit: keeps the edited text | src/flagd-ui/lib/flagd_ui_web/live/advanced_editor.ex:55 |  |
| Save | src/flagd-ui/lib/flagd_ui_web/live/advanced_editor.ex | src/flagd-ui/lib/flagd_ui_web/live/advanced_editor.ex:43 | LiveView event save: replaces the whole flag file when the text is valid JSON | src/flagd-ui/lib/flagd_ui_web/live/advanced_editor.ex:64 |  |
| scheduler form | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:95 | LiveView events validate (on change) and start (on submit): starts the flag schedule | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:296 |  |
| preset | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:141 | LiveView event preset: fills the form with a named preset | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:261 |  |
| select all | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:156 | LiveView event select_all | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:272 |  |
| select none | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:163 | LiveView event select_none | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:279 |  |
| flag toggle | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:196 | LiveView event toggle_flag | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:282 |  |
| stop | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:230 | LiveView event stop: stops the schedule and reverts the active flags | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:318 |  |
| Basic | src/flagd-ui/lib/flagd_ui_web/components/navbar.ex | src/flagd-ui/lib/flagd_ui_web/components/navbar.ex:18 | live navigation to / |  |  |
| Advanced | src/flagd-ui/lib/flagd_ui_web/components/navbar.ex | src/flagd-ui/lib/flagd_ui_web/components/navbar.ex:23 | live navigation to /advanced |  |  |
| Scheduler | src/flagd-ui/lib/flagd_ui_web/components/navbar.ex | src/flagd-ui/lib/flagd_ui_web/components/navbar.ex:28 | live navigation to /scheduler |  |  |
| add to cart (app) | src/react-native-app/components/ProductCard/ProductCard.tsx | src/react-native-app/components/ProductCard/ProductCard.tsx:59 | POST /api/cart through the frontend proxy | src/react-native-app/providers/Cart.provider.tsx:50 |  |
| empty cart (app) | src/react-native-app/app/(tabs)/cart.tsx | src/react-native-app/app/(tabs)/cart.tsx:110 | DELETE /api/cart through the frontend proxy | src/react-native-app/providers/Cart.provider.tsx:54 |  |
| place order (app) | src/react-native-app/components/CheckoutForm/CheckoutForm.tsx | src/react-native-app/components/CheckoutForm/CheckoutForm.tsx:193 | POST /api/checkout through the frontend proxy, then a toast and the products tab | src/react-native-app/providers/Cart.provider.tsx:58 |  |
| apply setting (app) | src/react-native-app/components/Setting.tsx | src/react-native-app/components/Setting.tsx:51 | stores the frontend proxy URL in AsyncStorage and refetches every query | src/react-native-app/app/(tabs)/settings.tsx:15 |  |
| message box | src/chatbot/src/chat_interface/chat_interface.py | src/chatbot/src/chat_interface/chat_interface.py:117 | POST /prompt on the agent with the message and the history | src/chatbot/src/chat_interface/chat_interface.py:88 |  |
| sample question | src/chatbot/src/chat_interface/chat_interface.py | src/chatbot/src/chat_interface/chat_interface.py:125 | POST /prompt on the agent with the sample question and no history | src/chatbot/src/chat_interface/chat_interface.py:98 |  |

### main

| module | symbol | how |
| --- | --- | --- |
| Accounting | src/accounting/Program.cs | top-level statements: host with the hosted service Consumer; ENTRYPOINT ./instrument.sh dotnet Accounting.dll |
| src/ad | src/ad/src/main/java/oteldemo/AdService.java::AdService.main | Gradle application start script Ad, mainClass oteldemo.AdService |
| src/agent | src/agent/run.py::start_servers | python run.py: uvicorn server of the FastAPI app |
| cart | src/cart/src/Program.cs | top-level statements: ASP.NET Core host with the gRPC services; ENTRYPOINT ./cart |
| src/chatbot | src/chatbot/run.py::start_servers | python run.py: Gradio server in a thread and the OpAMP agent |
| github.com/open-telemetry/opentelemetry-demo/src/checkout | src/checkout/main.go::main | go binary checkout: gRPC server on CHECKOUT_PORT |
| currency | src/currency/src/server.cpp::main | binary currency with the port as its first argument |
| src/email | src/email/email_server.rb | bundle exec ruby email_server.rb: Sinatra on EMAIL_PORT |
| flagd_ui | src/flagd-ui/lib/flagd_ui/application.ex::start | OTP application: the release's bin/server with PHX_SERVER=true, or mix phx.server |
| src/fraud-detection | src/fraud-detection/src/main/kotlin/frauddetection/main.kt::main | java -jar fraud-detection-1.0-all.jar, mainClass frauddetection.MainKt |
| frontend | src/frontend/pages/_app.tsx::MyApp | Next.js: next dev, or the standalone server.js with Instrumentation.js required first |
| src/load-generator | src/load-generator/locustfile.py | locust --skip-log-setup loads locustfile.py from the working directory |
| src/mcp | src/mcp/run.py::start_servers | python run.py: FastMCP http server in a thread |
| payment | src/payment/index.js | node index.js with the OpenTelemetry auto-instrumentation required |
| github.com/opentelemetry/opentelemetry-demo/src/product-catalog | src/product-catalog/main.go::main | go binary product-catalog: gRPC server on PRODUCT_CATALOG_PORT |
| openteletry-demo/quote | src/quote/public/index.php | php public/index.php: ReactPHP HTTP server around the Slim app |
| react-native-app | src/react-native-app/app/_layout.tsx::RootLayout | main is the package expo-router/entry; the root layout is the first file of the project it loads |
| src/recommendation | src/recommendation/src/main/java/oteldemo/recommendation/RecommendationApplication.java::RecommendationApplication.main | Spring Boot: java -jar recommendation.jar |
| shipping | src/shipping/src/main.rs::main | cargo bin shipping: Actix server on SHIPPING_PORT |
| shipping | src/shipping/src/healthcheck.rs::main | cargo bin healthcheck, the container's health probe |

### scheduled

| module | what | symbol | at | every | started_at |
| --- | --- | --- | --- | --- | --- |
| github.com/opentelemetry/opentelemetry-demo/src/product-catalog | lock contention on catalog.products while the flag productCatalogLockContention is on | src/product-catalog/main.go::triggerLockContentionLoop | src/product-catalog/main.go:447 | 10 seconds | src/product-catalog/main.go:164 |
| flagd_ui | random activation of feature flags, each held for a random duration and then reverted | src/flagd-ui/lib/flagd_ui/scheduler.ex::begin_interval | src/flagd-ui/lib/flagd_ui/scheduler.ex:249 | interval_ms of the running configuration, 15 minutes by default; only after a start from the Scheduler page | src/flagd-ui/lib/flagd_ui_web/live/scheduler.ex:301 |
| openteletry-demo/quote | flush of traces, logs and metrics | src/quote/public/index.php | src/quote/public/index.php:61 | OTEL_BSP_SCHEDULE_DELAY, OTEL_BLRP_SCHEDULE_DELAY and OTEL_METRIC_EXPORT_INTERVAL milliseconds | src/quote/public/index.php:61 |

### consumer

| module | what | symbol | at | subscribed_at |
| --- | --- | --- | --- | --- |
| Accounting | Kafka topic KAFKA_TOPIC (orders), group accounting: each OrderResult becomes an order, its items and its shipping row | src/accounting/Consumer.cs::Consumer.ExecuteAsync | src/accounting/Consumer.cs:64 | src/accounting/Consumer.cs:46 |
| src/fraud-detection | Kafka topic KAFKA_TOPIC (orders): each OrderResult is parsed and counted in the log | src/fraud-detection/src/main/kotlin/frauddetection/main.kt::main | src/fraud-detection/src/main/kotlin/frauddetection/main.kt:83 | src/fraud-detection/src/main/kotlin/frauddetection/main.kt:57 |

### tool

| name | module | symbol | at |
| --- | --- | --- | --- |
| add_to_cart | src/mcp | src/shared/tools.py::add_to_cart | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:26 |
| checkout | src/mcp | src/shared/tools.py::checkout | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:27 |
| empty_cart | src/mcp | src/shared/tools.py::empty_cart | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:28 |
| get_ads | src/mcp | src/shared/tools.py::get_ads | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:29 |
| get_cart | src/mcp | src/shared/tools.py::get_cart | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:30 |
| get_product | src/mcp | src/shared/tools.py::get_product | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:31 |
| get_recommendations | src/mcp | src/shared/tools.py::get_recommendations | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:32 |
| get_shipping_quote | src/mcp | src/shared/tools.py::get_shipping_quote | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:33 |
| get_supported_currencies | src/mcp | src/shared/tools.py::get_supported_currencies | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:34 |
| list_products | src/mcp | src/shared/tools.py::list_products | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:35 |

### event

| what | at | runs_in |
| --- | --- | --- |
| Checks: lint, sanity checks, licence, changelog, Weaver, image build, React Native build and CodeQL, on a push to main, a pull request, a merge group or by hand | .github/workflows/checks.yml:5 | Github Actions |
| Test image generation: builds every image without pushing, on a push | .github/workflows/build-images.yml:5 | Github Actions |
| Component build images: reusable workflow that checks the generated protobuf code and builds and pushes one image per Dockerfile | .github/workflows/component-build-images.yml:6 | Github Actions |
| Build and Publish: builds and pushes every image when a release is published | .github/workflows/release.yml:5 | Github Actions |
| Nightly Release: builds and pushes every image, cron 0 0 * * * | .github/workflows/nightly-release.yml:5 | Github Actions |
| Telemetry Tests: builds the images and runs the telemetry tests, full and minimal, on an approved review, a dependabot pull request, a push to main or by hand | .github/workflows/run-telemetry-tests.yml:5 | Github Actions |
| Agentic Telemetry Tests: the same with the agent, mcp and chatbot images | .github/workflows/run-agentic-telemetry-tests.yml:5 | Github Actions |
| React Native build: Android APK through make build-react-native-android and an iOS simulator build, called by Checks | .github/workflows/react-native-build.yml:6 | Github Actions |
| CodeQL analysis | .github/workflows/codeql-analysis.yml:6 | Github Actions |
| FOSSA licence and security scan | .github/workflows/fossa.yml:6 | Github Actions |
| Gradle wrapper validation | .github/workflows/gradle-wrapper-validation.yml:4 | Github Actions |
| Dependabot protobuf diff: regenerates the protobuf code on a dependabot pull request | .github/workflows/dependabot-auto-update-protobuf-diff.yml:6 | Github Actions |
| Changelog: a pull request must carry a changelog fragment | .github/workflows/changelog.yml:5 | Github Actions |
| OSSF Scorecard | .github/workflows/ossf-scorecard.yml:6 | Github Actions |
| zizmor: static analysis of the workflows | .github/workflows/zizmor.yml:6 | Github Actions |
| repository housekeeping: stale issues, pull request labels, first-time contributor greeting, reviewer assignment | .github/workflows/stale.yml:7 | Github Actions |

### test

| module | at | runner |
| --- | --- | --- |
| github.com/open-telemetry/opentelemetry-demo/src/checkout | src/checkout/main_test.go:29 | go test |
| github.com/open-telemetry/opentelemetry-demo/src/checkout | src/checkout/money/money_test.go:16 | go test |
| github.com/opentelemetry/opentelemetry-demo/src/product-catalog | src/product-catalog/opamp_test.go:16 | go test |
| cart.tests | src/cart/tests/CartServiceTests.cs:47 | dotnet test |
| src/recommendation | src/recommendation/src/test/java/oteldemo/recommendation/RecommendationServiceTests.java:82 | gradle test |
| shipping | src/shipping/src/shipping_service.rs:147 | cargo test |
| shipping | src/shipping/src/shipping_service/quote.rs:109 | cargo test |
| flagd_ui | src/flagd-ui/test/flagd_ui/storage_test.exs:9 | mix test |
| flagd_ui | src/flagd-ui/test/flagd_ui/scheduler_test.exs:67 | mix test |
| flagd_ui | src/flagd-ui/test/flagd_ui_web/controllers/feature_controller_test.exs:5 | mix test |
| flagd_ui | src/flagd-ui/test/flagd_ui_web/controllers/page_controller_test.exs:5 | mix test |
| flagd_ui | src/flagd-ui/test/flagd_ui_web/controllers/error_html_test.exs:5 | mix test |
| flagd_ui | src/flagd-ui/test/flagd_ui_web/controllers/error_json_test.exs:5 | mix test |
| flagd_ui | src/flagd-ui/test/flagd_ui_web/live/navbar_test.exs:5 | mix test |
| flagd_ui | src/flagd-ui/test/flagd_ui_web/live/scheduler_test.exs:5 | mix test |
| frontend | src/frontend/cypress/e2e/Home.cy.ts:9 | cypress |
| frontend | src/frontend/cypress/e2e/ProductDetail.cy.ts:7 | cypress |
| frontend | src/frontend/cypress/e2e/Checkout.cy.ts:7 | cypress |
| frontend | src/frontend/cypress/e2e/CheckoutPaymentFailure.cy.ts:57 | cypress |
| test/telemetry | test/telemetry/test_traces.py:7 | pytest |
| test/telemetry | test/telemetry/test_traces_edges.py:31 | pytest |
| test/telemetry | test/telemetry/test_metrics.py:9 | pytest |
| test/telemetry | test/telemetry/test_logs.py:9 | pytest |
| test/telemetry | test/telemetry/test_collector.py:9 | pytest |
| test/telemetry | test/telemetry/test_agentic.py:32 | pytest |

### job

| kind | module | what | symbol | at | weight |
| --- | --- | --- | --- | --- | --- |
| task | src/load-generator | GET / | src/load-generator/locustfile.py::WebsiteUser.index | src/load-generator/locustfile.py:150 | 1 |
| task | src/load-generator | GET /api/products/{id} | src/load-generator/locustfile.py::WebsiteUser.browse_product | src/load-generator/locustfile.py:156 | 10 |
| task | src/load-generator | GET /api/recommendations | src/load-generator/locustfile.py::WebsiteUser.get_recommendations | src/load-generator/locustfile.py:163 | 3 |
| task | src/load-generator | GET /api/data/ | src/load-generator/locustfile.py::WebsiteUser.get_ads | src/load-generator/locustfile.py:173 | 3 |
| task | src/load-generator | GET /api/cart | src/load-generator/locustfile.py::WebsiteUser.view_cart | src/load-generator/locustfile.py:183 | 3 |
| task | src/load-generator | GET /api/products/{id}, then POST /api/cart | src/load-generator/locustfile.py::WebsiteUser.add_to_cart | src/load-generator/locustfile.py:189 | 2 |
| task | src/load-generator | add to cart, then POST /api/checkout with a person of people.json | src/load-generator/locustfile.py::WebsiteUser.checkout | src/load-generator/locustfile.py:207 | 1 |
| task | src/load-generator | several adds to cart, then POST /api/checkout | src/load-generator/locustfile.py::WebsiteUser.checkout_multi | src/load-generator/locustfile.py:217 | 1 |
| task | src/load-generator | GET / as many times as the flag loadGeneratorFloodHomepage says | src/load-generator/locustfile.py::WebsiteUser.flood_home | src/load-generator/locustfile.py:230 | 5 |
| task | src/load-generator | POST /prompt on the agent | src/load-generator/locustfile.py::WebsiteUser.ask_agent | src/load-generator/locustfile.py:239 | 3 |
| task | src/load-generator | browser: opens /cart and changes the currency | src/load-generator/locustfile.py::WebsiteBrowserUser.open_cart_page_and_change_currency | src/load-generator/locustfile.py:272 | 1 |
| task | src/load-generator | browser: opens /, clicks a product and Add To Cart | src/load-generator/locustfile.py::WebsiteBrowserUser.add_product_to_cart | src/load-generator/locustfile.py:287 | 1 |

## 10. Routes and their callers

| module | method | path | from | declared_in | caller | handler | by | address | built_at | resolves_to | url_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| frontend | GET | /api/cart | frontend |  | src/frontend/gateways/Api.gateway.ts:18 | src/frontend/pages/api/cart.ts::handler | src/frontend/providers/Cart.provider.tsx:47 | ${basePath}/cart, relative to the page's origin |  |  |  |
| frontend | POST | /api/cart | frontend |  | src/frontend/gateways/Api.gateway.ts:24 | src/frontend/pages/api/cart.ts::handler | src/frontend/providers/Cart.provider.tsx:50 | ${basePath}/cart, relative to the page's origin |  |  |  |
| frontend | DELETE | /api/cart | frontend |  | src/frontend/gateways/Api.gateway.ts:32 | src/frontend/pages/api/cart.ts::handler | src/frontend/providers/Cart.provider.tsx:55 | ${basePath}/cart, relative to the page's origin |  |  |  |
| frontend | GET | /api/currency | frontend |  | src/frontend/gateways/Api.gateway.ts:40 | src/frontend/pages/api/currency.ts::handler | src/frontend/providers/Currency.provider.tsx:32 | ${basePath}/currency, relative to the page's origin |  |  |  |
| frontend | GET | /api/shipping | frontend |  | src/frontend/gateways/Api.gateway.ts:46 | src/frontend/pages/api/shipping.ts::handler | src/frontend/components/CartItems/CartItems.tsx:32 | ${basePath}/shipping, relative to the page's origin |  |  |  |
| frontend | POST | /api/checkout | frontend |  | src/frontend/gateways/Api.gateway.ts:57 | src/frontend/pages/api/checkout.ts::handler | src/frontend/providers/Cart.provider.tsx:60 | ${basePath}/checkout, relative to the page's origin |  |  |  |
| frontend | GET | /api/products | frontend |  | src/frontend/gateways/Api.gateway.ts:66 | src/frontend/pages/api/products/index.ts::handler | src/frontend/pages/index.tsx:19 | ${basePath}/products, relative to the page's origin |  |  |  |
| frontend | GET | /api/products/[productId] | frontend |  | src/frontend/gateways/Api.gateway.ts:72 | src/frontend/pages/api/products/[productId]/index.ts::handler | src/frontend/pages/product/[productId]/index.tsx:49 | ${basePath}/products/${productId}, relative to the page's origin |  |  |  |
| frontend | GET | /api/recommendations | frontend |  | src/frontend/gateways/Api.gateway.ts:78 | src/frontend/pages/api/recommendations.ts::handler | src/frontend/providers/Ad.provider.tsx:43 | ${basePath}/recommendations, relative to the page's origin |  |  |  |
| frontend | GET | /api/data | frontend |  | src/frontend/gateways/Api.gateway.ts:88 | src/frontend/pages/api/data.ts::handler | src/frontend/providers/Ad.provider.tsx:36 | ${basePath}/data, relative to the page's origin |  |  |  |
| frontend | GET | /api/cart | react-native-app |  | src/react-native-app/gateways/Api.gateway.ts:32 | src/frontend/pages/api/cart.ts::handler | src/react-native-app/providers/Cart.provider.tsx:47 | ${proxyURL}/api/cart | src/react-native-app/utils/Request.ts:26 | the frontend proxy, whose catch-all route goes to the frontend |  |
| frontend | POST | /api/cart | react-native-app |  | src/react-native-app/gateways/Api.gateway.ts:42 | src/frontend/pages/api/cart.ts::handler | src/react-native-app/providers/Cart.provider.tsx:50 | ${proxyURL}/api/cart | src/react-native-app/utils/Request.ts:26 | the frontend proxy, whose catch-all route goes to the frontend |  |
| frontend | DELETE | /api/cart | react-native-app |  | src/react-native-app/gateways/Api.gateway.ts:51 | src/frontend/pages/api/cart.ts::handler | src/react-native-app/providers/Cart.provider.tsx:54 | ${proxyURL}/api/cart | src/react-native-app/utils/Request.ts:26 | the frontend proxy, whose catch-all route goes to the frontend |  |
| frontend | POST | /api/checkout | react-native-app |  | src/react-native-app/gateways/Api.gateway.ts:85 | src/frontend/pages/api/checkout.ts::handler | src/react-native-app/providers/Cart.provider.tsx:58 | ${proxyURL}/api/checkout | src/react-native-app/utils/Request.ts:26 | the frontend proxy, whose catch-all route goes to the frontend |  |
| frontend | GET | /api/products | react-native-app |  | src/react-native-app/gateways/Api.gateway.ts:94 | src/frontend/pages/api/products/index.ts::handler | src/react-native-app/app/(tabs)/index.tsx:14 | ${proxyURL}/api/products | src/react-native-app/utils/Request.ts:26 | the frontend proxy, whose catch-all route goes to the frontend |  |
| frontend | GET | /api/products/[productId] | src/load-generator |  | src/load-generator/locustfile.py:160 | src/frontend/pages/api/products/[productId]/index.ts::handler |  | LOCUST_HOST + /api/products/ + product |  | the frontend proxy, whose catch-all route goes to the frontend |  |
| frontend | GET | /api/products/[productId] | src/load-generator |  | src/load-generator/locustfile.py:196 | src/frontend/pages/api/products/[productId]/index.ts::handler |  | LOCUST_HOST + /api/products/ + product |  | the frontend proxy, whose catch-all route goes to the frontend |  |
| frontend | GET | /api/recommendations | src/load-generator |  | src/load-generator/locustfile.py:170 | src/frontend/pages/api/recommendations.ts::handler |  | LOCUST_HOST + /api/recommendations |  | the frontend proxy, whose catch-all route goes to the frontend |  |
| frontend | GET | /api/data | src/load-generator |  | src/load-generator/locustfile.py:180 | src/frontend/pages/api/data.ts::handler |  | LOCUST_HOST + /api/data/, with a trailing slash |  | the frontend proxy, whose catch-all route goes to the frontend |  |
| frontend | GET | /api/cart | src/load-generator |  | src/load-generator/locustfile.py:186 | src/frontend/pages/api/cart.ts::handler |  | LOCUST_HOST + /api/cart, without a session id |  | the frontend proxy, whose catch-all route goes to the frontend |  |
| frontend | POST | /api/cart | src/load-generator |  | src/load-generator/locustfile.py:204 | src/frontend/pages/api/cart.ts::handler |  | LOCUST_HOST + /api/cart |  | the frontend proxy, whose catch-all route goes to the frontend |  |
| frontend | POST | /api/checkout | src/load-generator |  | src/load-generator/locustfile.py:213 | src/frontend/pages/api/checkout.ts::handler |  | LOCUST_HOST + /api/checkout |  | the frontend proxy, whose catch-all route goes to the frontend |  |
| frontend | POST | /api/checkout | src/load-generator |  | src/load-generator/locustfile.py:226 | src/frontend/pages/api/checkout.ts::handler |  | LOCUST_HOST + /api/checkout |  | the frontend proxy, whose catch-all route goes to the frontend |  |
| src/agent | POST | /prompt | src/load-generator |  | src/load-generator/locustfile.py:244 | src/agent/src/agents/agents.py::Agent.handle_prompt |  | http://{agent_endpoint}:{agent_port}/prompt | src/load-generator/locustfile.py:245 |  |  |
| frontend | GET | /api/data | src/shared |  | src/shared/tools.py:46 | src/frontend/pages/api/data.ts::handler | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:29 | http://{BASE_URL}/api/data |  |  | src/shared/tools.py:42 |
| frontend | POST | /api/cart | src/shared |  | src/shared/tools.py:66 | src/frontend/pages/api/cart.ts::handler | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:26 | http://{BASE_URL}/api/cart |  |  | src/shared/tools.py:56 |
| frontend | GET | /api/cart | src/shared |  | src/shared/tools.py:79 | src/frontend/pages/api/cart.ts::handler | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:30 | http://{BASE_URL}/api/cart |  |  | src/shared/tools.py:76 |
| frontend | DELETE | /api/cart | src/shared |  | src/shared/tools.py:93 | src/frontend/pages/api/cart.ts::handler | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:28 | http://{BASE_URL}/api/cart |  |  | src/shared/tools.py:89 |
| frontend | GET | /api/products | src/shared |  | src/shared/tools.py:108 | src/frontend/pages/api/products/index.ts::handler | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:35 | http://{BASE_URL}/api/products |  |  | src/shared/tools.py:105 |
| frontend | GET | /api/products/[productId] | src/shared |  | src/shared/tools.py:121 | src/frontend/pages/api/products/[productId]/index.ts::handler | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:31 | http://{BASE_URL}/api/products/{product_id} |  |  | src/shared/tools.py:118 |
| frontend | POST | /api/checkout | src/shared |  | src/shared/tools.py:138 | src/frontend/pages/api/checkout.ts::handler | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:27 | http://{BASE_URL}/api/checkout |  |  | src/shared/tools.py:135 |
| frontend | GET | /api/currency | src/shared |  | src/shared/tools.py:159 | src/frontend/pages/api/currency.ts::handler | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:34 | http://{BASE_URL}/api/currency |  |  | src/shared/tools.py:156 |
| frontend | GET | /api/recommendations | src/shared |  | src/shared/tools.py:173 | src/frontend/pages/api/recommendations.ts::handler | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:32 | http://{BASE_URL}/api/recommendations |  |  | src/shared/tools.py:169 |
| frontend | GET | /api/shipping | src/shared |  | src/shared/tools.py:209 | src/frontend/pages/api/shipping.ts::handler | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:33 | http://{BASE_URL}/api/shipping |  |  | src/shared/tools.py:187 |
| frontend | POST | /api/cart | test/telemetry |  | test/telemetry/conftest.py:223 | src/frontend/pages/api/cart.ts::handler |  | {FRONTEND_PROXY_URL}/api/cart |  | the frontend proxy, whose catch-all route goes to the frontend |  |
| frontend | POST | /api/checkout | test/telemetry |  | test/telemetry/conftest.py:231 | src/frontend/pages/api/checkout.ts::handler |  | {FRONTEND_PROXY_URL}/api/checkout |  | the frontend proxy, whose catch-all route goes to the frontend |  |
| src/agent | POST | /prompt | test/telemetry |  | test/telemetry/conftest.py:308 | src/agent/src/agents/agents.py::Agent.handle_prompt |  | {AGENT_URL}/prompt |  |  |  |
| src/mcp | POST | /mcp | test/telemetry |  | test/telemetry/conftest.py:336 | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py::AstronomyShopMcp.run |  | {MCP_URL}/mcp |  |  |  |
| src/mcp | POST | /mcp | test/telemetry |  | test/telemetry/conftest.py:355 | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py::AstronomyShopMcp.run |  | {MCP_URL}/mcp |  |  |  |
| cart | RPC | /oteldemo.CartService/GetCart | frontend | compose.yaml:274 | src/frontend/gateways/rpc/Cart.gateway.ts:14 | src/cart/src/services/CartService.cs::CartService.GetCart | src/frontend/pages/api/cart.ts:17 | CART_ADDR |  |  |  |
| cart | RPC | /oteldemo.CartService/AddItem | frontend | compose.yaml:274 | src/frontend/gateways/rpc/Cart.gateway.ts:19 | src/cart/src/services/CartService.cs::CartService.AddItem | src/frontend/pages/api/cart.ts:37 | CART_ADDR |  |  |  |
| cart | RPC | /oteldemo.CartService/EmptyCart | frontend | compose.yaml:274 | src/frontend/gateways/rpc/Cart.gateway.ts:24 | src/cart/src/services/CartService.cs::CartService.EmptyCart | src/frontend/pages/api/cart.ts:45 | CART_ADDR |  |  |  |
| github.com/open-telemetry/opentelemetry-demo/src/checkout | RPC | /oteldemo.CheckoutService/PlaceOrder | frontend | compose.yaml:275 | src/frontend/gateways/rpc/Checkout.gateway.ts:14 | src/checkout/main.go::checkout.PlaceOrder | src/frontend/pages/api/checkout.ts:28 | CHECKOUT_ADDR |  |  |  |
| currency | RPC | /oteldemo.CurrencyService/Convert | frontend | compose.yaml:276 | src/frontend/gateways/rpc/Currency.gateway.ts:14 | src/currency/src/server.cpp::CurrencyService.Convert | src/frontend/services/ProductCatalog.service.ts:13 | CURRENCY_ADDR |  |  |  |
| currency | RPC | /oteldemo.CurrencyService/Convert | frontend | compose.yaml:276 | src/frontend/gateways/rpc/Currency.gateway.ts:14 | src/currency/src/server.cpp::CurrencyService.Convert | src/frontend/pages/api/shipping.ts:18 | CURRENCY_ADDR |  |  |  |
| currency | RPC | /oteldemo.CurrencyService/GetSupportedCurrencies | frontend | compose.yaml:276 | src/frontend/gateways/rpc/Currency.gateway.ts:19 | src/currency/src/server.cpp::CurrencyService.GetSupportedCurrencies | src/frontend/pages/api/currency.ts:14 | CURRENCY_ADDR |  |  |  |
| github.com/opentelemetry/opentelemetry-demo/src/product-catalog | RPC | /oteldemo.ProductCatalogService/ListProducts | frontend | compose.yaml:277 | src/frontend/gateways/rpc/ProductCatalog.gateway.ts:14 | src/product-catalog/main.go::productCatalog.ListProducts | src/frontend/services/ProductCatalog.service.ts:17 | PRODUCT_CATALOG_ADDR |  |  |  |
| github.com/opentelemetry/opentelemetry-demo/src/product-catalog | RPC | /oteldemo.ProductCatalogService/GetProduct | frontend | compose.yaml:277 | src/frontend/gateways/rpc/ProductCatalog.gateway.ts:19 | src/product-catalog/main.go::productCatalog.GetProduct | src/frontend/services/ProductCatalog.service.ts:31 | PRODUCT_CATALOG_ADDR |  |  |  |
| src/recommendation | RPC | /oteldemo.RecommendationService/ListRecommendations | frontend | compose.yaml:278 | src/frontend/gateways/rpc/Recommendations.gateway.ts:14 | src/recommendation/src/main/java/oteldemo/recommendation/RecommendationService.java::RecommendationService.listRecommendations | src/frontend/pages/api/recommendations.ts:16 | RECOMMENDATION_ADDR |  |  |  |
| src/ad | RPC | /oteldemo.AdService/GetAds | frontend | compose.yaml:273 | src/frontend/gateways/rpc/Ad.gateway.ts:14 | src/ad/src/main/java/oteldemo/AdService.java::AdServiceImpl.getAds | src/frontend/pages/api/data.ts:15 | AD_ADDR |  |  |  |
| shipping | POST | /get-quote | frontend | compose.yaml:279 | src/frontend/gateways/http/Shipping.gateway.ts:31 | src/shipping/src/shipping_service.rs::get_quote | src/frontend/pages/api/shipping.ts:16 | ${SHIPPING_ADDR}/get-quote |  |  |  |
| cart | RPC | /oteldemo.CartService/GetCart | github.com/open-telemetry/opentelemetry-demo/src/checkout | compose.yaml:137 | src/checkout/main.go:528 | src/cart/src/services/CartService.cs::CartService.GetCart |  | CART_ADDR | src/checkout/main.go:230 |  |  |
| cart | RPC | /oteldemo.CartService/EmptyCart | github.com/open-telemetry/opentelemetry-demo/src/checkout | compose.yaml:137 | src/checkout/main.go:536 | src/cart/src/services/CartService.cs::CartService.EmptyCart |  | CART_ADDR | src/checkout/main.go:230 |  |  |
| github.com/opentelemetry/opentelemetry-demo/src/product-catalog | RPC | /oteldemo.ProductCatalogService/GetProduct | github.com/open-telemetry/opentelemetry-demo/src/checkout | compose.yaml:141 | src/checkout/main.go:546 | src/product-catalog/main.go::productCatalog.GetProduct |  | PRODUCT_CATALOG_ADDR | src/checkout/main.go:225 |  |  |
| currency | RPC | /oteldemo.CurrencyService/Convert | github.com/open-telemetry/opentelemetry-demo/src/checkout | compose.yaml:138 | src/checkout/main.go:563 | src/currency/src/server.cpp::CurrencyService.Convert |  | CURRENCY_ADDR | src/checkout/main.go:235 |  |  |
| payment | RPC | /oteldemo.PaymentService/Charge | github.com/open-telemetry/opentelemetry-demo/src/checkout | compose.yaml:140 | src/checkout/main.go:582 | src/payment/index.js::chargeServiceHandler |  | PAYMENT_ADDR, or badAddress:50051 when the flag paymentUnreachable is on | src/checkout/main.go:245 |  |  |
| shipping | POST | /get-quote | github.com/open-telemetry/opentelemetry-demo/src/checkout | compose.yaml:142 | src/checkout/main.go:494 | src/shipping/src/shipping_service.rs::get_quote |  | cs.shippingSvcAddr + /get-quote (SHIPPING_ADDR) |  |  |  |
| shipping | POST | /ship-order | github.com/open-telemetry/opentelemetry-demo/src/checkout | compose.yaml:142 | src/checkout/main.go:631 | src/shipping/src/shipping_service.rs::ship_order |  | cs.shippingSvcAddr + /ship-order (SHIPPING_ADDR) |  |  |  |
| src/email | POST | /send_order_confirmation | github.com/open-telemetry/opentelemetry-demo/src/checkout | compose.yaml:139 | src/checkout/main.go:604 | src/email/email_server.rb:43 |  | cs.emailSvcAddr + /send_order_confirmation (EMAIL_ADDR) |  |  |  |
| openteletry-demo/quote | POST | /getquote | shipping | compose.yaml:671 | src/shipping/src/shipping_service/quote.rs:69 | src/quote/app/routes.php:52 |  | QUOTE_ADDR + /getquote | src/shipping/src/shipping_service/quote.rs:56 |  |  |
| github.com/opentelemetry/opentelemetry-demo/src/product-catalog | RPC | /oteldemo.ProductCatalogService/ListProducts | src/recommendation | src/recommendation/src/main/resources/application.yaml:13 | src/recommendation/src/main/java/oteldemo/recommendation/RecommendationService.java:163 | src/product-catalog/main.go::productCatalog.ListProducts |  | spring.grpc.client.channel.product-catalog.target = ${PRODUCT_CATALOG_ADDR:localhost:3550} |  |  |  |
| src/agent | POST | /prompt | src/chatbot |  | src/chatbot/src/chat_interface/chat_interface.py:50 | src/agent/src/agents/agents.py::Agent.handle_prompt |  | http://{AGENT_ENDPOINT}:{AGENT_PORT}/prompt | src/chatbot/src/chat_interface/chat_interface.py:151 |  |  |
| src/mcp | POST | /mcp | src/agent |  | src/agent/src/agents/mcp_client.py:19 | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py::AstronomyShopMcp.run |  | http://{MCP_ENDPOINT}:{MCP_PORT}/mcp | src/agent/src/agents/agents.py:45 |  |  |
| flagd_ui | GET | /api/read | frontend |  | src/frontend/cypress/e2e/CheckoutPaymentFailure.cy.ts:8 | src/flagd-ui/lib/flagd_ui_web/controllers/feature_controller.ex::read |  | /feature/api/read, through the frontend proxy |  | the frontend proxy prefix /feature with prefix_rewrite / to flagd-ui |  |
| flagd_ui | POST | /api/write | frontend |  | src/frontend/cypress/e2e/CheckoutPaymentFailure.cy.ts:11 | src/flagd-ui/lib/flagd_ui_web/controllers/feature_controller.ex::write |  | /feature/api/write, through the frontend proxy |  | the frontend proxy prefix /feature with prefix_rewrite / to flagd-ui |  |
| frontend | POST | /api/cart | frontend |  | src/frontend/cypress/e2e/CheckoutPaymentFailure.cy.ts:27 | src/frontend/pages/api/cart.ts::handler |  | /api/cart, relative to CYPRESS_baseUrl |  |  |  |
| frontend | POST | /api/checkout | frontend |  | src/frontend/cypress/e2e/CheckoutPaymentFailure.cy.ts:32 | src/frontend/pages/api/checkout.ts::handler |  | /api/checkout?currencyCode=USD, relative to CYPRESS_baseUrl |  |  |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| postgresql | otelsql.Open with DB_CONNECTION_STRING; SELECT on catalog.products (main.go:231, 257, 283) and LOCK TABLE (main.go:475) | src/product-catalog/main.go:78 |
| postgresql | Entity Framework SaveChanges: INSERT into accounting.order, accounting.orderitem and accounting.shipping | src/accounting/Consumer.cs:130 |
| apache_kafka | async produce of the OrderResult to the topic KAFKA_TOPIC, only when KAFKA_ADDR is set | src/checkout/main.go:683 |
| apache_kafka | consume from the topic KAFKA_TOPIC, group accounting | src/accounting/Consumer.cs:64 |
| apache_kafka | poll of the topic KAFKA_TOPIC every 100 ms | src/fraud-detection/src/main/kotlin/frauddetection/main.kt:83 |
| valkey | ConnectionMultiplexer.Connect to VALKEY_ADDR, with VALKEY_PASSWORD and VALKEY_TLS when set | src/cart/src/cartstore/ValkeyCartStore.cs:103 |
| valkey | HSET userId cart, then EXPIRE 60 minutes | src/cart/src/cartstore/ValkeyCartStore.cs:176 |
| valkey | HGET userId cart | src/cart/src/cartstore/ValkeyCartStore.cs:222 |
| flagd | flagd.NewProvider with the SDK's FLAGD_HOST and FLAGD_PORT; flags paymentUnreachable, emitRawPii, kafkaQueueProblems | src/checkout/main.go:199 |
| flagd | flagd.NewProvider; flags productCatalogFailure and productCatalogLockContention | src/product-catalog/main.go:153 |
| flagd | flags cartFailure, cartMetricCardinalityOverflow (src/cart/src/cartstore/ValkeyCartStore.cs:209) and failedReadinessProbe (src/cart/src/services/HealthCheckService.cs:29) | src/cart/src/services/CartService.cs:82 |
| flagd | FlagdProvider; flags adFailure, adManualGc, adHighCpu | src/ad/src/main/java/oteldemo/AdService.java:118 |
| flagd | flag recommendationCacheFailure | src/recommendation/src/main/java/oteldemo/recommendation/RecommendationService.java:96 |
| flagd | FlagdProvider; flags kafkaQueueProblems and kafkaConsumerDead | src/fraud-detection/src/main/kotlin/frauddetection/main.kt:35 |
| flagd | FlagdProvider; flags paymentFailure and emitRawPii | src/payment/charge.js:10 |
| flagd | flagd client on FLAGD_HOST and FLAGD_PORT; flag emailMemoryLeak | src/email/email_server.rb:21 |
| flagd | FlagdProvider; flag intlShippingSlowdown | src/shipping/src/main.rs:50 |
| flagd | flagd provider on FLAGD_HOST and FLAGD_PORT; flags aiRunawayAgent and aiSlowResponse | src/agent/src/agents/feature_flags.py:16 |
| flagd | OFREP provider on FLAGD_HOST and FLAGD_OFREP_PORT; flag loadGeneratorFloodHomepage | src/load-generator/locustfile.py:96 |
| flagd | FlagdWebProvider from the browser, through the proxy prefix /flagservice; flag imageSlowLoad | src/frontend/pages/_app.tsx:46 |
| openai | ChatOpenAI against LLM_BASE_URL with the model LLM_MODEL and API_KEY; replayed from fixtures/vcr_cassettes when USE_VCR is true | src/agent/src/agents/llm.py:32 |
| OpAMP server | OpAMP client on OPAMP_SERVER_ENDPOINT, when set | src/cart/src/Program.cs:107 |
| OpAMP server | OpAMP client on OPAMP_SERVER_ENDPOINT, when set | src/product-catalog/opamp.go:79 |
| OpAMP server | OpAMP agent over a websocket on OPAMP_SERVER_ENDPOINT, when set | src/chatbot/src/opamp.py:136 |
| Google Fonts | stylesheet of the Open Sans font, loaded by the browser | src/frontend/pages/_document.tsx:53 |
| otel-collector | browser traces to NEXT_PUBLIC_OTEL_EXPORTER_OTLP_TRACES_ENDPOINT, or http://localhost:4318/v1/traces | src/frontend/utils/telemetry/FrontendTracer.ts:37 |
| otel-collector | app traces to ${proxyURL}/otlp-http/v1/traces, the proxy prefix of the collector | src/react-native-app/hooks/useTracer.ts:68 |
| nginx | GET /images/products/{picture}, the proxy prefix of the image provider, with the header x-envoy-fault-delay-request | src/frontend/components/ProductCard/ProductCard.tsx:51 |
| nginx | GET ${proxyURL}/images/products/{picture} | src/react-native-app/components/ProductCard/ProductCard.tsx:21 |
| jaeger | GET /jaeger/ui/api/v3/services and traces per service | test/telemetry/conftest.py:30 |
| prometheus | query of the services that have metrics | test/telemetry/conftest.py:124 |
| opensearch | GET /otel-logs*/_count and counts per service | test/telemetry/conftest.py:139 |
| otel-collector | TCP connection to the collector's gRPC port | test/telemetry/test_collector.py:14 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| astronomy_db/catalog.products | postgres table, seeded by init.sql with ten products | src/postgresql/init.sql:65 | entità | src/postgresql/init.sql:83 | src/product-catalog/main.go::loadProductsFromDB, src/product-catalog/main.go::searchProductsFromDB, src/product-catalog/main.go::getProductFromDB | `{"reads": ["src/product-catalog/main.go::productCatalog.ListProducts", "src/product-catalog/main.go::productCatalog.SearchProducts", "src/product-catalog/main.go::productCatalog.GetProduct"]}` | triggerLockContention takes LOCK TABLE ... IN ACCESS EXCLUSIVE MODE on it (main.go:475) without writing rows |
| astronomy_db/accounting.order | postgres table | src/postgresql/init.sql:28, src/accounting/Entities.cs:52 | entità | src/accounting/Consumer.cs::Consumer.ProcessMessage |  |  |  |
| astronomy_db/accounting.orderitem | postgres table | src/postgresql/init.sql:46, src/accounting/Entities.cs:35 | entità | src/accounting/Consumer.cs::Consumer.ProcessMessage |  |  |  |
| astronomy_db/accounting.shipping | postgres table | src/postgresql/init.sql:32, src/accounting/Entities.cs:9 | entità | src/accounting/Consumer.cs::Consumer.ProcessMessage |  |  |  |
| valkey-cart/cart | Valkey hash: key the user id, field cart, value the protobuf Cart; expires after 60 minutes | src/cart/src/cartstore/ValkeyCartStore.cs:23 | entità | src/cart/src/cartstore/ValkeyCartStore.cs::ValkeyCartStore.AddItemAsync, src/cart/src/cartstore/ValkeyCartStore.cs::ValkeyCartStore.EmptyCartAsync | src/cart/src/cartstore/ValkeyCartStore.cs::ValkeyCartStore.GetCartAsync, src/cart/src/cartstore/ValkeyCartStore.cs::ValkeyCartStore.AddItemAsync | `{"writes": ["src/cart/src/services/CartService.cs::CartService.AddItem", "src/cart/src/services/CartService.cs::CartService.EmptyCart"], "reads": ["src/cart/src/services/CartService.cs::CartService.GetCart"]}` |  |
| kafka/orders | Kafka topic named by KAFKA_TOPIC, orders by default; the value is a protobuf oteldemo.OrderResult; created on first use by the broker | src/checkout/kafka/producer.go:19, src/accounting/Consumer.cs:31, src/fraud-detection/src/main/kotlin/frauddetection/main.kt:26 | coda | src/checkout/main.go::checkout.sendToPostProcessor | src/accounting/Consumer.cs::Consumer.ExecuteAsync, src/fraud-detection/src/main/kotlin/frauddetection/main.kt::main | `{"writes": ["src/checkout/main.go::checkout.PlaceOrder"]}` |  |
| localStorage/session | browser localStorage key session: user id (uuid v4) and currency code | src/frontend/gateways/Session.gateway.ts:11 | entità | src/frontend/gateways/Session.gateway.ts::getSession, src/frontend/gateways/Session.gateway.ts::setSessionValue | src/frontend/gateways/Session.gateway.ts::getSession | `{"writes": ["src/frontend/providers/Currency.provider.tsx:42"], "reads": ["src/frontend/gateways/Api.gateway.ts:11", "src/frontend/components/Footer/Footer.tsx:12", "src/frontend/providers/Currency.provider.tsx:9", "src/frontend/pages/_app.tsx:30"]}` |  |
| AsyncStorage/session | React Native AsyncStorage key holding the app's session | src/react-native-app/gateways/Session.gateway.ts:15 | entità | src/react-native-app/gateways/Session.gateway.ts:26, src/react-native-app/gateways/Session.gateway.ts:36 | src/react-native-app/gateways/Session.gateway.ts:23 |  |  |
| AsyncStorage/frontend_proxy_url | React Native AsyncStorage key holding the frontend proxy URL | src/react-native-app/utils/Settings.ts:6 | entità | src/react-native-app/utils/Settings.ts::setFrontendProxyURL | src/react-native-app/utils/Settings.ts::getFrontendProxyURL | `{"writes": ["src/react-native-app/app/(tabs)/settings.tsx:15"], "reads": ["src/react-native-app/utils/Request.ts:25", "src/react-native-app/components/ProductCard/ProductCard.tsx:20", "src/react-native-app/hooks/useTracer.ts:81"]}` |  |
| flagd/demo.flagd.json | the flag definitions file, src/flagd on the host: mounted at /etc/flagd in flagd, which reads it, and at /app/data in flagd-ui, which rewrites it through a temporary file and a rename | compose.yaml:724, compose.yaml:764, src/flagd-ui/config/prod.exs:22, compose.yaml:718 | filesystem | src/flagd-ui/lib/flagd_ui/storage.ex::write_state | src/flagd-ui/lib/flagd_ui/storage.ex::init | `{"writes": ["src/flagd-ui/lib/flagd_ui_web/live/dashboard.ex:67", "src/flagd-ui/lib/flagd_ui_web/live/advanced_editor.ex:78", "src/flagd-ui/lib/flagd_ui_web/controllers/feature_controller.ex:15", "src/flagd-ui/lib/flagd_ui/scheduler.ex:199", "src/flagd-ui/lib/flagd_ui/scheduler.ex:364"], "reads": ["src/flagd-ui/lib/flagd_ui_web/controllers/feature_controller.ex:8", "src/flagd-ui/lib/flagd_ui_web/live/dashboard.ex:15", "src/flagd-ui/lib/flagd_ui_web/live/advanced_editor.ex:11", "src/flagd-ui/lib/flagd_ui/scheduler.ex:135"]}` |  |
| load-generator/people.json | JSON file of fake customers, copied into the image and read once at import | src/load-generator/Dockerfile:21 | filesystem |  | src/load-generator/locustfile.py:127 |  |  |
| agent/fixtures/vcr_cassettes | VCR cassettes of the model's answers, one per LLM_MODEL, mounted from src/agent/fixtures; record_mode new_episodes lets vcrpy add a request it does not find | src/agent/src/agents/patch_vcr.py:200, compose.agent.yaml:30 | filesystem | src/agent/src/agents/patch_vcr.py:201 | src/agent/src/agents/llm.py::ChatLLM._agenerate, src/agent/src/agents/llm.py::ChatLLM._generate |  |  |
| ad memory/adsMap | in-memory Guava ImmutableListMultimap, category to ads, built at class load | src/ad/src/main/java/oteldemo/AdService.java:261 | entità | src/ad/src/main/java/oteldemo/AdService.java::createAdsMap | src/ad/src/main/java/oteldemo/AdService.java::getAdsByCategory, src/ad/src/main/java/oteldemo/AdService.java::getRandomAds |  |  |
| currency memory/currency_conversion | in-memory map, currency code to rate against the euro | src/currency/src/server.cpp:85 | entità |  | src/currency/src/server.cpp::CurrencyService.GetSupportedCurrencies, src/currency/src/server.cpp::CurrencyService.Convert |  |  |
| recommendation memory/cachedIds | in-memory list of product ids that grows at every miss, used only while the flag recommendationCacheFailure is on | src/recommendation/src/main/java/oteldemo/recommendation/RecommendationService.java:54 | entità | src/recommendation/src/main/java/oteldemo/recommendation/RecommendationService.java::getProductsFromLeakyCache | src/recommendation/src/main/java/oteldemo/recommendation/RecommendationService.java::getProductsFromLeakyCache |  |  |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| compose.yaml:273 | AD_ADDR | src/frontend/gateways/rpc/Ad.gateway.ts:7, src/frontend/next.config.js:16 |
| compose.yaml:137, compose.yaml:274 | CART_ADDR | src/checkout/main.go:228, src/frontend/gateways/rpc/Cart.gateway.ts:7, src/frontend/next.config.js:17 |
| compose.yaml:275 | CHECKOUT_ADDR | src/frontend/gateways/rpc/Checkout.gateway.ts:7, src/frontend/next.config.js:18 |
| compose.yaml:138, compose.yaml:276 | CURRENCY_ADDR | src/checkout/main.go:233, src/frontend/gateways/rpc/Currency.gateway.ts:7, src/frontend/next.config.js:19 |
| compose.yaml:139 | EMAIL_ADDR | src/checkout/main.go:238 |
| compose.yaml:140 | PAYMENT_ADDR | src/checkout/main.go:243 |
| compose.yaml:141, compose.yaml:277, compose.yaml:624 | PRODUCT_CATALOG_ADDR | src/checkout/main.go:223, src/frontend/gateways/rpc/ProductCatalog.gateway.ts:7, src/frontend/next.config.js:20, src/recommendation/src/main/resources/application.yaml:13 |
| compose.yaml:278 | RECOMMENDATION_ADDR | src/frontend/gateways/rpc/Recommendations.gateway.ts:7, src/frontend/next.config.js:21 |
| compose.yaml:142, compose.yaml:279 | SHIPPING_ADDR | src/checkout/main.go:218, src/frontend/gateways/http/Shipping.gateway.ts:6, src/frontend/next.config.js:22 |
| compose.yaml:671 | QUOTE_ADDR | src/shipping/src/shipping_service/quote.rs:52 |
| compose.full.yaml:26, compose.full.yaml:65, compose.full.yaml:132, compose.full.yaml:150 | KAFKA_ADDR | src/checkout/main.go:248, src/accounting/Consumer.cs:42, src/fraud-detection/src/main/kotlin/frauddetection/main.kt:50 |
| compose.full.yaml:27, compose.full.yaml:66, compose.full.yaml:133 | KAFKA_TOPIC | src/checkout/kafka/producer.go:19, src/accounting/Consumer.cs:31, src/fraud-detection/src/main/kotlin/frauddetection/main.kt:26 |
| compose.yaml:548, compose.full.yaml:33 | DB_CONNECTION_STRING | src/product-catalog/main.go:68, src/accounting/Consumer.cs:22, src/accounting/Consumer.cs:50 |
| compose.yaml:99 | VALKEY_ADDR | src/cart/src/Program.cs:25 |
| compose.yaml:100 | VALKEY_PASSWORD | src/cart/src/Program.cs:31 |
| compose.yaml:101 | VALKEY_TLS | src/cart/src/Program.cs:32 |
| compose.yaml:51, src/ad/Dockerfile:31 | AD_PORT | src/ad/src/main/java/oteldemo/AdService.java:100 |
| compose.yaml:52, src/ad/Dockerfile:32 | AD_PROMETHEUS_PORT | src/ad/src/main/java/oteldemo/AdService.java:106, src/otel-collector/otelcol-config.yml:89 |
| compose.yaml:96, compose.yaml:107, src/cart/src/Dockerfile:53 | CART_PORT |  |
| compose.yaml:136, src/checkout/Dockerfile:31 | CHECKOUT_PORT | src/checkout/main.go:165 |
| compose.yaml:198, src/currency/Dockerfile:57 | CURRENCY_PORT | src/currency/Dockerfile:60, src/currency/src/server.cpp:352 |
| compose.yaml:235, src/email/Dockerfile:26 | EMAIL_PORT | src/email/email_server.rb:18 |
| compose.yaml:271 | PORT |  |
| compose.yaml:272, compose.tests.yaml:18, compose.tests.yaml:19 | FRONTEND_ADDR | src/frontend/cypress.config.ts:14 |
| compose.yaml:488, src/payment/Dockerfile:37 | PAYMENT_PORT | src/payment/index.js:58 |
| compose.yaml:536, src/product-catalog/Dockerfile:30 | PRODUCT_CATALOG_PORT | src/product-catalog/main.go:188 |
| compose.yaml:591, src/quote/Dockerfile:37 | QUOTE_PORT | src/quote/public/index.php:100 |
| compose.yaml:623, src/recommendation/Dockerfile:27 | RECOMMENDATION_PORT | src/recommendation/src/main/resources/application.yaml:9 |
| compose.yaml:670, src/shipping/Dockerfile:45 | SHIPPING_PORT | src/shipping/src/main.rs:29, src/shipping/src/healthcheck.rs:9 |
| compose.yaml:199, compose.yaml:487, compose.yaml:586, compose.yaml:669 | IPV6_ENABLED | src/currency/src/server.cpp:283, src/payment/index.js:51, src/quote/public/index.php:93, src/shipping/src/main.rs:36 |
| compose.yaml:53, compose.yaml:97, compose.yaml:134, compose.yaml:236, compose.yaml:289, compose.yaml:454, compose.yaml:489, compose.yaml:537, compose.yaml:625, compose.yaml:672, compose.full.yaml:63, compose.agent.yaml:50 | FLAGD_HOST | src/email/email_server.rb:23, src/agent/src/agents/feature_flags.py:16, src/load-generator/locustfile.py:95, src/frontend-proxy/envoy.tmpl.yaml:236 |
| compose.yaml:54, compose.yaml:98, compose.yaml:135, compose.yaml:237, compose.yaml:290, compose.yaml:455, compose.yaml:490, compose.yaml:538, compose.yaml:626, compose.yaml:673, compose.yaml:721, compose.full.yaml:64, compose.agent.yaml:51 | FLAGD_PORT | src/email/email_server.rb:24, src/agent/src/agents/feature_flags.py:17, src/frontend-proxy/envoy.tmpl.yaml:237 |
| compose.yaml:456, compose.yaml:722 | FLAGD_OFREP_PORT | src/load-generator/locustfile.py:95 |
| compose.yaml:742, src/flagd-ui/Dockerfile:109 | FLAGD_UI_PORT | src/flagd-ui/config/runtime.exs:46, src/frontend-proxy/envoy.tmpl.yaml:250 |
| compose.yaml:748 | SECRET_KEY_BASE | src/flagd-ui/config/runtime.exs:33 |
| compose.yaml:749 | PHX_HOST | src/flagd-ui/config/runtime.exs:45 |
| src/flagd-ui/rel/overlays/bin/server:5 | PHX_SERVER | src/flagd-ui/config/runtime.exs:22 |
| compose.yaml:282 | ENV_PLATFORM | src/frontend/pages/_document.tsx:8, src/frontend/next.config.js:23 |
| compose.yaml:287 | WEB_OTEL_SERVICE_NAME | src/frontend/pages/_document.tsx:8 |
| compose.yaml:284 | PUBLIC_OTEL_EXPORTER_OTLP_TRACES_ENDPOINT | src/frontend/pages/_document.tsx:8, src/frontend/next.config.js:26 |
| compose.yaml:288, compose.yaml:350, compose.yaml:406, compose.yaml:784, compose.yaml:876 | OTEL_COLLECTOR_HOST | src/frontend/pages/_document.tsx:8, src/frontend-proxy/envoy.tmpl.yaml:184, src/otel-collector/otelcol-config.yml:15, src/otel-collector/otelcol-ebpf-profiling.yml:20, src/jaeger/config.yml:23, src/image-provider/nginx.conf.template:11, src/telemetry-docs/nginx.conf.template:20, test/telemetry/conftest.py:58 |
| compose.yaml:55, compose.yaml:102, compose.yaml:144, compose.yaml:201, compose.yaml:238, compose.yaml:280, compose.yaml:446, compose.yaml:491, compose.yaml:540, compose.yaml:587, compose.yaml:627, compose.yaml:674, compose.yaml:710, compose.yaml:743, compose.full.yaml:28, compose.full.yaml:67, compose.agent.yaml:121 | OTEL_EXPORTER_OTLP_ENDPOINT | src/flagd-ui/config/runtime.exs:40 |
|  | OTEL_EXPORTER_OTLP_TRACES_ENDPOINT | src/frontend/next.config.js:24 |
| compose.yaml:60, compose.yaml:106, compose.yaml:150, compose.yaml:205, compose.yaml:242, compose.yaml:283, compose.yaml:496, compose.yaml:545, compose.yaml:594, compose.yaml:631, compose.yaml:677, compose.yaml:786, compose.agent.yaml:49, compose.agent.yaml:89, compose.agent.yaml:120 | OTEL_SERVICE_NAME | src/frontend/next.config.js:25, src/payment/logger.js:9, src/agent/run.py:24, src/mcp/run.py:21, src/image-provider/nginx.conf.template:15, src/telemetry-docs/nginx.conf.template:27 |
| compose.observability.yaml:207, compose.observability.yaml:215, compose.agent.yaml:124 | OPAMP_SERVER_ENDPOINT | src/cart/src/Program.cs:97, src/product-catalog/opamp.go:45, src/chatbot/src/opamp.py:136 |
| compose.observability.yaml:208, compose.observability.yaml:216, compose.agent.yaml:125 | OPAMP_SERVER_TLS_INSECURE_SKIP_VERIFY | src/cart/src/Program.cs:99, src/product-catalog/opamp.go:140, src/chatbot/src/opamp.py:142 |
| compose.yaml:444 | LOCUST_HTTP_USER_WEIGHT | src/load-generator/locustfile.py:142 |
| compose.yaml:445 | LOCUST_BROWSER_USER_WEIGHT | src/load-generator/locustfile.py:267 |
| compose.yaml:443 | LOCUST_BROWSER_TRAFFIC_ENABLED | src/load-generator/locustfile.py:263 |
| compose.yaml:440 | LOCUST_HOST |  |
| compose.agent.yaml:37, compose.agent.yaml:116, compose.agent.yaml:146 | AGENT_ENDPOINT | src/chatbot/src/chat_interface/chat_interface.py:151, src/load-generator/locustfile.py:138, test/telemetry/conftest.py:61 |
| compose.agent.yaml:38, compose.agent.yaml:115, compose.agent.yaml:147, src/agent/Dockerfile:22 | AGENT_PORT | src/agent/src/agents/agents.py:111, src/chatbot/src/chat_interface/chat_interface.py:151, src/load-generator/locustfile.py:139, test/telemetry/conftest.py:62 |
| compose.agent.yaml:34, compose.agent.yaml:84 | MCP_ENDPOINT | src/agent/src/agents/agents.py:45, test/telemetry/conftest.py:65 |
| compose.agent.yaml:35, compose.agent.yaml:85, src/mcp/Dockerfile:22 | MCP_PORT | src/agent/src/agents/agents.py:45, src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:19, test/telemetry/conftest.py:66 |
| compose.agent.yaml:36 | MCP_ENABLED | src/agent/src/agents/agents.py:51, src/agent/src/agents/agents.py:64 |
| compose.agent.yaml:33 | GRAPH_RECURSION_LIMIT | src/agent/src/agents/agents.py:44 |
| compose.agent.yaml:39 | LLM_BASE_URL | src/agent/src/agents/llm.py:32 |
| compose.agent.yaml:40 | LLM_MODEL | src/agent/src/agents/llm.py:24 |
| compose.agent.yaml:41 | LLM_TLS_VERIFY | src/agent/src/agents/llm.py:26 |
| compose.agent.yaml:42, compose.agent.yaml:45 | API_KEY | src/agent/src/agents/llm.py:35 |
| compose.agent.yaml:43 | USE_VCR | src/agent/src/agents/llm.py:25, src/agent/src/agents/patch_vcr.py:32 |
| compose.agent.yaml:44 | VCR_MATCH_THRESHOLD | src/agent/src/agents/patch_vcr.py:105 |
| compose.agent.yaml:46, compose.agent.yaml:87 | APPLICATION_ENDPOINT | src/shared/tools.py:16 |
| compose.agent.yaml:117, src/chatbot/Dockerfile:21 | CHATBOT_PORT | src/chatbot/src/chat_interface/chat_interface.py:148, src/frontend-proxy/envoy.tmpl.yaml:329, test/telemetry/conftest.py:70 |
| compose.agent.yaml:118 | CHATBOT_ROOT_PATH | src/chatbot/src/chat_interface/chat_interface.py:152 |
| compose.yaml:337, compose.yaml:358, src/frontend-proxy/Dockerfile:17 | ENVOY_PORT | src/frontend-proxy/envoy.tmpl.yaml:9, test/telemetry/conftest.py:79 |
| compose.yaml:341 | FRONTEND_HOST | src/frontend-proxy/envoy.tmpl.yaml:210 |
| compose.yaml:269, compose.yaml:340, src/frontend/Dockerfile:58 | FRONTEND_PORT | src/frontend-proxy/envoy.tmpl.yaml:211, src/frontend/cypress.config.ts:14 |
| compose.yaml:352, compose.yaml:405, src/image-provider/Dockerfile:11 | IMAGE_PROVIDER_PORT | src/image-provider/nginx.conf.template:22, src/frontend-proxy/envoy.tmpl.yaml:224, src/otel-collector/otelcol-config.yml:30 |
| compose.yaml:368, compose.yaml:783, src/telemetry-docs/Dockerfile:50 | TELEMETRY_DOCS_PORT | src/frontend-proxy/envoy.tmpl.yaml:316, src/telemetry-docs/nginx.conf.template:34 |
|  | EXPO_PUBLIC_FRONTEND_PROXY_PORT | src/react-native-app/utils/Settings.ts:14 |
| compose.observability.yaml:32 | MEMORY_MAX_TRACES | src/jaeger/config.yml:43 |
| Makefile:241, Makefile:259, Makefile:278 | TEST_SCOPE | test/telemetry/conftest.py:85, test/telemetry/test_agentic.py:18 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | ports | needs | note | in_daodan | shell | also_in | port | port_in | surface | runner | scope | env | before | targets | evidence | from_docs | configured_in | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  |  |  | . | make, start | project | dichiarato | Makefile:313 | start: | Starts the whole demo with the observability stack: the services, Kafka with accounting and fraud detection, Jaeger, Prometheus, OpenSearch, Grafana and OpAMP. | yes | `[{"service": "frontend-proxy", "port": 8080, "port_in": "Makefile:317"}, {"service": "frontend-proxy, Envoy admin", "port": 10000, "port_in": "src/frontend-proxy/Dockerfile:18"}]` | `{"tools": [{"name": "make", "at": "Makefile:313"}, {"name": "docker compose", "at": "Makefile:16"}], "files": [{"name": ".env", "at": "Makefile:17"}, {"name": ".env.override", "at": "Makefile:17"}]}` | Every interface opens from the proxy on port 8080: /, /feature/, /loadgen/, /jaeger/ui, /grafana/, /telemetry/. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  | Makefile | . | $(DOCKER_COMPOSE_CMD), $(DOCKER_COMPOSE_ENV), $(DOCKER_COMPOSE_FILES), up, --force-recreate, --remove-orphans, --detach | project | dichiarato | Makefile:314 | $(DOCKER_COMPOSE_FILES) up --force-recreate --remove-orphans --detach | The line of make start: docker compose with the two environment files and compose.yaml, compose.full.yaml, compose.observability.yaml and compose.extras.yaml. | yes | `[{"service": "frontend-proxy", "port": 8080, "port_in": "Makefile:317"}]` | `{"tools": [{"name": "docker compose", "at": "Makefile:16"}], "files": [{"name": ".env", "at": "Makefile:17"}, {"name": ".env.override", "at": "Makefile:17"}]}` | DOCKER_COMPOSE_CMD is docker compose (Makefile:16), DOCKER_COMPOSE_ENV is --env-file .env --env-file .env.override (Makefile:17), DOCKER_COMPOSE_FILES is the four -f (Makefile:33). | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | make, start-minimal | project | dichiarato | Makefile:325 | start-minimal: | Starts the minimal demo with the observability stack, without Kafka, accounting and fraud detection. | yes | `[{"service": "frontend-proxy", "port": 8080, "port_in": "Makefile:329"}]` | `{"tools": [{"name": "make", "at": "Makefile:325"}, {"name": "docker compose", "at": "Makefile:16"}], "files": [{"name": ".env", "at": "Makefile:17"}, {"name": ".env.override", "at": "Makefile:17"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  | Makefile | . | $(DOCKER_COMPOSE_CMD), $(DOCKER_COMPOSE_ENV), $(DOCKER_COMPOSE_FILES_CORE), $(DOCKER_COMPOSE_FILES_OBSERVABILITY), $(DOCKER_COMPOSE_FILES_EXTRAS), up, --force-recreate, --remove-orphans, --detach | project | dichiarato | Makefile:326 | $(DOCKER_COMPOSE_FILES_CORE) $(DOCKER_COMPOSE_FILES_OBSERVABILITY) | The line of make start-minimal: compose.yaml, compose.observability.yaml and compose.extras.yaml. | yes |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | make, start-no-o11y | project | dichiarato | Makefile:337 | start-no-o11y: | Starts the full demo without the observability stack. | yes | `[{"service": "frontend-proxy", "port": 8080, "port_in": "Makefile:341"}]` | `{"tools": [{"name": "make", "at": "Makefile:337"}, {"name": "docker compose", "at": "Makefile:16"}], "files": [{"name": ".env", "at": "Makefile:17"}, {"name": ".env.override", "at": "Makefile:17"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  | Makefile | . | $(DOCKER_COMPOSE_CMD), $(DOCKER_COMPOSE_ENV), $(DOCKER_COMPOSE_FILES_FULL), $(DOCKER_COMPOSE_FILES_EXTRAS), up, --force-recreate, --remove-orphans, --detach | project | dichiarato | Makefile:338 | $(DOCKER_COMPOSE_FILES_FULL) $(DOCKER_COMPOSE_FILES_EXTRAS) up | The line of make start-no-o11y: compose.yaml, compose.full.yaml and compose.extras.yaml. | yes |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | make, start-minimal-no-o11y | project | dichiarato | Makefile:347 | start-minimal-no-o11y: | Starts the minimal demo without the observability stack: the smallest system that runs. | yes | `[{"service": "frontend-proxy", "port": 8080, "port_in": "Makefile:351"}]` | `{"tools": [{"name": "make", "at": "Makefile:347"}, {"name": "docker compose", "at": "Makefile:16"}], "files": [{"name": ".env", "at": "Makefile:17"}, {"name": ".env.override", "at": "Makefile:17"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  | Makefile | . | $(DOCKER_COMPOSE_CMD), $(DOCKER_COMPOSE_ENV), $(DOCKER_COMPOSE_FILES_CORE), $(DOCKER_COMPOSE_FILES_EXTRAS), up, --force-recreate, --remove-orphans, --detach | project | dichiarato | Makefile:348 | $(DOCKER_COMPOSE_FILES_CORE) $(DOCKER_COMPOSE_FILES_EXTRAS) up | The line of make start-minimal-no-o11y: compose.yaml and compose.extras.yaml. | yes |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | make, start-profiling | project | dichiarato | Makefile:357 | start-profiling: | Starts the full demo with the eBPF profiler and Firepit under /profiles/. | yes | `[{"service": "frontend-proxy", "port": 8080, "port_in": "Makefile:361"}]` | `{"tools": [{"name": "make", "at": "Makefile:357"}, {"name": "docker compose", "at": "Makefile:16"}], "files": [{"name": ".env", "at": "Makefile:17"}, {"name": ".env.override", "at": "Makefile:17"}]}` | The profiler runs privileged with the host's pid namespace (compose.profiling.yaml:16). | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  | Makefile | . | $(DOCKER_COMPOSE_CMD), $(DOCKER_COMPOSE_ENV), $(DOCKER_COMPOSE_FILES_FULL), $(DOCKER_COMPOSE_FILES_OBSERVABILITY), $(DOCKER_COMPOSE_FILES_PROFILING), $(DOCKER_COMPOSE_FILES_EXTRAS), up, --force-recreate, --remove-orphans, --detach | project | dichiarato | Makefile:358 | $(DOCKER_COMPOSE_FILES_PROFILING) | The line of make start-profiling: it adds compose.profiling.yaml. | yes |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | make, start-agentic | project | dichiarato | Makefile:369 | start-agentic: | Starts the full demo plus the agent, the MCP server and the chatbot under /chatbot/. | yes | `[{"service": "frontend-proxy", "port": 8080, "port_in": "Makefile:373"}]` | `{"tools": [{"name": "make", "at": "Makefile:369"}, {"name": "docker compose", "at": "Makefile:16"}], "files": [{"name": ".env", "at": "Makefile:17"}, {"name": ".env.override", "at": "Makefile:17"}], "env": [{"name": "LLM_BASE_URL", "at": "compose.agent.yaml:39"}, {"name": "API_KEY", "at": "compose.agent.yaml:42"}, {"name": "USE_VCR", "at": "compose.agent.yaml:43"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  | Makefile | . | $(DOCKER_COMPOSE_CMD), $(DOCKER_COMPOSE_ENV), $(DOCKER_COMPOSE_FILES), $(DOCKER_COMPOSE_FILES_AGENT), up, --force-recreate, --remove-orphans, --detach | project | dichiarato | Makefile:370 | $(DOCKER_COMPOSE_FILES_AGENT) up --force-recreate | The line of make start-agentic: it adds compose.agent.yaml. | yes |  |  |  | not measured | yes | Makefile:272 |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  | Frontend |  | . | make, start | project | dichiarato | Makefile:317 | for the demo UI | The shop inside the started demo: http://localhost:8080 through the frontend proxy. | yes |  |  |  | not measured |  |  | 8080 | Makefile:317 | web |  |  |  |  |  |  |  |  |  |
| starts |  | Flagd UI |  | . | make, start | project | dichiarato | Makefile:321 | to change feature flags | The Flagd UI inside the started demo: http://localhost:8080/feature/. | yes |  |  |  | not measured |  |  | 8080 | Makefile:321 | web |  |  |  |  |  |  |  |  |  |
| starts |  | Grafana |  | . | make, start | project | dichiarato | Makefile:319 | for the Grafana UI | Grafana inside the started demo: http://localhost:8080/grafana/. | yes |  |  | No command starts Grafana alone: it is an image of others with the configuration of src/grafana. | not measured |  |  | 8080 | Makefile:319 | web |  |  |  |  |  |  |  |  |  |
| starts |  | Telemetry documentation |  | . | make, start | project | dichiarato | Makefile:322 | Weaver generated telemetry documentation | The telemetry documentation inside the started demo: http://localhost:8080/telemetry/. | yes |  |  |  | not measured |  |  | 8080 | Makefile:322 | web |  |  |  |  |  |  |  |  |  |
| starts |  | Chatbot |  | . | make, start-agentic | project | dichiarato | Makefile:379 | http://localhost:8080/chatbot/ | The chatbot inside the demo started with the agent: http://localhost:8080/chatbot/. | yes |  |  |  | not measured |  |  | 8080 | Makefile:379 | web |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | make, run-telemetry-tests | project | dichiarato | Makefile:234 | run-telemetry-tests: start | Starts the full demo, builds the image of the telemetry tests, runs it on the demo's network with TEST_SCOPE=full and then stops the demo. | yes |  | `{"commands": [{"name": "make start", "at": "Makefile:234"}], "tools": [{"name": "docker", "at": "Makefile:15"}], "files": [{"name": ".env", "at": "Makefile:240"}, {"name": ".env.override", "at": "Makefile:236"}]}` |  | not measured |  |  |  |  |  | pytest | integration |  |  |  |  |  |  |  |
| tests |  |  |  | . | make, run-telemetry-tests | ci | dichiarato | .github/workflows/run-telemetry-tests.yml:164 | make run-telemetry-tests | The job Telemetry Tests (full): it loads the images built by the earlier job and runs make run-telemetry-tests. | yes |  | `{"tools": [{"name": "docker", "at": ".github/workflows/run-telemetry-tests.yml:150"}, {"name": "zstd", "at": ".github/workflows/run-telemetry-tests.yml:150"}], "commands": [{"name": "make build", "at": ".github/workflows/run-telemetry-tests.yml:106"}]}` |  | not measured |  |  |  |  |  | pytest | integration | `{"WARMUP_SECONDS": "300", "POLL_TIMEOUT": "240", "WARMUP_PROBE_TIMEOUT": "180", "PYTEST_ADDOPTS": "--capture=tee-sys --maxfail=1"}` | `[{"root": ".", "argv": ["zstd", "-d", "-c", "demo-images.tar.zst", "\|", "docker", "load"], "declared_in": ".github/workflows/run-telemetry-tests.yml:150"}, {"root": ".", "argv": ["touch", ".env.override"], "declared_in": ".github/workflows/run-telemetry-tests.yml:153"}]` |  |  |  |  |  |
| tests |  |  |  | . | make, run-telemetry-tests-minimal | project | dichiarato | Makefile:253 | run-telemetry-tests-minimal: start-minimal | As run-telemetry-tests on the minimal demo, with TEST_SCOPE=minimal. | yes |  | `{"commands": [{"name": "make start-minimal", "at": "Makefile:253"}], "tools": [{"name": "docker", "at": "Makefile:15"}]}` |  | not measured |  |  |  |  |  | pytest | integration |  |  |  |  |  |  |  |
| tests |  |  |  | . | make, run-telemetry-tests-minimal | ci | dichiarato | .github/workflows/run-telemetry-tests.yml:210 | make run-telemetry-tests-minimal | The job Telemetry Tests (minimal). | yes |  |  |  | not measured |  |  |  |  |  | pytest | integration | `{"WARMUP_SECONDS": "300", "POLL_TIMEOUT": "240", "WARMUP_PROBE_TIMEOUT": "180", "PYTEST_ADDOPTS": "--capture=tee-sys --maxfail=1"}` | `[{"root": ".", "argv": ["zstd", "-d", "-c", "demo-images.tar.zst", "\|", "docker", "load"], "declared_in": ".github/workflows/run-telemetry-tests.yml:198"}, {"root": ".", "argv": ["touch", ".env.override"], "declared_in": ".github/workflows/run-telemetry-tests.yml:201"}]` |  |  |  |  |  |
| tests |  |  |  | . | make, run-telemetry-tests-agentic | project | dichiarato | Makefile:271 | run-telemetry-tests-agentic: | Starts the demo with agent, MCP and chatbot, runs the tests with TEST_SCOPE=agentic and then stops the demo. | yes |  | `{"tools": [{"name": "docker compose", "at": "Makefile:272"}], "env": [{"name": "USE_VCR", "at": "compose.agent.yaml:43"}]}` |  | not measured |  |  |  |  |  | pytest | integration |  |  |  |  |  |  |  |
| tests |  |  |  | . | make, run-telemetry-tests-agentic | ci | dichiarato | .github/workflows/run-agentic-telemetry-tests.yml:190 | make run-telemetry-tests-agentic | The job Agentic Telemetry Tests. | yes |  | `{"commands": [{"name": "make build-agentic", "at": ".github/workflows/run-agentic-telemetry-tests.yml:137"}]}` |  | not measured |  |  |  |  |  | pytest | integration | `{"WARMUP_SECONDS": "300", "POLL_TIMEOUT": "240", "WARMUP_PROBE_TIMEOUT": "180", "PYTEST_ADDOPTS": "--capture=tee-sys --maxfail=1"}` | `[{"root": ".", "argv": ["zstd", "-d", "-c", "demo-images.tar.zst", "\|", "docker", "load"], "declared_in": ".github/workflows/run-agentic-telemetry-tests.yml:178"}, {"root": ".", "argv": ["touch", ".env.override"], "declared_in": ".github/workflows/run-agentic-telemetry-tests.yml:181"}]` |  |  |  |  |  |
| builds |  |  |  | . | make, build | project | dichiarato | Makefile:177 | build: | Builds the images of every service of the full demo; with service=NAME it builds one. | yes |  | `{"tools": [{"name": "docker compose", "at": "Makefile:16"}], "files": [{"name": ".env.override", "at": "Makefile:17"}]}` |  | not measured |  |  |  |  |  |  |  |  |  | opentelemetry-demo |  |  |  |  |
| builds |  |  | Makefile | . | $(DOCKER_COMPOSE_CMD), $(DOCKER_COMPOSE_ENV), $(DOCKER_COMPOSE_FILES), build | project | dichiarato | Makefile:181 | $(DOCKER_COMPOSE_FILES) build | The line of make build without a service. | yes |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  | Makefile | . | $(DOCKER_COMPOSE_CMD), $(DOCKER_COMPOSE_ENV), $(DOCKER_COMPOSE_FILES), build, $(service) | project | dichiarato | Makefile:179 | build $(service) | The line of make build service=NAME: it builds the image of one Compose service. | yes |  |  |  | not measured | yes | Makefile:408 |  |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | make, build | ci | dichiarato | .github/workflows/run-telemetry-tests.yml:106 | make build | The job Build demo images of the telemetry tests. | yes |  | `{"tools": [{"name": "docker buildx", "at": ".github/workflows/run-telemetry-tests.yml:100"}]}` |  | not measured |  |  |  |  |  |  |  |  | `[{"root": ".", "argv": ["touch", ".env.override"], "declared_in": ".github/workflows/run-telemetry-tests.yml:103"}]` |  |  |  |  |  |
| builds |  |  |  | . | make, build-agentic | project | dichiarato | Makefile:188 | build-agentic: | Builds every image, agent, mcp and chatbot included. | yes |  |  |  | not measured |  |  |  |  |  |  |  |  |  | src/agent, src/mcp, src/chatbot, src/shared |  |  |  |  |
| builds |  |  | Makefile | . | $(DOCKER_COMPOSE_CMD), $(DOCKER_COMPOSE_ENV), $(DOCKER_COMPOSE_FILES), $(DOCKER_COMPOSE_FILES_AGENT), build | project | dichiarato | Makefile:189 | $(DOCKER_COMPOSE_FILES_AGENT) build | The line of make build-agentic. | yes |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | make, build-agentic | ci | dichiarato | .github/workflows/run-agentic-telemetry-tests.yml:137 | make build-agentic | The job Build demo images of the agentic tests. | yes |  |  |  | not measured |  |  |  |  |  |  |  |  | `[{"root": ".", "argv": ["touch", ".env.override"], "declared_in": ".github/workflows/run-agentic-telemetry-tests.yml:134"}]` |  |  |  |  |  |
| builds |  |  |  | . | make, build-multiplatform | project | dichiarato | Makefile:209 | build-multiplatform: | Builds the images for amd64 and arm64 with buildx bake and loads them into the local registry. | yes |  | `{"commands": [{"name": "make create-multiplatform-builder", "at": "Makefile:197"}], "tools": [{"name": "docker buildx", "at": "Makefile:211"}], "files": [{"name": ".env.override", "at": "Makefile:211"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  | Makefile | . | set, -a;, ., ./.env.override;, set, +a, &&, docker, buildx, bake, $(DOCKER_COMPOSE_FILES), --load, --set, *.platform=linux/amd64,linux/arm64 | project | dichiarato | Makefile:211 | docker buildx bake $(DOCKER_COMPOSE_FILES) --load | The line of make build-multiplatform. | yes |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | opentelemetry-demo |  |  | . | make, docker-generate-protobuf | project | dichiarato | Makefile:294 | docker-generate-protobuf: | Regenerates with Docker the checked-in protobuf code of checkout, product-catalog, currency and frontend from pb/demo.proto. |  |  | `{"tools": [{"name": "docker", "at": "docker-gen-proto.sh:14"}], "files": [{"name": ".env", "at": "docker-gen-proto.sh:10"}]}` | The script sources ./.env to read OPENTELEMETRY_CPP_VERSION. | not measured |  |  |  |  |  |  |  |  |  | github.com/open-telemetry/opentelemetry-demo/src/checkout, github.com/opentelemetry/opentelemetry-demo/src/product-catalog, currency, demo-proto, frontend |  |  |  |  |
| prepares | opentelemetry-demo |  | Makefile | . | ./docker-gen-proto.sh | project | dichiarato | Makefile:295 | ./docker-gen-proto.sh | The line of make docker-generate-protobuf. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | github.com/open-telemetry/opentelemetry-demo/src/checkout, github.com/opentelemetry/opentelemetry-demo/src/product-catalog, currency, demo-proto, frontend |  |  |  |  |
| prepares | opentelemetry-demo |  |  | . | make, clean, docker-generate-protobuf | ci | dichiarato | .github/workflows/component-build-images.yml:53 | make clean docker-generate-protobuf | The job protobufcheck: it deletes and regenerates the protobuf code, then make check-clean-work-tree checks that nothing changed. |  |  |  |  | not measured |  | .github/workflows/dependabot-auto-update-protobuf-diff.yml:34 |  |  |  |  |  |  |  | github.com/open-telemetry/opentelemetry-demo/src/checkout, github.com/opentelemetry/opentelemetry-demo/src/product-catalog, currency, demo-proto, frontend |  |  |  |  |
| prepares | opentelemetry-demo |  | docker-gen-proto.sh | . | docker, run, --rm, -v, $(pwd):/build, "$1-genproto", protoc, -I, /build/pb, /build/pb/demo.proto, --go_out="./src/$1/", --go-grpc_out="./src/$1/" | project | dichiarato | docker-gen-proto.sh:16 | protoc -I /build/pb /build/pb/demo.proto --go_out= | gen_proto_go: generates genproto/oteldemo of the two Go modules inside the image that has protoc-gen-go. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  | `[{"root": ".", "argv": ["docker", "build", "-f", "\"src/$1/genproto/Dockerfile\"", "-t", "\"$1-genproto\"", "."], "declared_in": "docker-gen-proto.sh:14"}]` | github.com/open-telemetry/opentelemetry-demo/src/checkout, github.com/opentelemetry/opentelemetry-demo/src/product-catalog |  |  |  |  |
| prepares | opentelemetry-demo |  | docker-gen-proto.sh | . | docker, run, --rm, -v, $(pwd):/build, "$1-genproto", cp, -r, "/$1/build/generated", "/build/src/$1/build/" | project | dichiarato | docker-gen-proto.sh:23 | /build/generated | gen_proto_cpp: copies out of the image the C++ code generated by the target demo-proto. |  |  | `{"env": [{"name": "OPENTELEMETRY_CPP_VERSION", "at": "docker-gen-proto.sh:21"}]}` |  | not measured | yes |  |  |  |  |  |  |  | `[{"root": ".", "argv": ["docker", "build", "--build-arg", "OPENTELEMETRY_CPP_VERSION=${OPENTELEMETRY_CPP_VERSION}", "-f", "\"src/$1/genproto/Dockerfile\"", "-t", "\"$1-genproto\"", "."], "declared_in": "docker-gen-proto.sh:21"}]` | currency, demo-proto |  |  |  |  |
| prepares | opentelemetry-demo |  | docker-gen-proto.sh | . | docker, run, --rm, -e, SERVICE=$1, -v, $(pwd):/build, "$1-genproto", /bin/sh, -c, mkdir -p /build/src/$SERVICE/protos && protoc -I /build/pb --plugin=protoc-gen-ts_proto=/app/node_modules/.bin/protoc-gen-ts_proto --ts_proto_opt=esModuleInterop=true --ts_proto_out="/build/src/$SERVICE/protos" --ts_proto_opt=outputServices=grpc-js /build/pb/demo.proto | project | dichiarato | docker-gen-proto.sh:29 | docker run --rm -e SERVICE=$1 | gen_proto_ts: generates src/frontend/protos/demo.ts with ts-proto. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  | `[{"root": ".", "argv": ["docker", "build", "-f", "\"src/$1/genproto/Dockerfile\"", "-t", "\"$1-genproto\"", "."], "declared_in": "docker-gen-proto.sh:28"}]` | frontend |  |  |  |  |
| prepares | opentelemetry-demo |  |  | . | make, generate-protobuf | project | dichiarato | Makefile:290 | generate-protobuf: | Generates or copies demo.proto into every service without Docker, to compile and for the IDE. |  |  | `{"tools": [{"name": "protoc, cargo and the other tools the script names", "at": "ide-gen-proto.sh:8"}]}` | For shipping it copies demo.proto and runs cargo build, although the crate has no build.rs. | not measured |  |  |  |  |  |  |  |  |  | Accounting, cart, github.com/open-telemetry/opentelemetry-demo/src/checkout, frontend, react-native-app, payment, github.com/opentelemetry/opentelemetry-demo/src/product-catalog, shipping |  |  |  |  |
| prepares | opentelemetry-demo |  | Makefile | . | ./ide-gen-proto.sh | project | dichiarato | Makefile:291 | ./ide-gen-proto.sh | The line of make generate-protobuf. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | Accounting, cart, github.com/open-telemetry/opentelemetry-demo/src/checkout, frontend, react-native-app, payment, github.com/opentelemetry/opentelemetry-demo/src/product-catalog, shipping |  |  |  |  |
| prepares | opentelemetry-demo |  | ide-gen-proto.sh | src/checkout | protoc, -I, ../../pb, ./../../pb/demo.proto, --go_out=./, --go-grpc_out=./ | project | dichiarato | ide-gen-proto.sh:32 | protoc -I ../../pb ./../../pb/demo.proto | gen_proto_go without Docker, run in the folder of each of the two Go modules. |  |  |  | root is the folder of the first module; the script does cd into src/$1 for checkout and for product-catalog. | not measured |  |  |  |  |  |  |  |  |  | github.com/open-telemetry/opentelemetry-demo/src/checkout, github.com/opentelemetry/opentelemetry-demo/src/product-catalog |  |  |  |  |
| prepares | opentelemetry-demo |  | ide-gen-proto.sh | src/frontend | protoc, -I, ./pb, --plugin=./node_modules/.bin/protoc-gen-ts_proto, --ts_proto_opt=esModuleInterop=true, --ts_proto_out=./protos, --ts_proto_opt=outputServices=grpc-js, demo.proto | project | dichiarato | ide-gen-proto.sh:57 | --plugin=./node_modules/.bin/protoc-gen-ts_proto | gen_proto_ts without Docker, run in src/frontend and in src/react-native-app. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | `[{"root": "src/frontend", "argv": ["cp", "-r", "\"$base_dir\"/pb", "."], "declared_in": "ide-gen-proto.sh:55"}]` | frontend, react-native-app |  |  |  |  |
| prepares | opentelemetry-demo |  | Makefile | . | npm, install | project | dichiarato | Makefile:171 | npm install | Installs markdownlint-cli, the one dependency of the root package.json (make install-tools). |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | opentelemetry-demo |  |  | . | npm, ci | ci | dichiarato | .github/workflows/checks.yml:46 | npm ci | The job Markdown lint installs the root's dependencies. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/open-telemetry/opentelemetry-specification/internal/tools |  | Makefile | internal/tools | go, build, -o, $(MISSPELL_BINARY), github.com/client9/misspell/cmd/misspell | project | dichiarato | Makefile:61 | go build -o $(MISSPELL_BINARY) | Compiles misspell into internal/tools/bin (make misspell, make install-tools). |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/open-telemetry/opentelemetry-specification/internal/tools |  | Makefile | internal/tools | go, build, -o, $(ADDLICENSE_BINARY), github.com/google/addlicense | project | dichiarato | Makefile:64 | go build -o $(ADDLICENSE_BINARY) | Compiles addlicense into internal/tools/bin (make checklicense, make install-tools). |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Accounting |  |  | src/accounting | dotnet, restore, ./Accounting/Accounting.csproj, -r, linux-$TARGETARCH | project | dichiarato | src/accounting/Dockerfile:10 | dotnet restore | Restores the NuGet packages of the accounting project. |  |  | `{"files": [{"name": "pb/demo.proto copied to src/protos/demo.proto", "at": "src/accounting/Dockerfile:9"}]}` | In the image the project is copied to /src/Accounting, so the path in the words is the image's. | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Accounting |  |  | src/accounting | dotnet, build, ./Accounting.csproj, -r, linux-$TARGETARCH, -c, $BUILD_CONFIGURATION, -o, /app/build | project | dichiarato | src/accounting/Dockerfile:13 | dotnet build | Builds the accounting project, generating the C# classes from demo.proto. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | Accounting |  |  | src/accounting | dotnet, publish, ./Accounting.csproj, -r, linux-$TARGETARCH, -c, $BUILD_CONFIGURATION, -o, /app/publish, /p:UseAppHost=false | project | dichiarato | src/accounting/Dockerfile:20 | dotnet publish | Publishes Accounting.dll for the runtime image. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | Accounting |  |  | src/accounting | ./instrument.sh, dotnet, Accounting.dll | project | dichiarato | src/accounting/Dockerfile:36 | Accounting.dll | Starts the Kafka consumer of accounting under the OpenTelemetry .NET auto-instrumentation. |  |  | `{"services": [{"name": "kafka", "at": "compose.full.yaml:38"}, {"name": "astronomy-db", "at": "compose.full.yaml:33"}], "env": [{"name": "KAFKA_ADDR", "at": "src/accounting/Consumer.cs:42"}, {"name": "DB_CONNECTION_STRING", "at": "src/accounting/Consumer.cs:50"}]}` | A consumer: it listens on no port. instrument.sh is in the published output copied into /app (Dockerfile:27, 32); it is not a file of the checkout. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | src/ad |  |  | src/ad | ./gradlew, downloadRepos | project | dichiarato | src/ad/Dockerfile:13 | ./gradlew downloadRepos | Downloads the dependencies of the ad service. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | src/ad |  |  | src/ad | ./gradlew, installDist, -PprotoSourceDir=./proto | project | dichiarato | src/ad/Dockerfile:18 | ./gradlew installDist -PprotoSourceDir=./proto | Builds the ad service and its start script Ad, generating the gRPC code from demo.proto. |  |  | `{"files": [{"name": "pb/demo.proto copied to ./proto", "at": "src/ad/build.gradle:70"}]}` | Without -PprotoSourceDir the build takes the proto from the repository's pb folder (build.gradle:70). | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | src/ad |  |  | src/ad | ./build/install/opentelemetry-demo-ad/bin/Ad | project | dichiarato | src/ad/Dockerfile:35 | ./build/install/opentelemetry-demo-ad/bin/Ad | Starts the ad gRPC server with the OpenTelemetry Java agent. |  | `[{"service": "ad gRPC", "port": 9555, "port_in": "src/ad/Dockerfile:31"}, {"service": "ad Prometheus metrics", "port": 9465, "port_in": "src/ad/Dockerfile:32"}]` | `{"services": [{"name": "flagd", "at": "compose.yaml:75"}, {"name": "otel-collector", "at": "compose.yaml:73"}], "env": [{"name": "AD_PORT", "at": "src/ad/src/main/java/oteldemo/AdService.java:100"}, {"name": "FLAGD_HOST", "at": "compose.yaml:53"}], "commands": [{"name": "./gradlew installDist -PprotoSourceDir=./proto", "at": "src/ad/Dockerfile:18"}]}` |  | not measured |  |  | 9555 | src/ad/Dockerfile:31 |  |  |  |  |  |  |  |  |  |  |
| prepares | src/agent |  |  | src/agent | pip, install, --no-cache-dir, --require-hashes, -r, requirements.txt | project | dichiarato | src/agent/Dockerfile:16 | pip install --no-cache-dir --require-hashes -r requirements.txt | Installs the agent's pinned dependencies. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | src/agent |  |  | src/agent | python, run.py | project | dichiarato | src/agent/Dockerfile:25 | run.py | Starts the agent's FastAPI server with uvicorn. |  |  | `{"files": [{"name": "src/shared/tools.py copied to src/agents/tools.py", "at": "src/agent/Dockerfile:19"}, {"name": "fixtures/vcr_cassettes", "at": "src/agent/src/agents/patch_vcr.py:200"}], "services": [{"name": "mcp", "at": "compose.agent.yaml:58"}, {"name": "flagd", "at": "compose.agent.yaml:60"}], "env": [{"name": "LLM_BASE_URL", "at": "src/agent/src/agents/llm.py:32"}, {"name": "API_KEY", "at": "src/agent/src/agents/llm.py:35"}, {"name": "USE_VCR", "at": "src/agent/src/agents/llm.py:25"}, {"name": "MCP_ENABLED", "at": "src/agent/src/agents/agents.py:51"}, {"name": "APPLICATION_ENDPOINT", "at": "src/shared/tools.py:16"}]}` | In a plain checkout src/agents/tools.py is missing: the Dockerfile copies it from src/shared. | not measured |  |  | 8010 | src/agent/Dockerfile:22 |  |  |  |  |  |  |  |  |  |  |
| builds | cart |  |  | src/cart | dotnet, publish, ./src/cart.csproj, -r, linux-musl-$TARGETARCH, --no-restore, -o, /cart | project | dichiarato | src/cart/src/Dockerfile:38 | dotnet publish ./src/cart.csproj | Publishes the cart service as a self-contained binary, generating the gRPC code from demo.proto. |  |  | `{"files": [{"name": "pb/demo.proto in ./pb", "at": "src/cart/src/Dockerfile:24"}]}` | The words run in src/cart; the restore of the test project restores cart too. | not measured | yes |  |  |  |  |  |  |  | `[{"root": "src/cart", "argv": ["dotnet", "restore", "./tests/cart.tests.csproj", "-r", "linux-musl-$TARGETARCH"], "declared_in": "src/cart/src/Dockerfile:26"}]` |  |  |  |  |  |
| starts | cart |  |  | src/cart/src | ./cart | project | dichiarato | src/cart/src/Dockerfile:55 | ./cart | Starts the cart gRPC service; it exits when VALKEY_ADDR is missing. |  |  | `{"services": [{"name": "valkey-cart", "at": "compose.yaml:109"}, {"name": "flagd", "at": "compose.yaml:113"}], "env": [{"name": "VALKEY_ADDR", "at": "src/cart/src/Program.cs:25"}, {"name": "ASPNETCORE_HTTP_PORTS", "at": "compose.yaml:107"}, {"name": "FLAGD_HOST", "at": "compose.yaml:97"}]}` |  | not measured |  |  | 7070 | src/cart/src/Dockerfile:53 |  |  |  |  |  |  |  |  |  |  |
| tests | cart.tests |  |  | src/cart | dotnet, test, ./tests/cart.tests.csproj, --no-restore, --configuration, Release | project | dichiarato | src/cart/src/Dockerfile:30 | dotnet test ./tests/cart.tests.csproj | Runs the xUnit tests of the cart service in the test stage of its Dockerfile; the release stage depends on them. |  |  |  | The tests start the service in a test host with a store in memory, so no Valkey is needed. | not measured |  |  |  |  |  | dotnet test | unit |  | `[{"root": "src/cart", "argv": ["dotnet", "restore", "./tests/cart.tests.csproj", "-r", "linux-musl-$TARGETARCH"], "declared_in": "src/cart/src/Dockerfile:26"}]` | cart |  |  |  |  |
| prepares | src/chatbot |  |  | src/chatbot | pip, install, --no-cache-dir, --require-hashes, -r, requirements.txt | project | dichiarato | src/chatbot/Dockerfile:16 | pip install --no-cache-dir --require-hashes -r requirements.txt | Installs the chatbot's pinned dependencies. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | src/chatbot | Chatbot |  | src/chatbot | python, run.py | project | dichiarato | src/chatbot/Dockerfile:24 | run.py | Starts the Gradio chat page of the agent. |  |  | `{"services": [{"name": "agent", "at": "compose.agent.yaml:127"}], "env": [{"name": "AGENT_ENDPOINT", "at": "src/chatbot/src/chat_interface/chat_interface.py:151"}, {"name": "AGENT_PORT", "at": "src/chatbot/src/chat_interface/chat_interface.py:151"}, {"name": "CHATBOT_ROOT_PATH", "at": "src/chatbot/src/chat_interface/chat_interface.py:152"}]}` |  | not measured |  |  | 7860 | src/chatbot/Dockerfile:21 | web |  |  |  |  |  |  |  |  |  |
| prepares | github.com/open-telemetry/opentelemetry-demo/src/checkout |  |  | src/checkout | go, mod, download | project | dichiarato | src/checkout/Dockerfile:12 | go mod download | Downloads the Go modules of checkout. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/open-telemetry/opentelemetry-demo/src/checkout |  |  | src/checkout | go, build, -ldflags, -s -w, -o, checkout, main.go | project | dichiarato | src/checkout/Dockerfile:20 | go build -ldflags | Builds the static binary checkout. |  |  |  |  | not measured |  |  |  |  |  |  |  | `{"CGO_ENABLED": "0", "GOOS": "linux"}` |  |  |  |  |  |  |
| starts | github.com/open-telemetry/opentelemetry-demo/src/checkout |  |  | src/checkout | ./checkout | project | dichiarato | src/checkout/Dockerfile:33 | ./checkout | Starts the checkout gRPC server; it stops when one of the address variables is missing. |  |  | `{"services": [{"name": "cart", "at": "compose.yaml:158"}, {"name": "currency", "at": "compose.yaml:160"}, {"name": "email", "at": "compose.yaml:162"}, {"name": "payment", "at": "compose.yaml:164"}, {"name": "product-catalog", "at": "compose.yaml:166"}, {"name": "shipping", "at": "compose.yaml:168"}, {"name": "flagd", "at": "compose.yaml:172"}, {"name": "kafka", "at": "compose.full.yaml:135"}], "env": [{"name": "CHECKOUT_PORT", "at": "src/checkout/main.go:165"}, {"name": "SHIPPING_ADDR", "at": "src/checkout/main.go:218"}, {"name": "PRODUCT_CATALOG_ADDR", "at": "src/checkout/main.go:223"}, {"name": "CART_ADDR", "at": "src/checkout/main.go:228"}, {"name": "CURRENCY_ADDR", "at": "src/checkout/main.go:233"}, {"name": "EMAIL_ADDR", "at": "src/checkout/main.go:238"}, {"name": "PAYMENT_ADDR", "at": "src/checkout/main.go:243"}, {"name": "KAFKA_ADDR", "at": "src/checkout/main.go:248"}]}` |  | not measured |  |  | 5050 | src/checkout/Dockerfile:31 |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/open-telemetry/opentelemetry-demo/src/checkout |  |  | src/checkout | go, test, ./... | convention | dichiarato | src/checkout/go.mod:1 | module github.com/open-telemetry/opentelemetry-demo/src/checkout | Runs the Go tests of checkout: the main package and the money package. |  |  |  | No file of the project runs them: neither the Dockerfile nor a workflow. | not measured |  |  |  |  |  | go test | unit |  |  |  | src/checkout/main_test.go:29, src/checkout/money/money_test.go:16 |  |  |  |
| prepares | currency |  |  | src/currency | git, clone, --depth, 1, --branch, v${OPENTELEMETRY_CPP_VERSION}, https://github.com/open-telemetry/opentelemetry-cpp | project | dichiarato | src/currency/Dockerfile:28 | git clone --depth 1 --branch v${OPENTELEMETRY_CPP_VERSION} | Clones opentelemetry-cpp at the pinned version; the same RUN then configures, builds and installs it. |  |  | `{"env": [{"name": "OPENTELEMETRY_CPP_VERSION", "at": "src/currency/Dockerfile:26"}], "tools": [{"name": "cmake, make, g++, grpc-dev, protobuf-dev", "at": "src/currency/Dockerfile:24"}]}` | The RUN goes on for eight lines (cmake with OTLP gRPC on, make install): only its first command is in argv. | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | currency |  |  | src/currency | mkdir, -p, build, &&, cd, build, &&, cmake, .., &&, make, -j$(nproc \|\| sysctl -n hw.ncpu \|\| echo 1), install | project | dichiarato | src/currency/Dockerfile:49 | mkdir -p build && cd build | Configures and builds the currency binary with CMake and installs it in /usr/local/bin. |  |  | `{"files": [{"name": "pb/demo.proto copied to proto/demo.proto", "at": "src/currency/Dockerfile:47"}]}` |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | currency |  |  | src/currency | sh, -c, exec /usr/local/bin/currency "${CURRENCY_PORT}" | project | dichiarato | src/currency/Dockerfile:60 | exec /usr/local/bin/currency | Starts the currency gRPC server on the port given as its first argument. |  |  | `{"env": [{"name": "CURRENCY_PORT", "at": "src/currency/Dockerfile:60"}]}` |  | not measured | yes |  | 7001 | src/currency/Dockerfile:57 |  |  |  |  |  |  |  |  |  |  |
| builds | demo-proto |  |  | src/currency | mkdir, -p, build, &&, cd, build, &&, cmake, ../genproto, &&, make, -j$(nproc \|\| sysctl -n hw.ncpu \|\| echo 1), demo-proto | project | dichiarato | src/currency/genproto/Dockerfile:29 | mkdir -p build && cd build | Builds only the target demo-proto, which generates the C++ protobuf and gRPC code. |  |  |  | Run inside the genproto image by docker-gen-proto.sh, which then copies build/generated out. | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | src/email |  |  | src/email | apk, update, &&, apk, add, make, gcc, musl-dev, gcompat, &&, bundle, install | project | dichiarato | src/email/Dockerfile:10 | apk update | Installs the build tools and the gems of the email service. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | src/email |  |  | src/email | bundle, exec, ruby, email_server.rb | project | dichiarato | src/email/Dockerfile:28 | email_server.rb | Starts the Sinatra server of the email service. |  |  | `{"env": [{"name": "EMAIL_PORT", "at": "src/email/email_server.rb:18"}, {"name": "FLAGD_HOST", "at": "src/email/email_server.rb:23"}]}` |  | not measured |  |  | 6060 | src/email/Dockerfile:26 |  |  |  |  |  |  |  |  |  |  |
| prepares | flagd_ui |  |  | src/flagd-ui | mix, setup | project | dichiarato | src/flagd-ui/mix.exs:87 | setup: | The mix alias setup: deps.get, assets.setup and assets.build. |  |  |  |  | not measured |  | src/flagd-ui/README.md:15 |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | flagd_ui |  |  | src/flagd-ui | mix, deps.get, --only, $MIX_ENV | project | dichiarato | src/flagd-ui/Dockerfile:37 | mix deps.get --only $MIX_ENV | Fetches the Hex dependencies of the current Mix environment, test or prod. |  |  |  |  | not measured | yes | src/flagd-ui/Dockerfile:58 |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | flagd_ui |  |  | src/flagd-ui | mix, test | project | dichiarato | src/flagd-ui/Dockerfile:45 | mix test | Runs the ExUnit tests of the Flagd UI in the test stage of its Dockerfile: storage, scheduler, controllers and LiveView pages. |  |  |  | config/test.exs copies the flag file to tmp/demo.flagd.json, so the tests do not touch src/flagd. | not measured |  |  |  |  |  | mix test | unit | `{"MIX_ENV": "test"}` | `[{"root": "src/flagd-ui", "argv": ["mix", "deps.get", "--only", "$MIX_ENV"], "declared_in": "src/flagd-ui/Dockerfile:37"}]` |  |  |  |  |  |
| prepares | flagd_ui |  |  | src/flagd-ui | mix, assets.setup | project | dichiarato | src/flagd-ui/Dockerfile:67 | mix assets.setup | Installs Tailwind and esbuild when missing. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | flagd_ui |  |  | src/flagd-ui | mix, assets.deploy | project | dichiarato | src/flagd-ui/Dockerfile:76 | mix assets.deploy | Builds and minifies the CSS and JavaScript and digests them. |  |  |  |  | not measured |  |  |  |  |  |  |  | `{"MIX_ENV": "prod"}` |  |  |  |  |  |  |
| builds | flagd_ui |  |  | src/flagd-ui | mix, compile | project | dichiarato | src/flagd-ui/Dockerfile:79 | mix compile | Compiles the application. |  |  |  |  | not measured |  |  |  |  |  |  |  | `{"MIX_ENV": "prod"}` |  |  |  |  |  |  |
| builds | flagd_ui |  |  | src/flagd-ui | mix, release | project | dichiarato | src/flagd-ui/Dockerfile:82 | mix release | Assembles the OTP release with the overlay bin/server. |  |  |  |  | not measured |  |  |  |  |  |  |  | `{"MIX_ENV": "prod"}` |  |  |  |  |  |  |
| starts | flagd_ui | Flagd UI |  | src/flagd-ui | sh, -c, ulimit -n 65536 && exec /app/bin/server | project | dichiarato | src/flagd-ui/Dockerfile:117 | exec /app/bin/server | Starts the release of the Flagd UI; bin/server sets PHX_SERVER=true. |  |  | `{"env": [{"name": "SECRET_KEY_BASE", "at": "src/flagd-ui/config/runtime.exs:33"}, {"name": "OTEL_EXPORTER_OTLP_ENDPOINT", "at": "src/flagd-ui/config/runtime.exs:40"}, {"name": "FLAGD_UI_PORT", "at": "src/flagd-ui/config/runtime.exs:46"}, {"name": "PHX_HOST", "at": "src/flagd-ui/config/runtime.exs:45"}], "files": [{"name": "/app/data/demo.flagd.json", "at": "src/flagd-ui/config/prod.exs:22"}]}` |  | not measured | yes |  | 4000 | src/flagd-ui/Dockerfile:109 | web |  |  |  |  |  |  |  |  |  |
| starts | flagd_ui | Flagd UI |  | src/flagd-ui | mix, phx.server | project | dichiarato | src/flagd-ui/README.md:19 | mix phx.server | Starts the Phoenix development server of the Flagd UI on 127.0.0.1:4000. |  |  | `{"commands": [{"name": "mix setup", "at": "src/flagd-ui/README.md:15"}], "files": [{"name": "./data/demo.flagd.json", "at": "src/flagd-ui/config/dev.exs:85"}]}` | Only the README writes it; the dev configuration reads the flag file from ./data, which is not in the checkout. | not measured |  |  | 4000 | src/flagd-ui/config/dev.exs:16 | web |  |  |  |  |  |  | yes | src/flagd-ui/config/dev.exs:16 |  |
| builds | src/fraud-detection |  |  | src/fraud-detection | gradle, shadowJar | project | dichiarato | src/fraud-detection/Dockerfile:12 | gradle shadowJar | Builds the fat jar fraud-detection-1.0-all.jar with the image's Gradle, not the wrapper. |  |  | `{"files": [{"name": "pb/ copied to src/main/proto", "at": "src/fraud-detection/Dockerfile:10"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | src/fraud-detection |  |  | src/fraud-detection | java, -jar, fraud-detection-1.0-all.jar | project | dichiarato | src/fraud-detection/Dockerfile:26 | fraud-detection-1.0-all.jar | Starts the Kafka consumer of fraud detection with the OpenTelemetry Java agent. |  |  | `{"services": [{"name": "kafka", "at": "compose.full.yaml:80"}], "env": [{"name": "KAFKA_ADDR", "at": "src/fraud-detection/src/main/kotlin/frauddetection/main.kt:50"}, {"name": "FLAGD_HOST", "at": "compose.full.yaml:63"}]}` | A consumer: it listens on no port. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | frontend |  |  | src/frontend | npm, ci | project | dichiarato | src/frontend/Dockerfile:11 | npm ci | Installs the frontend's dependencies from the lockfile. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | frontend |  |  | src/frontend | mkdir, -p, ./protos, &&, protoc, -I, ./pb, --plugin=./node_modules/.bin/protoc-gen-ts_proto, --ts_proto_opt=esModuleInterop=true, --ts_proto_out=./protos, --ts_proto_opt=outputServices=grpc-js, demo.proto | project | dichiarato | src/frontend/package.json:11 | grpc:generate | The script grpc:generate: generates protos/demo.ts from a copy of demo.proto in ./pb. |  |  | `{"tools": [{"name": "protoc", "at": "src/frontend/package.json:11"}], "files": [{"name": "./pb/demo.proto", "at": "src/frontend/package.json:11"}]}` |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | frontend |  |  | src/frontend | next, build | project | dichiarato | src/frontend/package.json:7 | next build | The script build: the standalone Next.js build. |  |  | `{"files": [{"name": ".env of the repository root", "at": "src/frontend/next.config.js:11"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | frontend |  |  | src/frontend | npm, run, build | project | dichiarato | src/frontend/Dockerfile:30 | npm run build | The Dockerfile's build step. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | `[{"root": "src/frontend", "argv": ["npm", "ci"], "declared_in": "src/frontend/Dockerfile:11"}]` |  |  |  |  |  |
| starts | frontend | Frontend |  | src/frontend | next, dev | project | dichiarato | src/frontend/package.json:6 | next dev | The script dev: the Next.js development server with the OpenTelemetry instrumentation required first. |  |  | `{"files": [{"name": ".env of the repository root", "at": "src/frontend/next.config.js:11"}], "env": [{"name": "AD_ADDR", "at": "src/frontend/next.config.js:16"}, {"name": "CART_ADDR", "at": "src/frontend/next.config.js:17"}, {"name": "CHECKOUT_ADDR", "at": "src/frontend/next.config.js:18"}, {"name": "CURRENCY_ADDR", "at": "src/frontend/next.config.js:19"}, {"name": "PRODUCT_CATALOG_ADDR", "at": "src/frontend/next.config.js:20"}, {"name": "RECOMMENDATION_ADDR", "at": "src/frontend/next.config.js:21"}, {"name": "SHIPPING_ADDR", "at": "src/frontend/next.config.js:22"}]}` | Run as npm run dev. The addresses of the services come from the root .env, whose host names are those of the Compose network. | not measured |  |  |  |  | web |  |  | `{"NODE_OPTIONS": "--require ./utils/telemetry/Instrumentation.js"}` |  |  |  |  |  |  |
| starts | frontend | Frontend |  | src/frontend | node, --require, ./Instrumentation.js, server.js | project | dichiarato | src/frontend/package.json:8 | node --require ./Instrumentation.js server.js | The script start: the standalone Next.js server with Instrumentation.js required first. |  |  | `{"commands": [{"name": "next build", "at": "src/frontend/package.json:7"}], "env": [{"name": "PORT", "at": "compose.yaml:271"}]}` | server.js and ./Instrumentation.js exist only in the standalone output assembled by the Dockerfile. | not measured |  |  | 8080 | src/frontend/Dockerfile:58 | web |  |  |  |  |  |  |  |  |  |
| starts | frontend | Frontend |  | src/frontend | --require=./Instrumentation.js, server.js | project | dichiarato | src/frontend/Dockerfile:61 | --require=./Instrumentation.js | The image's CMD: the same start, its words given to the distroless node entrypoint. |  |  | `{"env": [{"name": "PORT", "at": "compose.yaml:271"}], "services": [{"name": "ad", "at": "compose.yaml:298"}, {"name": "cart", "at": "compose.yaml:300"}, {"name": "checkout", "at": "compose.yaml:302"}, {"name": "currency", "at": "compose.yaml:304"}, {"name": "product-catalog", "at": "compose.yaml:306"}, {"name": "recommendation", "at": "compose.yaml:310"}, {"name": "shipping", "at": "compose.yaml:312"}, {"name": "image-provider", "at": "compose.yaml:316"}, {"name": "flagd", "at": "compose.yaml:318"}]}` |  | not measured |  |  | 8080 | src/frontend/Dockerfile:58 | web |  |  |  |  |  |  |  |  |  |
| prepares | frontend |  |  | src/frontend | npm, ci, --omit=dev | project | dichiarato | src/frontend/Dockerfile:41 | npm ci --omit=dev | Installs only the runtime dependencies in the deps stage, whose node_modules are copied into the runtime image (Dockerfile:52). |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | frontend | Frontend |  | src/frontend | cypress, open | project | dichiarato | src/frontend/package.json:10 | cypress open | The script cy:open: Cypress's own window on the four end-to-end specs. |  |  | `{"commands": [{"name": "a running frontend at http://localhost:${FRONTEND_PORT}", "at": "src/frontend/cypress.config.ts:16"}]}` |  | not measured |  |  | 8080 | src/frontend/cypress.config.ts:14 | web | cypress | ui |  |  |  |  |  | src/frontend/cypress.config.ts:16 | yes |
| tests | frontend | Frontend |  | src/frontend | cypress, run | project | dichiarato | src/frontend/Dockerfile.cypress:9 | cypress | The entrypoint of the Cypress image: the four end-to-end specs, headless, against http://${FRONTEND_ADDR}. |  |  | `{"env": [{"name": "FRONTEND_ADDR", "at": "compose.tests.yaml:18"}, {"name": "NODE_ENV", "at": "compose.tests.yaml:20"}], "services": [{"name": "frontend", "at": "compose.tests.yaml:22"}]}` |  | not measured |  |  | 8080 | src/frontend/Dockerfile:58 | web | cypress | ui |  | `[{"root": "src/frontend", "argv": ["npm", "clean-install"], "declared_in": "src/frontend/Dockerfile.cypress:7"}]` |  |  |  | src/frontend/cypress.config.ts:16 |  |
| tests | frontend | Frontend |  | . | make, run-frontend-tests | project | dichiarato | Makefile:230 | run-frontend-tests: | Runs the Cypress tests of the shop in a container next to the demo's frontend. |  |  | `{"tools": [{"name": "docker compose", "at": "Makefile:16"}], "files": [{"name": ".env", "at": "Makefile:17"}, {"name": ".env.override", "at": "Makefile:17"}]}` |  | not measured |  |  | 8080 | src/frontend/Dockerfile:58 | web | cypress | ui |  |  |  |  |  |  |  |
| tests | frontend | Frontend | Makefile | . | $(DOCKER_COMPOSE_CMD), $(DOCKER_COMPOSE_ENV), $(DOCKER_COMPOSE_FILES), $(DOCKER_COMPOSE_FILES_TESTS), run, frontendTests | project | dichiarato | Makefile:231 | $(DOCKER_COMPOSE_FILES_TESTS) run frontendTests | The line of make run-frontend-tests: compose run of the service frontendTests of compose.tests.yaml. |  |  |  |  | not measured | yes |  | 8080 | src/frontend/Dockerfile:58 | web | cypress | ui |  |  |  |  |  |  |  |
| prepares | src/load-generator |  |  | src/load-generator | pip, install, --prefix=/reqs, --require-hashes, -r, requirements.txt | project | dichiarato | src/load-generator/Dockerfile:13 | --require-hashes -r requirements.txt | Installs the load generator's pinned dependencies. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | src/load-generator |  |  | src/load-generator | playwright, install, --with-deps, chromium | project | dichiarato | src/load-generator/Dockerfile:19 | playwright install --with-deps chromium | Installs Chromium for the simulated browser users. |  |  |  |  | not measured |  |  |  |  |  |  |  | `{"PLAYWRIGHT_BROWSERS_PATH": "/opt/pw-browsers"}` |  |  |  |  |  |  |
| starts | src/load-generator |  |  | src/load-generator | locust, --skip-log-setup | project | dichiarato | src/load-generator/Dockerfile:22 | --skip-log-setup | Starts Locust on locustfile.py; host, users, web port and autostart come from the LOCUST_* variables. |  |  | `{"services": [{"name": "frontend", "at": "compose.yaml:464"}, {"name": "flagd", "at": "compose.yaml:466"}], "env": [{"name": "LOCUST_HOST", "at": "compose.yaml:440"}, {"name": "LOCUST_WEB_PORT", "at": "compose.yaml:438"}, {"name": "LOCUST_USERS", "at": "compose.yaml:439"}, {"name": "LOCUST_AUTOSTART", "at": "compose.yaml:442"}, {"name": "LOCUST_HEADLESS", "at": "compose.yaml:441"}], "files": [{"name": "people.json", "at": "src/load-generator/locustfile.py:127"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | src/mcp |  |  | src/mcp | pip, install, --no-cache-dir, --require-hashes, -r, requirements.txt | project | dichiarato | src/mcp/Dockerfile:16 | pip install --no-cache-dir --require-hashes -r requirements.txt | Installs the MCP server's pinned dependencies. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | src/mcp |  |  | src/mcp | python, run.py | project | dichiarato | src/mcp/Dockerfile:25 | run.py | Starts the FastMCP server with the shop tools on /mcp. |  |  | `{"files": [{"name": "src/shared/tools.py copied to src/mcp_server/tools.py", "at": "src/mcp/Dockerfile:19"}], "services": [{"name": "frontend", "at": "compose.agent.yaml:92"}], "env": [{"name": "MCP_PORT", "at": "src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:19"}, {"name": "APPLICATION_ENDPOINT", "at": "src/shared/tools.py:16"}]}` | In a plain checkout src/mcp_server/tools.py is missing: the Dockerfile copies it from src/shared. | not measured |  |  | 8011 | src/mcp/Dockerfile:22 |  |  |  |  |  |  |  |  |  |  |
| prepares | payment |  |  | src/payment | npm, ci, --omit=dev | project | dichiarato | src/payment/Dockerfile:16 | npm ci --omit=dev | Installs the runtime dependencies from the lockfile. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | payment |  |  | src/payment | node, --require, @opentelemetry/auto-instrumentations-node/register, index.js | project | dichiarato | src/payment/package.json:7 | node --require @opentelemetry/auto-instrumentations-node/register index.js | The script start: the payment gRPC server with the Node auto-instrumentation. |  |  | `{"files": [{"name": "demo.proto beside index.js", "at": "src/payment/index.js:39"}], "env": [{"name": "PAYMENT_PORT", "at": "src/payment/index.js:58"}, {"name": "FLAGD_HOST", "at": "compose.yaml:489"}]}` | The package it requires is a devDependency (package.json:24), which the image's npm ci --omit=dev leaves out; index.js loads demo.proto from its own folder, where only the Dockerfile puts it. | not measured |  |  | 50051 | src/payment/Dockerfile:37 |  |  |  |  |  |  |  |  |  |  |
| starts | payment |  |  | src/payment | index.js | project | dichiarato | src/payment/Dockerfile:42 | index.js | The image's CMD: index.js given to the distroless node entrypoint, with the auto-instrumentation of the operator image. |  |  | `{"services": [{"name": "flagd", "at": "compose.yaml:515"}], "env": [{"name": "PAYMENT_PORT", "at": "src/payment/index.js:58"}]}` |  | not measured |  |  | 50051 | src/payment/Dockerfile:37 |  |  |  | `{"NODE_OPTIONS": "--require /otel-auto-instrumentation-nodejs/autoinstrumentation.js"}` |  |  |  |  |  |  |
| prepares | github.com/opentelemetry/opentelemetry-demo/src/product-catalog |  |  | src/product-catalog | go, mod, download | project | dichiarato | src/product-catalog/Dockerfile:12 | go mod download | Downloads the Go modules of the product catalog. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/opentelemetry/opentelemetry-demo/src/product-catalog |  |  | src/product-catalog | go, build, -ldflags, -s -w, -o, product-catalog, . | project | dichiarato | src/product-catalog/Dockerfile:19 | go build -ldflags | Builds the static binary product-catalog. |  |  |  |  | not measured |  |  |  |  |  |  |  | `{"CGO_ENABLED": "0", "GOOS": "linux", "GO111MODULE": "on"}` |  |  |  |  |  |  |
| starts | github.com/opentelemetry/opentelemetry-demo/src/product-catalog |  |  | src/product-catalog | ./product-catalog | project | dichiarato | src/product-catalog/Dockerfile:32 | ./product-catalog | Starts the product catalog gRPC server on the PostgreSQL database. |  |  | `{"services": [{"name": "astronomy-db", "at": "compose.yaml:560"}, {"name": "flagd", "at": "compose.yaml:558"}], "env": [{"name": "PRODUCT_CATALOG_PORT", "at": "src/product-catalog/main.go:188"}, {"name": "DB_CONNECTION_STRING", "at": "src/product-catalog/main.go:68"}, {"name": "OTEL_CONFIG_FILE", "at": "compose.yaml:546"}], "files": [{"name": "otel-config.yml mounted at /otel-config.yml", "at": "compose.yaml:563"}]}` |  | not measured |  |  | 3550 | src/product-catalog/Dockerfile:30 |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/opentelemetry/opentelemetry-demo/src/product-catalog |  |  | src/product-catalog | go, test, ./... | convention | dichiarato | src/product-catalog/go.mod:1 | module github.com/opentelemetry/opentelemetry-demo/src/product-catalog | Runs the Go tests of the product catalog: the OpAMP identity. |  |  |  | No file of the project runs them. | not measured |  |  |  |  |  | go test | unit |  |  |  | src/product-catalog/opamp_test.go:16 |  |  |  |
| prepares | openteletry-demo/quote |  |  | src/quote | composer, install, --ignore-platform-reqs, --no-interaction, --no-plugins, --no-scripts, --no-dev, --prefer-dist | project | dichiarato | src/quote/Dockerfile:13 | composer install | Installs the Composer packages of the quote service into vendor. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | openteletry-demo/quote |  |  | src/quote | install-php-extensions, opcache, pcntl, protobuf, opentelemetry | project | dichiarato | src/quote/Dockerfile:25 | install-php-extensions opcache pcntl protobuf opentelemetry | Installs the PHP extensions the service needs, the OpenTelemetry one included. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | openteletry-demo/quote |  |  | src/quote | php, public/index.php | project | dichiarato | src/quote/Dockerfile:40 | public/index.php | Starts the ReactPHP HTTP server around the Slim app of the quote service. |  |  | `{"env": [{"name": "QUOTE_PORT", "at": "src/quote/public/index.php:100"}]}` |  | not measured |  |  | 8090 | src/quote/Dockerfile:37 |  |  |  |  |  |  |  |  |  |  |
| starts | react-native-app | Mobile app |  | src/react-native-app | expo, start | project | dichiarato | src/react-native-app/package.json:6 | expo start | The script start: the Expo development server for the app. |  |  | `{"env": [{"name": "EXPO_PUBLIC_FRONTEND_PROXY_PORT", "at": "src/react-native-app/utils/Settings.ts:14"}], "commands": [{"name": "a running demo behind the frontend proxy", "at": "src/react-native-app/utils/Settings.ts:14"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | react-native-app | Mobile app |  | src/react-native-app | expo, run:android | project | dichiarato | src/react-native-app/package.json:7 | expo run:android | The script android: builds the native Android project and runs the app on an emulator or a device. |  |  | `{"env": [{"name": "EXPO_PUBLIC_FRONTEND_PROXY_PORT", "at": "src/react-native-app/utils/Settings.ts:14"}], "tools": [{"name": "Android SDK and an emulator or a device", "at": "src/react-native-app/package.json:7"}]}` |  | not measured |  |  |  |  | android |  |  |  |  |  |  |  |  |  |
| starts | react-native-app | Mobile app |  | src/react-native-app | expo, run:ios | project | dichiarato | src/react-native-app/package.json:8 | expo run:ios | The script ios: builds the native iOS project and runs the app on a simulator or a device. |  |  | `{"env": [{"name": "EXPO_PUBLIC_FRONTEND_PROXY_PORT", "at": "src/react-native-app/utils/Settings.ts:14"}], "tools": [{"name": "Xcode and CocoaPods on macOS", "at": "src/react-native-app/package.json:8"}]}` | No surface: iOS is not among Daodan's surfaces. | not measured |  |  |  |  | ios |  |  |  |  |  |  |  |  |  |
| starts | react-native-app | Mobile app |  | src/react-native-app | expo, start, --web | project | dichiarato | src/react-native-app/package.json:9 | expo start --web | The script web: the app in a browser through Metro. |  |  | `{"env": [{"name": "EXPO_PUBLIC_FRONTEND_PROXY_PORT", "at": "src/react-native-app/utils/Settings.ts:14"}]}` |  | not measured |  |  |  |  | web |  |  |  |  |  |  |  |  |  |
| builds | react-native-app |  |  | . | make, build-react-native-android | project | dichiarato | Makefile:418 | build-react-native-android: | Builds the Android APK in Docker and writes reactnativeapp.apk in the repository root. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | react-native-app |  | Makefile | . | $(DOCKER_CMD), build, -f, src/react-native-app/android.Dockerfile, --platform=linux/amd64, --output=., src/react-native-app | project | dichiarato | Makefile:419 | -f src/react-native-app/android.Dockerfile | The line of make build-react-native-android. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | react-native-app |  |  | . | make, build-react-native-android | ci | dichiarato | .github/workflows/react-native-build.yml:27 | make build-react-native-android | The job Build Android APK. |  |  | `{"tools": [{"name": "docker buildx", "at": ".github/workflows/react-native-build.yml:23"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | react-native-app |  |  | src/react-native-app | npm, ci | ci | dichiarato | .github/workflows/react-native-build.yml:62 | npm ci | The iOS job installs the app's dependencies. |  |  | `{"tools": [{"name": "node 24", "at": ".github/workflows/react-native-build.yml:50"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | react-native-app |  |  | src/react-native-app | npm, ci | project | dichiarato | src/react-native-app/android.Dockerfile:21 | npm ci | The Android image installs the app's dependencies. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | `[{"root": "src/react-native-app", "argv": ["npm", "install", "-g", "npm@11"], "declared_in": "src/react-native-app/android.Dockerfile:20"}]` |  |  |  |  |  |
| prepares | react-native-app |  |  | src/react-native-app | npx, expo, prebuild, --platform, android, --no-install | project | dichiarato | src/react-native-app/android.Dockerfile:25 | npx expo prebuild --platform android --no-install | Generates the native android folder, which is not checked in. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | react-native-app |  |  | src/react-native-app/android | ./gradlew, -Dorg.gradle.jvmargs=-Xmx2g -XX:MaxMetaspaceSize=1g, assembleRelease | project | dichiarato | src/react-native-app/android.Dockerfile:28 | assembleRelease | Assembles the release APK with the generated project's Gradle wrapper. |  |  |  | root is the folder expo prebuild generates; it is not in the checkout. | not measured |  |  |  |  |  |  |  |  | `[{"root": "src/react-native-app", "argv": ["npx", "expo", "prebuild", "--platform", "android", "--no-install"], "declared_in": "src/react-native-app/android.Dockerfile:25"}]` |  |  |  |  |  |
| prepares | react-native-app |  |  | src/react-native-app | npx, expo, prebuild, --platform, ios, --no-install | ci | dichiarato | .github/workflows/react-native-build.yml:66 | npx expo prebuild --platform ios --no-install | The iOS job generates the native ios folder. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | react-native-app |  |  | src/react-native-app/ios | xcodebuild, -workspace, AstronomyShopApp.xcworkspace, -scheme, AstronomyShopApp, -configuration, Debug, -sdk, iphonesimulator, -destination, generic/platform=iOS Simulator, CODE_SIGNING_ALLOWED=NO, build | ci | dichiarato | .github/workflows/react-native-build.yml:75 | xcodebuild | The job Build iOS app: a Debug build for the iOS simulator on a macOS runner. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | `[{"root": "src/react-native-app", "argv": ["npm", "ci"], "declared_in": ".github/workflows/react-native-build.yml:62"}, {"root": "src/react-native-app", "argv": ["npx", "expo", "prebuild", "--platform", "ios", "--no-install"], "declared_in": ".github/workflows/react-native-build.yml:66"}, {"root": "src/react-native-app/ios", "argv": ["bundle", "exec", "pod", "install"], "declared_in": ".github/workflows/react-native-build.yml:70"}]` | src/react-native-app |  |  |  |  |
| prepares | src/react-native-app |  |  | src/react-native-app/ios | bundle, exec, pod, install | ci | dichiarato | .github/workflows/react-native-build.yml:70 | bundle exec pod install | Installs the CocoaPods of the generated iOS project with the CocoaPods of the Gemfile. |  |  | `{"tools": [{"name": "ruby with the bundler cache", "at": ".github/workflows/react-native-build.yml:55"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | src/recommendation |  |  | src/recommendation | ./gradlew, --no-daemon, downloadRepos | project | dichiarato | src/recommendation/Dockerfile:12 | ./gradlew --no-daemon downloadRepos | Downloads the dependencies of the recommendation service. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | src/recommendation |  |  | src/recommendation | ./gradlew, --no-daemon, bootJar, -PprotoSourceDir=./proto | project | dichiarato | src/recommendation/Dockerfile:16 | bootJar -PprotoSourceDir=./proto | Builds recommendation.jar, generating the gRPC code from demo.proto. |  |  |  | Without -PprotoSourceDir the build takes the proto from the repository's pb folder (build.gradle:55). | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | src/recommendation |  |  | src/recommendation | java, -jar, recommendation.jar | project | dichiarato | src/recommendation/Dockerfile:29 | recommendation.jar | Starts the Spring Boot gRPC server of the recommendation service. |  |  | `{"services": [{"name": "product-catalog", "at": "compose.yaml:644"}, {"name": "flagd", "at": "compose.yaml:648"}], "env": [{"name": "RECOMMENDATION_PORT", "at": "src/recommendation/src/main/resources/application.yaml:9"}, {"name": "PRODUCT_CATALOG_ADDR", "at": "src/recommendation/src/main/resources/application.yaml:13"}]}` |  | not measured |  |  | 9001 | src/recommendation/Dockerfile:27 |  |  |  |  |  |  |  |  |  |  |
| tests | src/recommendation |  |  | src/recommendation | ./gradlew, test | convention | dichiarato | src/recommendation/build.gradle:110 | tasks.named('test') | Runs the JUnit tests of the recommendation service: a Spring Boot test with an in-process gRPC server. |  |  |  | build.gradle configures the test task and no file runs it. | not measured |  |  |  |  |  | gradle test | integration |  |  |  | src/recommendation/src/test/java/oteldemo/recommendation/RecommendationServiceTests.java:82 |  |  |  |
| builds | shipping |  |  | src/shipping | cargo, build, -r | project | dichiarato | src/shipping/Dockerfile:34 | cargo build -r | Builds the release binaries shipping and healthcheck. |  |  |  | When cross-compiling to arm64 the Dockerfile runs cargo build -r --target aarch64-unknown-linux-gnu instead (Dockerfile:30). | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | shipping |  |  | src/shipping | ./shipping | project | dichiarato | src/shipping/Dockerfile:48 | ./shipping | Starts the Actix server of the shipping service. |  |  | `{"services": [{"name": "flagd", "at": "compose.yaml:689"}, {"name": "quote", "at": "compose.yaml:671"}], "env": [{"name": "SHIPPING_PORT", "at": "src/shipping/src/main.rs:29"}, {"name": "QUOTE_ADDR", "at": "src/shipping/src/shipping_service/quote.rs:52"}]}` |  | not measured |  |  | 50050 | src/shipping/Dockerfile:45 |  |  |  |  |  |  |  |  |  |  |
| tests | shipping |  |  | src/shipping | cargo, test | convention | dichiarato | src/shipping/Cargo.toml:5 | name = "shipping" | Runs the Rust tests of the shipping service: the ship-order handler with a fake flag provider, and the quote arithmetic. |  |  |  | No file of the project runs them. | not measured |  |  |  |  |  | cargo test | unit |  |  |  | src/shipping/src/shipping_service.rs:147, src/shipping/src/shipping_service/quote.rs:109 |  |  |  |
| prepares | src/telemetry-docs |  |  | src/telemetry-docs | /weaver/weaver, registry, generate, --registry=./telemetry-schema, --templates=./templates, markdown, ./docs | project | dichiarato | src/telemetry-docs/Dockerfile:15 | /weaver/weaver registry generate | Generates the Markdown pages of the telemetry documentation from telemetry-schema with Weaver. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | src/telemetry-docs |  |  | src/telemetry-docs | /weaver/weaver, registry, package, --registry=./telemetry-schema, --resolved-schema-uri=https://opentelemetry.io/schemas/1.40.0, --output=./docs/schema, --v2 | project | dichiarato | src/telemetry-docs/Dockerfile:21 | /weaver/weaver registry package | Packages the resolved schema beside the pages. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | src/telemetry-docs |  |  | src/telemetry-docs | pip, install, --no-cache-dir, --require-hashes, -r, requirements.txt | project | dichiarato | src/telemetry-docs/Dockerfile:34 | pip install --no-cache-dir --require-hashes -r requirements.txt | Installs MkDocs and its theme. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | src/telemetry-docs |  |  | src/telemetry-docs | mv, /app/docs/mkdocs.yml, /app/mkdocs.yml, &&, mkdocs, build, --clean | project | dichiarato | src/telemetry-docs/Dockerfile:39 | mv /app/docs/mkdocs.yml /app/mkdocs.yml | Builds the static site with MkDocs. |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | src/telemetry-docs | Telemetry documentation |  | src/telemetry-docs | /bin/sh, -c, envsubst '$OTEL_COLLECTOR_HOST $OTEL_COLLECTOR_PORT_GRPC $OTEL_SERVICE_NAME $TELEMETRY_DOCS_PORT' < /nginx.conf.template > /etc/nginx/nginx.conf && exec nginx -g 'daemon off;' | project | dichiarato | src/telemetry-docs/Dockerfile:56 | envsubst | Fills the nginx configuration from the environment and serves the static site. |  |  | `{"env": [{"name": "TELEMETRY_DOCS_PORT", "at": "compose.yaml:783"}, {"name": "OTEL_COLLECTOR_HOST", "at": "compose.yaml:784"}, {"name": "OTEL_COLLECTOR_PORT_GRPC", "at": "compose.yaml:785"}, {"name": "OTEL_SERVICE_NAME", "at": "compose.yaml:786"}]}` |  | not measured | yes |  | 8000 | src/telemetry-docs/Dockerfile:50 | web |  |  |  |  |  |  |  |  |  |
| prepares | test/telemetry |  |  | test/telemetry | pip, install, --no-cache-dir, --require-hashes, -r, requirements.txt | project | dichiarato | test/telemetry/Dockerfile:7 | pip install --no-cache-dir --require-hashes -r requirements.txt | Installs pytest and requests. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | test/telemetry |  |  | test/telemetry | pytest, --tb=short, -v | project | dichiarato | test/telemetry/Dockerfile:12 | pytest | The entrypoint and CMD of the tests' image: the telemetry tests against the running demo's Jaeger, Prometheus, OpenSearch and collector. |  |  | `{"commands": [{"name": "a running demo on the network opentelemetry-demo", "at": "Makefile:239"}], "env": [{"name": "TEST_SCOPE", "at": "test/telemetry/conftest.py:85"}, {"name": "WARMUP_SECONDS", "at": "test/telemetry/conftest.py:86"}, {"name": "POLL_TIMEOUT", "at": "test/telemetry/conftest.py:106"}]}` |  | not measured |  |  |  |  |  | pytest | integration |  |  |  |  |  |  |  |
| builds | test/telemetry |  | Makefile | . | $(DOCKER_CMD), build, -t, opentelemetry-demo-telemetry-tests, ./test/telemetry | project | dichiarato | Makefile:235 | build -t opentelemetry-demo-telemetry-tests ./test/telemetry | The line of the run-telemetry-tests targets that builds the tests' image. |  |  |  |  | not measured | yes | Makefile:254, Makefile:273 |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | test/telemetry |  | Makefile | . | $(DOCKER_CMD), run, --rm, --network, opentelemetry-demo, --env-file, .env, --env-file, .env.override, -e, TEST_SCOPE=full, -e, WARMUP_SECONDS=$${WARMUP_SECONDS:-240}, -e, POLL_TIMEOUT=$${POLL_TIMEOUT:-180}, -e, WARMUP_PROBE_ENABLED=$${WARMUP_PROBE_ENABLED:-true}, -e, WARMUP_PROBE_CHECKOUTS=$${WARMUP_PROBE_CHECKOUTS:-5}, -e, WARMUP_PROBE_TIMEOUT=$${WARMUP_PROBE_TIMEOUT:-120}, opentelemetry-demo-telemetry-tests | project | dichiarato | Makefile:239 | run --rm --network opentelemetry-demo | The line of make run-telemetry-tests that runs the tests' container on the demo's network with TEST_SCOPE=full. |  |  | `{"files": [{"name": ".env", "at": "Makefile:240"}, {"name": ".env.override", "at": "Makefile:236"}]}` |  | not measured | yes |  |  |  |  | pytest | integration |  |  |  |  |  |  |  |
| tests | test/telemetry |  | Makefile | . | $(DOCKER_CMD), run, --rm, --network, opentelemetry-demo, --env-file, .env, --env-file, .env.override, -e, TEST_SCOPE=minimal, -e, WARMUP_SECONDS=$${WARMUP_SECONDS:-240}, -e, POLL_TIMEOUT=$${POLL_TIMEOUT:-180}, -e, WARMUP_PROBE_ENABLED=$${WARMUP_PROBE_ENABLED:-true}, -e, WARMUP_PROBE_CHECKOUTS=$${WARMUP_PROBE_CHECKOUTS:-5}, -e, WARMUP_PROBE_TIMEOUT=$${WARMUP_PROBE_TIMEOUT:-120}, opentelemetry-demo-telemetry-tests | project | dichiarato | Makefile:259 | TEST_SCOPE=minimal | The same line in make run-telemetry-tests-minimal, with TEST_SCOPE=minimal. |  |  |  |  | not measured | yes |  |  |  |  | pytest | integration |  |  |  |  |  |  |  |
| tests | test/telemetry |  | Makefile | . | $(DOCKER_CMD), run, --rm, --network, opentelemetry-demo, --env-file, .env, --env-file, .env.override, -e, TEST_SCOPE=agentic, -e, WARMUP_SECONDS=$${WARMUP_SECONDS:-240}, -e, POLL_TIMEOUT=$${POLL_TIMEOUT:-180}, -e, WARMUP_PROBE_ENABLED=false, -e, WARMUP_PROBE_CHECKOUTS=0, -e, WARMUP_PROBE_TIMEOUT=$${WARMUP_PROBE_TIMEOUT:-120}, opentelemetry-demo-telemetry-tests | project | dichiarato | Makefile:278 | TEST_SCOPE=agentic | The same line in make run-telemetry-tests-agentic, with TEST_SCOPE=agentic and no checkout probe. |  |  |  |  | not measured | yes |  |  |  |  | pytest | integration |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | env | rests_on | in_daodan | before | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | src/ad |  | src/ad | ./build/install/opentelemetry-demo-ad/bin/Ad | proposal | proposto | Starts the ad service waiting for a debugger on port 5005. | The start script is a JVM launcher that honours JAVA_TOOL_OPTIONS, which the Dockerfile already uses for the agent; JDWP is the JVM's attach convention. | `{"JAVA_TOOL_OPTIONS": "-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005"}` | src/ad/Dockerfile:35, src/ad/Dockerfile:29, src/ad/build.gradle:140 | not measured |  |  |
| debug | src/agent |  | src/agent | python, -m, debugpy, --listen, 5678, run.py | proposal | proposto | Starts the agent under debugpy, listening on port 5678. | run.py is a plain Python entry point and debugpy is Python's attach convention; debugpy is not among the pinned requirements. |  | src/agent/Dockerfile:25, src/agent/run.py:44 | not measured | `[{"root": "src/agent", "argv": ["pip", "install", "debugpy"]}]` |  |
| debug | src/chatbot | Chatbot | src/chatbot | python, -m, debugpy, --listen, 5678, run.py | proposal | proposto | Starts the chatbot under debugpy, listening on port 5678. | run.py is a plain Python entry point and debugpy is Python's attach convention; debugpy is not among the pinned requirements. |  | src/chatbot/Dockerfile:24, src/chatbot/run.py:69 | not measured | `[{"root": "src/chatbot", "argv": ["pip", "install", "debugpy"]}]` | web |
| debug | github.com/open-telemetry/opentelemetry-demo/src/checkout |  | src/checkout | dlv, debug, main.go | proposal | proposto | Builds and starts checkout under Delve. | The Dockerfile builds the binary from main.go, and Delve is Go's debugger: dlv debug builds and starts the same entry under it. |  | src/checkout/Dockerfile:20, src/checkout/main.go:163 | not measured |  |  |
| debug | src/fraud-detection |  | src/fraud-detection | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, -jar, fraud-detection-1.0-all.jar | proposal | proposto | Starts fraud detection waiting for a debugger on port 5005. | The service starts as java -jar, and JDWP is the JVM's attach convention. |  | src/fraud-detection/Dockerfile:26, src/fraud-detection/build.gradle.kts:102 | not measured |  |  |
| debug | frontend | Frontend | src/frontend | next, dev | proposal | proposto | Starts the Next.js development server with the Node inspector open. | The dev script already passes NODE_OPTIONS to next dev; --inspect is Node's attach convention and Next.js documents it through NODE_OPTIONS. | `{"NODE_OPTIONS": "--inspect --require ./utils/telemetry/Instrumentation.js"}` | src/frontend/package.json:6 | not measured |  | web |
| debug | src/mcp |  | src/mcp | python, -m, debugpy, --listen, 5678, run.py | proposal | proposto | Starts the MCP server under debugpy, listening on port 5678. | run.py is a plain Python entry point and debugpy is Python's attach convention; debugpy is not among the pinned requirements. |  | src/mcp/Dockerfile:25, src/mcp/run.py:38 | not measured | `[{"root": "src/mcp", "argv": ["pip", "install", "debugpy"]}]` |  |
| debug | payment |  | src/payment | node, --inspect, index.js | proposal | proposto | Starts the payment service with the Node inspector open. | The service is a plain Node entry file, and --inspect is Node's attach convention. |  | src/payment/package.json:7, src/payment/Dockerfile:42 | not measured |  |  |
| debug | github.com/opentelemetry/opentelemetry-demo/src/product-catalog |  | src/product-catalog | dlv, debug, . | proposal | proposto | Builds and starts the product catalog under Delve. | The Dockerfile builds the binary from the package in this folder, and Delve is Go's debugger: dlv debug builds and starts the same package under it. |  | src/product-catalog/Dockerfile:19, src/product-catalog/main.go:103 | not measured |  |  |
| debug | src/recommendation |  | src/recommendation | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, -jar, recommendation.jar | proposal | proposto | Starts the recommendation service waiting for a debugger on port 5005. | The service starts as java -jar, and JDWP is the JVM's attach convention. |  | src/recommendation/Dockerfile:29, src/recommendation/build.gradle:107 | not measured |  |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| IMAGE_NAME | Repository of the demo's images, the first part of every image name. | no |  | starts, builds, tests | compose.yaml:33 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| DEMO_VERSION | Tag of the images Compose runs and builds. | no |  | starts, builds, tests | compose.yaml:33 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| IMAGE_VERSION | Tag of the images used as build cache, also given to currency as VERSION. | no | currency | starts, builds | compose.yaml:39 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OTEL_JAVA_AGENT_VERSION | Version of the OpenTelemetry Java agent downloaded into the ad, fraud-detection and Kafka images. | no | src/ad, src/fraud-detection | builds | compose.yaml:41 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "ci", "at": ".github/workflows/component-build-images.yml:300", "how": "reference"}]` |  |
| OPENTELEMETRY_CPP_VERSION | Version of opentelemetry-cpp cloned and built into the currency image. | no | currency, demo-proto, opentelemetry-demo | builds, prepares | src/currency/Dockerfile:26 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.yaml:189", "how": "reference"}, {"where": "ci", "at": ".github/workflows/component-build-images.yml:301", "how": "reference"}]` |  |
| OPAMP_GO_REF | Git reference of opamp-go from which the OpAMP server image is built. | no |  | builds | src/opamp-server/Dockerfile:6 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.observability.yaml:148", "how": "reference"}, {"where": "ci", "at": ".github/workflows/component-build-images.yml:302", "how": "reference"}]` |  |
| COLLECTOR_CONTRIB_IMAGE | Image of the OpenTelemetry Collector. | no |  | starts | compose.yaml:847 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| COLLECTOR_EBPF_PROFILER_IMAGE | Image of the eBPF profiler, used only by make start-profiling. | no |  | starts | compose.profiling.yaml:11 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` | eBPF profiling |
| FIREPIT_IMAGE | Image of Firepit, the profile viewer, used only by make start-profiling. | no |  | starts | compose.profiling.yaml:32 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` | eBPF profiling |
| FLAGD_IMAGE | Image of flagd. | no |  | starts | compose.yaml:702 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| GRAFANA_IMAGE | Image of Grafana. | no |  | starts | compose.observability.yaml:44 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| JAEGERTRACING_IMAGE | Image of Jaeger. | no |  | starts | compose.observability.yaml:14 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| POSTGRES_IMAGE | Image of PostgreSQL for astronomy-db. | no |  | starts | compose.yaml:797 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| PROMETHEUS_IMAGE | Image of Prometheus. | no |  | starts | compose.observability.yaml:66 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| VALKEY_IMAGE | Image of Valkey for valkey-cart. | no |  | starts | compose.yaml:821 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| ACCOUNTING_DOCKERFILE | Path of the Dockerfile of accounting. | no |  | builds | compose.full.yaml:17 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| AD_DOCKERFILE | Path of the Dockerfile of ad. | no |  | builds | compose.yaml:37 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| AGENT_DOCKERFILE | Path of the Dockerfile of agent. | no |  | builds | compose.agent.yaml:21 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| CART_DOCKERFILE | Path of the Dockerfile of cart. | no |  | builds | compose.yaml:85 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| CHATBOT_DOCKERFILE | Path of the Dockerfile of chatbot. | no |  | builds | compose.agent.yaml:106 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| CHECKOUT_DOCKERFILE | Path of the Dockerfile of checkout. | no |  | builds | compose.yaml:123 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| CURRENCY_DOCKERFILE | Path of the Dockerfile of currency. | no |  | builds | compose.yaml:185 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| EMAIL_DOCKERFILE | Path of the Dockerfile of email. | no |  | builds | compose.yaml:223 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| FLAGD_UI_DOCKERFILE | Path of the Dockerfile of flagd-ui. | no |  | builds | compose.yaml:733 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| FRAUD_DOCKERFILE | Path of the Dockerfile of fraud-detection. | no |  | builds | compose.full.yaml:52 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| FRONTEND_DOCKERFILE | Path of the Dockerfile of frontend. | no |  | builds | compose.yaml:260 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| FRONTEND_PROXY_DOCKERFILE | Path of the Dockerfile of frontend-proxy. | no |  | builds | compose.yaml:328 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| IMAGE_PROVIDER_DOCKERFILE | Path of the Dockerfile of image-provider. | no |  | builds | compose.yaml:394 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| KAFKA_DOCKERFILE | Path of the Dockerfile of kafka. | no |  | builds | compose.full.yaml:94 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| LOAD_GENERATOR_DOCKERFILE | Path of the Dockerfile of load-generator. | no |  | builds | compose.yaml:427 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| MCP_DOCKERFILE | Path of the Dockerfile of mcp. | no |  | builds | compose.agent.yaml:74 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OPAMP_SERVER_DOCKERFILE | Path of the Dockerfile of opamp-server. | no |  | builds | compose.observability.yaml:146 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OPENSEARCH_DOCKERFILE | Path of the Dockerfile of opensearch. | no |  | builds | compose.observability.yaml:99 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| PAYMENT_DOCKERFILE | Path of the Dockerfile of payment. | no |  | builds | compose.yaml:476 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| PRODUCT_CATALOG_DOCKERFILE | Path of the Dockerfile of product-catalog. | no |  | builds | compose.yaml:525 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| QUOTE_DOCKERFILE | Path of the Dockerfile of quote. | no |  | builds | compose.yaml:575 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| RECOMMENDATION_DOCKERFILE | Path of the Dockerfile of recommendation. | no |  | builds | compose.yaml:612 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| SHIPPING_DOCKERFILE | Path of the Dockerfile of shipping. | no |  | builds | compose.yaml:658 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| TELEMETRY_DOCS_DOCKERFILE | Path of the Dockerfile of telemetry-docs. | no |  | builds | compose.yaml:772 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| ENV_PLATFORM | Name of the platform shown by the shop's platform flag. | no | frontend | starts, builds | src/frontend/pages/_document.tsx:8, src/frontend/next.config.js:23 | no | src/frontend/next.config.js:23 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| IPV6_ENABLED | Makes currency, payment, quote and shipping listen on IPv6. | no | currency, payment, openteletry-demo/quote, shipping | starts | src/payment/index.js:51, src/currency/src/server.cpp:283, src/quote/public/index.php:93, src/shipping/src/main.rs:36 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| HOST_FILESYSTEM | Host path mounted read-only in the collector for the host metrics. | no |  | starts | compose.yaml:862 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| DOCKER_SOCK | Path of the Docker socket mounted in the collector for the container metrics. | no |  | starts | compose.yaml:863 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OTEL_COLLECTOR_HOST | Host name of the collector, used in every OTLP endpoint and by the proxy. | no | frontend, src/telemetry-docs, test/telemetry | starts, tests | compose.yaml:55, src/frontend/pages/_document.tsx:8, src/frontend-proxy/envoy.tmpl.yaml:184, src/jaeger/config.yml:23, src/otel-collector/otelcol-config.yml:15, src/otel-collector/otelcol-ebpf-profiling.yml:20, src/image-provider/nginx.conf.template:11, src/telemetry-docs/nginx.conf.template:20, test/telemetry/conftest.py:58 | yes | test/telemetry/conftest.py:58 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OTEL_COLLECTOR_PORT_GRPC | OTLP gRPC port of the collector. | no | src/telemetry-docs, test/telemetry | starts, tests | compose.yaml:867, src/frontend-proxy/envoy.tmpl.yaml:185, src/otel-collector/otelcol-config.yml:15, src/otel-collector/otelcol-ebpf-profiling.yml:20, src/image-provider/nginx.conf.template:11, src/telemetry-docs/nginx.conf.template:20, test/telemetry/conftest.py:59 | yes | test/telemetry/conftest.py:59 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OTEL_COLLECTOR_PORT_HTTP | OTLP HTTP port of the collector. | no |  | starts | compose.yaml:868, src/frontend-proxy/envoy.tmpl.yaml:198, src/jaeger/config.yml:23, src/otel-collector/otelcol-config.yml:17 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OTEL_COLLECTOR_CONFIG | Path of the collector's base configuration file. | no |  | starts | compose.yaml:864 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OTEL_COLLECTOR_CONFIG_FULL | Path of the collector's configuration layer for the full demo. | no |  | starts | compose.full.yaml:147 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OTEL_COLLECTOR_CONFIG_OBSERVABILITY | Path of the collector's configuration layer for the observability stack. | no |  | starts | compose.observability.yaml:193 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OTEL_COLLECTOR_CONFIG_EXTRAS | Path of the collector's extras configuration file. | no |  | starts | compose.yaml:865 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OTEL_COLLECTOR_SELINUX_LABEL | SELinux label of the collector's container. | no |  | starts | compose.yaml:860 | no | compose.yaml:860 |  |  |
| OTEL_EXPORTER_OTLP_ENDPOINT | OTLP endpoint every service's SDK or agent exports to; flagd-ui requires it in production and raises without it. | no | flagd_ui | starts | src/flagd-ui/config/runtime.exs:40 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.yaml:55", "how": "reference"}, {"where": "compose", "at": "compose.yaml:743", "how": "reference"}]` |  |
| OTEL_EXPORTER_OTLP_TRACES_ENDPOINT | OTLP traces endpoint forwarded into the Next.js build environment by next.config.js. | no | frontend | starts, builds | src/frontend/next.config.js:24 | no | src/frontend/next.config.js:24 |  |  |
| PUBLIC_OTEL_EXPORTER_OTLP_TRACES_ENDPOINT | OTLP traces endpoint the browser exports to, as seen from outside the Compose network. | no | frontend | starts, builds | src/frontend/pages/_document.tsx:8, src/frontend/next.config.js:26 | no | src/frontend/next.config.js:26 | `[{"where": "env file", "at": ".env", "how": "literal"}]` | browser traces |
| OTEL_SERVICE_NAMESPACE | Service namespace the proxy puts in its telemetry. | no |  | starts | src/frontend-proxy/envoy.tmpl.yaml:128 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OTEL_RESOURCE_ATTRIBUTES | Resource attributes of the telemetry; Compose appends service.criticality for each service. | no | github.com/opentelemetry/opentelemetry-demo/src/product-catalog | starts | src/product-catalog/opamp.go:66 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.yaml:58", "how": "reference"}]` |  |
| OTEL_EXPORTER_OTLP_METRICS_TEMPORALITY_PREFERENCE | Temporality of the exported metrics, read by the SDKs. | no |  | starts | compose.yaml:56 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OTEL_EXPORTER_OTLP_METRICS_DEFAULT_HISTOGRAM_AGGREGATION | Histogram aggregation of the exported metrics, read by the SDKs. | no |  | starts | compose.yaml:57 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OTEL_SERVICE_NAME | Service name of the telemetry, set per service by Compose. | no | frontend, payment, src/agent, src/mcp, src/telemetry-docs | starts, builds | src/frontend/next.config.js:25, src/payment/logger.js:9, src/agent/run.py:24, src/mcp/run.py:21, src/image-provider/nginx.conf.template:15, src/telemetry-docs/nginx.conf.template:27 | no | src/frontend/next.config.js:25 | `[{"where": "compose", "at": "compose.yaml:283", "how": "literal"}, {"where": "compose", "at": "compose.yaml:786", "how": "literal"}]` |  |
| WEB_OTEL_SERVICE_NAME | Service name of the browser's telemetry. | no | frontend | starts | src/frontend/pages/_document.tsx:8 | no |  | `[{"where": "compose", "at": "compose.yaml:287", "how": "literal"}]` |  |
| OTEL_CONFIG_FILE | Path of the declarative OpenTelemetry configuration mounted in product-catalog. | no | github.com/opentelemetry/opentelemetry-demo/src/product-catalog | starts | compose.yaml:546 | no |  | `[{"where": "compose", "at": "compose.yaml:546", "how": "literal"}]` |  |
| _JAVA_OPTIONS | JVM options passed through from the host, a workaround for a JDK bug on macOS. | no |  | starts | compose.yaml:65 | no |  |  |  |
| AD_PORT | gRPC port of the ad service. | no | src/ad | starts | src/ad/src/main/java/oteldemo/AdService.java:100 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| AD_PROMETHEUS_PORT | Port of the ad service's Prometheus metrics, scraped by the collector. | no | src/ad | starts | src/ad/src/main/java/oteldemo/AdService.java:106, src/otel-collector/otelcol-config.yml:89 | no | src/ad/src/main/java/oteldemo/AdService.java:106 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| AD_ADDR | Address of the ad service for the frontend. | no | frontend | starts, builds | src/frontend/gateways/rpc/Ad.gateway.ts:7, src/frontend/next.config.js:16 | no | src/frontend/gateways/rpc/Ad.gateway.ts:7 | `[{"where": "env file", "at": ".env", "how": "literal"}]` | ads |
| CART_PORT | Port of the cart service, given to ASP.NET Core as ASPNETCORE_HTTP_PORTS. | no |  | starts | compose.yaml:107 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| ASPNETCORE_HTTP_PORTS | Port ASP.NET Core listens on in the cart service. | no | cart | starts | compose.yaml:107 | no |  | `[{"where": "compose", "at": "compose.yaml:107", "how": "reference"}]` |  |
| CART_ADDR | Address of the cart service for checkout and the frontend. | no | github.com/open-telemetry/opentelemetry-demo/src/checkout, frontend | starts, builds | src/checkout/main.go:228, src/frontend/gateways/rpc/Cart.gateway.ts:7, src/frontend/next.config.js:17 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| CHECKOUT_PORT | gRPC port of checkout. | no | github.com/open-telemetry/opentelemetry-demo/src/checkout | starts | src/checkout/main.go:165 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| CHECKOUT_ADDR | Address of checkout for the frontend. | no | frontend | starts, builds | src/frontend/gateways/rpc/Checkout.gateway.ts:7, src/frontend/next.config.js:18 | no | src/frontend/gateways/rpc/Checkout.gateway.ts:7 | `[{"where": "env file", "at": ".env", "how": "literal"}]` | order placement |
| CURRENCY_PORT | gRPC port of currency, passed to the binary as its argument. | no | currency | starts | src/currency/Dockerfile:60 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| CURRENCY_ADDR | Address of currency for checkout and the frontend. | no | github.com/open-telemetry/opentelemetry-demo/src/checkout, frontend | starts, builds | src/checkout/main.go:233, src/frontend/gateways/rpc/Currency.gateway.ts:7, src/frontend/next.config.js:19 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| VERSION | Version the currency service reports in its telemetry. | no | currency | starts | src/currency/src/server.cpp:122 | no |  | `[{"where": "compose", "at": "compose.yaml:200", "how": "reference"}]` |  |
| EMAIL_PORT | HTTP port of the email service; without it Sinatra uses its own default. | no | src/email | starts | src/email/email_server.rb:18 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| EMAIL_ADDR | Base URL of the email service for checkout. | no | github.com/open-telemetry/opentelemetry-demo/src/checkout | starts | src/checkout/main.go:238 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| APP_ENV | Sinatra environment of the email service. | no | src/email | starts | compose.yaml:234 | no |  | `[{"where": "compose", "at": "compose.yaml:234", "how": "literal"}]` |  |
| ENVOY_ADDR | Address the proxy listens on. | no |  | starts | src/frontend-proxy/envoy.tmpl.yaml:8 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| ENVOY_PORT | Port of the proxy, the one published on the host. | no | test/telemetry | starts, tests | src/frontend-proxy/envoy.tmpl.yaml:9, test/telemetry/conftest.py:79 | yes | test/telemetry/conftest.py:79 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| ENVOY_ADMIN_PORT | Port of Envoy's admin interface. | no |  | starts | src/frontend-proxy/envoy.tmpl.yaml:346 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| FRONTEND_HOST | Host name of the frontend for the proxy. | no |  | starts | src/frontend-proxy/envoy.tmpl.yaml:210 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| FRONTEND_PORT | Port of the frontend, given to Next.js as PORT. | no | frontend | starts, tests | src/frontend-proxy/envoy.tmpl.yaml:211, src/frontend/cypress.config.ts:14 | yes | src/frontend/cypress.config.ts:14 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| PORT | Port the standalone Next.js server listens on. | no | frontend | starts | compose.yaml:271 | no |  | `[{"where": "compose", "at": "compose.yaml:271", "how": "reference"}]` |  |
| FRONTEND_ADDR | Address of the frontend, the base URL of the Cypress tests in production mode. | no | frontend | starts, tests | src/frontend/cypress.config.ts:14 | no | src/frontend/cypress.config.ts:14 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| FRONTEND_PROXY_ADDR | Address of the proxy for the collector's HTTP check. | no |  | starts | src/otel-collector/otelcol-config.yml:28 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| IMAGE_PROVIDER_HOST | Host name of the image provider. | no |  | starts | src/frontend-proxy/envoy.tmpl.yaml:223, src/otel-collector/otelcol-config.yml:30 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| IMAGE_PROVIDER_PORT | Port nginx of the image provider listens on. | no |  | starts | src/image-provider/nginx.conf.template:22, src/frontend-proxy/envoy.tmpl.yaml:224, src/otel-collector/otelcol-config.yml:30 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| LOCUST_WEB_PORT | Port of Locust's web interface. | no | src/load-generator | starts | compose.yaml:438, src/frontend-proxy/envoy.tmpl.yaml:263 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| LOCUST_WEB_HOST | Host name of the load generator for the proxy; in its own container Compose sets the address Locust binds to. | no | src/load-generator | starts | src/frontend-proxy/envoy.tmpl.yaml:262 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.yaml:453", "how": "literal"}]` |  |
| LOCUST_USERS | Number of simulated users, read by Locust. | no | src/load-generator | starts | compose.yaml:439 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| LOCUST_HOST | Base URL the simulated users call, the frontend proxy. | no | src/load-generator | starts | compose.yaml:440 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| LOCUST_HEADLESS | Runs Locust without its web interface, read by Locust. | no | src/load-generator | starts | compose.yaml:441 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| LOCUST_AUTOSTART | Starts the load as soon as Locust starts, read by Locust. | no | src/load-generator | starts | compose.yaml:442 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| LOCUST_HTTP_USER_WEIGHT | Weight of the HTTP users. | no | src/load-generator | starts | src/load-generator/locustfile.py:142 | no | src/load-generator/locustfile.py:142 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| LOCUST_BROWSER_USER_WEIGHT | Weight of the browser users. | no | src/load-generator | starts | src/load-generator/locustfile.py:267 | no | src/load-generator/locustfile.py:267 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| LOCUST_BROWSER_TRAFFIC_ENABLED | Turns on the Playwright users. | no | src/load-generator | starts | src/load-generator/locustfile.py:263 | no | src/load-generator/locustfile.py:263 | `[{"where": "compose", "at": "compose.yaml:443", "how": "literal"}]` | browser traffic |
| PAYMENT_PORT | gRPC port of the payment service. | no | payment | starts | src/payment/index.js:58 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| PAYMENT_ADDR | Address of the payment service for checkout. | no | github.com/open-telemetry/opentelemetry-demo/src/checkout | starts | src/checkout/main.go:243 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| PRODUCT_CATALOG_PORT | gRPC port of the product catalog. | no | github.com/opentelemetry/opentelemetry-demo/src/product-catalog | starts | src/product-catalog/main.go:188 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| PRODUCT_CATALOG_ADDR | Address of the product catalog for checkout, the frontend and recommendation. | no | github.com/open-telemetry/opentelemetry-demo/src/checkout, frontend, src/recommendation | starts, builds | src/checkout/main.go:223, src/frontend/gateways/rpc/ProductCatalog.gateway.ts:7, src/frontend/next.config.js:20, src/recommendation/src/main/resources/application.yaml:13 | yes | src/recommendation/src/main/resources/application.yaml:13 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| QUOTE_PORT | HTTP port of the quote service. | no | openteletry-demo/quote | starts | src/quote/public/index.php:100 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| QUOTE_ADDR | Base URL of the quote service for shipping. | no | shipping | starts | src/shipping/src/shipping_service/quote.rs:52 | no | src/shipping/src/shipping_service/quote.rs:53 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| RECOMMENDATION_PORT | gRPC port of the recommendation service. | no | src/recommendation | starts | src/recommendation/src/main/resources/application.yaml:9 | no | src/recommendation/src/main/resources/application.yaml:9 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| RECOMMENDATION_ADDR | Address of the recommendation service for the frontend. | no | frontend | starts, builds | src/frontend/gateways/rpc/Recommendations.gateway.ts:7, src/frontend/next.config.js:21 | no | src/frontend/gateways/rpc/Recommendations.gateway.ts:7 | `[{"where": "env file", "at": ".env", "how": "literal"}]` | recommendations |
| SHIPPING_PORT | HTTP port of the shipping service; its health check falls back to 50050. | no | shipping | starts | src/shipping/src/main.rs:29, src/shipping/src/healthcheck.rs:9 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| SHIPPING_ADDR | Base URL of the shipping service for checkout and the frontend. | no | github.com/open-telemetry/opentelemetry-demo/src/checkout, frontend | starts, builds | src/checkout/main.go:218, src/frontend/gateways/http/Shipping.gateway.ts:6, src/frontend/next.config.js:22 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| FLAGD_HOST | Host name of flagd; the other services' flagd providers read it by themselves. | no | src/email, src/agent, src/load-generator | starts | src/email/email_server.rb:23, src/agent/src/agents/feature_flags.py:16, src/load-generator/locustfile.py:95, src/frontend-proxy/envoy.tmpl.yaml:236 | no | src/email/email_server.rb:23 | `[{"where": "env file", "at": ".env", "how": "literal"}]` | feature flags |
| FLAGD_PORT | gRPC port of flagd. | no | src/email, src/agent | starts | src/email/email_server.rb:24, src/agent/src/agents/feature_flags.py:17, src/frontend-proxy/envoy.tmpl.yaml:237 | no | src/email/email_server.rb:24 | `[{"where": "env file", "at": ".env", "how": "literal"}]` | feature flags |
| FLAGD_OFREP_PORT | OFREP port of flagd, used by the load generator. | no | src/load-generator | starts | src/load-generator/locustfile.py:95 | no | src/load-generator/locustfile.py:95 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| FLAGD_TLS | Makes the email service reach flagd over TLS. | no | src/email | starts | src/email/email_server.rb:25 | no | src/email/email_server.rb:25 |  |  |
| FLAGD_UI_HOST | Host name of the Flagd UI for the proxy. | no |  | starts | src/frontend-proxy/envoy.tmpl.yaml:249 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| FLAGD_UI_PORT | HTTP port of the Flagd UI. | no | flagd_ui | starts | src/flagd-ui/config/runtime.exs:46, src/frontend-proxy/envoy.tmpl.yaml:250 | no | src/flagd-ui/config/runtime.exs:46 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| SECRET_KEY_BASE | Key Phoenix signs the Flagd UI's sessions with; the release refuses to start without it. | yes | flagd_ui | starts | src/flagd-ui/config/runtime.exs:33 | yes |  | `[{"where": "compose", "at": "compose.yaml:748", "how": "literal"}]` |  |
| PHX_HOST | Host name in the URLs the Flagd UI builds. | no | flagd_ui | starts | src/flagd-ui/config/runtime.exs:45 | no | src/flagd-ui/config/runtime.exs:45 | `[{"where": "compose", "at": "compose.yaml:749", "how": "literal"}]` |  |
| PHX_SERVER | Makes the release serve HTTP; bin/server sets it. | no | flagd_ui | starts | src/flagd-ui/config/runtime.exs:22 | yes |  | `[{"where": "script", "at": "src/flagd-ui/rel/overlays/bin/server:5", "how": "literal"}]` |  |
| DNS_CLUSTER_QUERY | DNS query for clustering the Flagd UI's nodes; unset in the demo. | no | flagd_ui | starts | src/flagd-ui/config/runtime.exs:48 | no |  |  |  |
| MIX_ENV | Mix environment of the Flagd UI: test in the test stage, prod in the builder. | no | flagd_ui | tests, builds, prepares | src/flagd-ui/Dockerfile:37 | no |  | `[{"where": "dockerfile", "at": "src/flagd-ui/Dockerfile:34", "how": "literal"}, {"where": "dockerfile", "at": "src/flagd-ui/Dockerfile:51", "how": "literal"}]` |  |
| KAFKA_HOST | Host name in the Kafka listeners. | no |  | starts | compose.full.yaml:105 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| KAFKA_ADDR | Address of the Kafka broker: accounting and fraud detection stop without it, checkout only skips the publication. | no | github.com/open-telemetry/opentelemetry-demo/src/checkout, Accounting, src/fraud-detection | starts | src/accounting/Consumer.cs:42, src/checkout/main.go:248, src/fraud-detection/src/main/kotlin/frauddetection/main.kt:50 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| KAFKA_TOPIC | Name of the Kafka topic of the orders. | no | github.com/open-telemetry/opentelemetry-demo/src/checkout, Accounting, src/fraud-detection | starts | src/checkout/kafka/producer.go:19, src/accounting/Consumer.cs:31, src/fraud-detection/src/main/kotlin/frauddetection/main.kt:26 | no | src/checkout/kafka/producer.go:22 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| VALKEY_PORT | Port of valkey-cart. | no |  | starts | compose.yaml:830 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| VALKEY_ADDR | Address of Valkey for the cart service, which exits without it. | no | cart | starts | src/cart/src/Program.cs:25 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| VALKEY_PASSWORD | Password of Valkey for the cart service; unset in the demo. | yes | cart | starts | src/cart/src/Program.cs:31 | no |  |  | Valkey authentication |
| VALKEY_TLS | Makes the cart service reach Valkey over TLS. | no | cart | starts | src/cart/src/Program.cs:32 | no |  |  | Valkey over TLS |
| POSTGRES_HOST | Host name of astronomy-db in the connection strings and in the collector. | no |  | starts | compose.yaml:548, compose.full.yaml:33, src/otel-collector/otelcol-config.yml:54 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| POSTGRES_PORT | Port of astronomy-db. | no |  | starts | compose.yaml:805, src/otel-collector/otelcol-config.yml:54 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Password of the PostgreSQL superuser of astronomy-db. | yes |  | starts | compose.yaml:808 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| POSTGRES_ASTRONOMY_PASSWORD | Password of astronomy_user, put by Compose into DB_CONNECTION_STRING. | yes |  | starts | compose.yaml:548 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| POSTGRES_MONITORING_PASSWORD | Password of monitoring_user for the collector's PostgreSQL receiver. | yes |  | starts | src/otel-collector/otelcol-config.yml:56 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` | PostgreSQL metrics |
| DB_CONNECTION_STRING | Connection string of astronomy_db with the user's password in it: a URL for product-catalog, an Npgsql string for accounting. | yes | github.com/opentelemetry/opentelemetry-demo/src/product-catalog, Accounting | starts | src/product-catalog/main.go:68, src/accounting/Consumer.cs:22, src/accounting/Consumer.cs:50 | yes |  | `[{"where": "compose", "at": "compose.yaml:548", "how": "reference"}, {"where": "compose", "at": "compose.full.yaml:33", "how": "reference"}]` |  |
| GRAFANA_HOST | Host name of Grafana for the proxy. | no |  | starts | src/frontend-proxy/envoy.tmpl.yaml:275 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| GRAFANA_PORT | Port of Grafana. | no |  | starts | src/frontend-proxy/envoy.tmpl.yaml:276 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| JAEGER_HOST | Host name of Jaeger. | no | test/telemetry | starts, tests | src/jaeger/config.yml:55, src/frontend-proxy/envoy.tmpl.yaml:288, test/telemetry/conftest.py:15 | yes | test/telemetry/conftest.py:15 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| JAEGER_UI_PORT | Port of Jaeger's interface and query API. | no | test/telemetry | starts, tests | src/frontend-proxy/envoy.tmpl.yaml:289, test/telemetry/conftest.py:16 | yes | test/telemetry/conftest.py:16 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| JAEGER_GRPC_PORT | OTLP gRPC port of Jaeger. | no |  | starts | src/jaeger/config.yml:55 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| JAEGER_URL | Whole URL of Jaeger for the telemetry tests, in place of host and port. | no | test/telemetry | tests | test/telemetry/conftest.py:17 | no | test/telemetry/conftest.py:17 |  |  |
| MEMORY_MAX_TRACES | Maximum number of traces Jaeger keeps in memory. | no |  | starts | src/jaeger/config.yml:43 | yes |  | `[{"where": "compose", "at": "compose.observability.yaml:32", "how": "literal"}]` |  |
| OPENSEARCH_HOST | Host name of OpenSearch for the telemetry tests. | no | test/telemetry | tests | test/telemetry/conftest.py:54 | no | test/telemetry/conftest.py:54 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OPENSEARCH_PORT | Port of OpenSearch for the telemetry tests. | no | test/telemetry | tests | test/telemetry/conftest.py:55 | no | test/telemetry/conftest.py:55 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OPENSEARCH_URL | Whole URL of OpenSearch for the telemetry tests. | no | test/telemetry | tests | test/telemetry/conftest.py:56 | no | test/telemetry/conftest.py:56 |  |  |
| PROMETHEUS_HOST | Host name of Prometheus for the telemetry tests. | no | test/telemetry | tests | test/telemetry/conftest.py:50 | no | test/telemetry/conftest.py:50 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| PROMETHEUS_PORT | Port of Prometheus, published on the host. | no | test/telemetry | starts, tests | compose.observability.yaml:86, test/telemetry/conftest.py:51 | yes | test/telemetry/conftest.py:51 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| PROMETHEUS_ADDR | Address of Prometheus for Jaeger's metrics storage. | no |  | starts | src/jaeger/config.yml:47 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| PROMETHEUS_URL | Whole URL of Prometheus for the telemetry tests. | no | test/telemetry | tests | test/telemetry/conftest.py:52 | no | test/telemetry/conftest.py:52 |  |  |
| OPAMP_SERVER_HOST | Host name of the OpAMP server. | no |  | starts | compose.observability.yaml:207, src/frontend-proxy/envoy.tmpl.yaml:302 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OPAMP_SERVER_UI_PORT | Port of the OpAMP server's interface. | no |  | starts | src/frontend-proxy/envoy.tmpl.yaml:303 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| OPAMP_SERVER_ENDPOINT | URL of the OpAMP server for cart, product-catalog and chatbot. | no | cart, github.com/opentelemetry/opentelemetry-demo/src/product-catalog, src/chatbot | starts | src/cart/src/Program.cs:97, src/product-catalog/opamp.go:45, src/chatbot/src/opamp.py:136 | no |  | `[{"where": "compose", "at": "compose.observability.yaml:207", "how": "reference"}, {"where": "compose", "at": "compose.observability.yaml:215", "how": "reference"}, {"where": "compose", "at": "compose.agent.yaml:124", "how": "reference"}]` | OpAMP reporting |
| OPAMP_SERVER_TLS_INSECURE_SKIP_VERIFY | Accepts the OpAMP server's self-signed certificate. | no | cart, github.com/opentelemetry/opentelemetry-demo/src/product-catalog, src/chatbot | starts | src/cart/src/Program.cs:99, src/product-catalog/opamp.go:140, src/chatbot/src/opamp.py:142 | no |  | `[{"where": "compose", "at": "compose.observability.yaml:208", "how": "literal"}, {"where": "compose", "at": "compose.observability.yaml:216", "how": "literal"}, {"where": "compose", "at": "compose.agent.yaml:125", "how": "literal"}]` |  |
| FIREPIT_HOST | Host name of Firepit for the proxy; the template needs it even without profiling. | no |  | starts | src/frontend-proxy/envoy.tmpl.yaml:340 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| FIREPIT_PORT | Port of Firepit. | no |  | starts | src/frontend-proxy/envoy.tmpl.yaml:341 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| TELEMETRY_DOCS_HOST | Host name of the telemetry documentation for the proxy. | no |  | starts | src/frontend-proxy/envoy.tmpl.yaml:315 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| TELEMETRY_DOCS_PORT | Port nginx of the telemetry documentation listens on. | no | src/telemetry-docs | starts | src/telemetry-docs/nginx.conf.template:34, src/telemetry-docs/Dockerfile:56, src/frontend-proxy/envoy.tmpl.yaml:316 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| GRAPH_RECURSION_LIMIT | Maximum number of steps of the agent's graph. | no | src/agent | starts | src/agent/src/agents/agents.py:44 | no | src/agent/src/agents/agents.py:44 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| MCP_ENDPOINT | Host name of the MCP server. | no | src/agent, test/telemetry | starts, tests | src/agent/src/agents/agents.py:45, test/telemetry/conftest.py:65 | no | src/agent/src/agents/agents.py:45 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| MCP_PORT | Port of the MCP server. | no | src/mcp, src/agent, test/telemetry | starts, tests | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:19, src/agent/src/agents/agents.py:45, test/telemetry/conftest.py:66 | no | src/mcp/src/mcp_server/astronomy_shop_mcp_server.py:19 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| MCP_ENABLED | Makes the agent take its tools from the MCP server instead of calling them directly. | no | src/agent | starts | src/agent/src/agents/agents.py:51 | no | src/agent/src/agents/agents.py:51 | `[{"where": "env file", "at": ".env", "how": "literal"}]` | tools through the MCP server |
| AGENT_ENDPOINT | Host name of the agent. | no | src/chatbot, src/load-generator, test/telemetry | starts, tests | src/chatbot/src/chat_interface/chat_interface.py:151, src/load-generator/locustfile.py:138, test/telemetry/conftest.py:61 | no | src/chatbot/src/chat_interface/chat_interface.py:151 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| AGENT_PORT | Port of the agent. | no | src/agent, src/chatbot, src/load-generator, test/telemetry | starts, tests | src/agent/src/agents/agents.py:111, src/chatbot/src/chat_interface/chat_interface.py:151, src/load-generator/locustfile.py:139, test/telemetry/conftest.py:62 | no | src/agent/src/agents/agents.py:111 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| CHATBOT_HOST | Host name of the chatbot for the proxy; the template needs it even without the agentic layer. | no | test/telemetry | starts, tests | src/frontend-proxy/envoy.tmpl.yaml:328, test/telemetry/conftest.py:69 | yes | test/telemetry/conftest.py:69 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| CHATBOT_PORT | Port of the chatbot's Gradio server. | no | src/chatbot, test/telemetry | starts, tests | src/chatbot/src/chat_interface/chat_interface.py:148, src/frontend-proxy/envoy.tmpl.yaml:329, test/telemetry/conftest.py:70 | no | src/chatbot/src/chat_interface/chat_interface.py:148 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| CHATBOT_ROOT_PATH | Path prefix under which the proxy serves the chatbot. | no | src/chatbot | starts | src/chatbot/src/chat_interface/chat_interface.py:152 | no | src/chatbot/src/chat_interface/chat_interface.py:152 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| CHATBOT_ENDPOINT | Address the Gradio server binds to. | no | src/chatbot | starts | src/chatbot/src/chat_interface/chat_interface.py:147 | no | src/chatbot/src/chat_interface/chat_interface.py:147 |  |  |
| AGENT_CHAT_INTERFACE_TIMEOUT | Seconds the chatbot waits for the agent's answer. | no | src/chatbot | starts | src/chatbot/src/chat_interface/chat_interface.py:150 | no | src/chatbot/src/chat_interface/chat_interface.py:150 |  |  |
| LLM_BASE_URL | Base URL of the OpenAI-compatible model API. | no | src/agent | starts | src/agent/src/agents/llm.py:32 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` | live answers of the language model |
| LLM_MODEL | Name of the model, which also names the cassette to replay. | no | src/agent | starts | src/agent/src/agents/llm.py:24 | no | src/agent/src/agents/llm.py:24 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| LLM_TLS_VERIFY | Whether the agent verifies the model API's certificate. | no | src/agent | starts | src/agent/src/agents/llm.py:26 | no | src/agent/src/agents/llm.py:26 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| API_KEY | Key of the model API; without it the agent sends a dummy key. | yes | src/agent | starts | src/agent/src/agents/llm.py:35 | no | src/agent/src/agents/llm.py:37 | `[{"where": "env file", "at": ".env", "how": "literal"}]` | live answers of the language model |
| OPENAI_API_KEY | The same key under the name the OpenAI client library reads. | yes | src/agent | starts | compose.agent.yaml:45 | no |  | `[{"where": "compose", "at": "compose.agent.yaml:45", "how": "reference"}]` |  |
| USE_VCR | Makes the agent replay the model's answers from the recorded cassettes. | no | src/agent | starts, tests | src/agent/src/agents/llm.py:25, src/agent/src/agents/patch_vcr.py:32 | no | src/agent/src/agents/llm.py:25 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| VCR_MATCH_THRESHOLD | How close a request must be to a recorded one to replay it. | no | src/agent | starts | src/agent/src/agents/patch_vcr.py:105 | no | src/agent/src/agents/patch_vcr.py:105 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| APPLICATION_ENDPOINT | Host and port of the frontend the shop tools call. | no | src/shared, src/agent, src/mcp | starts | src/shared/tools.py:16 | no | src/shared/tools.py:16 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| TRACELOOP_BASE_URL | Endpoint the Traceloop SDK of agent and mcp exports to. | no | src/agent, src/mcp | starts | compose.agent.yaml:32 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` | telemetry export |
| LOG_LEVEL | Log level of the frontend's server side. | no | frontend | starts | src/frontend/utils/telemetry/logger.ts:7 | no | src/frontend/utils/telemetry/logger.ts:7 |  |  |
| EXPO_PUBLIC_FRONTEND_PROXY_PORT | Port of the frontend proxy the app calls when no URL is saved in its settings. | no | react-native-app | starts, builds | src/react-native-app/utils/Settings.ts:14 | yes |  | `[{"where": "env file", "at": "src/react-native-app/.env", "how": "literal"}]` |  |
| NODE_ENV | With production the Cypress base URL is http://FRONTEND_ADDR, otherwise localhost and FRONTEND_PORT; also gates LiveView debug helpers in flagd-ui's app.js. | no | frontend, flagd_ui | tests, builds | src/frontend/cypress.config.ts:14, src/flagd-ui/assets/js/app.js:38 | no |  | `[{"where": "compose", "at": "compose.tests.yaml:20", "how": "literal"}]` |  |
| CYPRESS_baseUrl | Base URL of the Cypress tests in the tests' container. | no | frontend | tests | compose.tests.yaml:18 | no |  | `[{"where": "compose", "at": "compose.tests.yaml:18", "how": "reference"}]` |  |
| TEST_SCOPE | Which services the telemetry tests expect: minimal, full or agentic. | no | test/telemetry | tests | test/telemetry/conftest.py:85, test/telemetry/test_agentic.py:18 | no | test/telemetry/conftest.py:85 | `[{"where": "script", "at": "Makefile:241", "how": "literal"}, {"where": "script", "at": "Makefile:259", "how": "literal"}, {"where": "script", "at": "Makefile:278", "how": "literal"}]` |  |
| WARMUP_SECONDS | How long the telemetry tests wait for the backends to fill. | no | test/telemetry | tests | test/telemetry/conftest.py:86 | no | test/telemetry/conftest.py:86 | `[{"where": "script", "at": "Makefile:242", "how": "reference"}, {"where": "ci", "at": ".github/workflows/run-telemetry-tests.yml:160", "how": "literal"}]` |  |
| POLL_TIMEOUT | How long each telemetry test polls for its signal. | no | test/telemetry | tests | test/telemetry/conftest.py:106 | no | test/telemetry/conftest.py:106 | `[{"where": "script", "at": "Makefile:243", "how": "reference"}, {"where": "ci", "at": ".github/workflows/run-telemetry-tests.yml:161", "how": "literal"}]` |  |
| WARMUP_PROBE_ENABLED | Makes the tests drive checkouts through the proxy before asserting. | no | test/telemetry | tests | test/telemetry/conftest.py:92 | no | test/telemetry/conftest.py:92 | `[{"where": "script", "at": "Makefile:244", "how": "reference"}]` |  |
| WARMUP_PROBE_CHECKOUTS | Number of checkouts of the warm-up probe. | no | test/telemetry | tests | test/telemetry/conftest.py:93 | no | test/telemetry/conftest.py:93 | `[{"where": "script", "at": "Makefile:245", "how": "reference"}]` |  |
| WARMUP_PROBE_TIMEOUT | How long the warm-up probe may take. | no | test/telemetry | tests | test/telemetry/conftest.py:94 | no | test/telemetry/conftest.py:94 | `[{"where": "script", "at": "Makefile:246", "how": "reference"}, {"where": "ci", "at": ".github/workflows/run-telemetry-tests.yml:162", "how": "literal"}]` |  |
| PYTEST_ADDOPTS | Extra pytest options set by the CI job; the Makefile's docker run does not pass it into the tests' container. | no |  | tests | .github/workflows/run-telemetry-tests.yml:163 | no |  | `[{"where": "ci", "at": ".github/workflows/run-telemetry-tests.yml:163", "how": "literal"}]` |  |
| FRONTEND_PROXY_HOST | Host name of the proxy for the telemetry tests. | no | test/telemetry | tests | test/telemetry/conftest.py:80 | no | test/telemetry/conftest.py:80 |  |  |
| FRONTEND_PROXY_URL | Whole URL of the proxy for the telemetry tests. | no | test/telemetry | tests | test/telemetry/conftest.py:81 | no | test/telemetry/conftest.py:82 |  |  |
| DOCKER_CMD | The docker command the Makefile uses, podman for instance. | no |  | tests, builds | Makefile:15 | no | Makefile:15 |  |  |
| DOCKER_COMPOSE_CMD | The compose command the Makefile uses. | no |  | starts, tests, builds | Makefile:16 | no | Makefile:16 |  |  |
| TARGETARCH | Target architecture of the .NET builds, given by BuildKit. | no | Accounting, cart, cart.tests | builds, tests | src/accounting/Dockerfile:5, src/cart/src/Dockerfile:19 | yes |  |  |  |
| BUILD_CONFIGURATION | Build configuration of accounting. | no | Accounting | builds | src/accounting/Dockerfile:13 | no | src/accounting/Dockerfile:6 |  |  |
| DOCKER_USERNAME | User of Docker Hub for pushing the images. | yes |  | release | .github/workflows/component-build-images.yml:276 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:24", "how": "secret"}]` |  |
| DOCKER_PASSWORD | Password of Docker Hub for pushing the images. | yes |  | release | .github/workflows/component-build-images.yml:277 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:25", "how": "secret"}]` |  |
| DEPENDABOT_TOKEN | GitHub token used by the Dependabot workflow to check out the PR branch and push regenerated protobuf files. | yes | opentelemetry-demo | prepares | .github/workflows/dependabot-auto-update-protobuf-diff.yml:31, .github/workflows/dependabot-auto-update-protobuf-diff.yml:38 | no |  | `[{"where": "ci", "at": ".github/workflows/dependabot-auto-update-protobuf-diff.yml:38", "how": "secret"}]` | automated protobuf diff push in CI |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The values of .env, .env.override and src/react-native-app/.env were not read: ports, addresses between services (AD_ADDR, CART_ADDR, …), image versions, LLM_BASE_URL and TRACELOOP_BASE_URL are known by name only; the ports cited come from the ARG defaults of the Dockerfiles and from the code. | tracked files of values that are not templates: only their names are taken |
| pb/ (demo.proto) belongs to no node: it is the contract shared by eleven units, copied or generated into each at build time. | a contract, not a part that runs; the arrows between services cite the generated clients and servers |
| internal/tools (misspell, addlicense, sanitycheck.py, check_collector_pipelines.py), .chloggen, .github, the root package.json, buildkitd.toml and the lint files belong to no node. | development tooling and documentation |
| src/shared is not in packages: it has no manifest; its files belong to the node Shop tools. | packages asks for a manifest that exists |
| oteldemo.ShippingService and oteldemo.EmailService are declared in demo.proto and checkout builds their clients (src/checkout/main.go:220, 240), but no call uses them: shipping and email speak HTTP JSON. oteldemo.FeatureFlagService has no implementer. | no arrow can be cited for these gRPC services |
| Every service exports telemetry to the collector and almost all read flagd: the flows Telemetry collection and Feature flag evaluation draw an arrow for the cases cited, not one per service and per flag. | the other arrows repeat the same configuration line of compose.yaml |
| The eBPF profiler and Firepit (compose.profiling.yaml) and their path /profiles are not nodes. | images of others started only by make start-profiling, with one configuration file in the project (src/otel-collector/otelcol-ebpf-profiling.yml) |
| The Grafana alerts (src/grafana/provisioning/alerting, with the contact point default-email) have no flow: whether and to whom an alert is delivered is not established. | the contact point's configuration names no mail server of the project |
| The services used only by CI (FOSSA, CodeQL, OSSF Scorecard, zizmor, lychee, dependabot, stale, reviewer assignment) are not nodes. | quality checks of the repository, outside the product's flows |
| Where the agent and the MCP server send their traces with Traceloop (TRACELOOP_BASE_URL) is not established: the arrow from the agent to the collector is not drawn. | the value is only in .env |
| The topic orders is created by no file: it comes into being at the first write because the broker has KAFKA_AUTO_CREATE_TOPICS_ENABLE=true. | no declaration of the topic to cite beyond its name in the code |
| The shop has no login and no accounts: the user is a random id created in the browser or in the app. The area accesso e identità is absent. | no login route or screen in the project |
| The screens of the Locust interface, of Jaeger, of Grafana and of the OpAMP server are not schermata nodes. | interfaces of software of others, with no file in the project beyond the configuration |
| There are no Kubernetes or Helm files: how the system runs outside Docker Compose is not established. | absent at this commit |

### Of the graph

| what | class |
| --- | --- |
| every address between services is an environment variable (X_ADDR, X_HOST, X_PORT) whose value is in the tracked .env, which was not opened: a call joins a route by method and path plus the Compose line that passes the variable, and the port numbers known here are the ARG defaults of the Dockerfiles | address_from_environment |
| the gRPC routes are named by the service and method of pb/demo.proto; each unit gets its client and server from that file in its own way (generated code checked in for Go and TypeScript, generated at build for C#, Java, Kotlin and C++, loaded at run time by payment with loadSync('demo.proto')), so a caller joins a handler only by the proto's names | generated_client |
| pb/demo.proto is copied or passed to eleven units by Dockerfiles and build scripts; in a plain checkout src/accounting/src/protos/demo.proto, src/currency/proto/demo.proto and src/payment/demo.proto do not exist | contract_copied_at_build |
| checkout builds clients of oteldemo.ShippingService and oteldemo.EmailService (src/checkout/main.go:220, 240) and never calls them: shipping and email are reached with HTTP JSON; oteldemo.FeatureFlagService has no implementer and no caller | unused_contract |
| the browser, the app, the load generator and the telemetry tests reach the frontend's /api routes through the Envoy proxy, whose routes are prefixes in a template filled by envsubst at start (src/frontend-proxy/envoy.tmpl.yaml): the proxy is not a module, and its prefixes (/images/, /flagservice/, /feature, /loadgen/, /jaeger/, /grafana/, /opamp/, /telemetry/, /chatbot/, /otlp-http/, /profiles/) are not in entry_points | proxy_prefix |
| flagd-ui is mounted under /feature by the proxy with prefix_rewrite /, and Phoenix builds its links with url path /feature (src/flagd-ui/config/config.exs:18): the routes of router.ex are /, /advanced, /scheduler and /api/*, the browser asks /feature/... | proxy_prefix |
| the same route has several kinds of caller: /api/cart is called by the frontend's own pages, the mobile app, the load generator, the shared tools of agent and mcp, and the telemetry tests | same_route_many_callers |
| src/shared/tools.py calls GET /api/cart with the parameter user_id (tools.py:79) while the route reads sessionId (src/frontend/pages/api/cart.ts:16), and the load generator calls it with no parameter (locustfile.py:186): the join holds on method and path, not on the parameters | parameter_mismatch |
| /api/products/[productId] is called with the id appended to a string (/api/products/ + product, f-string, template literal): the path parameter is a value at run time | path_parameter |
| the mobile app's gateway also defines getSupportedCurrencyList, getShippingCost, getProduct, listRecommendations and listAds (src/react-native-app/gateways/Api.gateway.ts:59, 69, 100, 107, 117), which no screen calls: they are not in routes | caller_without_use |
| tools.py is one file used by two modules: the Dockerfiles copy it into src/agents (agent) and src/mcp_server (mcp), where it is imported as src.agents.tools and src.mcp_server.tools; in a plain checkout those imports do not resolve | source_copied_at_build |
| the agent calls the tools either through the MCP session (MCP_ENABLED True) or directly as LangChain tools imported from the copied tools.py: which path a /prompt takes depends on that variable | indirect_call |
| POST /mcp is the default path of FastMCP's http transport and the Gradio page's /gradio_api/call/respond is a route of Gradio: neither path is written in the server's code, only in the callers | framework_route |
| the health checks (grpc.health.v1.Health in cart, checkout, currency, payment, product-catalog, ad, recommendation; /status of image-provider and telemetry-docs) and the Locust web interface are not listed as routes | framework_route |
| telemetry leaves every service through its OpenTelemetry SDK or agent, configured only by OTEL_* variables in the Compose files: no line of the project's code names the collector, except the browser tracer, the app tracer and flagd-ui's runtime.exs | configured_by_environment |
| flagd is read through each language's OpenFeature flagd provider, which takes FLAGD_HOST and FLAGD_PORT from the environment by itself; only email, agent and load-generator read those variables in their own code | configured_by_environment |
| the Kafka topic is created by the broker on first use (KAFKA_AUTO_CREATE_TOPICS_ENABLE=true in src/kafka/Dockerfile:22); checkout publishes only when KAFKA_ADDR is set, which only compose.full.yaml does | store_not_declared |
| the three Gradle builds (src/ad, src/recommendation, src/fraud-detection) each have the project path ':' and a rootProject.name in their own settings file; no settings file joins them, so they are named here by their root | module_without_name |
| frontend-proxy, image-provider, kafka, opensearch, opamp-server, flagd, otel-collector, jaeger, grafana, prometheus, astronomy-db and valkey-cart are Compose services without a manifest: they are externals here, with the files that configure them | service_without_unit |
| the frontend's server entry is server.js of the Next.js standalone build and Instrumentation.js is copied beside it by the Dockerfile: neither exists at those paths in a checkout | generated_entry |
| the email body is the template src/email/views/confirmation.erb, delivered by Pony with via: :test: no SMTP server and no external call | no_external_call |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | No part of the system asks for a login: the shop identifies a visitor by a random id, the Flagd UI, the chatbot, the load generator's interface and the telemetry documentation are open, and Grafana signs everyone in as an anonymous administrator. | No login route or screen in the project; src/grafana/grafana.ini enables auth.anonymous with org_role Admin and disables the login form (lines 409, 439, 445). | no_login |
|  | The tracked .env sets 145 variables, .env.override none, and src/react-native-app/.env one: their names were read, their values were not. So the ports, the addresses between services, the image tags and the model's URL are not in this reference; the ports given come from the ARG defaults of the Dockerfiles and from the code. On every set_in of an env file, how is written literal as a placeholder: whether a value is a literal or a reference to another variable was not read. | Tracked files of values that are not templates. | environment_file |
|  | KAFKA_PORT, POSTGRES_DOCKERFILE and AGENT_ADDR are names of .env that no tracked file reads: they are not in environment. | A search of every tracked file outside the documentation finds no reader. | not_established |
|  | The literal OTEL_*, KAFKA_*, GF_*, GOMEMLIMIT and similar variables that the Compose files and the Dockerfiles set for third-party software (the OpenTelemetry SDKs and agents, the Kafka and OpenSearch images, Grafana, the Go runtime) are not listed in environment. | No code of the project reads them and no person has to set them. | not_established |
| flagd_ui | SECRET_KEY_BASE of the Flagd UI is written as a literal in compose.yaml:748, and secret_key_base literals are written in src/flagd-ui/config/dev.exs:20 and src/flagd-ui/config/test.exs:11. | The Compose file and the dev/test Phoenix configs set the values directly instead of taking them from environment variables. | secret_in_source |
|  | The passwords of the database users astronomy_user and monitoring_user are written in src/postgresql/init.sql:8 and src/postgresql/init.sql:14, beside the variables POSTGRES_ASTRONOMY_PASSWORD and POSTGRES_MONITORING_PASSWORD that carry the same credentials to the clients. | The init script creates the users with literal passwords. | secret_in_source |
| src/agent | Live answers of the agent need an OpenAI-compatible endpoint and its key (LLM_BASE_URL, API_KEY). With USE_VCR true the recorded cassettes answer and no account is needed; which mode .env selects was not read. | src/agent/src/agents/llm.py:25 chooses between the cassettes and the live API. | external_account_required |
|  | Parts of the builds come from outside the checkout: the OpAMP server is built from github.com/open-telemetry/opamp-go at OPAMP_GO_REF (src/opamp-server/Dockerfile:12), opentelemetry-cpp is cloned and built into the currency image (src/currency/Dockerfile:28), the Java agent is downloaded into the ad, fraud-detection and Kafka images, and CI builds each image with the action docker/build-push-action, which has no command words (.github/workflows/component-build-images.yml:293). | Their sources or their commands are not files of the repository. | outside_repository |
|  | The observability stack and the proxy start only inside the Compose network: the collector's configuration, Grafana's data sources and Jaeger's configuration name Compose host names in their files (valkey-cart:6379, jaeger:4317, prometheus:9090, opensearch:9200, opamp-server:4320), and the services' own addresses come from .env, whose host names are those of the Compose services. | src/otel-collector/otelcol-config.yml:50, src/otel-collector/otelcol-config-observability.yml:21, src/grafana/provisioning/datasources/default.yaml:11. | no_start_outside_containers |
| frontend | next dev: no file names the port of the development server; cypress.config.ts expects the page at localhost and FRONTEND_PORT, 8080 by default. | The dev script passes no port and next.config.js sets none. | port_not_declared |
| src/load-generator | The port of Locust's web interface is LOCUST_WEB_PORT, whose value is only in .env. | Neither the Dockerfile nor the code names a number. | port_not_declared |
| react-native-app | expo start and the run scripts: no file names the port of the Metro server. | The scripts pass no port. | port_not_declared |
|  | The ports of flagd, the collector, Jaeger, Grafana, PostgreSQL, Valkey, Firepit and the OpAMP interface are variables whose values are only in .env; only the proxy's 8080 and Prometheus's port are published on fixed host ports. | The Compose files write them as ${X_PORT}. | port_not_declared |
| Accounting | No tests. | No test file or test project under src/accounting. | no_tests |
| src/ad | No tests. | src/ad has no src/test folder. | no_tests |
| src/agent | No tests of its own; the agentic telemetry tests of test/telemetry exercise it from outside. | No test file under src/agent. | no_tests |
| src/chatbot | No tests. | No test file under src/chatbot. | no_tests |
| currency | No tests. | No test file under src/currency. | no_tests |
| demo-proto | No tests. | A target of generated code. | no_tests |
| src/email | No tests. | No test file under src/email. | no_tests |
| src/fraud-detection | No tests, although build.gradle.kts configures the test task and a test dependency. | src/fraud-detection has no src/test folder. | no_tests |
| src/load-generator | No tests. | No test file under src/load-generator. | no_tests |
| src/mcp | No tests. | No test file under src/mcp. | no_tests |
| payment | No tests. | No test file and no test script in src/payment/package.json. | no_tests |
| openteletry-demo/quote | No tests. | No test file under src/quote. | no_tests |
| react-native-app | No tests. | No test file and no test script in src/react-native-app/package.json. | no_tests |
| src/react-native-app | No tests. | The Gemfile only brings CocoaPods. | no_tests |
| src/shared | No tests. | One file of tools. | no_tests |
| src/telemetry-docs | No tests; CI checks the schema it documents with weaver registry check. | No test file under src/telemetry-docs. | no_tests |
| opentelemetry-demo | No tests of the root package. | Its package.json has only markdownlint-cli. | no_tests |
| github.com/open-telemetry/opentelemetry-specification/internal/tools | No tests. | A tools module. | no_tests |
| frontend | The frontend has only the four Cypress end-to-end specs. | No unit test file and no test script in src/frontend/package.json. | no_unit_tests |
| react-native-app | The mobile app has no interface tests. | No test file in src/react-native-app. | no_ui_tests |
| flagd_ui | The Flagd UI has no browser-driven tests: its LiveView tests run in the ExUnit process. | src/flagd-ui/test uses ConnCase, no browser. | no_ui_tests |
| src/chatbot | The chatbot has no interface tests. | No test file under src/chatbot. | no_ui_tests |
| src/telemetry-docs | The telemetry documentation site has no interface tests. | A generated static site. | no_ui_tests |
|  | Grafana has no interface tests in the project. | An image of others with provisioned dashboards. | no_ui_tests |
| opentelemetry-demo | The root package is not started: it only brings markdownlint; the whole system is started by the Makefile's compose targets. | A virtual root. | not_started |
| github.com/open-telemetry/opentelemetry-specification/internal/tools | A tools module: its binaries misspell and addlicense are run by the lint targets. | Not a part of the running system. | not_started |
| cart.tests | A test project. | It has no entry point. | not_started |
| demo-proto | A static library of generated code linked into currency. | A library. | not_started |
| src/react-native-app | The Gemfile only brings CocoaPods for the iOS build. | No program of its own. | not_started |
| src/shared | One file copied into agent and mcp at image build. | A library without a manifest. | not_started |
| test/telemetry | A test suite: it is run, not started. | Its image's entrypoint is pytest. | not_started |
| Accounting | No debug command. | None declared, and .NET has no attach-by-flag convention to propose. | no_debug |
| cart | No debug command. | None declared, and .NET has no attach-by-flag convention to propose. | no_debug |
| currency | No debug command. | None declared; the binary is built for release in the image. | no_debug |
| src/email | No debug command. | None declared, and no debugger gem is among the dependencies. | no_debug |
| flagd_ui | No debug command; the README mentions iex -S mix phx.server for an interactive shell. | None declared; an IEx shell is not an attachable debugger. | no_debug |
| src/load-generator | No debug command. | None declared; the entry is the locust program, not a Python file of the project. | no_debug |
| openteletry-demo/quote | No debug command. | None declared, and Xdebug is not among the installed extensions. | no_debug |
| react-native-app | No debug command. | None declared; Expo's own developer menu is not a command of the project. | no_debug |
| shipping | No debug command. | None declared; Rust has no attach-by-flag convention to propose. | no_debug |
| src/telemetry-docs | No debug command. | A static site served by nginx. | no_debug |
| opentelemetry-demo | Makefile targets that are none of the five kinds: all, misspell, misspell-correction, markdownlint, install-yamllint, yamllint, checklicense, addlicense, checklinks, check, fix, chlog-new, chlog-validate, chlog-preview, chlog-update, install-tools, build-and-push, build-multiplatform-and-push, create-multiplatform-builder, remove-multiplatform-builder, clean-images, clean, check-clean-work-tree, stop, restart, redeploy. | Lint, format, changelog, release, stop and clean-up commands. | other_kind |
| github.com/open-telemetry/opentelemetry-specification/internal/tools | CI runs python3 ./internal/tools/sanitycheck.py and python3 ./internal/tools/check_collector_pipelines.py (.github/workflows/checks.yml:115, 117). | Repository checks. | other_kind |
| frontend | The script lint, next lint (src/frontend/package.json:9). | Lint. | other_kind |
| react-native-app | The script lint, expo lint (src/react-native-app/package.json:10), which android.Dockerfile:22 runs as npm run lint. | Lint. | other_kind |
| src/telemetry-docs | CI runs weaver registry check on telemetry-schema in the Weaver image (.github/workflows/checks.yml:165). | A schema check. | other_kind |
|  | The reusable workflows are called as $/.github/workflows/component-build-images.yml, react-native-build.yml and codeql-analysis.yml (for instance .github/workflows/release.yml:17): whether that path resolves as written was not established. | The checkout writes $/ where a local reusable workflow is normally ./. | not_established |
|  | Whether each service starts outside its container with the declared command was not established: payment needs demo.proto beside index.js, agent and mcp need tools.py copied from src/shared, accounting, cart, ad, recommendation, fraud-detection and currency need demo.proto copied in before the build, and the frontend's start needs the standalone output assembled by its Dockerfile. | The Dockerfiles do those copies; nothing was run. | not_established |
