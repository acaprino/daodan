# Candidates for the `examples` corpus

Collected on 25 November 2026: public repositories not yet among the existing `examples/` folders, chosen across the languages, build tools, and frameworks in [`codebase-map-supporto.md`](../docs/plugins/codebase-map-supporto.md).

- **Verified:** existence, license, and stars from `api.deps.dev/v3/projects` on 25 November 2026.
- **Unverified:** the "What it tests" column comes from what is known about the project, not from files at a pinned commit. It is confirmed when writing `source.json` with the commit.
- **License:** any license is acceptable (owner decision, 25 November 2026). The column remains as metadata for `source.json`; the split between "Apache 2.0 and MIT" and "Other licenses" is no longer a selection criterion.
- None of these is a case yet: `source.json` and `expected.json` are still missing.

## Selection revised by `support`

Revised on 25 November 2026 against the `support` level of each registry entry (`docs/specs/architettura.md`, "Nodi del grafo"): what a project must prove depends on the support level of the technology it carries. Repositories without a note appear in the sections below; the 10 marked "new" are Apache 2.0 or MIT, verified on deps.dev the same day.

### `full` with a reader: tests extraction

The 10 entries in `registry_build.READERS`. Write these cases first: here Daodan promises routes, template events, or styles, and a case measures whether it produces them.

| Entry | Candidates |
| --- | --- |
| Next.js | vercel/commerce, vercel/nextjs-subscription-payments, t3-oss/create-t3-turbo, boxyhq/saas-starter-kit, payloadcms/payload |
| Nuxt | nuxt/movies, atinux/atidone (new) |
| React Router | remix-run/react-router (new): templates and test projects in framework mode |
| Remix | remix-run/indie-stack (new), remix-run/blues-stack (new) |
| SvelteKit | sveltejs/realworld, sveltejs/kit (new) |
| Svelte | gradio-app/gradio, pocketbase/pocketbase |
| Angular | akveo/ngx-admin (new), angular/components (new, with Bazel), auth0-samples/auth0-angular-samples, ionic-team/ionic-framework |
| Astro | withastro/starlight, onwidget/astrowind (new, with Tailwind) |
| Tailwind | shadcn-ui/ui (new), onwidget/astrowind |
| Vue | vbenjs/vue-vben-admin, element-plus/element-plus, vuejs/pinia, vuejs/vitepress |

### `partial`: tests recognition; extraction is an expected gap

Frameworks and libraries with a fork rule and no reader. A case measures that they are recognized; routes remain a declared gap until the reader exists. First are the three integrated in T1.

| Entry | Candidates |
| --- | --- |
| Django | zulip/zulip, ArchiveBox/ArchiveBox |
| FastAPI | fastapi/fastapi (new: the examples in `docs_src`), fastapi/sqlmodel, jlowin/fastmcp |
| Flask | miguelgrinberg/microblog, apache/superset |
| Express, Koa, Fastify, Hono, Elysia | expressjs/express, koajs/koa, fastify/demo, honojs/hono, elysiajs/elysia |
| Spring Boot, MVC, WebFlux | spring-guides/gs-rest-service, spring-petclinic/spring-petclinic-rest, appsmithorg/appsmith |
| Quarkus, Micronaut, Ktor | quarkusio/quarkus-quickstarts, micronaut-projects/micronaut-starter, ktorio/ktor-samples |
| ASP.NET Core, Blazor, .NET MAUI | kgrzybek/modular-monolith-with-ddd, MudBlazor/MudBlazor, dotnet/maui-samples |
| Gin, Echo, Fiber, Chi | labstack/echo, gofiber/recipes, go-gitea/gitea |
| Axum, Actix Web, Dioxus | tokio-rs/axum, actix/examples, DioxusLabs/dioxus |
| Electron, Tauri, Expo, React Native | electron/fiddle, tauri-apps/tauri, bluesky-social/social-app |
| ORMs and queues (libraries) | fastapi/sqlmodel, go-gorm/gorm, SeaQL/sea-orm, JetBrains/Exposed, MassTransit/MassTransit |

### `full` without a reader: tests only that the service is detected

