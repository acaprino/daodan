# Lively Wallpaper (`lively`)

Written by `python tests/references/case_pages.py` from the references in `examples/lively/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/rocksdanister/lively |
| commit | 25a0a5f4ed1988ff42117d3a17feb321062237fe |
| licence | GPL-3.0-only |
| why | Windows live-wallpaper application with a resident WPF core, separate WinUI front end, gRPC named pipes, and native and browser renderer processes. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 19 |
| flows | 8 |
| flow steps | 29 |
| modules | 17 |
| entry points | 10 |
| routes joined to callers | 2 |
| external calls | 2 |
| stores | 2 |
| declared commands | 11 |
| proposed commands | 6 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | what | proof | members | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lively Wallpaper | applicazione |  |  | Lively renders animated backgrounds on a Windows desktop. | `[{"at": "src/installer/Script_x64.iss:4", "has": "Lively Wallpaper"}]` | . |  |  |  |  |
| Desktop user | attore | external |  | The user chooses wallpaper, display and application settings through WinUI or the supported command-line controls. | `[{"at": "src/Lively/Lively.UI.WinUI/Views/Pages/LibraryView.xaml.cs:71", "has": "desktopCore.SetWallpaper(obj, monitor)"}]` |  |  |  |  |  |
| WPF desktop core | applicazione |  | Lively Wallpaper | WPF process owns desktop integration, display-aware layout, restore and suspend handling. | `[{"at": "src/Lively/Lively/Lively.csproj:6", "has": "<UseWPF>true</UseWPF>"}]` | src/Lively/Lively/App.xaml.cs, src/Lively/Lively/Core, src/Lively/Lively/Services |  |  |  |  |
| WinUI desktop app | applicazione |  | Lively Wallpaper | Separate WinUI process provides the library, gallery and settings. | `[{"at": "src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj:11", "has": "<UseWinUI>true</UseWinUI>"}]` | src/Lively/Lively.UI.WinUI/App.xaml.cs, src/Lively/Lively.UI.WinUI/Views |  |  |  |  |
| Windows desktop | dispositivo | external |  | Windows desktop and attached displays host positioned wallpaper windows. | `[{"at": "src/Lively/Lively/Core/WinDesktopCore.cs:536", "has": "TryAttachToDesktop(handle)"}]` |  |  |  |  |  |
| UI process launcher | funzionalità |  | WPF desktop core | Launches the front end and can signal an already-running UI process. | `[{"at": "src/Lively/Lively/Services/RunnerService.cs:182", "has": "processUI.Start()"}]` | src/Lively/Lively/Services/RunnerService.cs |  |  |  |  |
| Named-pipe gRPC | funzionalità |  | WPF desktop core | The WinUI and CLI clients connect to the core gRPC service over a local named pipe. It binds commands, display, settings, wallpaper and update services. | `[{"at": "src/Lively/Lively/App.xaml.cs:275", "has": "new NamedPipeServer("}]` | src/Lively/Lively/RPC, src/Lively/Lively.Grpc.Common/Proto, src/Lively/Lively.Grpc.Client/WinDesktopCoreClient.cs |  |  |  |  |
| Command-line helper | funzionalità |  | Lively Wallpaper | CLI program forwards supported UI and wallpaper control requests to the running core. | `[{"at": "src/Lively/Lively.Utility.Commandline/Program.cs:15", "has": "ParseArguments<AppOptions, SetWallpaperOptions"}]` | src/Lively/Lively.Utility.Commandline/Program.cs |  |  |  |  |
| Renderer selection | funzionalità |  | WPF desktop core | Selects a renderer implementation by wallpaper type and playback settings. | `[{"at": "src/Lively/Lively/Factories/WallpaperPluginFactory.cs:45", "has": "switch (model.LivelyInfo.Type)"}]` | src/Lively/Lively/Factories/WallpaperPluginFactory.cs |  |  |  |  |
| WebView2 player | applicazione |  | Lively Wallpaper | Separate WebView2 process renders web wallpaper content. The core sends playback messages through redirected process input. | `[{"at": "src/Lively/Lively.Player.WebView2/Form1.cs:149", "has": "webView.EnsureCoreWebView2Async(env)"}]` | src/Lively/Lively.Player.WebView2/Form1.cs, src/Lively/Lively/Core/Wallpapers/WebWebView2.cs |  |  |  |  |
| Video renderers | funzionalità |  | Lively Wallpaper | Video playback uses the selected backend, such as a staged mpv process or the WMF player. | `[{"at": "src/Lively/Lively/Factories/WallpaperPluginFactory.cs:80", "has": "new VideoWmfProcess("}]` | src/Lively/Lively/Core/Wallpapers/VideoMpvPlayer.cs, src/Lively/Lively/Core/Wallpapers/VideoWmfProcess.cs, src/Lively/Lively.Player.Wmf/MainWindow.xaml.cs |  |  |  |  |
| Lively settings and display layout | filesystem |  | WPF desktop core | Per-user JSON includes startup settings and the most recent display-to-wallpaper layout. | `[{"at": "src/Lively/Lively.Common/Constants.cs:20", "has": "\"WallpaperLayout.json\""}]` | src/Lively/Lively/Services/UserSettingsService.cs, src/Lively/Lively.Common/Constants.cs |  |  |  |  |
| Wallpaper library panel | schermata |  | WinUI desktop app | Displays local wallpaper entries and uses the selected item and monitor to request playback. | `[{"at": "src/Lively/Lively.UI.WinUI/Views/Pages/LibraryView.xaml.cs:71", "has": "desktopCore.SetWallpaper(obj, monitor)"}]` | src/Lively/Lively.UI.WinUI/Views/Pages/LibraryView.xaml.cs, src/Lively/Lively.UI.Shared/ViewModels/LibraryViewModel.cs |  |  |  |  |
| Wallpaper library metadata | filesystem |  | Lively Wallpaper | Wallpaper projects use a LivelyInfo.json metadata file in their library directory. | `[{"at": "src/Lively/Lively.Common/Factories/WallpaperLibraryFactory.cs:21", "has": "JsonStorage<LivelyInfoModel>.LoadData("}]` | src/Lively/Lively.Common/Factories/WallpaperLibraryFactory.cs |  |  |  |  |
| Release checker | funzionalità |  | WPF desktop core | Installer builds check available application versions through published GitHub releases. | `[{"at": "src/Lively/Lively.Common.Services/GithubUpdaterService.cs:115", "has": "GithubUtil.GetLatestRelease(userName, repositoryName)"}]` | src/Lively/Lively.Common.Services/GithubUpdaterService.cs |  |  |  |  |
| GitHub | servizio o API | external |  | External GitHub release metadata queried by the update service. | `[{"at": "src/Lively/Lively.Common/Helpers/GithubUtil.cs:18", "has": "client.Repository.Release.GetAll("}]` |  | provider | Published release metadata | HTTPS via Octokit | github |
| Wallpaper gallery | schermata |  | WinUI desktop app | Optional wallpaper gallery uses a gallery client; account actions use supported identity providers. | `[{"at": "src/Lively/Lively.Gallery.Client/GalleryClient.cs:201", "has": "SearchWallpapers(SearchQuery searchQuery)"}]` | src/Lively/Lively.Gallery.Client/GalleryClient.cs, src/Lively/Lively.UI.WinUI/Views/Pages/Gallery/GalleryView.xaml, src/Lively/Lively.UI.Shared/ViewModels/Gallery/GalleryLoginViewModel.cs |  |  |  |  |
| Lively Gallery API | servizio o API | external |  | External gallery supplies wallpaper search results and optional account functions. | `[{"at": "src/Lively/Lively.Gallery.Client/GalleryClient.cs:211", "has": "new HttpRequestMessage(HttpMethod.Get, uri)"}]` |  | piattaforma di integrazione | Wallpaper catalogue and optional account service | HTTPS client |  |
| Build and packaging | funzionalità |  | Lively Wallpaper | The Visual Studio solution builds the projects. The x64 desktop installer and the WinUI MSIX path package staged outputs. | `[{"at": "src/installer/Script_x64.iss:1", "has": "Inno Setup"}]` | src/Lively/Lively.sln, src/installer/Script_x64.iss, src/Lively/Lively.UI.WinUI/Directory.Build.props, src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj |  |  |  |  |

## 4. Flows

### Start the desktop application

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Desktop user, WPF desktop core, Named-pipe gRPC, Lively settings and display layout, UI process launcher, WinUI desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Desktop user | Open the installed Lively application. |

**Effects**

| node | what |
| --- | --- |
| WinUI desktop app | WinUI starts separately and the WPF core owns the wallpaper session. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | WPF desktop core | Open the installed application | attiva | src/Lively/Lively/App.xaml:2 | x:Class="Lively.App" |
| 2 | WPF desktop core | Named-pipe gRPC | Start the named pipe server and bind desktop commands | attiva | src/Lively/Lively/App.xaml.cs:281 | server.Start() |
| 3 | Lively settings and display layout | WPF desktop core | Read the installed display layout and settings | legge | src/Lively/Lively/Services/UserSettingsService.cs:30 | Load<List<WallpaperLayoutModel>>() |
| 4 | WPF desktop core | UI process launcher | Display the user interface when requested | chiama | src/Lively/Lively/App.xaml.cs:183 | Services.GetRequiredService<IRunnerService>().ShowUI() |
| 5 | UI process launcher | WinUI desktop app | Start the separate WinUI executable | attiva | src/Lively/Lively/Services/RunnerService.cs:182 | processUI.Start() |

### Apply a wallpaper to a display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Wallpaper library metadata, Wallpaper library panel, Named-pipe gRPC, WPF desktop core, Renderer selection, WebView2 player, Video renderers, Windows desktop, Lively settings and display layout |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Wallpaper library panel | Select a local wallpaper and optionally choose a monitor. |

**Effects**

| node | what |
| --- | --- |
| Windows desktop | The selected wallpaper is visible at the configured display bounds. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Wallpaper library metadata | Wallpaper library panel | Load wallpaper project metadata | legge | src/Lively/Lively.Common/Factories/WallpaperLibraryFactory.cs:21 | JsonStorage<LivelyInfoModel>.LoadData( |
| 2 | Wallpaper library panel | Named-pipe gRPC | Send selected wallpaper and monitor to the core | chiama | src/Lively/Lively.Grpc.Client/WinDesktopCoreClient.cs:66 | client.SetWallpaperAsync(request) |
| 3 | Named-pipe gRPC | WPF desktop core | Dispatch wallpaper application to the selected or primary monitor | chiama | src/Lively/Lively/RPC/WinDesktopCoreServer.cs:79 | desktopCore.SetWallpaperAsync(lm, display ?? displayManager.PrimaryDisplayMonitor) |
| 4 | WPF desktop core | Renderer selection | Create a renderer for the wallpaper type and arrangement | chiama | src/Lively/Lively/Core/WinDesktopCore.cs:319 | wallpaperFactory.CreateWallpaper( |
| 5 | Renderer selection | WebView2 player | Create the configured WebView2 renderer for web content | attiva | src/Lively/Lively/Factories/WallpaperPluginFactory.cs:63 | new WebWebView2( |
| 6 | Renderer selection | Video renderers | Choose the WMF process for the WMF video option | attiva | src/Lively/Lively/Factories/WallpaperPluginFactory.cs:80 | new VideoWmfProcess( |
| 7 | WPF desktop core | Windows desktop | Place and attach the renderer window to the selected desktop | scrive | src/Lively/Lively/Core/WinDesktopCore.cs:536 | TryAttachToDesktop(handle) |
| 8 | WPF desktop core | Lively settings and display layout | Save the resulting wallpaper layout | scrive | src/Lively/Lively/Core/WinDesktopCore.cs:667 | userSettings.Save<List<WallpaperLayoutModel>>() |

### Control the existing desktop session

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Desktop user, Command-line helper, Named-pipe gRPC, UI process launcher, WinUI desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Desktop user | Request the app window from the command line. |

**Effects**

| node | what |
| --- | --- |
| WinUI desktop app | The running core opens the user interface. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Command-line helper | Send a supported desktop control request | attiva | src/Lively/Lively.Utility.Commandline/Program.cs:15 | ParseArguments<AppOptions, SetWallpaperOptions |
| 2 | Command-line helper | Named-pipe gRPC | Create a client when the core is running | chiama | src/Lively/Lively.Utility.Commandline/Program.cs:33 | new CommandsClient() |
| 3 | Named-pipe gRPC | UI process launcher | Show the existing or new settings interface | chiama | src/Lively/Lively/RPC/CommandsServer.cs:35 | runner.ShowUI() |
| 4 | UI process launcher | WinUI desktop app | Start the UI when it is absent | attiva | src/Lively/Lively/Services/RunnerService.cs:182 | processUI.Start() |

### Restore saved wallpaper layout

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, tecnico |
| nodes | Lively settings and display layout, WPF desktop core, Renderer selection, Windows desktop |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | WPF desktop core | Boot the core in its normal desktop mode. |

**Effects**

| node | what |
| --- | --- |
| Windows desktop | Previously saved wallpapers are restored to the matching screens. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Lively settings and display layout | WPF desktop core | Read saved layout items | legge | src/Lively/Lively/Services/UserSettingsService.cs:125 | JsonStorage<T>.LoadData(path) |
| 2 | WPF desktop core | Renderer selection | Recreate background during restoration | chiama | src/Lively/Lively/Core/WinDesktopCore.cs:601 | SetWallpaperAsync(item.Model, item.Screen) |
| 3 | WPF desktop core | Windows desktop | Attach the restored background | scrive | src/Lively/Lively/Core/WinDesktopCore.cs:536 | TryAttachToDesktop(handle) |

### Check application updates

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | WPF desktop core, Release checker, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | WPF desktop core | An eligible desktop distribution starts the update service. |

**Effects**

| node | what |
| --- | --- |
| Release checker | Compares the returned release version with the running version. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | WPF desktop core | Release checker | Start the release check service | attiva | src/Lively/Lively/App.xaml.cs:217 | appUpdater.Start() |
| 2 | Release checker | GitHub | Find published release information | chiama | src/Lively/Lively.Common/Helpers/GithubUtil.cs:18 | client.Repository.Release.GetAll( |

### Browse the wallpaper gallery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | WinUI desktop app, Wallpaper gallery, Lively Gallery API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Wallpaper gallery | Open a gallery search. |

**Effects**

| node | what |
| --- | --- |
| Wallpaper gallery | Displays gallery results from the external catalogue. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | WinUI desktop app | Wallpaper gallery | Load gallery search through the gallery client | attiva | src/Lively/Lively.Gallery.Client/GalleryClient.cs:201 | SearchWallpapers(SearchQuery searchQuery) |
| 2 | Wallpaper gallery | Lively Gallery API | Request paginated wallpaper metadata | chiama | src/Lively/Lively.Gallery.Client/GalleryClient.cs:211 | new HttpRequestMessage(HttpMethod.Get, uri) |

### Sign in to the wallpaper gallery

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Desktop user, Wallpaper gallery, Lively Gallery API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop user | Choose Google or GitHub in the optional gallery login screen. |

**Effects**

| node | what |
| --- | --- |
| Wallpaper gallery | The authorised gallery session becomes available for account features. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Wallpaper gallery | Choose a supported sign-in provider | attiva | src/Lively/Lively.UI.Shared/ViewModels/Gallery/GalleryLoginViewModel.cs:42 | Authenticate("GOOGLE") |
| 2 | Wallpaper gallery | Lively Gallery API | Complete the gallery sign-in with the chosen external account | chiama | src/Lively/Lively.UI.Shared/ViewModels/Gallery/GalleryLoginViewModel.cs:73 | galleryClient.AuthenticateGoogleAsync(code) |

### Build the staged Windows distribution

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Desktop user, Build and packaging, WPF desktop core, WinUI desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Desktop user | Build the Windows solution with development tooling. |

**Effects**

| node | what |
| --- | --- |
| Build and packaging | The installer and Store paths package separately staged native assets and binaries. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Build and packaging | Build the Windows solution using the supported x64 configuration | attiva | src/Lively/Lively.sln:46 | Debug\|x64 = Debug\|x64 |
| 2 | Build and packaging | WPF desktop core | Copy staged core plugins to build output | scrive | src/Lively/Lively/Lively.csproj:30 | <CopyToOutputDirectory>PreserveNewest</CopyToOutputDirectory> |
| 3 | Build and packaging | WinUI desktop app | Select unpackaged WinUI or MSIX build behavior | scrive | src/Lively/Lively.UI.WinUI/Directory.Build.props:3 | <IsMsixRelease>false</IsMsixRelease> |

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
| dotnet-project | src/Lively/Lively.Common.Services | src/Lively/Lively.Common.Services/Lively.Common.Services.csproj |
| dotnet-project | src/Lively/Lively.Common | src/Lively/Lively.Common/Lively.Common.csproj |
| dotnet-project | src/Lively/Lively.Gallery.Client | src/Lively/Lively.Gallery.Client/Lively.Gallery.Client.csproj |
| dotnet-project | src/Lively/Lively.Grpc.Client | src/Lively/Lively.Grpc.Client/Lively.Grpc.Client.csproj |
| dotnet-project | src/Lively/Lively.Grpc.Common | src/Lively/Lively.Grpc.Common/Lively.Grpc.Common.csproj |
| dotnet-project | src/Lively/Lively.ML | src/Lively/Lively.ML/Lively.ML.csproj |
| dotnet-project | src/Lively/Lively.Models | src/Lively/Lively.Models/Lively.Models.csproj |
| dotnet-project | src/Lively/Lively.Player.CefSharp | src/Lively/Lively.Player.CefSharp/Lively.Player.CefSharp.csproj |
| dotnet-project | src/Lively/Lively.Player.Vlc | src/Lively/Lively.Player.Vlc/Lively.Player.Vlc.csproj |
| dotnet-project | src/Lively/Lively.Player.WebView2 | src/Lively/Lively.Player.WebView2/Lively.Player.WebView2.csproj |
| dotnet-project | src/Lively/Lively.Player.Wmf | src/Lively/Lively.Player.Wmf/Lively.Player.Wmf.csproj |
| dotnet-project | src/Lively/Lively.UI.WinUI | src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj |
| dotnet-project | src/Lively/Lively.Utility.Commandline | src/Lively/Lively.Utility.Commandline/Lively.Utility.Commandline.csproj |
| dotnet-project | src/Lively/Lively.Utility.ConsoleDemo | src/Lively/Lively.Utility.ConsoleDemo/Lively.Utility.ConsoleDemo.csproj |
| dotnet-project | src/Lively/Lively.Utility.Screensaver | src/Lively/Lively.Utility.Screensaver/Lively.Utility.Screensaver.csproj |
| dotnet-project | src/Lively/Lively.Utility.Watchdog | src/Lively/Lively.Utility.Watchdog/Lively.Utility.Watchdog.csproj |
| dotnet-project | src/Lively/Lively | src/Lively/Lively/Lively.csproj |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | technologies | target_framework | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lively.Common.Services | library | src/Lively/Lively.Common.Services | dotnet | src/Lively/Lively.Common.Services/Lively.Common.Services.csproj |  | csharp, xml | dotnet, nuget, naudio, mathnet.numerics | net9.0;net472 | no | Shared services: GitHub updater, hardware usage, HTTP download, NAudio audio visualizer and now-playing. |
| Lively.Common | library | src/Lively/Lively.Common | dotnet | src/Lively/Lively.Common/Lively.Common.csproj |  | csharp, xml | dotnet, nuget, octokit, newtonsoft.json, commandlineparser | netstandard2.0 | no | Common helpers, constants, file types, command-line arguments and extensions shared by Lively's processes. |
| Lively.Gallery.Client | library | src/Lively/Lively.Gallery.Client | dotnet | src/Lively/Lively.Gallery.Client/Lively.Gallery.Client.csproj |  | csharp, xml | dotnet, nuget, http | net8.0 | no | HTTP client of the Lively wallpaper gallery API with token storage and search queries. |
| Lively.Grpc.Client | library | src/Lively/Lively.Grpc.Client | dotnet | src/Lively/Lively.Grpc.Client/Lively.Grpc.Client.csproj |  | csharp, xml | dotnet, nuget, grpc | netstandard2.0 | no | gRPC clients the front ends use to talk to the core over named pipes: commands, displays, settings and updates. |
| Lively.Grpc.Common | library | src/Lively/Lively.Grpc.Common | dotnet | src/Lively/Lively.Grpc.Common/Lively.Grpc.Common.csproj |  | csharp, xml, protobuf | dotnet, nuget, grpc, protobuf | netstandard2.0 | no | Protobuf definitions and generated gRPC code shared by the core and its clients. |
| Lively.ML | library | src/Lively/Lively.ML | dotnet | src/Lively/Lively.ML/Lively.ML.csproj |  | csharp, xml | dotnet, nuget, onnxruntime | net8.0 | no | ONNX Runtime depth estimation used to create depth wallpapers from images. |
| Lively.Models | library | src/Lively/Lively.Models | dotnet | src/Lively/Lively.Models/Lively.Models.csproj |  | csharp, xml | dotnet, nuget, communitytoolkit.mvvm, newtonsoft.json | netstandard2.0 | no | Data models of wallpapers, displays, settings, gallery and application rules. |
| Lively.Player.CefSharp | windows | src/Lively/Lively.Player.CefSharp | dotnet | src/Lively/Lively.Player.CefSharp/Lively.Player.CefSharp.csproj |  | csharp, xml | dotnet, nuget, winforms, cefsharp | v4.7.2 | yes | WinForms process that renders web wallpapers with CefSharp (Chromium), launched by the core. |
| Lively.Player.Vlc | windows | src/Lively/Lively.Player.Vlc | dotnet | src/Lively/Lively.Player.Vlc/Lively.Player.Vlc.csproj |  | csharp, xml | dotnet, nuget, winforms, libvlcsharp | v4.7.2 | yes | WinForms process that plays video wallpapers with LibVLCSharp, launched by the core. |
| Lively.Player.WebView2 | windows | src/Lively/Lively.Player.WebView2 | dotnet | src/Lively/Lively.Player.WebView2/Lively.Player.WebView2.csproj |  | csharp, xml | dotnet, nuget, winforms, webview2 | v4.7.2 | yes | WinForms process that renders web wallpapers with WebView2, launched by the core. |
| Lively.Player.Wmf | windows | src/Lively/Lively.Player.Wmf | dotnet | src/Lively/Lively.Player.Wmf/Lively.Player.Wmf.csproj |  | csharp, xml | dotnet, nuget, wpf | v4.7.2 | yes | WPF process that plays video wallpapers with Windows Media Foundation, launched by the core. |
| Lively.UI.WinUI | windows | src/Lively/Lively.UI.WinUI | dotnet | src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj |  | csharp, xml | dotnet, nuget, winui, windows app sdk, grpc, nlog | net9.0-windows10.0.22621.0 | yes | WinUI front end of Lively: wallpaper library, gallery and settings, talking to the core over gRPC. |
| Lively.Utility.Commandline | cli | src/Lively/Lively.Utility.Commandline | dotnet | src/Lively/Lively.Utility.Commandline/Lively.Utility.Commandline.csproj |  | csharp, xml | dotnet, nuget | net8.0 | yes | Command-line tool that sends commands to the running Lively core. |
| Lively.Utility.ConsoleDemo | example | src/Lively/Lively.Utility.ConsoleDemo | dotnet | src/Lively/Lively.Utility.ConsoleDemo/Lively.Utility.ConsoleDemo.csproj |  | csharp, xml | dotnet, nuget | net8.0 | no | Console demo of a client of the core's gRPC interface. |
| Lively.Utility.Screensaver | cli | src/Lively/Lively.Utility.Screensaver | dotnet | src/Lively/Lively.Utility.Screensaver/Lively.Utility.Screensaver.csproj |  | csharp, xml | dotnet, nuget, net framework | v4.7.2 | yes | Windows screensaver launcher that forwards show, preview and configure requests to Lively. |
| Lively.Utility.Watchdog | worker | src/Lively/Lively.Utility.Watchdog | dotnet | src/Lively/Lively.Utility.Watchdog/Lively.Utility.Watchdog.csproj |  | csharp, xml | dotnet, nuget, net framework | v4.7.2 | yes | Watchdog process that kills application wallpapers when the Lively core is terminated. |
| Lively | windows | src/Lively/Lively | dotnet | src/Lively/Lively/Lively.csproj |  | csharp, xml | dotnet, nuget, wpf, win32, grpc, nlog | net9.0-windows10.0.18362.0 | yes | Resident WPF core of Lively: sets wallpapers behind the desktop, runs the players and serves the gRPC interface. |

## 7. Edges between modules

| kind | from | to | at |
| --- | --- | --- | --- |
| project-reference | Lively.Common.Services | Lively.Common | src/Lively/Lively.Common.Services/Lively.Common.Services.csproj |
| project-reference | Lively.Common | Lively.Models | src/Lively/Lively.Common/Lively.Common.csproj |
| project-reference | Lively.Gallery.Client | Lively.Common | src/Lively/Lively.Gallery.Client/Lively.Gallery.Client.csproj |
| project-reference | Lively.Gallery.Client | Lively.Models | src/Lively/Lively.Gallery.Client/Lively.Gallery.Client.csproj |
| project-reference | Lively.Grpc.Client | Lively.Common | src/Lively/Lively.Grpc.Client/Lively.Grpc.Client.csproj |
| project-reference | Lively.Grpc.Client | Lively.Grpc.Common | src/Lively/Lively.Grpc.Client/Lively.Grpc.Client.csproj |
| project-reference | Lively.Grpc.Client | Lively.Models | src/Lively/Lively.Grpc.Client/Lively.Grpc.Client.csproj |
| project-reference | Lively.Player.CefSharp | Lively.Common.Services | src/Lively/Lively.Player.CefSharp/Lively.Player.CefSharp.csproj |
| project-reference | Lively.Player.CefSharp | Lively.Common | src/Lively/Lively.Player.CefSharp/Lively.Player.CefSharp.csproj |
| project-reference | Lively.Player.CefSharp | Lively.Models | src/Lively/Lively.Player.CefSharp/Lively.Player.CefSharp.csproj |
| project-reference | Lively.Player.Vlc | Lively.Common | src/Lively/Lively.Player.Vlc/Lively.Player.Vlc.csproj |
| project-reference | Lively.Player.Vlc | Lively.Models | src/Lively/Lively.Player.Vlc/Lively.Player.Vlc.csproj |
| project-reference | Lively.Player.WebView2 | Lively.Common.Services | src/Lively/Lively.Player.WebView2/Lively.Player.WebView2.csproj |
| project-reference | Lively.Player.WebView2 | Lively.Common | src/Lively/Lively.Player.WebView2/Lively.Player.WebView2.csproj |
| project-reference | Lively.Player.WebView2 | Lively.Models | src/Lively/Lively.Player.WebView2/Lively.Player.WebView2.csproj |
| project-reference | Lively.Player.Wmf | Lively.Common | src/Lively/Lively.Player.Wmf/Lively.Player.Wmf.csproj |
| project-reference | Lively.Player.Wmf | Lively.Models | src/Lively/Lively.Player.Wmf/Lively.Player.Wmf.csproj |
| project-reference | Lively.UI.WinUI | Lively.Common.Services | src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj |
| project-reference | Lively.UI.WinUI | Lively.Common | src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj |
| project-reference | Lively.UI.WinUI | Lively.Grpc.Client | src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj |
| project-reference | Lively.UI.WinUI | Lively.ML | src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj |
| project-reference | Lively.UI.WinUI | Lively.Models | src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj |
| project-reference | Lively.UI.WinUI | Lively.Gallery.Client | src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj |
| project-reference | Lively.Utility.Commandline | Lively.Grpc.Client | src/Lively/Lively.Utility.Commandline/Lively.Utility.Commandline.csproj |
| project-reference | Lively.Utility.ConsoleDemo | Lively.Grpc.Client | src/Lively/Lively.Utility.ConsoleDemo/Lively.Utility.ConsoleDemo.csproj |
| project-reference | Lively.Utility.ConsoleDemo | Lively.Grpc.Common | src/Lively/Lively.Utility.ConsoleDemo/Lively.Utility.ConsoleDemo.csproj |
| project-reference | Lively.Utility.ConsoleDemo | Lively.Models | src/Lively/Lively.Utility.ConsoleDemo/Lively.Utility.ConsoleDemo.csproj |
| project-reference | Lively | Lively.Common.Services | src/Lively/Lively/Lively.csproj |
| project-reference | Lively | Lively.Grpc.Common | src/Lively/Lively/Lively.csproj |
| project-reference | Lively | Lively.Models | src/Lively/Lively/Lively.csproj |

## 8. External services and projects

| name | type | registry | used_by |
| --- | --- | --- | --- |
| GitHub | servizio o API | github | src/Lively/Lively.Common/Helpers/GithubUtil.cs:18 |
| Lively Gallery API | servizio o API |  | src/Lively/Lively.Gallery.Client/GalleryClient.cs:211 |

## 9. Entry points

### main

| name | module | at |
| --- | --- | --- |
| WPF core | Lively | src/Lively/Lively/App.xaml:1 |
| WinUI launcher | Lively.UI.WinUI | src/Lively/Lively.UI.WinUI/App.xaml.cs:79 |
| CLI helper | Lively.Utility.Commandline | src/Lively/Lively.Utility.Commandline/Program.cs:13 |
| Console IPC demo | Lively.Utility.ConsoleDemo | src/Lively/Lively.Utility.ConsoleDemo/Program.cs:11 |
| WebView2 renderer | Lively.Player.WebView2 | src/Lively/Lively.Player.WebView2/Program.cs:13 |
| CefSharp renderer | Lively.Player.CefSharp | src/Lively/Lively.Player.CefSharp/Program.cs:13 |
| WMF renderer | Lively.Player.Wmf | src/Lively/Lively.Player.Wmf/App.xaml:1 |
| VLC renderer | Lively.Player.Vlc | src/Lively/Lively.Player.Vlc/Program.cs:14 |
| Watchdog helper | Lively.Utility.Watchdog | src/Lively/Lively.Utility.Watchdog/Program.cs:21 |
| Screensaver helper | Lively.Utility.Screensaver | src/Lively/Lively.Utility.Screensaver/Program.cs:18 |

## 10. Routes and their callers

| method | path | declared_in | handler | caller | transport |
| --- | --- | --- | --- | --- | --- |
| RPC | /Lively.Grpc.Common.Proto.Desktop.DesktopService/SetWallpaper | src/Lively/Lively.Grpc.Common/Proto/wallpaper.proto:6 | src/Lively/Lively/RPC/WinDesktopCoreServer.cs:73 | src/Lively/Lively.Grpc.Client/WinDesktopCoreClient.cs:66 | Windows named pipe |
| RPC | /Lively.Grpc.Common.Proto.Commands.CommandsService/AutomationCommand | src/Lively/Lively.Grpc.Common/Proto/commands.proto:13 | src/Lively/Lively/RPC/CommandsServer.cs:102 | src/Lively/Lively/App.xaml.cs:76 | Windows named pipe |

## 11. Calls to external services

| kind | to | caller | operation |
| --- | --- | --- | --- |
| HTTPS via Octokit | GitHub | src/Lively/Lively.Common/Helpers/GithubUtil.cs:18 | Read release metadata |
| HTTPS | Lively Gallery API | src/Lively/Lively.Gallery.Client/GalleryClient.cs:211 | Search gallery wallpaper metadata |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Lively settings and display layout | per-user JSON | src/Lively/Lively.Common/Constants.cs:20 | src/Lively/Lively/Services/UserSettingsService.cs:125 | src/Lively/Lively/Services/UserSettingsService.cs:71, src/Lively/Lively/Services/UserSettingsService.cs:79 |
| Wallpaper library metadata | per-wallpaper JSON | src/Lively/Lively.Common/Factories/WallpaperLibraryFactory.cs:18 | src/Lively/Lively.Common/Factories/WallpaperLibraryFactory.cs:21 | src/Lively/Lively.Common/Factories/WallpaperLibraryFactory.cs:141 |

## 13. Configuration

| name | at |
| --- | --- |
| MSIX release toggle | src/Lively/Lively.UI.WinUI/Directory.Build.props:3 |
| Plugin staging copied to core output | src/Lively/Lively/Lively.csproj:29 |
| Bundled wallpapers and themes copied to output | src/Lively/Lively/Lively.csproj:32 |
| Named pipe service registration | src/Lively/Lively/App.xaml.cs:275 |
| WinUI-managed MSIX build files | src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj:42 |
| Desktop installer package | src/installer/Script_x64.iss:1 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | needs | surface | also_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | Lively | WinUI desktop app | . | Lively.exe | convention | dichiarato | src/installer/Script_x64.iss:8 | #define MyAppExeName "Lively.exe" | Start an installed desktop distribution with its matching player plugins and WinUI frontend. | not measured | `{"devices": [{"name": "Interactive Windows desktop session", "at": "src/Lively/Lively/Core/WinDesktopCore.cs:536"}], "tools": [{"name": "Windows desktop .NET runtime for a framework-dependent core build", "at": "src/Lively/Lively/Lively.csproj:5"}], "files": [{"name": "Staged WinUI executable in the core plugins UI directory", "at": "src/Lively/Lively/Services/RunnerService.cs:42"}, {"name": "Staged compatible wallpaper player binaries and any required runtime", "at": "src/Lively/Lively/Lively.csproj:29"}]}` | windows |  |
| starts | Lively | WinUI desktop app | . | Lively.exe, --showApp, true | project | dichiarato | src/Lively/Lively.Common/CommandlineArgs.cs:15 | [Option("showApp", | Ask the desktop core to show its settings window. | not measured | `{"devices": [{"name": "Interactive Windows desktop session", "at": "src/Lively/Lively/Core/WinDesktopCore.cs:536"}], "tools": [{"name": "Windows desktop .NET runtime for a framework-dependent core build", "at": "src/Lively/Lively/Lively.csproj:5"}], "files": [{"name": "Staged WinUI executable in the core plugins UI directory", "at": "src/Lively/Lively/Services/RunnerService.cs:42"}, {"name": "Staged compatible wallpaper player binaries and any required runtime", "at": "src/Lively/Lively/Lively.csproj:29"}]}` | windows | src/Lively/Lively/App.xaml.cs:75 |
| builds | Lively.Common.Services |  | src/Lively/Lively.Common.Services | dotnet, build | convention | dichiarato | src/Lively/Lively.Common.Services/Lively.Common.Services.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Compiles the library; it has no test project. | not measured |  |  |  |
| builds | Lively.Common |  | src/Lively/Lively.Common | dotnet, build | convention | dichiarato | src/Lively/Lively.Common/Lively.Common.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Compiles the library; it has no test project. | not measured |  |  |  |
| builds | Lively.Gallery.Client |  | src/Lively/Lively.Gallery.Client | dotnet, build | convention | dichiarato | src/Lively/Lively.Gallery.Client/Lively.Gallery.Client.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Compiles the library; it has no test project. | not measured |  |  |  |
| builds | Lively.Grpc.Client |  | src/Lively/Lively.Grpc.Client | dotnet, build | convention | dichiarato | src/Lively/Lively.Grpc.Client/Lively.Grpc.Client.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Compiles the library; it has no test project. | not measured |  |  |  |
| builds | Lively.Grpc.Common |  | src/Lively/Lively.Grpc.Common | dotnet, build | convention | dichiarato | src/Lively/Lively.Grpc.Common/Lively.Grpc.Common.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Compiles the library; it has no test project. | not measured |  |  |  |
| builds | Lively.ML |  | src/Lively/Lively.ML | dotnet, build | convention | dichiarato | src/Lively/Lively.ML/Lively.ML.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Compiles the library; it has no test project. | not measured |  |  |  |
| builds | Lively.Models |  | src/Lively/Lively.Models | dotnet, build | convention | dichiarato | src/Lively/Lively.Models/Lively.Models.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Compiles the library; it has no test project. | not measured |  |  |  |
| starts | Lively.UI.WinUI |  | src/Lively/Lively.UI.WinUI | dotnet, run | convention | dichiarato | src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj:3 | <OutputType>WinExe</OutputType> | Runs the WinUI front end from source; it connects to a running Lively core. | not measured |  | windows |  |
| starts | Lively.Utility.Commandline |  | src/Lively/Lively.Utility.Commandline | dotnet, run | convention | dichiarato | src/Lively/Lively.Utility.Commandline/Lively.Utility.Commandline.csproj:4 | <OutputType>Exe</OutputType> | Runs the command-line utility from source; it sends its command to a running Lively core. | not measured |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | in_daodan | whole_system | rests_on | needs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  | . | MSBuild.exe, src/Lively/Lively.sln, /t:Restore, /p:Configuration=Debug, /p:Platform=x64 | proposal | proposto | Restore NuGet references for the x64 Windows solution. | The checkout declares a Visual Studio solution with project-level NuGet references. The maintainer build guide uses Windows development tooling, and this invocation proposes its explicit restore step. | not measured | yes | src/Lively/Lively.sln:46, src/Lively/Lively/Lively.csproj:59, CONTRIBUTING.md:1 | `{"tools": [{"name": "Visual Studio 2022 with MSBuild and Windows desktop and WinUI components", "at": "src/Lively/Lively.sln:2"}, {"name": ".NET 9 SDK for the Windows desktop projects", "at": "src/Lively/Lively/Lively.csproj:5"}, {"name": "Windows SDK with target platform 10.0.22621.0", "at": "src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj:4"}, {"name": ".NET Framework 4.7.2 targeting support for legacy players and helpers", "at": "src/Lively/Lively.Player.WebView2/Lively.Player.WebView2.csproj:12"}]}` |
| builds |  | . | MSBuild.exe, src/Lively/Lively.sln, /restore, /p:Configuration=Debug, /p:Platform=x64 | proposal | proposto | Restore and compile the Windows solution using the supported x64 configuration. | The pinned solution defines Debug x64. This is the command-line equivalent of the documented Visual Studio build configuration. | not measured | yes | src/Lively/Lively.sln:46, src/Lively/Lively/Lively.csproj:5, src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj:11, CONTRIBUTING.md:1 | `{"tools": [{"name": "Visual Studio 2022 with MSBuild and Windows desktop and WinUI components", "at": "src/Lively/Lively.sln:2"}, {"name": ".NET 9 SDK for the Windows desktop projects", "at": "src/Lively/Lively/Lively.csproj:5"}, {"name": "Windows SDK with target platform 10.0.22621.0", "at": "src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj:4"}, {"name": ".NET Framework 4.7.2 targeting support for legacy players and helpers", "at": "src/Lively/Lively.Player.WebView2/Lively.Player.WebView2.csproj:12"}]}` |
| builds | Lively.UI.WinUI | . | dotnet, publish, src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj, -c, Release, -r, win-x64, --self-contained, false, -p:Platform=x64 | proposal | proposto | Propose an unpackaged x64 WinUI publish suitable for staging beneath the core plugin directory. | The default build properties select unpackaged WinUI output. The installer workflow stages the published UI as a sibling process of the core. | not measured |  | src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj:10, src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj:20, src/Lively/Lively.UI.WinUI/Directory.Build.props:3, src/Lively/Lively/Services/RunnerService.cs:42 | `{"tools": [{"name": "Visual Studio 2022 with MSBuild and Windows desktop and WinUI components", "at": "src/Lively/Lively.sln:2"}, {"name": ".NET 9 SDK for the Windows desktop projects", "at": "src/Lively/Lively/Lively.csproj:5"}, {"name": "Windows SDK with target platform 10.0.22621.0", "at": "src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj:4"}, {"name": ".NET Framework 4.7.2 targeting support for legacy players and helpers", "at": "src/Lively/Lively.Player.WebView2/Lively.Player.WebView2.csproj:12"}]}` |
| builds | Lively | . | dotnet, publish, src/Lively/Lively/Lively.csproj, -c, Release, -r, win-x64, --self-contained, false, -p:Platform=x64 | proposal | proposto | Propose an x64 framework-dependent core publish after staging its player and front-end binaries. | The core build manifest copies Plugins and Bundle contents to output. Publishing is a separate step from preparing those contents. | not measured |  | src/Lively/Lively/Lively.csproj:5, src/Lively/Lively/Lively.csproj:11, src/Lively/Lively/Lively.csproj:29, CONTRIBUTING.md:1 | `{"tools": [{"name": "Visual Studio 2022 with MSBuild and Windows desktop and WinUI components", "at": "src/Lively/Lively.sln:2"}, {"name": ".NET 9 SDK for the Windows desktop projects", "at": "src/Lively/Lively/Lively.csproj:5"}, {"name": "Windows SDK with target platform 10.0.22621.0", "at": "src/Lively/Lively.UI.WinUI/Lively.UI.WinUI.csproj:4"}, {"name": ".NET Framework 4.7.2 targeting support for legacy players and helpers", "at": "src/Lively/Lively.Player.WebView2/Lively.Player.WebView2.csproj:12"}], "files": [{"name": "Staged WinUI executable in the core plugins UI directory", "at": "src/Lively/Lively/Services/RunnerService.cs:42"}, {"name": "Staged compatible wallpaper player binaries and any required runtime", "at": "src/Lively/Lively/Lively.csproj:29"}]}` |
| builds |  | . | ISCC.exe, src/installer/Script_x64.iss | proposal | proposto | Compile the checked-in x64 Windows installer script after preparing the input binaries, wallpapers and themes. | The build guide uses the Inno Setup script after publishing and staging the Windows distribution. The assembler invocation is derived from the tracked setup script. | not measured | yes | src/installer/Script_x64.iss:1, src/installer/Script_x64.iss:8, src/Lively/Lively/Lively.csproj:29, src/Lively/Lively/Lively.csproj:32, CONTRIBUTING.md:1 | `{"tools": [{"name": "Inno Setup compiler", "at": "src/installer/Script_x64.iss:1"}], "files": [{"name": "Staged WinUI executable in the core plugins UI directory", "at": "src/Lively/Lively/Services/RunnerService.cs:42"}, {"name": "Staged compatible wallpaper player binaries and any required runtime", "at": "src/Lively/Lively/Lively.csproj:29"}]}` |
| starts | Lively.Utility.ConsoleDemo | . | Lively.Utility.ConsoleDemo.exe | proposal | proposto | Start the developer IPC console demo to inspect running wallpapers, display information and settings. | The solution builds a console example with a selectable inspection menu. A running core is required for IPC calls. | not measured |  | src/Lively/Lively.Utility.ConsoleDemo/Program.cs:11, src/Lively/Lively.Utility.ConsoleDemo/Program.cs:26, src/Lively/Lively.Grpc.Client/WinDesktopCoreClient.cs:39 | `{"services": [{"name": "Locally running Lively core named pipe", "at": "src/Lively/Lively/App.xaml.cs:275"}]}` |

## 16. Environment variables and credentials

None.

## 17. Logins

| unit | interface | method | has | what | account | at |
| --- | --- | --- | --- | --- | --- | --- |
| Lively.UI.WinUI | Wallpaper gallery | external provider | Authenticate("GOOGLE") | Google sign-in for optional gallery account functionality. | `{"from": "external"}` | src/Lively/Lively.UI.Shared/ViewModels/Gallery/GalleryLoginViewModel.cs:42 |
| Lively.UI.WinUI | Wallpaper gallery | external provider | Authenticate("GITHUB") | GitHub sign-in for optional gallery account functionality. | `{"from": "external"}` | src/Lively/Lively.UI.Shared/ViewModels/Gallery/GalleryLoginViewModel.cs:46 |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Optional gallery account provisioning and external service configuration | Desktop playback is local. The gallery client exposes the supported account providers but service operation is outside the solution. |

### Of the graph

| what | why |
| --- | --- |
| No checked-in CI test pipeline or dedicated solution tests | The tracked source provides desktop executables, library projects and an interactive console IPC demo. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Standalone debugger CLI command | The core exposes a debug window through its local commands service. The pinned checkout does not declare a separate debug launcher for the solution. | no_debug |
|  | Direct MSIX build from an unstaged checkout | MSIX mode needs the prepared core output and a release-specific profile in addition to the SDK and package tooling. | not_established |
| Lively | No tests for Lively. | The solution has no test project and no test file or test script exists in the repository. | no_tests |
| Lively.UI.WinUI | No tests for Lively.UI.WinUI. | The solution has no test project and no test file or test script exists in the repository. | no_tests |
| Lively.Utility.Commandline | No tests for Lively.Utility.Commandline. | The solution has no test project and no test file or test script exists in the repository. | no_tests |
| Lively.Utility.Screensaver | No tests for Lively.Utility.Screensaver. | The solution has no test project and no test file or test script exists in the repository. | no_tests |
| Lively.Utility.Watchdog | No tests for Lively.Utility.Watchdog. | The solution has no test project and no test file or test script exists in the repository. | no_tests |
| Lively.Player.CefSharp | No tests for Lively.Player.CefSharp. | The solution has no test project and no test file or test script exists in the repository. | no_tests |
| Lively.Player.Vlc | No tests for Lively.Player.Vlc. | The solution has no test project and no test file or test script exists in the repository. | no_tests |
| Lively.Player.WebView2 | No tests for Lively.Player.WebView2. | The solution has no test project and no test file or test script exists in the repository. | no_tests |
| Lively.Player.Wmf | No tests for Lively.Player.Wmf. | The solution has no test project and no test file or test script exists in the repository. | no_tests |
| Lively.Player.CefSharp | No standalone start for Lively.Player.CefSharp. | The core launches it with wallpaper arguments (paths in src/Lively/Lively.Common/Constants.cs); its legacy .NET Framework project has no dotnet run and no file declares a start of its own. | not_started |
| Lively.Player.Vlc | No standalone start for Lively.Player.Vlc. | The core launches it with wallpaper arguments (paths in src/Lively/Lively.Common/Constants.cs); its legacy .NET Framework project has no dotnet run and no file declares a start of its own. | not_started |
| Lively.Player.WebView2 | No standalone start for Lively.Player.WebView2. | The core launches it with wallpaper arguments (paths in src/Lively/Lively.Common/Constants.cs); its legacy .NET Framework project has no dotnet run and no file declares a start of its own. | not_started |
| Lively.Player.Wmf | No standalone start for Lively.Player.Wmf. | The core launches it with wallpaper arguments (paths in src/Lively/Lively.Common/Constants.cs); its legacy .NET Framework project has no dotnet run and no file declares a start of its own. | not_started |
| Lively.Utility.Watchdog | No standalone start for the watchdog. | The core starts it with its own process id as the only argument (Program.cs:26); its legacy .NET Framework project has no dotnet run and no file declares a start. | not_started |
| Lively.Utility.Screensaver | No standalone start for the screensaver launcher. | Windows starts it as a screensaver with /s, /p or /c and it forwards the request to an installed Lively (Program.cs:29-46); no file declares a development start. | not_started |
