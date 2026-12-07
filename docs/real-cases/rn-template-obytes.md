# Obytes Starter (`rn-template-obytes`)

Written by `python tests/references/case_pages.py` from the references in `examples/rn-template-obytes/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/obytes/react-native-template-obytes |
| commit | fd9b358ed11913d2a49fd9ffa6582fe03ba130e7 |
| licence | MIT |
| why | Production Expo React Native (iOS/Android/Web) starter template with pnpm, Expo Router, TanStack Query and Form, Zustand + MMKV local storage, Uniwind/Tailwind v4, Jest + Maestro E2E, EAS Build and GitHub Actions CI, plus independent create-obytes-app scaffolding CLI and Astro Starlight docs units. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 54 |
| flows | 18 |
| flow steps | 77 |
| modules | 3 |
| entry points | 37 |
| routes joined to callers | 0 |
| external calls | 15 |
| stores | 5 |
| declared commands | 42 |
| proposed commands | 4 |
| environment variables | 17 |
| of which secret | 6 |
| logins | 1 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Obytes Starter | altro |  |  |  | Expo React Native (iOS, Android, Web) starter template with its create-obytes-app CLI scaffolder, Astro Starlight documentation site, and GitHub Actions CI/CD workflows. | src, cli, docs, assets, scripts, .github, .maestro, .husky, __mocks__, .vscode, app.config.ts, env.ts, eas.json, package.json, babel.config.js, metro.config.js, tsconfig.json, jest.config.js, jest-setup.ts, eslint.config.mjs, commitlint.config.js, lint-staged.config.js, .npmrc | `[{"at": "package.json:2", "has": "\"name\": \"obytesapp\""}, {"at": "cli/package.json:2", "has": "\"name\": \"create-obytes-app\""}, {"at": "docs/package.json:2", "has": "\"name\": \"ossified-orbit\""}]` |  |  |  |  |  |  |
| Mobile and web app | applicazione |  | Obytes Starter | iOS device, Android device, Browser | Cross-platform Expo Router application running on iOS, Android, and Metro Web with demo auth, posts feed, style showcase, theming, and i18n. | src, assets, app.config.ts, env.ts, eas.json, babel.config.js, metro.config.js, package.json, tsconfig.json | `[{"at": "package.json:10", "has": "\"main\": \"expo-router/entry\""}, {"at": "app.config.ts:30", "has": "export default ({ config }: ConfigContext): ExpoConfig => ({"}]` |  |  |  |  |  |  |
| Local MMKV storage | database |  | Obytes Starter | iOS device, Android device, Browser | In-process key-value store backed by react-native-mmkv persisting auth token, first-run flag, theme, and language preference on the client device. | src/lib/storage.tsx, src/lib/auth/utils.tsx, src/lib/hooks/use-is-first-time.tsx, src/lib/hooks/use-selected-theme.tsx, src/lib/i18n/utils.tsx | `[{"at": "src/lib/storage.tsx:3", "has": "export const storage = createMMKV();"}]` |  |  |  |  |  |  |
| Project scaffolding CLI | applicazione |  | Obytes Starter | Developer workstation | Standalone Node.js CLI (create-obytes-app) that downloads the latest GitHub release of the starter template, strips template files, configures project identifiers, and installs dependencies with pnpm. | cli/index.js, cli/clone-repo.js, cli/setup-project.js, cli/utils.js, cli/package.json | `[{"at": "cli/package.json:15", "has": "\"create-obytes-app\": \"index.js\""}, {"at": "cli/index.js:8", "has": "const createObytesApp = async () => {"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | Obytes Starter | Browser | Astro Starlight documentation site (starter.obytes.com) with live source-file embedding, GitHub star counter, Giscus comments, and GA4 analytics. | docs/astro.config.mjs, docs/package.json, docs/tsconfig.json, docs/src, docs/public | `[{"at": "docs/astro.config.mjs:9", "has": "site: 'https://starter.obytes.com/',"}, {"at": "docs/package.json:6", "has": "\"dev\": \"astro dev\""}]` |  |  |  |  |  |  |
| Build, test and release workflows | altro |  | Obytes Starter | Github Actions | CI/CD workflows, composite GitHub Actions, Jest unit suite, Maestro E2E flows, local git hooks, and release automation scripts. | .github, .maestro, .husky, scripts, jest.config.js, jest-setup.ts, __mocks__, eslint.config.mjs, commitlint.config.js, lint-staged.config.js | `[{"at": ".github/workflows/test.yml:13", "has": "name: Tests (jest)"}, {"at": ".github/workflows/eas-build-prod.yml:14", "has": "name: EAS Production Build (Android & IOS) (EAS)"}]` |  |  |  |  |  |  |
| App shell and route guard | funzionalità |  | Mobile and web app |  | Root Expo Router stack with providers (gesture handler, keyboard controller, navigation theme, React Query, bottom sheet, flash message) and tab layout guarding onboarding and auth state. | src/app/_layout.tsx, src/app/(app)/_layout.tsx | `[{"at": "src/app/_layout.tsx:37", "has": "export default function RootLayout()"}, {"at": "src/app/(app)/_layout.tsx:13", "has": "export default function TabLayout()"}]` |  |  |  |  |  |  |
| Onboarding screen | schermata |  | Mobile and web app | iOS device, Android device, Browser | First-launch welcome screen introducing Obytes Starter with a button that clears the first-time flag and navigates to the sign-in screen. | src/app/onboarding.tsx, src/features/onboarding | `[{"at": "src/app/onboarding.tsx:1", "has": "OnboardingScreen as default"}, {"at": "src/features/onboarding/onboarding-screen.tsx:14", "has": "export function OnboardingScreen()"}]` | GET /onboarding |  |  |  |  |  |
| Sign-in screen | schermata |  | Mobile and web app | iOS device, Android device, Browser | Demo sign-in form validated with TanStack Form and Zod (optional name, email, 6+ char password) that signs the user in locally and opens the feed. | src/app/login.tsx, src/features/auth/login-screen.tsx, src/features/auth/components/login-form.tsx | `[{"at": "src/app/login.tsx:1", "has": "LoginScreen as default"}, {"at": "src/features/auth/components/login-form.tsx:32", "has": "export function LoginForm("}]` | GET /login |  |  |  |  |  |
| Feed screen | schermata |  | Mobile and web app | iOS device, Android device, Browser | Primary tab displaying a FlashList of posts fetched from the Posts REST API with Unsplash cover photos and links to post details and post creation. | src/app/(app)/index.tsx, src/features/feed/feed-screen.tsx, src/features/feed/components/post-card.tsx | `[{"at": "src/app/(app)/index.tsx:1", "has": "FeedScreen as default"}, {"at": "src/features/feed/feed-screen.tsx:9", "has": "export function FeedScreen()"}]` | GET / |  |  |  |  |  |
| Post detail screen | schermata |  | Mobile and web app | iOS device, Android device, Browser | Detail view reading the dynamic id route parameter and loading a single post title and body from the Posts REST API. | src/app/feed/[id].tsx, src/features/feed/post-detail-screen.tsx | `[{"at": "src/app/feed/[id].tsx:1", "has": "PostDetailScreen as default"}, {"at": "src/features/feed/post-detail-screen.tsx:12", "has": "export function PostDetailScreen()"}]` | GET /feed/[id] |  |  |  |  |  |
| Add post screen | schermata |  | Mobile and web app | iOS device, Android device, Browser | Form screen validated with TanStack Form and Zod (title >= 10 chars, body >= 120 chars) that posts a new item to the Posts REST API and displays a flash notification. | src/app/feed/add-post.tsx, src/features/feed/add-post-screen.tsx | `[{"at": "src/app/feed/add-post.tsx:1", "has": "AddPostScreen as default"}, {"at": "src/features/feed/add-post-screen.tsx:22", "has": "export function AddPostScreen()"}]` | GET /feed/add-post |  |  |  |  |  |
| Style screen | schermata |  | Mobile and web app | iOS device, Android device, Browser | Tab showcasing the app typography scale, color palette tokens, button variants, and form inputs. | src/app/(app)/style.tsx, src/features/style-demo | `[{"at": "src/app/(app)/style.tsx:1", "has": "StyleScreen as default"}, {"at": "src/features/style-demo/style-screen.tsx:9", "has": "export function StyleScreen()"}]` | GET /style |  |  |  |  |  |
| Settings screen | schermata |  | Mobile and web app | iOS device, Android device, Browser | Tab offering language and theme pickers, app name and version metadata from env.ts, placeholder support/link items, and a sign-out control. | src/app/(app)/settings.tsx, src/features/settings | `[{"at": "src/app/(app)/settings.tsx:1", "has": "SettingsScreen as default"}, {"at": "src/features/settings/settings-screen.tsx:19", "has": "export function SettingsScreen()"}]` | GET /settings |  |  |  |  |  |
| Not found screen | schermata |  | Mobile and web app | iOS device, Android device, Browser | Catch-all fallback screen for unmatched routes with a link returning to the home screen. | src/app/[...messing].tsx | `[{"at": "src/app/[...messing].tsx:5", "has": "export default function NotFoundScreen()"}]` | GET /[...messing] |  |  |  |  |  |
| Web HTML shell | schermata |  | Mobile and web app | Browser | Expo Router static web HTML document template configuring viewport, ScrollViewStyleReset, and light/dark background media rules. | src/app/+html.tsx | `[{"at": "src/app/+html.tsx:7", "has": "export default function Root({ children }: { children: React.ReactNode })"}]` |  |  |  |  |  |  |
| Auth state store | autenticazione |  | Mobile and web app |  | Zustand authentication store managing signIn, signOut, and startup token hydration against MMKV. | src/features/auth/use-auth-store.tsx, src/lib/auth/utils.tsx | `[{"at": "src/features/auth/use-auth-store.tsx:15", "has": "const _useAuthStore = create<AuthState>("}, {"at": "src/lib/auth/utils.tsx:10", "has": "export const getToken = () => getItem<TokenType>(TOKEN);"}]` |  |  |  |  |  |  |
| Posts API client | funzionalità |  | Mobile and web app |  | Axios HTTP client configured with EXPO_PUBLIC_API_URL plus TanStack Query / react-query-kit hooks (usePosts, usePost, useAddPost) and QueryClientProvider. | src/features/feed/api.ts, src/lib/api | `[{"at": "src/lib/api/client.tsx:4", "has": "export const client = axios.create({"}, {"at": "src/features/feed/api.ts:17", "has": "export const usePosts = createQuery<"}]` |  |  |  |  |  |  |
| Theme and localization manager | funzionalità |  | Mobile and web app |  | Manages Uniwind dark/light/system themes, i18next English/Arabic translations, RTL layout switching, and MMKV preference persistence. | src/lib/hooks, src/lib/i18n, src/translations, src/components/ui/use-theme-config.tsx, src/global.css | `[{"at": "src/lib/hooks/use-selected-theme.tsx:16", "has": "export function useSelectedTheme()"}, {"at": "src/lib/i18n/utils.tsx:27", "has": "export function changeLanguage(lang: Language)"}]` |  |  |  |  |  |  |
| Shared UI kit | funzionalità |  | Mobile and web app |  | Reusable Uniwind/Tailwind v4 UI primitives (Button, Input, Select, Checkbox, Modal, Image, Text, Icons), FlashMessage error helpers, and static app icon/splash assets. | src/components/ui, src/lib/utils.ts, assets | `[{"at": "src/components/ui/index.tsx:5", "has": "export * from './button';"}, {"at": "src/components/ui/utils.tsx:13", "has": "export function showError(error: AxiosError)"}]` |  |  |  |  |  |  |
| Environment configuration | funzionalità |  | Mobile and web app |  | Zod-validated multi-environment configuration (development, preview, production) deriving bundle IDs, packages, URL schemes, Expo plugins, and EAS build profiles. | env.ts, app.config.ts, eas.json | `[{"at": "env.ts:6", "has": "const envSchema = z.object({"}, {"at": "app.config.ts:9", "has": "import Env from './env';"}]` |  |  |  |  |  |  |
| Auth token | entità |  | Local MMKV storage | Local MMKV storage | JSON-serialized access and refresh token pair persisted in MMKV under the key token. | store:mmkv/token, src/lib/auth/utils.tsx | `[{"at": "src/lib/auth/utils.tsx:3", "has": "const TOKEN = 'token';"}]` |  |  |  |  |  |  |
| Onboarding status | entità |  | Local MMKV storage | Local MMKV storage | Boolean flag stored in MMKV under IS_FIRST_TIME tracking whether the user still needs to complete onboarding. | store:mmkv/IS_FIRST_TIME, src/lib/hooks/use-is-first-time.tsx | `[{"at": "src/lib/hooks/use-is-first-time.tsx:5", "has": "const IS_FIRST_TIME = 'IS_FIRST_TIME';"}]` |  |  |  |  |  |  |
| Selected theme | entità |  | Local MMKV storage | Local MMKV storage | String preference (light, dark, or system) stored in MMKV under SELECTED_THEME. | store:mmkv/SELECTED_THEME, src/lib/hooks/use-selected-theme.tsx | `[{"at": "src/lib/hooks/use-selected-theme.tsx:7", "has": "const SELECTED_THEME = 'SELECTED_THEME';"}]` |  |  |  |  |  |  |
| Selected language | entità |  | Local MMKV storage | Local MMKV storage | Locale code (en or ar) stored in MMKV under local to drive i18next language and RTL direction. | store:mmkv/local, src/lib/i18n/utils.tsx | `[{"at": "src/lib/i18n/utils.tsx:16", "has": "export const LOCAL = 'local';"}]` |  |  |  |  |  |  |
| Template release cloner | funzionalità |  | Project scaffolding CLI |  | Fetches the latest release tag from the GitHub Releases API and shallow-clones the template repository into the target folder. | cli/clone-repo.js, cli/utils.js | `[{"at": "cli/clone-repo.js:6", "has": "const repoData = await fetch("}, {"at": "cli/clone-repo.js:25", "has": "const cloneStarter = `git clone -b ${latest_release}"}]` |  |  |  |  |  |  |
| Project initializer | funzionalità |  | Project scaffolding CLI |  | Parses the project name argument, deletes template-only folders (docs, cli, ios, android, .git, LICENSE), initializes git, updates package.json and env.ts, and runs pnpm install. | cli/index.js, cli/setup-project.js | `[{"at": "cli/setup-project.js:73", "has": "const setupProject = async (projectName) => {"}, {"at": "cli/setup-project.js:11", "has": "await runCommand(`cd ${projectName} && pnpm install`,"}]` |  |  |  |  |  |  |
| Documentation landing page | schermata |  | Documentation site | Browser | Starlight splash home page showing feature cards, community reviews, Obytes agency section, and a client-side GitHub star counter. | docs/src/content/docs/index.mdx, docs/src/components/GithubStar.astro, docs/src/components/about.astro, docs/src/components/reviews.astro | `[{"at": "docs/src/content/docs/index.mdx:27", "has": "<GithubStar />"}, {"at": "docs/src/components/GithubStar.astro:93", "has": "fetch(\"https://api.github.com/repos/obytes/react-native-template-obytes\")"}]` | GET / |  |  |  |  |  |
| Documentation guide pages | schermata |  | Documentation site | Browser | Markdown and MDX guides for setup, theming, navigation, auth, testing, and CI/CD that embed live code from the root repository and render Giscus comments. | docs/src/content/docs, docs/src/content.config.ts, docs/src/components/LastUpdated.astro, docs/src/components/Comments.astro, docs/src/components/code.astro | `[{"at": "docs/src/content.config.ts:5", "has": "export const collections = {"}, {"at": "docs/src/components/code.astro:15", "has": "const code = await fs.readFile(fileNamePath, 'utf-8');"}]` |  |  |  |  |  |  |
| Static site configuration | funzionalità |  | Documentation site |  | Astro and Starlight configuration defining sidebar navigation, Google Fonts links, minimal GA4 analytics injection, llms.txt plugin, and /docs redirect rules. | docs/astro.config.mjs, docs/src/styles/custom.css, docs/public/_redirects | `[{"at": "docs/astro.config.mjs:8", "has": "export default defineConfig({"}, {"at": "docs/public/_redirects:3", "has": "/docs/\\* /:splat 301"}]` |  |  |  |  |  |  |
| Unit test suite | funzionalità |  | Build, test and release workflows |  | Jest and React Native Testing Library unit tests for UI components and LoginForm, run in CI with coverage and JUnit reporting. | jest.config.js, jest-setup.ts, src/lib/test-utils.tsx, __mocks__, .github/workflows/test.yml, src/components/ui/button.test.tsx, src/components/ui/checkbox.test.tsx, src/components/ui/input.test.tsx, src/components/ui/select.test.tsx, src/features/auth/components/login-form.test.tsx | `[{"at": "jest.config.js:2", "has": "preset: 'jest-expo',"}, {"at": ".github/workflows/test.yml:36", "has": "run: pnpm run test:ci"}]` |  |  |  |  |  |  |
| Android E2E test suite | funzionalità |  | Build, test and release workflows |  | Maestro end-to-end flows (onboarding, login validation, tabs, create post) plus GitHub Actions workflows that build an Android APK with Gradle or download an EAS APK and test it on an emulator or Maestro Cloud. | .maestro, .github/workflows/e2e-android.yml, .github/workflows/e2e-android-maestro.yml, .github/workflows/e2e-android-eas-build.yml, .github/actions/setup-jdk-generate-apk/action.yml, scripts/genrate-apk-and-install | `[{"at": ".maestro/config.yaml:1", "has": "flows:"}, {"at": ".github/workflows/e2e-android.yml:105", "has": "$HOME/.maestro/bin/maestro test .maestro/"}]` |  |  |  |  |  |  |
| EAS cloud build pipeline | funzionalità |  | Build, test and release workflows |  | GitHub Actions workflows and composite action authenticating with EXPO_TOKEN to trigger preview and production Android and iOS builds on Expo EAS. | .github/workflows/eas-build-preview.yml, .github/workflows/eas-build-prod.yml, .github/actions/eas-build/action.yml | `[{"at": ".github/actions/eas-build/action.yml:65", "has": "uses: expo/expo-github-action@v8"}, {"at": ".github/actions/eas-build/action.yml:72", "has": "pnpm build:${{ inputs.APP_ENV }}:android"}]` |  |  |  |  |  |  |
| Version and release pipeline | funzionalità |  | Build, test and release workflows |  | Manual workflow running np (pnpm app-release) to bump package.json and push a version tag, followed by an automated tag-triggered workflow creating a GitHub Release. | .github/workflows/new-app-version.yml, .github/workflows/new-github-release.yml | `[{"at": ".github/workflows/new-app-version.yml:65", "has": "pnpm app-release ${{ github.event.inputs.release-type }}"}, {"at": ".github/workflows/new-github-release.yml:31", "has": "uses: ncipollo/release-action@v1"}]` |  |  |  |  |  |  |
| Code quality and doctor checks | funzionalità |  | Build, test and release workflows |  | ESLint (including Tailwind and i18n JSON rules), TypeScript type-checking, Expo Doctor diagnostics, image compression, and Husky git hooks. | .github/workflows/lint-ts.yml, .github/workflows/type-check.yml, .github/workflows/expo-doctor.yml, .github/workflows/compress-images.yml, .github/scripts/expo-doctor.sh, .github/actions/setup-node-pnpm-install/action.yml, eslint.config.mjs, scripts/i18next-syntax-validation.js, .husky, commitlint.config.js, lint-staged.config.js | `[{"at": ".github/workflows/lint-ts.yml:49", "has": "run: pnpm run lint"}, {"at": ".github/workflows/type-check.yml:54", "has": "run: pnpm type-check"}, {"at": ".github/scripts/expo-doctor.sh:4", "has": "output=$(npx expo-doctor@latest 2>&1)"}]` |  |  |  |  |  |  |
| Stale issue scheduler | lavoro a orario |  | Build, test and release workflows | Github Actions | Daily scheduled GitHub Actions job (0 0 * * *) marking inactive issues and pull requests stale after 60 days and closing them after 14 more days. | .github/workflows/stale.yml | `[{"at": ".github/workflows/stale.yml:5", "has": "- cron: '0 0 * * *'"}, {"at": ".github/workflows/stale.yml:16", "has": "uses: actions/stale@v1"}]` |  |  |  |  |  |  |
| Scaffolded project workspace | filesystem | external |  |  | Target directory on the developer workstation created and configured on disk by create-obytes-app. |  | `[{"at": "cli/setup-project.js:49", "has": "fs.writeJsonSync(packageJsonPath, packageJson, { spaces: 2 });"}]` |  | cli/clone-repo.js:25, cli/setup-project.js:49, cli/setup-project.js:62 |  |  |  |  |
| Expo doctor report file | filesystem | external |  |  | Markdown report (.expo/expo-doctor.md) written by expo-doctor.sh and read by the sticky PR comment step. |  | `[{"at": ".github/scripts/expo-doctor.sh:8", "has": "output_file=\".expo/expo-doctor.md\""}]` |  | .github/scripts/expo-doctor.sh:8, .github/workflows/expo-doctor.yml:61 |  |  |  |  |
| Mobile user | attore | external |  |  | End user interacting with the Expo application on iOS, Android, or Web. |  | `[{"at": "src/features/auth/components/login-form.tsx:118", "has": "label=\"Login\""}]` |  | src/features/onboarding/onboarding-screen.tsx:48, src/features/auth/components/login-form.tsx:119, src/features/feed/add-post-screen.tsx:97 |  |  |  |  |
| Developer | attore | external |  |  | Engineer scaffolding a new app with create-obytes-app, running local builds/tests, or triggering releases. |  | `[{"at": "cli/index.js:11", "has": "const projectName = process.argv[2];"}]` |  | cli/index.js:11, package.json:12, .github/workflows/new-app-version.yml:25 |  |  |  |  |
| Documentation reader | attore | external |  |  | Visitor reading Obytes Starter documentation guides and posting discussion comments in a browser. |  | `[{"at": "docs/src/content/docs/index.mdx:12", "has": "- text: Get Started"}]` |  | docs/src/content/docs/index.mdx:12, docs/src/components/Comments.astro:14 |  |  |  |  |
| iOS device | dispositivo | external |  |  | Apple iPhone or iPad (or iOS Simulator) running the Expo native application. |  | `[{"at": "app.config.ts:46", "has": "ios: {"}]` |  | app.config.ts:46, eas.json:11 |  |  |  |  |
| Android device | dispositivo | external |  |  | Android phone or emulator running the Expo native application and Maestro E2E tests. |  | `[{"at": "app.config.ts:56", "has": "android: {"}]` |  | app.config.ts:56, eas.json:14, .github/workflows/e2e-android.yml:82 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser hosting both the Expo Metro Web build and the Astro Starlight documentation site. |  | `[{"at": "app.config.ts:65", "has": "bundler: 'metro',"}]` |  | app.config.ts:63, src/app/+html.tsx:7, docs/astro.config.mjs:8 |  |  |  |  |
| Developer workstation | dispositivo | external |  |  | Local development machine running Node.js, pnpm, Expo CLI, and create-obytes-app. |  | `[{"at": "cli/index.js:1", "has": "#!/usr/bin/env node"}]` |  | cli/index.js:1, package.json:12 |  |  |  |  |
| Posts REST API | servizio o API | external |  |  | Configurable external REST backend (EXPO_PUBLIC_API_URL) serving GET /posts, GET /posts/:id, and POST /posts/add. |  | `[{"at": "src/lib/api/client.tsx:5", "has": "baseURL: Env.EXPO_PUBLIC_API_URL,"}, {"at": "src/features/feed/api.ts:20", "has": "return client.get(`posts`).then(response => response.data.posts);"}]` |  | src/lib/api/client.tsx:4, src/features/feed/api.ts:20, env.ts:13 | provider | posts backend REST API | HTTPS JSON API calls via Axios |  |
| Unsplash | servizio o API | external |  |  | Remote image CDN providing hardcoded sample cover photographs rendered on PostCard items. |  | `[{"at": "src/features/feed/components/post-card.tsx:9", "has": "'https://images.unsplash.com/photo-1489749798305-4fea3ae63d43?auto=format&fit=crop&w=800&q=80',"}]` |  | src/features/feed/components/post-card.tsx:9 | provider | post card cover image host | HTTPS image fetches via expo-image | unsplash |
| Expo.dev EAS | servizio o API | external |  |  | Expo Application Services cloud platform building development, preview, simulator, and production iOS and Android binaries. |  | `[{"at": "app.config.ts:12", "has": "const EAS_PROJECT_ID = 'c3e1075b-6fe7-4686-aa49-35b46a229044';"}, {"at": ".github/actions/eas-build/action.yml:65", "has": "uses: expo/expo-github-action@v8"}]` |  | app.config.ts:12, eas.json:5, .github/actions/eas-build/action.yml:65 | provider | cloud native build and submission service | EAS CLI and expo-github-action API calls | expodev |
| GitHub | servizio o API | external |  |  | Git hosting and REST API queried by create-obytes-app for releases, by the docs site for stargazer counts, and updated by release/PR/stale workflows. |  | `[{"at": "cli/clone-repo.js:7", "has": "'https://api.github.com/repos/obytes/react-native-template-obytes/releases/latest'"}, {"at": "docs/src/components/GithubStar.astro:93", "has": "fetch(\"https://api.github.com/repos/obytes/react-native-template-obytes\")"}]` |  | cli/clone-repo.js:7, cli/clone-repo.js:25, docs/src/components/GithubStar.astro:93, .github/workflows/new-github-release.yml:31 | piattaforma di integrazione | source repository host, release API, and star count API | HTTPS REST API calls, git clone, and GitHub Actions API | github |
| Github Actions | servizio o API | external |  |  | Hosted CI/CD runners executing Jest, ESLint, TypeScript, Expo Doctor, Android APK builds, Maestro E2E, EAS triggers, and scheduled stale-issue triage. |  | `[{"at": ".github/workflows/test.yml:24", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/test.yml:24, .github/workflows/e2e-android.yml:51, .github/workflows/stale.yml:5 | provider | CI/CD workflow runner and artifact store | YAML workflow triggers on push, PR, release, schedule, and dispatch | github.actions |
| Maestro Cloud | servizio o API | external |  |  | Cloud mobile UI testing service invoked by mobile-dev-inc/action-maestro-cloud to execute .maestro flows against the release APK. |  | `[{"at": ".github/workflows/e2e-android-maestro.yml:47", "has": "uses: mobile-dev-inc/action-maestro-cloud@v1.4.1"}]` |  | .github/workflows/e2e-android-maestro.yml:47 | provider | hosted Android E2E test execution service | GitHub Action APK and flow upload via API key |  |
| Google Analytics | servizio o API | external |  |  | GA4 analytics property (G-GQ45JJD1JC) loaded via jsDelivr minimal-analytics script in the documentation site head. |  | `[{"at": "docs/astro.config.mjs:60", "has": "src: 'https://cdn.jsdelivr.net/npm/@minimal-analytics/ga4/dist/index.js',"}, {"at": "docs/astro.config.mjs:67", "has": "trackingId: 'G-GQ45JJD1JC',"}]` |  | docs/astro.config.mjs:60, docs/astro.config.mjs:66 | provider | documentation site pageview analytics | client-side GA4 beacon via @minimal-analytics/ga4 script | google.analytics |
| Giscus | servizio o API | external |  |  | Client-side commenting system linking each documentation page URL to the Docs Comments category of GitHub Discussions. |  | `[{"at": "docs/src/components/Comments.astro:14", "has": "<script src=\"https://giscus.app/client.js\""}]` |  | docs/src/components/Comments.astro:14 | piattaforma di integrazione | GitHub Discussions comment widget on docs pages | embedded client script (giscus.app/client.js) |  |
| Google Fonts | servizio o API | external |  |  | External font CDN serving IBM Plex Mono stylesheets linked in the Starlight documentation HTML head. |  | `[{"at": "docs/astro.config.mjs:54", "has": "href: 'https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&display=swap',"}]` |  | docs/astro.config.mjs:40, docs/astro.config.mjs:54 | provider | web font stylesheet host for documentation site | browser HTTPS stylesheet link |  |

## 4. Flows

### App launch hydration and route guard

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | App shell and route guard, Auth state store, Auth token, Onboarding status, Theme and localization manager, Selected theme, Onboarding screen, Sign-in screen, Feed screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App shell and route guard | RootLayout module initialization and TabLayout mount on app launch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Onboarding screen | Onboarding displayed on first launch |
| shown value | Sign-in screen | Login form displayed when unauthenticated |
| shown value | Feed screen | Main tab navigator opened when authenticated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App shell and route guard | Auth state store | startup auth hydration call | chiama | src/app/_layout.tsx:27 | hydrateAuth(); |
| 2 | Auth token | Auth state store | persisted access and refresh token pair | legge | src/features/auth/use-auth-store.tsx:28 | const userToken = getToken(); |
| 3 | App shell and route guard | Theme and localization manager | startup theme load call | chiama | src/app/_layout.tsx:28 | loadSelectedTheme(); |
| 4 | Selected theme | Theme and localization manager | saved color scheme preference | legge | src/lib/hooks/use-selected-theme.tsx:33 | const theme = storage.getString(SELECTED_THEME); |
| 5 | Onboarding status | App shell and route guard | IS_FIRST_TIME boolean flag | legge | src/app/(app)/_layout.tsx:15 | const [isFirstTime] = useIsFirstTime(); |
| 6 | Auth state store | App shell and route guard | current auth status (idle, signIn, signOut) | legge | src/app/(app)/_layout.tsx:14 | const status = useAuth.use.status(); |
| 7 | App shell and route guard | Onboarding screen | redirect to /onboarding when first run | chiama | src/app/(app)/_layout.tsx:18 | return <Redirect href="/onboarding" />; |
| 8 | App shell and route guard | Sign-in screen | redirect to /login when signed out | chiama | src/app/(app)/_layout.tsx:21 | return <Redirect href="/login" />; |
| 9 | App shell and route guard | Feed screen | initial tab route render when signed in | chiama | src/app/(app)/_layout.tsx:25 | <Tabs.Screen |

### First-run onboarding completion

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Mobile user, Onboarding screen, Onboarding status, Sign-in screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Onboarding screen | Let's Get Started button press on /onboarding |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Onboarding status | IS_FIRST_TIME persisted as false in MMKV |
| shown value | Sign-in screen | Sign-in screen replaces onboarding route |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile user | Onboarding screen | tap on Let's Get Started button | attiva | src/features/onboarding/onboarding-screen.tsx:47 | label="Let's Get Started " |
| 2 | Onboarding screen | Onboarding status | IS_FIRST_TIME set to false | scrive | src/features/onboarding/onboarding-screen.tsx:49 | setIsFirstTime(false); |
| 3 | Onboarding screen | Sign-in screen | router.replace navigation to /login | chiama | src/features/onboarding/onboarding-screen.tsx:50 | router.replace('/login'); |

### Demo credential sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Mobile user, Sign-in screen, Auth state store, Auth token, Feed screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in screen | Login button press after Zod email and password validation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Auth token | Demo token saved in MMKV and Zustand auth status set to signIn |
| shown value | Feed screen | User navigated to home feed tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile user | Sign-in screen | optional name, email, and password form submission | attiva | src/features/auth/components/login-form.tsx:119 | onPress={form.handleSubmit} |
| 2 | Sign-in screen | Auth state store | demo access and refresh token pair passed to signIn | chiama | src/features/auth/login-screen.tsx:11 | const signIn = useAuthStore.use.signIn(); |
| 3 | Auth state store | Auth token | serialized token JSON written to MMKV | scrive | src/features/auth/use-auth-store.tsx:19 | setToken(token); |
| 4 | Sign-in screen | Feed screen | router.push navigation to / | chiama | src/features/auth/login-screen.tsx:16 | router.push('/'); |

### User sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Mobile user, Settings screen, Auth state store, Auth token, App shell and route guard, Sign-in screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings screen | Logout settings item press on /settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Auth token | Token removed from MMKV and Zustand state reset to signOut |
| shown value | Sign-in screen | User redirected to /login |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile user | Settings screen | tap on Logout row | attiva | src/features/settings/settings-screen.tsx:84 | <SettingsItem text="settings.logout" onPress={signOut} /> |
| 2 | Settings screen | Auth state store | signOut store action call | chiama | src/features/settings/settings-screen.tsx:20 | const signOut = useAuth.use.signOut(); |
| 3 | Auth state store | Auth token | removal of persisted token key from MMKV | scrive | src/features/auth/use-auth-store.tsx:23 | removeToken(); |
| 4 | Auth state store | App shell and route guard | reactive signOut status update | legge | src/app/(app)/_layout.tsx:20 | if (status === 'signOut') { |
| 5 | App shell and route guard | Sign-in screen | redirect to /login | chiama | src/app/(app)/_layout.tsx:21 | return <Redirect href="/login" />; |

### Posts feed browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile user, Feed screen, Posts API client, Posts REST API, Unsplash |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Feed screen | Opening the default / Feed tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Feed screen | FlashList of PostCard items rendered with remote images |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile user | Feed screen | navigation to Feed tab | attiva | src/app/(app)/_layout.tsx:31 | tabBarButtonTestID: 'feed-tab', |
| 2 | Feed screen | Posts API client | usePosts React Query subscription | chiama | src/features/feed/feed-screen.tsx:10 | const { data, isPending, isError } = usePosts(); |
| 3 | Posts API client | Posts REST API | GET /posts HTTP request | chiama | src/features/feed/api.ts:20 | return client.get(`posts`).then(response => response.data.posts); |
| 4 | Feed screen | Unsplash | HTTPS cover image request for each PostCard | chiama | src/features/feed/components/post-card.tsx:28 | uri: images[Math.floor(Math.random() * images.length)], |

### Post detail viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile user, Feed screen, Post detail screen, Posts API client, Posts REST API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Feed screen | Pressing a PostCard link to /feed/[id] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Post detail screen | Selected post title and body displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile user | Feed screen | tap on a PostCard | attiva | src/features/feed/components/post-card.tsx:20 | <Link href={`/feed/${id}`} asChild> |
| 2 | Feed screen | Post detail screen | route navigation to /feed/[id] with post id | chiama | src/features/feed/components/post-card.tsx:20 | <Link href={`/feed/${id}`} asChild> |
| 3 | Post detail screen | Posts API client | usePost query with id route param | chiama | src/features/feed/post-detail-screen.tsx:15 | const { data, isPending, isError } = usePost({ |
| 4 | Posts API client | Posts REST API | GET /posts/:id HTTP request | chiama | src/features/feed/api.ts:31 | .get(`posts/${variables.id}`) |

### Post creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile user, App shell and route guard, Add post screen, Posts API client, Posts REST API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell and route guard | Create link in Feed tab header |
| controllo dell'interfaccia | Add post screen | Add Post submit button after Zod length validation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Posts REST API | POST /posts/add request dispatched |
| shown value | Add post screen | FlashMessage success or error toast shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile user | App shell and route guard | tap on Create header link | attiva | src/app/(app)/_layout.tsx:59 | <Link href="/feed/add-post" asChild> |
| 2 | App shell and route guard | Add post screen | navigation to /feed/add-post | chiama | src/app/(app)/_layout.tsx:59 | <Link href="/feed/add-post" asChild> |
| 3 | Mobile user | Add post screen | title and body form submission | attiva | src/features/feed/add-post-screen.tsx:97 | onPress={form.handleSubmit} |
| 4 | Add post screen | Posts API client | useAddPost mutation with title, body, and userId | chiama | src/features/feed/add-post-screen.tsx:36 | addPost( |
| 5 | Posts API client | Posts REST API | POST /posts/add JSON payload | chiama | src/features/feed/api.ts:42 | url: 'posts/add', |

### UI kit style preview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile user, App shell and route guard, Style screen, Shared UI kit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell and route guard | Style tab button press |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Style screen | Design tokens and UI component catalogue rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile user | App shell and route guard | tap on Style tab | attiva | src/app/(app)/_layout.tsx:41 | tabBarButtonTestID: 'style-tab', |
| 2 | App shell and route guard | Style screen | navigation to /style | chiama | src/app/(app)/_layout.tsx:36 | name="style" |
| 3 | Style screen | Shared UI kit | rendering of Typography, Colors, Buttons, and Inputs demos | usa | src/features/style-demo/style-screen.tsx:15 | <Typography /> |

### Unknown route fallback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile user, Not found screen, App shell and route guard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Not found screen | Catch-all /[...messing] route match |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | App shell and route guard | User returned to the root app layout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile user | Not found screen | navigation to unmatched URL and tap on home link | attiva | src/app/[...messing].tsx:14 | <Link href="/" className="mt-4"> |
| 2 | Not found screen | App shell and route guard | route transition back to / | chiama | src/app/[...messing].tsx:14 | <Link href="/" className="mt-4"> |

### Theme preference selection

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Mobile user, Settings screen, Theme and localization manager, Selected theme |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings screen | Theme modal picker on /settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Selected theme | SELECTED_THEME persisted in MMKV and Uniwind.setTheme applied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile user | Settings screen | selection of dark, light, or system theme option | attiva | src/features/settings/components/theme-item.tsx:44 | <Options |
| 2 | Settings screen | Theme and localization manager | setSelectedTheme(option.value) call | chiama | src/features/settings/components/theme-item.tsx:17 | setSelectedTheme(option.value as ColorSchemeType); |
| 3 | Theme and localization manager | Selected theme | color scheme string written to MMKV | scrive | src/lib/hooks/use-selected-theme.tsx:23 | _setTheme(t); |

### Language and RTL preference switch

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Mobile user, Settings screen, Theme and localization manager, Selected language |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings screen | Language modal picker on /settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Selected language | local key persisted in MMKV, I18nManager RTL updated, and app reloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Selected language | Theme and localization manager | persisted locale code loaded at i18next init | legge | src/lib/i18n/index.tsx:14 | lng: getLanguage() \|\| getLocales()[0]?.languageTag, |
| 2 | Mobile user | Settings screen | selection of English or Arabic language option | attiva | src/features/settings/components/language-item.tsx:41 | <Options |
| 3 | Settings screen | Theme and localization manager | setLanguage(option.value) call | chiama | src/features/settings/components/language-item.tsx:15 | setLanguage(option.value as Language); |
| 4 | Theme and localization manager | Selected language | locale code written to MMKV local key | scrive | src/lib/i18n/utils.tsx:50 | setLang(lang); |

### New app scaffolding via CLI

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, devops |
| nodes | Developer, Project initializer, Template release cloner, GitHub, Scaffolded project workspace |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Project initializer | Running create-obytes-app <project-name> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Scaffolded project workspace | Initialized Expo project directory with installed pnpm dependencies |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Project initializer | projectName CLI argument | attiva | cli/index.js:11 | const projectName = process.argv[2]; |
| 2 | Project initializer | Template release cloner | cloneLastTemplateRelease(projectName) call | chiama | cli/index.js:20 | await cloneLastTemplateRelease(projectName); |
| 3 | Template release cloner | GitHub | GET latest release metadata and git clone -b tag | chiama | cli/clone-repo.js:6 | const repoData = await fetch( |
| 4 | Template release cloner | Scaffolded project workspace | shallow-cloned starter repository tree | scrive | cli/clone-repo.js:25 | const cloneStarter = `git clone -b ${latest_release} |
| 5 | Project initializer | Scaffolded project workspace | cleaned files, fresh git repo, rewritten package.json and env.ts, pnpm install | scrive | cli/setup-project.js:49 | fs.writeJsonSync(packageJsonPath, packageJson, { spaces: 2 }); |

### Documentation site build and code embedding

| field | value |
| --- | --- |
| area | funzioni principali |
| types | devops |
| nodes | Developer, Static site configuration, Mobile and web app, Documentation guide pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Static site configuration | pnpm run build or pnpm run dev in docs/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Documentation guide pages | Static HTML guides and llms.txt rendered with live code snippets from root |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Static site configuration | astro dev or astro build invocation | attiva | docs/package.json:8 | "build": "astro build" |
| 2 | Static site configuration | Documentation guide pages | Starlight content collections and sidebar compilation | chiama | docs/astro.config.mjs:11 | starlight({ |
| 3 | Mobile and web app | Documentation guide pages | raw source files read from ../<file> by CodeBlock component | legge | docs/src/components/code.astro:15 | const code = await fs.readFile(fileNamePath, 'utf-8'); |

### Documentation analytics, stars, and comments loading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | Documentation reader, Documentation landing page, Documentation guide pages, Static site configuration, GitHub, Giscus, Google Analytics, Google Fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Documentation landing page | Browser page load of / |
| rotta | Documentation guide pages | Browser page load of any Starlight guide route |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | GitHub | Public repository metadata fetched for star badge |
| external message | Giscus | GitHub Discussions comment thread loaded |
| external message | Google Analytics | Pageview beacon transmitted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Documentation reader | Documentation landing page | browser visit to starter.obytes.com | attiva | docs/src/content/docs/index.mdx:27 | <GithubStar /> |
| 2 | Documentation landing page | GitHub | GET repository stargazers_count request | chiama | docs/src/components/GithubStar.astro:93 | fetch("https://api.github.com/repos/obytes/react-native-template-obytes") |
| 3 | Documentation reader | Documentation guide pages | navigation to documentation guide and comment interaction | attiva | docs/src/components/LastUpdated.astro:15 | <Comments /> |
| 4 | Documentation guide pages | Giscus | embedded Discussions comments client script load | chiama | docs/src/components/Comments.astro:14 | <script src="https://giscus.app/client.js" |
| 5 | Documentation guide pages | Static site configuration | shared HTML head tags rendered on every page | usa | docs/astro.config.mjs:29 | head: [ |
| 6 | Static site configuration | Google Analytics | GA4 tracking beacon for property G-GQ45JJD1JC | chiama | docs/astro.config.mjs:67 | trackingId: 'G-GQ45JJD1JC', |
| 7 | Static site configuration | Google Fonts | IBM Plex Mono stylesheet request | chiama | docs/astro.config.mjs:54 | href: 'https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&display=swap', |

### CI unit testing and quality checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Github Actions, Unit test suite, Code quality and doctor checks, Expo doctor report file, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Push or pull_request targeting main/master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Expo doctor report file | Diagnostic markdown generated in .expo/expo-doctor.md |
| external message | GitHub | PR comments, reviewdog annotations, and commit checks posted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Unit test suite | push or PR trigger running pnpm run test:ci | attiva | .github/workflows/test.yml:36 | run: pnpm run test:ci |
| 2 | Unit test suite | GitHub | Jest coverage and JUnit summary PR comment | chiama | .github/workflows/test.yml:39 | uses: MishaKav/jest-coverage-comment@main |
| 3 | Github Actions | Code quality and doctor checks | push or PR trigger for ESLint, tsc, expo-doctor, and image compression | attiva | .github/workflows/lint-ts.yml:49 | run: pnpm run lint |
| 4 | Code quality and doctor checks | Expo doctor report file | Markdown diagnostic output written to .expo/expo-doctor.md | scrive | .github/scripts/expo-doctor.sh:12 | > "$output_file" |
| 5 | Expo doctor report file | Code quality and doctor checks | diagnostic markdown body read for PR comment | legge | .github/workflows/expo-doctor.yml:61 | path: .expo/expo-doctor.md |
| 6 | Code quality and doctor checks | GitHub | reviewdog lint/tsc annotations, sticky expo-doctor comment, and compressed image PR | chiama | .github/workflows/expo-doctor.yml:58 | uses: marocchino/sticky-pull-request-comment@v2 |

### Android E2E testing on emulator and Maestro Cloud

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Github Actions, Android E2E test suite, Android device, Maestro Cloud |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Labeled pull_request (android-test-github / android-test-maestro-cloud) or workflow_dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Android device | Maestro flows verified on Android API 29 emulator with JUnit report |
| external message | Maestro Cloud | Cloud Android E2E test run executed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Android E2E test suite | workflow_dispatch or labeled PR trigger building release APK via Gradle | attiva | .github/actions/setup-jdk-generate-apk/action.yml:42 | ./gradlew assembleRelease --no-daemon |
| 2 | Android E2E test suite | Android device | adb install app-release.apk and Maestro UI flow execution on emulator | chiama | .github/workflows/e2e-android.yml:105 | $HOME/.maestro/bin/maestro test .maestro/ |
| 3 | Android E2E test suite | Maestro Cloud | release APK and .maestro flows uploaded with MAESTRO_CLOUD_API_KEY | chiama | .github/workflows/e2e-android-maestro.yml:47 | uses: mobile-dev-inc/action-maestro-cloud@v1.4.1 |

### Version bump, GitHub release, and EAS build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Developer, Github Actions, Version and release pipeline, GitHub, EAS cloud build pipeline, Expo.dev EAS |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Manual dispatch of New App Version or EAS Production Build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | New version tag and GitHub Release published |
| external message | Expo.dev EAS | Cloud Android/iOS build queued on EAS |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | manual workflow_dispatch selecting patch, minor, or major release | attiva | .github/workflows/new-app-version.yml:25 | workflow_dispatch: |
| 2 | Github Actions | Version and release pipeline | pnpm app-release invocation and tag-triggered release job | attiva | .github/workflows/new-app-version.yml:65 | pnpm app-release ${{ github.event.inputs.release-type }} |
| 3 | Version and release pipeline | GitHub | git version tag push and published GitHub Release with notes | chiama | .github/workflows/new-github-release.yml:31 | uses: ncipollo/release-action@v1 |
| 4 | GitHub | EAS cloud build pipeline | release published event triggering preview EAS build | attiva | .github/workflows/eas-build-preview.yml:19 | types: [published] |
| 5 | Github Actions | EAS cloud build pipeline | workflow_dispatch trigger for preview or production EAS build | attiva | .github/workflows/eas-build-prod.yml:40 | uses: ./.github/actions/eas-build |
| 6 | EAS cloud build pipeline | Expo.dev EAS | authenticated EAS Android and iOS build submission | chiama | .github/actions/eas-build/action.yml:72 | pnpm build:${{ inputs.APP_ENV }}:android |

### Scheduled stale issue triage

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Stale issue scheduler, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Stale issue scheduler | Daily cron schedule 0 0 * * * |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | Inactive issues and pull requests labeled stale or closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stale issue scheduler | GitHub | stale label application and auto-close after inactivity threshold | chiama | .github/workflows/stale.yml:16 | uses: actions/stale@v1 |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| npm-package | cli | cli/package.json |
| npm-package | docs | docs/package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| obytesapp | . | pnpm | package.json | pnpm-lock.yaml | typescript, javascript, css, json, yaml, shell, markdown | `[{"tool": "pnpm", "version": "10.12.3", "declared_in": "package.json"}, {"tool": "node", "version": "20", "declared_in": ".github/actions/setup-node-pnpm-install/action.yml"}, {"tool": "java", "version": "17", "declared_in": ".github/actions/setup-jdk-generate-apk/action.yml"}]` | typescript, javascript, pnpm, expo, expo-router, expo-dev-client, expo-image, expo-localization, expo-font, expo-splash-screen, react, react-native, react-native-web, metro, tailwindcss, uniwind, tailwind-variants, zustand, react-native-mmkv, react-native-nitro-modules, tanstack-query, tanstack-form, react-query-kit, axios, zod, i18next, react-i18next, flash-list, react-native-reanimated, react-native-gesture-handler, react-native-keyboard-controller, moti, bottom-sheet, jest, jest-expo, testing-library, maestro, eslint, husky, commitlint, lint-staged, eas | `{"command": "expo start", "declared_in": "package.json:12"}` | `{"command": "pnpm run test:ci", "declared_in": ".github/workflows/test.yml:36", "runner": "jest", "source": "ci"}` |
| create-obytes-app | cli | pnpm | cli/package.json | cli/pnpm-lock.yaml | javascript, json, markdown |  | nodejs, javascript, pnpm, consola, fs-extra | `{"command": "node .", "declared_in": "cli/package.json:12"}` |  |
| ossified-orbit | docs | pnpm | docs/package.json | docs/pnpm-lock.yaml | astro, typescript, javascript, css, mdx, markdown, json |  | astro, starlight, starlight-llms-txt, vite, typescript, pnpm, giscus, google-analytics | `{"command": "astro dev", "declared_in": "docs/package.json:6"}` |  |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| build-file-read | ossified-orbit | obytesapp | docs/src/components/code.astro:15 |

## 8. External services and projects

| name | type | declared_in | used_by | registry |
| --- | --- | --- | --- | --- |
| Posts REST API | servizio o API | src/lib/api/client.tsx:4, env.ts:13 | src/features/feed/api.ts::usePosts, src/features/feed/api.ts::usePost, src/features/feed/api.ts::useAddPost |  |
|  | servizio o API | src/features/feed/components/post-card.tsx:9 | src/features/feed/components/post-card.tsx::PostCard | unsplash |
|  | servizio o API | app.config.ts:12, eas.json:5, .github/actions/eas-build/action.yml:65 | app.config.ts, .github/actions/eas-build/action.yml | expodev |
|  | servizio o API | cli/clone-repo.js:7, cli/clone-repo.js:25, docs/src/components/GithubStar.astro:93, .github/workflows/new-github-release.yml:31 | cli/clone-repo.js::getLatestRelease, cli/clone-repo.js::cloneLastTemplateRelease, docs/src/components/GithubStar.astro, .github/workflows/new-github-release.yml, .github/workflows/stale.yml | github |
|  | servizio o API | .github/workflows/test.yml:24, .github/workflows/e2e-android.yml:51, .github/workflows/stale.yml:5 | .github/workflows/test.yml, .github/workflows/e2e-android.yml, .github/workflows/stale.yml | github.actions |
| Maestro Cloud | servizio o API | .github/workflows/e2e-android-maestro.yml:47 | .github/workflows/e2e-android-maestro.yml |  |
|  | servizio o API | docs/astro.config.mjs:60, docs/astro.config.mjs:67 | docs/astro.config.mjs | google.analytics |
| Giscus | servizio o API | docs/src/components/Comments.astro:14 | docs/src/components/Comments.astro, docs/src/components/LastUpdated.astro |  |
| Google Fonts | servizio o API | docs/astro.config.mjs:40, docs/astro.config.mjs:54 | docs/astro.config.mjs |  |

## 9. Entry points

### route

None.

### page

| module | route | template | rendered_by | at |
| --- | --- | --- | --- | --- |
| obytesapp | / | src/app/(app)/index.tsx | src/features/feed/feed-screen.tsx::FeedScreen | src/app/(app)/index.tsx:1 |
| obytesapp | /style | src/app/(app)/style.tsx | src/features/style-demo/style-screen.tsx::StyleScreen | src/app/(app)/style.tsx:1 |
| obytesapp | /settings | src/app/(app)/settings.tsx | src/features/settings/settings-screen.tsx::SettingsScreen | src/app/(app)/settings.tsx:1 |
| obytesapp | /onboarding | src/app/onboarding.tsx | src/features/onboarding/onboarding-screen.tsx::OnboardingScreen | src/app/onboarding.tsx:1 |
| obytesapp | /login | src/app/login.tsx | src/features/auth/login-screen.tsx::LoginScreen | src/app/login.tsx:1 |
| obytesapp | /feed/[id] | src/app/feed/[id].tsx | src/features/feed/post-detail-screen.tsx::PostDetailScreen | src/app/feed/[id].tsx:1 |
| obytesapp | /feed/add-post | src/app/feed/add-post.tsx | src/features/feed/add-post-screen.tsx::AddPostScreen | src/app/feed/add-post.tsx:1 |
| obytesapp | /[...messing] | src/app/[...messing].tsx | src/app/[...messing].tsx::NotFoundScreen | src/app/[...messing].tsx:5 |
| obytesapp | /+html | src/app/+html.tsx | src/app/+html.tsx::Root | src/app/+html.tsx:7 |
| ossified-orbit | / | docs/src/content/docs/index.mdx |  | docs/src/content/docs/index.mdx:1 |

### layout

| module | template | symbol | at |
| --- | --- | --- | --- |
| obytesapp | src/app/_layout.tsx | src/app/_layout.tsx::RootLayout | src/app/_layout.tsx:37 |
| obytesapp | src/app/(app)/_layout.tsx | src/app/(app)/_layout.tsx::TabLayout | src/app/(app)/_layout.tsx:13 |

### main

| module | what | at | symbol |
| --- | --- | --- | --- |
| obytesapp | Expo Router entry point (expo-router/entry) | package.json:10 |  |
| create-obytes-app | CLI scaffolder bin entry point (create-obytes-app) | cli/index.js:8 | cli/index.js::createObytesApp |
| obytesapp | Shell script to build and install release Android APK via Gradle and adb | scripts/genrate-apk-and-install:1 |  |

### scheduled

| module | what | cron | at |
| --- | --- | --- | --- |
| obytesapp | Daily stale issue and PR triage workflow | 0 0 * * * | .github/workflows/stale.yml:5 |

### event

| module | what | trigger | at |
| --- | --- | --- | --- |
| obytesapp | Jest CI test workflow | push, pull_request | .github/workflows/test.yml:15 |
| obytesapp | ESLint CI workflow | push, pull_request | .github/workflows/lint-ts.yml:15 |
| obytesapp | TypeScript type-check CI workflow | push, pull_request | .github/workflows/type-check.yml:15 |
| obytesapp | Expo Doctor dependency health workflow | push, pull_request (package.json, pnpm-lock.yaml) | .github/workflows/expo-doctor.yml:13 |
| obytesapp | Automated image compression workflow | push (images), workflow_dispatch | .github/workflows/compress-images.yml:12 |
| obytesapp | Gradle APK build and Android emulator Maestro E2E workflow | pull_request (label android-test-github), workflow_dispatch | .github/workflows/e2e-android.yml:17 |
| obytesapp | Gradle APK build and Maestro Cloud E2E workflow | pull_request (label android-test-maestro-cloud), workflow_dispatch | .github/workflows/e2e-android-maestro.yml:15 |
| obytesapp | EAS APK download and Android emulator Maestro E2E workflow | workflow_dispatch | .github/workflows/e2e-android-eas-build.yml:15 |
| obytesapp | Preview EAS build workflow | release published, workflow_dispatch | .github/workflows/eas-build-preview.yml:16 |
| obytesapp | Production EAS build workflow | workflow_dispatch | .github/workflows/eas-build-prod.yml:16 |
| obytesapp | Manual semantic version bump and git tag workflow | workflow_dispatch | .github/workflows/new-app-version.yml:24 |
| obytesapp | Tag-triggered GitHub Release creation workflow | push tags | .github/workflows/new-github-release.yml:13 |

### test

| module | runner | at |
| --- | --- | --- |
| obytesapp | jest | src/components/ui/button.test.tsx:10 |
| obytesapp | jest | src/components/ui/checkbox.test.tsx:1 |
| obytesapp | jest | src/components/ui/input.test.tsx:1 |
| obytesapp | jest | src/components/ui/select.test.tsx:1 |
| obytesapp | jest | src/features/auth/components/login-form.test.tsx:1 |
| obytesapp | maestro | .maestro/auth/onboarding.yaml:1 |
| obytesapp | maestro | .maestro/auth/login-with-validation.yaml:1 |
| obytesapp | maestro | .maestro/app/tabs.yaml:1 |
| obytesapp | maestro | .maestro/app/create-post.yaml:1 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| Posts REST API | GET /posts to load the posts feed via Axios client | src/features/feed/api.ts:20 |
| Posts REST API | GET /posts/:id to load a single post detail via Axios client | src/features/feed/api.ts:31 |
| Posts REST API | POST /posts/add to create a new post via Axios client | src/features/feed/api.ts:42 |
| unsplash | Fetches random hardcoded Unsplash cover images for PostCard items | src/features/feed/components/post-card.tsx:28 |
| github | Fetches latest release tag from GitHub Releases API | cli/clone-repo.js:6 |
| github | Shallow-clones obytes/react-native-template-obytes at the latest release tag | cli/clone-repo.js:25 |
| github | Fetches repository stargazers_count from GitHub REST API | docs/src/components/GithubStar.astro:93 |
| Giscus | Loads Giscus client script bound to GitHub Discussions Docs Comments category | docs/src/components/Comments.astro:14 |
| google.analytics | Loads @minimal-analytics/ga4 from jsDelivr for GA4 property G-GQ45JJD1JC | docs/astro.config.mjs:60 |
| Google Fonts | Loads IBM Plex Mono web font stylesheet for documentation site | docs/astro.config.mjs:54 |
| expodev | Submits non-interactive Android EAS cloud build | .github/actions/eas-build/action.yml:72 |
| expodev | Submits non-interactive iOS EAS cloud build | .github/actions/eas-build/action.yml:77 |
| Maestro Cloud | Uploads Android release APK and Maestro flows to Maestro Cloud | .github/workflows/e2e-android-maestro.yml:47 |
| github | Creates published GitHub Release with generated release notes on tag push | .github/workflows/new-github-release.yml:31 |
| github | Marks and closes inactive GitHub issues and pull requests on daily schedule | .github/workflows/stale.yml:16 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| mmkv/token | MMKV key-value entry | src/lib/auth/utils.tsx:3, src/lib/storage.tsx:3 | entità | src/lib/auth/utils.tsx::setToken, src/lib/auth/utils.tsx::removeToken, src/features/auth/use-auth-store.tsx::signIn, src/features/auth/use-auth-store.tsx::signOut | src/lib/auth/utils.tsx::getToken, src/features/auth/use-auth-store.tsx::hydrateAuth |
| mmkv/IS_FIRST_TIME | MMKV boolean entry | src/lib/hooks/use-is-first-time.tsx:5, src/lib/storage.tsx:3 | entità | src/features/onboarding/onboarding-screen.tsx::OnboardingScreen | src/app/(app)/_layout.tsx::TabLayout, src/lib/hooks/use-is-first-time.tsx::useIsFirstTime |
| mmkv/SELECTED_THEME | MMKV string entry | src/lib/hooks/use-selected-theme.tsx:7, src/lib/storage.tsx:3 | entità | src/lib/hooks/use-selected-theme.tsx::useSelectedTheme, src/features/settings/components/theme-item.tsx::ThemeItem | src/lib/hooks/use-selected-theme.tsx::loadSelectedTheme, src/lib/hooks/use-selected-theme.tsx::useSelectedTheme |
| mmkv/local | MMKV string entry | src/lib/i18n/utils.tsx:16, src/lib/storage.tsx:3 | entità | src/lib/i18n/utils.tsx::useSelectedLanguage, src/features/settings/components/language-item.tsx::LanguageItem | src/lib/i18n/utils.tsx::getLanguage, src/lib/i18n/index.tsx:14, src/lib/i18n/utils.tsx::useSelectedLanguage |
| filesystem/expo-doctor-report | Markdown diagnostic file (.expo/expo-doctor.md) | .github/scripts/expo-doctor.sh:8 | filesystem | .github/scripts/expo-doctor.sh:12 | .github/workflows/expo-doctor.yml:61 |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| env.ts:7, eas.json:19, package.json:20 | EXPO_PUBLIC_APP_ENV | env.ts:23, app.config.ts:15 |
| env.ts:13 | EXPO_PUBLIC_API_URL | env.ts:57, src/lib/api/client.tsx:5 |
| env.ts:14 | EXPO_PUBLIC_ASSOCIATED_DOMAIN | env.ts:58 |
| env.ts:15 | EXPO_PUBLIC_VAR_NUMBER | env.ts:59 |
| env.ts:16 | EXPO_PUBLIC_VAR_BOOL | env.ts:60 |
| env.ts:19 | APP_BUILD_ONLY_VAR | env.ts:61 |
| env.ts:47, package.json:21 | STRICT_ENV_VALIDATION | env.ts:47 |
| package.json:36 | SKIP_BRANCH_PROTECTION | .husky/pre-commit:8 |
| package.json:46, .github/workflows/e2e-android.yml:105 | APP_ID | .maestro/app/create-post.yaml:1, .maestro/auth/onboarding.yaml:1 |
| .github/actions/setup-jdk-generate-apk/action.yml:21, .github/actions/eas-build/action.yml:28 | APP_ENV | .github/actions/setup-jdk-generate-apk/action.yml:47, .github/actions/eas-build/action.yml:72 |
| .github/actions/setup-jdk-generate-apk/action.yml:46 | EXPO_NO_DOTENV | .github/actions/setup-jdk-generate-apk/action.yml:46 |
| .github/workflows/eas-build-preview.yml:44, .github/workflows/eas-build-prod.yml:43 | EXPO_TOKEN | .github/actions/eas-build/action.yml:58, .github/actions/eas-build/action.yml:68 |
| .github/workflows/e2e-android-maestro.yml:49 | MAESTRO_CLOUD_API_KEY | .github/workflows/e2e-android-maestro.yml:49 |
| .github/workflows/new-app-version.yml:45 | GH_TOKEN | .github/workflows/new-app-version.yml:53 |
| .github/workflows/type-check.yml:48 | REVIEWDOG_GITHUB_API_TOKEN | .github/workflows/type-check.yml:48 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | before | env | shell | note | also_in | port | surface | configured_in | runner | scope | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | obytesapp |  |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/actions/setup-node-pnpm-install/action.yml:28 | run: pnpm install --frozen-lockfile | Installs root obytesapp dependencies cleanly from pnpm-lock.yaml in CI. | `{"files": [{"name": "pnpm-lock.yaml", "at": "pnpm-lock.yaml"}], "tools": [{"name": "pnpm", "at": ".github/actions/setup-node-pnpm-install/action.yml:19"}, {"name": "node", "at": ".github/actions/setup-node-pnpm-install/action.yml:24"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | obytesapp |  | .husky/post-merge | . | pnpm, install | project | dichiarato | .husky/post-merge:11 | pnpm install | Installs or updates root dependencies after merging lockfile changes. | `{"tools": [{"name": "pnpm", "at": "package.json:5"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | obytesapp |  |  | . | npx, only-allow, pnpm | project | dichiarato | package.json:19 | "preinstall": "npx only-allow pnpm", | Enforces pnpm as the sole package manager during install. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | obytesapp |  |  | . | husky | project | dichiarato | package.json:35 | "prepare": "husky", | Activates Husky git hooks on dependency installation. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | obytesapp |  |  | . | pnpm, expo, prebuild | project | dichiarato | package.json:13 | "prebuild": "pnpm expo prebuild", | Generates native ios/ and android/ projects via Expo Continuous Native Generation. | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": ".github/actions/setup-node-pnpm-install/action.yml:28"}], "env": [{"name": "EXPO_PUBLIC_APP_ENV", "at": "env.ts:23"}, {"name": "EXPO_PUBLIC_API_URL", "at": "env.ts:57"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | obytesapp |  |  | . | pnpm, run, prebuild | ci | dichiarato | .github/workflows/expo-doctor.yml:48 | run: pnpm run prebuild | Runs Expo prebuild in the Expo Doctor CI workflow before running doctor checks. |  | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-node-pnpm-install/action.yml:28"}]` |  |  |  |  |  |  |  |  |  |  |
| prepares | obytesapp |  |  | . | cross-env, EXPO_PUBLIC_APP_ENV=development, STRICT_ENV_VALIDATION=1, pnpm, run, prebuild | project | dichiarato | package.json:22 | "prebuild:development": "cross-env EXPO_PUBLIC_APP_ENV=development STRICT_ENV_VALIDATION=1 pnpm run prebuild", | Prebuilds native iOS and Android folders for the development environment with strict Zod env validation. | `{"env": [{"name": "EXPO_PUBLIC_APP_ENV", "at": "package.json:22"}, {"name": "STRICT_ENV_VALIDATION", "at": "package.json:22"}, {"name": "EXPO_PUBLIC_API_URL", "at": "env.ts:13"}]}` | not measured |  | `{"EXPO_PUBLIC_APP_ENV": "development", "STRICT_ENV_VALIDATION": "1"}` |  |  |  |  |  |  |  |  |  |
| prepares | obytesapp |  |  | . | cross-env, EXPO_PUBLIC_APP_ENV=preview, STRICT_ENV_VALIDATION=1, pnpm, run, prebuild | project | dichiarato | package.json:21 | "prebuild:preview": "cross-env EXPO_PUBLIC_APP_ENV=preview STRICT_ENV_VALIDATION=1 pnpm run prebuild", | Prebuilds native iOS and Android folders for the preview environment with strict Zod env validation. | `{"env": [{"name": "EXPO_PUBLIC_APP_ENV", "at": "package.json:21"}, {"name": "STRICT_ENV_VALIDATION", "at": "package.json:21"}, {"name": "EXPO_PUBLIC_API_URL", "at": "env.ts:13"}]}` | not measured |  | `{"EXPO_PUBLIC_APP_ENV": "preview", "STRICT_ENV_VALIDATION": "1"}` |  |  |  |  |  |  |  |  |  |
| prepares | obytesapp |  |  | . | cross-env, EXPO_PUBLIC_APP_ENV=production, STRICT_ENV_VALIDATION=1, pnpm, run, prebuild | project | dichiarato | package.json:26 | "prebuild:production": "cross-env EXPO_PUBLIC_APP_ENV=production STRICT_ENV_VALIDATION=1 pnpm run prebuild", | Prebuilds native iOS and Android folders for the production environment with strict Zod env validation. | `{"env": [{"name": "EXPO_PUBLIC_APP_ENV", "at": "package.json:26"}, {"name": "STRICT_ENV_VALIDATION", "at": "package.json:26"}, {"name": "EXPO_PUBLIC_API_URL", "at": "env.ts:13"}]}` | not measured |  | `{"EXPO_PUBLIC_APP_ENV": "production", "STRICT_ENV_VALIDATION": "1"}` |  |  |  |  |  |  |  |  |  |
| prepares | obytesapp |  |  | . | pnpm, prebuild:${{ inputs.APP_ENV }} | ci | dichiarato | .github/actions/setup-jdk-generate-apk/action.yml:39 | pnpm prebuild:${{ inputs.APP_ENV }} | Runs environment-specific Expo prebuild inside the Android APK generation composite action. | `{"env": [{"name": "APP_ENV", "at": ".github/actions/setup-jdk-generate-apk/action.yml:47"}, {"name": "EXPO_NO_DOTENV", "at": ".github/actions/setup-jdk-generate-apk/action.yml:46"}]}` | not measured |  |  | yes | Composite action defaults APP_ENV to staging, whereas package.json defines prebuild:development, prebuild:preview, and prebuild:production. |  |  |  |  |  |  |  |
| prepares | obytesapp |  |  | . | curl, -Ls, 'https://get.maestro.mobile.dev', \|, bash | project | dichiarato | package.json:45 | "install-maestro": "curl -Ls 'https://get.maestro.mobile.dev' \| bash", | Downloads and installs the Maestro mobile UI test CLI. |  | not measured |  |  | yes |  |  |  |  |  |  |  |  |
| prepares | obytesapp |  |  | . | npm, run, install-maestro | ci | dichiarato | .github/workflows/e2e-android.yml:60 | run: npm run install-maestro | Installs Maestro CLI on the macOS GitHub Actions runner before running Android emulator E2E tests. |  | not measured |  |  |  |  | .github/workflows/e2e-android-eas-build.yml:52 |  |  |  |  |  |  |
| starts | obytesapp | Mobile and web app |  | . | expo, start | project | dichiarato | package.json:12 | "start": "expo start", | Starts the Expo Metro bundler serving development iOS and Android builds. | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": ".github/actions/setup-node-pnpm-install/action.yml:28"}], "env": [{"name": "EXPO_PUBLIC_API_URL", "at": "src/lib/api/client.tsx:5"}]}` | not measured |  |  |  | Plain expo start serves both mobile platforms without fixing one target surface; Metro default port 8081 is not declared in repository config. |  |  |  |  |  |  |  |
| starts | obytesapp | Mobile and web app |  | . | cross-env, EXPO_PUBLIC_APP_ENV=preview, pnpm, run, start | project | dichiarato | package.json:20 | "start:preview": "cross-env EXPO_PUBLIC_APP_ENV=preview pnpm run start", | Starts the Expo Metro bundler with EXPO_PUBLIC_APP_ENV=preview. | `{"env": [{"name": "EXPO_PUBLIC_APP_ENV", "at": "package.json:20"}, {"name": "EXPO_PUBLIC_API_URL", "at": "src/lib/api/client.tsx:5"}]}` | not measured |  | `{"EXPO_PUBLIC_APP_ENV": "preview"}` |  |  |  |  |  |  |  |  |  |
| starts | obytesapp | Mobile and web app |  | . | cross-env, EXPO_PUBLIC_APP_ENV=production, pnpm, run, start | project | dichiarato | package.json:25 | "start:production": "cross-env EXPO_PUBLIC_APP_ENV=production pnpm run start", | Starts the Expo Metro bundler with EXPO_PUBLIC_APP_ENV=production. | `{"env": [{"name": "EXPO_PUBLIC_APP_ENV", "at": "package.json:25"}, {"name": "EXPO_PUBLIC_API_URL", "at": "src/lib/api/client.tsx:5"}]}` | not measured |  | `{"EXPO_PUBLIC_APP_ENV": "production"}` |  |  |  |  |  |  |  |  |  |
| starts | obytesapp | Mobile and web app |  | . | expo, run:android | project | dichiarato | package.json:14 | "android": "expo run:android", | Compiles and launches the native Android development app on an emulator or device. | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": ".github/actions/setup-node-pnpm-install/action.yml:28"}], "env": [{"name": "EXPO_PUBLIC_API_URL", "at": "src/lib/api/client.tsx:5"}], "tools": [{"name": "android-sdk", "at": "app.config.ts:56"}, {"name": "java", "at": ".github/actions/setup-jdk-generate-apk/action.yml:33"}]}` | not measured |  |  |  |  |  |  | android |  |  |  |  |
| starts | obytesapp | Mobile and web app |  | . | cross-env, EXPO_PUBLIC_APP_ENV=preview, pnpm, run, android | project | dichiarato | package.json:23 | "android:preview": "cross-env EXPO_PUBLIC_APP_ENV=preview pnpm run android", | Compiles and launches the native Android app in the preview environment. | `{"env": [{"name": "EXPO_PUBLIC_APP_ENV", "at": "package.json:23"}, {"name": "EXPO_PUBLIC_API_URL", "at": "src/lib/api/client.tsx:5"}]}` | not measured |  | `{"EXPO_PUBLIC_APP_ENV": "preview"}` |  |  |  |  | android |  |  |  |  |
| starts | obytesapp | Mobile and web app |  | . | cross-env, EXPO_PUBLIC_APP_ENV=production, pnpm, run, android | project | dichiarato | package.json:27 | "android:production": "cross-env EXPO_PUBLIC_APP_ENV=production pnpm run android", | Compiles and launches the native Android app in the production environment. | `{"env": [{"name": "EXPO_PUBLIC_APP_ENV", "at": "package.json:27"}, {"name": "EXPO_PUBLIC_API_URL", "at": "src/lib/api/client.tsx:5"}]}` | not measured |  | `{"EXPO_PUBLIC_APP_ENV": "production"}` |  |  |  |  | android |  |  |  |  |
| starts | obytesapp | Mobile and web app |  | . | expo, run:ios | project | dichiarato | package.json:15 | "ios": "expo run:ios", | Compiles and launches the native iOS development app on an iOS simulator or device. | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": ".github/actions/setup-node-pnpm-install/action.yml:28"}], "env": [{"name": "EXPO_PUBLIC_API_URL", "at": "src/lib/api/client.tsx:5"}], "tools": [{"name": "xcode", "at": "package.json:17"}]}` | not measured |  |  |  |  |  |  | ios |  |  |  |  |
| starts | obytesapp | Mobile and web app |  | . | cross-env, EXPO_PUBLIC_APP_ENV=preview, pnpm, run, ios | project | dichiarato | package.json:24 | "ios:preview": "cross-env EXPO_PUBLIC_APP_ENV=preview pnpm run ios", | Compiles and launches the native iOS app in the preview environment. | `{"env": [{"name": "EXPO_PUBLIC_APP_ENV", "at": "package.json:24"}, {"name": "EXPO_PUBLIC_API_URL", "at": "src/lib/api/client.tsx:5"}]}` | not measured |  | `{"EXPO_PUBLIC_APP_ENV": "preview"}` |  |  |  |  | ios |  |  |  |  |
| starts | obytesapp | Mobile and web app |  | . | cross-env, EXPO_PUBLIC_APP_ENV=production, pnpm, run, ios | project | dichiarato | package.json:28 | "ios:production": "cross-env EXPO_PUBLIC_APP_ENV=production pnpm run ios", | Compiles and launches the native iOS app in the production environment. | `{"env": [{"name": "EXPO_PUBLIC_APP_ENV", "at": "package.json:28"}, {"name": "EXPO_PUBLIC_API_URL", "at": "src/lib/api/client.tsx:5"}]}` | not measured |  | `{"EXPO_PUBLIC_APP_ENV": "production"}` |  |  |  |  | ios |  |  |  |  |
| starts | obytesapp | Mobile and web app |  | . | expo, start, --web | project | dichiarato | package.json:16 | "web": "expo start --web", | Starts the Expo Metro web dev server targeting the browser. | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": ".github/actions/setup-node-pnpm-install/action.yml:28"}], "env": [{"name": "EXPO_PUBLIC_API_URL", "at": "src/lib/api/client.tsx:5"}]}` | not measured |  |  |  |  |  |  | web |  |  |  |  |
| builds | obytesapp |  |  | . | eas, build, --profile, development, --platform, ios | project | dichiarato | package.json:29 | "build:development:ios": "eas build --profile development --platform ios", | Triggers a development-profile iOS dev-client cloud build on Expo EAS. | `{"tools": [{"name": "eas-cli", "at": ".github/actions/eas-build/action.yml:67"}]}` | not measured |  |  |  |  |  |  |  | eas.json:38 |  |  |  |
| builds | obytesapp |  |  | . | eas, build, --profile, development, --platform, android | project | dichiarato | package.json:30 | "build:development:android": "eas build --profile development --platform android", | Triggers a development-profile Android dev-client cloud build on Expo EAS. | `{"tools": [{"name": "eas-cli", "at": ".github/actions/eas-build/action.yml:67"}]}` | not measured |  |  |  |  |  |  |  | eas.json:38 |  |  |  |
| builds | obytesapp |  |  | . | eas, build, --profile, preview, --platform, ios | project | dichiarato | package.json:31 | "build:preview:ios": "eas build --profile preview --platform ios", | Triggers a preview-profile iOS cloud build on Expo EAS. | `{"tools": [{"name": "eas-cli", "at": ".github/actions/eas-build/action.yml:67"}]}` | not measured |  |  |  |  |  |  |  | eas.json:22 |  |  |  |
| builds | obytesapp |  |  | . | eas, build, --profile, preview, --platform, android | project | dichiarato | package.json:32 | "build:preview:android": "eas build --profile preview --platform android", | Triggers a preview-profile Android APK cloud build on Expo EAS. | `{"tools": [{"name": "eas-cli", "at": ".github/actions/eas-build/action.yml:67"}]}` | not measured |  |  |  |  |  |  |  | eas.json:22 |  |  |  |
| builds | obytesapp |  |  | . | eas, build, --profile, production, --platform, ios | project | dichiarato | package.json:33 | "build:production:ios": "eas build --profile production --platform ios", | Triggers a production-profile iOS store build on Expo EAS. | `{"tools": [{"name": "eas-cli", "at": ".github/actions/eas-build/action.yml:67"}]}` | not measured |  |  |  |  |  |  |  | eas.json:6 |  |  |  |
| builds | obytesapp |  |  | . | eas, build, --profile, production, --platform, android | project | dichiarato | package.json:34 | "build:production:android": "eas build --profile production --platform android", | Triggers a production-profile Android App Bundle build on Expo EAS. | `{"tools": [{"name": "eas-cli", "at": ".github/actions/eas-build/action.yml:67"}]}` | not measured |  |  |  |  |  |  |  | eas.json:6 |  |  |  |
| builds | obytesapp |  |  | . | pnpm, build:${{ inputs.APP_ENV }}:android, --non-interactive, --no-wait, --message, Build  ${{ inputs.APP_ENV }} ${{ inputs.VERSION }} | ci | dichiarato | .github/actions/eas-build/action.yml:72 | run: pnpm build:${{ inputs.APP_ENV }}:android --non-interactive  --no-wait | Submits a non-interactive Android EAS cloud build from GitHub Actions. | `{"env": [{"name": "EXPO_TOKEN", "at": ".github/actions/eas-build/action.yml:68"}, {"name": "APP_ENV", "at": ".github/actions/eas-build/action.yml:28"}], "tools": [{"name": "eas-cli", "at": ".github/actions/eas-build/action.yml:65"}]}` | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-node-pnpm-install/action.yml:28"}]` |  | yes |  |  |  |  |  |  |  |  |
| builds | obytesapp |  |  | . | pnpm, build:${{ inputs.APP_ENV }}:ios, --non-interactive, --no-wait, --message, Build ${{ inputs.APP_ENV }} ${{ inputs.VERSION }} | ci | dichiarato | .github/actions/eas-build/action.yml:77 | run: pnpm build:${{ inputs.APP_ENV }}:ios --non-interactive  --no-wait | Submits a non-interactive iOS EAS cloud build from GitHub Actions when IOS input is true. | `{"env": [{"name": "EXPO_TOKEN", "at": ".github/actions/eas-build/action.yml:68"}, {"name": "APP_ENV", "at": ".github/actions/eas-build/action.yml:28"}], "tools": [{"name": "eas-cli", "at": ".github/actions/eas-build/action.yml:65"}]}` | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-node-pnpm-install/action.yml:28"}]` |  | yes |  |  |  |  |  |  |  |  |
| builds | obytesapp |  |  | . | ./gradlew, assembleRelease, --no-daemon | ci | dichiarato | .github/actions/setup-jdk-generate-apk/action.yml:42 | ./gradlew assembleRelease --no-daemon | Builds the release Android APK locally in CI for Maestro E2E testing. | `{"env": [{"name": "APP_ENV", "at": ".github/actions/setup-jdk-generate-apk/action.yml:47"}, {"name": "EXPO_NO_DOTENV", "at": ".github/actions/setup-jdk-generate-apk/action.yml:46"}], "tools": [{"name": "java", "at": ".github/actions/setup-jdk-generate-apk/action.yml:33"}, {"name": "gradle", "at": ".github/actions/setup-jdk-generate-apk/action.yml:35"}]}` | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-node-pnpm-install/action.yml:28"}, {"root": ".", "argv": ["pnpm", "prebuild:${{ inputs.APP_ENV }}"], "declared_in": ".github/actions/setup-jdk-generate-apk/action.yml:39"}]` |  |  | Runs inside the generated android/ directory after cd android (android/ is absent until Expo prebuild runs). |  |  |  |  |  |  |  |
| builds | obytesapp |  | scripts/genrate-apk-and-install | . | ./android/gradlew, assembleRelease, -p, ./android | project | dichiarato | scripts/genrate-apk-and-install:3 | ./android/gradlew assembleRelease -p ./android | Builds a release Android APK via Gradle from the local helper script. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | obytesapp |  |  | . | jest | project | dichiarato | package.json:41 | "test": "jest", | Runs the Jest and React Native Testing Library unit test suite. | `{"commands": [{"name": "pnpm install --frozen-lockfile", "at": ".github/actions/setup-node-pnpm-install/action.yml:28"}]}` | not measured |  |  |  |  |  |  |  | jest.config.js:1 | jest | unit |  |
| tests | obytesapp |  |  | . | pnpm, run, test, --coverage | project | dichiarato | package.json:43 | "test:ci": "pnpm run test --coverage", | Runs the Jest unit test suite and writes coverage and JUnit reports. |  | not measured |  |  |  |  |  |  |  | jest.config.js:1 | jest | unit |  |
| tests | obytesapp |  |  | . | pnpm, run, test, --watch | project | dichiarato | package.json:44 | "test:watch": "pnpm run test --watch", | Runs Jest in interactive watch mode. |  | not measured |  |  |  |  |  |  |  | jest.config.js:1 | jest | unit | yes |
| tests | obytesapp |  |  | . | pnpm, run, test:ci | ci | dichiarato | .github/workflows/test.yml:36 | run: pnpm run test:ci | Runs the Jest unit test suite with coverage in GitHub Actions. | `{"tools": [{"name": "pnpm", "at": ".github/actions/setup-node-pnpm-install/action.yml:19"}, {"name": "node", "at": ".github/actions/setup-node-pnpm-install/action.yml:24"}]}` | not measured | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-node-pnpm-install/action.yml:28"}]` |  |  |  |  |  |  | jest.config.js:1 | jest | unit |  |
| tests | obytesapp | Mobile and web app |  | . | maestro, test, .maestro/, -e, APP_ID=com.obytes.development | project | dichiarato | package.json:46 | "e2e-test": "maestro test .maestro/ -e APP_ID=com.obytes.development" | Runs the Maestro mobile UI test flows locally against the development build (com.obytes.development). | `{"env": [{"name": "APP_ID", "at": "package.json:46"}], "tools": [{"name": "maestro", "at": "package.json:45"}]}` | not measured |  |  |  | Platform-agnostic mobile E2E script supporting either iOS or Android (via .maestro/utils/hide-keyboard.yaml), so surface is omitted. |  |  |  | .maestro/config.yaml:1 | maestro | ui |  |
| tests | obytesapp | Mobile and web app |  | . | $HOME/.maestro/bin/maestro, test, .maestro/, --env=APP_ID=com.obytes.staging, --format, junit | ci | dichiarato | .github/workflows/e2e-android.yml:105 | $HOME/.maestro/bin/maestro test .maestro/ --env=APP_ID=com.obytes.staging  --format junit | Runs Maestro E2E flows on an Android API 29 emulator in GitHub Actions after installing app-release.apk via adb. | `{"env": [{"name": "APP_ID", "at": ".github/workflows/e2e-android.yml:105"}], "tools": [{"name": "android-emulator", "at": ".github/workflows/e2e-android.yml:94"}, {"name": "maestro", "at": ".github/workflows/e2e-android.yml:60"}]}` | not measured | `[{"root": ".", "argv": ["npm", "run", "install-maestro"], "declared_in": ".github/workflows/e2e-android.yml:60"}]` |  | yes |  | .github/workflows/e2e-android-eas-build.yml:97 |  | android | .maestro/config.yaml:1 | maestro | ui |  |
| starts | create-obytes-app | Project scaffolding CLI |  | cli | node, . | project | dichiarato | cli/package.json:12 | "start": "node ." | Runs the create-obytes-app Node.js scaffolding CLI (expects a project name argument). |  | not measured |  |  |  | Plain CLI program without a graphical or terminal UI surface. |  |  |  |  |  |  |  |
| starts | ossified-orbit | Documentation site |  | docs | astro, dev | project | dichiarato | docs/package.json:6 | "dev": "astro dev", | Starts the Astro Starlight local documentation dev server. |  | not measured |  |  |  | No port is configured in docs/astro.config.mjs (Astro 5 defaults to 4321; boilerplate docs/README.md:43 still mentions localhost:3000). | docs/package.json:7 |  | web | docs/astro.config.mjs:8 |  |  |  |
| starts | ossified-orbit | Documentation site |  | docs | astro, preview | project | dichiarato | docs/package.json:9 | "preview": "astro preview", | Serves the built Astro Starlight documentation site locally for preview. |  | not measured |  |  |  |  |  |  | web | docs/astro.config.mjs:8 |  |  |  |
| builds | ossified-orbit |  |  | docs | astro, build | project | dichiarato | docs/package.json:8 | "build": "astro build", | Builds the static Astro Starlight documentation site and llms.txt output into docs/dist/. |  | not measured |  |  |  |  |  |  |  | docs/astro.config.mjs:8 |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | in_daodan | whole_system | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | create-obytes-app |  | cli | pnpm, install, --frozen-lockfile | proposal | proposto | Installs create-obytes-app CLI dependencies from cli/pnpm-lock.yaml. | cli/ is a standalone pnpm package with its own cli/pnpm-lock.yaml and declares no install script. | cli/package.json:23, cli/pnpm-lock.yaml:1 | not measured |  |  |
| debug | create-obytes-app | Project scaffolding CLI | cli | node, --inspect, . | proposal | proposto | Runs the create-obytes-app CLI with the Node.js V8 inspector attached. | Node.js documented runtime convention for attaching an inspector to the CLI start command node . | cli/package.json:12, cli/index.js:1 | not measured |  |  |
| prepares | ossified-orbit |  | docs | pnpm, install, --frozen-lockfile | proposal | proposto | Installs Astro Starlight documentation site dependencies from docs/pnpm-lock.yaml. | docs/ is a standalone pnpm package with its own docs/pnpm-lock.yaml and declares no install script. | docs/package.json:12, docs/pnpm-lock.yaml:1 | not measured |  |  |
| starts |  |  | . | pnpm, run, start | proposal | proposto | Starts the documentation dev server and Expo Metro bundler together for full local repository development. | No single script starts the Expo app and standalone Astro docs site together; both independent pnpm packages must install dependencies and launch their dev servers. | package.json:12, docs/package.json:6 | not measured | yes | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-node-pnpm-install/action.yml:28"}, {"root": "docs", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": null, "rests_on": ["docs/package.json:12", "docs/pnpm-lock.yaml:1"]}, {"root": "docs", "argv": ["pnpm", "run", "dev"], "declared_in": "docs/package.json:6"}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXPO_PUBLIC_APP_ENV | Active Expo application environment (development, preview, or production) selecting bundle ID, Android package, URL scheme, and app icon badge. | no | obytesapp | starts, prepares, builds | env.ts:23, app.config.ts:15 | no | env.ts:23 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "script", "at": "package.json:20", "how": "literal"}, {"where": "deployment", "at": "eas.json:19", "how": "literal"}]` |  |
| EXPO_PUBLIC_API_URL | Base URL for the Axios Posts REST API client; must be a valid URL when STRICT_ENV_VALIDATION=1. | no | obytesapp | starts, prepares, builds | env.ts:57, src/lib/api/client.tsx:5 | yes | env.ts:57 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| EXPO_PUBLIC_ASSOCIATED_DOMAIN | Optional associated domain URL declared in the Zod environment schema. | no | obytesapp | starts, builds | env.ts:58 | no |  |  | universal links associated domain |
| EXPO_PUBLIC_VAR_NUMBER | Example numeric public environment variable parsed by env.ts (defaults to 0). | no | obytesapp | starts, prepares, builds | env.ts:59 | no | env.ts:59 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| EXPO_PUBLIC_VAR_BOOL | Example boolean public environment variable parsed by env.ts (true only when equal to 'true'). | no | obytesapp | starts, prepares, builds | env.ts:60 | no | env.ts:60 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| APP_BUILD_ONLY_VAR | Optional build-time-only variable exposed for app.config.ts usage without the EXPO_PUBLIC_ client prefix. | no | obytesapp | prepares, builds | env.ts:61 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| SECRET_KEY | Build-only secret variable present in the committed .env file and documented in environment-vars-config.mdx, not currently read by env.ts. | yes | obytesapp | builds | docs/src/content/docs/getting-started/environment-vars-config.mdx:28 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| STRICT_ENV_VALIDATION | Enables strict Zod schema validation that throws on missing or invalid env vars when set to '1'. | no | obytesapp | prepares | env.ts:47 | no | env.ts:47 | `[{"where": "script", "at": "package.json:21", "how": "literal"}, {"where": "script", "at": "package.json:22", "how": "literal"}, {"where": "script", "at": "package.json:26", "how": "literal"}]` |  |
| SKIP_BRANCH_PROTECTION | Allows the np app-release script to commit directly on protected branches without failing the Husky pre-commit hook. | no | obytesapp | release | .husky/pre-commit:8 | no |  | `[{"where": "script", "at": "package.json:36", "how": "literal"}]` | bypass main/master pre-commit guard during release |
| APP_ID | Mobile application package/bundle identifier passed to Maestro UI test flows. | no | obytesapp | tests | .maestro/auth/onboarding.yaml:1, .maestro/auth/login-with-validation.yaml:1, .maestro/app/tabs.yaml:1, .maestro/app/create-post.yaml:1 | yes |  | `[{"where": "script", "at": "package.json:46", "how": "literal"}, {"where": "ci", "at": ".github/workflows/e2e-android.yml:105", "how": "literal"}, {"where": "ci", "at": ".github/workflows/e2e-android-eas-build.yml:97", "how": "literal"}, {"where": "ci", "at": ".github/workflows/e2e-android-maestro.yml:52", "how": "literal"}]` |  |
| APP_ENV | Target environment name passed to CI composite actions for prebuild, Gradle APK generation, and EAS cloud builds. | no | obytesapp | prepares, builds, tests | .github/actions/setup-jdk-generate-apk/action.yml:39, .github/actions/setup-jdk-generate-apk/action.yml:47, .github/actions/eas-build/action.yml:72, .github/actions/eas-build/action.yml:77 | no | .github/actions/setup-jdk-generate-apk/action.yml:24 | `[{"where": "ci", "at": ".github/workflows/e2e-android.yml:40", "how": "literal"}, {"where": "ci", "at": ".github/workflows/e2e-android-maestro.yml:38", "how": "literal"}, {"where": "ci", "at": ".github/workflows/eas-build-preview.yml:43", "how": "literal"}, {"where": "ci", "at": ".github/workflows/eas-build-prod.yml:42", "how": "literal"}]` |  |
| EXPO_NO_DOTENV | Disables Expo CLI automatic .env file loading during CI Gradle APK builds. | no | obytesapp | prepares, builds | .github/actions/setup-jdk-generate-apk/action.yml:46 | no | .github/actions/setup-jdk-generate-apk/action.yml:46 | `[{"where": "ci", "at": ".github/actions/setup-jdk-generate-apk/action.yml:46", "how": "literal"}]` |  |
| EXPO_TOKEN | Expo account access token required by expo/expo-github-action to submit EAS builds. | yes | obytesapp | builds, release | .github/actions/eas-build/action.yml:58, .github/actions/eas-build/action.yml:68, .github/workflows/eas-build-preview.yml:28, .github/workflows/eas-build-prod.yml:26 | yes |  | `[{"where": "ci", "at": ".github/workflows/eas-build-preview.yml:44", "how": "secret"}, {"where": "ci", "at": ".github/workflows/eas-build-prod.yml:43", "how": "secret"}]` |  |
| MAESTRO_CLOUD_API_KEY | Maestro Cloud API key authenticating APK and flow uploads in e2e-android-maestro.yml. | yes | obytesapp | tests | .github/workflows/e2e-android-maestro.yml:49 | yes |  | `[{"where": "ci", "at": ".github/workflows/e2e-android-maestro.yml:49", "how": "secret"}]` |  |
| GH_TOKEN | GitHub personal access token with repository write access used to check out and push version tags in new-app-version.yml. | yes | obytesapp | release | .github/workflows/new-app-version.yml:45, .github/workflows/new-app-version.yml:53 | yes |  | `[{"where": "ci", "at": ".github/workflows/new-app-version.yml:48", "how": "reference"}, {"where": "ci", "at": ".github/workflows/new-app-version.yml:53", "how": "secret"}]` |  |
| REVIEWDOG_GITHUB_API_TOKEN | GitHub API token passed to reviewdog to post TypeScript check annotations on pull requests. | yes | obytesapp | tests | .github/workflows/type-check.yml:48 | no |  | `[{"where": "ci", "at": ".github/workflows/type-check.yml:48", "how": "secret"}]` | PR review annotations for tsc errors |
| GITHUB_TOKEN | GitHub Actions workflow token consumed by reviewdog, image compression, stale triage, and release fallback steps. | yes | obytesapp | tests, release | .github/workflows/lint-ts.yml:43, .github/workflows/type-check.yml:48, .github/workflows/compress-images.yml:37, .github/workflows/stale.yml:18, .github/workflows/new-app-version.yml:47 | no |  | `[{"where": "ci", "at": ".github/workflows/lint-ts.yml:43", "how": "secret"}, {"where": "ci", "at": ".github/workflows/type-check.yml:48", "how": "secret"}, {"where": "ci", "at": ".github/workflows/compress-images.yml:37", "how": "secret"}, {"where": "ci", "at": ".github/workflows/stale.yml:18", "how": "secret"}, {"where": "ci", "at": ".github/workflows/new-app-version.yml:47", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| obytesapp | Sign-in screen | form | onPress={form.handleSubmit} | Demo login form validated client-side with Zod (any valid email and 6+ char password signs in locally with a hardcoded demo token); Maestro E2E flows use user@test.com. | src/features/auth/components/login-form.tsx:119 | src/features/auth/components/login-form.tsx:10 | `{"from": "fixture", "env": [], "at": ".maestro/utils/login.yaml:4", "user": "user@test.com"}` | Demo credential sign-in, Posts feed browsing, Post detail viewing, Post creation, UI kit style preview, Theme preference selection, Language and RTL preference switch, User sign-out, tests of obytesapp |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level documentation, license, lockfiles, generated type shims, and editor/git metadata files (README.md, README-project.md, claude.md, LICENSE, .gitignore, pnpm-lock.yaml, cli/pnpm-lock.yaml, cli/README.md, docs/pnpm-lock.yaml, docs/README.md, docs/.gitignore, uniwind-types.d.ts, nativewind-env.d.ts) are not runtime node members | Documentation, AI instructions, legal notice, lockfiles, ignore rules, and generated or leftover type declaration shims. |
| Committed .env file is excluded from node members and citations | Non-template .env file; values were never opened or cited per secret handling rules (its variable names are catalogued in commands.json). |
| Settings screen Support Us and Links items (Share, Rate, Support, Privacy, Terms, GitHub, Website) have empty no-op onPress handlers | Template placeholders in src/features/settings/settings-screen.tsx:53-78 do not trigger navigation or external URLs. |
| Native ios/ and android/ projects are absent from the repository | Expo Continuous Native Generation (CNG) generates ios/ and android/ at prebuild time (ignored by .gitignore:16-17). |

### Of the graph

| what | class |
| --- | --- |
| No internal HTTP server routes exist in the repository (entry_points.route and routes are empty) | client_only_app |
| 29 Markdown and MDX guide pages under docs/src/content/docs/ beyond index.mdx were not individually enumerated in entry_points.page | large_surface_not_enumerated |
| babel.config.js:14 maps @env to ./src/lib/env.js which does not exist, whereas tsconfig.json:7 maps @env to env.ts and source files import env via baseUrl '.' | stale_alias_config |
| Native ios/ and android/ projects are generated only at prebuild time and are absent from the repository | generated_on_prebuild |
| Committed .env file defines SECRET_KEY (name read without opening values), which is not referenced by env.ts or runtime code | unreferenced_env_var |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| obytesapp | Expo Metro dev server port is not declared in any project file | package.json start/web scripts and metro.config.js rely on Expo Metro's implicit default port (8081) without setting --port. | port_not_declared |
| ossified-orbit | Astro documentation dev and preview ports are not configured in docs/astro.config.mjs | docs/astro.config.mjs sets no server.port; docs/README.md:43 contains a boilerplate Starlight line mentioning localhost:3000 while Astro 5 defaults to 4321. | port_not_declared |
| obytesapp | No debug launcher or debugger script is declared for the Expo React Native app | .vscode/ contains only extensions.json, project.code-snippets, and settings.json (no launch.json), and Expo/Hermes debugging attaches via React Native DevTools rather than node --inspect. | no_debug |
| ossified-orbit | No debug configuration is declared for the Astro documentation site | docs/ declares only dev, start, build, preview, and astro scripts with no inspector flags or launch.json. | no_debug |
| create-obytes-app | cli/ (create-obytes-app) has no unit or integration tests | cli/package.json has no test script or test dependencies, and jest.config.js:12 explicitly excludes cli/. | no_tests |
| ossified-orbit | docs/ (ossified-orbit) has no unit or UI tests | docs/package.json declares no test runner or test script, and jest.config.js:11 explicitly excludes docs/. | no_tests |
| ossified-orbit | Documentation site has no browser-driven UI tests | No Playwright, Cypress, or browser E2E suite exists for docs/. | no_ui_tests |
| obytesapp | Non-lifecycle scripts declared in package.json and CI workflows: xcode (xed -b ios), doctor (npx expo-doctor@latest and .github/scripts/expo-doctor.sh), app-release (np), lint, lint:fix, type-check, lint:translations, check-all, commitlint, lint-staged | Linting, formatting, type-checking, diagnostics, Xcode opening, and semantic release automation fall outside tests/starts/builds/prepares/debug. | other_kind |
| ossified-orbit | docs/package.json:10 declares the pass-through CLI wrapper script astro (astro) | Generic Astro CLI passthrough is not a specific start, build, test, prepare, or debug command. | other_kind |
| obytesapp | Committed .env file in repository root holds environment variable values | Only the six variable names (EXPO_PUBLIC_APP_ENV, EXPO_PUBLIC_API_URL, EXPO_PUBLIC_VAR_NUMBER, EXPO_PUBLIC_VAR_BOOL, SECRET_KEY, APP_BUILD_ONLY_VAR) were listed without reading values. | environment_file |
| obytesapp | Hardcoded test/demo credential literals appear in .maestro/app/tabs.yaml:5, .maestro/auth/login-with-validation.yaml:5, .maestro/utils/login.yaml:5, src/features/auth/login-screen.tsx:15, and src/features/auth/components/login-form.test.tsx:52,61 | Literal password and demo access/refresh token values are written directly in source and Maestro test flows; their values were not read or copied. | secret_in_source |
| obytesapp | Expo EAS cloud builds and Maestro Cloud E2E runs require external service accounts and tokens | EAS workflows require EXPO_TOKEN (.github/actions/eas-build/action.yml:68) and Maestro Cloud workflow requires MAESTRO_CLOUD_API_KEY (.github/workflows/e2e-android-maestro.yml:49). | external_account_required |
| obytesapp | Maestro Cloud Android E2E test execution in .github/workflows/e2e-android-maestro.yml:47 is delegated to an external GitHub Action | The step invokes mobile-dev-inc/action-maestro-cloud@v1.4.1 with api-key, app-file, and APP_ID=com.obytes.staging without declaring a shell command inside the repository. | outside_repository |