Services and tools: a case measures the node and its edges, nothing else. The simplest projects from "External services and release pipelines" and "Chosen by registry category" work well: Firebase quickstarts, Auth0 and Stripe samples, `keycloak-quickstarts`, `rabbitmq-tutorials`, `nikoksr/notify`, `rclone/rclone`.

### `none`: measure a gap, not regression cases

The primary technology has no fork rule or no registry entry at all: the case fails until the rule exists, and signals when it lands. temporalio/samples-python and the other `samples-*`, langfuse/langfuse, Unleash/unleash, zitadel/zitadel, goauthentik/authentik, plaid/quickstart, svix/svix-webhooks, triggerdotdev/trigger.dev, growthbook/growthbook.

## Apache 2.0 and MIT (85)

### Python

| Repository | License | What it tests |
| --- | --- | --- |
| zulip/zulip | Apache-2.0 | Django with TypeScript frontend, pnpm, Puppet, and SQL in the same tree |
| apache/superset | Apache-2.0 | Flask and SQLAlchemy, React frontend in npm workspace, Celery |
| streamlit/streamlit | Apache-2.0 | Python and Yarn workspaces frontend, generated Protocol Buffers |
| gradio-app/gradio | Apache-2.0 | Python and Svelte in pnpm workspace: Svelte on a public project |
| reflex-dev/reflex | Apache-2.0 | Python generating a React app |
| jlowin/fastmcp | Apache-2.0 | FastMCP, uv, Pydantic |
| modelcontextprotocol/python-sdk | MIT | uv workspace, examples as members |
| strawberry-graphql/strawberry | MIT | Strawberry GraphQL, Django/FastAPI/Flask integrations as extras |
| langchain-ai/langchain | MIT | Many side-by-side Python packages without a workspace |
| mitmproxy/mitmproxy | MIT | Python and React UI in the same repository |
| ArchiveBox/ArchiveBox | MIT | Django, Node dependencies alongside Python |
| astral-sh/ruff | MIT | Cargo workspace, Python package with maturin, TypeScript playground |

### JavaScript, TypeScript, Vue, Svelte, Astro

| Repository | License | What it tests |
| --- | --- | --- |
| vbenjs/vue-vben-admin | MIT | Vue 3 in pnpm monorepo with Turborepo: Vue on a public project |
| element-plus/element-plus | MIT | Vue component library, pnpm workspace |
| nuxt/movies | MIT | Nuxt app |
| sveltejs/realworld | MIT | SvelteKit app, `tsconfig` extending the file from `svelte-kit sync` |
| withastro/starlight | MIT | Astro in pnpm workspace |
| solidjs/solid-start | MIT | Solid |
| QwikDev/qwik | MIT | Qwik, pnpm, and a Rust crate in the same repository |
| honojs/hono | MIT | Hono, Bun |
| elysiajs/elysia | MIT | Elysia, tests with `bun test` (`runner_not_observed`) |
| fastify/demo | MIT | Reference Fastify app |
| denoland/fresh | MIT | Deno, no `package.json` |
| denoland/std | MIT | Deno workspace |
| TryGhost/Ghost | MIT | Express and Ember, Yarn workspaces with Nx |
| excalidraw/excalidraw | MIT | React and Vite, Yarn workspaces |
| t3-oss/create-t3-turbo | MIT | Next.js, Expo, and tRPC, pnpm with Turborepo |
| payloadcms/payload | MIT | Next.js, many pnpm packages, database adapters |
| facebook/docusaurus | MIT | Docusaurus, Yarn workspaces with Lerna |
| lerna/lerna | MIT | Lerna on top of Nx |
| nrwl/nx-examples | none declared | Sample Nx workspace, multiple apps and libraries |
| ionic-team/ionic-framework | MIT | Stencil, with Angular, React, and Vue packages |
| electron/fiddle | MIT | Electron with React |
| bluesky-social/social-app | MIT | Expo and React Native, with a Go module |
| wekan/wekan | MIT | Meteor |
| tauri-apps/tauri | Apache-2.0 | Cargo workspace and pnpm workspace side by side, Tauri |
| spacedriveapp/spacedrive | Apache-2.0 | Tauri, Rust, and React, multiple apps in a monorepo |

### Java and Kotlin

