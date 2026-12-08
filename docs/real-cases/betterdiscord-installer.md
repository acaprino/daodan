# BetterDiscord Installer (`betterdiscord-installer`)

Written by `python tests/references/case_pages.py` from the references in `examples/betterdiscord-installer/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/BetterDiscord/Installer |
| commit | ee51577234459dff98cd206cbaf78dae70b9b9d6 |
| licence | MIT |
| why | Go + Wails desktop webview installer pairing a Svelte 5 and SvelteKit (Bun + Vite) frontend UI with OS-specific Discord discovery, process control, and app.asar injection backends for Windows, macOS, Linux, and WSL. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 29 |
| flows | 13 |
| flow steps | 109 |
| modules | 2 |
| entry points | 148 |
| routes joined to callers | 16 |
| external calls | 11 |
| stores | 7 |
| declared commands | 30 |
| proposed commands | 2 |
| environment variables | 13 |
| of which secret | 2 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BetterDiscord Installer | altro |  |  |  | Standalone Wails desktop installer pairing a Go backend with a Svelte 5 and SvelteKit UI to install, repair, and uninstall BetterDiscord on Windows, macOS, Linux, and WSL. | . | `[{"at": "README.md:1", "has": "BetterDiscord Installer"}, {"at": "wails.json:3", "has": "BetterDiscord Installer"}]` |  |  |  |  |  |  |
| Desktop shell | applicazione |  | BetterDiscord Installer | Desktop computer | Go and Wails desktop host that creates the frameless webview window, embeds the compiled frontend assets, exposes Wails RPC bindings and events, checks for updates, and runs OS-specific Discord patching backends. | main.go, app.go, backend_linux.go, wails.json, api, betterdiscord, discord, types, utils, wsl | `[{"at": "go.mod:1", "has": "module installer"}, {"at": "main.go:29", "has": "wails.Run(&options.App{"}]` |  |  |  |  |  |  |
| Installer UI | applicazione |  | BetterDiscord Installer | Desktop computer | Svelte 5 and SvelteKit single-page wizard hosted inside the Wails webview for license acceptance, action selection, Discord channel discovery, option configuration, and live execution logs. | frontend | `[{"at": "frontend/package.json:2", "has": "betterdiscord-installer"}, {"at": "frontend/svelte.config.js:9", "has": "adapter({fallback: \"index.html\"})"}]` |  |  |  |  |  |  |
| Build and release automation | altro |  | BetterDiscord Installer |  | GitHub Actions workflows, GoReleaser packaging and publishing configuration, Taskfile developer shortcuts, native packaging metadata, and helper scripts. | .github, .goreleaser.yaml, Taskfile.yml, build, scripts | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": ".goreleaser.yaml:5", "has": "project_name: BetterDiscord-Installer"}]` |  |  |  |  |  |  |
| Wails host and updater | funzionalità |  | Desktop shell |  | Application entry point configuring the frameless 550x350 window, embedding frontend/build, defaulting GDK_BACKEND on Linux, binding App and Controller, and checking GitHub Releases at startup. | main.go, app.go, backend_linux.go, wails.json | `[{"at": "main.go:17", "has": "//go:embed all:frontend/build"}, {"at": "app.go:31", "has": "func (a *App) CheckForUpdate()"}]` | INVOKE main.App.GetVersion, INVOKE main.App.CheckForUpdate |  |  |  |  |  |
| Installer controller | servizio o API |  | Desktop shell |  | Wails-bound Go controller bridging the Svelte wizard to Discord patching actions, native directory and confirmation dialogs, and live log, success, failure, reset, and navigate runtime events. | api/controller.go, types | `[{"at": "api/controller.go:14", "has": "type Controller struct"}, {"at": "main.go:52", "has": "Bind: []any{"}]` | INVOKE api.Controller.GetDiscordPath, INVOKE api.Controller.BrowseForDiscord, INVOKE api.Controller.Install, INVOKE api.Controller.Repair, INVOKE api.Controller.Uninstall, INVOKE api.Controller.ConfirmAction, INVOKE api.Controller.ShowNotice |  |  |  |  |  |
| Discord discovery and process backend | funzionalità |  | Desktop shell |  | OS-specific discovery and validation of Stable, PTB, and Canary Discord installs across Windows, macOS, Linux (native, Flatpak, Snap detection), and WSL, plus running process termination and relaunch. | discord/paths.go, discord/paths_common.go, discord/paths_windows.go, discord/paths_darwin.go, discord/paths_linux.go, discord/process.go, wsl, utils/paths.go, utils/strings.go | `[{"at": "discord/paths.go:16", "has": "func GetAllInstalls()"}, {"at": "discord/process.go:25", "has": "func (discord *DiscordInstall) stop()"}]` |  |  |  |  |  |  |
| Discord injection engine | funzionalità |  | Desktop shell |  | Coordinates BetterDiscord install, repair, and uninstall workflows per Discord channel and transactionally shadows or restores Discord's resources/app.asar with an embedded Electron loader. | discord/install.go, discord/injection.go, discord/assets/app_index.js, discord/assets/app_package.json | `[{"at": "discord/install.go:24", "has": "func (discord *DiscordInstall) InstallBD("}, {"at": "discord/injection.go:58", "has": "func (discord *DiscordInstall) inject("}]` |  |  |  |  |  |  |
| BetterDiscord downloader and data manager | funzionalità |  | Desktop shell |  | Creates and removes BetterDiscord data, plugins, and themes directories, backs up and cleans repair targets, and downloads betterdiscord.asar from betterdiscord.app or GitHub Releases. | betterdiscord, utils/download.go | `[{"at": "betterdiscord/download.go:23", "has": "func (i *BDInstall) download("}, {"at": "betterdiscord/setup.go:44", "has": "func (i *BDInstall) repair("}]` |  |  |  |  |  |  |
| Window chrome and navigation | funzionalità |  | Installer UI | Desktop computer | Frameless titlebar with version display, hidden 10-click developer build unlock, minimize and quit buttons, footer Next/Back navigation and Ctrl+Arrow shortcuts, and external social links. | frontend/src/app.html, frontend/src/routes/+layout.svelte, frontend/src/routes/+layout.ts, frontend/src/lib/components/Titlebar.svelte, frontend/src/lib/components/Footer.svelte, frontend/src/lib/components/SocialLinks.svelte, frontend/src/lib/components/Page.svelte, frontend/src/lib/components/PageHeader.svelte, frontend/src/lib/utils/quit.ts, frontend/src/lib/styles | `[{"at": "frontend/src/routes/+layout.svelte:26", "has": "<Titlebar macButtons={isMac} />"}, {"at": "frontend/src/lib/components/Footer.svelte:75", "has": "<footer class=\"install-footer\">"}]` |  |  |  |  |  |  |
| Installer state | entità |  | Installer UI | Desktop computer | In-memory Svelte 5 reactive state storing EULA agreement, chosen action, developer unlock flag, detected Discord resource paths, selected channels, action options, and wizard navigation state. | frontend/src/lib/stores/state.svelte.ts, frontend/src/lib/types.ts, store:frontend-memory/app | `[{"at": "frontend/src/lib/stores/state.svelte.ts:5", "has": "const app = $state<AppState>({"}]` |  |  |  |  |  |  |
| License Agreement | schermata |  | Installer UI | Desktop computer | First wizard screen displaying the embedded BetterDiscord license agreement with a copy button and acceptance checkbox gating progression. | frontend/src/routes/+page.svelte, frontend/src/lib/assets/license.txt, frontend/src/lib/components/Checkbox.svelte, frontend/src/lib/components/TextDisplay.svelte | `[{"at": "frontend/src/routes/+page.svelte:9", "has": "title=\"License Agreement\""}]` | GET / |  |  |  |  |  |
| Choose an Action | schermata |  | Installer UI | Desktop computer | Wizard screen letting the user choose between Install BetterDiscord, Repair BetterDiscord, and Uninstall BetterDiscord. | frontend/src/routes/actions/+page.svelte, frontend/src/lib/components/Radio.svelte, frontend/src/lib/components/RadioGroup.svelte | `[{"at": "frontend/src/routes/actions/+page.svelte:16", "has": "title=\"Choose an Action\""}]` | GET /actions |  |  |  |  |  |
| Choose Discord Versions | schermata |  | Installer UI | Desktop computer | Wizard screen listing Stable, PTB, and Canary Discord installations with detected paths, checkboxes, and a Browse button opening the native directory picker. | frontend/src/routes/actions/setup/[action]/+page.svelte, frontend/src/lib/components/Multiselect.svelte | `[{"at": "frontend/src/routes/actions/setup/[action]/+page.svelte:22", "has": "title=\"Choose Discord Versions\""}]` | GET /actions/setup/[action] |  |  |  |  |  |
| Configure Action | schermata |  | Installer UI | Desktop computer | Wizard screen for toggling action-specific options: restart and dev build (install), backup-and-reset flags (repair), or full data deletion and restart (uninstall). | frontend/src/routes/actions/configure/[action]/+page.svelte | `[{"at": "frontend/src/routes/actions/configure/[action]/+page.svelte:9", "has": "install: \"Configure Install\""}]` | GET /actions/configure/[action] |  |  |  |  |  |
| Perform Action | schermata |  | Installer UI | Desktop computer | Execution screen invoking Install, Repair, or Uninstall on the Go controller, subscribing to Wails runtime events, rendering live logs with copy support and progress bar, and enabling Quit on completion. | frontend/src/routes/actions/perform/[action]/+page.svelte, frontend/src/lib/components/TextDisplay.svelte, frontend/src/lib/components/ProgressBar.svelte, frontend/src/routes/+error.svelte, frontend/src/lib/components/Loader.svelte, frontend/src/lib/components/Spinner.svelte | `[{"at": "frontend/src/routes/actions/perform/[action]/+page.svelte:79", "has": "void install(Object.values(installPaths), app.options.install)"}]` | GET /actions/perform/[action] |  |  |  |  |  |
| CI workflow | altro |  | Build and release automation | Github Actions | Runs frontend typecheck, lint, Vitest unit tests, and Vite build, GoReleaser config validation, Go unit tests, and a Linux release snapshot on pushes and pull requests. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:19", "has": "frontend:"}, {"at": ".github/workflows/ci.yml:65", "has": "backend:"}]` |  |  |  |  |  |  |
| Release workflow | altro |  | Build and release automation | Github Actions | Builds native Linux (zip and AppImage), Windows (.exe with generated .syso resources), and macOS (universal .app zip) binaries via GoReleaser and publishes releases to GitHub, Homebrew, and winget. | .github/workflows/release.yml, .github/workflows/snapshot.yml, .goreleaser.yaml, scripts, build | `[{"at": ".github/workflows/release.yml:69", "has": "release:"}, {"at": ".goreleaser.yaml:14", "has": "builds:"}]` |  |  |  |  |  |  |
| Developer task runner | altro |  | Build and release automation |  | Local Taskfile shortcuts for Wails dev/build, frontend install/build/check, Go vet/test, dependency setup, and local GoReleaser snapshots. | Taskfile.yml | `[{"at": "Taskfile.yml:12", "has": "dev:"}, {"at": "Taskfile.yml:50", "has": "check:"}]` |  |  |  |  |  |  |
| User | attore | external |  |  | Desktop user running BetterDiscord Installer to install, repair, or uninstall BetterDiscord. |  | `[{"at": "frontend/src/routes/+page.svelte:18", "has": "I accept the license agreement."}]` |  | frontend/src/routes/+page.svelte:18, frontend/src/routes/actions/+page.svelte:24 |  |  |  |  |
| Developer | attore | external |  |  | Maintainer building, testing, or tagging releases of BetterDiscord Installer. |  | `[{"at": "Taskfile.yml:13", "has": "Run the installer in Wails dev mode"}]` |  | Taskfile.yml:12, .github/workflows/release.yml:5 |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | User's Windows, macOS, or Linux machine providing the native WebView2, WKWebView, or WebKitGTK window, OS dialogs, clipboard, default browser, and local filesystem. |  | `[{"at": "main.go:29", "has": "wails.Run(&options.App{"}, {"at": "main.go:59", "has": "Windows: &windows.Options{"}]` |  | main.go:29, backend_linux.go:1, wails.json:3 |  |  |  |  |
| Discord installation folder | filesystem | external |  | Desktop computer | Local Discord resources directory on disk holding build_info.json, app.asar, preserved betterdiscord.app.asar, and the injected app/ loader directory. |  | `[{"at": "discord/injection.go:69", "has": "originalAsar := filepath.Join(resources, \"app.asar\")"}]` |  | discord/paths_common.go:24, discord/injection.go:69 |  |  |  |  |
| BetterDiscord data folder | filesystem | external |  | Desktop computer | User-config BetterDiscord directory (or per-Flatpak ~/.var/app/com.discordapp.*/config/BetterDiscord) holding data/betterdiscord.asar, plugins/, themes/, per-channel configs and caches, and repair backups. |  | `[{"at": "betterdiscord/install.go:128", "has": "filepath.Join(root, \"data\", \"betterdiscord.asar\")"}]` |  | betterdiscord/install.go:106, betterdiscord/setup.go:45 |  |  |  |  |
| Discord desktop client | applicazione | external |  | Desktop computer | Locally installed Discord Stable, PTB, or Canary desktop client processes terminated before modifying app.asar and optionally relaunched afterward. |  | `[{"at": "discord/process.go:136", "has": "var killErr = p.Kill()"}, {"at": "discord/process.go:68", "has": "cmd = exec.Command(exe)"}]` |  | discord/process.go:59, discord/process.go:85, discord/process.go:136 | discord | piattaforma di integrazione | target desktop client stopped, patched, and relaunched by the installer | local filesystem injection and OS process termination and launch |
| BetterDiscord Website | servizio o API | external |  |  | betterdiscord.app serving the stable betterdiscord.asar archive, project homepage, and Discord support invite link. |  | `[{"at": "betterdiscord/download.go:14", "has": "https://betterdiscord.app/Download/betterdiscord.asar"}]` |  | betterdiscord/download.go:14, frontend/src/lib/components/SocialLinks.svelte:5 |  | provider | primary download mirror for betterdiscord.asar and project website | HTTPS GET file download and external browser links |
| GitHub | servizio o API | external |  |  | GitHub Releases API and repositories hosting installer updates, BetterDiscord stable and canary asar assets, appimagetool binaries, installer releases, BetterDiscord/homebrew-tap, and winget-pkgs PRs. |  | `[{"at": "app.go:39", "has": "https://api.github.com/repos/BetterDiscord/Installer/releases/latest"}, {"at": "betterdiscord/download.go:15", "has": "https://api.github.com/repos/BetterDiscord/BetterDiscord/releases/latest"}]` |  | app.go:39, betterdiscord/download.go:15, betterdiscord/download.go:20, .goreleaser.yaml:142, scripts/build-appimage.sh:41 | github | provider | release API, fallback and canary asar host, build tool host, and package publishing target | HTTPS API and binary downloads, browser links, and GoReleaser publishing |
| Inter Font CDN | servizio o API | external |  |  | rsms.me serving the Inter font CSS stylesheet imported by global.css. |  | `[{"at": "frontend/src/lib/styles/global.css:1", "has": "https://rsms.me/inter/inter.css"}]` |  | frontend/src/lib/styles/global.css:1 |  | provider | host of the Inter webfont stylesheet | CSS @import loaded by the webview |
| Github Actions | servizio o API | external |  |  | Executes frontend and Go checks, GoReleaser config checks, cross-OS release snapshot builds, and tag-driven multi-OS releases. |  | `[{"at": ".github/workflows/ci.yml:21", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/release.yml:72", "has": "runs-on: ${{ matrix.os }}"}]` |  | .github/workflows/ci.yml:1, .github/workflows/release.yml:1, .github/workflows/snapshot.yml:1 | github.actions | provider | CI verification and cross-OS release runner | workflow files triggered on push, pull request, tag push, and manual dispatch |

