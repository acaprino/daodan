# YoutubeDownloader (`youtube-downloader`)

Written by `python tests/references/case_pages.py` from the references in `examples/youtube-downloader/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/Tyrrrz/YoutubeDownloader |
| commit | 1a082671540dba077bb5792f691c9a4ed3c14524 |
| licence | MIT |
| why | Cross-platform C# / .NET 11 Avalonia UI desktop application with XML solution (.slnx), Central Package Management (Directory.Packages.props), embedded WebView authentication, FFmpeg auto-download and muxing, MusicBrainz tagging, and Onova GitHub auto-updates. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 44 |
| flows | 16 |
| flow steps | 140 |
| modules | 2 |
| entry points | 43 |
| routes joined to callers | 0 |
| external calls | 25 |
| stores | 6 |
| declared commands | 7 |
| proposed commands | 1 |
| environment variables | 10 |
| of which secret | 3 |
| logins | 1 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| YoutubeDownloader | altro |  |  |  | Cross-platform C# / .NET 11 Avalonia UI desktop application for searching, selecting, downloading, muxing, and tagging YouTube videos, playlists, and channels. | YoutubeDownloader, YoutubeDownloader.Core, .github, .devcontainer, YoutubeDownloader.slnx, Directory.Build.props, Directory.Packages.props, global.json, NuGet.config | `[{"at": "Readme.md:1", "has": "# YoutubeDownloader"}, {"at": "YoutubeDownloader.slnx:11", "has": "YoutubeDownloader/YoutubeDownloader.csproj"}]` |  |  |  |  |  |
| Desktop app | applicazione |  | YoutubeDownloader | Windows PC, Linux PC, macOS PC | Cross-platform Avalonia UI desktop application hosting the main window, download dashboard, setup/auth/settings/message dialogs, settings persistence, and Windows auto-updater. | YoutubeDownloader | `[{"at": "YoutubeDownloader/YoutubeDownloader.csproj:3", "has": "<OutputType>WinExe</OutputType>"}, {"at": "YoutubeDownloader/Program.cs:35", "has": "StartWithClassicDesktopLifetime"}]` |  |  |  |  |  |
| Core library | altro |  | YoutubeDownloader |  | .NET class library providing YouTube query resolution, stream selection, FFmpeg discovery/download and muxing, and MusicBrainz/TagLibSharp media tagging. | YoutubeDownloader.Core | `[{"at": "YoutubeDownloader.Core/YoutubeDownloader.Core.csproj:1", "has": "Microsoft.NET.Sdk"}, {"at": "YoutubeDownloader/YoutubeDownloader.csproj:56", "has": "YoutubeDownloader.Core.csproj"}]` |  |  |  |  |  |
| Repository automation | altro |  | YoutubeDownloader |  | GitHub Actions CI/CD workflow, Dependabot schedule, and automated release-notes configuration. | .github | `[{"at": ".github/workflows/main.yml:1", "has": "name: main"}]` |  |  |  |  |  |
| Development container | altro |  | YoutubeDownloader |  | VS Code DevContainer definition and startup script providing a .NET SDK environment with CSharpier and an XFCE4 VNC web desktop on port 6080. | .devcontainer | `[{"at": ".devcontainer/devcontainer.json:2", "has": "mcr.microsoft.com/devcontainers/dotnet"}]` |  |  |  |  |  |
| Application host | altro |  | Desktop app |  | Application bootstrap, dependency injection container, Avalonia classic desktop lifetime, dialog/snackbar/view/viewmodel managers, Material theme switching, multi-language localization, value converters, and OS interop utilities. | YoutubeDownloader/Program.cs, YoutubeDownloader/StartOptions.cs, YoutubeDownloader/App.axaml, YoutubeDownloader/App.axaml.cs, YoutubeDownloader/Framework, YoutubeDownloader/Localization, YoutubeDownloader/Converters, YoutubeDownloader/Utils | `[{"at": "YoutubeDownloader/Program.cs:28", "has": "public static int Main"}, {"at": "YoutubeDownloader/App.axaml.cs:31", "has": "new ServiceCollection()"}]` |  |  |  |  |  |
| Main window | schermata |  | Desktop app | Windows PC, Linux PC, macOS PC | Top-level Avalonia window hosting the DialogHost overlay, SnackbarHost notifications, and Dashboard; orchestrates startup notices, auto-updates, and shutdown cleanup. | YoutubeDownloader/Views/MainView.axaml, YoutubeDownloader/Views/MainView.axaml.cs, YoutubeDownloader/ViewModels/MainViewModel.cs | `[{"at": "YoutubeDownloader/Views/MainView.axaml:8", "has": "Title=\"{Binding Title}\""}, {"at": "YoutubeDownloader/Views/MainView.axaml:25", "has": "Content=\"{Binding Dashboard}\""}]` |  |  |  |  |  |
| Dashboard | schermata |  | Desktop app | Windows PC, Linux PC, macOS PC | Primary workspace screen with multi-line URL/search input, Authentication and Settings buttons, global progress bar, and the active downloads table with per-item and bulk queue actions. | YoutubeDownloader/Views/Components/DashboardView.axaml, YoutubeDownloader/Views/Components/DashboardView.axaml.cs, YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs, YoutubeDownloader/ViewModels/Components/DownloadViewModel.cs, YoutubeDownloader/ViewModels/Components/DownloadStatus.cs | `[{"at": "YoutubeDownloader/Views/Components/DashboardView.axaml:48", "has": "ProcessQueryCommand"}, {"at": "YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:82", "has": "ObservableCollection<DownloadViewModel> Downloads"}]` |  |  |  |  |  |
| Single video download dialog | schermata |  | Desktop app | Windows PC, Linux PC, macOS PC | Modal dialog showing a single resolved video's title, author, duration, high-resolution thumbnail, format/quality picker, and save-file confirmation. | YoutubeDownloader/Views/Dialogs/DownloadSingleSetupView.axaml, YoutubeDownloader/Views/Dialogs/DownloadSingleSetupView.axaml.cs, YoutubeDownloader/ViewModels/Dialogs/DownloadSingleSetupViewModel.cs | `[{"at": "YoutubeDownloader/Views/Dialogs/DownloadSingleSetupView.axaml:73", "has": "VideoToHighestQualityThumbnailUrlStringConverter"}, {"at": "YoutubeDownloader/ViewModels/Dialogs/DownloadSingleSetupViewModel.cs:56", "has": "ConfirmAsync()"}]` |  |  |  |  |  |
| Multiple videos download dialog | schermata |  | Desktop app | Windows PC, Linux PC, macOS PC | Modal dialog listing playlist, channel, search, or multi-query videos with multi-select toggles, container and video-quality selectors, and target folder confirmation. | YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml, YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml.cs, YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs | `[{"at": "YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml:40", "has": "AvailableVideos"}, {"at": "YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs:85", "has": "ConfirmAsync()"}]` |  |  |  |  |  |
| Authentication dialog | schermata |  | Desktop app | Windows PC, Linux PC, macOS PC | Modal dialog titled Authentication embedding a private NativeWebView to sign in to Google/YouTube, capture YouTube cookies on redirect, check login status, and log out. | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml, YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs, YoutubeDownloader/ViewModels/Dialogs/AuthSetupViewModel.cs | `[{"at": "YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml:18", "has": "LocalizationManager.AuthenticationTitle"}, {"at": "YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml:81", "has": "<NativeWebView"}]` |  |  |  |  |  |
| Settings dialog | schermata |  | Desktop app | Windows PC, Linux PC, macOS PC | Modal dialog titled Settings for configuring theme, language, auto-update, cookie persistence, custom FFmpeg path, audio/subtitle/tag injection, existing-file skip, filename template, and parallel limit. | YoutubeDownloader/Views/Dialogs/SettingsView.axaml, YoutubeDownloader/Views/Dialogs/SettingsView.axaml.cs, YoutubeDownloader/ViewModels/Dialogs/SettingsViewModel.cs | `[{"at": "YoutubeDownloader/Views/Dialogs/SettingsView.axaml:17", "has": "LocalizationManager.SettingsTitle"}, {"at": "YoutubeDownloader/ViewModels/Dialogs/SettingsViewModel.cs:109", "has": "BrowseFFmpegFilePathAsync"}]` |  |  |  |  |  |
| Message dialog | schermata |  | Desktop app | Windows PC, Linux PC, macOS PC | Reusable modal dialog displaying startup notices, missing-FFmpeg prompts, empty-result notices, and error messages with configurable confirm/cancel buttons. | YoutubeDownloader/Views/Dialogs/MessageBoxView.axaml, YoutubeDownloader/Views/Dialogs/MessageBoxView.axaml.cs, YoutubeDownloader/ViewModels/Dialogs/MessageBoxViewModel.cs | `[{"at": "YoutubeDownloader/Views/Dialogs/MessageBoxView.axaml:33", "has": "Text=\"{Binding Message}\""}, {"at": "YoutubeDownloader/ViewModels/Dialogs/MessageBoxViewModel.cs:6", "has": "class MessageBoxViewModel"}]` |  |  |  |  |  |
| Settings service | funzionalità |  | Desktop app |  | Cogwheel-based settings service that loads and saves JSON preferences and encrypts/decrypts persisted YouTube auth cookies with AES-GCM and a PBKDF2 key derived from machine ID and EncryptionSalt. | YoutubeDownloader/Services/SettingsService.cs, YoutubeDownloader/Services/SettingsService.AuthCookiesEncryptionConverter.cs, YoutubeDownloader/Services/SettingsService.ContainerConverter.cs | `[{"at": "YoutubeDownloader/Services/SettingsService.cs:15", "has": "SettingsBase(StartOptions.Current.SettingsPath"}, {"at": "YoutubeDownloader/Services/SettingsService.AuthCookiesEncryptionConverter.cs:18", "has": "Rfc2898DeriveBytes.Pbkdf2"}]` |  |  |  |  |  |
| Update service | funzionalità |  | Desktop app |  | Windows-only Onova auto-update service that checks GitHub Releases for newer RID zip packages, downloads and extracts updates, and launches the external updater on restart or exit. | YoutubeDownloader/Services/UpdateService.cs | `[{"at": "YoutubeDownloader/Services/UpdateService.cs:15", "has": "new GithubPackageResolver("}, {"at": "YoutubeDownloader/Services/UpdateService.cs:80", "has": "_updateManager.LaunchUpdater("}]` |  |  |  |  |  |
| Settings file | filesystem |  | Desktop app |  | Local JSON settings file (Settings.dat) stored in AppContext.BaseDirectory by default or at the path set in YOUTUBEDOWNLOADER_SETTINGS_PATH. | store:settings-file/Settings.dat | `[{"at": "YoutubeDownloader/StartOptions.cs:24", "has": "Settings.dat"}, {"at": "YoutubeDownloader/Services/SettingsService.cs:72", "has": "base.Save();"}]` |  |  |  |  |  |
| User settings | entità |  | Desktop app | Settings file | Persisted user configuration including UI theme and language, download/muxing/tagging flags, filename template, parallel limit, custom FFmpeg path, last container/quality, and encrypted YouTube auth cookies. | store:settings-file/Settings.dat, YoutubeDownloader/Services/SettingsService.cs::SettingsService | `[{"at": "YoutubeDownloader/Services/SettingsService.cs:14", "has": "class SettingsService"}, {"at": "YoutubeDownloader/Services/SettingsService.cs:55", "has": "LastAuthCookies"}]` |  |  |  |  |  |
| Machine ID store | filesystem |  | Desktop app |  | Operating-system machine identifier read from Windows Registry HKLM\SOFTWARE\Microsoft\Cryptography\MachineGuid or Unix /etc/machine-id and /var/lib/dbus/machine-id for cookie encryption key derivation. | store:os-machine-id/machine-id, YoutubeDownloader/Utils/Extensions/EnvironmentExtensions.cs::TryGetMachineId | `[{"at": "YoutubeDownloader/Utils/Extensions/EnvironmentExtensions.cs:18", "has": "SOFTWARE\\Microsoft\\Cryptography"}, {"at": "YoutubeDownloader/Utils/Extensions/EnvironmentExtensions.cs:31", "has": "/etc/machine-id"}]` |  |  |  |  |  |
| Output media files | filesystem |  | Desktop app |  | User-selected output media files on disk where placeholders are reserved before queueing, FFmpeg writes muxed streams, TagLibSharp injects metadata tags, and incomplete files are deleted on error or cancellation. | store:output-dir/media-files | `[{"at": "YoutubeDownloader/ViewModels/Dialogs/DownloadSingleSetupViewModel.cs:78", "has": "File.WriteAllBytesAsync(filePath, []);"}, {"at": "YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:210", "has": "File.Delete(download.FilePath);"}]` |  |  |  |  |  |
| Query resolver | funzionalità |  | Core library |  | Resolves YouTube video, playlist (including authenticated personal playlists WL/LL/LM), channel (ID, handle, slug, username), and search queries via YoutubeExplode and aggregates multi-line queries. | YoutubeDownloader.Core/Resolving | `[{"at": "YoutubeDownloader.Core/Resolving/QueryResolver.cs:16", "has": "class QueryResolver"}, {"at": "YoutubeDownloader.Core/Resolving/QueryResult.cs:10", "has": "QueryResult Aggregate"}]` |  |  |  |  |  |
| Video downloader | funzionalità |  | Core library |  | Fetches YouTube stream and closed-caption manifests, builds and selects format/quality options, formats output filenames from templates, and downloads/muxes streams via YoutubeExplode.Converter and FFmpeg. | YoutubeDownloader.Core/Downloading/VideoDownloader.cs, YoutubeDownloader.Core/Downloading/VideoDownloadOption.cs, YoutubeDownloader.Core/Downloading/VideoDownloadPreference.cs, YoutubeDownloader.Core/Downloading/VideoQualityPreference.cs, YoutubeDownloader.Core/Downloading/FileNameTemplate.cs, YoutubeDownloader.Core/Utils/Http.cs | `[{"at": "YoutubeDownloader.Core/Downloading/VideoDownloader.cs:16", "has": "class VideoDownloader"}, {"at": "YoutubeDownloader.Core/Downloading/VideoDownloader.cs:73", "has": "_youtube.Videos.DownloadAsync("}]` |  |  |  |  |  |
| FFmpeg manager | funzionalità |  | Core library |  | Probes application base directory, working directory, and process/Windows-registry PATH for ffmpeg, and downloads/extracts OS- and architecture-specific FFmpeg binaries from Tyrrrz/FFmpegBin releases. | YoutubeDownloader.Core/Downloading/FFmpeg.cs | `[{"at": "YoutubeDownloader.Core/Downloading/FFmpeg.cs:69", "has": "TryGetCliFilePath()"}, {"at": "YoutubeDownloader.Core/Downloading/FFmpeg.cs:113", "has": "DownloadAsync("}]` |  |  |  |  |  |
| Media tag injector | funzionalità |  | Core library |  | Opens downloaded media files via TagLibSharp and injects YouTube description/comment metadata, MusicBrainz artist/title/album tags, and downloaded JPEG cover art thumbnails. | YoutubeDownloader.Core/Tagging, YoutubeDownloader.Core/Utils/Extensions/ThumbnailExtensions.cs | `[{"at": "YoutubeDownloader.Core/Tagging/MediaTagInjector.cs:12", "has": "class MediaTagInjector"}, {"at": "YoutubeDownloader.Core/Tagging/MusicBrainzClient.cs:23", "has": "https://musicbrainz.org/ws/2/recording/"}]` |  |  |  |  |  |
| Local FFmpeg binary | filesystem |  | Core library |  | Local ffmpeg/ffmpeg.exe CLI executable probed from disk or downloaded via a temporary zip into AppContext.BaseDirectory and invoked by YoutubeExplode.Converter for muxing. | store:ffmpeg-cli/ffmpeg | `[{"at": "YoutubeDownloader.Core/Downloading/FFmpeg.cs:20", "has": "ffmpeg.exe"}, {"at": "YoutubeDownloader.Core/Downloading/FFmpeg.cs:136", "has": "entry.ExtractToFile(outputFilePath, true);"}]` |  |  |  |  |  |
| CI and release workflow | altro |  | Repository automation | Github Actions | GitHub Actions pipeline that builds the solution, checks CSharpier formatting, publishes self-contained binaries for 7 desktop RIDs, creates GitHub Releases on tags, uploads zipped assets, and notifies Discord. | .github/workflows/main.yml | `[{"at": ".github/workflows/main.yml:37", "has": "dotnet build"}, {"at": ".github/workflows/main.yml:83", "has": "dotnet publish YoutubeDownloader"}]` |  |  |  |  |  |
| Dependency update settings | altro |  | Repository automation |  | Monthly grouped Dependabot configuration for GitHub Actions and NuGet package updates. | .github/dependabot.yml | `[{"at": ".github/dependabot.yml:2", "has": "updates:"}, {"at": ".github/dependabot.yml:13", "has": "package-ecosystem: nuget"}]` |  |  |  |  |  |
| Release notes settings | altro |  | Repository automation |  | GitHub release-notes categorization rules excluding Dependabot commits and grouping Enhancements, Bugs, and Other changes. | .github/release.yml | `[{"at": ".github/release.yml:1", "has": "changelog:"}]` |  |  |  |  |  |
| DevContainer setup | altro |  | Development container |  | Containerized development workspace configuring the .NET base image, CSharpier, XFCE4 desktop-lite VNC server on port 6080, VS Code extensions, and ~/.vnc/xstartup. | .devcontainer/devcontainer.json, .devcontainer/devcontainer-lock.json, .devcontainer/onCreateCommand.sh | `[{"at": ".devcontainer/devcontainer.json:24", "has": "onCreateCommand"}, {"at": ".devcontainer/onCreateCommand.sh:8", "has": "cat > \"$HOME/.vnc/xstartup\""}]` |  |  |  |  |  |
| User | attore | external |  |  | Person using the desktop application to query, download, tag, and manage YouTube media files. |  | `[{"at": "YoutubeDownloader/Views/Components/DashboardView.axaml:48", "has": "ProcessQueryCommand"}]` | YoutubeDownloader/Views/Components/DashboardView.axaml:25, YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml:81 |  |  |  |  |
| Developer | attore | external |  |  | Contributor building, formatting, developing in the DevContainer, or tagging releases of the project. |  | `[{"at": "Contributing.md:5", "has": "DevContainers"}]` | Contributing.md:5, .github/workflows/main.yml:5 |  |  |  |  |
| Windows PC | dispositivo | external |  |  | Windows desktop machine (x64, x86, arm64) hosting the Avalonia GUI, Edge WebView2, Explorer file reveal, Win32 fatal MessageBox, Windows Registry MachineGuid/PATH, and Onova auto-updates. |  | `[{"at": ".github/workflows/main.yml:57", "has": "win-arm64"}, {"at": "YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:40", "has": "WindowsWebView2EnvironmentRequestedEventArgs"}]` | .github/workflows/main.yml:57, YoutubeDownloader/app.manifest:7, YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:40, YoutubeDownloader/Services/UpdateService.cs:13 |  |  |  |  |
| Linux PC | dispositivo | external |  |  | Linux desktop machine (x64, arm64) hosting the Avalonia GUI, GTK3/WebKitGTK4.1 WebView, and /etc/machine-id. |  | `[{"at": ".github/workflows/main.yml:60", "has": "linux-arm64"}, {"at": "YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:46", "has": "GtkWebViewEnvironmentRequestedEventArgs"}]` | .github/workflows/main.yml:60, YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:46, YoutubeDownloader/Utils/Extensions/EnvironmentExtensions.cs:31 |  |  |  |  |
| macOS PC | dispositivo | external |  |  | macOS desktop machine (x64, arm64) running the packaged YoutubeDownloader.app bundle and Apple WKWebView. |  | `[{"at": ".github/workflows/main.yml:64", "has": "osx-arm64"}, {"at": "YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:43", "has": "AppleWKWebViewEnvironmentRequestedEventArgs"}]` | .github/workflows/main.yml:64, YoutubeDownloader/YoutubeDownloader.csproj:14, YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:43 |  |  |  |  |
| Youtube | servizio o API | external |  |  | YouTube platform and thumbnail CDN (i.ytimg.com) queried for metadata, streams, closed captions, thumbnails, and authenticated session cookies. |  | `[{"at": "YoutubeDownloader.Core/Resolving/QueryResolver.cs:18", "has": "new(Http.Client, initialCookies"}, {"at": "YoutubeDownloader.Core/Tagging/MediaTagInjector.cs:77", "has": "https://i.ytimg.com/vi/"}]` | YoutubeDownloader.Core/Resolving/QueryResolver.cs:18, YoutubeDownloader.Core/Downloading/VideoDownloader.cs:18, YoutubeDownloader.Core/Tagging/MediaTagInjector.cs:77, YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:14 | youtube | piattaforma di integrazione | source of videos, playlists, channels, search results, media streams, subtitles, and thumbnails | HTTPS requests via YoutubeExplode, direct thumbnail downloads, and embedded WebView redirect |
| Google Accounts | autenticazione | external |  |  | Google sign-in page loaded inside the private NativeWebView that authenticates the user and redirects to www.youtube.com. |  | `[{"at": "YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:16", "has": "accounts.google.com/ServiceLogin"}]` | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:16 | google | provider | identity provider for optional YouTube account sign-in | embedded NativeWebView navigation to accounts.google.com/ServiceLogin |
| MusicBrainz | servizio o API | external |  |  | Public MusicBrainz web service queried (throttled to 4 req/s) to match video titles to artist, sort name, title, and album metadata. |  | `[{"at": "YoutubeDownloader.Core/Tagging/MusicBrainzClient.cs:23", "has": "https://musicbrainz.org/ws/2/recording/"}]` | YoutubeDownloader.Core/Tagging/MusicBrainzClient.cs:23 | musicbrainz | piattaforma di integrazione | music recording metadata source for downloaded media tagging | rate-limited HTTPS GET requests to /ws/2/recording/ |
| GitHub | servizio o API | external |  |  | GitHub platform serving Tyrrrz/YoutubeDownloader updates for Onova, Tyrrrz/FFmpegBin archives for FFmpeg auto-download, release pages, and CI release publishing. |  | `[{"at": "YoutubeDownloader.Core/Downloading/FFmpeg.cs:110", "has": "https://github.com/Tyrrrz/FFmpegBin/releases/download/"}, {"at": "YoutubeDownloader/Services/UpdateService.cs:15", "has": "new GithubPackageResolver("}]` | YoutubeDownloader/Services/UpdateService.cs:15, YoutubeDownloader.Core/Downloading/FFmpeg.cs:110, YoutubeDownloader/Program.cs:20, .github/workflows/main.yml:133 | github | provider | host for application releases, FFmpeg binary releases, and repository pull requests | HTTPS downloads from GitHub Releases, browser links, and gh CLI release API calls |
| Github Actions | servizio o API | external |  |  | Executes formatting checks, 7-target self-contained builds, release publishing, and Discord webhook notifications. |  | `[{"at": ".github/workflows/main.yml:21", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/main.yml:1 | github.actions | provider | CI/CD workflow runner and build artifact host | workflow YAML executed on push, pull request, tag, and manual dispatch |
| Discord | servizio o API | external |  |  | Receives automated release announcements via DISCORD_WEBHOOK after tagged release assets finish uploading. |  | `[{"at": ".github/workflows/main.yml:204", "has": "secrets.DISCORD_WEBHOOK"}]` | .github/workflows/main.yml:204 | discord | provider | release announcement notification channel | HTTPS POST webhook call from the release workflow |
| NuGet | servizio o API | external |  |  | nuget.org v3 package feed used to restore dependencies for YoutubeDownloader and YoutubeDownloader.Core. |  | `[{"at": "NuGet.config:5", "has": "https://api.nuget.org/v3/index.json"}]` | NuGet.config:5, .github/dependabot.yml:13 | nuget | provider | .NET package registry | HTTPS package restore configured in NuGet.config |
| Dependabot | servizio o API | external |  |  | GitHub bot proposing grouped monthly updates for NuGet packages and GitHub Actions. |  | `[{"at": ".github/dependabot.yml:2", "has": "updates:"}]` | .github/dependabot.yml:1 | dependabot | provider | automated monthly dependency updates | repository configuration file read by GitHub Dependabot |
| tyrrrz.me | servizio o API | external |  |  | Author website opened when the user clicks Learn More in the first-run Ukraine support notice. |  | `[{"at": "YoutubeDownloader/ViewModels/MainViewModel.cs:44", "has": "https://tyrrrz.me/ukraine?source=youtubedownloader"}]` | YoutubeDownloader/ViewModels/MainViewModel.cs:44 |  | provider | author information page linked from the startup Ukraine support dialog | external URL opened in the default browser via shell execute |
| Microsoft Artifact Registry | altro | external |  |  | mcr.microsoft.com hosting the base .NET devcontainer image. |  | `[{"at": ".devcontainer/devcontainer.json:2", "has": "mcr.microsoft.com/devcontainers/dotnet"}]` | .devcontainer/devcontainer.json:2 |  | provider | container image registry for the .NET devcontainer base image | OCI image pull at devcontainer creation |
| GitHub Container Registry | altro | external |  |  | ghcr.io serving the CSharpier, desktop-lite VNC, and apt-get-packages devcontainer features. |  | `[{"at": ".devcontainer/devcontainer.json:4", "has": "ghcr.io/nikiforovall/devcontainer-features/dotnet-csharpier"}]` | .devcontainer/devcontainer.json:4, .devcontainer/devcontainer-lock.json:3 |  | provider | OCI registry for devcontainer features | feature pulls locked in devcontainer-lock.json at devcontainer creation |

## 4. Flows

### YouTube account sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Dashboard, Authentication dialog, Google Accounts, Youtube, Settings service, User settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dashboard | Authentication toolbar button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings | YouTube authentication cookies stored for subsequent queries and downloads |
| shown value | Authentication dialog | authenticated confirmation view with Log out button |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Dashboard | click on Authentication toolbar button | attiva | YoutubeDownloader/Views/Components/DashboardView.axaml:69 | ShowAuthSetupCommand |
| 2 | Dashboard | Authentication dialog | opens Authentication dialog | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:146 | GetAuthSetupViewModel() |
| 3 | Authentication dialog | Google Accounts | loads ServiceLogin URL continuing to YouTube in private NativeWebView | chiama | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:21 | WebBrowser.Source = LoginPageUri; |
| 4 | User | Google Accounts | Google account credentials in embedded WebView | attiva | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml:81 | <NativeWebView |
| 5 | Google Accounts | Youtube | post-login redirect to www.youtube.com | chiama | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:16 | accounts.google.com/ServiceLogin |
| 6 | Youtube | Authentication dialog | YouTube session cookies captured from WebView cookie manager | trasferisce | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:80 | cookieManager.GetCookiesAsync() |
| 7 | Authentication dialog | Settings service | applicable YouTube cookies | scrive | YoutubeDownloader/ViewModels/Dialogs/AuthSetupViewModel.cs:40 | _settingsService.LastAuthCookies = value; |
| 8 | Settings service | User settings | LastAuthCookies updated in memory | scrive | YoutubeDownloader/Services/SettingsService.cs:55 | LastAuthCookies |
| 9 | User settings | Authentication dialog | non-expired __SECURE cookies checked for login state | legge | YoutubeDownloader/ViewModels/Dialogs/AuthSetupViewModel.cs:51 | Cookies.Where( |

### YouTube account sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Authentication dialog, Settings service, User settings, Google Accounts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authentication dialog | Log out button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings | YouTube authentication cookies cleared |
| shown value | Authentication dialog | Google sign-in WebView shown again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Authentication dialog | click on Log out button | attiva | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml:61 | LogOutButton_OnClick |
| 2 | Authentication dialog | Settings service | clears stored cookies to null | scrive | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:25 | DataContext.Cookies = null; |
| 3 | Settings service | User settings | clears LastAuthCookies | scrive | YoutubeDownloader/Services/SettingsService.cs:55 | LastAuthCookies |
| 4 | Authentication dialog | Google Accounts | navigates WebView back to Google login page and deletes WebView cookies | chiama | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:26 | NavigateToLoginPage(); |

### Single video download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Dashboard, User settings, Query resolver, Youtube, Video downloader, Single video download dialog, Settings service, Local FFmpeg binary, Output media files, Media tag injector, MusicBrainz |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dashboard | Query box submission (Enter or Process query button) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Output media files | downloaded, muxed, and tagged media file on disk |
| shown value | Dashboard | download row progress and Done status |
| state change | User settings | LastContainer updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Dashboard | single video URL or ID submitted via Enter or arrow button | attiva | YoutubeDownloader/Views/Components/DashboardView.axaml:48 | ProcessQueryCommand |
| 2 | User settings | Dashboard | auth cookies, stream/subtitle/tag flags, FFmpeg path, and parallel limit | legge | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:245 | new QueryResolver(_settingsService.LastAuthCookies) |
| 3 | Dashboard | Query resolver | query string and optional auth cookies | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:259 | resolver.ResolveAsync(query) |
| 4 | Query resolver | Youtube | video metadata lookup | chiama | YoutubeDownloader.Core/Resolving/QueryResolver.cs:50 | _youtube.Videos.GetAsync( |
| 5 | Dashboard | Video downloader | request for available stream download options | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:285 | downloader.GetDownloadOptionsAsync( |
| 6 | Video downloader | Youtube | stream manifest request | chiama | YoutubeDownloader.Core/Downloading/VideoDownloader.cs:26 | _youtube.Videos.Streams.GetManifestAsync( |
| 7 | Dashboard | Single video download dialog | resolved video and download options | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:291 | GetDownloadSingleSetupViewModel( |
| 8 | User settings | Single video download dialog | last container and filename template | legge | YoutubeDownloader/ViewModels/Dialogs/DownloadSingleSetupViewModel.cs:42 | settingsService.LastContainer |
| 9 | Youtube | Single video download dialog | highest-resolution video thumbnail preview | legge | YoutubeDownloader/Views/Dialogs/DownloadSingleSetupView.axaml:73 | VideoToHighestQualityThumbnailUrlStringConverter |
| 10 | User | Single video download dialog | chosen format and save file path confirmation | attiva | YoutubeDownloader/Views/Dialogs/DownloadSingleSetupView.axaml:140 | Command="{Binding ConfirmCommand}" |
| 11 | Single video download dialog | Output media files | empty placeholder file reserving destination path | scrive | YoutubeDownloader/ViewModels/Dialogs/DownloadSingleSetupViewModel.cs:78 | File.WriteAllBytesAsync(filePath, []); |
| 12 | Single video download dialog | Settings service | chosen output container | scrive | YoutubeDownloader/ViewModels/Dialogs/DownloadSingleSetupViewModel.cs:80 | settingsService.LastContainer = container; |
| 13 | Settings service | User settings | LastContainer updated | scrive | YoutubeDownloader/Services/SettingsService.cs:59 | LastContainer |
| 14 | Single video download dialog | Dashboard | configured download entry for queue execution | trasferisce | YoutubeDownloader/ViewModels/Dialogs/DownloadSingleSetupViewModel.cs:82 | Close(viewModelManager.GetDownloadViewModel( |
| 15 | Youtube | Dashboard | low-resolution thumbnail displayed in the downloads table row | legge | YoutubeDownloader/Views/Components/DashboardView.axaml:167 | VideoToLowestQualityThumbnailUrlStringConverter |
| 16 | Dashboard | Video downloader | video, selected stream option, subtitle flag, and output path | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:176 | downloader.DownloadVideoAsync( |
| 17 | Video downloader | Youtube | closed-caption manifest and media stream downloads | chiama | YoutubeDownloader.Core/Downloading/VideoDownloader.cs:61 | _youtube.Videos.ClosedCaptions.GetManifestAsync( |
| 18 | Local FFmpeg binary | Video downloader | FFmpeg CLI executable path for muxing | legge | YoutubeDownloader.Core/Downloading/VideoDownloader.cs:77 | .SetFFmpegPath( |
| 19 | Video downloader | Output media files | muxed video or audio file written to disk | scrive | YoutubeDownloader.Core/Downloading/VideoDownloader.cs:73 | _youtube.Videos.DownloadAsync( |
| 20 | Dashboard | Media tag injector | output file path and video metadata for optional tagging | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:190 | tagInjector.InjectTagsAsync( |
| 21 | Media tag injector | MusicBrainz | recording search query by video title | chiama | YoutubeDownloader.Core/Tagging/MusicBrainzClient.cs:31 | Http.Client.GetJsonAsync(url |
| 22 | Youtube | Media tag injector | JPEG cover thumbnail image bytes | legge | YoutubeDownloader.Core/Tagging/MediaTagInjector.cs:80 | Http.Client.GetByteArrayAsync(thumbnailUrl |
| 23 | Media tag injector | Output media files | embedded metadata tags and cover art saved to file | scrive | YoutubeDownloader.Core/Tagging/MediaFile.cs:27 | file.Save(); |

### Multiple videos download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Dashboard, User settings, Query resolver, Youtube, Multiple videos download dialog, Output media files, Settings service, Video downloader, Local FFmpeg binary, Media tag injector, MusicBrainz |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dashboard | Query box submission returning multiple videos |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Output media files | batch of downloaded and tagged media files written to target folder |
| shown value | Dashboard | per-video download rows with live progress and completion states |
| state change | User settings | LastContainer and LastVideoQualityPreference updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Dashboard | playlist, channel, search, or multi-line query submitted | attiva | YoutubeDownloader/Views/Components/DashboardView.axaml:48 | ProcessQueryCommand |
| 2 | User settings | Dashboard | auth cookies, concurrency limit, and download preferences | legge | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:245 | new QueryResolver(_settingsService.LastAuthCookies) |
| 3 | Dashboard | Query resolver | each query line resolved and aggregated | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:259 | resolver.ResolveAsync(query) |
| 4 | Query resolver | Youtube | playlist videos, channel uploads, or search results request | chiama | YoutubeDownloader.Core/Resolving/QueryResolver.cs:37 | _youtube.Playlists.GetVideosAsync( |
| 5 | Dashboard | Multiple videos download dialog | title, aggregated videos list, and pre-selection flag | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:305 | GetDownloadMultipleSetupViewModel( |
| 6 | User settings | Multiple videos download dialog | last container, quality preference, filename template, and skip-existing setting | legge | YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs:56 | settingsService.LastContainer |
| 7 | Youtube | Multiple videos download dialog | low-resolution video thumbnails loaded asynchronously | legge | YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml:72 | VideoToLowestQualityThumbnailUrlStringConverter |
| 8 | User | Multiple videos download dialog | selected videos, container, video quality, and destination directory | attiva | YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml:171 | Command="{Binding ConfirmCommand}" |
| 9 | Output media files | Multiple videos download dialog | file existence check for skipping or ensuring unique paths | legge | YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs:104 | File.Exists(baseFilePath) |
| 10 | Multiple videos download dialog | Output media files | placeholder files reserving output paths for selected videos | scrive | YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs:111 | File.WriteAllBytesAsync(filePath, []); |
| 11 | Multiple videos download dialog | Settings service | chosen container and video quality preference | scrive | YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs:122 | settingsService.LastContainer = SelectedContainer; |
| 12 | Settings service | User settings | LastContainer and LastVideoQualityPreference updated | scrive | YoutubeDownloader/Services/SettingsService.cs:62 | LastVideoQualityPreference |
| 13 | Multiple videos download dialog | Dashboard | batch of configured DownloadViewModels enqueued | trasferisce | YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs:125 | Close(downloads); |
| 14 | Youtube | Dashboard | low-resolution thumbnails displayed in the downloads table rows | legge | YoutubeDownloader/Views/Components/DashboardView.axaml:167 | VideoToLowestQualityThumbnailUrlStringConverter |
| 15 | Dashboard | Video downloader | best stream option lookup and download per queued video | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:169 | GetBestDownloadOptionAsync( |
| 16 | Video downloader | Youtube | stream and closed-caption manifest fetches and stream downloads | chiama | YoutubeDownloader.Core/Downloading/VideoDownloader.cs:26 | _youtube.Videos.Streams.GetManifestAsync( |
| 17 | Local FFmpeg binary | Video downloader | FFmpeg executable path for muxing | legge | YoutubeDownloader.Core/Downloading/VideoDownloader.cs:77 | .SetFFmpegPath( |
| 18 | Video downloader | Output media files | muxed media files written into destination folder | scrive | YoutubeDownloader.Core/Downloading/VideoDownloader.cs:73 | _youtube.Videos.DownloadAsync( |
| 19 | Dashboard | Media tag injector | optional metadata tagging for each downloaded file | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:190 | tagInjector.InjectTagsAsync( |
| 20 | Media tag injector | MusicBrainz | recording metadata query by video title | chiama | YoutubeDownloader.Core/Tagging/MusicBrainzClient.cs:31 | Http.Client.GetJsonAsync(url |
| 21 | Youtube | Media tag injector | JPEG thumbnail image bytes | legge | YoutubeDownloader.Core/Tagging/MediaTagInjector.cs:80 | Http.Client.GetByteArrayAsync(thumbnailUrl |
| 22 | Media tag injector | Output media files | tags and cover art saved into each file | scrive | YoutubeDownloader.Core/Tagging/MediaFile.cs:27 | file.Save(); |

### Download cancellation and restart

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Dashboard, Output media files, Video downloader |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dashboard | Per-download Cancel/Restart buttons and DataGrid context menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Output media files | partial files removed on cancel/failure or overwritten on restart |
| shown value | Dashboard | download queue updated with Canceled, removed, or restarted rows |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Dashboard | click on Cancel, Restart, or queue context-menu item | attiva | YoutubeDownloader/Views/Components/DashboardView.axaml:367 | CancelCommand |
| 2 | Dashboard | Output media files | deletes incomplete file after cancellation or failure | scrive | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:210 | File.Delete(download.FilePath); |
| 3 | Dashboard | Video downloader | re-enqueues restarted download with original option or preference | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:403 | EnqueueDownload(newDownload, position); |
| 4 | Video downloader | Output media files | writes restarted output media file | scrive | YoutubeDownloader.Core/Downloading/VideoDownloader.cs:73 | _youtube.Videos.DownloadAsync( |

### Downloaded file playback and reveal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Dashboard, Output media files, Windows PC, Linux PC, macOS PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dashboard | Play and Show file row buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Windows PC | file selected in Explorer or opened in default player |
| state change | Linux PC | file opened in default player |
| state change | macOS PC | file opened in default player |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Dashboard | click on Play or Show file button of a completed download | attiva | YoutubeDownloader/Views/Components/DashboardView.axaml:351 | OpenFileCommand |
| 2 | Output media files | Dashboard | completed output file path | legge | YoutubeDownloader/ViewModels/Components/DownloadViewModel.cs:127 | Process.StartShellExecute(FilePath); |
| 3 | Dashboard | Windows PC | launches Windows Explorer /select or default OS media player | chiama | YoutubeDownloader/ViewModels/Components/DownloadViewModel.cs:107 | Process.Start("explorer" |
| 4 | Dashboard | Linux PC | opens downloaded media file with default desktop handler | chiama | YoutubeDownloader/ViewModels/Components/DownloadViewModel.cs:127 | Process.StartShellExecute(FilePath); |
| 5 | Dashboard | macOS PC | opens downloaded media file with default desktop handler | chiama | YoutubeDownloader/ViewModels/Components/DownloadViewModel.cs:127 | Process.StartShellExecute(FilePath); |

### Query error and empty result notice

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Dashboard, Query resolver, Youtube, Message dialog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dashboard | Query submission producing empty results or an error |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Message dialog | Nothing found or Error modal message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Dashboard | query yielding no videos or failing with an exception | attiva | YoutubeDownloader/Views/Components/DashboardView.axaml:48 | ProcessQueryCommand |
| 2 | Dashboard | Query resolver | query resolution call | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:259 | resolver.ResolveAsync(query) |
| 3 | Query resolver | Youtube | search or metadata lookup | chiama | YoutubeDownloader.Core/Resolving/QueryResolver.cs:104 | .Search.GetVideosAsync( |
| 4 | Dashboard | Message dialog | opens Nothing found or Error modal dialog | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:326 | _dialogManager.ShowDialogAsync( |
| 5 | Message dialog | User | empty-result or exception error text | trasferisce | YoutubeDownloader/Views/Dialogs/MessageBoxView.axaml:33 | Text="{Binding Message}" |

### Preferences configuration and persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Dashboard, Settings dialog, User settings, Settings service, Application host, Machine ID store, Main window, Settings file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dashboard | Settings toolbar button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Settings file | Settings.dat written on disk |
| shown value | Application host | updated Material theme and localized UI text |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Dashboard | click on Settings toolbar button | attiva | YoutubeDownloader/Views/Components/DashboardView.axaml:83 | ShowSettingsCommand |
| 2 | Dashboard | Settings dialog | opens Settings dialog | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:152 | GetSettingsViewModel() |
| 3 | User settings | Settings dialog | current theme, language, FFmpeg path, and download settings | legge | YoutubeDownloader/ViewModels/Dialogs/SettingsViewModel.cs:39 | get => _settingsService.Theme; |
| 4 | User | Settings dialog | edited preferences or browsed FFmpeg path | attiva | YoutubeDownloader/Views/Dialogs/SettingsView.axaml:145 | BrowseFFmpegFilePathCommand |
| 5 | Settings dialog | Settings service | updated preference values | scrive | YoutubeDownloader/ViewModels/Dialogs/SettingsViewModel.cs:40 | set => _settingsService.Theme = value; |
| 6 | Settings service | User settings | updates in-memory preference fields | scrive | YoutubeDownloader/Services/SettingsService.cs:21 | ThemeVariant Theme |
| 7 | Settings service | Application host | property-change notifications re-applying Material theme and localization | chiama | YoutubeDownloader/App.axaml.cs:60 | _settingsService.WatchProperty( |
| 8 | Main window | Settings service | triggers settings save on window disposal | chiama | YoutubeDownloader/ViewModels/MainViewModel.cs:115 | settingsService.Save(); |
| 9 | Machine ID store | Settings service | OS machine ID used to derive AES-GCM key for auth cookies | legge | YoutubeDownloader/Services/SettingsService.AuthCookiesEncryptionConverter.cs:19 | Environment.TryGetMachineId() |
| 10 | Settings service | Settings file | JSON settings with optionally encrypted LastAuthCookies | scrive | YoutubeDownloader/Services/SettingsService.cs:72 | base.Save(); |

### Media metadata tagging

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | User settings, Dashboard, Media tag injector, Output media files, MusicBrainz, Youtube |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Dashboard | Post-download tagging step inside EnqueueDownload |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Output media files | media tags and embedded JPEG cover art persisted in file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User settings | Dashboard | ShouldInjectTags flag | legge | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:186 | _settingsService.ShouldInjectTags |
| 2 | Dashboard | Media tag injector | output file path and downloaded video metadata | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:190 | tagInjector.InjectTagsAsync( |
| 3 | Output media files | Media tag injector | opens downloaded media file via TagLibSharp | legge | YoutubeDownloader.Core/Tagging/MediaFile.cs:35 | TagFile.Create(filePath) |
| 4 | Media tag injector | MusicBrainz | throttled GET recording search by video title | chiama | YoutubeDownloader.Core/Tagging/MusicBrainzClient.cs:31 | Http.Client.GetJsonAsync(url |
| 5 | MusicBrainz | Media tag injector | matching artist, sort name, recording title, and album | trasferisce | YoutubeDownloader.Core/Tagging/MusicBrainzClient.cs:68 | new MusicBrainzRecording( |
| 6 | Media tag injector | Youtube | HTTP GET for highest-area JPG thumbnail or i.ytimg.com fallback | chiama | YoutubeDownloader.Core/Tagging/MediaTagInjector.cs:80 | Http.Client.GetByteArrayAsync(thumbnailUrl |
| 7 | Youtube | Media tag injector | JPEG thumbnail image bytes | trasferisce | YoutubeDownloader.Core/Tagging/MediaTagInjector.cs:80 | Http.Client.GetByteArrayAsync(thumbnailUrl |
| 8 | Media tag injector | Output media files | writes description, comment, music tags, and cover picture | scrive | YoutubeDownloader.Core/Tagging/MediaFile.cs:27 | file.Save(); |

### FFmpeg verification and automatic download

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | Application host, Dashboard, User settings, FFmpeg manager, Local FFmpeg binary, Message dialog, User, Settings dialog, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Dashboard | DashboardViewModel.InitializeAsync on view load |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Local FFmpeg binary | ffmpeg executable installed in application directory |
| shown value | Dashboard | snackbar notification of FFmpeg download progress and completion |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application host | Dashboard | invokes DashboardViewModel.InitializeAsync on view load | chiama | YoutubeDownloader/Framework/ViewManager.cs:34 | viewModel.InitializeAsync() |
| 2 | User settings | Dashboard | checks custom FFmpegFilePath override | legge | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:87 | _settingsService.FFmpegFilePath |
| 3 | Dashboard | FFmpeg manager | probes for local FFmpeg binary | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:91 | FFmpeg.TryGetCliFilePath() |
| 4 | Local FFmpeg binary | FFmpeg manager | existence check across base dir, working dir, and PATH | legge | YoutubeDownloader.Core/Downloading/FFmpeg.cs:73 | .FirstOrDefault(File.Exists); |
| 5 | Dashboard | Message dialog | prompts user when FFmpeg is missing | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:103 | _dialogManager.ShowDialogAsync(dialog) |
| 6 | User | Message dialog | clicks DOWNLOAD or CLOSE | attiva | YoutubeDownloader/Views/Dialogs/MessageBoxView.axaml:42 | Command="{Binding CloseCommand}" |
| 7 | Dashboard | Settings dialog | opens Settings if user declines automatic download | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:105 | GetSettingsViewModel() |
| 8 | Dashboard | FFmpeg manager | starts FFmpeg download to AppContext.BaseDirectory | chiama | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:115 | FFmpeg.DownloadAsync( |
| 9 | FFmpeg manager | GitHub | HTTPS GET for OS/arch zip from Tyrrrz/FFmpegBin releases | chiama | YoutubeDownloader.Core/Downloading/FFmpeg.cs:123 | Http.Client.DownloadAsync( |
| 10 | GitHub | FFmpeg manager | FFmpeg zip archive stream | trasferisce | YoutubeDownloader.Core/Downloading/FFmpeg.cs:123 | Http.Client.DownloadAsync( |
| 11 | FFmpeg manager | Local FFmpeg binary | extracts ffmpeg executable and sets Unix execute bit | scrive | YoutubeDownloader.Core/Downloading/FFmpeg.cs:136 | entry.ExtractToFile(outputFilePath, true); |

### Application startup and notices

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | User, Application host, Settings service, Settings file, Machine ID store, User settings, Main window, Message dialog, tyrrrz.me, GitHub, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application host | Program.Main desktop launch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Main window | themed main desktop window ready for input |
| state change | Settings file | first-run notice flag persisted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Application host | starts YoutubeDownloader desktop process | attiva | YoutubeDownloader/Program.cs:28 | public static int Main |
| 2 | Application host | Settings service | loads persisted settings during framework initialization | chiama | YoutubeDownloader/App.axaml.cs:101 | _settingsService.Load(); |
| 3 | Settings file | Settings service | JSON settings from default or YOUTUBEDOWNLOADER_SETTINGS_PATH location | legge | YoutubeDownloader/StartOptions.cs:19 | YOUTUBEDOWNLOADER_SETTINGS_PATH |
| 4 | Machine ID store | Settings service | OS machine ID for decrypting LastAuthCookies | legge | YoutubeDownloader/Services/SettingsService.AuthCookiesEncryptionConverter.cs:19 | Environment.TryGetMachineId() |
| 5 | Settings service | User settings | hydrated settings and decrypted cookies | scrive | YoutubeDownloader/Services/SettingsService.cs:15 | SettingsBase(StartOptions.Current.SettingsPath |
| 6 | Application host | Main window | creates and binds MainView with MainViewModel | chiama | YoutubeDownloader/App.axaml.cs:109 | viewModelManager.GetMainViewModel() |
| 7 | User settings | Main window | IsUkraineSupportMessageEnabled flag checked before showing first-run notice | legge | YoutubeDownloader/ViewModels/MainViewModel.cs:29 | settingsService.IsUkraineSupportMessageEnabled |
| 8 | Main window | Message dialog | shows first-run Ukraine support message and unstable dev-build warning | chiama | YoutubeDownloader/ViewModels/MainViewModel.cs:43 | dialogManager.ShowDialogAsync(dialog) |
| 9 | Main window | Settings service | disables future Ukraine support notice and saves immediately | scrive | YoutubeDownloader/ViewModels/MainViewModel.cs:41 | settingsService.Save(); |
| 10 | Settings service | Settings file | persists updated IsUkraineSupportMessageEnabled flag to Settings.dat | scrive | YoutubeDownloader/Services/SettingsService.cs:72 | base.Save(); |
| 11 | Main window | tyrrrz.me | opens Ukraine support URL in default browser when Learn More is clicked | chiama | YoutubeDownloader/ViewModels/MainViewModel.cs:44 | https://tyrrrz.me/ukraine?source=youtubedownloader |
| 12 | Main window | GitHub | opens project releases URL in default browser when See Releases is clicked | chiama | YoutubeDownloader/ViewModels/MainViewModel.cs:64 | Process.StartShellExecute(Program.ProjectReleasesUrl); |
| 13 | Application host | Windows PC | shows Win32 MessageBox on unhandled fatal startup crash | chiama | YoutubeDownloader/Program.cs:40 | NativeMethods.Windows.MessageBox |

### Windows application auto-update

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Main window, Update service, User settings, GitHub, User, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main window | MainViewModel.InitializeAsync update check on Windows |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Windows PC | Onova updater installs newer application release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main window | Update service | checks for available release update on startup | chiama | YoutubeDownloader/ViewModels/MainViewModel.cs:71 | updateService.CheckForUpdatesAsync() |
| 2 | User settings | Update service | IsAutoUpdateEnabled preference | legge | YoutubeDownloader/Services/UpdateService.cs:37 | settingsService.IsAutoUpdateEnabled |
| 3 | Update service | GitHub | queries Tyrrrz/YoutubeDownloader releases and downloads Windows RID zip | chiama | YoutubeDownloader/Services/UpdateService.cs:40 | _updateManager.CheckForUpdatesAsync() |
| 4 | GitHub | Update service | latest release metadata and Windows zip package | trasferisce | YoutubeDownloader/Services/UpdateService.cs:54 | _updateManager.PrepareUpdateAsync( |
| 5 | Main window | User | snackbar notification with INSTALL NOW action | trasferisce | YoutubeDownloader/ViewModels/MainViewModel.cs:84 | snackbarManager.Notify( |
| 6 | User | Main window | clicks INSTALL NOW or closes application | attiva | YoutubeDownloader/ViewModels/MainViewModel.cs:89 | updateService.FinalizeUpdate(true); |
| 7 | Main window | Update service | finalizes prepared update on restart or exit | chiama | YoutubeDownloader/ViewModels/MainViewModel.cs:118 | updateService.FinalizeUpdate(false); |
| 8 | Update service | Windows PC | launches external Onova updater process to replace binaries | chiama | YoutubeDownloader/Services/UpdateService.cs:80 | _updateManager.LaunchUpdater( |

### CI build and format verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI and release workflow, NuGet, Core library, Desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release workflow | push to prime, tag push, pull request, or workflow_dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Actions | formatting verified and 7 platform publish artifacts uploaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push to prime, tag, pull request, or manual dispatch | attiva | .github/workflows/main.yml:5 | push: |
| 2 | Github Actions | CI and release workflow | runs format and pack matrix jobs across Ubuntu, Windows, and macOS runners | chiama | .github/workflows/main.yml:20 | format: |
| 3 | CI and release workflow | NuGet | restores NuGet packages from api.nuget.org | chiama | NuGet.config:5 | https://api.nuget.org/v3/index.json |
| 4 | CI and release workflow | Core library | Release build and CSharpier formatting verification | chiama | .github/workflows/main.yml:37 | dotnet build |
| 5 | CI and release workflow | Desktop app | self-contained dotnet publish for 7 desktop RIDs with EncryptionSalt | chiama | .github/workflows/main.yml:83 | dotnet publish YoutubeDownloader |
| 6 | CI and release workflow | Github Actions | uploads 7 platform binary artifacts | scrive | .github/workflows/main.yml:109 | actions/upload-artifact |

### Tagged release publication and Discord notification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI and release workflow, Release notes settings, GitHub, Discord |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release workflow | tag push after format and pack jobs succeed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | published GitHub Release with 7 zipped platform binaries |
| state change | Discord | release announcement posted to Discord channel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | git tag push | attiva | .github/workflows/main.yml:8 | tags: |
| 2 | Github Actions | CI and release workflow | runs release, deploy matrix, and notify jobs on tags | chiama | .github/workflows/main.yml:116 | github.ref_type == 'tag' |
| 3 | Release notes settings | GitHub | changelog categories and Dependabot exclusions used by --generate-notes | legge | .github/release.yml:1 | changelog: |
| 4 | CI and release workflow | GitHub | creates GitHub Release with generated notes and uploads 7 zipped RID assets | scrive | .github/workflows/main.yml:133 | gh release create |
| 5 | CI and release workflow | Discord | POST release announcement payload to DISCORD_WEBHOOK | chiama | .github/workflows/main.yml:204 | secrets.DISCORD_WEBHOOK |

### DevContainer environment setup

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, DevContainer setup, Microsoft Artifact Registry, GitHub Container Registry, Linux PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | DevContainer setup | DevContainer creation running .devcontainer/onCreateCommand.sh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Linux PC | containerized Linux desktop ready with .NET SDK, CSharpier, and VNC on port 6080 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | DevContainer setup | opens repository in VS Code DevContainers | attiva | Contributing.md:5 | DevContainers |
| 2 | DevContainer setup | Microsoft Artifact Registry | pulls .NET devcontainer base image | chiama | .devcontainer/devcontainer.json:2 | mcr.microsoft.com/devcontainers/dotnet |
| 3 | DevContainer setup | GitHub Container Registry | pulls CSharpier, desktop-lite VNC, and apt-get-packages features | chiama | .devcontainer/devcontainer.json:4 | ghcr.io/nikiforovall/devcontainer-features/dotnet-csharpier |
| 4 | DevContainer setup | Linux PC | writes ~/.vnc/xstartup to launch XFCE4 desktop on port 6080 | scrive | .devcontainer/onCreateCommand.sh:8 | cat > "$HOME/.vnc/xstartup" |

### Monthly dependency updates

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Dependency update settings, Dependabot, NuGet, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependency update settings | Monthly Dependabot schedule |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | grouped dependency update pull requests created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependency update settings | Dependabot | monthly grouped update rules for github-actions and nuget | legge | .github/dependabot.yml:2 | updates: |
| 2 | Dependabot | NuGet | checks for newer NuGet package versions | chiama | .github/dependabot.yml:13 | package-ecosystem: nuget |
| 3 | Dependabot | GitHub | opens grouped dependency update pull requests | scrive | .github/dependabot.yml:10 | actions: |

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
| dotnet-project | YoutubeDownloader | YoutubeDownloader/YoutubeDownloader.csproj |
| dotnet-project | YoutubeDownloader.Core | YoutubeDownloader.Core/YoutubeDownloader.Core.csproj |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| YoutubeDownloader | desktop | YoutubeDownloader | dotnet | YoutubeDownloader/YoutubeDownloader.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "Directory.Build.props"}]` | dotnet, csharp, avalonia, avalonia-desktop, avalonia-datagrid, avalonia-webview, material-avalonia, material-avalonia-datagrid, material-icons-avalonia, dialoghost-avalonia, asyncimageloader-avalonia, communitytoolkit-mvvm, microsoft-extensions-dependencyinjection, cogwheel, onova, markdig, gress, powerkit, deorcify, macbundle, thisassembly, csharpier, nuget, github-actions, devcontainers | yes | Avalonia desktop application that downloads videos, playlists and channels from YouTube, with sign-in, FFmpeg muxing and auto-update. |
| YoutubeDownloader.Core | library | YoutubeDownloader.Core | dotnet | YoutubeDownloader.Core/YoutubeDownloader.Core.csproj |  | csharp | `[{"tool": "dotnet", "version": "11.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net11.0", "declared_in": "Directory.Build.props"}]` | dotnet, csharp, youtubeexplode, youtubeexplode-converter, ffmpeg, taglibsharp, musicbrainz, gress, powerkit, powerkit-json, csharpier, nuget | no | Class library that resolves YouTube queries, downloads and converts videos and tags the files with metadata. |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| project_reference | YoutubeDownloader | YoutubeDownloader.Core | YoutubeDownloader/YoutubeDownloader.csproj:56 |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | YoutubeDownloader.Core/YoutubeDownloader.Core.csproj:8, YoutubeDownloader.Core/Resolving/QueryResolver.cs:18, YoutubeDownloader.Core/Downloading/VideoDownloader.cs:18, YoutubeDownloader.Core/Tagging/MediaTagInjector.cs:77, YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:14 | youtube | YoutubeDownloader.Core/Resolving/QueryResolver.cs::QueryResolver.ResolveAsync, YoutubeDownloader.Core/Downloading/VideoDownloader.cs::VideoDownloader.GetDownloadOptionsAsync, YoutubeDownloader.Core/Downloading/VideoDownloader.cs::VideoDownloader.DownloadVideoAsync, YoutubeDownloader.Core/Tagging/MediaTagInjector.cs::MediaTagInjector.InjectThumbnailAsync, YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs::AuthSetupView.WebBrowser_OnNavigationStarted, YoutubeDownloader/Views/Components/DashboardView.axaml:167, YoutubeDownloader/Views/Dialogs/DownloadSingleSetupView.axaml:73, YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml:72 |  |
| Google Accounts | autenticazione | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:16 | google | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs::AuthSetupView.NavigateToLoginPage, YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs::AuthSetupView.WebBrowser_OnNavigationStarted | https://accounts.google.com/ServiceLogin |
|  | servizio o API | YoutubeDownloader.Core/Tagging/MusicBrainzClient.cs:23 | musicbrainz | YoutubeDownloader.Core/Tagging/MusicBrainzClient.cs::MusicBrainzClient.SearchRecordingsAsync, YoutubeDownloader.Core/Tagging/MediaTagInjector.cs::MediaTagInjector.InjectMusicMetadataAsync | https://musicbrainz.org/ws/2/recording/ |
|  | servizio o API | YoutubeDownloader/Services/UpdateService.cs:15, YoutubeDownloader.Core/Downloading/FFmpeg.cs:110, YoutubeDownloader/Program.cs:20, .github/workflows/main.yml:133 | github | YoutubeDownloader/Services/UpdateService.cs::UpdateService.CheckForUpdatesAsync, YoutubeDownloader/Services/UpdateService.cs::UpdateService.PrepareUpdateAsync, YoutubeDownloader.Core/Downloading/FFmpeg.cs::FFmpeg.DownloadAsync, YoutubeDownloader/ViewModels/MainViewModel.cs::MainViewModel.ShowDevelopmentBuildMessageAsync, .github/workflows/main.yml:133, .github/workflows/main.yml:188 | https://github.com |
|  | servizio o API | .github/workflows/main.yml:1 | github.actions | .github/workflows/main.yml |  |
|  | servizio o API | .github/workflows/main.yml:204 | discord | .github/workflows/main.yml:202 |  |
|  | servizio o API | NuGet.config:5, .github/dependabot.yml:13 | nuget | NuGet.config:5, .github/workflows/main.yml:37, .github/workflows/main.yml:83 | https://api.nuget.org/v3/index.json |
|  | servizio o API | .github/dependabot.yml:1 | dependabot | .github/dependabot.yml |  |
| tyrrrz.me | servizio o API | YoutubeDownloader/ViewModels/MainViewModel.cs:44 |  | YoutubeDownloader/ViewModels/MainViewModel.cs::MainViewModel.ShowUkraineSupportMessageAsync | https://tyrrrz.me/ukraine?source=youtubedownloader |
| Microsoft Artifact Registry | altro | .devcontainer/devcontainer.json:2 |  | .devcontainer/devcontainer.json:2 | https://mcr.microsoft.com |
| GitHub Container Registry | altro | .devcontainer/devcontainer.json:4, .devcontainer/devcontainer-lock.json:3 |  | .devcontainer/devcontainer.json:4, .devcontainer/devcontainer.json:5, .devcontainer/devcontainer.json:8 | https://ghcr.io |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| YoutubeDownloader | YoutubeDownloader/Program.cs::Program.Main | YoutubeDownloader/Program.cs:28 | Desktop application STAThread entry point launching Avalonia classic desktop lifetime |
| YoutubeDownloader | YoutubeDownloader/App.axaml.cs::App.OnFrameworkInitializationCompleted | YoutubeDownloader/App.axaml.cs:98 | Loads SettingsService, binds MainView/MainViewModel as desktop.MainWindow, registers Exit disposal, initializes theme |

### view

| module | template | title | rendered_by | at | viewmodel |
| --- | --- | --- | --- | --- | --- |
| YoutubeDownloader | YoutubeDownloader/Views/MainView.axaml | {Program.Name} v{Program.VersionString} | YoutubeDownloader/Framework/ViewManager.cs::ViewManager.TryCreateView | YoutubeDownloader/Framework/ViewManager.cs:17 | YoutubeDownloader/ViewModels/MainViewModel.cs::MainViewModel |
| YoutubeDownloader | YoutubeDownloader/Views/Components/DashboardView.axaml | Dashboard | YoutubeDownloader/Framework/ViewManager.cs::ViewManager.TryCreateView | YoutubeDownloader/Framework/ViewManager.cs:18 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel |
| YoutubeDownloader | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml | Authentication | YoutubeDownloader/Framework/ViewManager.cs::ViewManager.TryCreateView | YoutubeDownloader/Framework/ViewManager.cs:19 | YoutubeDownloader/ViewModels/Dialogs/AuthSetupViewModel.cs::AuthSetupViewModel |
| YoutubeDownloader | YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml | {QueryResult.Title} | YoutubeDownloader/Framework/ViewManager.cs::ViewManager.TryCreateView | YoutubeDownloader/Framework/ViewManager.cs:20 | YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs::DownloadMultipleSetupViewModel |
| YoutubeDownloader | YoutubeDownloader/Views/Dialogs/DownloadSingleSetupView.axaml | {Video.Title} | YoutubeDownloader/Framework/ViewManager.cs::ViewManager.TryCreateView | YoutubeDownloader/Framework/ViewManager.cs:21 | YoutubeDownloader/ViewModels/Dialogs/DownloadSingleSetupViewModel.cs::DownloadSingleSetupViewModel |
| YoutubeDownloader | YoutubeDownloader/Views/Dialogs/MessageBoxView.axaml | {Title} | YoutubeDownloader/Framework/ViewManager.cs::ViewManager.TryCreateView | YoutubeDownloader/Framework/ViewManager.cs:22 | YoutubeDownloader/ViewModels/Dialogs/MessageBoxViewModel.cs::MessageBoxViewModel |
| YoutubeDownloader | YoutubeDownloader/Views/Dialogs/SettingsView.axaml | Settings | YoutubeDownloader/Framework/ViewManager.cs::ViewManager.TryCreateView | YoutubeDownloader/Framework/ViewManager.cs:23 | YoutubeDownloader/ViewModels/Dialogs/SettingsViewModel.cs::SettingsViewModel |

### action

| module | label | in | at | handler | does |
| --- | --- | --- | --- | --- | --- |
| YoutubeDownloader | Process query (Enter) | YoutubeDownloader/Views/Components/DashboardView.axaml | YoutubeDownloader/Views/Components/DashboardView.axaml:48 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.ProcessQueryAsync | Resolves YouTube URLs/search queries and opens single or multiple download setup dialog |
| YoutubeDownloader | Authentication | YoutubeDownloader/Views/Components/DashboardView.axaml | YoutubeDownloader/Views/Components/DashboardView.axaml:69 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.ShowAuthSetupAsync | Opens the Authentication dialog hosting the private Google/YouTube NativeWebView |
| YoutubeDownloader | Settings | YoutubeDownloader/Views/Components/DashboardView.axaml | YoutubeDownloader/Views/Components/DashboardView.axaml:83 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.ShowSettingsAsync | Opens the Settings dialog |
| YoutubeDownloader | Remove successful downloads | YoutubeDownloader/Views/Components/DashboardView.axaml | YoutubeDownloader/Views/Components/DashboardView.axaml:140 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.RemoveSuccessfulDownloads | Removes completed downloads from the dashboard queue |
| YoutubeDownloader | Remove inactive downloads | YoutubeDownloader/Views/Components/DashboardView.axaml | YoutubeDownloader/Views/Components/DashboardView.axaml:144 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.RemoveInactiveDownloads | Removes completed, failed, and canceled downloads from the dashboard queue |
| YoutubeDownloader | Restart failed downloads | YoutubeDownloader/Views/Components/DashboardView.axaml | YoutubeDownloader/Views/Components/DashboardView.axaml:149 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.RestartFailedDownloads | Re-enqueues every failed download in place |
| YoutubeDownloader | Cancel all downloads | YoutubeDownloader/Views/Components/DashboardView.axaml | YoutubeDownloader/Views/Components/DashboardView.axaml:154 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.CancelAllDownloads | Cancels every enqueued or active download |
| YoutubeDownloader | Copy error message (click on Failed status) | YoutubeDownloader/Views/Components/DashboardView.axaml | YoutubeDownloader/Views/Components/DashboardView.axaml:222 | YoutubeDownloader/ViewModels/Components/DownloadViewModel.cs::DownloadViewModel.CopyErrorMessageAsync | Copies the failed download error message to the system clipboard |
| YoutubeDownloader | Show file | YoutubeDownloader/Views/Components/DashboardView.axaml | YoutubeDownloader/Views/Components/DashboardView.axaml:335 | YoutubeDownloader/ViewModels/Components/DownloadViewModel.cs::DownloadViewModel.ShowFileAsync | Reveals completed file in Windows Explorer via explorer /select, |
| YoutubeDownloader | Play | YoutubeDownloader/Views/Components/DashboardView.axaml | YoutubeDownloader/Views/Components/DashboardView.axaml:351 | YoutubeDownloader/ViewModels/Components/DownloadViewModel.cs::DownloadViewModel.OpenFileAsync | Opens completed media file using OS default shell handler |
| YoutubeDownloader | Cancel download | YoutubeDownloader/Views/Components/DashboardView.axaml | YoutubeDownloader/Views/Components/DashboardView.axaml:367 | YoutubeDownloader/ViewModels/Components/DownloadViewModel.cs::DownloadViewModel.Cancel | Signals CancellationTokenSource to abort the download |
| YoutubeDownloader | Restart download | YoutubeDownloader/Views/Components/DashboardView.axaml | YoutubeDownloader/Views/Components/DashboardView.axaml:383 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.RestartDownload | Replaces a failed or canceled download row and re-enqueues it |
| YoutubeDownloader | Log out | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml:61 | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs::AuthSetupView.LogOutButton_OnClick | Clears stored YouTube cookies and reloads Google login page |
| YoutubeDownloader | Copy (single video title) | YoutubeDownloader/Views/Dialogs/DownloadSingleSetupView.axaml | YoutubeDownloader/Views/Dialogs/DownloadSingleSetupView.axaml:27 | YoutubeDownloader/ViewModels/Dialogs/DownloadSingleSetupViewModel.cs::DownloadSingleSetupViewModel.CopyTitleAsync | Copies the video title to the clipboard |
| YoutubeDownloader | DOWNLOAD (single video) | YoutubeDownloader/Views/Dialogs/DownloadSingleSetupView.axaml | YoutubeDownloader/Views/Dialogs/DownloadSingleSetupView.axaml:140 | YoutubeDownloader/ViewModels/Dialogs/DownloadSingleSetupViewModel.cs::DownloadSingleSetupViewModel.ConfirmAsync | Prompts save-file path, reserves placeholder file, updates LastContainer, and returns DownloadViewModel |
| YoutubeDownloader | Copy (multiple videos title) | YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml | YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml:26 | YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs::DownloadMultipleSetupViewModel.CopyTitleAsync | Copies the query title to the clipboard |
| YoutubeDownloader | Select all | YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml | YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml:48 | YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs::DownloadMultipleSetupViewModel.SelectAll | Selects all resolved videos in the list |
| YoutubeDownloader | Deselect all | YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml | YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml:52 | YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs::DownloadMultipleSetupViewModel.DeselectAll | Clears video selection in the list |
| YoutubeDownloader | DOWNLOAD (multiple videos) | YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml | YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml:171 | YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs::DownloadMultipleSetupViewModel.ConfirmAsync | Prompts destination folder, creates placeholder files, saves format/quality preferences, and returns DownloadViewModels |
| YoutubeDownloader | Reset FFmpeg path | YoutubeDownloader/Views/Dialogs/SettingsView.axaml | YoutubeDownloader/Views/Dialogs/SettingsView.axaml:132 | YoutubeDownloader/ViewModels/Dialogs/SettingsViewModel.cs::SettingsViewModel.ResetFFmpegFilePath | Resets custom FFmpeg path to null for auto-detection |
| YoutubeDownloader | Browse for FFmpeg executable | YoutubeDownloader/Views/Dialogs/SettingsView.axaml | YoutubeDownloader/Views/Dialogs/SettingsView.axaml:145 | YoutubeDownloader/ViewModels/Dialogs/SettingsViewModel.cs::SettingsViewModel.BrowseFFmpegFilePathAsync | Opens file picker to choose custom FFmpeg executable path |
| YoutubeDownloader | Close / confirm dialog | YoutubeDownloader/Views/Dialogs/MessageBoxView.axaml | YoutubeDownloader/Views/Dialogs/MessageBoxView.axaml:42 | YoutubeDownloader/Framework/DialogViewModelBase.cs::DialogViewModelBase.Close | Completes dialog TaskCompletionSource with boolean or typed result |
| YoutubeDownloader | INSTALL NOW (update snackbar) | YoutubeDownloader/ViewModels/MainViewModel.cs | YoutubeDownloader/ViewModels/MainViewModel.cs:86 | YoutubeDownloader/ViewModels/MainViewModel.cs::MainViewModel.CheckForUpdatesAsync | Launches prepared Onova updater with restart and shuts down the app with exit code 2 |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| YoutubeDownloader | Application ActualThemeVariantChanged: re-applies Material theme | YoutubeDownloader/App.axaml.cs::App.Application_OnActualThemeVariantChanged | YoutubeDownloader/App.axaml:12 |
| YoutubeDownloader | Desktop application Exit: disposes App and triggers MainViewModel disposal | YoutubeDownloader/App.axaml.cs::App.Dispose | YoutubeDownloader/App.axaml.cs:115 |
| YoutubeDownloader | View Loaded: triggers ViewModelBase.InitializeAsync for every bound view | YoutubeDownloader/Framework/ViewManager.cs::ViewManager.TryBindView | YoutubeDownloader/Framework/ViewManager.cs:34 |
| YoutubeDownloader | MainViewModel.InitializeAsync: shows startup notices and checks for Windows updates | YoutubeDownloader/ViewModels/MainViewModel.cs::MainViewModel.InitializeAsync | YoutubeDownloader/ViewModels/MainViewModel.cs:103 |
| YoutubeDownloader | DashboardViewModel.InitializeAsync: checks for FFmpeg or prompts automatic download | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.InitializeAsync | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:140 |
| YoutubeDownloader | DashboardView QueryTextBox KeyDown (Tunnel): submits query on Enter without Shift | YoutubeDownloader/Views/Components/DashboardView.axaml.cs::DashboardView.QueryTextBox_OnKeyDown | YoutubeDownloader/Views/Components/DashboardView.axaml.cs:17 |
| YoutubeDownloader | AuthSetupView NativeWebView EnvironmentRequested: enables private/ephemeral mode and disables DevTools | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs::AuthSetupView.WebBrowser_OnEnvironmentRequested | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml:84 |
| YoutubeDownloader | AuthSetupView NativeWebView Loaded: navigates to Google ServiceLogin URL | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs::AuthSetupView.WebBrowser_OnLoaded | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml:85 |
| YoutubeDownloader | AuthSetupView NativeWebView NavigationStarted: clears cookies on login page and captures YouTube cookies on www.youtube.com redirect | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs::AuthSetupView.WebBrowser_OnNavigationStarted | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml:86 |

### workflow

| module | what | at |
| --- | --- | --- |
|  | CI build, CSharpier format check, 7-RID publish, tag release creation/upload, and Discord webhook notification | .github/workflows/main.yml:1 |

### script

| module | what | at |
| --- | --- | --- |
|  | DevContainer onCreateCommand writing ~/.vnc/xstartup for XFCE4 | .devcontainer/onCreateCommand.sh:1 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
|  |  | youtube | Fetches playlist metadata and videos via YoutubeExplode | YoutubeDownloader.Core/Resolving/QueryResolver.cs:36 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:259 |
|  |  | youtube | Fetches single video metadata via YoutubeExplode | YoutubeDownloader.Core/Resolving/QueryResolver.cs:50 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:259 |
|  |  | youtube | Fetches channel metadata (by ID, handle, slug, or username) and uploaded videos via YoutubeExplode | YoutubeDownloader.Core/Resolving/QueryResolver.cs:61 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:259 |
|  |  | youtube | Searches up to 20 videos matching text query via YoutubeExplode | YoutubeDownloader.Core/Resolving/QueryResolver.cs:104 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:259 |
|  |  | youtube | Fetches video/audio stream manifest via YoutubeExplode | YoutubeDownloader.Core/Downloading/VideoDownloader.cs:26 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:169, YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:285 |
|  |  | youtube | Fetches closed-caption tracks manifest via YoutubeExplode | YoutubeDownloader.Core/Downloading/VideoDownloader.cs:61 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:176 |
|  |  | youtube | Downloads selected video, audio, and subtitle streams via YoutubeExplode.Converter | YoutubeDownloader.Core/Downloading/VideoDownloader.cs:73 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:176 |
| GET |  | youtube | Downloads highest-resolution JPG video thumbnail (fallback https://i.ytimg.com/vi/{id}/hqdefault.jpg) | YoutubeDownloader.Core/Tagging/MediaTagInjector.cs:80 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:190 |
| GET |  | youtube | Loads low-resolution video thumbnail asynchronously via AsyncImageLoader.Avalonia | YoutubeDownloader/Views/Components/DashboardView.axaml:167 |  |
| GET |  | youtube | Loads highest-resolution video thumbnail asynchronously via AsyncImageLoader.Avalonia | YoutubeDownloader/Views/Dialogs/DownloadSingleSetupView.axaml:73 |  |
| GET |  | youtube | Loads low-resolution video thumbnails asynchronously via AsyncImageLoader.Avalonia | YoutubeDownloader/Views/Dialogs/DownloadMultipleSetupView.axaml:72 |  |
| GET | /ServiceLogin | Google Accounts | Loads https://accounts.google.com/ServiceLogin?continue=https%3A%2F%2Fwww.youtube.com%2F in private NativeWebView | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:21 |  |
| GET | /ws/2/recording/ | musicbrainz | Throttled (4 req/s) JSON recording search by video title for artist/title/album tags | YoutubeDownloader.Core/Tagging/MusicBrainzClient.cs:31 | YoutubeDownloader.Core/Tagging/MediaTagInjector.cs:39 |
| GET | /Tyrrrz/FFmpegBin/releases/download/8.1/ffmpeg-{sys}-{arch}.zip | github | Downloads OS- and architecture-specific FFmpeg zip archive from GitHub Releases | YoutubeDownloader.Core/Downloading/FFmpeg.cs:123 | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:115 |
|  |  | github | Checks Tyrrrz/YoutubeDownloader GitHub Releases for newer Windows RID zip via Onova | YoutubeDownloader/Services/UpdateService.cs:40 | YoutubeDownloader/ViewModels/MainViewModel.cs:71 |
|  |  | github | Downloads and prepares Windows RID zip update archive from GitHub Releases via Onova | YoutubeDownloader/Services/UpdateService.cs:54 | YoutubeDownloader/ViewModels/MainViewModel.cs:82 |
| GET | /Tyrrrz/YoutubeDownloader/releases | github | Opens GitHub Releases page in default browser from unstable dev-build warning | YoutubeDownloader/ViewModels/MainViewModel.cs:64 |  |
| GET | /ukraine | tyrrrz.me | Opens author Ukraine support page in default browser from first-run dialog | YoutubeDownloader/ViewModels/MainViewModel.cs:44 |  |
|  |  | github | Creates GitHub Release with auto-generated notes via gh CLI | .github/workflows/main.yml:133 |  |
|  |  | github | Uploads zipped platform release binaries via gh CLI | .github/workflows/main.yml:188 |  |
| POST |  | discord | Posts JSON release announcement to DISCORD_WEBHOOK via tyrrrz/action-http-request | .github/workflows/main.yml:202 |  |
|  |  | nuget | Restores NuGet dependencies from https://api.nuget.org/v3/index.json during dotnet build | .github/workflows/main.yml:37 |  |
|  |  | nuget | Restores NuGet dependencies from https://api.nuget.org/v3/index.json during dotnet publish | .github/workflows/main.yml:83 |  |
|  |  | Microsoft Artifact Registry | Pulls mcr.microsoft.com/devcontainers/dotnet base image | .devcontainer/devcontainer.json:2 |  |
|  |  | GitHub Container Registry | Pulls CSharpier, desktop-lite VNC, and apt-get-packages devcontainer features | .devcontainer/devcontainer.json:4 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| filesystem/Settings.dat | JSON file on local disk (Cogwheel SettingsBase) with AES-GCM encrypted auth cookies | YoutubeDownloader/StartOptions.cs:24, YoutubeDownloader/Services/SettingsService.cs:15 | entità | YoutubeDownloader/Services/SettingsService.cs::SettingsService.Save, YoutubeDownloader/ViewModels/MainViewModel.cs::MainViewModel.ShowUkraineSupportMessageAsync, YoutubeDownloader/ViewModels/MainViewModel.cs::MainViewModel.Dispose | YoutubeDownloader/App.axaml.cs::App.OnFrameworkInitializationCompleted, YoutubeDownloader/Services/SettingsService.AuthCookiesEncryptionConverter.cs::AuthCookiesEncryptionConverter.Read |
| filesystem/output-media-files | User-selected media output files on local disk | YoutubeDownloader/ViewModels/Dialogs/DownloadSingleSetupViewModel.cs:78, YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs:111, YoutubeDownloader.Core/Downloading/VideoDownloader.cs:73 | filesystem | YoutubeDownloader/ViewModels/Dialogs/DownloadSingleSetupViewModel.cs::DownloadSingleSetupViewModel.ConfirmAsync, YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs::DownloadMultipleSetupViewModel.ConfirmAsync, YoutubeDownloader.Core/Downloading/VideoDownloader.cs::VideoDownloader.DownloadVideoAsync, YoutubeDownloader.Core/Tagging/MediaFile.cs::MediaFile.Save, YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.EnqueueDownload | YoutubeDownloader/ViewModels/Dialogs/DownloadMultipleSetupViewModel.cs::DownloadMultipleSetupViewModel.ConfirmAsync, YoutubeDownloader/Utils/Extensions/PathExtensions.cs::PathExtensions.EnsureUniqueFilePath, YoutubeDownloader.Core/Tagging/MediaFile.cs::MediaFile.Open, YoutubeDownloader/ViewModels/Components/DownloadViewModel.cs::DownloadViewModel.ShowFileAsync, YoutubeDownloader/ViewModels/Components/DownloadViewModel.cs::DownloadViewModel.OpenFileAsync |
| filesystem/ffmpeg-binary | Local ffmpeg/ffmpeg.exe executable probed from base dir, cwd, PATH, or Settings and auto-downloaded to AppContext.BaseDirectory | YoutubeDownloader.Core/Downloading/FFmpeg.cs:19, YoutubeDownloader.Core/Downloading/FFmpeg.cs:136 | filesystem | YoutubeDownloader.Core/Downloading/FFmpeg.cs::FFmpeg.DownloadAsync | YoutubeDownloader.Core/Downloading/FFmpeg.cs::FFmpeg.TryGetCliFilePath, YoutubeDownloader.Core/Downloading/VideoDownloader.cs::VideoDownloader.DownloadVideoAsync, YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.EnsureFFmpegAsync |
| os/machine-id | OS machine identifier (Windows Registry MachineGuid or Unix /etc/machine-id and /var/lib/dbus/machine-id) | YoutubeDownloader/Utils/Extensions/EnvironmentExtensions.cs:18, YoutubeDownloader/Utils/Extensions/EnvironmentExtensions.cs:31 | filesystem |  | YoutubeDownloader/Utils/Extensions/EnvironmentExtensions.cs::EnvironmentExtensions.TryGetMachineId, YoutubeDownloader/Services/SettingsService.AuthCookiesEncryptionConverter.cs::AuthCookiesEncryptionConverter |
| webview/cookies | Ephemeral NativeWebView cookie store for Google/YouTube authentication | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:57 | entità | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs::AuthSetupView.WebBrowser_OnNavigationStarted | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs::AuthSetupView.WebBrowser_OnNavigationStarted |
| memory/downloads-queue | In-memory ObservableCollection<DownloadViewModel> throttled by ResizableSemaphore (ParallelLimit) | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:32, YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs:82 | coda | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.EnqueueDownload, YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.RemoveDownload, YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.RestartDownload, YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.CancelAllDownloads | YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.RemoveSuccessfulDownloads, YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.RemoveInactiveDownloads, YoutubeDownloader/ViewModels/Components/DashboardViewModel.cs::DashboardViewModel.RestartFailedDownloads, YoutubeDownloader/Views/Components/DashboardView.axaml:134 |

## 13. Configuration

| what |
| --- |
| environment_variables |
| msbuild_properties |
| sdk |
| solution |
| nuget |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | whole_system | targets | needs | in_daodan | shell | note | port | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | dotnet, restore, YoutubeDownloader.slnx | convention | dichiarato | YoutubeDownloader.slnx:1 | <Solution> | Restores NuGet dependencies for both projects in the XML solution using Central Package Management. | yes | YoutubeDownloader, YoutubeDownloader.Core | `{"files": [{"name": "Directory.Packages.props", "at": "Directory.Packages.props:3"}, {"name": "NuGet.config", "at": "NuGet.config:5"}], "tools": [{"name": "dotnet", "at": "global.json:3"}]}` | not measured |  |  |  |  |
| prepares |  |  | . | .devcontainer/onCreateCommand.sh | project | dichiarato | .devcontainer/devcontainer.json:24 | onCreateCommand | Writes ~/.vnc/xstartup in the DevContainer so the VNC desktop launches XFCE4 on port 6080. | yes |  | `{"env": [{"name": "HOME", "at": ".devcontainer/onCreateCommand.sh:7"}], "tools": [{"name": "xfce4", "at": ".devcontainer/devcontainer.json:10"}]}` | not measured |  |  |  |  |
| builds |  |  | . | dotnet, build, -p:CSharpier_Bypass=true, --configuration, Release | ci | dichiarato | .github/workflows/main.yml:37 | dotnet build | Builds the entire solution in Release mode while bypassing CSharpier formatting during compilation. | yes |  | `{"tools": [{"name": "dotnet", "at": ".github/workflows/main.yml:32"}], "env": [{"name": "DOTNET_SKIP_FIRST_TIME_EXPERIENCE", "at": ".github/workflows/main.yml:15"}, {"name": "DOTNET_NOLOGO", "at": ".github/workflows/main.yml:16"}, {"name": "DOTNET_CLI_TELEMETRY_OPTOUT", "at": ".github/workflows/main.yml:17"}]}` | not measured |  |  |  |  |
| builds | YoutubeDownloader |  | . | dotnet, publish, YoutubeDownloader, -p:Version=${{ github.ref_type == 'tag' && github.ref_name \|\| format('999.9.9-ci-{0}', github.sha) }}, -p:CSharpier_Bypass=true, -p:EncryptionSalt=$ENCRYPTION_SALT, --output, YoutubeDownloader/bin/publish, --configuration, Release, --runtime, ${{ matrix.rid }}, --self-contained | ci | dichiarato | .github/workflows/main.yml:83 | dotnet publish YoutubeDownloader | Publishes self-contained Release binaries of the Avalonia desktop app for each target Windows, Linux, and macOS RID. |  |  | `{"tools": [{"name": "dotnet", "at": ".github/workflows/main.yml:79"}], "env": [{"name": "DOTNET_SKIP_FIRST_TIME_EXPERIENCE", "at": ".github/workflows/main.yml:15"}, {"name": "DOTNET_NOLOGO", "at": ".github/workflows/main.yml:16"}, {"name": "DOTNET_CLI_TELEMETRY_OPTOUT", "at": ".github/workflows/main.yml:17"}, {"name": "ENCRYPTION_SALT", "at": ".github/workflows/main.yml:86"}]}` | not measured | yes | The workflow fallback literal for EncryptionSalt at .github/workflows/main.yml:86 is replaced by $ENCRYPTION_SALT (see secret_in_source gap). |  |  |
| builds | YoutubeDownloader |  | YoutubeDownloader | dotnet, build | convention | dichiarato | YoutubeDownloader/YoutubeDownloader.csproj:1 | Microsoft.NET.Sdk | Builds the Avalonia desktop application project and its core library dependency. |  |  | `{"tools": [{"name": "dotnet", "at": "global.json:3"}]}` | not measured |  |  |  |  |
| builds | YoutubeDownloader.Core |  | YoutubeDownloader.Core | dotnet, build | convention | dichiarato | YoutubeDownloader.Core/YoutubeDownloader.Core.csproj:1 | Microsoft.NET.Sdk | Builds the YoutubeDownloader.Core class library. |  |  | `{"tools": [{"name": "dotnet", "at": "global.json:3"}]}` | not measured |  |  |  |  |
| starts | YoutubeDownloader | Desktop app | YoutubeDownloader | dotnet, run | convention | dichiarato | YoutubeDownloader/YoutubeDownloader.csproj:3 | <OutputType>WinExe</OutputType> | Builds and launches the Avalonia cross-platform desktop GUI application. |  |  | `{"tools": [{"name": "dotnet", "at": "global.json:3"}]}` | not measured |  | Native desktop GUI application with no listening network port. Prompts to auto-download FFmpeg on first launch if ffmpeg is not found on disk or in PATH. NativeWebView auth dialog requires Edge WebView2 on Windows, WebKitGTK 4.1 + GTK 3 + libsoup 3 on Linux, or system WebKit on macOS. |  | desktop |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | port | surface | before | needs | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Desktop app | . | dotnet, run, --project, YoutubeDownloader | proposal | proposto | Starts the whole desktop application from the repository root. | No script declares a local start command; YoutubeDownloader is the sole executable in the solution and references YoutubeDownloader.Core. | yes |  | desktop | `[{"root": ".", "argv": ["dotnet", "restore", "YoutubeDownloader.slnx"], "declared_in": "YoutubeDownloader.slnx:1"}]` | `{"tools": [{"name": "dotnet", "at": "global.json:3"}]}` | YoutubeDownloader.slnx:11, YoutubeDownloader/YoutubeDownloader.csproj:3, YoutubeDownloader/YoutubeDownloader.csproj:56, YoutubeDownloader/Program.cs:28 | Native desktop GUI with no network port; in the DevContainer, the XFCE4 VNC desktop is exposed on port 6080 (.devcontainer/devcontainer.json:6). | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| YOUTUBEDOWNLOADER_SETTINGS_PATH | Overrides the path or directory where Settings.dat is loaded and saved (defaults to AppContext.BaseDirectory/Settings.dat). | no | YoutubeDownloader | starts | YoutubeDownloader/StartOptions.cs:19 | no | custom Settings.dat file or directory path | YoutubeDownloader/StartOptions.cs:24 |  |
| YOUTUBEDOWNLOADER_ALLOW_AUTO_UPDATE | When set to false (case-insensitive), disables Windows Onova auto-updates and hides the Auto-update setting. | no | YoutubeDownloader | starts | YoutubeDownloader/StartOptions.cs:26 | no | disable Windows auto-updates | YoutubeDownloader/StartOptions.cs:25 |  |
| PATH | Searched (process PATH, plus Windows User and Machine registry PATH) to find an existing ffmpeg executable before prompting to download one. | no | YoutubeDownloader.Core | starts | YoutubeDownloader.Core/Downloading/FFmpeg.cs:29, YoutubeDownloader.Core/Downloading/FFmpeg.cs:44, YoutubeDownloader.Core/Downloading/FFmpeg.cs:57 | no | auto-detection of a pre-installed FFmpeg binary |  |  |
| ENCRYPTION_SALT | Passed as MSBuild property -p:EncryptionSalt during CI publish to override the default compile-time cookie encryption salt. | yes | YoutubeDownloader | builds, release | .github/workflows/main.yml:86, YoutubeDownloader/Services/SettingsService.AuthCookiesEncryptionConverter.cs:20 | no | release-specific PBKDF2 salt for encrypting persisted auth cookies | YoutubeDownloader/YoutubeDownloader.csproj:20 | `[{"where": "ci", "at": ".github/workflows/main.yml:86", "how": "secret"}]` |
| DOTNET_SKIP_FIRST_TIME_EXPERIENCE | Skips .NET SDK first-time welcome experience in CI. | no | YoutubeDownloader, YoutubeDownloader.Core | builds | .github/workflows/main.yml:15 | no |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:15", "how": "literal"}]` |
| DOTNET_NOLOGO | Suppresses the .NET CLI logo banner in CI. | no | YoutubeDownloader, YoutubeDownloader.Core | builds | .github/workflows/main.yml:16 | no |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:16", "how": "literal"}]` |
| DOTNET_CLI_TELEMETRY_OPTOUT | Disables .NET CLI telemetry in CI. | no | YoutubeDownloader, YoutubeDownloader.Core | builds | .github/workflows/main.yml:17 | no |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:17", "how": "literal"}]` |
| GITHUB_TOKEN | Authenticates gh CLI in CI to create GitHub Releases and upload platform zip assets. | yes |  | release | .github/workflows/main.yml:131, .github/workflows/main.yml:186 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:131", "how": "secret"}, {"where": "ci", "at": ".github/workflows/main.yml:186", "how": "secret"}]` |
| DISCORD_WEBHOOK | Discord webhook URL posted to by the notify CI job after a tagged release is deployed. | yes |  | release | .github/workflows/main.yml:204 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/main.yml:204", "how": "secret"}]` |
| HOME | Home directory where the DevContainer startup script writes ~/.vnc/xstartup. | no |  | prepares | .devcontainer/onCreateCommand.sh:7 | yes |  |  |  |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Authentication dialog | external provider | accounts.google.com/ServiceLogin | Optional Google/YouTube account sign-in inside an embedded private NativeWebView; captures non-expired __SECURE YouTube cookies needed only for private/age-restricted videos and personal playlists (WL, LL, LM). | Google Accounts | YoutubeDownloader/Views/Dialogs/AuthSetupView.axaml.cs:16 | YoutubeDownloader/ViewModels/Dialogs/AuthSetupViewModel.cs:51 | `{"from": "external", "env": []}` | YouTube account sign-in, YouTube account sign-out |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Root documentation, icon/screenshot binaries, and repository metadata files (.assets/, Readme.md, Contributing.md, License.txt, favicon.ico, favicon.png, .editorconfig, .gitignore) | Documentation, binary assets, and editor/git metadata rather than executable system components. |
| Automated test suite | No test project or test files exist in YoutubeDownloader.slnx or the repository. |
| Exact YouTube InnerTube/web HTTP endpoints and Onova GitHub API calls | Implemented inside external NuGet packages (YoutubeExplode, YoutubeExplode.Converter, Onova) whose source is outside the repository. |
| Deorcify runtime package behavior | Referenced in YoutubeDownloader/YoutubeDownloader.csproj:41 as a NuGet dependency with no calls in repository source; its module-initializer behavior lives outside this checkout. |

### Of the graph

| what | why |
| --- | --- |
| No HTTP routes or web server endpoints | YoutubeDownloader is a native Avalonia desktop GUI application; all user interactions happen through XAML views, MVVM RelayCommands, and Avalonia events rather than HTTP routes. |
| No automated test entry points | No test project or test files exist in the repository. |
| No NuGet lockfile (packages.lock.json) | Package versions are centrally declared in Directory.Packages.props without a committed lockfile, so transitive dependency resolution is absent from the checkout. |
| External library HTTP endpoints inside YoutubeExplode, YoutubeExplode.Converter, Onova, and Deorcify | Concrete YouTube InnerTube URLs, GitHub API release URLs, and Deorcify module-initializer logic reside inside external NuGet packages outside the repository. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| YoutubeDownloader | No automated tests exist for YoutubeDownloader | No test project or test files are present in YoutubeDownloader.slnx or the repository. | no_tests |
| YoutubeDownloader | No automated UI tests exist for Desktop app | No Avalonia headless or GUI test suite is present in the repository. | no_ui_tests |
| YoutubeDownloader.Core | No automated tests exist for YoutubeDownloader.Core | No unit or integration test project is present in the repository. | no_tests |
| YoutubeDownloader.Core | YoutubeDownloader.Core has no start command | YoutubeDownloader.Core is a .NET class library referenced by YoutubeDownloader, not an executable. | not_started |
| YoutubeDownloader | No declared or plain CLI debug command for YoutubeDownloader | No .vscode/launch.json or CLI debug invocation is declared; attaching a .NET debugger relies on IDE tooling (MainViewModel.cs:53 inspects Debugger.IsAttached). | no_debug |
|  | Non-lifecycle CI commands in .github/workflows/main.yml: CSharpier format check (dotnet build -t:CSharpierFormat --configuration Release --no-restore, line 44), macOS bundle rename (mv, line 94), release zip packaging (zip -r, line 182), and GitHub release commands (gh release create at line 133, gh release upload at line 188) | Formatting verification and release packaging/publishing steps fall outside the five command kinds. | other_kind |
| YoutubeDownloader | Default literal value for EncryptionSalt in YoutubeDownloader/YoutubeDownloader.csproj:20 and fallback literal in .github/workflows/main.yml:86 | Used as the PBKDF2 salt for AES-GCM encryption of persisted YouTube auth cookies when ENCRYPTION_SALT is not supplied; omitted from argv and not copied. | secret_in_source |
| YoutubeDownloader | No local or test account for YouTube authentication in Authentication dialog | Signing in at AuthSetupView.axaml.cs:16 requires a real third-party Google/YouTube account via interactive WebView; public YouTube queries work without signing in. | no_test_account |
| YoutubeDownloader | Community-maintained Scoop and AUR install packages mentioned in Readme.md:34-35 | Maintained independently outside this repository. | outside_repository |