| Repository | License | What it tests |
| --- | --- | --- |
| appsmithorg/appsmith | Apache-2.0 | Spring WebFlux on Maven, React client on Yarn |
| kestra-io/kestra | Apache-2.0 | Micronaut on Gradle, Vue UI |
| conductor-oss/conductor | Apache-2.0 | Multi-module Spring Boot on Gradle, React UI |
| jenkinsci/jenkins | MIT | Multi-module Maven, Yarn frontend, template views |
| apolloconfig/apollo | Apache-2.0 | Spring Boot on Maven, AngularJS |
| mybatis/jpetstore-6 | Apache-2.0 | MyBatis, Maven, JSP |
| spring-petclinic/spring-petclinic-rest | Apache-2.0 | Spring MVC, three repository implementations selected by profile |
| DependencyTrack/dependency-track | Apache-2.0 | Maven, Java |
| quarkusio/quarkus-quickstarts | Apache-2.0 | Many independent Maven units, Quarkus REST, Panache, Reactive Messaging |
| micronaut-projects/micronaut-starter | Apache-2.0 | Micronaut and picocli on Gradle |
| ktorio/ktor-samples | Apache-2.0 | Many independent Kotlin Gradle builds, Ktor |
| langchain4j/langchain4j-examples | Apache-2.0 | LangChain4j with Spring Boot and Quarkus, Maven |
| android/nowinandroid | Apache-2.0 | Android, Jetpack Compose, version catalog, convention plugins in `build-logic` |
| thunderbird/thunderbird-android | Apache-2.0 | Multi-module Android, Kotlin and Java together |
| bazelbuild/examples | Apache-2.0 | Multi-language Bazel |

### C#

| Repository | License | What it tests |
| --- | --- | --- |
| kgrzybek/modular-monolith-with-ddd | MIT | ASP.NET Core, modules as projects, SQL |
| simplcommerce/SimplCommerce | Apache-2.0 | Modular ASP.NET Core, Entity Framework Core, Razor views |
| umbraco/Umbraco-CMS | MIT | .NET and a TypeScript backoffice with Lit |
| MudBlazor/MudBlazor | MIT | Blazor |
| FastEndpoints/FastEndpoints | MIT | FastEndpoints |
| dotnet/aspire-samples | MIT | Aspire host: `tests_need_container_engine` |
| dotnet/maui-samples | MIT | .NET MAUI, platform SDK |
| microsoft/terminal | MIT | C++ and C# on MSBuild: no compilation database |

### Go

| Repository | License | What it tests |
| --- | --- | --- |
| go-gitea/gitea | MIT | Go with Vue and TypeScript frontend, Makefile, templates |
| pocketbase/pocketbase | MIT | Go with Svelte UI |
| prometheus/prometheus | Apache-2.0 | Nested Go modules, React UI in npm workspace |
| traefik/traefik | MIT | Go with a separate web UI |
| woodpecker-ci/woodpecker | Apache-2.0 | Go and Vue on pnpm |
| casdoor/casdoor | Apache-2.0 | Go and React on Yarn, Casbin |
| evcc-io/evcc | MIT | Go and Vue |
| ollama/ollama | MIT | cgo over in-repo C++, CMake |
| jesseduffield/lazygit | MIT | `vendor` folder to exclude |
| ent/ent | Apache-2.0 | ent, nested modules, generated code |
| connectrpc/examples-go | Apache-2.0 | Connect, `buf.yaml`, Protocol Buffers |

### Rust

| Repository | License | What it tests |
| --- | --- | --- |
| tokio-rs/axum | MIT | Cargo workspace, examples as members |
| actix/examples | Apache-2.0 | Many Actix Web crates, Diesel, SQLx |
| sharkdp/bat | Apache-2.0 | Build script, compiled C dependencies |
| DioxusLabs/dioxus | Apache-2.0 | Dioxus, large workspace |
| SeaQL/sea-orm | Apache-2.0 | SeaORM, examples with their own workspaces |
| tree-sitter/tree-sitter | MIT | Rust and C with Cargo, Make, CMake, `Package.swift`, `build.zig.zon`, and `go.mod` in the same root |

### C and C++

