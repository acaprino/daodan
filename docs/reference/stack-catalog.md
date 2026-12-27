# Stack Analyzer and UI catalog

[← Supported technologies](../technology-support.md) · [Interfaces](#interfaces) · [Frameworks](#frameworks) · [Libraries](#libraries) · [Tools](#tools) · [Services](#services) · [Without detection](#without-detection)

Stack Analyzer `1.27.6-daodan.32` has [rules](../../stack-analyzer/src/rules/) for **1,378** of the **2,727** entries in the [registry](../../daodan/data/service-registry.json). See [how this page is updated](service-registry.md#publishing-the-catalog).

## Interfaces

**55 technologies** declare one or more interface types. An active type means the [driver](../../daodan/core/dynamic/app.py) can launch a compatible project. See the [UI reader registry](../architecture/services/ui-agent/lettori.md#copertura-per-interfaccia) for tested controls and limitations by toolkit.

| Interface | Launch support | Count | Technologies with an explicit UI tag |
| --- | --- | ---: | --- |
| `web` | Active | 3 | Capacitor, Ionic, Remi |
| `webview` | Active | 4 | Electron, pywebview, Tauri, Wails |
| `desktop` | Active | 34 | appJar, Avalonia, CustomTkinter, Dear PyGui, Enaml, Flet, FreeSimpleGUI, Gooey, GTK, guidata, guiqwt, guizero, JavaFX, Kivy, KivyMD, magicgui, Pyface, Pygubu, PyQt, PyQt-Fluent-Widgets, PyQtGraph, PySide, PySimpleGUI, superqt, tkcalendar, Tkinter, TkinterDnD2, tksheet, Toga, TraitsUI, ttkbootstrap, ttkthemes, Uno Platform, wxPython |
| `tui` | Deferred | 4 | Ink, Ratatui, Textual, tui-rs |
| `android` | Deferred | 10 | .NET MAUI, Android, Capacitor, Cordova, Expo, Flutter, Ionic, Jetpack Compose, KivyMD, React Native |
| `ios` | Deferred | 1 | KivyMD |
| `windows` | Deferred | 3 | Windows Forms, WinUI, WPF |

Most web frameworks need no explicit tag. A start command or a [detected UI target](../../daodan/ui/README.md) can also identify the interface. With a model configured, the detector reports project targets in `ui.json`. See [what runs and what remains untested](../technology-support.md#interfaces-and-devices).

## Reading the scores

For frameworks and libraries, [registry support](service-registry.md#fields-daodans-code-decides) maps to 0% without a detection rule, 50% for detection alone and 100% with a dedicated reader. Follow the reader link to see which routes, events or styles it handles. A [planner card](planner-cards.md) gives launch guidance and adds no points. Tools and services are listed by detection only.

## Frameworks

213 entries. A dash means no dedicated entry in that column.

| Technology | Registry ID | Coverage | Reader | UI tags | Planner |
| --- | --- | ---: | --- | --- | --- |
| .NET Aspire | `dotnet-aspire` | 50% | — | — | — |
| .NET MAUI | `dotnet-maui` | 50% | — | android | — |
| Actix Web | `actixweb` | 50% | — | — | — |
| AdonisJS | `adonisjs` | 50% | — | — | — |
| aiohttp | `aiohttp` | 50% | — | — | — |
| Alpine.js | `alpinejs` | 50% | — | — | — |
| Android | `android` | 50% | — | android | [Card](../../daodan/core/preparation/jvm.py) |
| Angular | `angular` | 100% | [angular.py](../../daodan/core/entry_points/angular.py) | — | [Card](../../daodan/core/preparation/node.py) |
| AngularJS | `angularjs` | 50% | — | — | — |
| Api Platform | `apiplatform` | 50% | — | — | — |
| Apollo Server | `apollo-server` | 50% | — | — | — |
| appJar | `appjar` | 50% | — | desktop | — |
| ASP.NET Core | `aspnetcore` | 50% | — | — | [Card](../../daodan/core/preparation/dotnet.py) |
| Assemble | `assemble` | 50% | — | — | — |
| Astro | `astro` | 100% | [astro.py](../../daodan/core/entry_points/astro.py) | — | [Card](../../daodan/core/preparation/node.py) |
| Avalonia | `avalonia` | 50% | — | desktop | — |
| Axum | `axum` | 50% | — | — | — |
| Bevy | `bevy` | 50% | — | — | — |
| Blazor | `blazor` | 50% | — | — | — |
| Blitzjs | `blitzjs` | 50% | — | — | — |
| Bottle | `bottle` | 50% | — | — | — |
| Capacitor | `capacitorjs` | 50% | — | web, android | — |
| Celery | `celery` | 50% | — | — | [Card](../../daodan/core/preparation/python.py) |
| Chi | `chi` | 50% | — | — | — |
| Compose for Wear OS | `compose-for-wear-os` | 50% | — | — | — |
| Compose Multiplatform | `compose-multiplatform` | 50% | — | — | — |
| Connect | `connectrpc` | 50% | — | — | — |
| Connect (Node.js) | `connect-node` | 50% | — | — | — |
| Cordova | `apacheCordova` | 50% | — | android | — |
| CustomTkinter | `customtkinter` | 50% | — | desktop | — |
| Dash | `dash` | 50% | — | — | — |
| Dear PyGui | `dearpygui` | 50% | — | desktop | — |
| Dioxus | `dioxus` | 50% | — | — | — |
| Django | `django` | 50% | — | — | [Card](../../daodan/core/preparation/python.py) |
| Django Channels | `django-channels` | 50% | — | — | — |
| Django REST framework | `django-rest-framework` | 50% | — | — | — |
| Docsify | `docsify` | 50% | — | — | — |
| Docus | `docus` | 50% | — | — | — |
| Docusaurus | `docusaurus` | 50% | — | — | — |
| Duende IdentityServer | `duende-identityserver` | 50% | — | — | — |
| Echo | `echo` | 50% | — | — | — |
| egui | `egui` | 50% | — | — | — |
| Electron | `electron` | 50% | — | webview | [Card](../../daodan/core/preparation/node.py) |
| Element UI | `element-ui` | 50% | — | — | — |
| Eleventy | `eleventy` | 50% | — | — | — |
| ElysiaJS | `elysiajs` | 50% | — | — | — |
| Ember | `emberjs` | 50% | — | — | — |
| Enaml | `enaml` | 50% | — | desktop | — |
| Expo | `expojs` | 50% | — | android | — |
| Express | `express` | 50% | — | — | — |
| ExUnit | `exunit` | 50% | — | — | — |
| FastAPI | `fastapi` | 50% | — | — | [Card](../../daodan/core/preparation/python.py) |
| FastEndpoints | `fastendpoints` | 50% | — | — | — |
| Fastify | `fastify` | 50% | — | — | — |
| FastMCP | `fastmcp` | 50% | — | — | — |
| Fiber | `fiber` | 50% | — | — | — |
| Flask | `flask` | 50% | — | — | [Card](../../daodan/core/preparation/python.py) |
| Flet | `flet` | 50% | — | desktop | — |
| Flutter | `flutter` | 50% | — | android | — |
| flutter&#95;test | `flutter-test` | 50% | — | — | — |
| FreeSimpleGUI | `freesimplegui` | 50% | — | desktop | — |
| FumaDocs | `fumadocs` | 50% | — | — | — |
| Gatsby | `gatsby` | 50% | — | — | — |
| Gin | `gin` | 50% | — | — | — |
| go-restful | `go-restful` | 50% | — | — | — |
| Goji | `goji` | 50% | — | — | — |
| Gooey | `gooey` | 50% | — | desktop | — |
| Gradio | `gradio` | 50% | — | — | [Card](../../daodan/core/preparation/python.py) |
| Gridsome | `gridsome` | 50% | — | — | — |
| GTK | `gtk` | 50% | — | desktop | — |
| guidata | `guidata` | 50% | — | desktop | — |
| guiqwt | `guiqwt` | 50% | — | desktop | — |
| guizero | `guizero` | 50% | — | desktop | — |
| HexoJS | `hexojs` | 50% | — | — | — |
| Hono | `honojs` | 50% | — | — | — |
| Hugo | `hugo` | 50% | — | — | — |
| Inferno | `infernojs` | 50% | — | — | — |
| Ink | `ink` | 50% | — | tui | — |
| Ionic | `ionic` | 50% | — | web, android | — |
| Iris | `iris` | 50% | — | — | — |
| JavaFX | `javafx` | 50% | — | desktop | — |
| Jekyll | `jekyll` | 50% | — | — | — |
| Jersey | `jersey` | 50% | — | — | — |
| Jetpack Compose | `jetpack-compose` | 50% | — | android | — |
| Kivy | `kivy` | 50% | — | desktop | — |
| KivyMD | `kivymd` | 50% | — | desktop, android, ios | — |
| Knockout | `knockout` | 50% | — | — | — |
| Koa | `koa` | 50% | — | — | — |
| Kotlin Multiplatform | `kotlin-multiplatform` | 50% | — | — | — |
| Ktor | `ktor` | 50% | — | — | — |
| LangChain4j | `langchain4j` | 50% | — | — | — |
| Laravel | `laravel` | 50% | — | — | — |
| Lit | `litjs` | 50% | — | — | — |
| Livewire | `livewire` | 50% | — | — | — |
| magicgui | `magicgui` | 50% | — | desktop | — |
| MapKit | `mapkit` | 50% | — | — | — |
| Martini | `martini` | 50% | — | — | — |
| Materialize | `materialize-css` | 50% | — | — | — |
| Meteor | `meteorjs` | 50% | — | — | — |
| Metro | `metro-kotlin` | 50% | — | — | — |
| Micronaut | `micronaut` | 50% | — | — | — |
| Middleman | `middleman` | 50% | — | — | — |
| Mithril | `mithriljs` | 50% | — | — | — |
| MkDocs | `mkdocs` | 50% | — | — | — |
| MudBlazor | `mudblazor` | 50% | — | — | — |
| MyBatis | `mybatis` | 50% | — | — | — |
| NestJS | `nestjs` | 50% | — | — | [Card](../../daodan/core/preparation/node.py) |
| Netty | `netty` | 50% | — | — | — |
| Next.js | `nextjs` | 100% | [nextjs.py](../../daodan/core/entry_points/nextjs.py) | — | [Card](../../daodan/core/preparation/node.py) |
| NiceGUI | `nicegui` | 50% | — | — | — |
| Nuxt.js | `nuxtjs` | 100% | [nuxt.py](../../daodan/core/entry_points/nuxt.py) | — | [Card](../../daodan/core/preparation/node.py) |
| Panel | `panel` | 50% | — | — | — |
| Phaser | `phaserjs` | 50% | — | — | — |
| Phoenix | `phoenix` | 50% | — | — | — |
| Phoenix LiveView | `phoenix-liveview` | 50% | — | — | — |
| Pico CSS | `pico-css` | 50% | — | — | — |
| Preact | `preactjs` | 50% | — | — | — |
| proptest | `proptest` | 50% | — | — | — |
| Pyface | `pyface` | 50% | — | desktop | — |
| Pygubu | `pygubu` | 50% | — | desktop | — |
| PyQt | `pyqt` | 50% | — | desktop | [Card](../../daodan/core/preparation/display.py) |
| PyQt-Fluent-Widgets | `qfluentwidgets` | 50% | — | desktop | — |
| PyQtGraph | `pyqtgraph` | 50% | — | desktop | — |
| PySide | `pyside` | 50% | — | desktop | [Card](../../daodan/core/preparation/display.py) |
| PySimpleGUI | `pysimplegui` | 50% | — | desktop | — |
| pywebview | `pywebview` | 50% | — | webview | — |
| QtPy | `qtpy` | 50% | — | — | — |
| Quarkus | `quarkus` | 50% | — | — | [Card](../../daodan/core/preparation/jvm.py) |
| Quarkus REST | `quarkus-rest` | 50% | — | — | — |
| Quarkus WebSockets Next | `quarkus-websockets-next` | 50% | — | — | — |
| Qwik | `qwikjs` | 50% | — | — | — |
| React | `react` | 50% | — | — | — |
| React Native | `react-native` | 50% | — | android | — |
| RedwoodJs | `redwoodjs` | 50% | — | — | — |
| Refine | `refinedev` | 50% | — | — | — |
| Reflex | `reflex` | 50% | — | — | — |
| Remi | `remi` | 50% | — | web | — |
| Remix | `remixrun` | 100% | [react_router.py](../../daodan/core/entry_points/react_router.py) | — | — |
| reveal.js | `revealjs` | 50% | — | — | — |
| Rocket | `rocket` | 50% | — | — | — |
| Roq | `roq` | 50% | — | — | — |
| rstest | `rstest` | 50% | — | — | — |
| Ruby on Rails | `rails` | 50% | — | — | — |
| Scrapy | `scrapy` | 50% | — | — | — |
| Shelf | `shelf` | 50% | — | — | — |
| Shiny | `shiny` | 50% | — | — | — |
| Shopify Hydrogen | `shopify.hydrogen` | 50% | — | — | — |
| Silex | `silex` | 50% | — | — | — |
| Sinatra | `sinatra` | 50% | — | — | — |
| Slate | `slatedocs` | 50% | — | — | — |
| Slim | `slim` | 50% | — | — | — |
| Solid js | `solidjs` | 50% | — | — | — |
| Sphinx | `sphinx` | 50% | — | — | — |
| Spring AI | `spring-ai` | 50% | — | — | — |
| Spring AMQP | `spring-amqp` | 50% | — | — | — |
| Spring Boot | `spring-boot` | 50% | — | — | [Card](../../daodan/core/preparation/jvm.py) |
| Spring Boot Admin | `spring-boot-admin` | 50% | — | — | — |
| Spring Cloud Config | `spring-cloud-config` | 50% | — | — | — |
| Spring Cloud Gateway | `spring-cloud-gateway` | 50% | — | — | — |
| Spring Cloud Netflix | `spring-cloud-netflix` | 50% | — | — | — |
| Spring Data Elasticsearch | `spring-data-elasticsearch` | 50% | — | — | — |
| Spring Data JPA | `spring-data-jpa` | 50% | — | — | — |
| Spring Data MongoDB | `spring-data-mongodb` | 50% | — | — | — |
| Spring Data Redis | `spring-data-redis` | 50% | — | — | — |
| Spring Framework | `spring-framework` | 50% | — | — | — |
| Spring MVC | `spring-mvc` | 50% | — | — | — |
| Spring Security | `spring-security` | 50% | — | — | — |
| Spring WebFlux | `spring-webflux` | 50% | — | — | — |
| Starlette | `starlette` | 50% | — | — | — |
| Stencil | `stenciljs` | 50% | — | — | — |
| Stimulus | `stimulus` | 50% | — | — | — |
| Strawberry GraphQL | `strawberry-graphql` | 50% | — | — | — |
| Streamlit | `streamlit` | 50% | — | — | [Card](../../daodan/core/preparation/python.py) |
| superqt | `superqt` | 50% | — | desktop | — |
| Svelte | `sveltejs` | 100% | [css_svelte.py](../../daodan/core/indexers/css_svelte.py) | — | — |
| SvelteKit | `sveltekit` | 100% | [sveltekit.py](../../daodan/core/entry_points/sveltekit.py) | — | [Card](../../daodan/core/preparation/node.py) |
| SwiftUI | `swiftui` | 50% | — | — | — |
| Symfony | `symfony` | 50% | — | — | — |
| Tanstack Start | `tanstackstart` | 50% | — | — | — |
| Tauri | `tauri` | 50% | — | webview | [Card](../../daodan/core/preparation/rust.py) |
| test | `dart-test` | 50% | — | — | — |
| Textual | `textual` | 50% | — | tui | — |
| tkcalendar | `tkcalendar` | 50% | — | desktop | — |
| Tkinter | `tkinter` | 50% | — | desktop | [Card](../../daodan/core/preparation/display.py) |
| TkinterDnD2 | `tkinterdnd2` | 50% | — | desktop | — |
| tksheet | `tksheet` | 50% | — | desktop | — |
| Toga | `toga` | 50% | — | desktop | — |
| Tornado | `tornado` | 50% | — | — | — |
| TraitsUI | `traitsui` | 50% | — | desktop | — |
| ttkbootstrap | `ttkbootstrap` | 50% | — | desktop | — |
| ttkthemes | `ttkthemes` | 50% | — | desktop | — |
| tui-rs | `tui-rs` | 50% | — | tui | — |
| Twisted | `twisted` | 50% | — | — | — |
| UIKit | `uikit` | 50% | — | — | — |
| UmiJS | `umijs` | 50% | — | — | — |
| Uno Platform | `uno-platform` | 50% | — | desktop | — |
| UWP | `uwp` | 50% | — | — | — |
| VitePress | `vitepress` | 50% | — | — | — |
| Vue.js | `vue` | 100% | [css_vue.py](../../daodan/core/indexers/css_vue.py) | — | — |
| VuePress | `vuepress` | 50% | — | — | — |
| Vuetify | `vuetify` | 50% | — | — | — |
| Wagtail | `wagtail` | 50% | — | — | — |
| Wails | `wails` | 50% | — | webview | — |
| Warp | `warp` | 50% | — | — | — |
| Wasp | `wasp` | 50% | — | — | — |
| Windows Forms | `winforms` | 50% | — | windows | — |
| WinUI | `winui` | 50% | — | windows | — |
| WPF | `wpf` | 50% | — | windows | — |
| wxPython | `wxpython` | 50% | — | desktop | — |
| Yew | `yew` | 50% | — | — | — |
| Yii2 | `yii2` | 50% | — | — | — |
| Zend Framework | `zend-framework` | 50% | — | — | — |
| Zensical | `zensical` | 50% | — | — | — |

## Libraries

226 entries. A dash means no dedicated entry in that column.

| Technology | Registry ID | Coverage | Reader | UI tags | Planner |
| --- | --- | ---: | --- | --- | --- |
| &#95;hyperscript | `hyperscript` | 50% | — | — | — |
| Ant Design | `antd` | 50% | — | — | — |
| Ant Design Icons | `antdicons` | 50% | — | — | — |
| Apache Avro | `avro` | 50% | — | — | — |
| Apache Beam | `apache-beam` | 50% | — | — | — |
| Apache Thrift | `apache_thrift` | 50% | — | — | — |
| AriaKit UI | `ariakitui` | 50% | — | — | — |
| Ark UI | `arkui` | 50% | — | — | — |
| ArkType | `arktype` | 50% | — | — | — |
| Axios | `axios` | 50% | — | — | — |
| Base UI | `baseui` | 50% | — | — | — |
| Basecoat | `basecoat` | 50% | — | — | — |
| Bootstrap | `bootstrap` | 50% | — | — | — |
| Bootstrap Icons | `bootstrapicons` | 50% | — | — | — |
| Broadway | `broadway` | 50% | — | — | — |
| BullMQ | `bullmq` | 50% | — | — | — |
| Bulma | `bulma` | 50% | — | — | — |
| Casbin | `casbin` | 50% | — | — | — |
| Catalyst | `github-catalyst` | 50% | — | — | — |
| Cats | `cats` | 50% | — | — | — |
| Chakra UI | `chakraui` | 50% | — | — | — |
| Chart.js | `chartjs` | 50% | — | — | — |
| clap | `clap` | 50% | — | — | — |
| class-transformer | `class-transformer` | 50% | — | — | — |
| class-validator | `class-validator` | 50% | — | — | — |
| Click | `click` | 50% | — | — | — |
| Cobra | `cobra` | 50% | — | — | — |
| CodeMirror | `codemirror` | 50% | — | — | — |
| Coil | `coil` | 50% | — | — | — |
| Compass | `compass` | 50% | — | — | — |
| Crossterm | `crossterm` | 50% | — | — | — |
| D3.js | `d3js` | 50% | — | — | — |
| daisyUI | `daisyui` | 50% | — | — | — |
| dart&#95;mappable | `dart-mappable` | 50% | — | — | — |
| Dask | `dask` | 50% | — | — | — |
| Diesel | `dieselrs` | 50% | — | — | — |
| Doctrine ORM | `doctrinephp` | 50% | — | — | — |
| DOMPurify | `dompurify` | 50% | — | — | — |
| dotenv | `dotenv` | 50% | — | — | — |
| Drizzle ORM | `drizzleorm` | 50% | — | — | — |
| Ecto | `ecto` | 50% | — | — | — |
| EffectJS | `effectjs` | 50% | — | — | — |
| Element Plus | `element-plus` | 50% | — | — | — |
| ELK.js | `elkjs` | 50% | — | — | — |
| ent. | `goent` | 50% | — | — | — |
| Entity Framework Core | `entity-framework-core` | 50% | — | — | — |
| Expo Router | `expo-router` | 50% | — | — | — |
| Exposed | `exposed` | 50% | — | — | — |
| Feather Icons | `feathericons` | 50% | — | — | — |
| Fluent UI | `fluentui` | 50% | — | — | — |
| flutter&#95;rust&#95;bridge | `flutter-rust-bridge` | 50% | — | — | — |
| Font Awesome | `fontawesome` | 50% | — | — | — |
| GORM | `gorm` | 50% | — | — | — |
| graphql&#95;client | `graphql-client-rust` | 50% | — | — | — |
| gRPC | `grpc` | 50% | — | — | — |
| gRPC-Gateway | `grpc-gateway` | 50% | — | — | — |
| Handlebars | `handlebars` | 50% | — | — | — |
| Headless UI | `headlessui` | 50% | — | — | — |
| Hero UI | `heroui` | 50% | — | — | — |
| Heroicons | `heroicons` | 50% | — | — | — |
| Hibernate | `hibernate` | 50% | — | — | — |
| Hibernate Reactive | `hibernate-reactive` | 50% | — | — | — |
| Horologist | `horologist` | 50% | — | — | — |
| HTMX | `htmx` | 50% | — | — | — |
| HTTPX | `httpx` | 50% | — | — | — |
| HugeIcons | `hugeicons` | 50% | — | — | — |
| Hyper | `hyper-rust` | 50% | — | — | — |
| i18next | `i18next` | 50% | — | — | — |
| Imago | `imago` | 50% | — | — | — |
| Ionicons | `ionicons` | 50% | — | — | — |
| Jackson | `jackson` | 50% | — | — | — |
| Jinja | `jinja` | 50% | — | — | — |
| JMS Serializer | `jms-serializer` | 50% | — | — | — |
| Joi | `joijs` | 50% | — | — | — |
| jOOQ | `jooq` | 50% | — | — | — |
| jQuery | `jquery` | 50% | — | — | — |
| jQuery UI | `jquery-ui` | 50% | — | — | — |
| jsdom | `jsdom` | 50% | — | — | — |
| JSON Schema | `jsonschema` | 50% | — | — | — |
| Json.NET | `json-net` | 50% | — | — | — |
| Juniper | `juniper` | 50% | — | — | — |
| Keras | `keras` | 50% | — | — | — |
| keyring | `keyring` | 50% | — | — | — |
| Knex | `knex` | 50% | — | — | — |
| Koin | `koin` | 50% | — | — | — |
| kotlinx.html | `kotlinx-html` | 50% | — | — | — |
| kotlinx.serialization | `kotlinx-serialization` | 50% | — | — | — |
| Kysely | `kysely` | 50% | — | — | — |
| LangChain | `langchain` | 50% | — | — | — |
| Lexical Editor | `lexicaleditor` | 50% | — | — | — |
| LikeC4 | `likec4` | 50% | — | — | — |
| LlamaIndex | `llamaindex` | 50% | — | — | — |
| Lodash | `lodash` | 50% | — | — | — |
| Lombok | `lombok` | 50% | — | — | — |
| Lord Icon | `lordicon` | 50% | — | — | — |
| Lucide Icons | `lucideicons` | 50% | — | — | — |
| Mantine UI | `mantineui` | 50% | — | — | — |
| MapStruct | `mapstruct` | 50% | — | — | — |
| Marked | `marked` | 50% | — | — | — |
| marshmallow | `marshmallow` | 50% | — | — | — |
| Material Design Icons | `materialdesignicons` | 50% | — | — | — |
| Material UI | `materialui` | 50% | — | — | — |
| Matplotlib | `matplotlib` | 50% | — | — | — |
| MessagePack | `messagepack-dotnet` | 50% | — | — | — |
| MiniJinja | `minijinja` | 50% | — | — | — |
| Mlflow | `mlflow` | 50% | — | — | — |
| Mockall | `mockall` | 50% | — | — | — |
| Model Context Protocol SDK | `mcp` | 50% | — | — | — |
| Moment.js | `momentjs` | 50% | — | — | — |
| Monaco Editor | `monacoeditor` | 50% | — | — | — |
| Mongoose | `mongoose` | 50% | — | — | — |
| Mono.Cecil | `mono-cecil` | 50% | — | — | — |
| MUI Icons | `muiicons` | 50% | — | — | — |
| NetworkX | `networkx` | 50% | — | — | — |
| ng-bootstrap | `ng-bootstrap` | 50% | — | — | — |
| NumPy | `numpy` | 50% | — | — | — |
| Oban | `oban` | 50% | — | — | — |
| ONNX | `onnx` | 50% | — | — | — |
| OpenAPI | `openapi` | 50% | — | — | — |
| OpenCV | `opencv` | 50% | — | — | — |
| OpenTelemetry | `opentelemetry` | 50% | — | — | — |
| Panache | `panache` | 50% | — | — | — |
| pandas | `pandas` | 50% | — | — | — |
| Passport | `passport` | 50% | — | — | — |
| Pebble | `pebble` | 50% | — | — | — |
| Phosphor Icons | `phosphoreicons` | 50% | — | — | — |
| picocli | `picocli` | 50% | — | — | — |
| Pillow | `pillow` | 50% | — | — | — |
| Pinia | `pinia` | 50% | — | — | — |
| pino | `pino` | 50% | — | — | — |
| Plotly | `plotly` | 50% | — | — | — |
| Polars | `polars` | 50% | — | — | — |
| Prisma | `prisma` | 50% | — | — | — |
| Protocol Buffers | `protobuf` | 50% | — | — | — |
| Pydantic | `pydantic` | 50% | — | — | — |
| Pytorch | `pytorch` | 50% | — | — | — |
| PyYAML | `pyyaml` | 50% | — | — | — |
| Qmgo | `qmgo` | 50% | — | — | — |
| Qute | `qute` | 50% | — | — | — |
| Radix Icons | `radixicons` | 50% | — | — | — |
| Radix UI | `radixui` | 50% | — | — | — |
| Ratatui | `ratatui` | 50% | — | tui | — |
| Ray | `ray` | 50% | — | — | — |
| React Bootstrap | `react-bootstrap` | 50% | — | — | — |
| React DOM | `react-dom` | 50% | — | — | — |
| React Email | `reactemail` | 50% | — | — | — |
| React Flow | `react-flow` | 50% | — | — | — |
| React Hook Form | `react-hook-form` | 50% | — | — | — |
| React Icons | `reacticons` | 50% | — | — | — |
| React Native Elements | `react-native-elements` | 50% | — | — | — |
| React Navigation | `react-navigation` | 50% | — | — | — |
| React Router | `reactrouterdom` | 100% | [react_router.py](../../daodan/core/entry_points/react_router.py) | — | — |
| Reactstrap | `reactstrap` | 50% | — | — | — |
| Redux | `redux` | 50% | — | — | — |
| Refena | `refena` | 50% | — | — | — |
| Reka UI | `rekaui` | 50% | — | — | — |
| Remix Icons | `remixicons` | 50% | — | — | — |
| Remix Router | `remixrouter` | 50% | — | — | — |
| Remult | `remult` | 50% | — | — | — |
| Requests | `requests` | 50% | — | — | — |
| reqwest | `reqwest` | 50% | — | — | — |
| Resilience4j | `resilience4j` | 50% | — | — | — |
| Rich | `rich` | 50% | — | — | — |
| Routerino | `routerino` | 50% | — | — | — |
| RQ | `rq` | 50% | — | — | — |
| rustls | `rustls` | 50% | — | — | — |
| Sandpack | `sandpackeditor` | 50% | — | — | — |
| Sass parser | `sass-parser` | 50% | — | — | — |
| scikit-learn | `scikitlearn` | 50% | — | — | — |
| SciPy | `scipy` | 50% | — | — | — |
| Seaborn | `seaborn` | 50% | — | — | — |
| SeaORM | `sea-orm` | 50% | — | — | — |
| Sequel | `sequelruby` | 50% | — | — | — |
| Sequelize | `sequelize` | 50% | — | — | — |
| Serde | `serde` | 50% | — | — | — |
| serde&#95;json | `serde-json` | 50% | — | — | — |
| Shadcn | `shadcn` | 50% | — | — | — |
| Sidekiq | `sidekiq` | 50% | — | — | — |
| Simple Icons | `simpleicons` | 50% | — | — | — |
| SmallRye Reactive Messaging | `smallrye-reactive-messaging` | 50% | — | — | — |
| Socket.io | `socketio` | 50% | — | — | — |
| Solid Queue | `solid-queue` | 50% | — | — | — |
| spaCy | `spacy` | 50% | — | — | — |
| SQLAlchemy | `sqlalchemy` | 50% | — | — | — |
| SQLGlot | `sqlglot` | 50% | — | — | — |
| SQLModel | `sqlmodel` | 50% | — | — | — |
| sqlx | `sqlx-go` | 50% | — | — | — |
| SQLx | `sqlx-rust` | 50% | — | — | — |
| styled-components | `styled-components` | 50% | — | — | — |
| Superstruct | `superstruct` | 50% | — | — | — |
| Tabler | `tabler` | 50% | — | — | — |
| Tabler Icons | `tablericons` | 50% | — | — | — |
| Tailwind | `tailwind` | 100% | [css_tailwind.py](../../daodan/core/indexers/css_tailwind.py) | — | — |
| TanStack Query | `tanstackquery` | 50% | — | — | — |
| TanStack Router | `tanstackrouter` | 50% | — | — | — |
| tempfile | `tempfile-rust` | 50% | — | — | — |
| Tensorflow | `tensorflow` | 50% | — | — | — |
| testify | `testify` | 50% | — | — | — |
| Testing Library | `testinglibrary` | 50% | — | — | — |
| Thymeleaf | `thymeleaf` | 50% | — | — | — |
| Tiptap | `tiptap` | 50% | — | — | — |
| Tokio | `tokio` | 50% | — | — | — |
| tracing | `tracing` | 50% | — | — | — |
| Tree-sitter | `tree-sitter` | 50% | — | — | — |
| Tree-sitter Language Pack | `tree-sitter-language-pack` | 50% | — | — | — |
| TRPC | `trpc` | 50% | — | — | — |
| ts-rest | `ts-rest` | 50% | — | — | — |
| Turbo | `hotwire-turbo` | 50% | — | — | — |
| Twig | `twigphp` | 50% | — | — | — |
| TypeBox | `typebox` | 50% | — | — | — |
| TypeORM | `typeorm` | 50% | — | — | — |
| Typer | `typer` | 50% | — | — | — |
| urfave/cli | `urfave-cli` | 50% | — | — | — |
| urql | `urql` | 50% | — | — | — |
| Valibot | `valibot` | 50% | — | — | — |
| Viper | `viper` | 50% | — | — | — |
| Vue Router | `vue-router` | 50% | — | — | — |
| WatermelonDB | `watermelondb` | 50% | — | — | — |
| webview2-com | `webview2-com` | 50% | — | — | — |
| Windows for Rust | `windows-rs` | 50% | — | — | — |
| wiremock | `wiremock-rs` | 50% | — | — | — |
| XGBoost | `xgboost` | 50% | — | — | — |
| XState | `xstate` | 50% | — | — | — |
| YARP | `yarp` | 50% | — | — | — |
| Zod | `zod` | 50% | — | — | — |
| Zustand | `zustand` | 50% | — | — | — |

## Tools

**212 entries.** Stack Analyzer can recognize these. See [build support](build-tools/README.md) for execution.

**0–9 / symbols** · .NET SDK

**A** · Ada, Alembic, Ansible, Apache Ant, Apache JMeter, ArchUnit, Artillery, asdf, ASP.NET, Astro compiler, AtlasGo, AVA, AWS CDK, AWS CloudFormation

**B** · Babel, Bash, Bazel, Biome JS, Bun, Bundler, Bytebase

**C** · C, C#, C++, Capistrano, Capybara, Cargo, cargo-nextest, Chai, Chef, Clojure, CMake, COBOL, CocoaPods, CoffeeScript, Commitizen, commitlint, Composer, Concurrently, containerd, Create React App, CSS, Cypress

**D** · Dapr, Dart, dbt, Deno, Detox, Dev Containers, Docker, Docker Compose

**E** · Elixir, Esbuild, Eslint

**F** · Faker, fastlane, Fern, FFmpeg, Flyway, Foreman (Procfile), FsCheck

**G** · Gatling, GLSL, GNU Autotools, GNU Make, goenv, Golang, GolangCI Lint, Gradle, Grafana K6, GraphiQL, Grunt, gulp, Gunicorn

**H** · Haskell, Hatch, Hatchling, Helm, Honcho, Husky

**I** · iOS

**J** · Java, JavaScript, Jest, JHipster, JSX, JUnit, JUnit Jupiter, Jupyter, just

**K** · Kotest, Kotlin, kotlin.test

**L** · Lego, Less, Lighthouse, lint-staged, Liquibase, Locust, Lua

**M** · Maestro, Material for MkDocs, MATLAB, Maven, Meson, mise, Mix, Mocha, Mockito, MockK, MockServer, MSBuild, MSTest, mypy

**N** · Nix, Node.js test runner, NodeJS, npm, npm-run-all, NUnit, nvm, NX

**O** · oapi-codegen, Objective-C, Overmind, OxLint

**P** · Pact, Parcel, PDM, Perl, PHP, PHP Pest, phpenv, PHPStan, PHPUnit, pip, pipenv, Playwright, pnpm, Podman, Poe the Poet, Poetry, PostCSS, pre-commit, Prettier, Protractor, Pulumi, pytest, pytest-cov, Python

**Q** · Quinoa

**R** · R, Renovate, Reqnroll, REST Assured, Robolectric, Rolldown, Rollup, Rspack, RSpec, Rubocop, Ruby, rubyenv, Ruff, Rust

**S** · Sass, sbt, Scala, ScalaTest, SCSS, setuptools, SharpFuzz, SonarLint, sqlc, SQLDelight, Storybook, Stylelint, Stylus, SWC, Swift, Swift Package Manager

**T** · Task, Taskipy, Terraform, Terragrunt, Testcontainers, TestNG, tox, ts-node, Turborepo, Typescript

**U** · Ultracite, UnoCSS, uv, Uvicorn

**V** · Vale, Visual Basic .NET, Vite, Vite+, Vitest, Vue, Vue SFC compiler

**W** · Webpack, Webpack Encore, Wireit, WireMock (`wiremock-java`)

**X** · Xcode, XO, xUnit

**Y** · Yarn

**Z** · Zig

## Services

**727 entries.** Stack Analyzer can recognize these. See [build support](build-tools/README.md) for execution.

**0–9 / symbols** · 1Password

**A** · Activeloop, Adminer, Adobe, Adobe Analytics, Adobe Commerce Cloud, Adobe Experience Manager, Adyen, AfterShip, Agora, Airbrake, Airbyte, Aircall, Airtable, Akahu, Akamai, Alby, Alchemy, Algolia, Algorand, Alibaba Cloud, Alipay, Aliyun OSS, Amplitude Analytics, Anthropic, Apache Airflow, Apache Cassandra, Apache CouchDB, Apache Flink, Apache Hadoop, Apache Hive, Apache Iceberg, Apache Kafka, Apache Pulsar, Apache Solr, Apache Spark, Apache Storm, Apicurio Registry, Apideck, Apify, App Store, Apple, AppSignal, AppVeyor, Appwrite, ArcGIS, Asana, Atlassian, Atlassian Bitbucket, Atlassian OpsGenie, Atlassian Trello, Atuin Hub, Atuin Sync, Auth0, Authelia, AWS, AWS ActiveMQ, AWS Amplify Hosting, AWS Api Gateway, AWS Athena, AWS Bedrock, AWS Block Storage, AWS CloudFront, AWS Cloudsearch, AWS Cloudwatch, AWS Code Build, AWS Code Pipeline, AWS Cognito, AWS Comprehend, AWS Compute, AWS Container, AWS Container Registry, AWS Document DB, AWS DynamoDB, AWS ElastiCache, AWS Fargate, AWS File System, AWS Glacier, AWS Glue, AWS Kafka, AWS Kinesis, AWS Kms, AWS Kubernetes, AWS Lambda, AWS Lightsail, AWS MemoryDB, AWS Neptune, AWS Notification Service, AWS Opensearch, AWS Polly, AWS RDS, AWS Redshift, AWS Rekognition, AWS S3, AWS SageMaker, AWS Secrets Manager, AWS Simple Email Service, AWS SQS, AWS Step Functions, AWS Timestream, AWS Transcribe, AWS Translate, Azure, Azure AI Document Intelligence, Azure App Service, Azure Application Insights, Azure Blob Storage, Azure Container Apps, Azure Cosmos DB, Azure Functions, Azure Key Vault, Azure Kubernetes, Azure MariaDB, Azure MySQL, Azure Openai, Azure Postgres, Azure Redis, Azure SQL, Azure Static Web Apps, Azure Storage, AzureCI

**B** · Backblaze, Backendless, Base44, Beehiiv, Better Auth, Better Stack, BigCommerce, Binance, Bing Maps, Bitbucket Pipelines, Bitly, Bitwarden, Blackfire, Bluesky, Boto3, Box, Braintree, Braintrust, Brevo, Browser Use, Browserbase, Browserless, Browserstack, Bugsnag, Buildkite, bunq

**C** · Caddy, Cal.com, Calendly, Campaign Monitor, Camunda, Chargebee, ChartMogul, Checkov, ChromaDB, Chromatic, CircleCI, CirrusCI, Civo, Clerk, ClickHouse, ClickSend, ClickUp, Cloud AI Platform, Cloud Artifact Registry, Cloud BigQuery, Cloud BigTable, Cloud Build, Cloud Container Registry, Cloud Dataflow, Cloud Dataproc, Cloud Datastore, Cloud Dialogflow, Cloud Functions, Cloud Functions for Firebase, Cloud KMS, Cloud Language, Cloud Logging, Cloud Memorystore, Cloud Run, Cloud Secret Manager, Cloud Spanner, Cloud Speech, Cloud SQL, Cloud Storage, Cloud Tasks, Cloud Vision, CloudBees, CloudBees Codeship, Cloudflare, Cloudflare Pages, Cloudflare R2, Cloudflare Turnstile, Cloudflare Workers, Cloudinary, Cockroach Labs, CockroachDB, Code Climate, Codecov, CodeSandbox, CodeSandboxCI, Cohere AI, Coinbase, Commercetools, Composio, Concourse CI, Conekta, Confluence, Consul, Contentful, Contentstack, Convex, CoreDNS, Couchbase, Coveralls, Coze, CrateDB, crates.io, Crawl4AI, Crowdin

**D** · D-Wave Systems, Databricks, Databuddy, Datadog, DataDome, Datafast, Dataiku, Datastax, Dato CMS, Deepgram, DeepL, Deepseek, Deepsource, Deno Deploy, Dependabot, Depot.dev, diagrams.net, DigitalOcean, Directus, Discord, Discord OAuth, Discourse, Docusign, Dodo Payments, Dokku, DroneCI, Dropbox, Drupal, DuckDB, DuckDuckGo Icons, Dynatrace

**E** · eID Easy, Elastic Cloud, Elasticsearch, Elevenlabs, Enable Banking, Envoy, Equinix, etcd, Event Store, Evernote, Expo.dev

**F** · Facebook, FastAPI Cloud, Fastly, Fathom, Figma, Firebase, Firebase Analytics, Firebase Cloud Messaging, Firebase Firestore, Firecrawl, Firepit, flagd, Fluentd, Flyio, Forgejo Actions, Formbricks, FoundationDB, Freshdesk, Friendly Captcha, Frontegg, Fusionauth

**G** · GCP, Gemini AI, Ghost, GIPHY, Gitbook, Gitea, Gitea Actions, GitGuardian, GitHub, Github Actions, GitHub CodeQL, GitHub OAuth, Github Pages, Gitlab, Gitlab CI, GitLab OAuth, Gmail, GoCardless Bank Account Data, Google, Google Ads, Google Analytics, Google App Engine, Google Calendar, Google Chat, Google Compute, Google DNS, Google Docs, Google Drive, Google Earth Engine, Google Fonts, Google Forms, Google Keep, Google Kubernetes, Google Maps, Google Meet, Google OAuth, Google Pay, Google reCAPTCHA, Google Sheets, Google Slides, Google Tasks, Google Translate, Gotenberg, Grafana, Grafana LGTM, Gravatar, Graylog, GreenMail, Groq

**H** · H2, Hanko, HAProxy, hCaptcha, Healthchecks.io, Help Scout, HERE Maps, Heroku, Hetzner, Honeybadger, Honeycomb, Hostinger, Hotjar, HSQLDB, HTTPD, Huawei Cloud OBS, HubSpot, Hugging Face, HyperDX, Hypertune

**I** · IBM Cloud, ifttt, Immich, Inbucket, Infisical, InfluxDB, Inngest, Instagram, Instana, Integration.app, Intercom, Internet Archive, Internet Computer, Intuit, Ionos, IOTA, IPinfo, Istio

**J** · Jaeger, Jellyfin, Jenkins, JFrog, JHipster Control Center, Jina Reader, Jira, Jira Software, Jitsi, Joomla!, jsDelivr

**K** · Kaggle, Keeper, Kentico, Keycloak, Kibana, Kinde, Klarna, Klaviyo, Koala Analytics, Kong, Koyeb, Kubernetes

**L** · Lago, LangChain Corporate, Laravel Nightwatch, Last.fm, LaunchDarkly, Lemon Squeezy, Let&#x27;s Encrypt, libSQL, LINE, Linear, Linkedin, ListenBrainz, LiteFS, LiveChat, LiveKit, LM Studio, LogRocket, LogSnag, Logstash, Logto, Looker, Loom, Loops, Lovable

**M** · Magento, Magic, MailChannels, Mailchimp, MailDev, Mailgun, Mailhog, Mailjet, Mailpit, Mailtrap, MajorLeagueCyber, Mandrill, Mapbox, MapTiler, MariaDB, Matomo, Matrix, Mattermost, Maven Central, MaxMind, Meilisearch, Memcached, Mercado Pago, Merge.dev, Mergify, Metabase, Microsoft, Microsoft Entra ID OAuth, Microsoft OAuth, Microsoft Outlook, Microsoft SQL Server, MicroStrategy, MilvusDB, MinIO, Mintlify, Miro, Mistral AI, Mixpanel, mock-oauth2-server, Modal, ModelScope, Monday, Mongo Express, MongoDB, MongoDB Atlas, MS SQL, MusicBrainz, Mysql

**N** · n8n, Nango, Nats, Neo4j, NeonDB, NetBox Census, NetBox Copilot, Netlify, New Relic, Nextcloud, Nginx, Nhost, Nomad, Notion, Novy, NuGet, NX Cloud

**O** · Oceanbase, Okta, Okta OAuth, Ollama, OMDb, OneDrive, OnlineOrNot, Open Food Facts, Openai, OpenCage, OpenLDAP, OpenRouter, OpenSea, OpenSearch, OpenStack Swift, OpenTelemetry Collector, OpenTelemetry eBPF Profiler, OpenZeppelin, Opsgenie, Optimizely, Oracle Cloud, Oracle Database, Orb, Ory, OVH, OVH Database, OVH Dedicated Server, OVH Kubernetes, OVH Storage, OVH VPS

**P** · Paddle, Pagerduty, PagerTree, Papercut SMTP, Papertrail, Paragon, Patreon, Payload, Paypal, Paystack, Percona, Percy, Perplexity, Perplexity AI, Pexels, Pinecone, Pingdom, Pirsch Analytics, PlaceKit, Plain, PlanetScale, Platform.sh, Plausible, Pluggy, PocketBase, Poe, Polar, Polkadot, Postgres, Postgrest, PostHog, Postman, Postmark, PowerSync, Prestashop, Prisma Cloud, Prismic, Prometheus, PropelAuth, PubSub, Puppeteer, Pushbullet, Pusher, Pushover, PyPI

**Q** · Qase, Qdrant, Qlik, Qovery, Qovery Cluster, Qovery Database, QuestDB

**R** · RabbitMQ, Railway, Rarible, Razorpay, Read The Docs, ReadMe, Reddit, Redis, RelativeCI, remove.bg, Render, Replicate, Replit, Replit Database, Resend, RethinkDB, RevenueCat, Roboflow, Rocket.Chat, Rollbar

**S** · Salesforce, Sanity, SAP, SAS, Sauce Labs, Scaleway, Scaleway Container, Scaleway Database, Scaleway DocumentDB, Scaleway Elastic Metal, Scaleway Function, Scaleway Kubernetes, Scaleway M&amp;Q, Scaleway Redis, Scaleway Secret Manager, Scaleway Storage, Schedules Direct, Scout APM, Segment, Selenium, Sendgrid, Sentry, ServiceNow, Shopify, Shortcut, Sign in with Apple, Signoz, Simple Analytics, SimpleFIN Bridge, SimpleSAMLphp, Sitecore, Sitecore XM cloud, Slack, SmartThings, Snowflake, Snyk, Solana, SonarCloud, SonarQube, Sonatype, SourceHut Builds, SparkPost, Split, Splunk, Spotify, SQLite, Sqreen, Square, Squarespace, Storyblok, Strapi, Stripe, StyleCI, Stytch, Supabase, Supabase Auth, Supabase Functions, Supabase Postgres, Supabase Realtime, Supabase Storage, SuperTokens, SurrealDB, Swiftype

**T** · Tailscale, TDengine, TeamCity, Teamspeak, Telegraf, Telegram, Tencent Cloud, Tencent COS, Teradata, The Space Devs API, thirdweb, Ticketmaster, TiDB, Tigris, Tika, TimescaleDB, Tinybird, TMDb, Todoist, Traefik, TravisCI, Tray.ai, Trino, Truffle Security, Turso, Twenty CRM, Twilio, Twitch, Twitch OAuth, Typesense

**U** · Unsplash, Upstash, Upstash Kafka, Upstash QStash, Upstash Redis, Uptime Kuma, Use Autumn

**V** · Valkey, Vault, Vercel, Vercel AI, Vercel Analytics, Vercel Blob, Vercel Edge, Vercel Functions, Vercel KV, Vercel Postgres, Veriff, Vertex AI, VictoriaMetrics, Vimeo, VirusTotal, Vonage

**W** · WakaTime, Weaviate, Webex, Webflow, Weights &amp; Biases, what3words, WhatsApp, Where the ISS At API, Wikipedia, Wiz, Wolfram Alpha, WooCommerce, Wordpress, WorkOS

**X** · X, X AI, Xendit

**Y** · Yandex Cloud, Yousign, Youtube

**Z** · Zapier, Zendesk, Zipkin, Zookeeper, Zoom, Zuora

## Without detection

**1,349 entries.** These entries lack a detector, including names kept for older maps. See [open work](../technology-support.md#open-work) for proposed integrations.

**0–9 / symbols** · .NET, 3Scale

**A** · Accordion, Aeraki Mesh, Afi.ai, Agent Development Kit, Agent Evaluation, Agent Substrate, agent-sandbox, Agent2agent, Agentgateway, agentregistry, Agno, Agola, Agones, AIBrix, Airlock, Airship, Akamas, Akana, Akka, Akri, AKS Engine for Azure Stack, Akuity, Alauda Container Platform (ACP), Alcide, Algorithmia, Alibaba Cloud Application Real-Time Service, Alibaba Cloud Container Registry (ACR), Alibaba Cloud Container Service for Kubernetes, Alibaba Cloud File Storage, Alibaba Cloud File Storage CPFS, Alibaba Cloud Function Compute, Alibaba Cloud Log Service, Alibaba Cloud Serverless App Engine, Alibaba Cloud Serverless Workflow, Alluxio, Amazon CloudWatch, Amazon Elastic Block Store (EBS), Amazon Elastic Container Registry (ECR), Amazon Elastic Container Service (ECS), Amazon Elastic Container Service for Kubernetes (EKS), Amazon Elastic Kubernetes Service Anywhere (Amazon EKS Anywhere), Amazon Elastic Kubernetes Service Distro (Amazon EKS-D), Amazon Kinesis, Ambient, Anteon, Antrea, Apache AGE, Apache bRPC, Apache Camel K, Apache CarbonData, Apache Druid, Apache HBase, Apache Ignite, Apache Mesos, Apache NiFi, Apache OpenServerless, Apache OpenWhisk, Apache Pinot, Apache RocketMQ, Apache StreamPipes, Apache TVM, Apache Zeppelin, Apache Zookeeper, Apica, APIClarity, APIOAK, APISIX, Apolicy, Apollo, AppDynamics, Apple Maps, Application High Availability Service, Application Platform for LKE, Applications Manager, AppNeta, AppOptics, AppScale, Aqua, ArangoDB, Arcfra Kubernetes Engine, Architect, ARDC Nectar Research Cloud Magnum Service, Argo, argonaut, Argonix, ArkFlow, Arks, Armada, ARMO, Arrikto, Artifact Hub, Aruba Managed Kubernetes, Aserto, Aspecto, Astron Agent, ASUS Cloud Infra, Asyncify, Aternity, Athenz, Atlantis, Atomist, authentik, Authing, Autogen, AutoMQ, AVAP, Avi Networks, Aviatrix, Avisi AME, AWS App Mesh, AWS Cloud Map, AWS Server Application Model (SAM), Axolotl, Azure API Management, Azure Disk Storage, Azure Event Hubs, Azure Kubernetes Service (AKS), Azure Kubernetes Service (AKS) (Wasm), Azure Monitor, Azure Pipelines, Azure Registry, Azure Service Fabric

**B** · Backend.AI, Backstage, Baidu Cloud Container Engine, Baidu Cloud Function Compute, Bamboo, Bank-Vaults, Beam, Beats, BentoML, BetterDB Monitor, BFE, BigchainDB, Binaryen, Black Duck, Bloombase, Blue Matador, BMC Helix, BoCloud BeyondContainer, bootc, BOSH, Botkube, Bouncy Castle, Boundary, bpfman, Breqwatr BKS, Brigade, Bronto, Bub, Bucket, Bucketeer, Buildpacks, BunkerWeb, Bunnyshell

**C** · Cadence Workflow, CAEPE, CAIPE, CAMEL, CANN, Canonical Charmed Kubernetes, Canonical Kubernetes, Capsule, Capsule8, Carina, CARS TaiChu, Cartographer, Cartography, Carvel, Casdoor, Casper, Cassandra, cast.ai, Catalyst by Zoho, Catalyst Kubernetes Service, Catchpoint, Causely, CDEvents, CDK for Kubernetes (CDK8s), Cedar, Centreon, centron Managed Kubernetes, Ceph, Cerbos, cert-manager, CFEngine, Chaitin Tech, Chalice, Chaos Mesh, Chaos Toolkit, Chaosblade, chaoskube, ChaosMeta, Chaterm, Check Point, Checkmk, Chef Habitat, Chef Infra, Chef InSpec, Chelsio T6 Unified Wire 100GbE Adapters, China Mobile Cloud Cloud-native Application Security, China Mobile Cloud CNP, China Mobile KCS, China Mobile Panji PaaS Platform, Choreo, Chroma, Chronosphere, Cilium, Citrix ADC (formerly NetScaler ADC), Civo Kubernetes, Clair, Clever Cloud, Cloud 66 Skycap, Cloud Custodian, Cloud Foundry Application Runtime, Cloud Native Landscape, CloudARK KubePlus, CloudCasa by Catalogic Software, CloudEvents, Cloudflare Workers (Wasm), Cloudify, CloudLink-CMP, CloudMatos, CloudNativePG, CloudPilot AI, Cloudsmith, CloudTTY, CloudWeGo, Cloudwise Synthetic Monitoring, CloudZero, Clush EduPlace, Clusternet, Clusterpedia, CNI-Genie, Cocktail Cloud, Codefresh, Coder, CodeZero, CoHDI, Commvault, componentize-js, composefs, Concourse, Confidential Containers, Connect RPC, Conoa Proact Managed Container Platform, Container Network Interface (CNI), Container Storage Interface (CSI), container2wasm, containerd (Wasm), ContainerSSH, Contour, Control Plane Managed Kubernetes, ControlTheory, Copa, Cordum, Coredge Kubernetes Platform, CoreWeave Kubernetes Service (CKS), Coroot, Cortex, Cosmonic, Cosmonic (Wasm), CosmWasm, Couler, Cozystack, Crate.io, Crew AI, CRI-O, cri-o (Wasm), Crossplane, crun, Crunchy Postgres Operator, CubeFS, CubeSandbox, Cubex, Cumulus, Curiefense, Curve, Curvine, CyberArk Conjur, Cybozu Kubernetes Engine, Cyclops, CYSO Managed Kubernetes

**D** · Dalec, DaoCloud Enterprise, Dapr SDK, Dash0, Dashbird, Databend, DataBuff, DataCore Puls8, DataSet, DatenLord, Datera, Datica, Daytona, Deepchecks, DeepEval, DeepFlow, DeepSpeed, deepstream, Dell EMC, DeployHub, Depot, Desktop Kubernetes, DevCycle, Develocity, Devfile, DevSpace, DevStream, Devtron, Dex, Dfinity, DG-i Kubernetes Platform, Dgraph, Diamanti, Diamanti Kubernetes Engine, Dify, DigitalOcean Kubernetes, Direktiv, Distr, Distribution, Docker (Wasm), Docker Hub, Docker Swarm, Docling, DolphinScheduler, Doris, Dosec, Dragonfly, DragonflyDB, Drasi, DriveScale, Druid, Dubbo, DX O2 by Broadcom

**E** · e2b, EaseAgent, Easegress, EaseMesh, Easy-Ngo, EasyStack Kubernetes Service (EKS), Eclipse Che, EDB, Edge Delta, EJBCA Community, eKuiper, Elastic, Elastic APM, ElastiFlow, Elastisys Welkin® based on Cluster API, Elastisys Welkin® based on Kubespray, Elastx Private Kubernetes, elfconv, Embrace, Emissary-Ingress, EMQX, emscripten, Encore, Endee, EnRoute OneStep Ingress, Envoy (Wasm), Envoy Gateway, Envoy-ai-gateway, EOS, Epsagon, Epsilla, Eraser, Ericsson Cloud Container Distribution, eunomia-bpf, EventMesh, Exoscale Scalable Kubernetes Service, ExponTech, external-secrets, Extism

**F** · F5, FabEdge, Fabric, Fabric8 Kubernetes Client, Fairwinds Insights, Falco, Falcon, FalkorDB, Fastly Compute@Edge, FD.io, FEAST, FeatureHub, Fermyon Cloud, FerrisKey, Filecoin, Firecracker, Fission, Flagger, Flagsmith, Flannel, Flatcar Container Linux, Flink, Flipt, Flogo, Flomesh Service Mesh (FSM), Flowmill, flows.network, Fluid, Fluvio, Flux, Fonio, Foreman, Foresight, Fortio, FOSSA, FOSSID, Fugue

**G** · Gardener, Gcore Managed Kubernetes, GEAR, Gefyra, Genode, Giant Swarm Managed Kubernetes, Gigapipe, Gitness, Gitpod, Glasnostic, GlassFlow, Gloo, Gloo Mesh, Gluster, GO Feature Flag, go-zero, GoCD, gocrane, Godel-Scheduler, GoFr, Goldilocks, Golem Cloud (Wasm), Gonzo, Google Cloud Build, Google Cloud Dataflow, Google Cloud Run, Google Container Registry, Google Kubernetes Engine (GKE), Google Persistent Disk, Google Stackdriver, Goose, Gradle Build Tool, Grafana Loki, Grafana Mimir, Grafana Pyroscope, Grafana Tempo, Grafeas, Grain, Granulate, Graphite, GraphScope, Gravitee.io, Gremlin, GreptimeDB, greymatter.io, groundcover, Grype, Gthulhu, Guance Cloud, Guardicore Centra, Guardrails AI, Guidance, gVisor

**H** · Hadoop HDFS, HAMi, Hango, Harbor, Harbor (Wasm), harmonycloud, Harness.io, Hasura GraphQL Engine, Hatchet, Haystack, Hazelcast IMDG, Headlamp, Helios, Helmwave, HertzBeat, Hexa, Higress, Hikube, Hitachi, Hive Commons, HolmesGPT, homestar, Horovod, HPE Enterprise Kubernetes Platform (HKS), HPE Ezmeral Runtime Enterprise, HPE Storage, HUATUO, Huawei, Huawei Cloud Container Engine (CCE), Huawei FunctionStage, Hubble, Humio, HwameiStor, Hyperlight, Hyperopt, HyScale

**I** · IBM Cloud Code Engine, IBM Cloud Container Registry, IBM Cloud Functions, IBM Cloud Kubernetes Service, IBM Db2, IBM Storage, IBM Turbonomic, Icinga, Idem Project, iguazio, in-toto, Inclavare Containers, InferNex, INFINIDAT, Infinispan, Infinyon, InfluxData, InfoScale for Kubernetes, Infracost, Inlets, Inspektor Gadget, Inspur Storage, Instructor, Interlink, InterSystems IRIS Data Platform, IOMesh, Ionir, IONOS Cloud Managed Kubernetes, IronDB, Isovalent, iSSCloud, Istio (Wasm), iSulad, itopia

**J** · Javy, JenkinsX, JFrog Artifactory, JReleaser, JuiceFS, Juju

**K** · k0rdent, k0s, K3k, k3s, k6, k8gb, K8sGPT, K8up, kagent, KAI Scheduler, kaimon, Kairos, KAITO, kaniko, Kanister, Kapeta, Kapitan, Karmada, Karpenter, Kasten, Kata Containers, Katalyst, kbind, KCL, kcp, KEDA, Keep, Kepler, Keploy, Keptn, Kestra, Keylime, Kgateway, kiac, Kiali, KICS, Kilo, kind, kiosk, KitOps, Kloudfuse (member), Kmesh, Knative, Knix, ko, Konveyor, Koordinator, kOps, Kosko, KOTS, kpt, Kraken, KrakenD, Kratix, Krator, kratos, Krkn, Kruize, Krustlet, KServe, Kuadrant, Kuasar, Kuasar (Wasm), kubara, kube-bench, Kube-burner, kube-green, kube-hunter, Kube-OVN, Kube-router, kube-rs, Kube-scheduler, kube-vip, KubeAdmiral, Kubean, KubeArmor, Kubeasz, Kubeaver, KubeBlocks by ApeCloud, KubeBrain, KubeClipper, Kubecost, kubectl-mcp-server, KubeDB by AppsCode, KubeDiagrams, KubeDL, KubeEdge, KubeEdge (Wasm), KubeElasti, Kubefirst, KubeFleet, Kubeflow, Kubeflow Katib, Kubeflow Model Registry, Kubeflow MPI Operator, Kubeflow Notebooks, Kubeflow Pipelines, Kubeflow Spark Operator, Kubeflow Training Operator, kubefwd, KubeGateway, Kubeinvaders, Kubekey, KubeLinter, KubeMQ, KubeOps, KubeOrbit, KubeRay, Kuberhealthy, Kubermatic KubeOne, Kubermatic Kubernetes Platform, Kubernetes - The Easier Way, Kubero, Kubescape, KubeService Stack, KubeSkoop, KubeSlice, Kubesphere, Kubespray, KubeStellar, Kubetail, KubeVela, KubeVirt, KubeVPN, Kubewarden, Kubex, KubeZoo, Kublr, KUDO, Kueue, Kui, Kuma, Kunobi, Kured, kURL, KusionStack, Kusk Gateway, Kwasm, kwok, Kyma, Kyverno, Kyverno-JSON

**L** · Lagoon, LanceDB, Langfuse, LangGraph, Last9, Layotto, LeaderWorkerSet, Leaseweb Managed Kubernetes, Lenovo xCloud Container Platform, LibreDB Studio, Ligato, Lightbend, Lightrun, LightStep, Lima, LinDB, Linkerd, Linode Kubernetes Engine, LINSTOR, LinuxKit, Litmus, Llama 2, llama.cpp, LlamaFactory, LLM Guard, llm-d, llmaz, llmman, llvm, lm-evaluation-harness, LMQL, Loggie, Logging Operator (Kube Logging), Loggly, LogicMonitor, Logiq, Logz.io, Longhorn, LoxiLB, Lumigo, Lunar.dev, Lunatic, lxd

**M** · M3, MAAS, Mackerel, ManageIQ, marimo, marqo, Massdriver, Matano, MatrixHub, MCP Gateway Registry, Megatron-LM, Meilisearch Cloud, Mem0, Membrane, Memphis, Merbridge, Mermin, Mesh Infra, Meshery, Meshery (Wasm), Metal Stack Cloud Kubernetes, metal3-io, MetalLB, Metarget, Metatype, Mewz, Mezmo, Mia-Platform, Microcks, MicroK8s, Micrometer, Middleware, Midway Serverless, Milvus, minikube, Mirantis Kubernetes Engine, mirrord, Mist.io, MLRun, Modelcontextprotocol, ModelPack, Modsurfer, MogDB, mogenius Kubernetes Platform, Mondoo, Monocle, Monokle, MoonBit, Mooncake, MooseFS, MoreSec, MOSN, mPLAT, MSAP.ai, MuleSoft, Multigres, Multus

**N** · Nacos, Nagios, NCCL, NEAR, Nebius Managed Service for Kubernetes, NebulaGraph, NeMo Guardrails, NetApp, Netdata, Netflix Eureka, Netflix Zuul, Netis, Netlify Functions, NetObserv, NETWAYS Managed Kubernetes, Network Service Mesh, NeuVector, NexClipper, NGINX (Wasm), ngrok, NHN Kubernetes Service (NKS), Nightingale, Nimbella, Nirmata Cloud Native Policy Manager, Nirmata Managed Kubernetes, Nitric, NKD - NestOS Kubernetes Deployer, NMstate, No Code, Nocalhost, Node Lambda, NodeSource, NoKV, nOps, Northflank, Notary Project, Nscale Managed Kubernetes, Nuage Networks, Nuclio, Numaflow, NuoDB, Nutanix Data Services for Kubernetes (NDK), Nutanix Kubernetes Platform (NKP), Nuweba, NVIDIA Kubernetes Engine (NVKE), Nvidia NeMo, NVIDIA NIM on EKS

**O** · OAuth2 Proxy, Observe SDK, Octopus Deploy, Odigos, Okahu, OKESTRO VIOLA, Okteto, OLake, Omni, Omnistrate (member), Onam Security, Ondat, Oodle AI, OPA/Gatekeeper, OPEA, Open Application Model, Open Cluster Management, Open MPI, Open Policy Administration Layer (OPAL), Open Policy Agent (OPA), Open Policy Containers, Open Service Broker API, Open Service Mesh, Open vSwitch, Open Workflow Specification, OpenBao, OpenChoreo, opencompass, OpenCost, OpenEBS, OpenELB, OpenEverest, OpenFaaS, OpenFeature, OpenFGA, OpenFunction, openGauss, openGemini, OpenGitOps, OpenIO, OpenKruise, OpenLIT, OpenLLMetry, OpenMessaging, OpenMetrics, OpenNebula, OpenNebula Elastic Kubernetes Service (OneKS), OpenObserve, OpenResty, OpenRun, OpenSandbox, OpenSCAP, OpenSDN, OpenSergo, OpenShell, OpenStack, OpenTofu, OpenTracing, OpenTSDB, OpenVINO, OpenYurt, Operator Framework, Opsani, OpsMx, Optuna, Oracle AI Database, Oracle Cloud Native Environment, Oracle Functions, Oracle Kubernetes Engine (OKE), ORAS, Orca Security, OrientDB, Orka, ORKESTRIX Distro, ORKESTRIX mK8s (QKS), ORKESTRIX QKS, Ortelius, ORY Hydra, OSCAL-COMPASS, Outlines, OverOps, OVH Managed Kubernetes Service, OVN-Kubernetes, Oxeye, Oxia, Ozone

**P** · PaaSTA, Pachyderm, Packer, Paladin Cloud, Palette, Pandora2.0, PanWeiDB, ParallelIQ, Paralus, Parseable, Parsec, Passage, Pengyun Network, Percona Server for MySQL, PerfectScale by DoiT, Permify, Permit.io, Perses, pgvector, Pinniped, Pinpoint, PipeCD, PipelineAI, Pipelock, Pipy, Piraeus Datastore, Pixie, Platform9 Elastic Machine Pool, Platform9 Managed Kubernetes, PlayceKube, Plural, plusserver Kubernetes Engine (PSKE), Pluto, podman (Wasm), Podman Container Tools, Podman Desktop, PolarDB, Polaris, Pomerium, Portabase, Portainer, Porter, Portshift, Portworx, PostgreSQL, PowerfulSeal, Pravega, Praxis, Prefect, Presto, Previder Kubernetes Engine, Primod, Prisma Cloud by Palo Alto Networks, Project Calico, Project Jupyter, Project Syn, Promptfoo, Protego, PubNub Functions, Pulsar, Puppet, Pure Storage, Pydantic AI, Pyodide, Pytorch DistributedDataParallel (DDP)

**Q** · QingCloud Kubernetes Engine (QKE), QingStor, Qingteng, Quai Network, Quay, Qubole, Quickwit, Qumulo, Quobyte

**R** · RAD Security, Radar, Radius, Radware KWAAP, Rafay, Raftt, Ragas, Railway MongoDB, Railway MySQL, Railway Postgres, Railway Redis, Rancher Kubernetes, RapidFort, Ratify, Razee, RBAC Lookup, RBAC Manager, RBG, Reactive Interaction Gateway, Red Hat Build of Microshift, Red Hat OpenShift, Red Hat OpenShift Dedicated, Red Hat OpenShift on IBM Cloud, Redpanda, Redpanda (Wasm), Replex, Replit Postgres, Ripple, Rizhiyi, RKE2, rkt, Robin Systems, Rook, Rookout, Rudder, runc, Rundeck, Runme Notebooks, runwasi

**S** · Salad, Salt Project, Samsung Kubernetes Engine (SKE), SandboxSched, SandStone, Sangfor CNAD, Sangfor EDS, SAP Certified Gardener, SAP HANA, ScalarDB, Scale, ScaleFlash, ScaleOps, Scaleway Kubernetes Kapsule, Scalingo, Scality RING, SCAR, SchemaHero, Score, Screwdriver, Scribe Security Platform, Scylla, ScyllaDB, SDC, sealer, Seata, SeaTunnel, SECloudit, Second State Functions, secureCodeBox, Sedai, seL4, Seldon, Selenium Grid, Semantic Kernel, Semaphore, Sematext, Sensu, Sentinel, Sermant, Serverless, Serverless Devs, Service Mesh Interface (SMI), Service Mesh Performance, ServiceComb, ServiceRadar, SGLang, ShardingSphere, Shifu, Shipwright, Shoalcheck, Shturval, Siddhi, Sidekick, Sidero Talos Linux, SIGHUP Distribution, SigLens, Sigma, SignalFX, SignServer Community, sigstore, Simplyblock, SingleStore, SingleStore (Wasm), Singularity, Skaffold, Skipper, Skooner, SkyWalking, Slime, SlimFaaS, SlimToolkit, Slurm, SmartOS, Smolagents, Snapt Nova, Soda Foundation, SOFARPC, SOFATracer, SoftBank Infrinia AI Cloud OS, Software AG, Sogou C++ Workflow, Sonobuoy, SOPS, Sosivio, Spacelift, Sparta, Spegel, SpiceDB, SpiderLightning, Spiderpool, SPIFFE, Spin, Spinifex, SpinKube, Spinnaker, SPIRE, Spot.io, Spring Cloud Function, Spring Cloud Sleuth, Spyderbat, Squash, SRPC, sso, SST, Stacker, Stackery, StackHawk, STACKIT Kubernetes Engine, Stacklok Minder, StackRox, StackState, StackStorm, Standard Library, StarlingX, StarRocks, Stash by AppsCode, Stateful Functions, steadybit, Stolon, StormForge, StorPool, Strands, StratoVirt, Stratum Kubernetes Engine (SKE), Strimzi, STUNner, Submariner, Sumo Logic, SuperEdge, SuperEdge (Wasm), SuperPlane, Swisscom Kubernetes Service, Switch Cloud Kubernetes (SCK), Syft, Sysbox, sysdig, Sysdig Secure, SysEleven MetaKube

**T** · Taikun CloudWorks (Wasm), Talend Data Streams, Talos Linux, Tanka, Tarantool, Tarook, TARS, Tata Communications Vayu Kubernetes Service, Taubyte, Tekton, TelemetryHub by Scout APM, Teleport, Telepresence, Teller, Temporal, Tencent Cloud Log Service, Tencent Cloud Serverless Cloud Function, Tencent Kubernetes Engine (TKE), Tengine, Tensor Security, Tensorflow Distributed, TensorFlow Extended (TFX), Terramate, Terranetes, Terrascan, Tesseral, Testkube, Tetragon, Tetrate Service Bridge (TSB), teuto.net Managed Kubernetes, text-generation-inference (TGI), Thanos, The Update Framework (TUF), Threat Stack, ThreatMapper, Thundra, Tigera, TiKV, Tilt, Timescale, Tingyun, Tinkerbell, TinyGo, Tokenetes, Topaz, Topograph, Torchx, TRaaS BOS, TRaaS HAS, Tracee, Tracetest, Traefik Mesh, Tremor, Trend Micro Cloud One, Trickster, Trilio, Trink.io, Triton, Triton Object Storage, Trivy, TruLens, Tsuru, Twilio Functions, txtai, Tyk, Typesense Cloud, Typhoon

**U** · Unikraft, Unleash, unryo, Unsloth, Unstructured, Upbound (member), UpCloud Managed Kubernetes, Updatecli, Uqbar, urunc, userver

**V** · V8, Vald, vamp.io, vArmor, vCluster, Vector, Veinmind Tools, Velero, verl, Vertica, Vialink, Viettel AI Platform, Viettel Kubernetes Engine, Vineyard, Virtasant, Virtual Kubelet, Visual Studio Code Kubernetes Tools, Vitess, vLLM, VMAPI, VMware Application Catalog, VMware Aria Operations for Applications, VMware NSX, VMware Tanzu CloudHealth, VMware Tanzu Kubernetes Grid, VMware vSphere, VMware vSphere Kubernetes Service, Volcano, Volcano Engine VMP, Volcano Kthena, Volcengine Kubernetes Engine, VoltDB, VSCode Wasm Extension, vscode-wasm, vSphere Pods, Vultr Kubernetes Engine

**W** · Wa-lang, Wabt, WAI, WAMR, warg, WASI NN for OpenVINO, WASI NN for Pytorch, WASI NN for TensorFlow Lite, wasi-logging, WASIX, Wasm Workers Server, wasm-bindgen, wasm-pack, wasm2c, wasm3, wasmCloud, wasmCloud (Wasm), WasmEdge Runtime, WasmEdge-Quickjs, Wasmer, Wasmer Edge, Wasmer Registry, Wasmex, Wasmtime, WAVM, Wazero, WebAssembly Language runtimes for Python and PHP by VMware Labs, Webiny, Weight and Biases (wandb), werf, WhaTap, WhiteSource, Whitestack WhiteMist, Wind River Studio Cloud Platform, WinterJS, Wit-bindgen, Witc, WKS - Wiit Kubernetes Service, Woodpecker CI, WSO2 API Microgateway

**X** · XL Deploy, Xline, XOAP, xRegistry, XSKY, XTDB

**Y** · YDB, Yellowbrick, YellowDog, yoke, YOMO, youki, youki (wasm), YRCloudFile, YugabyteDB, Yunikorn

**Z** · Zabbix, Zenko, Zesty, Zettaset, Zitadel, zot, ZStack Zaku, ZTE TECS OpenPalette, Zuul
