# Nx Examples (`nx-examples`)

Written by `python tests/references/case_pages.py` from the references in `examples/nx-examples/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/nrwl/nx-examples |
| commit | 5be502c280a451cf73b790da688442cf755cd372 |
| licence | MIT |
| why | Official Nx monorepo showcase combining an Angular products storefront, a React + Rsbuild shopping cart micro-frontend, an ASP.NET Core 10 Minimal API emitting build-time OpenAPI for TypeScript codegen, 13 shared workspace libraries (NgRx/React state, Web Components, assets, styles), Cypress E2E suites, CircleCI with Nx Cloud distributed task execution, and Netlify deployment. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 38 |
| flows | 11 |
| flow steps | 65 |
| modules | 19 |
| entry points | 29 |
| routes joined to callers | 8 |
| external calls | 5 |
| stores | 4 |
| declared commands | 45 |
| proposed commands | 3 |
| environment variables | 6 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Nx Examples | altro |  |  |  | Nx monorepo e-commerce showcase (Nx Store) combining an Angular products storefront, a React and Rsbuild shopping cart app, an ASP.NET Core 10 products API with OpenAPI TypeScript code generation, shared state and Web Component libraries, Cypress E2E suites, and CircleCI/Nx Cloud/Netlify automation. | apps, libs, tools, .circleci, .nx, nx.json, package.json, mise.toml, .node-version, .yarnrc.yml, tsconfig.base.json, tsconfig.json, jest.config.ts, jest.preset.js, eslint.config.mjs | `[{"at": "package.json:2", "has": "\"name\": \"nx-example\""}, {"at": "nx.json:79", "has": "\"defaultProject\": \"products\""}]` |  |  |  |  |  |  |
| Shopper | attore | external |  |  | End user browsing the book catalog, opening product details, and adjusting quantities in the shopping cart. |  | `[{"at": "libs/products/home-page/src/lib/home-page/home-page.component.html:4", "has": "[routerLink]=\"['/product', product.id]\""}, {"at": "libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx:113", "has": "dispatch(new SetQuantity(item.productId, +event.target.value));"}]` | libs/products/home-page/src/lib/home-page/home-page.component.html:4, libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx:110 |  |  |  |  |  |
| Developer | attore | external |  |  | Engineer running Nx build, test, serve, E2E, OpenAPI codegen, and deployment commands or pushing changes to CI. |  | `[{"at": "package.json:12", "has": "\"start\": \"nx serve\""}, {"at": "libs/shared/product/types/src/index.ts:2", "has": "Run `nx codegen shared-product-types`"}]` | package.json:12, libs/shared/product/types/src/index.ts:2 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser hosting the Angular Products storefront and React Cart micro-frontend as well as Cypress E2E runs. |  | `[{"at": "apps/products/src/main.ts:11", "has": "platformBrowserDynamic()"}, {"at": "apps/cart/rsbuild.config.ts:45", "has": "target: 'web'"}]` | apps/products/src/index.html:1, apps/cart/src/index.html:1, apps/cart/rsbuild.config.ts:45 |  |  |  |  |  |
| Developer workstation | dispositivo | external |  |  | Local or CI machine running Node.js, Yarn Berry, .NET 10 SDK, Nx CLI, Jest, Cypress, and deployment tooling. |  | `[{"at": "mise.toml:8", "has": "dotnet = \"10\""}, {"at": ".node-version:1", "has": "26.13.0"}]` | mise.toml:1, .node-version:1 |  |  |  |  |  |
| Netlify | servizio o API | external |  |  | Hosts the separate nrwl-nx-examples-products and nrwl-nx-examples-cart static bundles and routes cross-app URLs via _redirects. |  | `[{"at": "tools/scripts/deploy.ts:26", "has": "const deployResult = await netlifyClient.deploy(site.id, outDir);"}, {"at": "apps/products/src/_redirects:1", "has": "/cart https://nrwl-nx-examples-cart.netlify.app/cart 301"}]` | tools/scripts/deploy.ts:3, apps/products/src/_redirects:1, apps/cart/src/_redirects:2 | netlify | provider | static site hosting and micro-frontend redirect routing | REST API deployment via netlify npm client and _redirects files |  |
| NX Cloud | servizio o API | external |  |  | Provides remote task caching (Ultracache) and distributes Nx affected tasks across linux-medium-js-dotnet agents. |  | `[{"at": "nx.json:119", "has": "\"nxCloudId\":"}, {"at": ".circleci/config.yml:22", "has": "npx nx-cloud start-ci-run --distribute-on=\"5 linux-medium-js-dotnet\""}]` | nx.json:119, .circleci/config.yml:22, .nx/workflows/agents.yaml:8 | nxcloud | provider | remote build caching and distributed CI task execution | CLI integration via nxCloudId, nx-cloud start-ci-run, and agent templates |  |
| CircleCI | servizio o API | external |  |  | Runs the main CI pipeline installing mise, Yarn dependencies, formatting/affected checks via Nx Cloud, and Netlify deployments. |  | `[{"at": ".circleci/config.yml:13", "has": "- image: cimg/node:lts-browsers"}, {"at": ".circleci/config.yml:44", "has": "yarn nx affected --base=$NX_BASE --head=$NX_HEAD -t lint,test,build,typecheck,e2e-ci --parallel 4"}]` | .circleci/config.yml:1, .circleci/config.yml:13 | circleci | provider | continuous integration runner and deployment orchestrator | YAML pipeline executed on CircleCI Docker executors |  |
| GitHub | servizio o API | external |  |  | External GitHub repository page for nrwl/nx-examples opened from the header icon. |  | `[{"at": "libs/shared/header/src/lib/header/header.element.ts:60", "has": "githubLink.href = 'https://github.com/nrwl/nx-examples';"}]` | libs/shared/header/src/lib/header/header.element.ts:60 | github | piattaforma di integrazione | source repository destination linked from the storefront header | outbound browser hyperlink |  |
| Products web application | applicazione |  | Nx Examples | Browser | Angular 21 storefront serving the book catalog home page and product detail view, lazy-loaded via Angular Router and NgRx. | apps/products, libs/products/home-page, libs/products/product-detail-page | `[{"at": "apps/products/project.json:2", "has": "\"name\": \"products\""}, {"at": "apps/products/src/app/app.module.ts:12", "has": "RouterModule.forRoot("}]` |  |  |  |  |  |  |
| Products shell and router | schermata |  | Products web application | Browser | Root Angular application shell hosting the shared header custom element, root NgRx store, lazy route definitions, and Netlify /cart redirect. | apps/products/src/app, apps/products/src/main.ts, apps/products/src/index.html, apps/products/src/_redirects, apps/products/src/environments | `[{"at": "apps/products/src/app/app.component.html:1", "has": "<nx-example-header> </nx-example-header>"}, {"at": "apps/products/src/app/app.module.ts:32", "has": "StoreModule.forRoot({})"}]` |  |  |  |  |  |  |
| Product catalog page | schermata |  | Products web application | Browser | Angular feature screen at / rendering the list of books with images, titles, prices, and links to product detail pages. | libs/products/home-page/src | `[{"at": "libs/products/home-page/src/lib/products-home-page.module.ts:18", "has": "component: HomePageComponent"}, {"at": "libs/products/home-page/src/lib/home-page/home-page.component.html:4", "has": "<a [routerLink]=\"['/product', product.id]\">"}]` |  |  |  |  |  | GET / |
| Product detail page | schermata |  | Products web application | Browser | Angular feature screen at /product/:productId displaying the selected book's image, title, and formatted price. | libs/products/product-detail-page/src | `[{"at": "libs/products/product-detail-page/src/lib/products-product-detail-page.module.ts:15", "has": "{ path: ':productId', component: ProductDetailPageComponent }"}, {"at": "libs/products/product-detail-page/src/lib/product-detail-page/product-detail-page.component.ts:27", "has": "this.store.pipe(select(getProductsState), select(getProduct, productId))"}]` |  |  |  |  |  | GET /product/:productId |
| Cart web application | applicazione |  | Nx Examples | Browser | React 18 and Rsbuild shopping cart micro-frontend serving the /cart route with interactive item quantities and totals. | apps/cart, libs/cart/cart-page | `[{"at": "apps/cart/project.json:2", "has": "\"name\": \"cart\""}, {"at": "apps/cart/rsbuild.config.ts:33", "has": "port: 4201"}]` |  |  |  |  |  |  |
| Cart shell and router | schermata |  | Cart web application | Browser | Root React application shell rendering the shared header custom element, React Router /cart route, and Netlify redirects back to Products. | apps/cart/src/app, apps/cart/src/main.tsx, apps/cart/src/index.html, apps/cart/src/_redirects, apps/cart/src/environments, apps/cart/rsbuild.config.ts | `[{"at": "apps/cart/src/app/app.tsx:12", "has": "<Route path=\"/cart\" element={<CartCartPage />} />"}, {"at": "apps/cart/src/_redirects:2", "has": "/          https://nrwl-nx-examples-products.netlify.app/ 301"}]` |  |  |  |  |  |  |
| Shopping cart page | schermata |  | Cart web application | Browser | React feature screen at /cart displaying cart items with links to /product/:id, quantity dropdowns (0-4), line costs, and total cost. | libs/cart/cart-page/src | `[{"at": "libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx:86", "has": "const [cartState, dispatch] = useReducer(cartReducer, {"}, {"at": "libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx:133", "has": "value={getTotalCost(cartState, productsState)}"}]` |  |  |  |  |  | GET /cart |
| Products API | servizio o API |  | Nx Examples | Developer workstation | ASP.NET Core 10 Minimal API exposing GET /products and a development OpenAPI endpoint, and emitting obj/ProductsApi.json at build time for TypeScript codegen. | apps/products-api | `[{"at": "apps/products-api/Program.cs:23", "has": "app.MapGet(\"/products\", () => Products.All)"}, {"at": "apps/products-api/ProductsApi.csproj:4", "has": "<TargetFramework>net10.0</TargetFramework>"}]` |  |  |  |  |  | GET /products, GET /openapi/v1.json |
| OpenAPI schema generator | funzionalità |  | Products API |  | Build-time ASP.NET Core OpenAPI document generation (Microsoft.AspNetCore.OpenApi and ApiDescription.Server) emitting obj/ProductsApi.json. | apps/products-api/ProductsApi.csproj | `[{"at": "apps/products-api/ProductsApi.csproj:11", "has": "<PackageReference Include=\"Microsoft.AspNetCore.OpenApi\" Version=\"10.0.11\" />"}, {"at": "apps/products-api/Program.cs:20", "has": "app.MapOpenApi();"}]` |  |  |  |  |  |  |
| Shared UI components and styles | funzionalità |  | Nx Examples |  | Framework-agnostic Web Components, JSX typing helper, SCSS stylesheets, and static book/icon assets shared across Angular and React apps. | libs/shared/header, libs/shared/product/ui, libs/shared/jsxify, libs/shared/styles, libs/shared/assets | `[{"at": "libs/shared/header/src/lib/header/header.element.ts:69", "has": "customElements.define('nx-example-header', HeaderElement);"}, {"at": "libs/shared/product/ui/src/lib/product-price/product-price.element.ts:39", "has": "customElements.define('nx-example-product-price', ProductPriceElement);"}]` |  |  |  |  |  |  |
| Store header bar | schermata |  | Shared UI components and styles | Browser | Custom HTML element <nx-example-header> displaying the Nx Store home link (/) and the outbound GitHub repository icon link. | libs/shared/header/src, libs/shared/header/index.scss | `[{"at": "libs/shared/header/src/lib/header/header.element.ts:47", "has": "homeLinkText.textContent = 'Nx Store';"}, {"at": "libs/shared/header/src/lib/header/header.element.ts:60", "has": "githubLink.href = 'https://github.com/nrwl/nx-examples';"}]` |  |  |  |  |  |  |
| Product price widget | schermata |  | Shared UI components and styles | Browser | Custom HTML element <nx-example-product-price> formatting integer cent prices as USD dollar strings ($100.00). | libs/shared/product/ui/src | `[{"at": "libs/shared/product/ui/src/lib/product-price/product-price.element.ts:20", "has": "return '$' + (this.value / 100).toFixed(2);"}, {"at": "libs/shared/product/ui/src/lib/product-price/product-price.element.ts:39", "has": "customElements.define('nx-example-product-price', ProductPriceElement);"}]` |  |  |  |  |  |  |
| Shared static assets and styles | funzionalità |  | Shared UI components and styles |  | Book cover images, GitHub icon, favicon, global SCSS styles, and JSXify custom element TypeScript helper. | libs/shared/assets/src, libs/shared/styles/src, libs/shared/jsxify/src | `[{"at": "libs/shared/styles/src/lib/global.scss:25", "has": "background-image: url('/assets/icons/github.png');"}, {"at": "libs/shared/jsxify/src/lib/shared-jsxify.ts:2", "has": "export type JSXify<T extends Element> = Partial<"}]` |  |  |  |  |  |  |
| Shared product and cart state | funzionalità |  | Nx Examples |  | In-memory client state reducers, selectors, NgRx feature modules, and static book catalog consumed by both Angular and React apps. | libs/shared/product/data, libs/shared/product/state, libs/shared/cart/state | `[{"at": "libs/shared/product/state/src/lib/+state/products.reducer.ts:6", "has": "export const PRODUCTS_FEATURE_KEY = 'products';"}, {"at": "libs/shared/cart/state/src/lib/+state/cart.reducer.ts:3", "has": "export const CART_FEATURE_KEY = 'cart';"}]` |  |  |  |  |  |  |
| Product catalog data | funzionalità |  | Shared product and cart state |  | Static TypeScript array of five A Song of Ice and Fire book products (and mock test products) typed against the generated Product contract. | libs/shared/product/data/src | `[{"at": "libs/shared/product/data/src/lib/shared-product-data.ts:3", "has": "export const products: Product[] = ["}, {"at": "libs/shared/product/data/src/lib/product-data.mock.ts:1", "has": "export const mockProducts = ["}]` |  |  |  |  |  |  |
| Products store | funzionalità |  | Shared product and cart state |  | Products reducer, selectors (getProducts, getProduct), and NgRx SharedProductStateModule providing catalog state to Angular and React. | libs/shared/product/state/src | `[{"at": "libs/shared/product/state/src/lib/+state/products.selectors.ts:3", "has": "export const getProducts = ({ products }: ProductsState) => products;"}, {"at": "libs/shared/product/state/src/lib/shared-product-state.module.ts:15", "has": "StoreModule.forFeature(PRODUCTS_FEATURE_KEY, productsReducer"}]` |  |  |  |  |  |  |
| Cart store | funzionalità |  | Shared product and cart state |  | Cart reducer handling SetQuantity actions, item/total cost selectors, and NgRx SharedCartStateModule (with /react entrypoint). | libs/shared/cart/state/src | `[{"at": "libs/shared/cart/state/src/lib/+state/cart.reducer.ts:24", "has": "case CartActionTypes.SetQuantity: {"}, {"at": "libs/shared/cart/state/src/lib/+state/cart.selectors.ts:12", "has": "export function getTotalCost(state: CartState, productsState: ProductsState)"}]` |  |  |  |  |  |  |
| Product | entità |  | Shared product and cart state | Products store, Products API | Book product record (id, name, price in cents, optional image path) defined in C# and generated into TypeScript for frontend state. | apps/products-api/Program.cs::Product, libs/shared/product/types/src/index.ts, libs/shared/product/data/src/lib/shared-product-data.ts, store:products_state/products | `[{"at": "apps/products-api/Program.cs:31", "has": "public record Product("}, {"at": "libs/shared/product/data/src/lib/shared-product-data.ts:3", "has": "export const products: Product[] = ["}]` |  |  |  |  |  |  |
| Cart item | entità |  | Shared product and cart state | Cart store | Transient in-memory shopping cart line item pairing a productId with a selected quantity. | libs/shared/cart/state/src/lib/+state/cart.reducer.ts::CartItem, store:cart_state/items | `[{"at": "libs/shared/cart/state/src/lib/+state/cart.reducer.ts:5", "has": "export interface CartItem {"}, {"at": "libs/shared/cart/state/src/lib/+state/cart.reducer.ts:11", "has": "items: CartItem[];"}]` |  |  |  |  |  |  |
| OpenAPI contract codegen | funzionalità |  | Nx Examples | Developer workstation | Nx codegen target running @hey-api/openapi-ts to generate TypeScript types in src/generated from apps/products-api/obj/ProductsApi.json. | libs/shared/product/types | `[{"at": "libs/shared/product/types/package.json:14", "has": "openapi-ts -i ../../../../apps/products-api/obj/ProductsApi.json -o src/generated -p @hey-api/typescript"}, {"at": "libs/shared/product/types/src/index.ts:4", "has": "export * from './generated';"}]` |  |  |  |  |  |  |
| E2E test suites | funzionalità |  | Nx Examples | Browser, Developer workstation | Cypress end-to-end test projects and shared DOM helpers verifying the Products and Cart web applications. | apps/products-e2e, apps/cart-e2e, libs/shared/e2e-utils | `[{"at": "apps/products-e2e/cypress.config.ts:8", "has": "default: 'nx serve products'"}, {"at": "apps/cart-e2e/cypress.config.ts:8", "has": "default: 'nx serve cart'"}]` |  |  |  |  |  |  |
| Products Cypress suite | funzionalità |  | E2E test suites | Browser | Cypress E2E tests visiting http://localhost:4200 to verify the header, five product items, and navigation to /product/1. | apps/products-e2e/src, apps/products-e2e/cypress.config.ts | `[{"at": "apps/products-e2e/cypress.config.ts:15", "has": "baseUrl: 'http://localhost:4200'"}, {"at": "apps/products-e2e/src/e2e/app.cy.ts:19", "has": "cy.url().should('include', '/product/1');"}]` |  |  |  |  |  |  |
| Cart Cypress suite | funzionalità |  | E2E test suites | Browser | Cypress E2E tests visiting http://localhost:4201/cart to verify the header, five cart items, initial $500.00 total, and $700.00 updated total. | apps/cart-e2e/src, apps/cart-e2e/cypress.config.ts | `[{"at": "apps/cart-e2e/cypress.config.ts:15", "has": "baseUrl: 'http://localhost:4201'"}, {"at": "apps/cart-e2e/src/e2e/app.cy.ts:26", "has": ".contains('$700.00');"}]` |  |  |  |  |  |  |
| Shared E2E helpers | funzionalità |  | E2E test suites |  | Shared Cypress selector helper getHeader() querying <nx-example-header>. | libs/shared/e2e-utils/src | `[{"at": "libs/shared/e2e-utils/src/lib/shared-e2e-utils.ts:1", "has": "export const getHeader = () => cy.get('nx-example-header');"}]` |  |  |  |  |  |  |
| Workspace orchestration and CI | funzionalità |  | Nx Examples | Developer workstation | Nx plugin graph, target dependency orchestration, mise toolchain pinning, CircleCI pipeline, Nx Cloud agent configs, and Netlify deployment tooling. | nx.json, package.json, .circleci, .nx, mise.toml, .node-version, .yarnrc.yml, tools, jest.config.ts, jest.preset.js, eslint.config.mjs, tsconfig.base.json, tsconfig.json | `[{"at": "nx.json:92", "has": "\"build\": {"}, {"at": "nx.json:166", "has": "\"@nx/dotnet\""}]` |  |  |  |  |  |  |
| CircleCI pipeline | funzionalità |  | Workspace orchestration and CI |  | CircleCI main job configuring mise, Corepack, Yarn install, Nx Cloud distributed run, affected checks, dotnet restore, and Netlify deploy. | .circleci/config.yml | `[{"at": ".circleci/config.yml:44", "has": "yarn nx affected --base=$NX_BASE --head=$NX_HEAD -t lint,test,build,typecheck,e2e-ci --parallel 4"}, {"at": ".circleci/config.yml:54", "has": "yarn nx affected --base=$NX_BASE --head=$NX_HEAD -t deploy --no-agents"}]` |  |  |  |  |  |  |
| Nx Cloud agent templates | funzionalità |  | Workspace orchestration and CI |  | Custom linux-medium-js-dotnet Nx Cloud agent launch template (with mise, .NET 10, Cypress cache, shared Xvfb :99) and Ultracache exclusion rules. | .nx/workflows/agents.yaml, .nx/workflows/ultracache-config.yaml | `[{"at": ".nx/workflows/agents.yaml:9", "has": "linux-medium-js-dotnet:"}, {"at": ".nx/workflows/ultracache-config.yaml:1", "has": "task-exclusions:"}]` |  |  |  |  |  |  |
| Netlify deploy script | funzionalità |  | Workspace orchestration and CI |  | TypeScript CLI script uploading built dist/apps/products or dist/apps/cart folders to Netlify using NETLIFY_AUTH_TOKEN. | tools/scripts/deploy.ts, tools/tsconfig.tools.json | `[{"at": "tools/scripts/deploy.ts:20", "has": "const sites = await netlifyClient.listSites();"}, {"at": "tools/scripts/deploy.ts:26", "has": "const deployResult = await netlifyClient.deploy(site.id, outDir);"}]` |  |  |  |  |  |  |
| Build and codegen artifacts | filesystem |  | Nx Examples | Developer workstation | Disk artifacts written and read during builds, OpenAPI codegen, and deploys: apps/products-api/obj/ProductsApi.json, libs/shared/product/types/src/generated, dist/apps/products, dist/apps/cart, and dist/last-deploy.txt. | apps/products/project.json, apps/cart/project.json, libs/shared/product/types/package.json | `[{"at": "libs/shared/product/types/package.json:41", "has": "\"{projectRoot}/src/generated\""}, {"at": "apps/products/project.json:30", "has": "\"base\": \"dist/apps/products\""}, {"at": ".circleci/config.yml:55", "has": "git rev-parse HEAD > dist/last-deploy.txt"}]` |  |  |  |  |  |  |

## 4. Flows

### Product catalog browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shopper, Products shell and router, Store header bar, Product catalog page, Products store, Product catalog data, Product, Product price widget |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Products shell and router | Browser opens / in Products web application |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Product catalog page | List of five books rendered with cover images, titles, and formatted USD prices |
| shown value | Store header bar | Nx Store title link and GitHub repository link rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shopper | Products shell and router | HTTP navigation to / | attiva | apps/products/src/app/app.module.ts:15 | path: '' |
| 2 | Products shell and router | Store header bar | custom element render of Nx Store header | chiama | apps/products/src/app/app.component.html:1 | <nx-example-header> </nx-example-header> |
| 3 | Products shell and router | Product catalog page | lazy-loaded route activation for / | chiama | apps/products/src/app/app.module.ts:18 | import('@nx-example/products-home-page') |
| 4 | Product catalog data | Products store | initial book list seeding NgRx feature state | legge | libs/shared/product/state/src/lib/+state/products.reducer.ts:17 | products: products |
| 5 | Product | Products store | product records stored under products feature key | legge | libs/shared/product/state/src/lib/+state/products.selectors.ts:3 | export const getProducts = ({ products }: ProductsState) => products; |
| 6 | Products store | Product catalog page | Observable<Product[]> selected via getProducts | legge | libs/products/home-page/src/lib/home-page/home-page.component.ts:25 | select(getProducts) |
| 7 | Product catalog page | Product price widget | product.price in cents for formatted display | chiama | libs/products/home-page/src/lib/home-page/home-page.component.html:10 | <nx-example-product-price |

### Product detail inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shopper, Product catalog page, Products shell and router, Product detail page, Products store, Product, Product price widget |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Product catalog page | Click on a product anchor navigating to /product/:productId |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Product detail page | Selected book cover, heading, and formatted price rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shopper | Product catalog page | click on a book card link | attiva | libs/products/home-page/src/lib/home-page/home-page.component.html:4 | <a [routerLink]="['/product', product.id]"> |
| 2 | Product catalog page | Products shell and router | Angular router navigation to /product/:productId | chiama | apps/products/src/app/app.module.ts:23 | path: 'product' |
| 3 | Products shell and router | Product detail page | lazy-loaded route activation with productId param | chiama | apps/products/src/app/app.module.ts:25 | import('@nx-example/products-product-detail-page') |
| 4 | Product | Products store | product lookup by productId | legge | libs/shared/product/state/src/lib/+state/products.selectors.ts:5 | export const getProduct = ({ products }: ProductsState, productId: string) => |
| 5 | Products store | Product detail page | selected Product observable | legge | libs/products/product-detail-page/src/lib/product-detail-page/product-detail-page.component.ts:27 | this.store.pipe(select(getProductsState), select(getProduct, productId)) |
| 6 | Product detail page | Product price widget | product.price in cents | chiama | libs/products/product-detail-page/src/lib/product-detail-page/product-detail-page.component.html:10 | <nx-example-product-price |

### Shopping cart quantity update and total calculation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shopper, Cart shell and router, Store header bar, Shopping cart page, Products store, Cart store, Cart item, Product price widget |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Cart shell and router | Browser opens /cart in Cart web application |
| controllo dell'interfaccia | Shopping cart page | User changes the quantity <select> control on a cart row |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cart item | In-memory CartState item quantity updated |
| shown value | Product price widget | Updated line item cost and cart total rendered in USD |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shopper | Cart shell and router | HTTP navigation to /cart | attiva | apps/cart/src/app/app.tsx:12 | <Route path="/cart" element={<CartCartPage />} /> |
| 2 | Cart shell and router | Store header bar | custom element render of Nx Store header | chiama | apps/cart/src/app/app.tsx:10 | <nx-example-header /> |
| 3 | Cart shell and router | Shopping cart page | React Router renders CartCartPage | chiama | apps/cart/src/app/app.tsx:12 | element={<CartCartPage />} |
| 4 | Products store | Shopping cart page | catalog products from productsReducer initial state | legge | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx:84 | const [productsState] = useReducer(productsReducer, initialState); |
| 5 | Shopper | Shopping cart page | quantity dropdown change (0 to 4) | attiva | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx:112 | onChange={(event) => { |
| 6 | Shopping cart page | Cart store | SetQuantity(productId, quantity) action dispatched | chiama | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx:113 | dispatch(new SetQuantity(item.productId, +event.target.value)); |
| 7 | Cart store | Cart item | updated item quantity in React reducer state | scrive | libs/shared/cart/state/src/lib/+state/cart.reducer.ts:34 | quantity: action.quantity |
| 8 | Products store | Cart store | unit product price looked up by productId | legge | libs/shared/cart/state/src/lib/+state/cart.selectors.ts:9 | return getProduct(productsState, item.productId).price * item.quantity; |
| 9 | Cart item | Cart store | cart items summed by getTotalCost | legge | libs/shared/cart/state/src/lib/+state/cart.selectors.ts:12 | export function getTotalCost(state: CartState, productsState: ProductsState) |
| 10 | Cart store | Shopping cart page | recomputed line cost and total cost in cents | legge | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx:133 | value={getTotalCost(cartState, productsState)} |
| 11 | Shopping cart page | Product price widget | item unit price, line subtotal, and cart total in cents | chiama | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx:132 | <nx-example-product-price |

### Cross-app micro-frontend redirect routing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Shopper, Shopping cart page, Cart shell and router, Netlify, Products shell and router |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shopping cart page | Click on product link or header home link pointing to / or /product/:id |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Products shell and router | Browser redirected to the Products micro-frontend hosted on Netlify |
| shown value | Cart shell and router | Browser redirected from Products /cart to the Cart micro-frontend hosted on Netlify |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shopper | Shopping cart page | click on product link /product/:productId inside Cart app | attiva | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx:102 | <a href={`/product/${item.productId}`} className="title"> |
| 2 | Shopping cart page | Cart shell and router | full-page browser request outside /cart/* | chiama | apps/cart/src/_redirects:3 | *          https://nrwl-nx-examples-products.netlify.app/:splat 301 |
| 3 | Cart shell and router | Netlify | 301 redirect rule forwarding non-cart paths to products site | trasferisce | apps/cart/src/_redirects:2 | /          https://nrwl-nx-examples-products.netlify.app/ 301 |
| 4 | Netlify | Products shell and router | redirected browser load on nrwl-nx-examples-products.netlify.app | chiama | apps/products/src/_redirects:2 | /*    /index.html   200 |
| 5 | Products shell and router | Netlify | 301 redirect rule forwarding /cart to cart site | trasferisce | apps/products/src/_redirects:1 | /cart https://nrwl-nx-examples-cart.netlify.app/cart 301 |
| 6 | Netlify | Cart shell and router | redirected browser load on nrwl-nx-examples-cart.netlify.app/cart | chiama | apps/cart/src/_redirects:1 | /cart/*    /index.html   200 |

### External GitHub repository navigation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Shopper, Store header bar, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Store header bar | Click on GitHub repository anchor in <nx-example-header> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | GitHub | Browser opens the nrwl/nx-examples repository on GitHub |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shopper | Store header bar | click on GitHub icon in header bar | attiva | libs/shared/header/src/lib/header/header.element.ts:57 | const githubLink = document.createElement('a'); |
| 2 | Store header bar | GitHub | browser navigation to https://github.com/nrwl/nx-examples | chiama | libs/shared/header/src/lib/header/header.element.ts:60 | githubLink.href = 'https://github.com/nrwl/nx-examples'; |

### Products API catalog query

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Shopper, Products API, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Products API | HTTP GET /products handled by ASP.NET Core Minimal API |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Products API | JSON array of Product records returned to the caller |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shopper | Products API | HTTP GET /products request | attiva | apps/products-api/Program.cs:23 | app.MapGet("/products", () => Products.All) |
| 2 | Product | Products API | in-memory Products.All list serialized with strict JSON numbers | legge | apps/products-api/Program.cs:39 | public static readonly IReadOnlyList<Product> All = |

### OpenAPI TypeScript contract generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, dati |
| nodes | Developer, Workspace orchestration and CI, Products API, OpenAPI schema generator, Build and codegen artifacts, OpenAPI contract codegen, Product, Product catalog data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Workspace orchestration and CI | nx codegen shared-product-types (or any build/serve/typecheck triggering ^codegen) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Build and codegen artifacts | apps/products-api/obj/ProductsApi.json and libs/shared/product/types/src/generated written on disk |
| state change | Product catalog data | TypeScript catalog compiled against C# Product schema |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Workspace orchestration and CI | nx codegen shared-product-types or build/serve invocation | attiva | nx.json:93 | "dependsOn": ["...", "^codegen"] |
| 2 | Workspace orchestration and CI | Products API | upstream ^build dependency triggers dotnet build on ProductsApi | chiama | libs/shared/product/types/package.json:26 | "ProductsApi" |
| 3 | Products API | OpenAPI schema generator | ASP.NET Core OpenAPI document build step | chiama | apps/products-api/ProductsApi.csproj:12 | <PackageReference Include="Microsoft.Extensions.ApiDescription.Server" |
| 4 | OpenAPI schema generator | Build and codegen artifacts | OpenAPI schema written to apps/products-api/obj/ProductsApi.json | scrive | libs/shared/product/types/package.json:35 | "dependentTasksOutputFiles": "**/obj/ProductsApi.json" |
| 5 | Build and codegen artifacts | OpenAPI contract codegen | ProductsApi.json OpenAPI specification input | legge | libs/shared/product/types/package.json:14 | openapi-ts -i ../../../../apps/products-api/obj/ProductsApi.json -o src/generated -p @hey-api/typescript |
| 6 | OpenAPI contract codegen | Build and codegen artifacts | generated TypeScript interfaces in libs/shared/product/types/src/generated | scrive | libs/shared/product/types/package.json:41 | "{projectRoot}/src/generated" |
| 7 | OpenAPI contract codegen | Product | re-exported TypeScript Product type matching C# Product record | stessa informazione | libs/shared/product/types/src/index.ts:4 | export * from './generated'; |
| 8 | Product | Product catalog data | Product interface imported to type static catalog entries | legge | libs/shared/product/data/src/lib/shared-product-data.ts:1 | import { Product } from '@nx-example/shared-product-types'; |

### Products E2E browser verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Products Cypress suite, Shared E2E helpers, Products web application, Store header bar, Product catalog page, Product detail page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Products Cypress suite | Cypress E2E run against http://localhost:4200 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Product detail page | Header, catalog list, and /product/1 route verified in browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Products Cypress suite | nx e2e products-e2e invocation | attiva | apps/products-e2e/cypress.config.ts:8 | default: 'nx serve products' |
| 2 | Products Cypress suite | Products web application | starts dev server on port 4200 and visits / | chiama | apps/products-e2e/cypress.config.ts:15 | baseUrl: 'http://localhost:4200' |
| 3 | Products Cypress suite | Shared E2E helpers | calls getHeader() selector | chiama | apps/products-e2e/src/e2e/app.cy.ts:9 | getHeader().should('exist'); |
| 4 | Shared E2E helpers | Store header bar | queries <nx-example-header> in DOM | chiama | libs/shared/e2e-utils/src/lib/shared-e2e-utils.ts:1 | export const getHeader = () => cy.get('nx-example-header'); |
| 5 | Products Cypress suite | Product catalog page | asserts 5 product items and clicks first book link | chiama | apps/products-e2e/src/e2e/app.cy.ts:17 | getPage().get('li a').first().click(); |
| 6 | Product catalog page | Product detail page | navigates browser URL to /product/1 | chiama | apps/products-e2e/src/e2e/app.cy.ts:19 | cy.url().should('include', '/product/1'); |

### Cart E2E browser verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Cart Cypress suite, Shared E2E helpers, Cart web application, Store header bar, Shopping cart page, Product price widget |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Cart Cypress suite | Cypress E2E run against http://localhost:4201/cart |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Product price widget | Cart item count, initial $500.00 total, and updated $700.00 total verified |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Cart Cypress suite | nx e2e cart-e2e invocation | attiva | apps/cart-e2e/cypress.config.ts:8 | default: 'nx serve cart' |
| 2 | Cart Cypress suite | Cart web application | starts Rsbuild dev server on port 4201 and visits /cart | chiama | apps/cart-e2e/cypress.config.ts:15 | baseUrl: 'http://localhost:4201' |
| 3 | Cart Cypress suite | Shared E2E helpers | calls getHeader() selector | chiama | apps/cart-e2e/src/e2e/app.cy.ts:9 | getHeader().should('exist'); |
| 4 | Shared E2E helpers | Store header bar | queries <nx-example-header> in DOM | chiama | libs/shared/e2e-utils/src/lib/shared-e2e-utils.ts:1 | export const getHeader = () => cy.get('nx-example-header'); |
| 5 | Cart Cypress suite | Shopping cart page | selects quantity 3 on first cart item | chiama | apps/cart-e2e/src/e2e/app.cy.ts:23 | getPage().get('li select').first().select('3'); |
| 6 | Shopping cart page | Product price widget | asserts updated total $700.00 rendered in last price widget | chiama | apps/cart-e2e/src/e2e/app.cy.ts:26 | .contains('$700.00'); |

### Distributed CI verification on CircleCI and NX Cloud

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Developer, CircleCI, CircleCI pipeline, NX Cloud, Nx Cloud agent templates, Workspace orchestration and CI, Products API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CircleCI pipeline | CircleCI ci workflow triggered on repository push or PR |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Workspace orchestration and CI | Affected lint, unit tests, builds, typechecks, and Cypress e2e-ci suites verified and cached in NX Cloud |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CircleCI | git push triggering ci workflow | attiva | .circleci/config.yml:64 | ci: |
| 2 | CircleCI | CircleCI pipeline | executes main job in cimg/node:lts-browsers container | chiama | .circleci/config.yml:11 | main: |
| 3 | CircleCI pipeline | NX Cloud | starts distributed CI run requesting 5 linux-medium-js-dotnet agents | chiama | .circleci/config.yml:22 | npx nx-cloud start-ci-run --distribute-on="5 linux-medium-js-dotnet" |
| 4 | NX Cloud | Nx Cloud agent templates | provisions agents with mise Node/.NET toolchain and shared Xvfb :99 | chiama | .nx/workflows/agents.yaml:9 | linux-medium-js-dotnet: |
| 5 | Nx Cloud agent templates | Products API | restores NuGet packages for ProductsApi.csproj | chiama | .nx/workflows/agents.yaml:67 | dotnet restore apps/products-api/ProductsApi.csproj |
| 6 | CircleCI pipeline | Workspace orchestration and CI | runs nx format:check and nx affected -t lint,test,build,typecheck,e2e-ci | chiama | .circleci/config.yml:44 | yarn nx affected --base=$NX_BASE --head=$NX_HEAD -t lint,test,build,typecheck,e2e-ci --parallel 4 |

### Static micro-frontend deployment to Netlify

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | CircleCI pipeline, Workspace orchestration and CI, Build and codegen artifacts, Netlify deploy script, Netlify |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CircleCI pipeline | yarn nx affected --base=$NX_BASE --head=$NX_HEAD -t deploy --no-agents |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Netlify | Updated Products and Cart static sites published to Netlify |
| state change | Build and codegen artifacts | dist/last-deploy.txt updated with deployed git HEAD SHA |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CircleCI pipeline | Workspace orchestration and CI | runs nx affected -t deploy --no-agents after restoring .NET project | chiama | .circleci/config.yml:54 | yarn nx affected --base=$NX_BASE --head=$NX_HEAD -t deploy --no-agents |
| 2 | Workspace orchestration and CI | Netlify deploy script | invokes deploy.ts with --siteName and --outputPath for products and cart | chiama | apps/products/project.json:110 | npx ts-node --project tools/tsconfig.tools.json tools/scripts/deploy --siteName nrwl-nx-examples-products --outputPath dist/apps/products |
| 3 | Build and codegen artifacts | Netlify deploy script | built dist/apps/products and dist/apps/cart static output folders | legge | tools/scripts/deploy.ts:14 | if (!existsSync(outDir)) { |
| 4 | Netlify deploy script | Netlify | site lookup and bundle upload authenticated via NETLIFY_AUTH_TOKEN | chiama | tools/scripts/deploy.ts:26 | const deployResult = await netlifyClient.deploy(site.id, outDir); |
| 5 | CircleCI pipeline | Build and codegen artifacts | records deployed commit SHA to dist/last-deploy.txt for CircleCI cache | scrive | .circleci/config.yml:55 | git rev-parse HEAD > dist/last-deploy.txt |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| npm-package | apps/products | apps/products/package.json |
| npm-package | apps/products-e2e | apps/products-e2e/package.json |
| npm-package | apps/cart | apps/cart/package.json |
| npm-package | apps/cart-e2e | apps/cart-e2e/package.json |
| dotnet-project | apps/products-api | apps/products-api/ProductsApi.csproj |
| npm-package | libs/cart/cart-page | libs/cart/cart-page/package.json |
| npm-package | libs/products/home-page | libs/products/home-page/package.json |
| npm-package | libs/products/product-detail-page | libs/products/product-detail-page/package.json |
| npm-package | libs/shared/assets | libs/shared/assets/package.json |
| npm-package | libs/shared/cart/state | libs/shared/cart/state/package.json |
| npm-package | libs/shared/e2e-utils | libs/shared/e2e-utils/package.json |
| npm-package | libs/shared/header | libs/shared/header/package.json |
| npm-package | libs/shared/jsxify | libs/shared/jsxify/package.json |
| npm-package | libs/shared/product/data | libs/shared/product/data/package.json |
| npm-package | libs/shared/product/state | libs/shared/product/state/package.json |
| npm-package | libs/shared/product/types | libs/shared/product/types/package.json |
| npm-package | libs/shared/product/ui | libs/shared/product/ui/package.json |
| npm-package | libs/shared/styles | libs/shared/styles/package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nx-example | . | yarn | package.json | yarn.lock | typescript, javascript, json, yaml, toml, markdown | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}, {"tool": "dotnet", "version": "10", "declared_in": "mise.toml"}, {"tool": "corepack", "version": "latest", "declared_in": "mise.toml"}]` | nodejs, yarn, nx, nx-cloud, typescript, jest, cypress, eslint, prettier, angular, ngrx, react, rsbuild, webpack, swc, emotion, rxjs, sass, netlify, circleci, mise, dotnet | `{"command": "nx serve", "declared_in": "package.json:12", "port": 4200}` | `{"command": "nx test", "declared_in": "package.json:14", "runner": "jest", "source": "project"}` |
| @nx-example/products | apps/products | yarn | apps/products/package.json | yarn.lock | typescript, html, scss, javascript, json | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | angular, angular-router, ngrx, rxjs, zone.js, typescript, scss, jest, jest-preset-angular, eslint, nx, netlify | `{"command": "nx serve products", "declared_in": "apps/products-e2e/cypress.config.ts:8", "port": 4200}` | `{"command": "nx test products", "declared_in": "apps/products/jest.config.ts:16", "runner": "jest", "source": "project"}` |
| @nx-example/products-e2e | apps/products-e2e | yarn | apps/products-e2e/package.json | yarn.lock | typescript, javascript, json | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | cypress, typescript, eslint, nx |  | `{"command": "nx e2e products-e2e", "declared_in": "apps/products-e2e/cypress.config.ts:4", "runner": "cypress", "source": "project"}` |
| @nx-example/cart | apps/cart | yarn | apps/cart/package.json | yarn.lock | typescript, tsx, html, javascript, json | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | react, react-router, rsbuild, sass, typescript, jest, swc, testing-library, eslint, nx, netlify | `{"command": "nx serve cart", "declared_in": "apps/cart-e2e/cypress.config.ts:8", "port": 4201}` | `{"command": "nx test cart", "declared_in": "apps/cart/jest.config.ts:17", "runner": "jest", "source": "project"}` |
| @nx-example/cart-e2e | apps/cart-e2e | yarn | apps/cart-e2e/package.json | yarn.lock | typescript, javascript, json | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | cypress, typescript, eslint, nx |  | `{"command": "nx e2e cart-e2e", "declared_in": "apps/cart-e2e/cypress.config.ts:4", "runner": "cypress", "source": "project"}` |
| ProductsApi | apps/products-api | dotnet | apps/products-api/ProductsApi.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "10", "declared_in": "mise.toml"}, {"tool": "dotnet", "version": "net10.0", "declared_in": "apps/products-api/ProductsApi.csproj"}]` | dotnet, aspnet-core, minimal-api, openapi, nx |  |  |
| @nx-example/cart-cart-page | libs/cart/cart-page | yarn | libs/cart/cart-page/package.json | yarn.lock | typescript, tsx, javascript, json, markdown | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | react, emotion, typescript, jest, swc, testing-library, eslint, nx |  | `{"command": "nx test cart-cart-page", "declared_in": "libs/cart/cart-page/jest.config.ts:18", "runner": "jest", "source": "project"}` |
| @nx-example/products-home-page | libs/products/home-page | yarn | libs/products/home-page/package.json | yarn.lock | typescript, html, scss, javascript, json, markdown | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | angular, angular-router, ngrx, rxjs, typescript, scss, jest, jest-preset-angular, eslint, nx |  | `{"command": "nx test products-home-page", "declared_in": "libs/products/home-page/jest.config.ts:6", "runner": "jest", "source": "project"}` |
| @nx-example/products-product-detail-page | libs/products/product-detail-page | yarn | libs/products/product-detail-page/package.json | yarn.lock | typescript, html, scss, javascript, json, markdown | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | angular, angular-router, ngrx, rxjs, typescript, scss, jest, jest-preset-angular, eslint, nx |  | `{"command": "nx test products-product-detail-page", "declared_in": "libs/products/product-detail-page/jest.config.ts:6", "runner": "jest", "source": "project"}` |
| @nx-example/shared-assets | libs/shared/assets | yarn | libs/shared/assets/package.json | yarn.lock | json, markdown | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | nx |  |  |
| @nx-example/shared-cart-state | libs/shared/cart/state | yarn | libs/shared/cart/state/package.json | yarn.lock | typescript, javascript, json, markdown | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | angular, ngrx, react, typescript, jest, jest-preset-angular, eslint, nx |  | `{"command": "nx test shared-cart-state", "declared_in": "libs/shared/cart/state/jest.config.ts:6", "runner": "jest", "source": "project"}` |
| @nx-example/shared-e2e-utils | libs/shared/e2e-utils | yarn | libs/shared/e2e-utils/package.json | yarn.lock | typescript, javascript, json, markdown | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | cypress, typescript, eslint, nx |  |  |
| @nx-example/shared-header | libs/shared/header | yarn | libs/shared/header/package.json | yarn.lock | typescript, scss, javascript, json, markdown | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | web-components, typescript, scss, jest, swc, eslint, nx |  | `{"command": "nx test shared-header", "declared_in": "libs/shared/header/jest.config.ts:17", "runner": "jest", "source": "project"}` |
| @nx-example/shared-jsxify | libs/shared/jsxify | yarn | libs/shared/jsxify/package.json | yarn.lock | typescript, javascript, json, markdown | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | typescript, eslint, nx |  |  |
| @nx-example/shared-product-data | libs/shared/product/data | yarn | libs/shared/product/data/package.json | yarn.lock | typescript, javascript, json, markdown | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | typescript, eslint, nx |  |  |
| @nx-example/shared-product-state | libs/shared/product/state | yarn | libs/shared/product/state/package.json | yarn.lock | typescript, javascript, json, markdown | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | angular, ngrx, react, typescript, jest, jest-preset-angular, eslint, nx |  | `{"command": "nx test shared-product-state", "declared_in": "libs/shared/product/state/jest.config.ts:6", "runner": "jest", "source": "project"}` |
| @nx-example/shared-product-types | libs/shared/product/types | yarn | libs/shared/product/types/package.json | yarn.lock | typescript, javascript, json, markdown | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | typescript, openapi-ts, eslint, nx |  |  |
| @nx-example/shared-product-ui | libs/shared/product/ui | yarn | libs/shared/product/ui/package.json | yarn.lock | typescript, javascript, json, markdown | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | web-components, typescript, jest, swc, eslint, nx |  | `{"command": "nx test shared-product-ui", "declared_in": "libs/shared/product/ui/jest.config.ts:17", "runner": "jest", "source": "project"}` |
| @nx-example/shared-styles | libs/shared/styles | yarn | libs/shared/styles/package.json | yarn.lock | scss, json, markdown | `[{"tool": "node", "version": "26.13.0", "declared_in": ".node-version"}, {"tool": "yarn", "version": "4.15.0", "declared_in": "package.json"}]` | sass, nx |  |  |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| workspace-dependency | @nx-example/products | @nx-example/products-home-page | apps/products/package.json:6 |
| workspace-dependency | @nx-example/products | @nx-example/products-product-detail-page | apps/products/package.json:7 |
| workspace-dependency | @nx-example/products | @nx-example/shared-assets | apps/products/package.json:8 |
| workspace-dependency | @nx-example/products | @nx-example/shared-header | apps/products/package.json:9 |
| workspace-dependency | @nx-example/products | @nx-example/shared-styles | apps/products/package.json:10 |
| nx-implicit-dependency | @nx-example/products | @nx-example/shared-assets | apps/products/project.json:8 |
| nx-implicit-dependency | @nx-example/products | @nx-example/shared-styles | apps/products/project.json:8 |
| workspace-dependency | @nx-example/products-e2e | @nx-example/shared-e2e-utils | apps/products-e2e/package.json:6 |
| nx-implicit-dependency | @nx-example/products-e2e | @nx-example/products | apps/products-e2e/project.json:8 |
| workspace-dependency | @nx-example/cart | @nx-example/cart-cart-page | apps/cart/package.json:6 |
| workspace-dependency | @nx-example/cart | @nx-example/shared-assets | apps/cart/package.json:7 |
| workspace-dependency | @nx-example/cart | @nx-example/shared-header | apps/cart/package.json:8 |
| workspace-dependency | @nx-example/cart | @nx-example/shared-styles | apps/cart/package.json:9 |
| nx-implicit-dependency | @nx-example/cart | @nx-example/shared-assets | apps/cart/project.json:34 |
| nx-implicit-dependency | @nx-example/cart | @nx-example/shared-styles | apps/cart/project.json:34 |
| workspace-dependency | @nx-example/cart-e2e | @nx-example/shared-e2e-utils | apps/cart-e2e/package.json:6 |
| nx-implicit-dependency | @nx-example/cart-e2e | @nx-example/cart | apps/cart-e2e/project.json:8 |
| workspace-dependency | @nx-example/cart-cart-page | @nx-example/shared-cart-state | libs/cart/cart-page/package.json:14 |
| workspace-dependency | @nx-example/cart-cart-page | @nx-example/shared-product-state | libs/cart/cart-page/package.json:15 |
| workspace-dependency | @nx-example/cart-cart-page | @nx-example/shared-product-ui | libs/cart/cart-page/package.json:16 |
| workspace-dependency | @nx-example/products-home-page | @nx-example/shared-product-state | libs/products/home-page/package.json:14 |
| workspace-dependency | @nx-example/products-home-page | @nx-example/shared-product-types | libs/products/home-page/package.json:15 |
| workspace-dependency | @nx-example/products-home-page | @nx-example/shared-product-ui | libs/products/home-page/package.json:16 |
| workspace-dependency | @nx-example/products-product-detail-page | @nx-example/shared-product-state | libs/products/product-detail-page/package.json:14 |
| workspace-dependency | @nx-example/products-product-detail-page | @nx-example/shared-product-ui | libs/products/product-detail-page/package.json:15 |
| workspace-dependency | @nx-example/shared-cart-state | @nx-example/shared-product-data | libs/shared/cart/state/package.json:20 |
| workspace-dependency | @nx-example/shared-cart-state | @nx-example/shared-product-state | libs/shared/cart/state/package.json:21 |
| workspace-dependency | @nx-example/shared-header | @nx-example/shared-jsxify | libs/shared/header/package.json:14 |
| workspace-dependency | @nx-example/shared-product-data | @nx-example/shared-product-types | libs/shared/product/data/package.json:20 |
| workspace-dependency | @nx-example/shared-product-state | @nx-example/shared-product-data | libs/shared/product/state/package.json:20 |
| workspace-dependency | @nx-example/shared-product-state | @nx-example/shared-product-types | libs/shared/product/state/package.json:21 |
| nx-implicit-dependency | @nx-example/shared-product-types | ProductsApi | libs/shared/product/types/package.json:26 |
| workspace-dependency | @nx-example/shared-product-ui | @nx-example/shared-jsxify | libs/shared/product/ui/package.json:14 |

## 8. External services and projects

| type | declared_in | registry | used_by |
| --- | --- | --- | --- |
| servizio o API | package.json:119, tools/scripts/deploy.ts:3, apps/products/src/_redirects:1, apps/cart/src/_redirects:2 | netlify | tools/scripts/deploy.ts, apps/products/src/_redirects, apps/cart/src/_redirects |
| servizio o API | nx.json:119, .circleci/config.yml:22, .nx/workflows/agents.yaml:8 | nxcloud | .circleci/config.yml, .nx/workflows/agents.yaml, .nx/workflows/ultracache-config.yaml |
| servizio o API | .circleci/config.yml:1 | circleci | .circleci/config.yml |
| servizio o API | libs/shared/header/src/lib/header/header.element.ts:60 | github | libs/shared/header/src/lib/header/header.element.ts::HeaderElement |

## 9. Entry points

### route

| module | method | path | handler | at | literal |
| --- | --- | --- | --- | --- | --- |
| ProductsApi | GET | /products | apps/products-api/Program.cs::Products | apps/products-api/Program.cs:23 |  |
| ProductsApi | GET | /openapi/v1.json | apps/products-api/Program.cs | apps/products-api/Program.cs:20 | MapOpenApi |

### page

| module | route | template | rendered_by | at |
| --- | --- | --- | --- | --- |
| @nx-example/products-home-page | / | libs/products/home-page/src/lib/home-page/home-page.component.html | libs/products/home-page/src/lib/home-page/home-page.component.ts::HomePageComponent | libs/products/home-page/src/lib/products-home-page.module.ts:16 |
| @nx-example/products-product-detail-page | /product/:productId | libs/products/product-detail-page/src/lib/product-detail-page/product-detail-page.component.html | libs/products/product-detail-page/src/lib/product-detail-page/product-detail-page.component.ts::ProductDetailPageComponent | libs/products/product-detail-page/src/lib/products-product-detail-page.module.ts:15 |
| @nx-example/cart-cart-page | /cart | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx::CartCartPage | apps/cart/src/app/app.tsx:12 |

### main

| module | what | at |
| --- | --- | --- |
| @nx-example/products | Angular platformBrowserDynamic bootstrap of AppModule | apps/products/src/main.ts:11 |
| @nx-example/cart | React 18 createRoot mount of BrowserRouter and App | apps/cart/src/main.tsx:6 |
| ProductsApi | ASP.NET Core 10 Minimal API WebApplication host | apps/products-api/Program.cs:4 |
| nx-example | Netlify static site deployment CLI script | tools/scripts/deploy.ts:18 |

### web_component

| module | tag | handler | at |
| --- | --- | --- | --- |
| @nx-example/shared-header | nx-example-header | libs/shared/header/src/lib/header/header.element.ts::HeaderElement | libs/shared/header/src/lib/header/header.element.ts:69 |
| @nx-example/shared-product-ui | nx-example-product-price | libs/shared/product/ui/src/lib/product-price/product-price.element.ts::ProductPriceElement | libs/shared/product/ui/src/lib/product-price/product-price.element.ts:39 |

### codegen

| module | what | at |
| --- | --- | --- |
| @nx-example/shared-product-types | openapi-ts TypeScript generation from apps/products-api/obj/ProductsApi.json into src/generated | libs/shared/product/types/package.json:14 |

### test

| module | runner | at |
| --- | --- | --- |
| @nx-example/cart | jest | apps/cart/src/app/app.spec.tsx:1 |
| @nx-example/products | jest | apps/products/src/app/app.component.spec.ts:1 |
| @nx-example/products-e2e | cypress | apps/products-e2e/src/e2e/app.cy.ts:5 |
| @nx-example/cart-e2e | cypress | apps/cart-e2e/src/e2e/app.cy.ts:5 |
| @nx-example/cart-cart-page | jest | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.spec.tsx:1 |
| @nx-example/products-home-page | jest | libs/products/home-page/src/lib/home-page/home-page.component.spec.ts:1 |
| @nx-example/products-home-page | jest | libs/products/home-page/src/lib/products-home-page.module.spec.ts:1 |
| @nx-example/products-product-detail-page | jest | libs/products/product-detail-page/src/lib/product-detail-page/product-detail-page.component.spec.ts:1 |
| @nx-example/products-product-detail-page | jest | libs/products/product-detail-page/src/lib/products-product-detail-page.module.spec.ts:1 |
| @nx-example/shared-cart-state | jest | libs/shared/cart/state/src/lib/+state/cart.reducer.spec.ts:1 |
| @nx-example/shared-cart-state | jest | libs/shared/cart/state/src/lib/+state/cart.selectors.spec.ts:1 |
| @nx-example/shared-cart-state | jest | libs/shared/cart/state/src/lib/shared-cart-state.module.spec.ts:1 |
| @nx-example/shared-header | jest | libs/shared/header/src/lib/header/header.element.spec.ts:1 |
| @nx-example/shared-product-state | jest | libs/shared/product/state/src/lib/+state/products.reducer.spec.ts:1 |
| @nx-example/shared-product-state | jest | libs/shared/product/state/src/lib/+state/products.selectors.spec.ts:1 |
| @nx-example/shared-product-state | jest | libs/shared/product/state/src/lib/shared-product-state.module.spec.ts:1 |
| @nx-example/shared-product-ui | jest | libs/shared/product/ui/src/lib/product-price/product-price.element.spec.ts:1 |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| @nx-example/products | GET | / | libs/shared/header/src/lib/header/header.element.ts:46 | libs/products/home-page/src/lib/home-page/home-page.component.ts::HomePageComponent |
| @nx-example/products | GET | / | apps/products-e2e/src/e2e/app.cy.ts:6 | libs/products/home-page/src/lib/home-page/home-page.component.ts::HomePageComponent |
| @nx-example/products | GET | / | apps/cart/src/_redirects:2 | libs/products/home-page/src/lib/home-page/home-page.component.ts::HomePageComponent |
| @nx-example/products | GET | /product/:productId | libs/products/home-page/src/lib/home-page/home-page.component.html:4 | libs/products/product-detail-page/src/lib/product-detail-page/product-detail-page.component.ts::ProductDetailPageComponent |
| @nx-example/products | GET | /product/:productId | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx:97 | libs/products/product-detail-page/src/lib/product-detail-page/product-detail-page.component.ts::ProductDetailPageComponent |
| @nx-example/products | GET | /product/:productId | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx:102 | libs/products/product-detail-page/src/lib/product-detail-page/product-detail-page.component.ts::ProductDetailPageComponent |
| @nx-example/cart | GET | /cart | apps/cart-e2e/src/e2e/app.cy.ts:6 | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx::CartCartPage |
| @nx-example/cart | GET | /cart | apps/products/src/_redirects:1 | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx::CartCartPage |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| netlify | Lists Netlify sites to match target --siteName | tools/scripts/deploy.ts:20 |
| netlify | Deploys built dist/apps/products or dist/apps/cart directory to Netlify | tools/scripts/deploy.ts:26 |
| nxcloud | Starts distributed CI run across 5 linux-medium-js-dotnet Nx Cloud agents | .circleci/config.yml:22 |
| nxcloud | Records nx format:check run output in Nx Cloud | .circleci/config.yml:43 |
| github | Outbound hyperlink from store header bar to https://github.com/nrwl/nx-examples | libs/shared/header/src/lib/header/header.element.ts:60 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| products_state/products | in-memory NgRx and React reducer state | libs/shared/product/state/src/lib/+state/products.reducer.ts:6, libs/shared/product/data/src/lib/shared-product-data.ts:3 | entità | libs/shared/product/state/src/lib/+state/products.reducer.ts::productsReducer | libs/products/home-page/src/lib/home-page/home-page.component.ts::HomePageComponent, libs/products/product-detail-page/src/lib/product-detail-page/product-detail-page.component.ts::ProductDetailPageComponent, libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx::CartCartPage, libs/shared/cart/state/src/lib/+state/cart.selectors.ts::getItemCost |
| cart_state/items | in-memory React useReducer and NgRx feature state | libs/shared/cart/state/src/lib/+state/cart.reducer.ts:3 | entità | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx::CartCartPage, libs/shared/cart/state/src/lib/+state/cart.reducer.ts::cartReducer | libs/cart/cart-page/src/lib/cart-cart-page/cart-cart-page.tsx::CartCartPage, libs/shared/cart/state/src/lib/+state/cart.selectors.ts::getTotalCost |
| products_api/products | in-memory static C# readonly list | apps/products-api/Program.cs:39 | entità |  | apps/products-api/Program.cs::Products |
| filesystem/openapi_contract | build-time OpenAPI JSON and generated TypeScript files | libs/shared/product/types/package.json:14, libs/shared/product/types/package.json:35 | filesystem | apps/products-api/ProductsApi.csproj, libs/shared/product/types/package.json | libs/shared/product/types/src/index.ts |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| tools/scripts/deploy.ts:6 | NETLIFY_AUTH_TOKEN | tools/scripts/deploy.ts:6 |
| .circleci/config.yml:16, .nx/workflows/agents.yaml:22 | NX_CLOUD_USE_ULTRACACHE | .circleci/config.yml:16, .nx/workflows/agents.yaml:22 |
| .circleci/config.yml:38 | NX_BASE | .circleci/config.yml:43, .circleci/config.yml:44, .circleci/config.yml:54 |
| .circleci/config.yml:38 | NX_HEAD | .circleci/config.yml:43, .circleci/config.yml:44, .circleci/config.yml:54 |
| .circleci/config.yml:28 | MISE_VERSION | .circleci/config.yml:28 |
| .nx/workflows/agents.yaml:20 | DISPLAY | .nx/workflows/agents.yaml:20 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | targets | shell | configured_in | needs | in_daodan | also_in | note | before | whole_system | runner | scope | surface | port | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | nx-example |  | . | $HOME/.local/bin/mise, install | ci | dichiarato | .circleci/config.yml:30 | "$HOME/.local/bin/mise" install | Installs pinned Node.js 26.13.0, .NET 10 SDK, and Corepack via mise in CircleCI. | nx-example, @nx-example/products, @nx-example/products-e2e, @nx-example/cart, @nx-example/cart-e2e, ProductsApi, @nx-example/cart-cart-page, @nx-example/products-home-page, @nx-example/products-product-detail-page, @nx-example/shared-assets, @nx-example/shared-cart-state, @nx-example/shared-e2e-utils, @nx-example/shared-header, @nx-example/shared-jsxify, @nx-example/shared-product-data, @nx-example/shared-product-state, @nx-example/shared-product-types, @nx-example/shared-product-ui, @nx-example/shared-styles | yes | mise.toml:7 | `{"env": [{"name": "MISE_VERSION", "at": ".circleci/config.yml:28"}], "files": [{"name": "mise.toml", "at": "mise.toml:1"}, {"name": ".node-version", "at": ".node-version:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | nx-example |  | . | corepack, enable | ci | dichiarato | .circleci/config.yml:34 | command: corepack enable | Enables Corepack shims so Yarn 4.15.0 pinned by packageManager is available. | nx-example, @nx-example/products, @nx-example/products-e2e, @nx-example/cart, @nx-example/cart-e2e, @nx-example/cart-cart-page, @nx-example/products-home-page, @nx-example/products-product-detail-page, @nx-example/shared-assets, @nx-example/shared-cart-state, @nx-example/shared-e2e-utils, @nx-example/shared-header, @nx-example/shared-jsxify, @nx-example/shared-product-data, @nx-example/shared-product-state, @nx-example/shared-product-types, @nx-example/shared-product-ui, @nx-example/shared-styles |  |  | `{"tools": [{"name": "corepack", "at": "mise.toml:11"}]}` | not measured | .nx/workflows/agents.yaml:52 |  |  |  |  |  |  |  |  |
| prepares | nx-example |  | . | yarn, install | convention | dichiarato | package.json:161 | "packageManager": "yarn@4.15.0" | Installs all Yarn Berry workspace dependencies into node_modules. | nx-example, @nx-example/products, @nx-example/products-e2e, @nx-example/cart, @nx-example/cart-e2e, @nx-example/cart-cart-page, @nx-example/products-home-page, @nx-example/products-product-detail-page, @nx-example/shared-assets, @nx-example/shared-cart-state, @nx-example/shared-e2e-utils, @nx-example/shared-header, @nx-example/shared-jsxify, @nx-example/shared-product-data, @nx-example/shared-product-state, @nx-example/shared-product-types, @nx-example/shared-product-ui, @nx-example/shared-styles |  | .yarnrc.yml:6 | `{"files": [{"name": "yarn.lock", "at": "yarn.lock:1"}], "tools": [{"name": "yarn", "at": "package.json:161"}]}` | not measured |  | CircleCI runs this via the circleci/node@5.3.0 node/install-packages orb step with pkg-manager: yarn (.circleci/config.yml:36-37). |  |  |  |  |  |  |  |
| prepares | ProductsApi |  | . | dotnet, restore, apps/products-api/ProductsApi.csproj | ci | dichiarato | .circleci/config.yml:53 | command: dotnet restore apps/products-api/ProductsApi.csproj | Restores NuGet packages (Microsoft.AspNetCore.OpenApi and ApiDescription.Server) for the ProductsApi .NET 10 project. |  |  |  | `{"tools": [{"name": "dotnet", "at": "mise.toml:8"}]}` | not measured | .nx/workflows/agents.yaml:67 |  |  |  |  |  |  |  |  |
| prepares | @nx-example/shared-product-types |  | libs/shared/product/types | openapi-ts, -i, ../../../../apps/products-api/obj/ProductsApi.json, -o, src/generated, -p, @hey-api/typescript | project | dichiarato | libs/shared/product/types/package.json:14 | "codegen": "openapi-ts -i ../../../../apps/products-api/obj/ProductsApi.json -o src/generated -p @hey-api/typescript" | Generates TypeScript Product interfaces in libs/shared/product/types/src/generated from the build-time ProductsApi OpenAPI document. | @nx-example/shared-product-types, @nx-example/shared-product-data, @nx-example/shared-product-state, @nx-example/products-home-page, @nx-example/products, @nx-example/cart |  |  | `{"files": [{"name": "apps/products-api/ProductsApi.csproj", "at": "apps/products-api/ProductsApi.csproj:1"}], "tools": [{"name": "dotnet", "at": "mise.toml:8"}]}` | not measured |  |  | `[{"root": ".", "argv": ["dotnet", "build", "apps/products-api/ProductsApi.csproj"], "declared_in": "apps/products-api/ProductsApi.csproj:1"}]` |  |  |  |  |  |  |
| prepares | @nx-example/shared-product-types |  | . | nx, codegen, shared-product-types | project | dichiarato | libs/shared/product/types/package.json:29 | "codegen": { | Runs the Nx codegen target for shared-product-types after building upstream ProductsApi (^build). | @nx-example/shared-product-types, @nx-example/shared-product-data, @nx-example/shared-product-state, @nx-example/products-home-page, @nx-example/products, @nx-example/cart |  | libs/shared/product/types/package.json:14 | `{"tools": [{"name": "dotnet", "at": "mise.toml:8"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests |  |  | . | yarn, nx, affected, --base=$NX_BASE, --head=$NX_HEAD, -t, lint,test,build,typecheck,e2e-ci, --parallel, 4 | ci | dichiarato | .circleci/config.yml:44 | yarn nx affected --base=$NX_BASE --head=$NX_HEAD -t lint,test,build,typecheck,e2e-ci --parallel 4 | Runs all affected lint, Jest unit test, build, TypeScript typecheck, and Cypress e2e-ci targets across the monorepo in CircleCI/Nx Cloud. |  | yes |  | `{"env": [{"name": "NX_BASE", "at": ".circleci/config.yml:44"}, {"name": "NX_HEAD", "at": ".circleci/config.yml:44"}, {"name": "NX_CLOUD_USE_ULTRACACHE", "at": ".circleci/config.yml:16"}], "tools": [{"name": "yarn", "at": "package.json:161"}, {"name": "dotnet", "at": "mise.toml:8"}]}` | not measured |  |  | `[{"root": ".", "argv": ["$HOME/.local/bin/mise", "install"], "declared_in": ".circleci/config.yml:30"}, {"root": ".", "argv": ["corepack", "enable"], "declared_in": ".circleci/config.yml:34"}]` | yes | nx | integration |  |  |  |
| starts | nx-example | Products web application | . | yarn, start | project | dichiarato | package.json:12 | "start": "nx serve" | Starts the default Nx project (products Angular dev server) on port 4200 via the root start script. |  |  | nx.json:79 |  | not measured |  |  |  |  |  |  | web | 4200 | apps/products-e2e/cypress.config.ts:15 |
| builds | nx-example |  | . | yarn, build | project | dichiarato | package.json:13 | "build": "nx build" | Builds the default Nx project (products) via the root build script. |  |  | nx.json:79 |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | nx-example |  | . | yarn, affected:build | project | dichiarato | package.json:19 | "affected:build": "nx affected:build" | Builds all workspace projects affected by recent git changes. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | nx-example |  | . | yarn, test | project | dichiarato | package.json:14 | "test": "nx test" | Runs Jest unit tests for the default Nx project (products). |  |  | jest.config.ts:3 |  | not measured |  |  |  |  | jest | unit |  |  |  |
| tests | nx-example |  | . | yarn, affected:test | project | dichiarato | package.json:21 | "affected:test": "nx affected:test" | Runs Jest unit tests for all affected workspace projects. |  |  | jest.config.ts:3 |  | not measured |  |  |  |  | jest | unit |  |  |  |
| tests | nx-example | Products web application | . | yarn, e2e | project | dichiarato | package.json:16 | "e2e": "nx e2e" | Runs Cypress end-to-end tests via the root e2e script. |  |  |  |  | not measured |  |  |  |  | cypress | ui | web | 4200 | apps/products-e2e/cypress.config.ts:15 |
| tests | nx-example |  | . | yarn, affected:e2e | project | dichiarato | package.json:20 | "affected:e2e": "nx affected:e2e" | Runs Cypress E2E suites for affected web applications. |  |  |  |  | not measured |  |  |  |  | cypress | ui | web |  |  |
| starts | @nx-example/products | Products web application | . | nx, serve, products | project | dichiarato | apps/products-e2e/cypress.config.ts:8 | default: 'nx serve products' | Starts the Angular Products storefront dev server on http://localhost:4200 (running upstream ^codegen first). |  |  | apps/products/project.json:83 |  | not measured |  |  | `[{"root": ".", "argv": ["nx", "codegen", "shared-product-types"], "declared_in": "nx.json:96"}]` |  |  |  | web | 4200 | apps/products-e2e/cypress.config.ts:15 |
| builds | @nx-example/products |  | . | nx, build, products | project | dichiarato | apps/products/project.json:15 | "build": { | Builds the Angular Products application into dist/apps/products using @nx/angular:application. |  |  |  |  | not measured |  |  | `[{"root": ".", "argv": ["nx", "codegen", "shared-product-types"], "declared_in": "nx.json:93"}]` |  |  |  |  |  |  |
| tests | @nx-example/products |  | . | nx, test, products | project | dichiarato | apps/products/jest.config.ts:16 | displayName: 'products' | Runs Jest unit tests for the Angular Products application. |  |  | nx.json:140 |  | not measured |  |  |  |  | jest | unit |  |  |  |
| tests | @nx-example/products-e2e | Products web application | . | nx, e2e, products-e2e | project | dichiarato | apps/products-e2e/cypress.config.ts:4 | export default defineConfig({ | Runs Cypress UI E2E tests against Products web application on http://localhost:4200. |  |  | nx.json:132 |  | not measured |  |  |  |  | cypress | ui | web | 4200 | apps/products-e2e/cypress.config.ts:15 |
| tests | @nx-example/products-e2e | Products web application | . | nx, e2e-ci, products-e2e | project | dichiarato | apps/products-e2e/cypress.config.ts:10 | ciWebServerCommand: 'nx run products:serve' | Runs atomized CI Cypress UI tests against Products web application using ciWebServerCommand. |  |  | nx.json:133 | `{"env": [{"name": "DISPLAY", "at": ".nx/workflows/agents.yaml:20"}]}` | not measured |  |  |  |  | cypress | ui | web | 4200 | apps/products-e2e/cypress.config.ts:15 |
| starts | @nx-example/cart | Cart web application | . | nx, serve, cart | project | dichiarato | apps/cart-e2e/cypress.config.ts:8 | default: 'nx serve cart' | Starts the React + Rsbuild Cart dev server on http://localhost:4201 (running upstream ^codegen first). |  |  | apps/cart/rsbuild.config.ts:32 |  | not measured |  |  | `[{"root": ".", "argv": ["nx", "codegen", "shared-product-types"], "declared_in": "nx.json:96"}]` |  |  |  | web | 4201 | apps/cart/rsbuild.config.ts:33 |
| builds | @nx-example/cart |  | . | nx, build, cart | project | dichiarato | apps/cart/project.json:8 | "build": { | Builds the React Cart web application into dist/apps/cart using @nx/rsbuild. |  |  | apps/cart/rsbuild.config.ts:44 |  | not measured |  |  | `[{"root": ".", "argv": ["nx", "codegen", "shared-product-types"], "declared_in": "nx.json:93"}]` |  |  |  |  |  |  |
| tests | @nx-example/cart |  | . | nx, test, cart | project | dichiarato | apps/cart/jest.config.ts:17 | displayName: 'cart' | Runs Jest unit tests for the React Cart application with @swc/jest. |  |  | nx.json:140 |  | not measured |  |  |  |  | jest | unit |  |  |  |
| tests | @nx-example/cart-e2e | Cart web application | . | nx, e2e, cart-e2e | project | dichiarato | apps/cart-e2e/cypress.config.ts:4 | export default defineConfig({ | Runs Cypress UI E2E tests against Cart web application on http://localhost:4201/cart. |  |  | nx.json:132 |  | not measured |  |  |  |  | cypress | ui | web | 4201 | apps/cart-e2e/cypress.config.ts:15 |
| tests | @nx-example/cart-e2e | Cart web application | . | nx, e2e-ci, cart-e2e | project | dichiarato | apps/cart-e2e/cypress.config.ts:10 | ciWebServerCommand: 'nx run cart:serve' | Runs atomized CI Cypress UI tests against Cart web application using ciWebServerCommand. |  |  | nx.json:133 | `{"env": [{"name": "DISPLAY", "at": ".nx/workflows/agents.yaml:20"}]}` | not measured |  |  |  |  | cypress | ui | web | 4201 | apps/cart-e2e/cypress.config.ts:15 |
| builds | ProductsApi |  | . | nx, build, ProductsApi | project | dichiarato | nx.json:166 | "@nx/dotnet" | Builds the ASP.NET Core 10 ProductsApi project via the @nx/dotnet plugin and emits obj/ProductsApi.json. |  |  | apps/products-api/ProductsApi.csproj:1 | `{"tools": [{"name": "dotnet", "at": "mise.toml:8"}]}` | not measured |  |  | `[{"root": ".", "argv": ["dotnet", "restore", "apps/products-api/ProductsApi.csproj"], "declared_in": ".circleci/config.yml:53"}]` |  |  |  |  |  |  |
| builds | ProductsApi |  | . | dotnet, build, apps/products-api/ProductsApi.csproj | convention | dichiarato | apps/products-api/ProductsApi.csproj:1 | <Project Sdk="Microsoft.NET.Sdk.Web"> | Builds the ASP.NET Core 10 ProductsApi project directly with dotnet CLI and emits obj/ProductsApi.json. |  |  | nx.json:166 | `{"tools": [{"name": "dotnet", "at": "mise.toml:8"}]}` | not measured |  |  | `[{"root": ".", "argv": ["dotnet", "restore", "apps/products-api/ProductsApi.csproj"], "declared_in": ".circleci/config.yml:53"}]` |  |  |  |  |  |  |
| starts | ProductsApi |  | . | dotnet, run, --project, apps/products-api/ProductsApi.csproj | convention | dichiarato | apps/products-api/ProductsApi.csproj:1 | <Project Sdk="Microsoft.NET.Sdk.Web"> | Starts the ASP.NET Core 10 Minimal API serving GET /products (and GET /openapi/v1.json in Development). |  |  |  | `{"tools": [{"name": "dotnet", "at": "mise.toml:8"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests | @nx-example/cart-cart-page |  | . | nx, test, cart-cart-page | project | dichiarato | libs/cart/cart-page/jest.config.ts:18 | displayName: 'cart-cart-page' | Runs Jest unit tests for the React cart-page feature library. |  |  | nx.json:140 |  | not measured |  |  |  |  | jest | unit |  |  |  |
| builds | @nx-example/cart-cart-page |  | . | nx, build, cart-cart-page | project | dichiarato | libs/cart/cart-page/tsconfig.lib.json:1 | { | Compiles the cart-cart-page library via @nx/js/typescript build target. |  |  | nx.json:150 |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | @nx-example/products-home-page |  | . | nx, test, products-home-page | project | dichiarato | libs/products/home-page/jest.config.ts:6 | displayName: 'products-home-page' | Runs Jest unit tests for the Angular home-page feature library. |  |  | nx.json:140 |  | not measured |  |  |  |  | jest | unit |  |  |  |
| builds | @nx-example/products-home-page |  | . | nx, build, products-home-page | project | dichiarato | libs/products/home-page/tsconfig.lib.json:1 | { | Compiles the products-home-page library via @nx/js/typescript build target. |  |  | nx.json:150 |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | @nx-example/products-product-detail-page |  | . | nx, test, products-product-detail-page | project | dichiarato | libs/products/product-detail-page/jest.config.ts:6 | displayName: 'products-product-detail-page' | Runs Jest unit tests for the Angular product-detail-page feature library. |  |  | nx.json:140 |  | not measured |  |  |  |  | jest | unit |  |  |  |
| builds | @nx-example/products-product-detail-page |  | . | nx, build, products-product-detail-page | project | dichiarato | libs/products/product-detail-page/tsconfig.lib.json:1 | { | Compiles the products-product-detail-page library via @nx/js/typescript build target. |  |  | nx.json:150 |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | @nx-example/shared-cart-state |  | . | nx, test, shared-cart-state | project | dichiarato | libs/shared/cart/state/jest.config.ts:6 | displayName: 'shared-cart-state' | Runs Jest unit tests for cart reducer, selectors, and NgRx module. |  |  | nx.json:140 |  | not measured |  |  |  |  | jest | unit |  |  |  |
| builds | @nx-example/shared-cart-state |  | . | nx, build, shared-cart-state | project | dichiarato | libs/shared/cart/state/tsconfig.lib.json:1 | { | Compiles the shared-cart-state library via @nx/js/typescript build target. |  |  | nx.json:150 |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | @nx-example/shared-e2e-utils |  | . | nx, build, shared-e2e-utils | project | dichiarato | libs/shared/e2e-utils/tsconfig.lib.json:1 | { | Compiles the shared-e2e-utils Cypress helper library via @nx/js/typescript. |  |  | nx.json:150 |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | @nx-example/shared-header |  | . | nx, test, shared-header | project | dichiarato | libs/shared/header/jest.config.ts:17 | displayName: 'shared-header' | Runs Jest unit tests for the <nx-example-header> Web Component. |  |  | nx.json:140 |  | not measured |  |  |  |  | jest | unit |  |  |  |
| builds | @nx-example/shared-header |  | . | nx, build, shared-header | project | dichiarato | libs/shared/header/tsconfig.lib.json:1 | { | Compiles the shared-header library via @nx/js/typescript build target. |  |  | nx.json:150 |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | @nx-example/shared-jsxify |  | . | nx, build, shared-jsxify | project | dichiarato | libs/shared/jsxify/tsconfig.lib.json:1 | { | Compiles the shared-jsxify TypeScript utility library via @nx/js/typescript. |  |  | nx.json:150 |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | @nx-example/shared-product-data |  | . | nx, build, shared-product-data | project | dichiarato | libs/shared/product/data/tsconfig.lib.json:1 | { | Compiles the shared-product-data library via @nx/js/typescript. |  |  | nx.json:150 |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | @nx-example/shared-product-state |  | . | nx, test, shared-product-state | project | dichiarato | libs/shared/product/state/jest.config.ts:6 | displayName: 'shared-product-state' | Runs Jest unit tests for products reducer, selectors, and NgRx module. |  |  | nx.json:140 |  | not measured |  |  |  |  | jest | unit |  |  |  |
| builds | @nx-example/shared-product-state |  | . | nx, build, shared-product-state | project | dichiarato | libs/shared/product/state/tsconfig.lib.json:1 | { | Compiles the shared-product-state library via @nx/js/typescript build target. |  |  | nx.json:150 |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | @nx-example/shared-product-types |  | . | nx, build, shared-product-types | project | dichiarato | libs/shared/product/types/tsconfig.lib.json:1 | { | Compiles the generated TypeScript types in shared-product-types via @nx/js/typescript. |  |  | nx.json:150 |  | not measured |  |  | `[{"root": ".", "argv": ["nx", "codegen", "shared-product-types"], "declared_in": "libs/shared/product/types/package.json:29"}]` |  |  |  |  |  |  |
| tests | @nx-example/shared-product-ui |  | . | nx, test, shared-product-ui | project | dichiarato | libs/shared/product/ui/jest.config.ts:17 | displayName: 'shared-product-ui' | Runs Jest unit tests for the <nx-example-product-price> Web Component. |  |  | nx.json:140 |  | not measured |  |  |  |  | jest | unit |  |  |  |
| builds | @nx-example/shared-product-ui |  | . | nx, build, shared-product-ui | project | dichiarato | libs/shared/product/ui/tsconfig.lib.json:1 | { | Compiles the shared-product-ui library via @nx/js/typescript build target. |  |  | nx.json:150 |  | not measured |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | port | port_in | rests_on | in_daodan | whole_system | ports | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | @nx-example/products | Products web application | . | node, --inspect, ./node_modules/.bin/nx, serve, products | proposal | proposto | Starts the Angular Products dev server with Node inspector enabled for debugging. | No debug launcher is declared; Node --inspect attaches to the Nx Angular dev-server process. | web | 4200 | apps/products-e2e/cypress.config.ts:15 | apps/products/project.json:84, apps/products-e2e/cypress.config.ts:8, package.json:120 | not measured |  |  |  |
| debug | @nx-example/cart | Cart web application | . | node, --inspect, ./node_modules/.bin/nx, serve, cart | proposal | proposto | Starts the React Cart dev server with Node inspector enabled for debugging. | No debug launcher is declared; Node --inspect attaches to the Nx Rsbuild dev-server process. | web | 4201 | apps/cart/rsbuild.config.ts:33 | apps/cart/rsbuild.config.ts:33, apps/cart-e2e/cypress.config.ts:8, package.json:120 | not measured |  |  |  |
| starts |  |  | . | nx, serve, cart | proposal | proposto | Starts the ASP.NET Core Products API and both the Angular Products (4200) and React Cart (4201) web applications locally. | No single script starts all three runnable apps together; starting ProductsApi, Products on 4200, and Cart on 4201 runs the full local system. | web |  |  | apps/products-api/ProductsApi.csproj:1, apps/products-e2e/cypress.config.ts:8, apps/cart-e2e/cypress.config.ts:8, apps/cart/rsbuild.config.ts:33 | not measured | yes | `[{"service": "products", "port": 4200, "port_in": "apps/products-e2e/cypress.config.ts:15"}, {"service": "cart", "port": 4201, "port_in": "apps/cart/rsbuild.config.ts:33"}]` | `[{"root": ".", "argv": ["dotnet", "run", "--project", "apps/products-api/ProductsApi.csproj"], "declared_in": "apps/products-api/ProductsApi.csproj:1"}, {"root": ".", "argv": ["nx", "serve", "products"], "declared_in": "apps/products-e2e/cypress.config.ts:8"}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NETLIFY_AUTH_TOKEN | Netlify API authentication token read by tools/scripts/deploy.ts to list sites and deploy built bundles. | yes | nx-example, @nx-example/products, @nx-example/cart | release | tools/scripts/deploy.ts:6 | yes |  |  |  |
| NX_CLOUD_USE_ULTRACACHE | Enables Nx Cloud Ultracache I/O snapshot hashing in CircleCI and Nx Cloud agents. | no | nx-example | tests, builds | .circleci/config.yml:16, .nx/workflows/agents.yaml:22 | no |  | `[{"where": "ci", "at": ".circleci/config.yml:16", "how": "literal"}, {"where": "ci", "at": ".nx/workflows/agents.yaml:22", "how": "literal"}]` | Nx Cloud I/O snapshot caching (Ultracache) |
| NX_BASE | Base git commit SHA computed by nrwl/nx set-shas orb for nx affected and nx format:check. | no | nx-example | tests, builds, release | .circleci/config.yml:43, .circleci/config.yml:44, .circleci/config.yml:54 | no |  | `[{"where": "ci", "at": ".circleci/config.yml:38", "how": "variable"}]` | CircleCI Nx affected base commit SHA |
| NX_HEAD | Head git commit SHA computed by nrwl/nx set-shas orb for nx affected and nx format:check. | no | nx-example | tests, builds, release | .circleci/config.yml:43, .circleci/config.yml:44, .circleci/config.yml:54 | no |  | `[{"where": "ci", "at": ".circleci/config.yml:38", "how": "variable"}]` | CircleCI Nx affected head commit SHA |
| MISE_VERSION | Pins the mise binary version installed during CircleCI toolchain setup. | no | nx-example | prepares | .circleci/config.yml:28 | no | .circleci/config.yml:28 | `[{"where": "ci", "at": ".circleci/config.yml:28", "how": "literal"}]` | Pinned mise installer version in CircleCI |
| DISPLAY | Points parallel Cypress tasks on Nx Cloud agents at the shared :99 Xvfb display. | no | @nx-example/products-e2e, @nx-example/cart-e2e | tests | .nx/workflows/agents.yaml:20 | no | .nx/workflows/agents.yaml:20 | `[{"where": "ci", "at": ".nx/workflows/agents.yaml:20", "how": "literal"}]` | Shared Xvfb X11 display for parallel Cypress runs on Nx Cloud agents |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level documentation, editor, formatter, and lockfile files (README.md, CLAUDE.md, .claude/settings.json, .vscode/extensions.json, .editorconfig, .gitignore, .prettierignore, .prettierrc, yarn.lock) are not runtime node members | Documentation, IDE/assistant hints, code-style configuration, and Yarn lockfile metadata rather than executable system parts. |
| No runtime HTTP call connects Products web application or Cart web application to Products API | Frontend apps read static book data from libs/shared/product/data/src/lib/shared-product-data.ts; Products API currently connects to the frontend only at build time via OpenAPI schema emission and openapi-ts type generation. |
| Generated TypeScript contract files under libs/shared/product/types/src/generated are absent from the git checkout | libs/shared/product/types/src/index.ts exports './generated', which is only produced when dotnet build on apps/products-api and nx codegen shared-product-types run. |

### Of the graph

| what | class |
| --- | --- |
| ProductsApi GET /products and GET /openapi/v1.json have no runtime HTTP callers in the repository | uncalled_route |
| libs/shared/product/types/src/generated is emitted at build time by openapi-ts from apps/products-api/obj/ProductsApi.json and is not committed in git | generated_artifact_absent |
| Cross-app links between Cart (/product/:id, /) and Products (/cart) rely on Netlify _redirects files at deployment time rather than a local reverse proxy | deployment_routing |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Nx Store web applications and ProductsApi have no user authentication or login screen | Neither apps/products, apps/cart, nor apps/products-api defines login routes, sessions, or user credentials; NETLIFY_AUTH_TOKEN is only used by CI deployment scripts. | no_login |
| ProductsApi | ProductsApi listening port is not declared in any file of the repository | apps/products-api has no Properties/launchSettings.json, appsettings.json, or ASPNETCORE_URLS configuration, so it falls back to ASP.NET Core default Kestrel port binding. | port_not_declared |
| ProductsApi | ProductsApi has no unit or integration test project | apps/products-api contains only ProductsApi.csproj and Program.cs with no xUnit, NUnit, or MSTest suite. | no_tests |
| ProductsApi | No debug launcher is declared for ProductsApi | The repository contains no .vscode/launch.json or dotnet debug configuration for ProductsApi. | no_debug |
| @nx-example/products-e2e | products-e2e has only Cypress UI tests and no unit tests | apps/products-e2e contains only src/e2e/app.cy.ts driven by Cypress. | no_unit_tests |
| @nx-example/cart-e2e | cart-e2e has only Cypress UI tests and no unit tests | apps/cart-e2e contains only src/e2e/app.cy.ts driven by Cypress. | no_unit_tests |
| @nx-example/products-e2e | products-e2e is a Cypress test runner package and is not started as a server | apps/products-e2e drives @nx-example/products via cypress.config.ts rather than serving traffic itself. | not_started |
| @nx-example/cart-e2e | cart-e2e is a Cypress test runner package and is not started as a server | apps/cart-e2e drives @nx-example/cart via cypress.config.ts rather than serving traffic itself. | not_started |
| @nx-example/cart-cart-page | cart-cart-page is a React feature library and is not started standalone | Imported by @nx-example/cart. | not_started |
| @nx-example/products-home-page | products-home-page is an Angular feature library and is not started standalone | Lazy-loaded by @nx-example/products. | not_started |
| @nx-example/products-product-detail-page | products-product-detail-page is an Angular feature library and is not started standalone | Lazy-loaded by @nx-example/products. | not_started |
| @nx-example/shared-assets | shared-assets is a static asset library and is not started standalone | Copied into build outputs by @nx-example/products and @nx-example/cart. | not_started |
| @nx-example/shared-cart-state | shared-cart-state is a shared state library and is not started standalone | Imported by @nx-example/cart-cart-page. | not_started |
| @nx-example/shared-e2e-utils | shared-e2e-utils is a Cypress helper library and is not started standalone | Imported by @nx-example/products-e2e and @nx-example/cart-e2e. | not_started |
| @nx-example/shared-header | shared-header is a Web Component library and is not started standalone | Imported by @nx-example/products and @nx-example/cart. | not_started |
| @nx-example/shared-jsxify | shared-jsxify is a TypeScript type-helper library and is not started standalone | Imported by @nx-example/shared-header and @nx-example/shared-product-ui. | not_started |
| @nx-example/shared-product-data | shared-product-data is a static catalog data library and is not started standalone | Imported by @nx-example/shared-product-state and @nx-example/shared-cart-state. | not_started |
| @nx-example/shared-product-state | shared-product-state is a shared state library and is not started standalone | Imported by feature page libraries and @nx-example/shared-cart-state. | not_started |
| @nx-example/shared-product-types | shared-product-types is a generated TypeScript types library and is not started standalone | Imported by @nx-example/shared-product-data, @nx-example/shared-product-state, and @nx-example/products-home-page. | not_started |
| @nx-example/shared-product-ui | shared-product-ui is a Web Component library and is not started standalone | Imported by @nx-example/products-home-page, @nx-example/products-product-detail-page, and @nx-example/cart-cart-page. | not_started |
| @nx-example/shared-styles | shared-styles is an SCSS stylesheet library and is not started standalone | Bundled into @nx-example/products and @nx-example/cart. | not_started |
| @nx-example/shared-assets | shared-assets has no test files or Jest config | Contains only static image and favicon assets. | no_tests |
| @nx-example/shared-e2e-utils | shared-e2e-utils has no unit test files or Jest config | Contains only the getHeader() Cypress helper exercised indirectly by E2E suites. | no_tests |
| @nx-example/shared-jsxify | shared-jsxify has no test files or Jest config | Contains only a compile-time TypeScript utility type. | no_tests |
| @nx-example/shared-product-data | shared-product-data has no test files or Jest config | Contains only static product catalog and mock data arrays. | no_tests |
| @nx-example/shared-product-types | shared-product-types has no test files or Jest config | Re-exports build-time generated OpenAPI TypeScript types. | no_tests |
| @nx-example/shared-styles | shared-styles has no test files or Jest config | Contains only global SCSS stylesheets. | no_tests |
|  | No debug launcher is declared for the 13 libraries or 2 Cypress E2E packages | There is no .vscode/launch.json and libraries/E2E suites are not standalone server processes. | no_debug |
| nx-example | Reusable Nx Cloud workflow steps (nrwl/nx-cloud-workflows/v5), CircleCI orbs (nrwl/nx@1.6.2, circleci/node@5.3.0), and CI secret NETLIFY_AUTH_TOKEN live outside this checkout | .nx/workflows/agents.yaml:25-58 and .circleci/config.yml:4-5 reference external workflow/orb definitions, and NETLIFY_AUTH_TOKEN (tools/scripts/deploy.ts:6) is supplied by CircleCI project settings outside git. | outside_repository |
| nx-example | Root package.json and .circleci/config.yml declare lint, format, dependency graph, migration, and Nx Cloud orchestration commands | Scripts lint, affected:apps, affected:libs, affected:lint, affected:dep-graph, affected, format, format:write, format:check, update, dep-graph, help, nx, workspace-generator (package.json:15-32) and CI steps nx-cloud start-ci-run, nx-cloud record format:check, and nx affected -t deploy (.circleci/config.yml:22,43,54) fall outside tests/starts/builds/prepares/debug. | other_kind |
| @nx-example/products | apps/products/project.json declares extract-i18n and Netlify deploy targets (plus plugin-inferred lint and typecheck) | extract-i18n (apps/products/project.json:99) and deploy (apps/products/project.json:105-114) are i18n and release tasks outside the five command kinds. | other_kind |
| @nx-example/cart | apps/cart/project.json and nx.json declare deploy, preview, inspect, lint, and typecheck targets | deploy (apps/cart/project.json:18-28) and @nx/rsbuild preview/inspect (nx.json:162-163) are release/inspection targets outside the five command kinds. | other_kind |