| Repository | License | What it tests |
| --- | --- | --- |
| libuv/libuv | MIT | CMake and Autotools in the same root, C |
| nlohmann/json | MIT | CMake, Meson, and Bazel in the same root, header-only |
| ocornut/imgui | MIT | No build file at root; examples with Makefile and MSBuild |
| swaywm/sway | MIT | Meson, C |
| conan-io/examples2 | MIT | Conan 2 |
| ggml-org/llama.cpp | MIT | CMake, C++ |
| duckdb/duckdb | MIT | CMake, large C++, extensions |
| godotengine/godot | MIT | SCons: an unmodeled build system |

### SQL and PL/SQL

| Repository | License | What it tests |
| --- | --- | --- |
| utPLSQL/utPLSQL | Apache-2.0 | PL/SQL: `.pks`, `.pkb`, `.sql` |

## External services and release pipelines, Apache 2.0 and MIT (46)

Added at the owner's request: projects that call external services or ship via a release pipeline.

| Repository | License | What it tests |
| --- | --- | --- |
| firebase/quickstart-js | Apache-2.0 | Firebase from the browser, one unit per product |
| firebase/quickstart-android | Apache-2.0 | Firebase on Android, multi-module Gradle |
| firebase/quickstart-nodejs | Apache-2.0 | Firebase Admin SDK from Node |
| firebase/functions-samples | Apache-2.0 | Cloud Functions, many independent npm units |
| firebase/friendlyeats-web | Apache-2.0 | Firestore and Auth from a web app |
| firebase/firebase-tools | MIT | TypeScript CLI over Firebase and Google Cloud APIs, published to npm |
| GoogleCloudPlatform/microservices-demo | Apache-2.0 | Go, C#, Java, Python, and Node services linked via gRPC |
| GoogleCloudPlatform/bank-of-anthos | Apache-2.0 | Spring Boot and Python, JWT, two databases |
| GoogleCloudPlatform/python-docs-samples | Apache-2.0 | Google Cloud clients, hundreds of independent `requirements.txt` |
| GoogleCloudPlatform/golang-samples | Apache-2.0 | Google Cloud clients, nested Go modules |
| GoogleCloudPlatform/nodejs-docs-samples | Apache-2.0 | Google Cloud clients, independent npm units |
| GoogleCloudPlatform/java-docs-samples | Apache-2.0 | Google Cloud clients, independent Maven units |
| awsdocs/aws-doc-sdk-examples | Apache-2.0 | AWS SDK in every supported language |
| aws-samples/aws-cdk-examples | Apache-2.0 | CDK in TypeScript, Python, Java, Go, and C# |
| awslabs/aws-lambda-web-adapter | Apache-2.0 | Rust for Lambda, multi-language examples |
| awspring/spring-cloud-aws | Apache-2.0 | Spring over S3, SQS, SNS, and DynamoDB, Maven |
| sst/sst | MIT | AWS and Cloudflare infrastructure from TypeScript, with a Go part |
| pulumi/examples | Apache-2.0 | AWS, Azure, and Google Cloud from TypeScript, Python, Go, and C# |
| terraform-aws-modules/terraform-aws-vpc | Apache-2.0 | Terraform only |
| keycloak/keycloak | Apache-2.0 | Large Maven with Quarkus, React console on pnpm |
| keycloak/keycloak-quickstarts | Apache-2.0 | Keycloak clients in Spring Boot, Jakarta EE, and Node |
| auth0-samples/auth0-react-samples | MIT | Auth0 from React |
| auth0-samples/auth0-angular-samples | MIT | Auth0 from Angular |
| auth0-samples/auth0-express-api-samples | MIT | Auth0 on an Express API |
| auth0-samples/auth0-golang-web-app | MIT | Auth0 from Go |
| auth0/nextjs-auth0 | MIT | Auth0 SDK for Next.js, published to npm |
| clerk/javascript | MIT | Clerk SDK, pnpm workspace with Changesets |
| vercel/commerce | MIT | Next.js on Shopify, designed for Vercel |
| vercel/examples | MIT | Many independent apps on Vercel with different services |
| vercel/nextjs-subscription-payments | MIT | Next.js, Stripe, and Supabase |
| boxyhq/saas-starter-kit | Apache-2.0 | Next.js, Prisma, SAML, Stripe, webhooks |
| supabase/supabase | Apache-2.0 | Next.js in pnpm with Turborepo, many services |
| Azure-Samples/azure-search-openai-demo | MIT | Python and React on Azure OpenAI and Azure AI Search |
| cloudflare/workers-sdk | Apache-2.0 | Wrangler, pnpm workspace, released with Changesets |
| cloudflare/templates | MIT | Many independent Workers: D1, R2, KV |
| netlify/next-runtime | MIT | Next.js adapter for Netlify |
| resend/react-email | MIT | React Email, pnpm workspace |

