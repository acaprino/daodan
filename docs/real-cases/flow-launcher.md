# Flow Launcher (`flow-launcher`)

Written by `python tests/references/case_pages.py` from the references in `examples/flow-launcher/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/Flow-Launcher/Flow.Launcher |
| commit | 282500d336abd0b349175ecc52d09f38110bc0f0 |
| licence | MIT (repository) AND Microsoft-supplied font terms (SegoeFluentIcons.ttf) |
| why | Windows .NET 9 WPF launcher with 17 solution projects, 12 bundled plugins, hotkeys and query dispatch, local JSON settings, Windows Search and optional Everything integration, JSON-RPC extension support, NUnit, and a separate Windows packaging stage. The Segoe font's embedded OpenType metadata specifies Microsoft usage terms. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 23 |
| flows | 9 |
| flow steps | 36 |
| modules | 17 |
| entry points | 17 |
| routes joined to callers | 2 |
| external calls | 9 |
| stores | 2 |
| declared commands | 28 |
| proposed commands | 1 |
| environment variables | 2 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Flow Launcher | applicazione |  |  | Single-instance Windows launcher hosting its WPF UI and plugins. | `[{"at": "Flow.Launcher/App.xaml.cs:154", "has": "InitializeAsFirstInstance()"}]` | Flow.Launcher |  |  |  |  |  |
| Launcher window | schermata |  | Flow Launcher | WPF search, results, history and preview window. | `[{"at": "Flow.Launcher/App.xaml.cs:225", "has": "new MainWindow()"}, {"at": "Flow.Launcher/MainWindow.xaml.cs:1530", "has": "_viewModel.Query"}]` | Flow.Launcher/MainWindow.xaml, Flow.Launcher/MainWindow.xaml.cs |  |  |  |  |  |
| Query and result dispatch | funzionalità |  | Flow Launcher | Builds queries, dispatches valid plugins and opens selected results. | `[{"at": "Flow.Launcher/ViewModel/MainViewModel.cs:1602", "has": "ValidPluginsForQuery"}, {"at": "Flow.Launcher/ViewModel/MainViewModel.cs:600", "has": "result.ExecuteAsync"}]` | Flow.Launcher/ViewModel/MainViewModel.cs, Flow.Launcher.Core/Plugin/QueryBuilder.cs |  |  |  |  |  |
| Plugin discovery and execution | funzionalità |  | Flow Launcher | Discovers installed plugins, initializes their SDK interfaces and bridges external RPC plugins. | `[{"at": "Flow.Launcher.Core/Plugin/PluginManager.cs:203", "has": "PluginConfig.Parse"}, {"at": "Flow.Launcher.Core/Plugin/JsonRPCPluginV2.cs:101", "has": "new JsonRpc"}]` | Flow.Launcher.Core/Plugin, Flow.Launcher.Plugin |  |  |  |  |  |
| Explorer search plugin | funzionalità |  | Flow Launcher | File and folder search plugin with Windows Index or Everything backend. | `[{"at": "Plugins/Flow.Launcher.Plugin.Explorer/Main.cs:71", "has": "searchManager.SearchAsync"}, {"at": "Plugins/Flow.Launcher.Plugin.Explorer/Search/WindowsIndex/WindowsIndexSearchManager.cs:52", "has": "WindowsIndexSearchAsync"}, {"at": "Plugins/Flow.Launcher.Plugin.Explorer/Search/Everything/EverythingAPI.cs:109", "has": "Everything_QueryW"}]` | Plugins/Flow.Launcher.Plugin.Explorer |  |  |  |  |  |
| Program and web plugins | funzionalità |  | Flow Launcher | Plugins surface indexed programs and provide browser search actions. | `[{"at": "Plugins/Flow.Launcher.Plugin.Program/Main.cs:206", "has": "InitAsync"}, {"at": "Plugins/Flow.Launcher.Plugin.WebSearch/Main.cs:74", "has": "_context.API.OpenWebUrl"}]` | Plugins/Flow.Launcher.Plugin.Program, Plugins/Flow.Launcher.Plugin.WebSearch |  |  |  |  |  |
| Settings and history storage | funzionalità |  | Flow Launcher | Loads and writes settings through JSON storage, with roaming or portable paths. | `[{"at": "Flow.Launcher/App.xaml.cs:135", "has": "storage.Load()"}, {"at": "Flow.Launcher.Infrastructure/Storage/JsonStorage.cs:221", "has": "AtomicWriteSetting()"}, {"at": "Flow.Launcher.Infrastructure/UserSettings/DataLocation.cs:14", "has": "PortableDataLocationInUse()"}]` | Flow.Launcher.Infrastructure/Storage/JsonStorage.cs, Flow.Launcher.Infrastructure/UserSettings/DataLocation.cs, Flow.Launcher/Storage |  |  |  |  |  |
| Global hotkeys | funzionalità |  | Flow Launcher | Maps configured global key combinations to launcher actions. | `[{"at": "Flow.Launcher/App.xaml.cs:237", "has": "HotKeyMapper.Initialize()"}, {"at": "Flow.Launcher/Helper/HotKeyMapper.cs:36", "has": "ToggleFlowLauncher()"}]` | Flow.Launcher/Helper/HotKeyMapper.cs, Flow.Launcher.Infrastructure/Hotkey |  |  |  |  |  |
| Plugin catalog and installer | funzionalità |  | Flow Launcher | Fetches the plugin manifest and installs selected plugin archives. | `[{"at": "Flow.Launcher.Core/ExternalPlugins/PluginsManifest.cs:37", "has": "mainPluginStore.FetchAsync"}, {"at": "Flow.Launcher.Core/Plugin/PluginManager.cs:943", "has": "ExtractToDirectory"}]` | Flow.Launcher.Core/ExternalPlugins/PluginsManifest.cs, Flow.Launcher.Core/ExternalPlugins/CommunityPluginSource.cs, Flow.Launcher.Core/Plugin/PluginInstaller.cs |  |  |  |  |  |
| Application updater | funzionalità |  | Flow Launcher | Checks GitHub releases and applies available app updates via Squirrel. | `[{"at": "Flow.Launcher.Core/Updater.cs:50", "has": "CheckForUpdate()"}, {"at": "Flow.Launcher.Core/Updater.cs:71", "has": "ApplyReleases"}]` | Flow.Launcher.Core/Updater.cs |  |  |  |  |  |
| Build and test automation | altro |  | Flow Launcher | Restores packages, builds, tests, and prepares Windows release artifacts. | `[{"at": ".github/workflows/dotnet.yml:46", "has": "dotnet build"}, {"at": ".github/workflows/dotnet.yml:52", "has": "dotnet test"}, {"at": "Scripts/post_build.ps1:131", "has": "Pack-Squirrel-Installer"}]` | Flow.Launcher.sln, .github/workflows/dotnet.yml, .github/workflows/default_plugins.yml, Scripts, Flow.Launcher.Test |  |  |  |  |  |
| Windows user | attore | external |  | Opens the launcher, searches and chooses a result. | `[{"at": "Flow.Launcher/Helper/HotKeyMapper.cs:36", "has": "ToggleFlowLauncher()"}, {"at": "Flow.Launcher/ViewModel/MainViewModel.cs:554", "has": "OpenResultAsync"}]` |  | Flow.Launcher/Helper/HotKeyMapper.cs:36, Flow.Launcher/ViewModel/MainViewModel.cs:554 |  |  |  |  |
| Windows hotkey API | servizio o API | external |  | Local Windows keyboard events and hotkey hooks. | `[{"at": "Flow.Launcher.Infrastructure/Hotkey/GlobalHotkey.cs:34", "has": "SetWindowsHookEx"}]` |  | Flow.Launcher.Infrastructure/Hotkey/GlobalHotkey.cs:34 | provider | global desktop keyboard events | Windows API |  |
| Windows Search | servizio o API | external |  | Local Windows Search indexing service used by Explorer. | `[{"at": "Plugins/Flow.Launcher.Plugin.Explorer/Search/WindowsIndex/WindowsIndexSearchManager.cs:52", "has": "WindowsIndexSearchAsync"}, {"at": "Flow.Launcher.Test/Plugins/ExplorerTest.cs:19", "has": "Windows Search service needs to be running"}]` |  | Plugins/Flow.Launcher.Plugin.Explorer/Search/WindowsIndex/WindowsIndexSearchManager.cs:52, Flow.Launcher.Test/Plugins/ExplorerTest.cs:19 | provider | file indexing and search | local Windows Search API |  |
| Everything desktop index | servizio o API | external |  | Optional local Everything integration. | `[{"at": "Plugins/Flow.Launcher.Plugin.Explorer/Search/Everything/EverythingAPI.cs:109", "has": "Everything_QueryW"}]` |  | Plugins/Flow.Launcher.Plugin.Explorer/Search/Everything/EverythingAPI.cs:109 | provider | fast file and folder lookup | local Everything SDK and IPC |  |
| User data directory | filesystem | external |  | App settings, history, logs, caches and themes stored under roaming AppData or portable UserData. | `[{"at": "Flow.Launcher.Infrastructure/UserSettings/DataLocation.cs:11", "has": "Environment.SpecialFolder.ApplicationData"}, {"at": "Flow.Launcher.Infrastructure/UserSettings/DataLocation.cs:14", "has": "PortableDataLocationInUse()"}]` |  | Flow.Launcher.Infrastructure/UserSettings/DataLocation.cs:11, Flow.Launcher.Infrastructure/UserSettings/DataLocation.cs:14 |  |  |  |  |
| Installed plugin folders | filesystem | external |  | Built-in and user-installed plugin directories are scanned for plugin metadata. | `[{"at": "Flow.Launcher.Core/Plugin/PluginConfig.cs:26", "has": "Directory.EnumerateDirectories"}, {"at": "Flow.Launcher.Infrastructure/UserSettings/DataLocation.cs:34", "has": "PluginsDirectory"}]` |  | Flow.Launcher.Core/Plugin/PluginConfig.cs:26, Flow.Launcher.Infrastructure/UserSettings/DataLocation.cs:34 |  |  |  |  |
| External JSON-RPC plugin process | servizio o API | external |  | Installed out-of-process extensions may handle queries through local JSON-RPC. | `[{"at": "Flow.Launcher.Core/Plugin/JsonRPCPluginV2.cs:49", "has": "(\"query\","}, {"at": "Flow.Launcher.Core/Plugin/JsonRPCPluginV2.cs:110", "has": "StartListening()"}]` |  | Flow.Launcher.Core/Plugin/JsonRPCPluginV2.cs:49, Flow.Launcher.Core/Plugin/JsonRPCPluginV2.cs:110 | piattaforma di integrazione | out-of-process plugin execution | stream JSON-RPC over local transport |  |
| Default or configured web browser | servizio o API | external |  | The user-configured browser receives result URLs. | `[{"at": "Plugins/Flow.Launcher.Plugin.WebSearch/Main.cs:74", "has": "_context.API.OpenWebUrl"}, {"at": "Flow.Launcher/PublicAPIInstance.cs:499", "has": "OpenUri(new Uri(url)"}]` |  | Plugins/Flow.Launcher.Plugin.WebSearch/Main.cs:74, Flow.Launcher/PublicAPIInstance.cs:499 | provider | display web search results | open a URL via the desktop |  |
| GitHub release and catalog hosting | servizio o API | external |  | Hosts the plugin catalog and application update metadata. | `[{"at": "Flow.Launcher.Core/Updater.cs:134", "has": "https://api.github.com/repos"}, {"at": "Flow.Launcher.Core/ExternalPlugins/PluginsManifest.cs:15", "has": "raw.githubusercontent.com"}]` |  | Flow.Launcher.Core/Updater.cs:134, Flow.Launcher.Core/ExternalPlugins/PluginsManifest.cs:15 | provider | release and plugin catalogue hosting | HTTPS | github |
| jsDelivr catalog mirrors | servizio o API | external |  | Fallback mirrors for the community plugin catalog. | `[{"at": "Flow.Launcher.Core/ExternalPlugins/PluginsManifest.cs:16", "has": "fastly.jsdelivr.net"}, {"at": "Flow.Launcher.Core/ExternalPlugins/PluginsManifest.cs:18", "has": "cdn.jsdelivr.net"}]` |  | Flow.Launcher.Core/ExternalPlugins/PluginsManifest.cs:16, Flow.Launcher.Core/ExternalPlugins/PluginsManifest.cs:18 | provider | alternate plugin manifest delivery | HTTPS |  |
| Plugin download hosts | servizio o API | external |  | Remote hosting selected by individual plugin manifest download URLs. | `[{"at": "Flow.Launcher.Core/Plugin/PluginInstaller.cs:62", "has": "newPlugin.UrlDownload"}]` |  | Flow.Launcher.Core/Plugin/PluginInstaller.cs:62 | provider | community plugin artifacts | HTTPS or URL supplied by catalog metadata |  |
| Github Actions | servizio o API | external |  | Runs the Windows CI jobs and uploads build artifacts. | `[{"at": ".github/workflows/dotnet.yml:17", "has": "runs-on: windows-latest"}]` |  | .github/workflows/dotnet.yml:17 | provider | build and test runner | GitHub Actions workflow | github.actions |

## 4. Flows

### Open the launcher with a global hotkey

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Windows user, Launcher window, Windows hotkey API, Global hotkeys |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Windows user | Presses the configured toggle hotkey. |

**Effects**

| node | what |
| --- | --- |
| Launcher window | The launcher opens or hides. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows user | Windows hotkey API | global key combination | attiva | Flow.Launcher.Infrastructure/Hotkey/GlobalHotkey.cs:34 | SetWindowsHookEx |
| 2 | Windows hotkey API | Global hotkeys | toggle hotkey callback | attiva | Flow.Launcher/Helper/HotKeyMapper.cs:55 | RegisterHotkey |
| 3 | Global hotkeys | Launcher window | show or hide | chiama | Flow.Launcher/Helper/HotKeyMapper.cs:36 | ToggleFlowLauncher() |

### Dispatch a query and present results

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Windows user, Launcher window, Query and result dispatch, Plugin discovery and execution |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Windows user | Types into the launcher. |

**Effects**

| node | what |
| --- | --- |
| Launcher window | Plugin results appear in the WPF list. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows user | Launcher window | search input | attiva | Flow.Launcher/MainWindow.xaml.cs:1530 | _viewModel.Query |
| 2 | Launcher window | Query and result dispatch | query text and shortcuts | chiama | Flow.Launcher/ViewModel/MainViewModel.cs:1543 | ConstructQueryAsync(QueryText |
| 3 | Query and result dispatch | Plugin discovery and execution | select and invoke active plugins | chiama | Flow.Launcher/ViewModel/MainViewModel.cs:1742 | QueryForPluginAsync |
| 4 | Plugin discovery and execution | Query and result dispatch | plugin results | trasferisce | Flow.Launcher.Core/Plugin/PluginManager.cs:448 | pair.Plugin.QueryAsync |
| 5 | Query and result dispatch | Launcher window | updated results list | trasferisce | Flow.Launcher/ViewModel/MainViewModel.cs:2536 | Results.AddResults |

### Search files with a Windows index

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Windows user, Launcher window, Explorer search plugin, Windows Search, Everything desktop index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Windows user | Enters an Explorer query. |

**Effects**

| node | what |
| --- | --- |
| Launcher window | The chosen search backend contributes file and folder results. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows user | Launcher window | search input | attiva | Flow.Launcher/MainWindow.xaml.cs:1530 | _viewModel.Query |
| 2 | Launcher window | Explorer search plugin | Explorer search | chiama | Plugins/Flow.Launcher.Plugin.Explorer/Main.cs:71 | searchManager.SearchAsync |
| 3 | Explorer search plugin | Windows Search | Windows Search path | chiama | Plugins/Flow.Launcher.Plugin.Explorer/Search/WindowsIndex/WindowsIndexSearchManager.cs:52 | WindowsIndexSearchAsync |
| 4 | Explorer search plugin | Everything desktop index | alternative Everything IPC path | chiama | Plugins/Flow.Launcher.Plugin.Explorer/Search/Everything/EverythingAPI.cs:109 | Everything_QueryW |
| 5 | Explorer search plugin | Launcher window | search results | trasferisce | Plugins/Flow.Launcher.Plugin.Explorer/Main.cs:71 | return await searchManager.SearchAsync |

### Execute a selected web search result

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Windows user, Default or configured web browser, Launcher window, Program and web plugins |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Windows user | Chooses a WebSearch result. |

**Effects**

| node | what |
| --- | --- |
| Default or configured web browser | The browser opens the selected search URL. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows user | Launcher window | selected result | attiva | Flow.Launcher/ViewModel/MainViewModel.cs:564 | SelectedItem?.Result |
| 2 | Launcher window | Program and web plugins | run result action | chiama | Flow.Launcher/ViewModel/MainViewModel.cs:600 | result.ExecuteAsync |
| 3 | Program and web plugins | Default or configured web browser | web URL with escaped query | chiama | Plugins/Flow.Launcher.Plugin.WebSearch/Main.cs:74 | Uri.EscapeDataString(keyword) |

### Run an out-of-process plugin query

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Query and result dispatch, Launcher window, Plugin discovery and execution, External JSON-RPC plugin process |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Query and result dispatch | Dispatches a query to a compatible external plugin. |

**Effects**

| node | what |
| --- | --- |
| Launcher window | The host adds parsed query results to the result list. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Query and result dispatch | Plugin discovery and execution | dispatch query | chiama | Flow.Launcher.Core/Plugin/PluginManager.cs:448 | pair.Plugin.QueryAsync |
| 2 | Plugin discovery and execution | External JSON-RPC plugin process | local query RPC request | chiama | Flow.Launcher.Core/Plugin/JsonRPCPluginV2.cs:49 | ("query", |
| 3 | External JSON-RPC plugin process | Plugin discovery and execution | JSON-RPC response | trasferisce | Flow.Launcher.Core/Plugin/JsonRPCPluginV2.cs:53 | ParseResults(res) |
| 4 | Plugin discovery and execution | Launcher window | renderable results | trasferisce | Flow.Launcher/ViewModel/MainViewModel.cs:2536 | Results.AddResults |

### Load and save launcher settings

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Flow Launcher, User data directory, Settings and history storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Flow Launcher | Loads settings on startup. |

**Effects**

| node | what |
| --- | --- |
| User data directory | JSON settings are read and written in the selected portable or roaming location. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User data directory | Settings and history storage | settings JSON content | legge | Flow.Launcher.Infrastructure/Storage/JsonStorage.cs:148 | File.ReadAllText(FilePath) |
| 2 | Settings and history storage | Flow Launcher | loaded settings model | trasferisce | Flow.Launcher/App.xaml.cs:135 | _settings = storage.Load() |
| 3 | Flow Launcher | Settings and history storage | save application settings | chiama | Flow.Launcher/App.xaml.cs:249 | SaveAppAllSettings() |
| 4 | Settings and history storage | User data directory | write temporary JSON and replace the saved file | scrive | Flow.Launcher.Infrastructure/Storage/JsonStorage.cs:221 | AtomicWriteSetting() |

### Install a community plugin from the catalog

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Windows user, Installed plugin folders, Plugin catalog and installer, GitHub release and catalog hosting, jsDelivr catalog mirrors, Plugin download hosts, Plugin discovery and execution |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Windows user | Selects a community plugin to install. |

**Effects**

| node | what |
| --- | --- |
| Installed plugin folders | Plugin files are staged for runtime discovery. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows user | Plugin catalog and installer | selected plugin installation | attiva | Flow.Launcher.Core/Plugin/PluginInstaller.cs:33 | InstallPluginAndCheckRestartAsync |
| 2 | Plugin catalog and installer | GitHub release and catalog hosting | primary plugin manifest | chiama | Flow.Launcher.Core/ExternalPlugins/PluginsManifest.cs:15 | raw.githubusercontent.com |
| 3 | Plugin catalog and installer | jsDelivr catalog mirrors | fallback manifest | chiama | Flow.Launcher.Core/ExternalPlugins/PluginsManifest.cs:16 | fastly.jsdelivr.net |
| 4 | Plugin catalog and installer | Plugin download hosts | download URL from manifest | chiama | Flow.Launcher.Core/Plugin/PluginInstaller.cs:62 | newPlugin.UrlDownload |
| 5 | Plugin catalog and installer | Installed plugin folders | extract and stage downloaded plugin files | scrive | Flow.Launcher.Core/Plugin/PluginManager.cs:943 | ExtractToDirectory |
| 6 | Installed plugin folders | Plugin discovery and execution | enumerate plugin directories | legge | Flow.Launcher.Core/Plugin/PluginConfig.cs:26 | Directory.EnumerateDirectories |

### Check and apply new launcher releases

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Flow Launcher, Application updater, GitHub release and catalog hosting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Flow Launcher | Runs the configured update path after startup. |

**Effects**

| node | what |
| --- | --- |
| Application updater | The updater checks published releases and applies an available update. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Flow Launcher | Application updater | automatic update hook | chiama | Flow.Launcher/App.xaml.cs:247 | AutoUpdates() |
| 2 | Application updater | GitHub release and catalog hosting | retrieve releases | chiama | Flow.Launcher.Core/Updater.cs:136 | Http.GetStreamAsync(api) |
| 3 | Application updater | Flow Launcher | apply selected release | scrive | Flow.Launcher.Core/Updater.cs:71 | ApplyReleases |

### Build and test the Windows solution

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Build and test automation, Windows Search, Flow Launcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Runs on push, pull request or dispatch. |

**Effects**

| node | what |
| --- | --- |
| Build and test automation | Windows CI runs NUnit and packages release outputs. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build and test automation | build workflow | attiva | .github/workflows/dotnet.yml:17 | runs-on: windows-latest |
| 2 | Build and test automation | Windows Search | start Windows Search for Explorer tests | chiama | .github/workflows/dotnet.yml:50 | net start WSearch |
| 3 | Build and test automation | Flow Launcher | compile the solution | chiama | .github/workflows/dotnet.yml:46 | dotnet build --no-restore |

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
| dotnet-project | Flow.Launcher.Core | Flow.Launcher.Core/Flow.Launcher.Core.csproj |
| dotnet-project | Flow.Launcher.Infrastructure | Flow.Launcher.Infrastructure/Flow.Launcher.Infrastructure.csproj |
| dotnet-project | Flow.Launcher.Plugin | Flow.Launcher.Plugin/Flow.Launcher.Plugin.csproj |
| dotnet-project | Flow.Launcher.Test | Flow.Launcher.Test/Flow.Launcher.Test.csproj |
| dotnet-project | Flow.Launcher | Flow.Launcher/Flow.Launcher.csproj |
| dotnet-project | Plugins/Flow.Launcher.Plugin.BrowserBookmark | Plugins/Flow.Launcher.Plugin.BrowserBookmark/Flow.Launcher.Plugin.BrowserBookmark.csproj |
| dotnet-project | Plugins/Flow.Launcher.Plugin.Calculator | Plugins/Flow.Launcher.Plugin.Calculator/Flow.Launcher.Plugin.Calculator.csproj |
| dotnet-project | Plugins/Flow.Launcher.Plugin.Explorer | Plugins/Flow.Launcher.Plugin.Explorer/Flow.Launcher.Plugin.Explorer.csproj |
| dotnet-project | Plugins/Flow.Launcher.Plugin.PluginIndicator | Plugins/Flow.Launcher.Plugin.PluginIndicator/Flow.Launcher.Plugin.PluginIndicator.csproj |
| dotnet-project | Plugins/Flow.Launcher.Plugin.PluginsManager | Plugins/Flow.Launcher.Plugin.PluginsManager/Flow.Launcher.Plugin.PluginsManager.csproj |
| dotnet-project | Plugins/Flow.Launcher.Plugin.ProcessKiller | Plugins/Flow.Launcher.Plugin.ProcessKiller/Flow.Launcher.Plugin.ProcessKiller.csproj |
| dotnet-project | Plugins/Flow.Launcher.Plugin.Program | Plugins/Flow.Launcher.Plugin.Program/Flow.Launcher.Plugin.Program.csproj |
| dotnet-project | Plugins/Flow.Launcher.Plugin.Shell | Plugins/Flow.Launcher.Plugin.Shell/Flow.Launcher.Plugin.Shell.csproj |
| dotnet-project | Plugins/Flow.Launcher.Plugin.Sys | Plugins/Flow.Launcher.Plugin.Sys/Flow.Launcher.Plugin.Sys.csproj |
| dotnet-project | Plugins/Flow.Launcher.Plugin.Url | Plugins/Flow.Launcher.Plugin.Url/Flow.Launcher.Plugin.Url.csproj |
| dotnet-project | Plugins/Flow.Launcher.Plugin.WebSearch | Plugins/Flow.Launcher.Plugin.WebSearch/Flow.Launcher.Plugin.WebSearch.csproj |
| dotnet-project | Plugins/Flow.Launcher.Plugin.WindowsSettings | Plugins/Flow.Launcher.Plugin.WindowsSettings/Flow.Launcher.Plugin.WindowsSettings.csproj |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | technologies | runnable | description | plugin |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Flow.Launcher.Core | library | Flow.Launcher.Core | dotnet | Flow.Launcher.Core/Flow.Launcher.Core.csproj | Flow.Launcher.Core/packages.lock.json | csharp, xml | dotnet, nuget, Droplex, Flow.Launcher.Localization, FSharp.Core, Meziantou.Framework.Win32.Jobs, Microsoft.IO.RecyclableMemoryStream, SemanticVersioning, squirrel.windows, StreamJsonRpc | no | Core library of the launcher: plugin loading and JSON-RPC plugin hosts, external plugin environments, updater, themes and localisation resources. |  |
| Flow.Launcher.Infrastructure | library | Flow.Launcher.Infrastructure | dotnet | Flow.Launcher.Infrastructure/Flow.Launcher.Infrastructure.csproj | Flow.Launcher.Infrastructure/packages.lock.json | csharp, xml | dotnet, nuget, Ben.Demystifier, BitFaster.Caching, CommunityToolkit.Mvvm, Flow.Launcher.Localization, Fody, ini-parser, InputSimulator, MemoryPack, Microsoft.VisualStudio.Threading, Microsoft.Windows.CsWin32, NHotkey.Wpf, NLog, NLog.OutputDebugString, PropertyChanged.Fody, SharpVectors.Wpf, System.Drawing.Common, ToolGood.Words.Pinyin | no | Infrastructure library: settings storage, logging, hotkeys, image loading, fuzzy string matching and Win32 helpers. |  |
| Flow.Launcher.Plugin | library | Flow.Launcher.Plugin | dotnet | Flow.Launcher.Plugin/Flow.Launcher.Plugin.csproj | Flow.Launcher.Plugin/packages.lock.json | csharp, xml | dotnet, nuget, wpf, Fody, Microsoft.SourceLink.GitHub, JetBrains.Annotations, Microsoft.Windows.CsWin32, PropertyChanged.Fody | no | The plugin SDK: the library a Flow Launcher plugin references to implement its interfaces. |  |
| Flow.Launcher.Test | library | Flow.Launcher.Test | dotnet | Flow.Launcher.Test/Flow.Launcher.Test.csproj |  | csharp, xml | dotnet, nuget, Moq, nunit, NUnit3TestAdapter, Microsoft.NET.Test.Sdk | no | NUnit test project for the launcher, its core libraries and several bundled plugins. |  |
| Flow.Launcher | windows | Flow.Launcher | dotnet | Flow.Launcher/Flow.Launcher.csproj | Flow.Launcher/packages.lock.json | csharp, xml | dotnet, nuget, wpf, ChefKeys, CommunityToolkit.Mvvm, Flow.Launcher.Localization, Fody, AvalonEdit, iNKORE.UI.WPF.Modern, MdXaml, MdXaml.AnimatedGif, MdXaml.Html, MdXaml.Plugins, MdXaml.Svg, Microsoft.Extensions.DependencyInjection, Microsoft.Extensions.Hosting, Microsoft.Toolkit.Uwp.Notifications, PropertyChanged.Fody, SemanticVersioning, TaskScheduler, VirtualizingWrapPanel | yes | The Flow Launcher WPF application: the search window, settings and query dispatch to plugins. |  |
| Flow.Launcher.Plugin.BrowserBookmark | plugin | Plugins/Flow.Launcher.Plugin.BrowserBookmark | dotnet | Plugins/Flow.Launcher.Plugin.BrowserBookmark/Flow.Launcher.Plugin.BrowserBookmark.csproj |  | csharp, xml | dotnet, nuget, wpf, CommunityToolkit.Mvvm, Flow.Launcher.Localization, Microsoft.Data.Sqlite, Svg.Skia, SkiaSharp | no | Bundled plugin that searches browser bookmarks. | `{"name": "Browser Bookmarks", "metadata": "Plugins/Flow.Launcher.Plugin.BrowserBookmark/plugin.json", "language": "csharp", "action_keywords": ["b"]}` |
| Flow.Launcher.Plugin.Calculator | plugin | Plugins/Flow.Launcher.Plugin.Calculator | dotnet | Plugins/Flow.Launcher.Plugin.Calculator/Flow.Launcher.Plugin.Calculator.csproj |  | csharp, xml | dotnet, nuget, wpf, Flow.Launcher.Localization, Mages | no | Bundled plugin that evaluates mathematical expressions. | `{"name": "Calculator", "metadata": "Plugins/Flow.Launcher.Plugin.Calculator/plugin.json", "language": "csharp", "action_keywords": ["*"]}` |
| Flow.Launcher.Plugin.Explorer | plugin | Plugins/Flow.Launcher.Plugin.Explorer | dotnet | Plugins/Flow.Launcher.Plugin.Explorer/Flow.Launcher.Plugin.Explorer.csproj |  | csharp, xml | dotnet, nuget, wpf, CommunityToolkit.Mvvm, Droplex, Flow.Launcher.Localization, System.Data.OleDb, System.Linq.Async, tlbimp-Microsoft.Search.Interop | no | Bundled plugin that searches files and folders through Windows Search or Everything. | `{"name": "Explorer", "metadata": "Plugins/Flow.Launcher.Plugin.Explorer/plugin.json", "language": "csharp", "action_keywords": ["*", "doc:", "*", "*", "*"]}` |
| Flow.Launcher.Plugin.PluginIndicator | plugin | Plugins/Flow.Launcher.Plugin.PluginIndicator | dotnet | Plugins/Flow.Launcher.Plugin.PluginIndicator/Flow.Launcher.Plugin.PluginIndicator.csproj |  | csharp, xml | dotnet, nuget, Flow.Launcher.Localization | no | Bundled plugin that suggests the action keywords of the installed plugins. | `{"name": "Plugin Indicator", "metadata": "Plugins/Flow.Launcher.Plugin.PluginIndicator/plugin.json", "language": "csharp", "action_keywords": ["?"]}` |
| Flow.Launcher.Plugin.PluginsManager | plugin | Plugins/Flow.Launcher.Plugin.PluginsManager | dotnet | Plugins/Flow.Launcher.Plugin.PluginsManager/Flow.Launcher.Plugin.PluginsManager.csproj |  | csharp, xml | dotnet, nuget, wpf, SemanticVersioning, SharpZipLib | no | Bundled plugin that installs, updates and uninstalls Flow Launcher plugins. | `{"name": "Plugins Manager", "metadata": "Plugins/Flow.Launcher.Plugin.PluginsManager/plugin.json", "language": "csharp", "action_keywords": ["pm"]}` |
| Flow.Launcher.Plugin.ProcessKiller | plugin | Plugins/Flow.Launcher.Plugin.ProcessKiller | dotnet | Plugins/Flow.Launcher.Plugin.ProcessKiller/Flow.Launcher.Plugin.ProcessKiller.csproj |  | csharp, xml | dotnet, nuget, wpf, Flow.Launcher.Localization, Microsoft.Windows.CsWin32 | no | Bundled plugin that kills running processes. | `{"name": "Process Killer", "metadata": "Plugins/Flow.Launcher.Plugin.ProcessKiller/plugin.json", "language": "csharp", "action_keywords": ["kill"]}` |
| Flow.Launcher.Plugin.Program | plugin | Plugins/Flow.Launcher.Plugin.Program | dotnet | Plugins/Flow.Launcher.Plugin.Program/Flow.Launcher.Plugin.Program.csproj |  | csharp, xml | dotnet, nuget, ini-parser, MemoryPack, Microsoft.Extensions.Caching.Memory, Microsoft.Windows.CsWin32, NLog | no | Bundled plugin that indexes and launches installed programs. | `{"name": "Program", "metadata": "Plugins/Flow.Launcher.Plugin.Program/plugin.json", "language": "csharp", "action_keywords": ["*"]}` |
| Flow.Launcher.Plugin.Shell | plugin | Plugins/Flow.Launcher.Plugin.Shell | dotnet | Plugins/Flow.Launcher.Plugin.Shell/Flow.Launcher.Plugin.Shell.csproj |  | csharp, xml | dotnet, nuget, Flow.Launcher.Localization, InputSimulator | no | Bundled plugin that runs shell commands. | `{"name": "Shell", "metadata": "Plugins/Flow.Launcher.Plugin.Shell/plugin.json", "language": "csharp", "action_keywords": [">"]}` |
| Flow.Launcher.Plugin.Sys | plugin | Plugins/Flow.Launcher.Plugin.Sys | dotnet | Plugins/Flow.Launcher.Plugin.Sys/Flow.Launcher.Plugin.Sys.csproj |  | csharp, xml | dotnet, nuget, Flow.Launcher.Localization, Microsoft.Windows.CsWin32 | no | Bundled plugin with system commands such as shutdown, lock and settings. | `{"name": "System Commands", "metadata": "Plugins/Flow.Launcher.Plugin.Sys/plugin.json", "language": "csharp", "action_keywords": ["*"]}` |
| Flow.Launcher.Plugin.Url | plugin | Plugins/Flow.Launcher.Plugin.Url | dotnet | Plugins/Flow.Launcher.Plugin.Url/Flow.Launcher.Plugin.Url.csproj |  | csharp, xml | dotnet, nuget, wpf, Flow.Launcher.Localization | no | Bundled plugin that opens a typed URL in the browser. | `{"name": "URL", "metadata": "Plugins/Flow.Launcher.Plugin.Url/plugin.json", "language": "csharp", "action_keywords": ["*"]}` |
| Flow.Launcher.Plugin.WebSearch | plugin | Plugins/Flow.Launcher.Plugin.WebSearch | dotnet | Plugins/Flow.Launcher.Plugin.WebSearch/Flow.Launcher.Plugin.WebSearch.csproj |  | csharp, xml | dotnet, nuget, wpf, iNKORE.UI.WPF.Modern | no | Bundled plugin that searches the web through configurable search engines. | `{"name": "Web Searches", "metadata": "Plugins/Flow.Launcher.Plugin.WebSearch/plugin.json", "language": "csharp", "action_keywords": ["*", "sc", "wiki", "findicon", "facebook", "twitter", "maps", "translate", "duckduckgo", "github", "gist", "gmail", "drive", "wolframalpha", "stackoverflow", "lucky", "image", "youtube", "bing", "yahoo", "bd"]}` |
| Flow.Launcher.Plugin.WindowsSettings | plugin | Plugins/Flow.Launcher.Plugin.WindowsSettings | dotnet | Plugins/Flow.Launcher.Plugin.WindowsSettings/Flow.Launcher.Plugin.WindowsSettings.csproj |  | csharp, xml | dotnet, nuget | no | Bundled plugin that searches Windows settings and Control Panel entries. | `{"name": "Windows Settings", "metadata": "Plugins/Flow.Launcher.Plugin.WindowsSettings/plugin.json", "language": "csharp", "action_keywords": ["s"]}` |

## 7. Edges between modules

| kind | from | to | at |
| --- | --- | --- | --- |
| project-reference | Flow.Launcher.Core | Flow.Launcher.Infrastructure | Flow.Launcher.Core/Flow.Launcher.Core.csproj:80 |
| project-reference | Flow.Launcher.Core | Flow.Launcher.Plugin | Flow.Launcher.Core/Flow.Launcher.Core.csproj:81 |
| project-reference | Flow.Launcher.Infrastructure | Flow.Launcher.Plugin | Flow.Launcher.Infrastructure/Flow.Launcher.Infrastructure.csproj:49 |
| project-reference | Flow.Launcher.Test | Flow.Launcher | Flow.Launcher.Test/Flow.Launcher.Test.csproj:42 |
| project-reference | Flow.Launcher.Test | Flow.Launcher.Plugin.Calculator | Flow.Launcher.Test/Flow.Launcher.Test.csproj:43 |
| project-reference | Flow.Launcher.Test | Flow.Launcher.Plugin.Explorer | Flow.Launcher.Test/Flow.Launcher.Test.csproj:44 |
| project-reference | Flow.Launcher.Test | Flow.Launcher.Plugin.PluginsManager | Flow.Launcher.Test/Flow.Launcher.Test.csproj:45 |
| project-reference | Flow.Launcher.Test | Flow.Launcher.Plugin.Program | Flow.Launcher.Test/Flow.Launcher.Test.csproj:46 |
| project-reference | Flow.Launcher.Test | Flow.Launcher.Plugin.Shell | Flow.Launcher.Test/Flow.Launcher.Test.csproj:47 |
| project-reference | Flow.Launcher.Test | Flow.Launcher.Plugin.Url | Flow.Launcher.Test/Flow.Launcher.Test.csproj:48 |
| project-reference | Flow.Launcher.Test | Flow.Launcher.Plugin.WebSearch | Flow.Launcher.Test/Flow.Launcher.Test.csproj:49 |
| project-reference | Flow.Launcher.Test | Flow.Launcher.Core | Flow.Launcher.Test/Flow.Launcher.Test.csproj:50 |
| project-reference | Flow.Launcher.Test | Flow.Launcher.Infrastructure | Flow.Launcher.Test/Flow.Launcher.Test.csproj:51 |
| project-reference | Flow.Launcher.Test | Flow.Launcher.Plugin | Flow.Launcher.Test/Flow.Launcher.Test.csproj:52 |
| project-reference | Flow.Launcher | Flow.Launcher.Core | Flow.Launcher/Flow.Launcher.csproj:159 |
| project-reference | Flow.Launcher | Flow.Launcher.Infrastructure | Flow.Launcher/Flow.Launcher.csproj:160 |
| project-reference | Flow.Launcher | Flow.Launcher.Plugin | Flow.Launcher/Flow.Launcher.csproj:161 |
| project-reference | Flow.Launcher.Plugin.BrowserBookmark | Flow.Launcher.Plugin | Plugins/Flow.Launcher.Plugin.BrowserBookmark/Flow.Launcher.Plugin.BrowserBookmark.csproj:96 |
| project-reference | Flow.Launcher.Plugin.Calculator | Flow.Launcher.Plugin | Plugins/Flow.Launcher.Plugin.Calculator/Flow.Launcher.Plugin.Calculator.csproj:45 |
| project-reference | Flow.Launcher.Plugin.Explorer | Flow.Launcher.Plugin | Plugins/Flow.Launcher.Plugin.Explorer/Flow.Launcher.Plugin.Explorer.csproj:57 |
| project-reference | Flow.Launcher.Plugin.PluginIndicator | Flow.Launcher.Plugin | Plugins/Flow.Launcher.Plugin.PluginIndicator/Flow.Launcher.Plugin.PluginIndicator.csproj:44 |
| project-reference | Flow.Launcher.Plugin.PluginsManager | Flow.Launcher.Plugin | Plugins/Flow.Launcher.Plugin.PluginsManager/Flow.Launcher.Plugin.PluginsManager.csproj:20 |
| project-reference | Flow.Launcher.Plugin.ProcessKiller | Flow.Launcher.Plugin | Plugins/Flow.Launcher.Plugin.ProcessKiller/Flow.Launcher.Plugin.ProcessKiller.csproj:63 |
| project-reference | Flow.Launcher.Plugin.Program | Flow.Launcher.Plugin | Plugins/Flow.Launcher.Plugin.Program/Flow.Launcher.Plugin.Program.csproj:60 |
| project-reference | Flow.Launcher.Plugin.Shell | Flow.Launcher.Plugin | Plugins/Flow.Launcher.Plugin.Shell/Flow.Launcher.Plugin.Shell.csproj:40 |
| project-reference | Flow.Launcher.Plugin.Sys | Flow.Launcher.Plugin | Plugins/Flow.Launcher.Plugin.Sys/Flow.Launcher.Plugin.Sys.csproj:40 |
| project-reference | Flow.Launcher.Plugin.Url | Flow.Launcher.Plugin | Plugins/Flow.Launcher.Plugin.Url/Flow.Launcher.Plugin.Url.csproj:45 |
| project-reference | Flow.Launcher.Plugin.WebSearch | Flow.Launcher.Plugin | Plugins/Flow.Launcher.Plugin.WebSearch/Flow.Launcher.Plugin.WebSearch.csproj:57 |
| project-reference | Flow.Launcher.Plugin.WindowsSettings | Flow.Launcher.Plugin | Plugins/Flow.Launcher.Plugin.WindowsSettings/Flow.Launcher.Plugin.WindowsSettings.csproj:68 |

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Windows hotkey API | servizio o API | Flow.Launcher.Infrastructure/Hotkey/GlobalHotkey.cs:34 |  |
| Windows Search | servizio o API | Plugins/Flow.Launcher.Plugin.Explorer/Search/WindowsIndex/WindowsIndexSearchManager.cs:52, Flow.Launcher.Test/Plugins/ExplorerTest.cs:19 |  |
| Everything desktop index | servizio o API | Plugins/Flow.Launcher.Plugin.Explorer/Search/Everything/EverythingAPI.cs:109 |  |
| External JSON-RPC plugin process | servizio o API | Flow.Launcher.Core/Plugin/JsonRPCPluginV2.cs:49, Flow.Launcher.Core/Plugin/JsonRPCPluginV2.cs:110 |  |
| Default or configured web browser | servizio o API | Plugins/Flow.Launcher.Plugin.WebSearch/Main.cs:74, Flow.Launcher/PublicAPIInstance.cs:499 |  |
| GitHub release and catalog hosting | servizio o API | Flow.Launcher.Core/Updater.cs:134, Flow.Launcher.Core/ExternalPlugins/PluginsManifest.cs:15 | github |
| jsDelivr catalog mirrors | servizio o API | Flow.Launcher.Core/ExternalPlugins/PluginsManifest.cs:16, Flow.Launcher.Core/ExternalPlugins/PluginsManifest.cs:18 |  |
| Plugin download hosts | servizio o API | Flow.Launcher.Core/Plugin/PluginInstaller.cs:62 |  |
| Github Actions | servizio o API | .github/workflows/dotnet.yml:17 | github.actions |

## 9. Entry points

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| Flow.Launcher | Custom single-instance WPF startup | Flow.Launcher/App.xaml.cs::Main | Flow.Launcher/App.xaml.cs:129 |

### screen

| module | what | at |
| --- | --- | --- |
| Flow.Launcher | Search and results window | Flow.Launcher/MainWindow.xaml |
| Flow.Launcher | Settings and plugin controls | Flow.Launcher/SettingWindow.xaml |

### plugin

| module | what | at |
| --- | --- | --- |
| Flow.Launcher.Plugin.BrowserBookmark | Browser Bookmarks | Plugins/Flow.Launcher.Plugin.BrowserBookmark/plugin.json |
| Flow.Launcher.Plugin.Calculator | Calculator | Plugins/Flow.Launcher.Plugin.Calculator/plugin.json |
| Flow.Launcher.Plugin.Explorer | Explorer | Plugins/Flow.Launcher.Plugin.Explorer/plugin.json |
| Flow.Launcher.Plugin.PluginIndicator | Plugin Indicator | Plugins/Flow.Launcher.Plugin.PluginIndicator/plugin.json |
| Flow.Launcher.Plugin.PluginsManager | Plugins Manager | Plugins/Flow.Launcher.Plugin.PluginsManager/plugin.json |
| Flow.Launcher.Plugin.ProcessKiller | Process Killer | Plugins/Flow.Launcher.Plugin.ProcessKiller/plugin.json |
| Flow.Launcher.Plugin.Program | Program | Plugins/Flow.Launcher.Plugin.Program/plugin.json |
| Flow.Launcher.Plugin.Shell | Shell | Plugins/Flow.Launcher.Plugin.Shell/plugin.json |
| Flow.Launcher.Plugin.Sys | System Commands | Plugins/Flow.Launcher.Plugin.Sys/plugin.json |
| Flow.Launcher.Plugin.Url | URL | Plugins/Flow.Launcher.Plugin.Url/plugin.json |
| Flow.Launcher.Plugin.WebSearch | Web Searches | Plugins/Flow.Launcher.Plugin.WebSearch/plugin.json |
| Flow.Launcher.Plugin.WindowsSettings | Windows Settings | Plugins/Flow.Launcher.Plugin.WindowsSettings/plugin.json |

### test

| module | what | at | runner |
| --- | --- | --- | --- |
| Flow.Launcher.Test | Explorer tests require WSearch | Flow.Launcher.Test/Plugins/ExplorerTest.cs:21 | NUnit |
| Flow.Launcher.Test | JSON-RPC plugin behavior | Flow.Launcher.Test/Plugins/JsonRPCPluginTest.cs:39 | NUnit |

## 10. Routes and their callers

| method | path | what | caller | handler |
| --- | --- | --- | --- | --- |
| RPC | query | Host adapter dispatches a selected plugin query | Flow.Launcher.Core/Plugin/PluginManager.cs:448 | Flow.Launcher.Core/Plugin/JsonRPCPluginV2.cs:49 |
| RPC | UpdateResults | Host callback registered for results pushed by an external plugin |  | Flow.Launcher.Core/Plugin/JsonRPCPluginV2.cs:103 |

## 11. Calls to external services

| kind | method | to | caller | at | operation | url |
| --- | --- | --- | --- | --- | --- | --- |
| Windows API |  | Windows hotkey API | Flow.Launcher.Infrastructure/Hotkey/GlobalHotkey.cs:34 | Flow.Launcher.Infrastructure/Hotkey/GlobalHotkey.cs:34 | SetWindowsHookEx |  |
| Windows Search API |  | Windows Search | Plugins/Flow.Launcher.Plugin.Explorer/Search/WindowsIndex/WindowsIndexSearchManager.cs:52 | Plugins/Flow.Launcher.Plugin.Explorer/Search/WindowsIndex/WindowsIndexSearchManager.cs:52 | query index files and folders |  |
| local IPC |  | Everything desktop index | Plugins/Flow.Launcher.Plugin.Explorer/Search/Everything/EverythingAPI.cs:109 | Plugins/Flow.Launcher.Plugin.Explorer/Search/Everything/EverythingAPI.cs:109 | Everything_QueryW |  |
| RPC |  | External JSON-RPC plugin process | Flow.Launcher.Core/Plugin/JsonRPCPluginV2.cs:49 | Flow.Launcher.Core/Plugin/JsonRPCPluginV2.cs:49 | query |  |
| desktop URL launch |  | Default or configured web browser | Plugins/Flow.Launcher.Plugin.WebSearch/Main.cs:74 | Plugins/Flow.Launcher.Plugin.WebSearch/Main.cs:74 | OpenWebUrl |  |
| HTTP | GET | GitHub release and catalog hosting | Flow.Launcher.Core/Updater.cs:136 | Flow.Launcher.Core/Updater.cs:136 |  | https://api.github.com/repos{uri.AbsolutePath}/releases |
| HTTP | GET | GitHub release and catalog hosting | Flow.Launcher.Core/ExternalPlugins/CommunityPluginSource.cs:47 | Flow.Launcher.Core/ExternalPlugins/CommunityPluginSource.cs:47 |  | https://raw.githubusercontent.com/Flow-Launcher/Flow.Launcher.PluginsManifest/main/plugins.json |
| HTTP | GET | jsDelivr catalog mirrors | Flow.Launcher.Core/ExternalPlugins/CommunityPluginSource.cs:47 | Flow.Launcher.Core/ExternalPlugins/CommunityPluginSource.cs:47 | configured manifest mirror fallback |  |
| download |  | Plugin download hosts | Flow.Launcher.Core/Plugin/PluginInstaller.cs:62 | Flow.Launcher.Core/Plugin/PluginInstaller.cs:62 | retrieve archive using plugin UrlDownload |  |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| local settings JSON | filesystem | Flow.Launcher.Infrastructure/UserSettings/DataLocation.cs:33 | Flow.Launcher.Infrastructure/Storage/JsonStorage.cs:148 | Flow.Launcher.Infrastructure/Storage/JsonStorage.cs:219, Flow.Launcher.Infrastructure/Storage/JsonStorage.cs:242 |
| installed plugin files | filesystem | Flow.Launcher.Infrastructure/UserSettings/DataLocation.cs:34 | Flow.Launcher.Core/Plugin/PluginConfig.cs:26 | Flow.Launcher.Core/Plugin/PluginManager.cs:943 |

## 13. Configuration

| what | at |
| --- | --- |
| .NET SDK version and roll-forward | global.json:3 |
| shared Windows .NET target framework | Directory.Build.props:3 |
| plugin project-reference output handling | Directory.Build.targets:2 |
| 17 Visual Studio project memberships | Flow.Launcher.sln |
| win-x64 self-contained publish profile | Flow.Launcher/Properties/PublishProfiles/Net9.0-SelfContained.pubxml:12 |
| portable data selection | Flow.Launcher.Infrastructure/UserSettings/DataLocation.cs:14 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | whole_system | needs | also_in | env | before | runner | scope | note | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | Flow.Launcher | Launcher window | . | winget, install, Flow Launcher | project | dichiarato | README.md:66 | winget install "Flow Launcher" | Installs the published Windows app through Winget. | not measured | yes |  |  |  |  |  |  |  |  |  |
| prepares | Flow.Launcher | Launcher window | . | scoop, install, Flow-Launcher | project | dichiarato | README.md:72 | scoop install Flow-Launcher | Installs the published Windows app through Scoop. | not measured | yes |  |  |  |  |  |  |  |  |  |
| prepares | Flow.Launcher | Launcher window | . | choco, install, Flow-Launcher | project | dichiarato | README.md:78 | choco install Flow-Launcher | Installs the published Windows app through Chocolatey. | not measured | yes |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | winget, install, Microsoft.DotNet.SDK.9 | project | dichiarato | README.md:442 | winget install Microsoft.DotNet.SDK.9 | Installs the documented .NET 9 development SDK. | not measured | yes | yes |  |  |  |  |  |  |  |  |
| prepares |  |  | . | nuget, restore | ci | dichiarato | .github/workflows/dotnet.yml:44 | nuget restore | Restores packages for Flow.Launcher.sln. | not measured |  | yes | `{"tools": [{"name": "NuGet CLI", "at": ".github/workflows/dotnet.yml:44"}]}` | appveyor.yml:32 | `{"NUGET_CERT_REVOCATION_MODE": "offline"}` |  |  |  |  |  |
| prepares |  |  | . | dotnet, tool, install, -g, vpk | ci | dichiarato | .github/workflows/dotnet.yml:42 | dotnet tool install -g vpk | Installs the vpk CLI in the Workflow runner. | not measured |  | yes | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}]}` |  |  |  |  |  |  |  |
| prepares | Flow.Launcher.Test |  | . | sc, config, WSearch, start=, auto | ci | dichiarato | .github/workflows/dotnet.yml:49 | sc config WSearch start= auto | Configures the Windows Search service to start automatically on the CI runner. | not measured |  |  | `{"tools": [{"name": "Windows service control privileges", "at": ".github/workflows/dotnet.yml:49"}]}` |  |  |  |  |  |  |  |
| prepares | Flow.Launcher.Test |  | . | net, start, WSearch | ci | dichiarato | .github/workflows/dotnet.yml:50 | net start WSearch | Starts the Windows Search service needed by Explorer coverage. | not measured |  |  |  |  |  | `[{"root": ".", "argv": ["sc", "config", "WSearch", "start=", "auto"], "declared_in": ".github/workflows/dotnet.yml:49"}]` |  |  |  |  |
| builds |  |  | . | dotnet, build, --no-restore, -c, Release | ci | dichiarato | .github/workflows/dotnet.yml:46 | dotnet build --no-restore -c Release | Builds the .NET 9 Windows solution and its bundled plugins using restored packages. | not measured |  | yes | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}]}` |  |  | `[{"root": ".", "argv": ["nuget", "restore"], "declared_in": ".github/workflows/dotnet.yml:44"}]` |  |  |  |  |
| tests | Flow.Launcher.Test |  | . | dotnet, test, --no-build, --verbosity, normal, -c, Release | ci | dichiarato | .github/workflows/dotnet.yml:52 | dotnet test --no-build | Runs the NUnit test project after the solution build. Explorer tests require WSearch. | not measured |  |  | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}], "services": [{"name": "Windows Search (WSearch)", "at": "Flow.Launcher.Test/Plugins/ExplorerTest.cs:19"}]}` |  |  | `[{"root": ".", "argv": ["nuget", "restore"], "declared_in": ".github/workflows/dotnet.yml:44"}, {"root": ".", "argv": ["dotnet", "build", "--no-restore", "-c", "Release"], "declared_in": ".github/workflows/dotnet.yml:46"}, {"root": ".", "argv": ["sc", "config", "WSearch", "start=", "auto"], "declared_in": ".github/workflows/dotnet.yml:49"}, {"root": ".", "argv": ["net", "start", "WSearch"], "declared_in": ".github/workflows/dotnet.yml:50"}]` | NUnit | integration | The same suite also includes unit coverage. |  |
| tests | Flow.Launcher.Test |  | . | dotnet, test, --no-build, -c, Release | ci | dichiarato | appveyor.yml:45 | dotnet test --no-build -c Release | Runs the Release NUnit suite in AppVeyor after the solution build. | not measured |  |  | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}], "services": [{"name": "Windows Search (WSearch)", "at": "Flow.Launcher.Test/Plugins/ExplorerTest.cs:19"}]}` |  |  |  | NUnit | integration | The AppVeyor file leaves service initialization to the runner environment. |  |
| builds |  |  | . | powershell, -File, .\Scripts\post_build.ps1 | ci | dichiarato | .github/workflows/dotnet.yml:55 | .\Scripts\post_build.ps1 | Publishes a self-contained win-x64 build, creates the Squirrel installer and produces the portable ZIP. | not measured |  | yes | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}, {"name": "Windows PowerShell and restored Squirrel.Windows 1.9.0", "at": "Scripts/post_build.ps1:36"}]}` | appveyor.yml:47 |  | `[{"root": ".", "argv": ["nuget", "restore"], "declared_in": ".github/workflows/dotnet.yml:44"}, {"root": ".", "argv": ["dotnet", "build", "--no-restore", "-c", "Release"], "declared_in": ".github/workflows/dotnet.yml:46"}]` |  |  | The script reads a version from its environment or the compiled DLL. CI builds the solution before invoking this package stage. |  |
| builds | Flow.Launcher.Plugin.BrowserBookmark |  | . | dotnet, publish, Plugins/Flow.Launcher.Plugin.BrowserBookmark/Flow.Launcher.Plugin.BrowserBookmark.csproj, -c, Release, -o, Flow.Launcher.Plugin.BrowserBookmark | ci | dichiarato | .github/workflows/default_plugins.yml:45 | dotnet publish | Publishes the bundled BrowserBookmark plugin for its separate package. | not measured |  |  | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}]}` |  |  |  |  |  |  |  |
| builds | Flow.Launcher.Plugin.Calculator |  | . | dotnet, publish, Plugins/Flow.Launcher.Plugin.Calculator/Flow.Launcher.Plugin.Calculator.csproj, -c, Release, -o, Flow.Launcher.Plugin.Calculator | ci | dichiarato | .github/workflows/default_plugins.yml:68 | dotnet publish | Publishes the bundled Calculator plugin for its separate package. | not measured |  |  | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}]}` |  |  |  |  |  |  |  |
| builds | Flow.Launcher.Plugin.Explorer |  | . | dotnet, publish, Plugins/Flow.Launcher.Plugin.Explorer/Flow.Launcher.Plugin.Explorer.csproj, -c, Release, -o, Flow.Launcher.Plugin.Explorer | ci | dichiarato | .github/workflows/default_plugins.yml:91 | dotnet publish | Publishes the bundled Explorer plugin for its separate package. | not measured |  |  | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}]}` |  |  |  |  |  |  |  |
| builds | Flow.Launcher.Plugin.PluginIndicator |  | . | dotnet, publish, Plugins/Flow.Launcher.Plugin.PluginIndicator/Flow.Launcher.Plugin.PluginIndicator.csproj, -c, Release, -o, Flow.Launcher.Plugin.PluginIndicator | ci | dichiarato | .github/workflows/default_plugins.yml:114 | dotnet publish | Publishes the bundled PluginIndicator plugin for its separate package. | not measured |  |  | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}]}` |  |  |  |  |  |  |  |
| builds | Flow.Launcher.Plugin.PluginsManager |  | . | dotnet, publish, Plugins/Flow.Launcher.Plugin.PluginsManager/Flow.Launcher.Plugin.PluginsManager.csproj, -c, Release, -o, Flow.Launcher.Plugin.PluginsManager | ci | dichiarato | .github/workflows/default_plugins.yml:137 | dotnet publish | Publishes the bundled PluginsManager plugin for its separate package. | not measured |  |  | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}]}` |  |  |  |  |  |  |  |
| builds | Flow.Launcher.Plugin.ProcessKiller |  | . | dotnet, publish, Plugins/Flow.Launcher.Plugin.ProcessKiller/Flow.Launcher.Plugin.ProcessKiller.csproj, -c, Release, -o, Flow.Launcher.Plugin.ProcessKiller | ci | dichiarato | .github/workflows/default_plugins.yml:160 | dotnet publish | Publishes the bundled ProcessKiller plugin for its separate package. | not measured |  |  | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}]}` |  |  |  |  |  |  |  |
| builds | Flow.Launcher.Plugin.Program |  | . | dotnet, publish, Plugins/Flow.Launcher.Plugin.Program/Flow.Launcher.Plugin.Program.csproj, -c, Release, -o, Flow.Launcher.Plugin.Program | ci | dichiarato | .github/workflows/default_plugins.yml:183 | dotnet publish | Publishes the bundled Program plugin for its separate package. | not measured |  |  | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}]}` |  |  |  |  |  |  |  |
| builds | Flow.Launcher.Plugin.Shell |  | . | dotnet, publish, Plugins/Flow.Launcher.Plugin.Shell/Flow.Launcher.Plugin.Shell.csproj, -c, Release, -o, Flow.Launcher.Plugin.Shell | ci | dichiarato | .github/workflows/default_plugins.yml:206 | dotnet publish | Publishes the bundled Shell plugin for its separate package. | not measured |  |  | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}]}` |  |  |  |  |  |  |  |
| builds | Flow.Launcher.Plugin.Sys |  | . | dotnet, publish, Plugins/Flow.Launcher.Plugin.Sys/Flow.Launcher.Plugin.Sys.csproj, -c, Release, -o, Flow.Launcher.Plugin.Sys | ci | dichiarato | .github/workflows/default_plugins.yml:229 | dotnet publish | Publishes the bundled Sys plugin for its separate package. | not measured |  |  | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}]}` |  |  |  |  |  |  |  |
| builds | Flow.Launcher.Plugin.Url |  | . | dotnet, publish, Plugins/Flow.Launcher.Plugin.Url/Flow.Launcher.Plugin.Url.csproj, -c, Release, -o, Flow.Launcher.Plugin.Url | ci | dichiarato | .github/workflows/default_plugins.yml:252 | dotnet publish | Publishes the bundled Url plugin for its separate package. | not measured |  |  | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}]}` |  |  |  |  |  |  |  |
| builds | Flow.Launcher.Plugin.WebSearch |  | . | dotnet, publish, Plugins/Flow.Launcher.Plugin.WebSearch/Flow.Launcher.Plugin.WebSearch.csproj, -c, Release, -o, Flow.Launcher.Plugin.WebSearch | ci | dichiarato | .github/workflows/default_plugins.yml:275 | dotnet publish | Publishes the bundled WebSearch plugin for its separate package. | not measured |  |  | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}]}` |  |  |  |  |  |  |  |
| builds | Flow.Launcher.Plugin.WindowsSettings |  | . | dotnet, publish, Plugins/Flow.Launcher.Plugin.WindowsSettings/Flow.Launcher.Plugin.WindowsSettings.csproj, -c, Release, -o, Flow.Launcher.Plugin.WindowsSettings | ci | dichiarato | .github/workflows/default_plugins.yml:298 | dotnet publish | Publishes the bundled WindowsSettings plugin for its separate package. | not measured |  |  | `{"tools": [{"name": ".NET 9 SDK on Windows", "at": ".github/workflows/dotnet.yml:34"}]}` |  |  |  |  |  |  |  |
| builds | Flow.Launcher.Core |  | Flow.Launcher.Core | dotnet, build | convention | dichiarato | Flow.Launcher.Core/Flow.Launcher.Core.csproj:6 | <OutputType>Library</OutputType> | Compiles the core library; it has no test files of its own. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | Flow.Launcher.Infrastructure |  | Flow.Launcher.Infrastructure | dotnet, build | convention | dichiarato | Flow.Launcher.Infrastructure/Flow.Launcher.Infrastructure.csproj:5 | <OutputType>Library</OutputType> | Compiles the infrastructure library; it has no test files of its own. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | Flow.Launcher.Plugin |  | Flow.Launcher.Plugin | dotnet, build | convention | dichiarato | Flow.Launcher.Plugin/Flow.Launcher.Plugin.csproj:6 | <OutputType>Library</OutputType> | Compiles the plugin SDK library; it has no test files of its own. | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | Flow.Launcher |  | Flow.Launcher | dotnet, run | convention | dichiarato | Flow.Launcher/Flow.Launcher.csproj:4 | <OutputType>WinExe</OutputType> | Runs the WPF launcher from source. | not measured |  |  |  |  |  |  |  |  |  | windows |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | in_daodan | launcher | needs | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | Flow.Launcher | Launcher window | . |  | proposal | proposto | Opens the WPF startup project for debugging in Visual Studio. | The development guide specifies Visual Studio 2022 and .NET 9. The source solution exposes a Debug WPF startup project. | README.md:434, README.md:438, Flow.Launcher/Flow.Launcher.csproj:17, Flow.Launcher.sln | not measured | `{"tool": "visual-studio", "solution": "Flow.Launcher.sln", "project": "Flow.Launcher", "configuration": "Debug", "action": "debug"}` | `{"tools": [{"name": "Visual Studio 2022 17.12+ and .NET 9 SDK", "at": "README.md:438"}]}` | windows |

## 16. Environment variables and credentials

| name | unit | what | units | secret | required | read_in | default_in | used_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FlowVersion | Flow.Launcher | Release version override. Without it the packaging script reads the compiled assembly version. | Flow.Launcher | no | no | Scripts/post_build.ps1:8, Scripts/post_build.ps1:12 | Scripts/post_build.ps1:9 | builds |
| NUGET_CERT_REVOCATION_MODE |  | NuGet restore setting supplied by the GitHub Actions runner. | Flow.Launcher | no | no | .github/workflows/dotnet.yml:44 | .github/workflows/dotnet.yml:20 | prepares |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Plugin coverage | All bundled source projects are enumerated. The flows use representative Explorer and search examples rather than repeating the dispatch contract for every plugin. |
| Third-party plugin runtime behavior | External plugin contents, interpreter versions and any services they call are not pinned in this checkout. |
| Installed OS versions and search indexes | Windows services and indexed desktop content depend on installation and are only observed through repository code. |

### Of the graph

| what | why |
| --- | --- |
| No hosted web or HTTP API routes. | Flow Launcher is a WPF app. Network calls are outbound, and plugin RPC is local. |
| Unknown third-party plugin callers and runtime packages. | The catalog points to separately managed plugins, so only the checked-in host adapter and contracts can be cited. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| Flow.Launcher.Core | Only the WPF launcher starts as a separate desktop app. | The core, infrastructure, plugin SDK and bundled plugin projects build as libraries; the NUnit project runs via dotnet test. | not_started |
| Flow.Launcher | Third-party plugin runtime installation varies by plugin. | The checkout provides the plugin host, Python/Node settings and catalog links, while plugin-specific launch dependencies live outside the solution. | outside_repository |
|  | External release publication uses managed credentials. | The release deployment jobs invoke package registry and repository publishing services. | external_account_required |
| Flow.Launcher | No sign-in for the local launcher. | The mapped flows use desktop settings and public update endpoints. External plugins can implement their own integrations. | no_login |
| Flow.Launcher | No tests inside the Flow.Launcher project. | No test file under Flow.Launcher; the solution's NUnit tests live in the separate Flow.Launcher.Test project. | no_tests |