## 4. Flows

### Desktop startup and initial Discord discovery

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | User, Desktop computer, Wails host and updater, Discord discovery and process backend, Discord installation folder, Window chrome and navigation, Installer state, Installer controller |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Wails host and updater | main() launches Wails desktop application and OS-specific discord init() scans default paths |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Installer state | resourcePaths populated with detected Discord channel paths |
| shown value | Window chrome and navigation | frameless installer window displays version string and opening wizard page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Desktop computer | launch of BetterDiscord Installer binary | attiva | main.go:23 | func main() |
| 2 | Desktop computer | Wails host and updater | process startup and native webview creation | attiva | main.go:29 | wails.Run(&options.App{ |
| 3 | Wails host and updater | Desktop computer | default GDK_BACKEND=x11,wayland environment setting on Linux | scrive | backend_linux.go:14 | os.Setenv("GDK_BACKEND" |
| 4 | Discord installation folder | Discord discovery and process backend | candidate Discord resources directories and build_info.json during init | legge | discord/paths_common.go:24 | build_info.json |
| 5 | Wails host and updater | Installer controller | Wails runtime context and standard logger output wiring | chiama | main.go:49 | log.SetOutput(controller) |
| 6 | Window chrome and navigation | Wails host and updater | GetVersion IPC request for titlebar version display | chiama | frontend/src/lib/components/Titlebar.svelte:12 | void GetVersion() |
| 7 | Installer state | Installer controller | GetDiscordPath IPC request per channel (stable, canary, ptb) | chiama | frontend/src/lib/stores/state.svelte.ts:31 | void GetDiscordPath(channel) |
| 8 | Installer controller | Discord discovery and process backend | suggested resources path lookup | chiama | api/controller.go:35 | discord.GetSuggestedPath( |
| 9 | Discord discovery and process backend | Installer state | resolved Discord resources paths per channel | trasferisce | frontend/src/lib/stores/state.svelte.ts:32 | app.resourcePaths[channel] = path |

### Installer update check at startup

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, funzionale |
| nodes | Wails host and updater, GitHub, Desktop computer, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Wails host and updater | OnStartup invokes app.CheckForUpdate() on non-dev release builds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Desktop computer | native prompt displayed and default browser opened to the GitHub release page on Yes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Wails host and updater | GitHub | GET request for latest BetterDiscord/Installer release metadata | chiama | app.go:39 | BetterDiscord/Installer/releases/latest |
| 2 | Wails host and updater | Desktop computer | native Update Available question dialog when remote tag is newer | chiama | app.go:51 | runtime.MessageDialog |
| 3 | User | Desktop computer | Yes confirmation in native update dialog | attiva | app.go:68 | if result == "Yes" |
| 4 | Wails host and updater | Desktop computer | default browser launch for release HTML URL | chiama | app.go:69 | browser.OpenURL(apiData.HTMLURL) |
| 5 | Desktop computer | GitHub | navigation to latest installer release page | usa | app.go:69 | browser.OpenURL(apiData.HTMLURL) |

### License acceptance and action selection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, License Agreement, Installer state, Window chrome and navigation, Choose an Action, Choose Discord Versions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | License Agreement | License acceptance checkbox and Next button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Installer state | eulaAgreed and selected action recorded |
| shown value | Choose Discord Versions | Discord channel selection wizard screen displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | License Agreement | toggle of license agreement checkbox | attiva | frontend/src/routes/+page.svelte:18 | I accept the license agreement. |
| 2 | License Agreement | Installer state | eulaAgreed flag set to true | scrive | frontend/src/routes/+page.svelte:18 | bind:checked={app.eulaAgreed} |
| 3 | Installer state | Window chrome and navigation | navigation next route and enabled state | legge | frontend/src/lib/components/Footer.svelte:18 | $derived(app.navigation) |
| 4 | User | Window chrome and navigation | click on Next button or Ctrl+ArrowRight | attiva | frontend/src/lib/components/Footer.svelte:81 | onclick={goToNext} |
| 5 | Window chrome and navigation | Choose an Action | client-side navigation to /actions | chiama | frontend/src/routes/+page.svelte:9 | next="/actions" |
| 6 | User | Choose an Action | selection of install, repair, or uninstall radio option | attiva | frontend/src/routes/actions/+page.svelte:24 | value="install" |
| 7 | Choose an Action | Installer state | chosen installer action | scrive | frontend/src/routes/actions/+page.svelte:24 | bind:group={app.action} |
| 8 | Window chrome and navigation | Choose Discord Versions | client-side navigation to /actions/setup/[action] | chiama | frontend/src/routes/actions/+page.svelte:16 | next="/actions/setup/{app.action}" |

### Custom Discord directory browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Choose Discord Versions, Installer controller, Desktop computer, Discord discovery and process backend, Discord installation folder, Installer state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Choose Discord Versions | Browse button on any Discord channel row |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Installer state | custom validated resources path stored and channel checked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Choose Discord Versions | click on Browse button for a Discord channel | attiva | frontend/src/routes/actions/setup/[action]/+page.svelte:32 | browseForChannel( |
| 2 | Choose Discord Versions | Installer controller | BrowseForDiscord IPC request with channel name | chiama | frontend/src/routes/actions/setup/[action]/+page.svelte:16 | findDiscordDialog(platform) |
| 3 | Installer controller | Desktop computer | native directory picker dialog starting at DefaultBrowseDir | chiama | api/controller.go:123 | runtime.OpenDirectoryDialog |
| 4 | User | Desktop computer | selected local Discord folder path | attiva | api/controller.go:123 | OpenDirectoryDialog |
| 5 | Installer controller | Discord discovery and process backend | selected path passed to ResolvePath for validation | chiama | api/controller.go:134 | discord.ResolvePath(selection) |
| 6 | Discord installation folder | Discord discovery and process backend | presence of app.asar or betterdiscord.app.asar and build_info.json | legge | discord/paths_common.go:47 | app.asar |
| 7 | Discord discovery and process backend | Choose Discord Versions | validated resources path or empty string | trasferisce | api/controller.go:135 | return result.ResourcesPath |
| 8 | Choose Discord Versions | Installer state | updated resourcePaths entry and channel selection state | scrive | frontend/src/routes/actions/setup/[action]/+page.svelte:17 | app.resourcePaths[platform] = resourcesPath |

### BetterDiscord installation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Configure Action, Installer state, Perform Action, Installer controller, Discord discovery and process backend, Discord injection engine, BetterDiscord downloader and data manager, BetterDiscord data folder, BetterDiscord Website, GitHub, Discord desktop client, Discord installation folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Configure Action | Next button advancing to /actions/perform/install |
| rotta | Installer controller | INVOKE api.Controller.Install |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | BetterDiscord data folder | data/betterdiscord.asar, plugins/, and themes/ written |
| state change | Discord installation folder | app.asar preserved as betterdiscord.app.asar and shadow app/ loader written |
| shown value | Perform Action | live progress logs and completed or failed status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Configure Action | install options toggles and progression to perform screen | attiva | frontend/src/routes/actions/configure/[action]/+page.svelte:97 | next="/actions/perform/{app.action}" |
| 2 | Configure Action | Installer state | restartDiscord and useDevBuild install options | scrive | frontend/src/routes/actions/configure/[action]/+page.svelte:120 | bind:checked={app.options[app.action][option.bind]} |
| 3 | Installer state | Perform Action | selected Discord resourcePaths and install options | legge | frontend/src/routes/actions/perform/[action]/+page.svelte:79 | app.options.install |
| 4 | Perform Action | Installer controller | Install IPC call with selected paths and InstallOptions | chiama | frontend/src/routes/actions/perform/[action]/+page.svelte:79 | void install(Object.values(installPaths), app.options.install) |
| 5 | Installer controller | Discord discovery and process backend | ResolvePath lookup for each selected Discord path | chiama | api/controller.go:41 | discord.ResolvePath(resourcePaths[i]) |
| 6 | Installer controller | Discord injection engine | InstallBD invocation with InstallOptions | chiama | api/controller.go:46 | install.InstallBD(options) |
| 7 | Discord injection engine | BetterDiscord downloader and data manager | directory preparation and asar download request | chiama | discord/install.go:38 | bd.Prepare() |
| 8 | BetterDiscord downloader and data manager | BetterDiscord data folder | creation of data/, plugins/, and themes/ directories | scrive | betterdiscord/setup.go:21 | os.MkdirAll(folder, 0755) |
| 9 | BetterDiscord downloader and data manager | BetterDiscord Website | HTTPS GET for stable betterdiscord.asar | chiama | betterdiscord/download.go:37 | utils.DownloadFile(websiteAsarURL, i.asar) |
| 10 | BetterDiscord downloader and data manager | GitHub | fallback latest release or dev-build canary release metadata and betterdiscord.asar download | chiama | betterdiscord/download.go:61 | utils.DownloadJSON[types.GitHubRelease](apiURL) |
| 11 | BetterDiscord downloader and data manager | BetterDiscord data folder | atomic temp-file write and rename of data/betterdiscord.asar | scrive | betterdiscord/download.go:89 | utils.DownloadFile(downloadUrl, i.asar) |
| 12 | Discord injection engine | Discord discovery and process backend | stop request before touching app.asar | chiama | discord/install.go:54 | discord.stop() |
| 13 | Discord discovery and process backend | Discord desktop client | process enumeration, termination signal, and exit wait | chiama | discord/process.go:136 | var killErr = p.Kill() |
| 14 | Discord injection engine | Discord installation folder | rename of app.asar to betterdiscord.app.asar and write of app/package.json and app/index.js | scrive | discord/injection.go:145 | filepath.Join(appDir, "index.js") |
| 15 | Discord injection engine | Discord discovery and process backend | optional relaunch when restartDiscord is enabled and client was running | chiama | discord/install.go:71 | discord.start(exe) |
| 16 | Discord discovery and process backend | Discord desktop client | native executable or flatpak run launch | attiva | discord/process.go:68 | cmd = exec.Command(exe) |
| 17 | Installer controller | Perform Action | streaming log, success, or failure Wails events | trasferisce | api/controller.go:55 | runtime.EventsEmit(action.ctx, "success") |
| 18 | Perform Action | User | live installation log lines and completion status | trasferisce | frontend/src/routes/actions/perform/[action]/+page.svelte:104 | <TextDisplay value={logs.join("\n")} autoscroll /> |

### BetterDiscord repair

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Configure Action, Installer state, Perform Action, Installer controller, Discord discovery and process backend, Discord injection engine, Discord desktop client, Discord installation folder, BetterDiscord downloader and data manager, BetterDiscord data folder, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Configure Action | Next button advancing to /actions/perform/repair |
| rotta | Installer controller | INVOKE api.Controller.Repair |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Discord installation folder | shadow app/ removed and original app.asar restored |
| state change | BetterDiscord data folder | selected configs and caches backed up under backup/repair-* and removed |
| shown value | Configure Action | optional navigation directly to Configure Install on user confirmation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Configure Action | repair option toggles and progression to perform screen | attiva | frontend/src/routes/actions/configure/[action]/+page.svelte:97 | next="/actions/perform/{app.action}" |
| 2 | Configure Action | Installer state | RepairOptions flags (plugins, themes, settings, custom CSS, caches) | scrive | frontend/src/routes/actions/configure/[action]/+page.svelte:120 | bind:checked={app.options[app.action][option.bind]} |
| 3 | Installer state | Perform Action | selected Discord paths and RepairOptions | legge | frontend/src/routes/actions/perform/[action]/+page.svelte:82 | app.options.repair |
| 4 | Perform Action | Installer controller | Repair IPC call with paths and RepairOptions | chiama | frontend/src/routes/actions/perform/[action]/+page.svelte:82 | void repair(Object.values(installPaths), app.options.repair) |
| 5 | Installer controller | Discord injection engine | RepairBD invocation | chiama | api/controller.go:82 | install.RepairBD(options) |
| 6 | Discord injection engine | Discord discovery and process backend | stop request before uninjecting | chiama | discord/install.go:132 | discord.stop() |
| 7 | Discord discovery and process backend | Discord desktop client | process kill and wait for exit | chiama | discord/process.go:136 | var killErr = p.Kill() |
| 8 | Discord injection engine | Discord installation folder | restoration of betterdiscord.app.asar to app.asar and removal of app/ | scrive | discord/injection.go:195 | os.Rename(preservedAsar, originalAsar) |
| 9 | Discord injection engine | BetterDiscord downloader and data manager | channel repair request with RepairOptions | chiama | discord/install.go:149 | bd.Repair(discord.Channel, options) |
| 10 | BetterDiscord data folder | BetterDiscord downloader and data manager | existing channel config, custom CSS, and cache files read prior to backup | legge | betterdiscord/setup.go:138 | os.ReadFile(path) |
| 11 | BetterDiscord downloader and data manager | BetterDiscord data folder | timestamped backup copy under backup/repair-* and deletion of selected originals | scrive | betterdiscord/setup.go:146 | os.WriteFile(backupPath, contents, 0644) |
| 12 | Discord injection engine | Discord discovery and process backend | relaunch of vanilla Discord when it was running | chiama | discord/install.go:159 | discord.start(exe) |
| 13 | Discord discovery and process backend | Discord desktop client | relaunch of Discord client | attiva | discord/process.go:68 | cmd = exec.Command(exe) |
| 14 | Installer controller | Desktop computer | Repair Complete native dialog offering immediate reinstall | chiama | api/controller.go:89 | Title:   "Repair Complete" |
| 15 | Installer controller | Perform Action | reset and navigate events (on Yes) or success event (on No) | trasferisce | api/controller.go:108 | runtime.EventsEmit(action.ctx, "navigate" |
| 16 | Perform Action | Configure Action | redirect to /actions/configure/install when user chooses reinstall | chiama | frontend/src/routes/actions/perform/[action]/+page.svelte:44 | goto(`/actions/configure/${payload.action}`) |

### BetterDiscord uninstallation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Configure Action, Installer state, Perform Action, Installer controller, Discord discovery and process backend, Discord injection engine, Discord desktop client, Discord installation folder, BetterDiscord downloader and data manager, BetterDiscord data folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Configure Action | Next button advancing to /actions/perform/uninstall |
| rotta | Installer controller | INVOKE api.Controller.Uninstall |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Discord installation folder | BetterDiscord shadow loader removed and app.asar restored |
| state change | BetterDiscord data folder | optional full deletion of BetterDiscord data, plugins, and themes |
| shown value | Perform Action | completion logs and Quit enabled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Configure Action | uninstall option toggles and progression to perform screen | attiva | frontend/src/routes/actions/configure/[action]/+page.svelte:97 | next="/actions/perform/{app.action}" |
| 2 | Configure Action | Installer state | fullUninstall and restartDiscord options | scrive | frontend/src/routes/actions/configure/[action]/+page.svelte:120 | bind:checked={app.options[app.action][option.bind]} |
| 3 | Installer state | Perform Action | selected Discord paths and UninstallOptions | legge | frontend/src/routes/actions/perform/[action]/+page.svelte:85 | app.options.uninstall |
| 4 | Perform Action | Installer controller | Uninstall IPC call with paths and UninstallOptions | chiama | frontend/src/routes/actions/perform/[action]/+page.svelte:85 | void uninstall(Object.values(installPaths), app.options.uninstall) |
| 5 | Installer controller | Discord injection engine | UninstallBD invocation | chiama | api/controller.go:65 | install.UninstallBD(options) |
| 6 | Discord injection engine | Discord discovery and process backend | stop request before reverting injection | chiama | discord/install.go:88 | discord.stop() |
| 7 | Discord discovery and process backend | Discord desktop client | process termination and exit wait | chiama | discord/process.go:136 | var killErr = p.Kill() |
| 8 | Discord injection engine | Discord installation folder | restoration of app.asar and removal of shadow app/ directory | scrive | discord/injection.go:227 | os.RemoveAll(appDir) |
| 9 | Discord injection engine | BetterDiscord downloader and data manager | optional RemoveAll call when fullUninstall is enabled | chiama | discord/install.go:105 | install.RemoveAll() |
| 10 | BetterDiscord downloader and data manager | BetterDiscord data folder | recursive removal of BetterDiscord folder | scrive | betterdiscord/install.go:80 | os.RemoveAll(i.root) |
| 11 | Discord injection engine | Discord discovery and process backend | optional relaunch of Discord when restartDiscord is enabled | chiama | discord/install.go:113 | discord.start(exe) |
| 12 | Discord discovery and process backend | Discord desktop client | relaunch of unpatched Discord client | attiva | discord/process.go:68 | cmd = exec.Command(exe) |
| 13 | Installer controller | Perform Action | streaming log and success or failure Wails events | trasferisce | api/controller.go:72 | runtime.EventsEmit(action.ctx, "success") |

### Developer build unlock

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Window chrome and navigation, Installer state, Configure Action |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Window chrome and navigation | Hidden click gesture on version label in Titlebar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Installer state | in-memory devUnlocked state toggled |
| shown value | Configure Action | canary development build option shown on Configure Install |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Window chrome and navigation | 10 clicks on titlebar version string (or right-click to relock) | attiva | frontend/src/lib/components/Titlebar.svelte:66 | onclick={clickVersion} |
| 2 | Window chrome and navigation | Installer state | devUnlocked flag set true (or reset false with useDevBuild) | scrive | frontend/src/lib/components/Titlebar.svelte:33 | app.devUnlocked = true |
| 3 | Installer state | Configure Action | devUnlocked flag revealing Use the latest development build checkbox | legge | frontend/src/routes/actions/configure/[action]/+page.svelte:27 | ...(app.devUnlocked ? [{ |

### Window minimize and quit confirmation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Window chrome and navigation, Perform Action, Installer controller, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Window chrome and navigation | Titlebar minimize and close buttons |
| controllo dell'interfaccia | Perform Action | Footer Quit button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Desktop computer | window minimized or installer process terminated after confirmation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Window chrome and navigation | click on minimize or close window button | attiva | frontend/src/lib/components/Titlebar.svelte:94 | onclick={quit} |
| 2 | Window chrome and navigation | Desktop computer | Wails WindowMinimise call | chiama | frontend/src/lib/components/Titlebar.svelte:83 | onclick={minimize} |
| 3 | User | Perform Action | click on Quit button after action finishes | attiva | frontend/src/routes/actions/perform/[action]/+page.svelte:91 | nextAction={quit} |
| 4 | Perform Action | Window chrome and navigation | quit helper invocation | chiama | frontend/src/routes/actions/perform/[action]/+page.svelte:91 | nextAction={quit} |
| 5 | Window chrome and navigation | Installer controller | ConfirmAction IPC request for quit confirmation | chiama | frontend/src/lib/utils/quit.ts:6 | showMessageBox("Are you sure?" |
| 6 | Installer controller | Desktop computer | native Yes/No question dialog | chiama | api/controller.go:142 | runtime.MessageDialog |
| 7 | Window chrome and navigation | Desktop computer | Wails Quit runtime call when user confirms Yes | chiama | frontend/src/lib/utils/quit.ts:8 | exit(); |

### License and log copy to clipboard

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, License Agreement, Perform Action, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | License Agreement | Copy button inside TextDisplay |
| controllo dell'interfaccia | Perform Action | Copy button inside log TextDisplay |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Desktop computer | displayed license or log text copied to OS clipboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | License Agreement | click on Copy button in license text display | attiva | frontend/src/lib/components/TextDisplay.svelte:59 | onclick={copyDisplayContents}>Copy</Button> |
| 2 | License Agreement | Desktop computer | license text written to system clipboard | scrive | frontend/src/lib/components/TextDisplay.svelte:24 | navigator.clipboard.writeText(value) |
| 3 | User | Perform Action | click on Copy button in execution log display | attiva | frontend/src/lib/components/TextDisplay.svelte:59 | onclick={copyDisplayContents}>Copy</Button> |
| 4 | Perform Action | Desktop computer | installation logs written to system clipboard | scrive | frontend/src/lib/components/TextDisplay.svelte:24 | navigator.clipboard.writeText(value) |

### External links and webfont loading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | User, Window chrome and navigation, Inter Font CDN, Desktop computer, BetterDiscord Website, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Window chrome and navigation | Footer Website, GitHub, and Donate links and layout stylesheet load |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Desktop computer | Inter font applied in webview and default browser opened to selected external page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Window chrome and navigation | Inter Font CDN | Inter font stylesheet loaded by webview CSS @import | usa | frontend/src/lib/styles/global.css:1 | https://rsms.me/inter/inter.css |
| 2 | User | Window chrome and navigation | click on Website, GitHub, or Donate footer link | attiva | frontend/src/lib/components/SocialLinks.svelte:17 | aria-label="Website" |
| 3 | Window chrome and navigation | Desktop computer | Wails BrowserOpenURL request for clicked external URL | chiama | frontend/src/lib/components/SocialLinks.svelte:12 | openExternal(e.currentTarget.href) |
| 4 | Desktop computer | BetterDiscord Website | external browser navigation to https://betterdiscord.app | usa | frontend/src/lib/components/SocialLinks.svelte:5 | https://betterdiscord.app |
| 5 | Desktop computer | GitHub | external browser navigation to BetterDiscord repo or GitHub Sponsors page | usa | frontend/src/lib/components/SocialLinks.svelte:6 | https://github.com/BetterDiscord/BetterDiscord |

### Continuous integration verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, CI workflow, Installer UI, Desktop shell, Release workflow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | Push to main/development or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Github Actions | CI check status across frontend, Go tests, GoReleaser config, and Linux release snapshot |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | push to main or development or pull request | attiva | .github/workflows/ci.yml:4 | push: |
| 2 | GitHub | Github Actions | repository event triggering CI workflow | attiva | .github/workflows/ci.yml:9 | pull_request: |
| 3 | Github Actions | CI workflow | execution of frontend, goreleaser, backend, and Linux snapshot jobs | attiva | .github/workflows/ci.yml:19 | frontend: |
| 4 | CI workflow | Installer UI | bun install, typecheck, lint, Vitest unit tests, and Vite production build | chiama | .github/workflows/ci.yml:44 | run: bun run test |
| 5 | CI workflow | Desktop shell | go test ./... verification of Go packages | chiama | .github/workflows/ci.yml:78 | run: go test ./... |
| 6 | CI workflow | Release workflow | goreleaser config check and Linux snapshot build | chiama | .github/workflows/ci.yml:111 | args: release --snapshot --clean --skip=winget,homebrew |

### Cross-OS release build and publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, Release workflow, Installer UI, Desktop shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Release workflow | Push of a v* tag or manual dispatch of release.yml / snapshot.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | GitHub release published with Windows/macOS/Linux artifacts, Homebrew tap updated, and winget-pkgs PR opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | v* tag push or manual workflow dispatch | attiva | .github/workflows/release.yml:5 | tags: |
| 2 | GitHub | Github Actions | release or cross-OS snapshot workflow trigger | attiva | .github/workflows/release.yml:10 | workflow_dispatch: |
| 3 | Github Actions | Release workflow | sequential linux, windows, and darwin GoReleaser legs | attiva | .github/workflows/release.yml:69 | release: |
| 4 | Release workflow | Installer UI | before-hook build of static frontend via scripts/build-frontend.sh | chiama | .goreleaser.yaml:12 | sh ./scripts/build-frontend.sh |
| 5 | Release workflow | Desktop shell | Go compilation with version ldflags, Windows winres .syso hook, macOS universal plist hook, and Linux AppImage packaging | chiama | .goreleaser.yaml:57 | go run ./scripts/winres |
| 6 | Release workflow | GitHub | download of pinned appimagetool binary verified by SHA-256 | chiama | scripts/build-appimage.sh:41 | appimagetool-x86_64.AppImage |
| 7 | Release workflow | GitHub | upload of OS binaries, AppImage, checksums, Homebrew cask update, and winget-pkgs PR | scrive | .goreleaser.yaml:142 | release: |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | . | go.mod |
| npm-package | frontend | frontend/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| installer | module | app | webview | yes | . | go | go.mod | go.sum | go, javascript, shell, nsis | `[{"tool": "go", "version": "1.26.0", "declared_in": "go.mod"}, {"tool": "goreleaser", "version": "~> v2", "declared_in": ".github/workflows/ci.yml:62"}]` | go, wails, gopsutil, winres, pkg-browser, goreleaser, taskfile, github.actions, appimage, nsis | `{"command": "wails dev", "declared_in": "Taskfile.yml:15", "port": null}` | `{"command": "go test ./...", "declared_in": ".github/workflows/ci.yml:78", "runner": "go test", "source": "ci"}` | Go and Wails desktop app that finds Discord installations and installs, repairs or removes BetterDiscord by injecting into app.asar on Windows, macOS, Linux and WSL. |
| betterdiscord-installer | module | app | webview | yes | frontend | bun | frontend/package.json | frontend/bun.lock | svelte, typescript, javascript, html, css | `[{"tool": "bun", "version": "1.3.14", "declared_in": ".github/workflows/ci.yml:29"}]` | bun, svelte, sveltekit, vite, vitest, typescript, eslint, testing-library, jsdom, focus-visible, wails-runtime | `{"command": "bun run --bun vite dev", "declared_in": "frontend/package.json:10", "port": null}` | `{"command": "vitest", "declared_in": "frontend/package.json:17", "runner": "vitest", "source": "project"}` | Svelte and SvelteKit installer wizard interface that the Wails web view loads and that calls the Go backend bindings. |

## 7. Edges between modules

| kind | from | to | declared_in | note | via |
| --- | --- | --- | --- | --- | --- |
| ipc | betterdiscord-installer | installer | main.go:52, wails.json:9, frontend/svelte.config.js:13 | Frontend invokes Go methods bound via Wails (@api, @app, @models) and subscribes to Wails runtime events (log, success, failure, reset, navigate). | wails-ipc-binding |
| embeds | installer | betterdiscord-installer | main.go:17, wails.json:6, scripts/build-frontend.sh:7 | Go embeds static SvelteKit build artifacts from frontend/build via //go:embed all:frontend/build. | embedded-assets |

## 8. External services and projects

| name | type | declared_in | registry | url | used_by |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | app.go:39, betterdiscord/download.go:15, betterdiscord/download.go:20, frontend/src/lib/components/SocialLinks.svelte:6, frontend/src/lib/components/SocialLinks.svelte:7, .goreleaser.yaml:142, scripts/build-appimage.sh:41 | github | https://api.github.com | app.go::CheckForUpdate, betterdiscord/download.go::downloadFromGitHubRelease, frontend/src/lib/components/SocialLinks.svelte:12, scripts/build-appimage.sh:41 |
| BetterDiscord Website | servizio o API | betterdiscord/download.go:14, frontend/src/lib/components/SocialLinks.svelte:5, frontend/src/routes/actions/perform/[action]/+page.svelte:30 |  | https://betterdiscord.app | betterdiscord/download.go::download, frontend/src/lib/components/SocialLinks.svelte:12 |
| Inter Font CDN | servizio o API | frontend/src/lib/styles/global.css:1 |  | https://rsms.me/inter/inter.css | frontend/src/routes/+layout.svelte:4 |
| Discord desktop client | applicazione | discord/paths_windows.go:13, discord/paths_darwin.go:17, discord/paths_linux.go:20, discord/process.go:59, discord/process.go:85 | discord |  | discord/process.go::stop, discord/process.go::start, discord/injection.go::inject, discord/injection.go::uninject |
|  | servizio o API | .github/workflows/ci.yml:1, .github/workflows/release.yml:1, .github/workflows/snapshot.yml:1 | github.actions |  | .github/workflows/ci.yml, .github/workflows/release.yml, .github/workflows/snapshot.yml |

## 9. Entry points

### route

| module | method | path | literal | handler | at | generated_binding |
| --- | --- | --- | --- | --- | --- | --- |
| installer | INVOKE | main.App.GetVersion | GetVersion | app.go::GetVersion | app.go:27 | frontend/src/lib/wailsjs/go/main/App.js:9 |
| installer | INVOKE | main.App.CheckForUpdate | CheckForUpdate | app.go::CheckForUpdate | app.go:31 | frontend/src/lib/wailsjs/go/main/App.js:5 |
| installer | INVOKE | api.Controller.GetDiscordPath | GetDiscordPath | api/controller.go::GetDiscordPath | api/controller.go:34 | frontend/src/lib/wailsjs/go/api/Controller.js:13 |
| installer | INVOKE | api.Controller.BrowseForDiscord | BrowseForDiscord | api/controller.go::BrowseForDiscord | api/controller.go:120 | frontend/src/lib/wailsjs/go/api/Controller.js:5 |
| installer | INVOKE | api.Controller.Install | Install | api/controller.go::Install | api/controller.go:39 | frontend/src/lib/wailsjs/go/api/Controller.js:17 |
| installer | INVOKE | api.Controller.Repair | Repair | api/controller.go::Repair | api/controller.go:75 | frontend/src/lib/wailsjs/go/api/Controller.js:21 |
| installer | INVOKE | api.Controller.Uninstall | Uninstall | api/controller.go::Uninstall | api/controller.go:58 | frontend/src/lib/wailsjs/go/api/Controller.js:33 |
| installer | INVOKE | api.Controller.ConfirmAction | ConfirmAction | api/controller.go::ConfirmAction | api/controller.go:141 | frontend/src/lib/wailsjs/go/api/Controller.js:9 |
| installer | INVOKE | api.Controller.ShowNotice | ShowNotice | api/controller.go::ShowNotice | api/controller.go:159 | frontend/src/lib/wailsjs/go/api/Controller.js:29 |
| betterdiscord-installer | GET | / | License Agreement | frontend/src/routes/+page.svelte | frontend/src/routes/+page.svelte:9 |  |
| betterdiscord-installer | GET | /actions | Choose an Action | frontend/src/routes/actions/+page.svelte | frontend/src/routes/actions/+page.svelte:16 |  |
| betterdiscord-installer | GET | /actions/setup/[action] | Choose Discord Versions | frontend/src/routes/actions/setup/[action]/+page.svelte | frontend/src/routes/actions/setup/[action]/+page.svelte:22 |  |
| betterdiscord-installer | GET | /actions/configure/[action] | titleByAction[app.action] | frontend/src/routes/actions/configure/[action]/+page.svelte | frontend/src/routes/actions/configure/[action]/+page.svelte:97 |  |
| betterdiscord-installer | GET | /actions/perform/[action] | nextAction={quit} | frontend/src/routes/actions/perform/[action]/+page.svelte | frontend/src/routes/actions/perform/[action]/+page.svelte:91 |  |

### page

| module | template | title | route | at |
| --- | --- | --- | --- | --- |
| betterdiscord-installer | frontend/src/routes/+page.svelte | License Agreement | / | frontend/src/routes/+page.svelte:9 |
| betterdiscord-installer | frontend/src/routes/actions/+page.svelte | Choose an Action | /actions | frontend/src/routes/actions/+page.svelte:16 |
| betterdiscord-installer | frontend/src/routes/actions/setup/[action]/+page.svelte | Choose Discord Versions | /actions/setup/[action] | frontend/src/routes/actions/setup/[action]/+page.svelte:22 |
| betterdiscord-installer | frontend/src/routes/actions/configure/[action]/+page.svelte | Configure Install / Configure Repair / Configure Uninstall | /actions/configure/[action] | frontend/src/routes/actions/configure/[action]/+page.svelte:97 |
| betterdiscord-installer | frontend/src/routes/actions/perform/[action]/+page.svelte | Install / Repair / Uninstall | /actions/perform/[action] | frontend/src/routes/actions/perform/[action]/+page.svelte:91 |
| betterdiscord-installer | frontend/src/routes/+error.svelte |  |  | frontend/src/routes/+error.svelte:5 |

### action

| module | label | in | at | does |
| --- | --- | --- | --- | --- |
| betterdiscord-installer | I accept the license agreement. | frontend/src/routes/+page.svelte | frontend/src/routes/+page.svelte:18 | toggles app.eulaAgreed enabling Next to /actions |
| betterdiscord-installer | Copy | frontend/src/lib/components/TextDisplay.svelte | frontend/src/lib/components/TextDisplay.svelte:59 | writes displayed license text or installation logs to OS clipboard |
| betterdiscord-installer | Install BetterDiscord | frontend/src/routes/actions/+page.svelte | frontend/src/routes/actions/+page.svelte:24 | selects app.action = install |
| betterdiscord-installer | Repair BetterDiscord | frontend/src/routes/actions/+page.svelte | frontend/src/routes/actions/+page.svelte:28 | selects app.action = repair |
| betterdiscord-installer | Uninstall BetterDiscord | frontend/src/routes/actions/+page.svelte | frontend/src/routes/actions/+page.svelte:32 | selects app.action = uninstall |
| betterdiscord-installer | Browse | frontend/src/routes/actions/setup/[action]/+page.svelte | frontend/src/routes/actions/setup/[action]/+page.svelte:32 | INVOKE api.Controller.BrowseForDiscord for the channel |
| betterdiscord-installer | Channel checkbox | frontend/src/routes/actions/setup/[action]/+page.svelte | frontend/src/routes/actions/setup/[action]/+page.svelte:34 | selects or deselects discovered Discord channel for the action |
| betterdiscord-installer | Action option toggle | frontend/src/routes/actions/configure/[action]/+page.svelte | frontend/src/routes/actions/configure/[action]/+page.svelte:120 | toggles install, repair, or uninstall option boolean in app.options |
| betterdiscord-installer | Back | frontend/src/lib/components/Footer.svelte | frontend/src/lib/components/Footer.svelte:78 | navigates to app.navigation.previous (or Ctrl+ArrowLeft) |
| betterdiscord-installer | Next / Install / Repair / Uninstall / Quit | frontend/src/lib/components/Footer.svelte | frontend/src/lib/components/Footer.svelte:81 | navigates to app.navigation.next or invokes nextAction (quit on perform page) |
| betterdiscord-installer | minimize | frontend/src/lib/components/Titlebar.svelte | frontend/src/lib/components/Titlebar.svelte:83 | minimizes native Wails window via WindowMinimise |
| betterdiscord-installer | close | frontend/src/lib/components/Titlebar.svelte | frontend/src/lib/components/Titlebar.svelte:94 | INVOKE api.Controller.ConfirmAction and exits via Wails Quit on Yes |
| betterdiscord-installer | version text (10 clicks / right-click) | frontend/src/lib/components/Titlebar.svelte | frontend/src/lib/components/Titlebar.svelte:66 | unlocks or relocks hidden developer build install option in app.devUnlocked |
| betterdiscord-installer | Website | frontend/src/lib/components/SocialLinks.svelte | frontend/src/lib/components/SocialLinks.svelte:17 | opens https://betterdiscord.app via Wails BrowserOpenURL |
| betterdiscord-installer | GitHub | frontend/src/lib/components/SocialLinks.svelte | frontend/src/lib/components/SocialLinks.svelte:22 | opens https://github.com/BetterDiscord/BetterDiscord via Wails BrowserOpenURL |
| betterdiscord-installer | Donate | frontend/src/lib/components/SocialLinks.svelte | frontend/src/lib/components/SocialLinks.svelte:27 | opens https://github.com/sponsors/zerebos/ via Wails BrowserOpenURL |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| installer | main.go::main | main.go:23 | Wails desktop application entry point (wails dev / wails build / GoReleaser) |
| installer | scripts/winres/main.go::main | scripts/winres/main.go:33 | Windows .syso resource generator invoked by GoReleaser pre-build hook (.goreleaser.yaml:57) |
| installer | discord/assets/app_index.js | discord/assets/app_index.js:1 | Embedded Electron entry point written to Discord resources/app/index.js during injection |
| betterdiscord-installer | frontend/src/app.html | frontend/src/app.html:1 | SvelteKit SPA root HTML template built into frontend/build and embedded in Go |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| installer | main.go::main | main.go:39 | Wails OnStartup callback: sets contexts, invokes CheckForUpdate, wires log.SetOutput(controller) |
| installer | backend_linux.go::init | backend_linux.go:12 | Linux init(): defaults GDK_BACKEND to x11,wayland when unset |
| installer | discord/paths_windows.go::init | discord/paths_windows.go:11 | Windows init(): discovers Discord installs under LOCALAPPDATA and PROGRAMDATA |
| installer | discord/paths_darwin.go::init | discord/paths_darwin.go:10 | macOS init(): discovers Discord app bundles under /Applications and ~/Applications |
| installer | discord/paths_linux.go::init | discord/paths_linux.go:12 | Linux/WSL init(): discovers native, Flatpak, and WSL Discord installs |
| betterdiscord-installer |  | frontend/src/routes/+layout.svelte:14 | Svelte onMount: installs keydown listener blocking Ctrl/Cmd +/- zoom |
| betterdiscord-installer |  | frontend/src/routes/actions/perform/[action]/+page.svelte:68 | Svelte onMount: registers Wails event listeners and triggers Install, Repair, or Uninstall |
| betterdiscord-installer |  | frontend/src/routes/actions/perform/[action]/+page.svelte:47 | Svelte onDestroy: unregisters log, success, failure, reset, and navigate Wails listeners |

### event

| module | what | at | listener |
| --- | --- | --- | --- |
| installer | Wails runtime event log: streams Go log.Printf output from Controller.Write to Perform Action | api/controller.go:30 | frontend/src/routes/actions/perform/[action]/+page.svelte:71 |
| installer | Wails runtime event success: signals completion of Install, Repair, or Uninstall | api/controller.go:55 | frontend/src/routes/actions/perform/[action]/+page.svelte:72 |
| installer | Wails runtime event failure: signals error during Install, Repair, or Uninstall | api/controller.go:50 | frontend/src/routes/actions/perform/[action]/+page.svelte:73 |
| installer | Wails runtime event reset: clears Perform Action logs before repair-to-install navigation | api/controller.go:107 | frontend/src/routes/actions/perform/[action]/+page.svelte:74 |
| installer | Wails runtime event navigate: redirects UI to /actions/configure/install after Repair Complete Yes | api/controller.go:108 | frontend/src/routes/actions/perform/[action]/+page.svelte:75 |
| betterdiscord-installer | svelte:window onkeydown for Ctrl+ArrowLeft and Ctrl+ArrowRight wizard navigation | frontend/src/lib/components/Footer.svelte:73 |  |

### test

| module | what | at | symbol | runner |
| --- | --- | --- | --- | --- |
| installer |  | betterdiscord/download_test.go:56 | betterdiscord/download_test.go::TestDownload_FromWebsite | go test |
| installer |  | betterdiscord/download_test.go:82 | betterdiscord/download_test.go::TestDownload_FallsBackToGitHub | go test |
| installer |  | betterdiscord/download_test.go:112 | betterdiscord/download_test.go::TestDownload_GitHubMissingAsset | go test |
| installer |  | betterdiscord/download_test.go:131 | betterdiscord/download_test.go::TestDownload_DevBuildUsesCanaryAndSkipsWebsite | go test |
| installer |  | betterdiscord/download_test.go:169 | betterdiscord/download_test.go::TestDownload_DevBuildHardFailsWithoutStableFallback | go test |
| installer |  | betterdiscord/download_test.go:201 | betterdiscord/download_test.go::TestDownload_SkipsWhenAlreadyDownloaded | go test |
| installer |  | betterdiscord/install_test.go:10 | betterdiscord/install_test.go::TestNew | go test |
| installer |  | betterdiscord/install_test.go:43 | betterdiscord/install_test.go::TestBDInstall_GettersSetters | go test |
| installer |  | betterdiscord/install_test.go:70 | betterdiscord/install_test.go::TestBDInstall_Prepare | go test |
| installer |  | betterdiscord/install_test.go:97 | betterdiscord/install_test.go::TestBDInstall_Prepare_AlreadyExists | go test |
| installer |  | betterdiscord/install_test.go:129 | betterdiscord/install_test.go::TestBDInstall_Repair | go test |
| installer |  | betterdiscord/install_test.go:163 | betterdiscord/install_test.go::TestBDInstall_Repair_NoPluginsFile | go test |
| installer |  | betterdiscord/install_test.go:177 | betterdiscord/install_test.go::TestBDInstall_Repair_MultipleChannels | go test |
| installer |  | betterdiscord/install_test.go:217 | betterdiscord/install_test.go::TestBDInstall_RepairWithOptions_AllToggles | go test |
| installer |  | betterdiscord/install_test.go:290 | betterdiscord/install_test.go::TestBDInstall_RepairWithOptions_PartialToggles | go test |
| installer |  | betterdiscord/install_test.go:327 | betterdiscord/install_test.go::TestGetInstallation_WithBase | go test |
| installer |  | betterdiscord/install_test.go:337 | betterdiscord/install_test.go::TestGetInstallation_Singleton | go test |
| installer |  | betterdiscord/install_test.go:356 | betterdiscord/install_test.go::TestMakeDirectory | go test |
| installer |  | betterdiscord/install_test.go:378 | betterdiscord/install_test.go::TestBDInstall_HasDownloaded | go test |
| installer |  | betterdiscord/install_test.go:393 | betterdiscord/install_test.go::TestBDInstall_PathStructure | go test |
| installer |  | discord/injection_test.go:26 | discord/injection_test.go::TestIsInjected | go test |
| installer |  | discord/injection_test.go:54 | discord/injection_test.go::TestInject_Clean | go test |
| installer |  | discord/injection_test.go:89 | discord/injection_test.go::TestInject_Idempotent | go test |
| installer |  | discord/injection_test.go:124 | discord/injection_test.go::TestInject_LiveAsarWinsOverStalePreserved | go test |
| installer |  | discord/injection_test.go:157 | discord/injection_test.go::TestUninject_RestoresExactly | go test |
| installer |  | discord/injection_test.go:189 | discord/injection_test.go::TestUninject_RemovesStalePreservedWhenLiveAsarPresent | go test |
| installer |  | discord/injection_test.go:221 | discord/injection_test.go::TestUninject_NotInjectedIsNoop | go test |
| installer |  | discord/injection_test.go:240 | discord/injection_test.go::TestUninject_RefusesWhenNoAsarPresent | go test |
| installer |  | discord/injection_test.go:258 | discord/injection_test.go::TestInject_NoAppAsarErrors | go test |
| installer |  | discord/injection_test.go:270 | discord/injection_test.go::TestInject_EmptyResourcesPathErrors | go test |
| installer |  | discord/injection_test.go:277 | discord/injection_test.go::TestUninject_EmptyResourcesPathErrors | go test |
| installer |  | discord/injection_test.go:287 | discord/injection_test.go::TestInject_RollbackRestoresLaunchableOnReinject | go test |
| installer |  | discord/injection_test.go:317 | discord/injection_test.go::TestInject_ProbeFailAbortsBeforeRename | go test |
| installer |  | discord/injection_test.go:353 | discord/injection_test.go::TestInjectThenResolve_RemainsDiscoverable | go test |
| installer |  | discord/injection_test.go:389 | discord/injection_test.go::TestInject_RollbackOnMidOpFailure | go test |
| installer |  | discord/install_test.go:15 | discord/install_test.go::TestUninstallBD_UninjectOnly | go test |
| installer |  | discord/install_test.go:46 | discord/install_test.go::TestGetBetterDiscordInstall_Global | go test |
| installer |  | discord/install_test.go:60 | discord/install_test.go::TestGetBetterDiscordInstall_FlatpakRecomputesDataRoot | go test |
| installer |  | discord/paths_common_test.go:39 | discord/paths_common_test.go::TestValidateWindowsStyleInstall_ResolvesInjected | go test |
| installer |  | discord/paths_common_test.go:54 | discord/paths_common_test.go::TestResolveResources_InjectedResourcesDir | go test |
| installer |  | discord/paths_common_test.go:64 | discord/paths_common_test.go::TestValidateWindowsStyleInstall_FromDiscordRoot | go test |
| installer |  | discord/paths_common_test.go:79 | discord/paths_common_test.go::TestValidateWindowsStyleInstall_PicksLatestVersion | go test |
| installer |  | discord/paths_common_test.go:96 | discord/paths_common_test.go::TestValidateWindowsStyleInstall_FromAppFolder | go test |
| installer |  | discord/paths_common_test.go:111 | discord/paths_common_test.go::TestValidateWindowsStyleInstall_FromResourcesFolder | go test |
| installer |  | discord/paths_common_test.go:124 | discord/paths_common_test.go::TestValidateWindowsStyleInstall_MissingAsar | go test |
| installer |  | discord/paths_common_test.go:137 | discord/paths_common_test.go::TestValidateUnixStyleInstall_FromChannelRoot | go test |
| installer |  | discord/paths_common_test.go:155 | discord/paths_common_test.go::TestValidateUnixStyleInstall_FromVersionFolder | go test |
| installer |  | discord/paths_common_test.go:170 | discord/paths_common_test.go::TestValidateUnixStyleInstall_FlatpakDetection | go test |
| installer |  | discord/paths_common_test.go:188 | discord/paths_common_test.go::TestValidateUnixStyleInstall_MacOSBundle | go test |
| installer |  | discord/paths_common_test.go:216 | discord/paths_common_test.go::TestIsSnapPath | go test |
| installer |  | discord/paths_common_test.go:239 | discord/paths_common_test.go::TestValidateWindowsStyleInstall_SkipsBrokenLatestVersion | go test |
| installer |  | discord/paths_common_test.go:260 | discord/paths_common_test.go::TestReadBuildInfo | go test |
| installer |  | discord/paths_common_test.go:293 | discord/paths_common_test.go::TestNewResourcesInstall_PrefersBuildInfo | go test |
| installer |  | discord/paths_common_test.go:311 | discord/paths_common_test.go::TestNewResourcesInstall_FallsBackToPath | go test |
| installer |  | discord/paths_test.go:9 | discord/paths_test.go::TestGetVersion | go test |
| installer |  | discord/paths_test.go:42 | discord/paths_test.go::TestGetChannel | go test |
| installer |  | types/channel_test.go:8 | types/channel_test.go::TestDiscordChannel_String | go test |
| installer |  | types/channel_test.go:28 | types/channel_test.go::TestDiscordChannel_Name | go test |
| installer |  | types/channel_test.go:48 | types/channel_test.go::TestDiscordChannel_Exe | go test |
| installer |  | types/channel_test.go:128 | types/channel_test.go::TestDiscordChannel_Exe_CurrentPlatform | go test |
| installer |  | types/channel_test.go:166 | types/channel_test.go::TestParseChannel | go test |
| installer |  | types/channel_test.go:195 | types/channel_test.go::TestDiscordChannel_TSName | go test |
| installer |  | types/channel_test.go:215 | types/channel_test.go::TestChannelsConstant | go test |
| installer |  | types/channel_test.go:229 | types/channel_test.go::TestDiscordChannel_EnumValues | go test |
| installer |  | utils/download_test.go:13 | utils/download_test.go::TestDownloadFile | go test |
| installer |  | utils/download_test.go:60 | utils/download_test.go::TestDownloadFile_BadStatusCode | go test |
| installer |  | utils/download_test.go:76 | utils/download_test.go::TestDownloadFile_InvalidURL | go test |
| installer |  | utils/download_test.go:86 | utils/download_test.go::TestDownloadFile_InvalidPath | go test |
| installer |  | utils/download_test.go:101 | utils/download_test.go::TestDownloadJSON | go test |
| installer |  | utils/download_test.go:141 | utils/download_test.go::TestDownloadJSON_BadStatusCode | go test |
| installer |  | utils/download_test.go:157 | utils/download_test.go::TestDownloadJSON_InvalidJSON | go test |
| installer |  | utils/download_test.go:174 | utils/download_test.go::TestDownloadJSON_ComplexStruct | go test |
| installer |  | utils/download_test.go:221 | utils/download_test.go::TestDownloadJSON_InvalidURL | go test |
| installer |  | utils/paths_test.go:9 | utils/paths_test.go::TestExists | go test |
| installer |  | utils/paths_test.go:41 | utils/paths_test.go::TestFilter | go test |
| installer |  | utils/paths_test.go:98 | utils/paths_test.go::TestFilterWithStrings | go test |
| installer |  | utils/paths_test.go:119 | utils/paths_test.go::TestFilterWithStructs | go test |
| installer |  | utils/strings_test.go:8 | utils/strings_test.go::TestFormatVersion | go test |
| installer |  | utils/strings_test.go:56 | utils/strings_test.go::TestSplitVersion | go test |
| installer |  | utils/strings_test.go:94 | utils/strings_test.go::TestCompareVersions | go test |
| installer |  | wsl/wsl_test.go:14 | wsl/wsl_test.go::TestInfo_NotWSLWhenNoSignals | go test |
| installer |  | wsl/wsl_test.go:35 | wsl/wsl_test.go::TestInfo_WSLDistroName | go test |
| betterdiscord-installer | Button: renders content inside the button | frontend/src/lib/components/Button.test.ts:8 |  | vitest |
| betterdiscord-installer | Button: uses the primary style when requested | frontend/src/lib/components/Button.test.ts:22 |  | vitest |
| betterdiscord-installer | Checkbox: renders the label and initial checked state | frontend/src/lib/components/Checkbox.test.ts:7 |  | vitest |
| betterdiscord-installer | Checkbox: toggles when pressing Enter on the label | frontend/src/lib/components/Checkbox.test.ts:19 |  | vitest |
| betterdiscord-installer | ProgressBar: renders a determinate width from value and max | frontend/src/lib/components/ProgressBar.test.ts:7 |  | vitest |
| betterdiscord-installer | ProgressBar: renders two fills in indeterminate mode | frontend/src/lib/components/ProgressBar.test.ts:20 |  | vitest |
| betterdiscord-installer | Radio: renders radio input with value and content | frontend/src/lib/components/Radio.test.ts:8 |  | vitest |
| betterdiscord-installer | Spinner: renders an indeterminate progressbar | frontend/src/lib/components/Spinner.test.ts:7 |  | vitest |
| betterdiscord-installer | handlers: checkItem toggles and dispatches change | frontend/src/lib/utils/handlers.test.ts:24 |  | vitest |
| betterdiscord-installer | handlers: checkItem dispatches a bubbling change so delegated onchange handlers fire | frontend/src/lib/utils/handlers.test.ts:35 |  | vitest |
| betterdiscord-installer | handlers: handleKeyboardToggle toggles on Enter | frontend/src/lib/utils/handlers.test.ts:49 |  | vitest |
| betterdiscord-installer | handlers: handleArrowKeys cycles with ArrowDown | frontend/src/lib/utils/handlers.test.ts:58 |  | vitest |

## 10. Routes and their callers

| kind | module | method | path | caller | handler | through |
| --- | --- | --- | --- | --- | --- | --- |
|  | installer | INVOKE | main.App.GetVersion | frontend/src/lib/components/Titlebar.svelte:12 | app.go::GetVersion | frontend/src/lib/wailsjs/go/main/App.js:9 |
|  | installer | INVOKE | api.Controller.GetDiscordPath | frontend/src/lib/stores/state.svelte.ts:31 | api/controller.go::GetDiscordPath | frontend/src/lib/wailsjs/go/api/Controller.js:13 |
|  | installer | INVOKE | api.Controller.BrowseForDiscord | frontend/src/routes/actions/setup/[action]/+page.svelte:16 | api/controller.go::BrowseForDiscord | frontend/src/lib/wailsjs/go/api/Controller.js:5 |
|  | installer | INVOKE | api.Controller.Install | frontend/src/routes/actions/perform/[action]/+page.svelte:79 | api/controller.go::Install | frontend/src/lib/wailsjs/go/api/Controller.js:17 |
|  | installer | INVOKE | api.Controller.Repair | frontend/src/routes/actions/perform/[action]/+page.svelte:82 | api/controller.go::Repair | frontend/src/lib/wailsjs/go/api/Controller.js:21 |
|  | installer | INVOKE | api.Controller.Uninstall | frontend/src/routes/actions/perform/[action]/+page.svelte:85 | api/controller.go::Uninstall | frontend/src/lib/wailsjs/go/api/Controller.js:33 |
|  | installer | INVOKE | api.Controller.ConfirmAction | frontend/src/lib/utils/quit.ts:6 | api/controller.go::ConfirmAction | frontend/src/lib/wailsjs/go/api/Controller.js:9 |
|  | betterdiscord-installer | GET | /actions | frontend/src/routes/+page.svelte:9 | frontend/src/routes/actions/+page.svelte | frontend/src/lib/components/Footer.svelte:38 |
|  | betterdiscord-installer | GET | / | frontend/src/routes/actions/+page.svelte:16 | frontend/src/routes/+page.svelte | frontend/src/lib/components/Footer.svelte:45 |
|  | betterdiscord-installer | GET | /actions/setup/[action] | frontend/src/routes/actions/+page.svelte:16 | frontend/src/routes/actions/setup/[action]/+page.svelte | frontend/src/lib/components/Footer.svelte:38 |
|  | betterdiscord-installer | GET | /actions | frontend/src/routes/actions/setup/[action]/+page.svelte:22 | frontend/src/routes/actions/+page.svelte | frontend/src/lib/components/Footer.svelte:45 |
|  | betterdiscord-installer | GET | /actions/configure/[action] | frontend/src/routes/actions/setup/[action]/+page.svelte:22 | frontend/src/routes/actions/configure/[action]/+page.svelte | frontend/src/lib/components/Footer.svelte:38 |
|  | betterdiscord-installer | GET | /actions/setup/[action] | frontend/src/routes/actions/configure/[action]/+page.svelte:97 | frontend/src/routes/actions/setup/[action]/+page.svelte | frontend/src/lib/components/Footer.svelte:45 |
|  | betterdiscord-installer | GET | /actions/perform/[action] | frontend/src/routes/actions/configure/[action]/+page.svelte:97 | frontend/src/routes/actions/perform/[action]/+page.svelte | frontend/src/lib/components/Footer.svelte:38 |
|  | betterdiscord-installer | GET | /actions/configure/[action] | frontend/src/routes/actions/perform/[action]/+page.svelte:91 | frontend/src/routes/actions/configure/[action]/+page.svelte | frontend/src/lib/components/Footer.svelte:45 |
| event-driven redirect from api/controller.go:108 | betterdiscord-installer | GET | /actions/configure/[action] | frontend/src/routes/actions/perform/[action]/+page.svelte:44 | frontend/src/routes/actions/configure/[action]/+page.svelte |  |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| GET | /repos/BetterDiscord/Installer/releases/latest | github | fetches latest installer release metadata for startup update check | app.go:39 | main.go:46 |
|  |  | github | opens latest installer release HTML URL in default system browser on Yes | app.go:69 | main.go:46 |
| GET | /Download/betterdiscord.asar | BetterDiscord Website | downloads stable betterdiscord.asar from betterdiscord.app | betterdiscord/download.go:37 | discord/install.go:46 |
| GET | /repos/BetterDiscord/BetterDiscord/releases/latest | github | fetches stable BetterDiscord release metadata on website download fallback | betterdiscord/download.go:61 | betterdiscord/download.go:54 |
| GET | /repos/BetterDiscord/BetterDiscord/releases/tags/canary | github | fetches rolling canary development build release metadata when useDevBuild is true | betterdiscord/download.go:61 | betterdiscord/download.go:34 |
| GET |  | github | downloads betterdiscord.asar release asset URL returned by GitHub Releases API | betterdiscord/download.go:89 | betterdiscord/download.go:34, betterdiscord/download.go:54 |
| GET | /inter/inter.css | Inter Font CDN | loads Inter webfont stylesheet into the Wails webview | frontend/src/lib/styles/global.css:1 | frontend/src/routes/+layout.svelte:4 |
|  |  | BetterDiscord Website | opens https://betterdiscord.app in default browser via Wails BrowserOpenURL | frontend/src/lib/components/SocialLinks.svelte:12 | frontend/src/lib/components/SocialLinks.svelte:17 |
|  |  | github | opens BetterDiscord repository and GitHub Sponsors pages via Wails BrowserOpenURL | frontend/src/lib/components/SocialLinks.svelte:12 | frontend/src/lib/components/SocialLinks.svelte:22, frontend/src/lib/components/SocialLinks.svelte:27 |
| GET | /AppImage/appimagetool/releases/download/1.9.1/appimagetool-x86_64.AppImage | github | downloads pinned appimagetool binary (verified against SHA-256) during Linux release packaging | scripts/build-appimage.sh:41 | .goreleaser.yaml:34 |
|  |  | github | publishes GitHub release assets, pushes BetterDiscord/homebrew-tap cask update, and opens winget-pkgs PR | .goreleaser.yaml:142 | .github/workflows/release.yml:115 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| frontend-memory/app | Svelte 5 reactive $state object in webview memory | frontend/src/lib/stores/state.svelte.ts:5 | entità | frontend/src/lib/stores/state.svelte.ts:32, frontend/src/routes/+page.svelte:18, frontend/src/routes/actions/+page.svelte:24, frontend/src/routes/actions/setup/[action]/+page.svelte:17, frontend/src/routes/actions/setup/[action]/+page.svelte:34, frontend/src/routes/actions/configure/[action]/+page.svelte:120, frontend/src/routes/actions/perform/[action]/+page.svelte:42, frontend/src/lib/components/Titlebar.svelte:33, frontend/src/lib/components/Titlebar.svelte:39, frontend/src/lib/components/Page.svelte:24, frontend/src/lib/components/Footer.svelte:35 | frontend/src/routes/+page.svelte:9, frontend/src/routes/actions/+page.svelte:9, frontend/src/routes/actions/setup/[action]/+page.svelte:14, frontend/src/routes/actions/configure/[action]/+page.svelte:27, frontend/src/routes/actions/configure/[action]/+page.svelte:82, frontend/src/routes/actions/perform/[action]/+page.svelte:55, frontend/src/routes/actions/perform/[action]/+page.svelte:58, frontend/src/routes/actions/perform/[action]/+page.svelte:79, frontend/src/lib/components/Titlebar.svelte:31, frontend/src/lib/components/Footer.svelte:18 |
| backend-memory/allDiscordInstalls | in-memory Go package map of discovered DiscordInstall records by channel | discord/paths.go:14 | entità | discord/paths.go::GetAllInstalls, discord/paths.go::AddCustomPath | discord/paths.go::GetSuggestedPath, discord/paths.go::ResolvePath |
| backend-memory/globalBDInstall | in-memory Go singleton BDInstall holding paths and hasDownloaded cache flag | betterdiscord/install.go:91 | entità | betterdiscord/install.go::GetInstallation, betterdiscord/download.go::download, betterdiscord/download.go::downloadFromGitHubRelease | betterdiscord/install.go::GetInstallation, betterdiscord/download.go::download |
| backend-memory/wslInfo | in-memory sync.Once cached WSL environment info | wsl/wsl.go:12 | entità | wsl/wsl.go::loadWSLInfo | wsl/wsl.go::Info, wsl/wsl.go::IsWSL, wsl/wsl.go::WindowsHome |
| files/discord-resources | local Discord resources directory holding build_info.json, app.asar, preserved betterdiscord.app.asar, and injected app/ loader | discord/paths_common.go:24, discord/injection.go:69 | filesystem | discord/injection.go::probeWritable, discord/injection.go::inject, discord/injection.go::uninject | discord/paths_common.go::readBuildInfo, discord/paths_common.go::hasDiscordApp, discord/paths_common.go::latestAppDir, discord/injection.go::IsInjected |
| files/betterdiscord-data | user BetterDiscord folder (or Flatpak ~/.var/app/com.discordapp.*/config/BetterDiscord) holding data/betterdiscord.asar, plugins/, themes/, channel configs/caches, and backup/repair-* | betterdiscord/install.go:124, betterdiscord/setup.go:45 | filesystem | betterdiscord/setup.go::prepare, betterdiscord/setup.go::repair, betterdiscord/setup.go::backupFile, betterdiscord/download.go::download, betterdiscord/download.go::downloadFromGitHubRelease, betterdiscord/install.go::RemoveAll | betterdiscord/install.go::IsAsarInstalled, betterdiscord/setup.go::backupFile, discord/assets/app_index.js:22 |
| files/proc-version | Linux /proc/version pseudo-file read to detect Microsoft WSL kernel signature | wsl/wsl.go:40 | filesystem |  | wsl/wsl.go::loadWSLInfo |

## 13. Configuration

| kind | declared_in | key | reads | value | note |
| --- | --- | --- | --- | --- | --- |
|  | backend_linux.go:13 | GDK_BACKEND | backend_linux.go:13 | x11,wayland | set automatically on Linux if unset to prevent KWin double titlebars on Wayland |
|  | discord/paths_windows.go:13 | LOCALAPPDATA | discord/paths_windows.go:13, discord/paths_windows.go:36 |  |  |
|  | discord/paths_windows.go:14 | PROGRAMDATA | discord/paths_windows.go:14 |  |  |
|  | discord/paths_windows.go:14 | USERNAME | discord/paths_windows.go:14 |  |  |
|  | discord/paths_linux.go:89, discord/assets/app_index.js:18 | HOME | discord/paths_linux.go:89, discord/assets/app_index.js:18 |  |  |
|  | discord/assets/app_index.js:19 | XDG_CONFIG_HOME | discord/assets/app_index.js:19 |  |  |
|  | wsl/wsl.go:34 | WSL_DISTRO_NAME | wsl/wsl.go:34 |  |  |
|  | wsl/wsl.go:51 | WSL_INTEROP | wsl/wsl.go:51 |  |  |
|  | .goreleaser.yaml:16, .github/workflows/release.yml:125, .github/workflows/snapshot.yml:59 | RELEASE_OS | .goreleaser.yaml:16, .goreleaser.yaml:37, .goreleaser.yaml:60, .goreleaser.yaml:140 |  |  |
|  | .github/workflows/release.yml:119 | GORELEASER_CURRENT_TAG | .github/workflows/release.yml:119 |  |  |
|  | .github/workflows/release.yml:117 | GITHUB_TOKEN | .github/workflows/release.yml:117, .github/workflows/release.yml:124 |  |  |
|  | .github/workflows/release.yml:124, .goreleaser.yaml:197, .goreleaser.yaml:224 | GH_PAT | .goreleaser.yaml:197, .goreleaser.yaml:224 |  |  |
| Go ldflags build variable | main.go:21, .goreleaser.yaml:31 | main.version | app.go:28, app.go:34, app.go:47 | v0.0.0-dev |  |
| Vite compile-time define from frontend/src/lib/assets/license.txt | frontend/vite.config.ts:18 | __INSTALLER_LICENSE__ | frontend/src/routes/+page.svelte:17 |  |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | needs | in_daodan | configured_in | before | note | interactive | also_in | whole_system | targets | shell | surface | port |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | installer |  |  | . | go, test, ./... | ci | dichiarato | .github/workflows/ci.yml:78 | run: go test ./... | Runs all Go unit tests across betterdiscord, discord, types, utils, and wsl packages in CI. | go test | unit | `{"tools": [{"name": "go", "at": ".github/workflows/ci.yml:73"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | installer |  |  | . | task, test | project | dichiarato | Taskfile.yml:40 | test: | Runs the Go test suite via Taskfile. | go test | unit | `{"tools": [{"name": "task", "at": "Taskfile.yml:1"}, {"name": "go", "at": "go.mod:3"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | installer |  | Taskfile.yml | . | go, test, ./... | project | dichiarato | Taskfile.yml:43 | go test ./... | Runs all Go unit tests directly. | go test | unit | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | betterdiscord-installer |  |  | frontend | bun, run, test | ci | dichiarato | .github/workflows/ci.yml:44 | run: bun run test | Runs the frontend Vitest component and handler unit tests in CI. | vitest | unit | `{"tools": [{"name": "bun", "at": ".github/workflows/ci.yml:27"}]}` | not measured | frontend/vite.config.ts:20 | `[{"root": "frontend", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:32"}]` |  |  |  |  |  |  |  |  |
| tests | betterdiscord-installer |  |  | frontend | vitest | project | dichiarato | frontend/package.json:17 | "test": "vitest" | Runs Vitest unit tests under jsdom. | vitest | unit | `{"tools": [{"name": "bun", "at": "wails.json:5"}]}` | not measured | frontend/vite.config.ts:20 | `[{"root": "frontend", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Taskfile.yml:29"}]` | Runs interactively in watch mode outside CI; pass `vitest run` or set CI=true for a single non-interactive pass. |  |  |  |  |  |  |  |
| tests | betterdiscord-installer |  |  | frontend | vitest, --watch | project | dichiarato | frontend/package.json:18 | "test:watch": "vitest --watch" | Runs Vitest in explicit watch mode. | vitest | unit |  | not measured | frontend/vite.config.ts:20 |  |  | yes |  |  |  |  |  |  |
| tests | betterdiscord-installer |  |  | frontend | vitest, --ui | project | dichiarato | frontend/package.json:19 | "test:ui": "vitest --ui" | Launches the interactive Vitest browser UI. | vitest | unit |  | not measured | frontend/vite.config.ts:20 |  |  | yes |  |  |  |  |  |  |
| prepares | betterdiscord-installer |  |  | frontend | bun, install, --frozen-lockfile | ci | dichiarato | .github/workflows/ci.yml:32 | run: bun install --frozen-lockfile | Installs pinned frontend dependencies in CI using Bun. |  |  | `{"files": [{"name": "frontend/bun.lock", "at": ".github/workflows/ci.yml:32"}], "tools": [{"name": "bun", "at": ".github/workflows/ci.yml:27"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | betterdiscord-installer |  | Taskfile.yml | frontend | bun, install, --frozen-lockfile | project | dichiarato | Taskfile.yml:29 | bun install --frozen-lockfile | Installs locked frontend packages before building. |  |  | `{"files": [{"name": "frontend/bun.lock", "at": "Taskfile.yml:29"}], "tools": [{"name": "bun", "at": "wails.json:5"}]}` | not measured |  |  |  |  | scripts/build-frontend.sh:6 |  |  |  |  |  |
| prepares | betterdiscord-installer |  |  | frontend | bun, install | project | dichiarato | wails.json:5 | "frontend:install": "bun install" | Wails frontend:install hook installing frontend dependencies. |  |  | `{"tools": [{"name": "bun", "at": "wails.json:5"}]}` | not measured |  |  |  |  | Taskfile.yml:84 |  |  |  |  |  |
| prepares | installer |  |  | . | sudo, apt-get, -yq, install, libgtk-3-dev, libwebkit2gtk-4.1-dev | ci | dichiarato | .github/workflows/ci.yml:94 | libgtk-3-dev libwebkit2gtk-4.1-dev | Installs Linux GTK3 and WebKitGTK 4.1 development headers required for Wails CGO builds. |  |  |  | not measured |  | `[{"root": ".", "argv": ["sudo", "apt-get", "-yq", "update"], "declared_in": ".github/workflows/ci.yml:94"}]` |  |  | .github/workflows/release.yml:96, .github/workflows/snapshot.yml:40 |  |  |  |  |  |
| prepares | installer |  |  | . | go, mod, download | project | dichiarato | .goreleaser.yaml:11 | - go mod download | Downloads Go module dependencies into the local cache. |  |  | `{"files": [{"name": "go.mod", "at": "go.mod:1"}], "tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured |  |  |  |  | Taskfile.yml:82 |  |  |  |  |  |
| prepares |  |  |  | . | task, deps | project | dichiarato | Taskfile.yml:78 | deps: | Tidies, downloads, and verifies Go modules and installs frontend dependencies. |  |  | `{"tools": [{"name": "task", "at": "Taskfile.yml:1"}, {"name": "go", "at": "go.mod:3"}, {"name": "bun", "at": "wails.json:5"}]}` | not measured |  |  |  |  |  | yes | installer, betterdiscord-installer |  |  |  |
| prepares | betterdiscord-installer |  |  | . | sh, ./scripts/build-frontend.sh | project | dichiarato | .goreleaser.yaml:12 | sh ./scripts/build-frontend.sh | Installs and compiles the static SvelteKit frontend into frontend/build for go:embed. |  |  | `{"tools": [{"name": "bun", "at": "scripts/build-frontend.sh:6"}]}` | not measured |  |  |  |  |  |  | betterdiscord-installer, installer |  |  |  |
| prepares | installer |  |  | . | go, run, ./scripts/winres, -version, {{ .Version }} | project | dichiarato | .goreleaser.yaml:57 | go run ./scripts/winres | Generates rsrc_windows_amd64.syso with icon, manifest, and version metadata before Windows Go compilation. |  |  | `{"files": [{"name": "build/windows/icon.ico", "at": "scripts/winres/main.go:55"}, {"name": "build/windows/wails.exe.manifest", "at": "scripts/winres/main.go:77"}, {"name": "build/windows/info.json", "at": "scripts/winres/main.go:87"}], "tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | betterdiscord-installer |  |  | frontend | bun, run, build | ci | dichiarato | .github/workflows/ci.yml:48 | run: bun run build | Builds the static SvelteKit frontend bundle in CI. |  |  | `{"tools": [{"name": "bun", "at": ".github/workflows/ci.yml:27"}]}` | not measured |  | `[{"root": "frontend", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:32"}]` |  |  |  |  |  |  |  |  |
| builds | betterdiscord-installer |  |  | frontend | bun, run, --bun, vite, build | project | dichiarato | frontend/package.json:11 | "build": "bun run --bun vite build" | Builds static frontend assets into frontend/build via Vite and SvelteKit adapter-static. |  |  | `{"tools": [{"name": "bun", "at": "wails.json:6"}]}` | not measured |  |  | Followed automatically by postbuild (touch build/.gitkeep, frontend/package.json:12). |  | wails.json:6, Taskfile.yml:30, scripts/build-frontend.sh:7 |  |  |  |  |  |
| builds | betterdiscord-installer |  |  | . | task, frontend | project | dichiarato | Taskfile.yml:23 | frontend: | Installs locked frontend dependencies and builds frontend/build via Taskfile. |  |  | `{"tools": [{"name": "task", "at": "Taskfile.yml:1"}, {"name": "bun", "at": "Taskfile.yml:29"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | task, build | project | dichiarato | Taskfile.yml:17 | build: | Builds the full Wails desktop installer binary for the current OS (adding -tags webkit2_41 on Linux). |  |  | `{"tools": [{"name": "task", "at": "Taskfile.yml:1"}, {"name": "wails", "at": "Taskfile.yml:20"}, {"name": "go", "at": "go.mod:3"}, {"name": "bun", "at": "wails.json:6"}]}` | not measured |  |  |  |  |  | yes |  |  |  |  |
| builds | installer |  | Taskfile.yml | . | wails, build | project | dichiarato | Taskfile.yml:20 | wails build | Compiles the Wails Go binary after running wails.json frontend hooks (pass -tags webkit2_41 on Linux). |  |  | `{"tools": [{"name": "wails", "at": "Taskfile.yml:20"}, {"name": "go", "at": "go.mod:3"}, {"name": "bun", "at": "wails.json:6"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | goreleaser, release, --snapshot, --clean, --skip=winget,homebrew | ci | dichiarato | .github/workflows/ci.yml:111 | args: release --snapshot --clean --skip=winget,homebrew | Builds a Linux GoReleaser release snapshot (zip and AppImage) in CI without publishing. |  |  | `{"tools": [{"name": "goreleaser", "at": ".github/workflows/ci.yml:107"}, {"name": "go", "at": ".github/workflows/ci.yml:97"}, {"name": "bun", "at": ".github/workflows/ci.yml:102"}]}` | not measured |  | `[{"root": ".", "argv": ["sudo", "apt-get", "-yq", "update"], "declared_in": ".github/workflows/ci.yml:94"}, {"root": ".", "argv": ["sudo", "apt-get", "-yq", "install", "libgtk-3-dev", "libwebkit2gtk-4.1-dev"], "declared_in": ".github/workflows/ci.yml:94"}]` |  |  |  | yes |  |  |  |  |
| builds |  |  |  | . | goreleaser, release, --snapshot, --clean, --skip=${{ matrix.skip_flags }} | ci | dichiarato | .github/workflows/snapshot.yml:57 | args: release --snapshot --clean --skip=${{ matrix.skip_flags }} | Builds cross-OS (linux, windows, or darwin) GoReleaser release snapshots via manual workflow_dispatch without publishing. |  |  | `{"env": [{"name": "RELEASE_OS", "at": ".github/workflows/snapshot.yml:59"}], "tools": [{"name": "goreleaser", "at": ".github/workflows/snapshot.yml:53"}, {"name": "go", "at": ".github/workflows/snapshot.yml:43"}, {"name": "bun", "at": ".github/workflows/snapshot.yml:48"}]}` | not measured |  | `[{"root": ".", "argv": ["sudo", "apt-get", "-yq", "update"], "declared_in": ".github/workflows/snapshot.yml:40"}, {"root": ".", "argv": ["sudo", "apt-get", "-yq", "install", "libgtk-3-dev", "libwebkit2gtk-4.1-dev"], "declared_in": ".github/workflows/snapshot.yml:40"}]` | Linux apt-get prerequisite step runs only on ubuntu-latest (snapshot.yml:39). |  |  | yes |  | yes |  |  |
| builds |  |  |  | . | task, snapshot | project | dichiarato | Taskfile.yml:66 | snapshot: | Builds a local GoReleaser snapshot for the host platform into dist/. |  |  | `{"tools": [{"name": "task", "at": "Taskfile.yml:1"}, {"name": "goreleaser", "at": "Taskfile.yml:72"}]}` | not measured |  |  |  |  |  | yes |  |  |  |  |
| builds |  |  | Taskfile.yml | . | goreleaser, release, --snapshot, --clean, --skip=winget,homebrew | project | dichiarato | Taskfile.yml:72 | goreleaser release --snapshot --clean --skip=winget,homebrew | Runs GoReleaser locally in snapshot mode. |  |  | `{"tools": [{"name": "goreleaser", "at": "Taskfile.yml:72"}, {"name": "go", "at": "go.mod:3"}, {"name": "bun", "at": "scripts/build-frontend.sh:6"}]}` | not measured |  |  |  |  |  | yes |  |  |  |  |
| builds | installer |  |  | . | sh, ./scripts/build-appimage.sh, {{ .Path }} | project | dichiarato | .goreleaser.yaml:34 | sh ./scripts/build-appimage.sh | Packages the built Linux installer binary into a zipped AppImage and emits its SHA-256 sidecar. |  |  | `{"files": [{"name": "build/appicon.png", "at": "scripts/build-appimage.sh:17"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | installer |  |  | . | sh, ./scripts/render-plist.sh, {{ .Version }} | project | dichiarato | .goreleaser.yaml:99 | sh ./scripts/render-plist.sh | Renders the macOS bundle Info.plist with the release version into dist/darwin/Info.plist. |  |  | `{"files": [{"name": "build/darwin/Info.release.plist", "at": "scripts/render-plist.sh:8"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| starts |  | Desktop shell |  | . | task, dev | project | dichiarato | Taskfile.yml:12 | dev: | Starts the Wails desktop webview installer in development mode with live-reloading frontend (adding -tags webkit2_41 on Linux). |  |  | `{"tools": [{"name": "task", "at": "Taskfile.yml:1"}, {"name": "wails", "at": "Taskfile.yml:15"}, {"name": "go", "at": "go.mod:3"}, {"name": "bun", "at": "wails.json:7"}]}` | not measured |  |  |  |  |  | yes |  |  | webview |  |
| starts | installer | Desktop shell | Taskfile.yml | . | wails, dev | project | dichiarato | Taskfile.yml:15 | wails dev | Launches the Go Wails desktop host and webview window while supervising frontend:dev:watcher (bun run dev). |  |  | `{"tools": [{"name": "wails", "at": "Taskfile.yml:15"}, {"name": "go", "at": "go.mod:3"}, {"name": "bun", "at": "wails.json:7"}]}` | not measured |  |  | Pass -tags webkit2_41 on Linux (Taskfile.yml:15). wails.json:8 sets frontend:dev:serverUrl to auto. |  |  |  |  |  | webview |  |
| starts | betterdiscord-installer | Installer UI |  | frontend | bun, run, --bun, vite, dev | project | dichiarato | frontend/package.json:10 | "dev": "bun run --bun vite dev" | Starts the standalone SvelteKit Vite development server for the installer UI (without Go Wails bindings unless hosted by wails dev). |  |  | `{"tools": [{"name": "bun", "at": "wails.json:7"}]}` | not measured |  | `[{"root": "frontend", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Taskfile.yml:29"}]` |  |  | wails.json:7 |  |  |  | web |  |
| starts | betterdiscord-installer | Installer UI |  | frontend | bun, run, --bun, vite, preview | project | dichiarato | frontend/package.json:13 | "preview": "bun run --bun vite preview" | Serves the built static SvelteKit frontend bundle locally via Vite preview. |  |  | `{"tools": [{"name": "bun", "at": "frontend/package.json:13"}]}` | not measured |  | `[{"root": "frontend", "argv": ["bun", "run", "--bun", "vite", "build"], "declared_in": "frontend/package.json:11"}]` |  |  |  |  |  |  | web |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | before | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | installer | Desktop shell | . | dlv, debug, . | proposal | proposto | Starts the Go Wails desktop application under the Delve debugger. | No debug configuration is declared; Delve (dlv debug .) is Go's standard debugger for launching the Wails desktop binary with embedded frontend assets (add --build-flags='-tags webkit2_41' on Linux). | webview | `[{"root": "frontend", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "scripts/build-frontend.sh:6"}, {"root": "frontend", "argv": ["bun", "run", "build"], "declared_in": "scripts/build-frontend.sh:7"}]` | `{"tools": [{"name": "dlv", "at": "go.mod:1"}]}` | main.go:23, go.mod:1, scripts/build-frontend.sh:7 | not measured |
| debug | betterdiscord-installer | Installer UI | frontend | bun, --inspect, run, --bun, vite, dev | proposal | proposto | Starts the SvelteKit Vite dev server with Bun's inspector enabled. | No debug configuration is declared; Bun's --inspect flag attaches a debugger to the Vite frontend dev server. | web | `[{"root": "frontend", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Taskfile.yml:29"}]` |  | frontend/package.json:10, frontend/vite.config.ts:13 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GDK_BACKEND | Overrides the GTK display backend on Linux; defaults to x11,wayland to avoid KWin double titlebars under Wayland. | no | installer | starts, debug | backend_linux.go:13 | no | GTK display backend override on Linux | backend_linux.go:14 |  |
| LOCALAPPDATA | Windows per-user Local AppData folder searched for Discord installations and used as default directory picker path. | no | installer | starts | discord/paths_windows.go:13, discord/paths_windows.go:36 | no | automatic Windows Discord discovery and default browse directory | discord/paths_windows.go:39 |  |
| PROGRAMDATA | Windows ProgramData directory searched alongside USERNAME for Discord installations. | no | installer | starts | discord/paths_windows.go:14 | no | Windows ProgramData Discord discovery |  |  |
| USERNAME | Windows username combined with PROGRAMDATA when scanning for Discord installations. | no | installer | starts | discord/paths_windows.go:14 | no | Windows ProgramData Discord discovery |  |  |
| HOME | Unix home directory used as Linux browse fallback and by the injected Electron loader when XDG_CONFIG_HOME is unset. | no | installer | starts | discord/paths_linux.go:89, discord/assets/app_index.js:18 | no | fallback Linux browse folder and injected Discord loader config resolution | discord/assets/app_index.js:18 |  |
| XDG_CONFIG_HOME | XDG base config directory read at Discord launch by the injected BetterDiscord loader script on Linux. | no | installer | starts | discord/assets/app_index.js:19 | no | custom BetterDiscord config directory on Linux | discord/assets/app_index.js:19 |  |
| WSL_DISTRO_NAME | WSL distribution name checked by wsl.loadWSLInfo to detect execution inside Windows Subsystem for Linux. | no | installer | starts, tests | wsl/wsl.go:34 | no | WSL environment detection |  |  |
| WSL_INTEROP | WSL interop socket path recorded in WSLInfo. | no | installer | starts, tests | wsl/wsl.go:51 | no | WSL interop metadata |  |  |
| RELEASE_OS | Selects which single OS target (linux, windows, darwin) GoReleaser compiles; defaults to host GOOS. | no |  | builds, release | .goreleaser.yaml:16, .goreleaser.yaml:37, .goreleaser.yaml:60, .goreleaser.yaml:140 | no | selecting the OS leg built by GoReleaser | .goreleaser.yaml:16 | `[{"where": "ci", "at": ".github/workflows/release.yml:125", "how": "variable"}, {"where": "ci", "at": ".github/workflows/snapshot.yml:59", "how": "variable"}]` |
| GORELEASER_CURRENT_TAG | Pins the release tag passed to GoReleaser during manual workflow_dispatch runs. | no |  | release | .github/workflows/release.yml:119 | no | manual workflow_dispatch re-release of an existing tag |  | `[{"where": "ci", "at": ".github/workflows/release.yml:119", "how": "variable"}]` |
| GITHUB_TOKEN | GitHub Actions token used by GoReleaser to create and upload GitHub release assets. | yes |  | release | .github/workflows/release.yml:117 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:117", "how": "secret"}]` |
| GH_PAT | Personal access token used by GoReleaser for Homebrew tap commits and winget-pkgs pull requests (falls back to GITHUB_TOKEN in release.yml). | yes |  | release | .goreleaser.yaml:197, .goreleaser.yaml:224 | no | cross-repo publishing to BetterDiscord/homebrew-tap and betterdiscord/winget-pkgs |  | `[{"where": "ci", "at": ".github/workflows/release.yml:124", "how": "secret"}]` |
| PKG_CONFIG_PATH | Documented pkg-config search path needed on Fedora Linux for Wails GTK/WebKitGTK compilation. | no | installer | builds, starts | README.md:160 | no | locating GTK/WebKitGTK pkg-config files on Fedora Linux |  | `[{"where": "docs", "at": "README.md:160", "how": "literal"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| No checksum or signature verification of downloaded betterdiscord.asar | betterdiscord/download.go downloads betterdiscord.asar over HTTPS from betterdiscord.app or GitHub Releases without verifying a digest (also noted in AGENTS.md:151). |
| Unused Wails binding Controller.ShowNotice and unused helpers removeFile and removeDir | api/controller.go:159 exports ShowNotice (generated into Controller.js:29) and betterdiscord/setup.go:89,155 define removeFile and removeDir, but none has a caller in the repository. |
| WSL mode cannot stop or restart Windows Discord processes | discord/process.go enumerates Linux processes via gopsutil; under WSL it cannot see or kill Windows Discord executables, so users must close Discord manually (README.md:100). |
| System-wide Linux Flatpak installs under /var/lib/flatpak lack privilege elevation | discord/paths_linux.go:20 discovers global Flatpak installs, but discord/injection.go:75 aborts when probeWritable fails on root-owned directories (README.md:88). |
| Wails NSIS Windows installer scripts in build/windows/installer/ are unused by release builds | .goreleaser.yaml:132 ships a standalone Windows .exe binary and does not invoke project.nsi or wails_tools.nsh. |
| Repository documentation and issue templates (README.md, CONTRIBUTING.md, AGENTS.md, CLAUDE.md, LICENSE, .github/ISSUE_TEMPLATE/, .github/pull_request_template.md, .github/FUNDING.yml) | Non-runtime documentation, licensing, and GitHub community metadata. |

### Of the graph

| what | class |
| --- | --- |
| Wails exposes Go methods via generated JS wrappers in frontend/src/lib/wailsjs/go/ calling window['go'][pkg][struct][method]; frontend code imports them through SvelteKit aliases (@api, @app, @wails/*, @models) defined in frontend/svelte.config.js:10-16 | indirect_call |
| api/controller.go::ShowNotice (line 159) and app.go::CheckForUpdate (line 31) are exported Wails bindings with no frontend caller; CheckForUpdate is invoked only from Go OnStartup (main.go:46) and ShowNotice is unused | no_caller_in_repository |
| SetContext (app.go:23, api/controller.go:24) and Write (api/controller.go:28) are exported Go lifecycle/io.Writer methods that Wails also wraps in generated JS bindings, not UI RPC endpoints | framework_callback |
| betterdiscord/setup.go::removeFile (line 89) and removeDir (line 155) have no callers in the repository | no_caller_in_repository |
| GitHub release download URLs (apiData.Assets[index].URL at betterdiscord/download.go:89 and apiData.HTMLURL at app.go:69) are resolved dynamically from JSON responses at runtime | dynamic_url |
| Wizard navigation routes (/actions/setup/[action], /actions/configure/[action], /actions/perform/[action]) are built via template strings from app.action and routed centrally through Footer.svelte:38,45 and the backend navigate event in perform/[action]/+page.svelte:44 | dynamic_url |
| OS-specific Discord path discovery lives in build-constrained files (paths_windows.go, paths_darwin.go, paths_linux.go, backend_linux.go) initialized via package init() hooks | framework_callback |
| End-to-end execution of the Wails desktop webview and real Discord patching requires a graphical desktop host (WebView2/WKWebView/WebKitGTK) and a local Discord install | needs_live_service |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | BetterDiscord Installer has no login or authentication | It is a local desktop installer utility with no user accounts or sign-in screens. | no_login |
| betterdiscord-installer | No browser or Wails webview UI tests exist for the installer wizard | Vitest runs only unit tests on isolated Svelte components and keyboard helpers in jsdom; no Playwright or WebDriver tests drive the wizard screens or native shell. | no_ui_tests |
| betterdiscord-installer | No port is declared for vite dev or vite preview | Neither frontend/package.json nor frontend/vite.config.ts sets a port (Vite defaults apply), and wails.json:8 sets frontend:dev:serverUrl to auto. | port_not_declared |
| betterdiscord-installer | check (svelte-kit sync && svelte-check), check:watch, and lint (eslint .) in frontend/package.json:14-16 (also run in ci.yml:36,40 and Taskfile.yml:36-37) | Static typechecking and linting commands are outside the five command kinds. | other_kind |
| installer | vet (go vet ./..., Taskfile.yml:48), check (Taskfile.yml:50), validate (goreleaser check, Taskfile.yml:61 and ci.yml:63), clean (Taskfile.yml:87), default (task --list-all, Taskfile.yml:8), and tag-triggered release publishing (release.yml:115) | Static checks, cleanup, task listing, and release publishing are outside the five command kinds. | other_kind |
| installer | Runtime verification of wails dev and the native desktop webview window | Launching the Wails desktop app requires a graphical display and OS WebView runtime (WebView2, WKWebView, or GTK3 + WebKitGTK 4.1) and was not executed. | not_established |