Release pipeline as the project's subject:

| Repository | License | What it tests |
| --- | --- | --- |
| goreleaser/goreleaser | MIT | Go, releases itself with GoReleaser |
| cli/cli | MIT | Go, multi-platform release, calls the GitHub API |
| charmbracelet/gum | MIT | Small Go project with GoReleaser |
| semantic-release/semantic-release | MIT | npm release from CI |
| changesets/changesets | MIT | Changesets, Yarn workspaces |
| googleapis/release-please | Apache-2.0 | TypeScript, release from pull requests |
| jreleaser/jreleaser | Apache-2.0 | Multi-module Java on Gradle |
| axodotdev/cargo-dist | Apache-2.0 | Rust, generates release workflows |
| pypa/sampleproject | MIT | Minimal Python project with PyPI publishing |

## Simple projects, Apache 2.0 and MIT (31)

One or a few modules, one build tool.

| Repository | License | What it tests |
| --- | --- | --- |
| fastapi/typer | MIT | Python, Click |
| fastapi/sqlmodel | MIT | Python, SQLModel on SQLAlchemy and Pydantic |
| psf/requests | Apache-2.0 | Python, `setup.py` |
| Textualize/rich | MIT | Python, Poetry |
| miguelgrinberg/microblog | MIT | Small Flask app, SQLAlchemy, mail, search, translation |
| expressjs/express | MIT | Untyped JavaScript |
| koajs/koa | MIT | Koa |
| sindresorhus/got | MIT | TypeScript, ESM only |
| vuejs/pinia | MIT | Pinia, small pnpm workspace |
| vuejs/vitepress | MIT | VitePress, Vue |
| labstack/echo | MIT | Echo, single Go module |
| charmbracelet/bubbletea | MIT | Go, examples in a nested module |
| go-gorm/gorm | MIT | GORM |
| gofiber/recipes | MIT | Many independent Go modules, Fiber with different services |
| sharkdp/fd | Apache-2.0 | Single Rust crate |
| ratatui/ratatui | MIT | Ratatui, small Cargo workspace |
| clap-rs/clap | Apache-2.0 | clap, procedural macros |
| google/gson | Apache-2.0 | Small multi-module Maven |
| square/okhttp | Apache-2.0 | Kotlin Gradle, Kotlin Multiplatform |
| InsertKoinIO/koin | Apache-2.0 | Koin, Kotlin Multiplatform |
| JetBrains/Exposed | Apache-2.0 | Exposed, Gradle |
| spring-projects/spring-data-examples | Apache-2.0 | Spring Data JPA, MongoDB, Redis, Elasticsearch |
| spring-guides/gs-rest-service | Apache-2.0 | Minimal Spring Boot, Maven and Gradle in the same root |
| android/architecture-samples | Apache-2.0 | Single-module Android app, Jetpack Compose |
| JamesNK/Newtonsoft.Json | MIT | Multi-target .NET solution |
| DaveGamble/cJSON | MIT | C, CMake and Make in the same root |
| zserge/jsmn | MIT | C, single header, Make |
| yhirose/cpp-httplib | MIT | C++, single header, CMake and Meson |
| jarro2783/cxxopts | MIT | C++, CMake and Bazel |
| jbeder/yaml-cpp | MIT | C++, CMake |
| google/benchmark | Apache-2.0 | C++, CMake and Bazel |

## Chosen by registry category, Apache 2.0 and MIT (42)

Selected by reading `daodan/data/service-registry.json` to cover its categories with diverse services.

| Category | Repository | License | What it tests |
| --- | --- | --- | --- |
| database | mem0ai/mem0 | Apache-2.0 | Vector databases: Qdrant, Chroma, Pinecone, Milvus, Weaviate |
| database | infiniflow/ragflow | Apache-2.0 | Python and React; Elasticsearch, MinIO, MySQL, Redis |
| database | deepset-ai/haystack | Apache-2.0 | Python, document stores and model providers |
| database | dbt-labs/dbt-core | Apache-2.0 | Python and SQL, data warehouse adapters |
| database | neo4j-examples/movies-java-spring-data-neo4j | Apache-2.0 | Minimal Spring Boot on Neo4j |
| queue | rabbitmq/rabbitmq-tutorials | Apache-2.0 | RabbitMQ from every language, independent units |
| queue | ThreeDotsLabs/watermill | MIT | Go: Kafka, NATS, RabbitMQ, Pub/Sub, SQS |
| queue | dapr/quickstarts | Apache-2.0 | Queues and state stores from Go, C#, Java, Python, and Node |
| queue | spring-cloud/spring-cloud-stream-samples | Apache-2.0 | Kafka and RabbitMQ from Spring, independent Maven units |
| queue | confluentinc/kafka-streams-examples | Apache-2.0 | Kafka Streams, Maven, with a Scala part |
| queue | kafbat/kafka-ui | Apache-2.0 | Spring WebFlux and React on Kafka |
| queue | MassTransit/MassTransit | Apache-2.0 | C#: RabbitMQ, Azure Service Bus, SQS, Kafka |
| queue | dotnetcore/CAP | MIT | C#: one package per queue and database |
| queue | triggerdotdev/trigger.dev | Apache-2.0 | Background jobs, pnpm workspace |
| gateway | killbill/killbill | Apache-2.0 | Multi-module Maven, payments |
| gateway | plaid/quickstart | MIT | Plaid from Node, Python, Go, and Java, with a React frontend |
| gateway | plaid/pattern | MIT | Node and React app on Plaid |
| gateway | stripe/stripe-cli | Apache-2.0 | Go on Stripe, released with GoReleaser |
| gateway | stripe-samples/checkout-one-time-payments | MIT | Stripe Checkout, one server per language |
| gateway | stripe-samples/subscription-use-cases | MIT | Stripe subscriptions, one server per language |
| gateway | svix/svix-webhooks | MIT | Rust server, clients in every language |
| authentication | ory/kratos | Apache-2.0 | Go, OIDC provider |
| authentication | dexidp/dex | Apache-2.0 | Go: LDAP, GitHub, GitLab, Google, Microsoft |
| authentication | oauth2-proxy/oauth2-proxy | MIT | Go: one OAuth provider per file |
| authentication | better-auth/better-auth | MIT | TypeScript, pnpm workspace, social providers |
| filesystem | rclone/rclone | MIT | Go: S3, Azure Blob, OSS, COS, OBS, Swift, Dropbox, Drive |
| filesystem | juicedata/juicefs | Apache-2.0 | Go: object storage and metadata databases |
| filesystem | apache/opendal | Apache-2.0 | Rust with bindings for Python, Node, Java, Go, and C |
| filesystem | thanos-io/thanos | Apache-2.0 | Go, multi-provider object storage |
| service or API | nikoksr/notify | MIT | Small Go: dozens of notification services |
| service or API | danny-avila/LibreChat | MIT | Node and React; MongoDB, Meilisearch, model providers, OAuth |
| service or API | simonw/llm | Apache-2.0 | Small Python, model providers as plugins |
| service or API | sanity-io/sanity | MIT | TypeScript, pnpm workspace, Sanity |
| service or API | discordjs/discord.js | Apache-2.0 | Discord, pnpm workspace |
| service or API | slackapi/bolt-js | MIT | Slack from Node |
| service or API | slackapi/bolt-python | MIT | Slack from Python, adapters for Flask, Django, FastAPI, and Lambda |
| service or API | temporalio/samples-python | MIT | Temporal, independent units |
| service or API | spotDL/spotify-downloader | MIT | Python on Spotify and YouTube |
| service or API | open-telemetry/opentelemetry-collector-contrib | Apache-2.0 | Hundreds of nested Go modules, one exporter per service |
| service or API | fluent/fluent-bit | Apache-2.0 | C on CMake, one output plugin per service |
| service or API | influxdata/telegraf | MIT | Go, one plugin per service |
| service or API | terraform-google-modules/terraform-google-kubernetes-engine | Apache-2.0 | Terraform on Google Cloud |

## Other source-available licenses (63)

"non-standard": deps.dev returns no SPDX ID; the license in parentheses is what the project is known to use, to be verified in its `LICENSE` file when writing `source.json`.

| Repository | License | What it tests |
| --- | --- | --- |
| scrapy/scrapy | BSD-3-Clause | Scrapy |
| getredash/redash | non-standard (BSD-2-Clause) | Flask, React, Poetry |
| open-webui/open-webui | non-standard (Open WebUI License) | FastAPI and SvelteKit |
| immich-app/immich | AGPL-3.0 | NestJS, SvelteKit, Flutter, and Python in one repository |
| n8n-io/n8n | non-standard (Sustainable Use License) | Vue and Express, large pnpm workspace |
| directus/directus | non-standard (BUSL-1.1) | Vue and Node on pnpm |
| twentyhq/twenty | non-standard (AGPL-3.0 with commercial parts) | NestJS and React, Nx on Yarn Berry |
| outline/outline | non-standard (BUSL-1.1) | Koa, React, Sequelize |
| ionic-team/ionic-conference-app | non-standard (Apache-2.0) | Angular, Ionic, Capacitor |
| gothinkster/angular-realworld-example-app | non-standard (MIT) | Angular app |
| bitwarden/clients | non-standard (GPL-3.0 and Bitwarden License) | Angular, Electron, multiple apps in an npm workspace |
| tw93/Pake | GPL-3.0 | Tauri, TypeScript CLI, and Rust crate |
| halo-dev/halo | GPL-3.0 | Spring WebFlux on Gradle, Vue console on pnpm |
| thingsboard/thingsboard | non-standard (Apache-2.0) | Multi-module Maven, Angular UI |
| bitwarden/server | non-standard (AGPL-3.0 and Bitwarden License) | ASP.NET Core, multiple services, SQL |
| OrchardCMS/OrchardCore | BSD-3-Clause | Modular ASP.NET Core, Razor and Liquid |
| Radarr/Radarr | GPL-3.0 | .NET and React on Yarn |
| navidrome/navidrome | GPL-3.0 | Go with cgo, React UI |
| BurntSushi/ripgrep | non-standard (MIT or Unlicense) | Cargo workspace |
| meilisearch/meilisearch | non-standard (MIT, with BUSL-1.1 parts) | Cargo workspace |
| LemmyNet/lemmy | AGPL-3.0 | Actix Web, Diesel |
| rustdesk/rustdesk | AGPL-3.0 | Rust, Flutter with flutter_rust_bridge, vcpkg |
| getzola/zola | non-standard (EUPL-1.2) | Cargo workspace, Sass |
| valkey-io/valkey | BSD-3-Clause | Make and CMake, C |
| jqlang/jq | non-standard (MIT) | Autotools, a submodule |
| tmux/tmux | non-standard (ISC) | Autotools, C |
| google/googletest | BSD-3-Clause | CMake and Bazel |
| catchorg/Catch2 | non-standard (BSL-1.0) | CMake, Meson, and Bazel |
| harfbuzz/harfbuzz | non-standard (MIT "Old Style") | Meson and CMake, C++ |
| gabime/spdlog | non-standard (MIT) | CMake, C++ |
| neovim/neovim | non-standard (Apache-2.0 and Vim license) | CMake downloading dependencies from outside registries |
| postgres/postgres | non-standard (PostgreSQL License) | Autotools and Meson in the same root, C, SQL |
| raspberrypi/pico-examples | BSD-3-Clause | CMake with arm-none-eabi |
| betaflight/betaflight | GPL-3.0 | Make with arm-none-eabi |
| aws-samples/aws-serverless-airline-booking | non-standard (MIT-0) | Lambda, AppSync, Cognito, and Stripe; Vue and Python |
| aws-powertools/powertools-lambda-python | non-standard (MIT-0) | Python for Lambda, PyPI release from CI |
| serverless/examples | non-standard | Functions on AWS, Azure, and Google Cloud, independent units |
| localstack/localstack | non-standard (Apache-2.0) | Python, emulates AWS services |
| novuhq/novu | non-standard (MIT, with commercial parts) | NestJS and React, dozens of notification providers |
| nextauthjs/next-auth | non-standard (ISC) | Dozens of identity providers, pnpm workspace |
| PostHog/posthog | non-standard (MIT, with commercial parts) | Django and React; ClickHouse, Kafka, Redis; Rust and Go parts |
| langgenius/dify | non-standard (Dify Open Source License) | Flask and Next.js, vector databases and model providers |
| medusajs/medusa | non-standard (MIT) | Commerce in Yarn workspaces, payment modules |
| saleor/saleor | BSD-3-Clause | Django and GraphQL, payments |
| supertokens/supertokens-core | non-standard (Apache-2.0) | Java on Gradle |
| logto-io/logto | non-standard (MPL-2.0) | pnpm workspace, one connector per provider |
| goauthentik/authentik | non-standard (MIT, with commercial parts) | Django, Go, and TypeScript in one repository |
| zitadel/zitadel | AGPL-3.0 | Go and Angular |
| caronc/apprise | non-standard (BSD-2-Clause) | Python: one file per notification service |
| activepieces/activepieces | non-standard (MIT, with commercial parts) | Nx, hundreds of packages, one per service |
| BerriAI/litellm | non-standard (MIT, with commercial parts) | Python, every model provider |
| vercel/ai | non-standard (Apache-2.0) | pnpm workspace, one package per provider |
| vectordotdev/vector | non-standard (MPL-2.0) | Rust, one sink per service |
| anymail/django-anymail | BSD-3-Clause | Django, every mail provider |
| knadh/listmonk | AGPL-3.0 | Go and Vue; SMTP and S3 |
| temporalio/samples-go | non-standard (MIT) | Temporal from Go |
| temporalio/samples-typescript | non-standard (MIT) | Temporal, many npm units |
| temporalio/samples-java | non-standard (MIT) | Temporal from Java, Gradle |
| Unleash/unleash | AGPL-3.0 | Node and React, feature flags |
| langfuse/langfuse | non-standard (MIT, with commercial parts) | Next.js; ClickHouse, Redis, S3 |
| growthbook/growthbook | non-standard (MIT, with commercial parts) | Node, Next.js, and Python |
| eclipse-mosquitto/mosquitto | non-standard (EPL-2.0 or EDL-1.0) | C on CMake and Make, MQTT |
| Infisical/infisical | non-standard (MIT, with commercial parts) | Node and React, cloud integrations |

## Registry gaps found

Searching the registry by name and ID for the services these projects use, against `develop` on 25 November 2026 (`stack-analyser` 1.27.6-daodan.5). Recognition rules live in the fork: a gap is closed with a rule there, not in `daodan/data/`.

- **Missing entry:** Plaid, Mollie, Svix, Ably, Mux, imgix, UploadThing, Trigger.dev, GrowthBook, Doppler, Descope, Auth.js (NextAuth), Lucia, LangSmith, LiteLLM, Azure Service Bus, MQTT and Mosquitto, ZeroMQ, ActiveMQ outside AWS, SeaweedFS, Mastodon, OpenStreetMap, OpenWeather, Medusa, Saleor, Kill Bill, MassTransit, rclone, Apprise, listmonk, Activepieces.
- **`support: none`** (entry without a fork rule): Temporal, Langfuse, Unleash, Hasura, Zitadel, authentik, Authelia, Casdoor, Dex, Dify, Redpanda, EMQX, Grafana Loki, Ceph, Azure Event Hubs, Vector, Argo.

## Discarded

Not found on deps.dev, so existence unverified: litestar-org/litestar-fullstack, trungvose/jira-clone-angular, joreilly/Confetti, dani-garcia/vaultwarden, oracle-samples/db-sample-schemas, aws-samples/retail-store-sample-app, aws-samples/aws-serverless-shopping-cart, ivangfr/springboot-react-keycloak, auth0-samples/auth0-python-web-app, auth0-samples/auth0-aspnetcore-mvc-samples, auth0-samples/auth0-vue-samples, auth0-samples/auth0-spring-security5-api-sample, stripe-samples/accept-a-payment, ixartz/SaaS-Boilerplate, vercel/ai-chatbot, vercel/next-forge, vercel/platforms, Azure-Samples/todo-nodejs-mongo, twilio-labs/function-templates, Shopify/hydrogen, contentful/the-example-app.nodejs.
