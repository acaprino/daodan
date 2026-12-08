# Auto Dark Mode (`auto-dark-mode`)

Written by `python tests/references/case_pages.py` from the references in `examples/auto-dark-mode/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/AutoDarkMode/Windows-Auto-Night-Mode |
| commit | a199a26bdb9c4a2ad0c957248ccd3761909cf5e9 |
| licence | GPL-3.0-or-later |
| why | Windows desktop utility that switches the light and dark theme on a schedule, made of a WinUI 3 settings app, a WinForms tray service with a named-pipe command API, a console shell and two Rust helper executables (updater and installer downloader); the case proves a multi-process Windows system whose parts talk over named pipes, a shared YAML configuration and process launches rather than HTTP. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 51 |
| flows | 19 |
| flow steps | 80 |
| modules | 8 |
| entry points | 62 |
| routes joined to callers | 48 |
| external calls | 15 |
| stores | 12 |
| declared commands | 27 |
| proposed commands | 1 |
| environment variables | 2 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Auto Dark Mode | altro |  |  |  | Windows utility that switches Windows between light and dark theme by time, location, sensors and events, with a settings app, a tray service, a console shell and Rust update helpers. | .github, AutoDarkModeApp, AutoDarkModeComms, AutoDarkModeLib, AutoDarkModeShell, AutoDarkModeSvc, AutoDarkModeUpdater, adm-updater-rs, adm-downloader-rs, WindowsAutoDarkMode.slnx, publish.bat, version.xml, crowdin.yml, .vsconfig | `[{"at": "AutoDarkModeSvc/Program.cs:235", "has": "Service.Text = \"Auto Dark Mode\""}, {"at": "WindowsAutoDarkMode.slnx:7", "has": "AutoDarkModeApp/AutoDarkModeApp.csproj"}]` |  |  |  |  |  |
| Settings app | applicazione |  | Auto Dark Mode | Windows PC | WinUI 3 desktop app where the user configures when and what to switch; it writes the shared configuration and sends commands to the service over a named pipe. | AutoDarkModeApp | `[{"at": "AutoDarkModeApp/AutoDarkModeApp.csproj:16", "has": "<UseWinUI>true</UseWinUI>"}, {"at": "AutoDarkModeApp/App.xaml.cs:159", "has": "OnLaunched"}]` |  |  |  |  |  |
| Background service | servizio o API |  | Auto Dark Mode | Windows PC | WinForms tray process that runs the timers and governors, applies the theme, watches the configuration and answers the named-pipe command API. | AutoDarkModeSvc | `[{"at": "AutoDarkModeSvc/Program.cs:234", "has": "Service = new Service(timerMillis)"}, {"at": "AutoDarkModeSvc/Service.cs:88", "has": "new AsyncPipeServer(this, 5)"}]` |  |  |  |  |  |
| Configuration library | funzionalità |  | Auto Dark Mode |  | Shared .NET library with the configuration model, the YAML loader and saver and the installation paths used by the app and the service. | AutoDarkModeLib | `[{"at": "AutoDarkModeLib/AdmConfigBuilder.cs:42", "has": "config.yaml"}, {"at": "AutoDarkModeLib/Helper.cs:168", "has": "AutoDarkModeSvc.exe"}]` |  |  |  |  |  |
| Pipe client | funzionalità |  | Auto Dark Mode |  | Small .NET library that sends a command string to the service request pipe and reads the reply from a response pipe. | AutoDarkModeComms | `[{"at": "AutoDarkModeComms/PipeClient.cs:30", "has": "NamedPipeClientStream"}, {"at": "AutoDarkModeComms/AutoDarkModeComms.csproj:15", "has": "Command.cs"}]` |  |  |  |  |  |
| Command shell | applicazione |  | Auto Dark Mode | Windows PC | Console program that sends one command given as argument, or lets the user pick commands from an interactive list, to the service. | AutoDarkModeShell | `[{"at": "AutoDarkModeShell/Program.cs:101", "has": "Prompt.Select(\"Select a command\", fields)"}]` |  |  |  |  |  |
| Updater | funzionalità |  | Auto Dark Mode |  | Rust executable the service launches after downloading an update: it stops the running processes, swaps the installation folder with the unpacked patch, rolls back on failure and relaunches the service and app. | adm-updater-rs | `[{"at": "adm-updater-rs/src/main.rs:73", "has": "fn main()"}, {"at": "AutoDarkModeLib/Helper.cs:30", "has": "AutoDarkModeUpdater.exe"}]` |  |  |  |  |  |
| Installer downloader | applicazione |  | Auto Dark Mode | Windows PC | Rust console bootstrapper that downloads the matching Inno Setup installer from GitHub releases, verifies its SHA-256 and runs it with the given arguments. | adm-downloader-rs | `[{"at": "adm-downloader-rs/src/main.rs:76", "has": "releases/download"}]` |  |  |  |  |  |
| Legacy updater | funzionalità |  | Auto Dark Mode |  | Older .NET 5 updater kept in the tree; it is not in the solution and its publish line is commented out. | AutoDarkModeUpdater | `[{"at": "AutoDarkModeUpdater/AutoDarkModeUpdater.csproj:5", "has": "net5.0-windows10.0.19041.0"}, {"at": "publish.bat:5", "has": "REM call dotnet publish AutoDarkModeUpdater"}]` |  |  |  |  |  |
| Release script | funzionalità |  | Auto Dark Mode |  | Batch script that publishes the app, service and shell for x64 and ARM64 and builds the two Rust executables into bin/Publish. | publish.bat | `[{"at": "publish.bat:2", "has": "dotnet publish AutoDarkModeApp"}]` |  |  |  |  |  |
| Stale issue workflow | lavoro a orario |  | Auto Dark Mode | Github Actions | Daily GitHub Actions workflow that labels and closes inactive issues of the repository. | .github/workflows/stale.yml | `[{"at": ".github/workflows/stale.yml:10", "has": "cron: '42 16 * * *'"}]` |  |  |  |  |  |
| Auto Switch | schermata |  | Settings app |  | Chooses the switch trigger (schedule, location, night light, ambient light), the times and offsets, and postpones or delays the next switch. | AutoDarkModeApp/Views/AutoSwitchPage.xaml, AutoDarkModeApp/Views/AutoSwitchPage.xaml.cs, AutoDarkModeApp/ViewModels/AutoSwitchViewModel.AmbientLight.cs, AutoDarkModeApp/ViewModels/AutoSwitchViewModel.Core.cs, AutoDarkModeApp/ViewModels/AutoSwitchViewModel.Postpone.cs, AutoDarkModeApp/ViewModels/AutoSwitchViewModel.TimeLocation.cs, AutoDarkModeApp/ViewModels/AutoSwitchViewModel.Triggers.cs | `[{"at": "AutoDarkModeApp/Services/PageService.cs:15", "has": "AutoSwitchPage"}]` |  |  |  |  |  |
| Conditions | schermata |  | Settings app |  | Sets the conditions that hold a switch back: idle time, blocked processes, GPU usage, battery and energy saver. | AutoDarkModeApp/Views/ConditionsPage.xaml, AutoDarkModeApp/Views/ConditionsPage.xaml.cs, AutoDarkModeApp/ViewModels/ConditionsViewModel.cs | `[{"at": "AutoDarkModeApp/Services/PageService.cs:16", "has": "ConditionsPage"}]` |  |  |  |  |  |
| Hotkeys | schermata |  | Settings app |  | Edits the global keyboard shortcuts the service registers. | AutoDarkModeApp/Views/HotkeysPage.xaml, AutoDarkModeApp/Views/HotkeysPage.xaml.cs, AutoDarkModeApp/ViewModels/HotkeysViewModel.cs, AutoDarkModeApp/UserControls/ShortcutDialogContentControl.xaml, AutoDarkModeApp/UserControls/ShortcutDialogContentControl.xaml.cs | `[{"at": "AutoDarkModeApp/Services/PageService.cs:17", "has": "HotkeysPage"}]` |  |  |  |  |  |
| System areas | schermata |  | Settings app |  | Chooses which parts of Windows follow the switch: apps, system, taskbar and title bar colours, touch keyboard, colour filter. | AutoDarkModeApp/Views/SystemAreasPage.xaml, AutoDarkModeApp/Views/SystemAreasPage.xaml.cs, AutoDarkModeApp/ViewModels/SystemAreasViewModel.cs | `[{"at": "AutoDarkModeApp/Services/PageService.cs:18", "has": "SystemAreasPage"}]` |  |  |  |  |  |
| Personalization | schermata |  | Settings app |  | Entry page to the background, accent colour, mouse pointer and theme pickers. | AutoDarkModeApp/Views/PersonalizationPage.xaml, AutoDarkModeApp/Views/PersonalizationPage.xaml.cs, AutoDarkModeApp/ViewModels/PersonalizationViewModel.cs | `[{"at": "AutoDarkModeApp/Services/PageService.cs:19", "has": "PersonalizationPage"}]` |  |  |  |  |  |
| Scripts | schermata |  | Settings app |  | Turns on the user scripts that run on each switch. | AutoDarkModeApp/Views/ScriptsPage.xaml, AutoDarkModeApp/Views/ScriptsPage.xaml.cs, AutoDarkModeApp/ViewModels/ScriptsViewModel.cs | `[{"at": "AutoDarkModeApp/Services/PageService.cs:20", "has": "ScriptsPage"}]` |  |  |  |  |  |
| Donate | schermata |  | Settings app |  | Links to donation pages. | AutoDarkModeApp/Views/DonationPage.xaml, AutoDarkModeApp/Views/DonationPage.xaml.cs, AutoDarkModeApp/ViewModels/DonationViewModel.cs | `[{"at": "AutoDarkModeApp/Services/PageService.cs:21", "has": "DonationPage"}]` |  |  |  |  |  |
| About | schermata |  | Settings app |  | Version, credits and troubleshooting links. | AutoDarkModeApp/Views/AboutPage.xaml, AutoDarkModeApp/Views/AboutPage.xaml.cs, AutoDarkModeApp/ViewModels/AboutViewModel.cs | `[{"at": "AutoDarkModeApp/Services/PageService.cs:22", "has": "AboutPage"}]` |  |  |  |  |  |
| Settings | schermata |  | Settings app |  | App and service settings: autostart, updates, language, logging, restart. | AutoDarkModeApp/Views/SettingsPage.xaml, AutoDarkModeApp/Views/SettingsPage.xaml.cs, AutoDarkModeApp/ViewModels/SettingsViewModel.cs | `[{"at": "AutoDarkModeApp/Services/PageService.cs:23", "has": "SettingsPage"}]` |  |  |  |  |  |
| Background | schermata |  | Personalization |  | Picks light and dark wallpapers per monitor or a solid colour. | AutoDarkModeApp/Views/WallpaperPickerPage.xaml, AutoDarkModeApp/Views/WallpaperPickerPage.xaml.cs, AutoDarkModeApp/ViewModels/WallpaperPickerViewModel.cs, AutoDarkModeApp/UserControls/DesktopPreview.xaml, AutoDarkModeApp/UserControls/DesktopPreview.xaml.cs | `[{"at": "AutoDarkModeApp/Services/PageService.cs:24", "has": "WallpaperPickerPage"}]` |  |  |  |  |  |
| Accent color | schermata |  | Personalization |  | Picks the light and dark accent colours. | AutoDarkModeApp/Views/ColorizationPage.xaml, AutoDarkModeApp/Views/ColorizationPage.xaml.cs, AutoDarkModeApp/ViewModels/ColorizationViewModel.cs, AutoDarkModeApp/UserControls/ColorPickerDialogContentControl.xaml, AutoDarkModeApp/UserControls/ColorPickerDialogContentControl.xaml.cs | `[{"at": "AutoDarkModeApp/Services/PageService.cs:25", "has": "ColorizationPage"}]` |  |  |  |  |  |
| Mouse pointers | schermata |  | Personalization |  | Picks the light and dark mouse pointer schemes. | AutoDarkModeApp/Views/CursorsPage.xaml, AutoDarkModeApp/Views/CursorsPage.xaml.cs, AutoDarkModeApp/ViewModels/CursorsViewModel.cs | `[{"at": "AutoDarkModeApp/Services/PageService.cs:26", "has": "CursorsPage"}]` |  |  |  |  |  |
| Theme | schermata |  | Personalization |  | Picks the Windows .theme files to apply for light and dark. | AutoDarkModeApp/Views/ThemePickerPage.xaml, AutoDarkModeApp/Views/ThemePickerPage.xaml.cs, AutoDarkModeApp/ViewModels/ThemePickerViewModel.cs | `[{"at": "AutoDarkModeApp/Services/PageService.cs:27", "has": "ThemePickerPage"}]` |  |  |  |  |  |
| Main window | schermata |  | Settings app |  | Window with the navigation pane that hosts every page. | AutoDarkModeApp/MainWindow.xaml, AutoDarkModeApp/MainWindow.xaml.cs, AutoDarkModeApp/Services/NavigationService.cs, AutoDarkModeApp/Services/PageService.cs | `[{"at": "AutoDarkModeApp/MainWindow.xaml:38", "has": "IsSettingsVisible=\"True\""}]` |  |  |  |  |  |
| App startup and services | funzionalità |  | Settings app |  | Host, dependency injection, single-instance mutex, service start and liveness check, jump list and the helpers the pages share. | AutoDarkModeApp/App.xaml, AutoDarkModeApp/App.xaml.cs, AutoDarkModeApp/Services, AutoDarkModeApp/Contracts, AutoDarkModeApp/Utils, AutoDarkModeApp/Helpers, AutoDarkModeApp/Models, AutoDarkModeApp/appsettings.json | `[{"at": "AutoDarkModeApp/Services/ActivationService.cs:164", "has": "Helper.ExecutionPathService"}, {"at": "AutoDarkModeApp/App.xaml.cs:169", "has": "SendMessageAndGetReply"}]` |  |  |  |  |  |
| Tray menu | schermata |  | Background service | Windows PC | Notification-area icon and menu: open the app, force light or dark, toggle or pause automatic switching, open the configuration folder, exit. | AutoDarkModeSvc/Service.cs | `[{"at": "AutoDarkModeSvc/Service.cs:165", "has": "NotifyIcon.MouseDown"}]` |  |  |  |  |  |
| Command API | servizio o API |  | Background service |  | Named-pipe server on admpipe_request_<user> that parses command strings such as --switch or --delay-by and answers on a per-request response pipe. | AutoDarkModeSvc/Communication | `[{"at": "AutoDarkModeSvc/Communication/AsyncPipeServer.cs:152", "has": "NamedPipeServerStream"}]` |  |  |  |  |  |
| Theme switching engine | funzionalità |  | Background service |  | Decides which theme wins (forced theme, postpones, governor request) and applies it through the switch components and a managed .theme file. | AutoDarkModeSvc/Core/ThemeManager.cs, AutoDarkModeSvc/Core/ComponentManager.cs, AutoDarkModeSvc/SwitchComponents, AutoDarkModeSvc/Handlers/ThemeHandler.cs, AutoDarkModeSvc/Handlers/ThemeFiles, AutoDarkModeSvc/Handlers/RegistryHandler.cs, AutoDarkModeSvc/Handlers/WallpaperHandler.cs, AutoDarkModeSvc/Handlers/IThemeManager, AutoDarkModeSvc/Handlers/IThemeManager2, AutoDarkModeSvc/Handlers/DwmRefreshHandler.cs, AutoDarkModeSvc/Handlers/ScriptHandler.cs, AutoDarkModeSvc/Handlers/DisplayHandler.cs, AutoDarkModeSvc/Handlers/ThemeDllHandler.cs | `[{"at": "AutoDarkModeSvc/Core/ThemeManager.cs:253", "has": "public static void UpdateTheme"}]` |  |  |  |  |  |
| Postpone queue | funzionalità |  | Background service |  | Queue of reasons that hold the next switch back (user delay, skip next, idle, blocked process, GPU), persisted to disk. | AutoDarkModeSvc/Core/PostponeManager.cs | `[{"at": "AutoDarkModeSvc/Core/PostponeManager.cs:447", "has": "SavePostponeData"}]` |  |  |  |  |  |
| Switch scheduler | lavoro a orario |  | Background service |  | Main 60-second timer with the warden, the active governor (time, night light or ambient light) and the postpone modules. | AutoDarkModeSvc/Timers, AutoDarkModeSvc/Modules/WardenModule.cs, AutoDarkModeSvc/Modules/GovernorModule.cs, AutoDarkModeSvc/Governors, AutoDarkModeSvc/Modules/SystemIdleCheckModule.cs, AutoDarkModeSvc/Modules/ProcessBlockListModule.cs, AutoDarkModeSvc/Modules/GPUMonitorModule.cs, AutoDarkModeSvc/Modules/AutoDarkModeModule.cs | `[{"at": "AutoDarkModeSvc/Modules/GovernorModule.cs:33", "has": "ActiveGovernor.Run()"}]` |  |  |  |  |  |
| Location update job | lavoro a orario |  | Background service |  | Hourly job that reads the position from Windows location services and stores coordinates and sun times. | AutoDarkModeSvc/Modules/GeopositionUpdateModule.cs, AutoDarkModeSvc/Handlers/LocationHandler.cs, AutoDarkModeSvc/Handlers/Sunriset.cs | `[{"at": "AutoDarkModeSvc/Modules/GeopositionUpdateModule.cs:46", "has": "LocationHandler.UpdateGeoposition"}]` |  |  |  |  |  |
| Update check job | lavoro a orario |  | Background service |  | Two-hourly job that reads the published version, notifies, downloads and unpacks the update and launches the updater. | AutoDarkModeSvc/Modules/UpdaterModule.cs, AutoDarkModeSvc/Handlers/UpdateHandler.cs, AutoDarkModeSvc/HttpClientProgressExtensions.cs | `[{"at": "AutoDarkModeSvc/Modules/UpdaterModule.cs:69", "has": "UpdateHandler.CheckNewVersion()"}]` |  |  |  |  |  |
| Configuration monitor | funzionalità |  | Background service |  | File watchers on the configuration, script and location files that reload them and re-register modules and events. | AutoDarkModeSvc/Monitors/AdmConfigMonitor.cs, AutoDarkModeSvc/Monitors/ConfigUpdateEvents | `[{"at": "AutoDarkModeSvc/Monitors/AdmConfigMonitor.cs:79", "has": "ConfigWatcher.Changed"}]` |  |  |  |  |  |
| System event listeners | funzionalità |  | Background service |  | Battery, energy saver, resume, unlock, time change and external theme change events that request or force a switch. | AutoDarkModeSvc/Handlers/SystemEventHandler.cs, AutoDarkModeSvc/Monitors/WindowsThemeMonitor.cs, AutoDarkModeSvc/Handlers/WMIHandler.cs | `[{"at": "AutoDarkModeSvc/Handlers/SystemEventHandler.cs:128", "has": "PowerManager.PowerSupplyStatusChanged"}]` |  |  |  |  |  |
| Global hotkeys | funzionalità |  | Background service |  | Registers the configured global shortcuts and runs their actions. | AutoDarkModeSvc/Handlers/HotkeyHandler.cs | `[{"at": "AutoDarkModeSvc/Handlers/HotkeyHandler.cs:144", "has": "RegisterHotKey(Service.Handle"}]` |  |  |  |  |  |
| Notifications | funzionalità |  | Background service |  | Windows toast notifications for upcoming switches, pauses and updates, and the handling of their buttons. | AutoDarkModeSvc/Handlers/ToastHandler.cs | `[{"at": "AutoDarkModeSvc/Handlers/ToastHandler.cs:72", "has": "new ToastContentBuilder()"}]` |  |  |  |  |  |
| Autostart | funzionalità |  | Background service |  | Creates, validates and removes the logon task that starts the service. | AutoDarkModeSvc/Handlers/AutostartHandler.cs, AutoDarkModeSvc/Handlers/TaskSchdHandler.cs | `[{"at": "AutoDarkModeSvc/Handlers/TaskSchdHandler.cs:55", "has": "RegisterTaskDefinition"}]` |  |  |  |  |  |
| Configuration | entità |  | Configuration library | Configuration files | All user settings: trigger, times, location, components, events, hotkeys, updater. | AutoDarkModeLib/Configs/AdmConfig.cs, AutoDarkModeLib/ComponentSettings | `[{"at": "AutoDarkModeLib/Configs/AdmConfig.cs:25", "has": "public class AdmConfig"}]` |  |  |  |  |  |
| Location data | entità |  | Configuration library | Configuration files | Last known coordinates and the computed sunrise and sunset. | AutoDarkModeLib/Configs/LocationData.cs | `[{"at": "AutoDarkModeLib/Configs/LocationData.cs:21", "has": "public class LocationData"}]` |  |  |  |  |  |
| Postpone data | entità |  | Configuration library | Configuration files | The persisted postpone queue. | AutoDarkModeLib/Configs/PostponeData.cs, AutoDarkModeLib/PostponeQueueDto.cs | `[{"at": "AutoDarkModeLib/Configs/PostponeData.cs:5", "has": "public class PostponeData"}]` |  |  |  |  |  |
| Updater data | entità |  | Configuration library | Configuration files | Last update check time and related state. | AutoDarkModeLib/Configs/UpdaterData.cs | `[{"at": "AutoDarkModeLib/Configs/UpdaterData.cs:21", "has": "public class UpdaterData"}]` |  |  |  |  |  |
| User | attore | external |  |  | Person who uses the app, the tray menu, hotkeys, toasts and the shell. |  | `[{"at": "AutoDarkModeSvc/Service.cs:165", "has": "NotifyIcon.MouseDown"}]` | AutoDarkModeSvc/Service.cs:165 |  |  |  |  |
| Windows PC | dispositivo | external |  |  | Windows 10 or 11 x64 or ARM64 machine: its registry, theme engine, location service, light sensor, task scheduler and notification centre. |  | `[{"at": "AutoDarkModeApp/AutoDarkModeApp.csproj:11", "has": "win-x64;win-arm64"}]` | AutoDarkModeApp/AutoDarkModeApp.csproj:11 |  |  |  |  |
| Configuration files | filesystem | external |  |  | %APPDATA%/AutoDarkMode with config.yaml, scripts.yaml, location_data.yaml, postpone_data.yaml and update.yaml. |  | `[{"at": "AutoDarkModeLib/AdmConfigBuilder.cs:41", "has": "\"AutoDarkMode\""}, {"at": "AutoDarkModeLib/AdmConfigBuilder.cs:42", "has": "config.yaml"}]` | AutoDarkModeLib/AdmConfigBuilder.cs:41 |  |  |  |  |
| Log files | filesystem | external |  |  | service.log of the service and updater.log of the Rust updater in the configuration folder. |  | `[{"at": "AutoDarkModeSvc/Core/LoggerSetup.cs:33", "has": "service.log"}, {"at": "adm-updater-rs/src/main.rs:350", "has": "updater.log"}]` | AutoDarkModeSvc/Core/LoggerSetup.cs:33, adm-updater-rs/src/main.rs:350 |  |  |  |  |
| Windows themes folder | filesystem | external |  |  | %LOCALAPPDATA%/Microsoft/Windows/Themes, where the service writes ADMTheme.theme and its unmanaged copies. |  | `[{"at": "AutoDarkModeLib/Helper.cs:50", "has": "ADMTheme.theme"}]` | AutoDarkModeLib/Helper.cs:49 |  |  |  |  |
| Update data folder | filesystem | external |  |  | adm-update-data next to the installation, where the service downloads and unpacks an update for the updater. |  | `[{"at": "AutoDarkModeLib/Helper.cs:215", "has": "adm-update-data"}]` | AutoDarkModeLib/Helper.cs:215 |  |  |  |  |
| Installation folder | filesystem | external |  |  | adm-app folder with core and ui executables that the updater replaces. |  | `[{"at": "adm-updater-rs/src/extensions.rs:11", "has": "\"adm-app\""}]` | adm-updater-rs/src/extensions.rs:93 |  |  |  |  |
| GitHub | servizio o API | external |  |  | Hosts the published version file, the update archives and the installers. |  | `[{"at": "AutoDarkModeSvc/Handlers/UpdateHandler.cs:41", "has": "raw.githubusercontent.com"}, {"at": "adm-downloader-rs/src/main.rs:76", "has": "github.com"}]` | AutoDarkModeSvc/Handlers/UpdateHandler.cs:41, adm-downloader-rs/src/main.rs:76 | github | provider | source of version information, update archives and installers | HTTPS downloads |
| Github Actions | servizio o API | external |  |  | Runs the repository's scheduled workflow. |  | `[{"at": ".github/workflows/stale.yml:15", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/stale.yml:15 | github.actions | provider | CI runner of the repository maintenance workflow | scheduled workflow |

## 4. Flows

### Scheduled theme switch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Configuration files, Switch scheduler, Theme switching engine, Postpone queue, Windows themes folder, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Switch scheduler | main timer tick, every 60 s by default |

**Effects**

| kind | node | what |
| --- | --- | --- |
| comando a un dispositivo | Windows PC | light or dark theme applied to Windows |
| cambio di stato | Windows themes folder | ADMTheme.theme rewritten |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Configuration files | Switch scheduler | trigger, switch times and offsets | legge | AutoDarkModeSvc/Modules/WardenModule.cs:57 | ConfigBuilder.Config |
| 2 | Switch scheduler | Theme switching engine | switch request from the active governor | chiama | AutoDarkModeSvc/Modules/GovernorModule.cs:61 | ThemeManager.RequestSwitch(result.SwitchEventArgs) |
| 3 | Postpone queue | Theme switching engine | whether a postpone holds the switch | legge | AutoDarkModeSvc/Core/ThemeManager.cs:62 | state.PostponeManager.IsPostponed |
| 4 | Theme switching engine | Windows themes folder | managed theme file | scrive | AutoDarkModeSvc/Core/ThemeManager.cs:377 | state.ManagedThemeFile.Save() |
| 5 | Theme switching engine | Windows PC | theme file to apply | chiama | AutoDarkModeSvc/Handlers/ThemeHandler.cs:230 | ApplyTheme(themeFilePath) |
| 6 | Theme switching engine | Windows PC | user script process with light or dark arguments | chiama | AutoDarkModeSvc/Handlers/ScriptHandler.cs:41 | p.StartInfo.FileName = path |

### Theme switch from the tray menu

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tray menu, Theme switching engine, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tray menu | Force light or Force dark menu item |

**Effects**

| kind | node | what |
| --- | --- | --- |
| comando a un dispositivo | Windows PC | forced theme applied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tray menu | click on Force light or Force dark | attiva | AutoDarkModeSvc/Service.cs:157 | forceLightMenuItem.Click |
| 2 | Tray menu | Theme switching engine | forced theme | chiama | AutoDarkModeSvc/Service.cs:428 | ThemeManager.UpdateTheme |
| 3 | Theme switching engine | Windows PC | theme file to apply | chiama | AutoDarkModeSvc/Handlers/ThemeHandler.cs:230 | ApplyTheme(themeFilePath) |

### Settings change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, System areas, Configuration files, Configuration monitor, Switch scheduler, Pipe client, Command API, Theme switching engine, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | System areas | a setting changed on the page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Configuration files | config.yaml saved |
| comando a un dispositivo | Windows PC | theme re-applied with the new settings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | System areas | choice of the apps or system mode | attiva | AutoDarkModeApp/Views/SystemAreasPage.xaml:24 | ViewModel.SystemSwitchComponentMode |
| 2 | System areas | Configuration files | updated config.yaml with the new Windows mode | scrive | AutoDarkModeApp/ViewModels/SystemAreasViewModel.cs:240 | _builder.Save() |
| 3 | Configuration files | Configuration monitor | change notification and new configuration | legge | AutoDarkModeSvc/Monitors/AdmConfigMonitor.cs:79 | ConfigWatcher.Changed |
| 4 | Configuration monitor | Switch scheduler | re-registration of modules and governor | chiama | AutoDarkModeSvc/Monitors/AdmConfigMonitor.cs:183 | warden.Fire() |
| 5 | System areas | Pipe client | --switch | chiama | AutoDarkModeApp/ViewModels/SystemAreasViewModel.cs:247 | RequestThemeSwitchAsync |
| 6 | Pipe client | Command API | command string on the request pipe | chiama | AutoDarkModeComms/PipeClient.cs:30 | NamedPipeClientStream |
| 7 | Command API | Theme switching engine | switch request | chiama | AutoDarkModeSvc/Communication/MessageParser.cs:53 | ThemeManager.RequestSwitch |
| 8 | Theme switching engine | Windows PC | theme file to apply | chiama | AutoDarkModeSvc/Handlers/ThemeHandler.cs:230 | ApplyTheme(themeFilePath) |

### Postpone cancellation and immediate switch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Auto Switch, Pipe client, Command API, Postpone queue, Theme switching engine, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Auto Switch | postpone toggle |

**Effects**

| kind | node | what |
| --- | --- | --- |
| comando a un dispositivo | Windows PC | theme due now applied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Auto Switch | postpone toggle turned off | attiva | AutoDarkModeApp/Views/AutoSwitchPage.xaml:599 | ViewModel.IsPostponed |
| 2 | Auto Switch | Pipe client | --clear-postpone-queue then --switch | chiama | AutoDarkModeApp/ViewModels/AutoSwitchViewModel.Postpone.cs:109 | Command.RequestSwitch |
| 3 | Pipe client | Command API | command string on the request pipe | chiama | AutoDarkModeComms/PipeClient.cs:30 | NamedPipeClientStream |
| 4 | Command API | Postpone queue | removal of user postpones | chiama | AutoDarkModeSvc/Communication/MessageParser.cs:349 | RemoveUserClearablePostpones |
| 5 | Command API | Theme switching engine | switch request | chiama | AutoDarkModeSvc/Communication/MessageParser.cs:53 | ThemeManager.RequestSwitch |
| 6 | Theme switching engine | Windows PC | theme file to apply | chiama | AutoDarkModeSvc/Handlers/ThemeHandler.cs:230 | ApplyTheme(themeFilePath) |

### Delay of the next switch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Auto Switch, Pipe client, Command API, Postpone queue, Configuration files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Auto Switch | postpone toggle with a delay |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Configuration files | postpone saved until its expiry |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Auto Switch | chosen delay and postpone toggle | attiva | AutoDarkModeApp/Views/AutoSwitchPage.xaml:599 | ViewModel.IsPostponed |
| 2 | Auto Switch | Pipe client | --delay-by with minutes | chiama | AutoDarkModeApp/ViewModels/AutoSwitchViewModel.Postpone.cs:100 | Command.DelayBy |
| 3 | Pipe client | Command API | command string on the request pipe | chiama | AutoDarkModeComms/PipeClient.cs:30 | NamedPipeClientStream |
| 4 | Command API | Postpone queue | delay postpone with expiry | chiama | AutoDarkModeSvc/Communication/MessageParser.cs:364 | state.PostponeManager.Add |
| 5 | Postpone queue | Configuration files | postpone_data.yaml | scrive | AutoDarkModeSvc/Core/PostponeManager.cs:447 | builder.SavePostponeData() |

### Location update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, hardware |
| nodes | Location update job, Windows PC, Configuration files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Location update job | geoposition timer, every hour |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Configuration files | new location data |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Location update job | Windows PC | position request | chiama | AutoDarkModeSvc/Handlers/LocationHandler.cs:109 | GetGeopositionAsync |
| 2 | Location update job | Configuration files | coordinates and sun times in location_data.yaml | scrive | AutoDarkModeSvc/Handlers/LocationHandler.cs:78 | configBuilder.SaveLocationData() |

### Theme switch by ambient light

| field | value |
| --- | --- |
| area | funzioni principali |
| types | hardware, operativo |
| nodes | Windows PC, Switch scheduler, Theme switching engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | Windows PC | ambient light sensor reading changed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| comando a un dispositivo | Windows PC | theme that matches the light level |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows PC | Switch scheduler | light sensor reading in lux | legge | AutoDarkModeSvc/Governors/AmbientLightGovernor.cs:292 | OnReadingChanged |
| 2 | Switch scheduler | Theme switching engine | instant switch request from the ambient light governor | chiama | AutoDarkModeSvc/Modules/GovernorModule.cs:50 | ThemeManager.RequestSwitch(result.SwitchEventArgs) |
| 3 | Theme switching engine | Windows PC | theme file to apply | chiama | AutoDarkModeSvc/Handlers/ThemeHandler.cs:230 | ApplyTheme(themeFilePath) |

### Theme switch with Windows night light

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Windows PC, Switch scheduler, Theme switching engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Windows PC | night light turned on or off |

**Effects**

| kind | node | what |
| --- | --- | --- |
| comando a un dispositivo | Windows PC | theme that follows night light |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows PC | Switch scheduler | night light registry state | legge | AutoDarkModeSvc/Governors/NightLightGovernor.cs:194 | CreateHKCURegistryValueMonitor |
| 2 | Switch scheduler | Theme switching engine | switch request from the active governor | chiama | AutoDarkModeSvc/Modules/GovernorModule.cs:61 | ThemeManager.RequestSwitch(result.SwitchEventArgs) |
| 3 | Theme switching engine | Windows PC | theme file to apply | chiama | AutoDarkModeSvc/Handlers/ThemeHandler.cs:230 | ApplyTheme(themeFilePath) |

### Theme switch by hotkey

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Global hotkeys, Theme switching engine, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Global hotkeys | global shortcut pressed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| comando a un dispositivo | Windows PC | theme switched |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Global hotkeys | registered key combination | attiva | AutoDarkModeSvc/Service.cs:495 | HotkeyHandler.GetRegistered |
| 2 | Global hotkeys | Theme switching engine | switch or toggle request | chiama | AutoDarkModeSvc/Handlers/HotkeyHandler.cs:57 | ThemeManager.RequestSwitch |
| 3 | Theme switching engine | Windows PC | theme file to apply | chiama | AutoDarkModeSvc/Handlers/ThemeHandler.cs:230 | ApplyTheme(themeFilePath) |

### Battery and energy saver override

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Windows PC, System event listeners, Theme switching engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Windows PC | battery or energy saver state changed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| comando a un dispositivo | Windows PC | dark theme on battery, or the scheduled theme back |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows PC | System event listeners | power supply status change | attiva | AutoDarkModeSvc/Handlers/SystemEventHandler.cs:128 | PowerManager.PowerSupplyStatusChanged |
| 2 | System event listeners | Theme switching engine | switch request on battery change | chiama | AutoDarkModeSvc/Handlers/SystemEventHandler.cs:166 | ThemeManager.RequestSwitch |
| 3 | Theme switching engine | Windows PC | theme file to apply | chiama | AutoDarkModeSvc/Handlers/ThemeHandler.cs:230 | ApplyTheme(themeFilePath) |

### Switch notification and grace period

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Switch scheduler, Notifications, Windows PC, User, Postpone queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Switch scheduler | switch time reached with notifications on |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Windows PC | toast shown |
| cambio di stato | Postpone queue | switch delayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Switch scheduler | Notifications | upcoming switch | chiama | AutoDarkModeSvc/Governors/TimeSwitchGovernor.cs:38 | ToastHandler.InvokeDelayAutoSwitchNotifyToast() |
| 2 | Notifications | Windows PC | toast with delay buttons | chiama | AutoDarkModeSvc/Handlers/ToastHandler.cs:90 | .Show(toast => |
| 3 | User | Notifications | click on a toast button | attiva | AutoDarkModeSvc/Program.cs:219 | ToastHandler.HandleToastAction(toastArgs) |
| 4 | Notifications | Postpone queue | delay chosen on the toast | chiama | AutoDarkModeSvc/Handlers/ToastHandler.cs:452 | state.PostponeManager.Add |

### Autostart registration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Settings, Pipe client, Command API, Autostart, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | autostart switch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Windows PC | logon task registered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Pipe client | --add-autostart | chiama | AutoDarkModeApp/ViewModels/SettingsViewModel.cs:582 | Command.AddAutostart |
| 2 | Pipe client | Command API | command string on the request pipe | chiama | AutoDarkModeComms/PipeClient.cs:30 | NamedPipeClientStream |
| 3 | Command API | Autostart | add autostart request | chiama | AutoDarkModeSvc/Communication/MessageParser.cs:76 | AutoStartHandler.AddAutostart() |
| 4 | Autostart | Windows PC | logon task definition | scrive | AutoDarkModeSvc/Handlers/TaskSchdHandler.cs:55 | RegisterTaskDefinition |

### Command from the shell

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Command shell, Pipe client, Command API, Theme switching engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command shell | AutoDarkModeShell with a command or interactively |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Theme switching engine | API response printed by the shell |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Command shell | command picked from the list or given as argument | attiva | AutoDarkModeShell/Program.cs:101 | Prompt.Select |
| 2 | Command shell | Pipe client | command string | chiama | AutoDarkModeShell/Program.cs:112 | SendMessageAndGetReply(selection |
| 3 | Pipe client | Command API | command string on the request pipe | chiama | AutoDarkModeComms/PipeClient.cs:30 | NamedPipeClientStream |
| 4 | Command API | Theme switching engine | switch request for --switch | chiama | AutoDarkModeSvc/Communication/MessageParser.cs:53 | ThemeManager.RequestSwitch |

### App launch and service check

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | User, Tray menu, App startup and services, Background service, Pipe client, Command API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tray menu | tray icon click |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Command API | service confirmed alive |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tray menu | left click on the tray icon | attiva | AutoDarkModeSvc/Service.cs:165 | NotifyIcon.MouseDown |
| 2 | Tray menu | App startup and services | app process start | attiva | AutoDarkModeSvc/Service.cs:466 | Helper.ExecutionPathApp |
| 3 | App startup and services | Background service | service process start when it is not running | attiva | AutoDarkModeApp/Services/ActivationService.cs:164 | Helper.ExecutionPathService |
| 4 | App startup and services | Pipe client | --alive | chiama | AutoDarkModeApp/Services/ActivationService.cs:180 | Command.Alive |
| 5 | Pipe client | Command API | command string on the request pipe | chiama | AutoDarkModeComms/PipeClient.cs:30 | NamedPipeClientStream |

### Automatic update

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Update check job, GitHub, Notifications, Update data folder, Updater, Command API, Installation folder, Log files, Background service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Update check job | IO timer, every two hours |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Installation folder | new version installed |
| avvio di un processo | Background service | service restarted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Update check job | GitHub | request for version.yaml | chiama | AutoDarkModeSvc/Handlers/UpdateHandler.cs:212 | client.GetStringAsync(GetUpdateUrl()) |
| 2 | GitHub | Update check job | update archive | trasferisce | AutoDarkModeSvc/Handlers/UpdateHandler.cs:474 | client.DownloadDataAsync |
| 3 | Update check job | Notifications | update available | chiama | AutoDarkModeSvc/Modules/UpdaterModule.cs:82 | ToastHandler.InvokeUpdateToast() |
| 4 | Update check job | Update data folder | unpacked update | scrive | AutoDarkModeSvc/Handlers/UpdateHandler.cs:505 | ZipFile.ExtractToDirectory |
| 5 | Update check job | Updater | updater process with restart flags | attiva | AutoDarkModeSvc/Handlers/UpdateHandler.cs:374 | Process.Start(startInfo) |
| 6 | Updater | Command API | --exit | chiama | adm-updater-rs/src/main.rs:173 | send_message_and_get_reply("--exit" |
| 7 | Update data folder | Updater | patch content | legge | adm-updater-rs/src/io_v3.rs:61 | fs::rename(&patch_content_dir, adm_app_dir) |
| 8 | Updater | Installation folder | new program files | scrive | adm-updater-rs/src/io_v3.rs:61 | fs::rename(&patch_content_dir, adm_app_dir) |
| 9 | Updater | Log files | updater log | scrive | adm-updater-rs/src/main.rs:350 | updater.log |
| 10 | Updater | Background service | relaunch of the service | attiva | adm-updater-rs/src/main.rs:284 | Command::new(Rc::clone(&service_path) |

### Installation with the web installer

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | User, Installer downloader, GitHub, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Installer downloader | adm-downloader-rs run by a person |

**Effects**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Windows PC | Auto Dark Mode installer running |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Installer downloader | run with optional installer arguments | attiva | adm-downloader-rs/src/main.rs:59 | fn main() |
| 2 | Installer downloader | GitHub | installer and SHA-256 download | chiama | adm-downloader-rs/src/main.rs:123 | client.get(url).send() |
| 3 | Installer downloader | Windows PC | verified installer process | chiama | adm-downloader-rs/src/main.rs:255 | Command::new(path) |

### Service logging

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Background service, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Background service | service start |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Log files | service.log appended |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Background service | Log files | service log entries | scrive | AutoDarkModeSvc/Core/LoggerSetup.cs:33 | service.log |

### Release packaging

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Release script, Settings app, Background service, Command shell, Updater, Installer downloader |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Release script | publish.bat run by a maintainer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Updater | binaries in bin/Publish for x64 and ARM64 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Release script | Settings app | dotnet publish of the app for x64 | chiama | publish.bat:2 | dotnet publish AutoDarkModeApp |
| 2 | Release script | Background service | dotnet publish of the service | chiama | publish.bat:3 | dotnet publish AutoDarkModeSvc |
| 3 | Release script | Command shell | dotnet publish of the shell | chiama | publish.bat:4 | dotnet publish AutoDarkModeShell |
| 4 | Release script | Updater | cargo release build | chiama | publish.bat:13 | cargo build --release --manifest-path adm-updater-rs |
| 5 | Release script | Installer downloader | cargo release build | chiama | publish.bat:15 | cargo build --release --manifest-path adm-downloader-rs |

### Stale issue cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Github Actions, Stale issue workflow, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Stale issue workflow | cron 42 16 * * * |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub | inactive issues labelled and closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Stale issue workflow | daily schedule | attiva | .github/workflows/stale.yml:10 | cron: '42 16 * * *' |
| 2 | Stale issue workflow | GitHub | stale labels and closures | scrive | .github/workflows/stale.yml:21 | actions/stale@v5 |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| dotnet-project | AutoDarkModeApp | AutoDarkModeApp/AutoDarkModeApp.csproj |
| dotnet-project | AutoDarkModeComms | AutoDarkModeComms/AutoDarkModeComms.csproj |
| dotnet-project | AutoDarkModeLib | AutoDarkModeLib/AutoDarkModeLib.csproj |
| dotnet-project | AutoDarkModeShell | AutoDarkModeShell/AutoDarkModeShell.csproj |
| dotnet-project | AutoDarkModeSvc | AutoDarkModeSvc/AutoDarkModeSvc.csproj |
| dotnet-project | AutoDarkModeUpdater | AutoDarkModeUpdater/AutoDarkModeUpdater.csproj |
| cargo-crate | adm-updater-rs | adm-updater-rs/Cargo.toml |
| cargo-crate | adm-downloader-rs | adm-downloader-rs/Cargo.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AutoDarkModeApp | module | app | windows | yes | AutoDarkModeApp | dotnet | AutoDarkModeApp/AutoDarkModeApp.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net9.0-windows10.0.22621.0", "declared_in": "AutoDarkModeApp/AutoDarkModeApp.csproj:4"}, {"tool": "dotnet", "version": "9.0", "declared_in": ".vsconfig:4"}]` | csharp, dotnet, winui3, windows-app-sdk, communitytoolkit-mvvm, communitytoolkit-winui, microsoft-extensions-hosting, nettopologysuite, geojson, named-pipes, msix-tooling, system-text-json, system-drawing, xaml-behaviors | `{"command": "dotnet run", "declared_in": "AutoDarkModeApp/Properties/launchSettings.json:4", "surface": "windows"}` |  | WinUI 3 settings app of Auto Dark Mode, which talks to the service over a named pipe. |
| AutoDarkModeComms | module | library |  | no | AutoDarkModeComms | dotnet | AutoDarkModeComms/AutoDarkModeComms.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net9.0-windows10.0.22621.0", "declared_in": "AutoDarkModeComms/AutoDarkModeComms.csproj:5"}, {"tool": "dotnet", "version": "9.0", "declared_in": ".vsconfig:4"}]` | csharp, dotnet, named-pipes |  |  | Named-pipe client library used to send commands to the Auto Dark Mode service. |
| AutoDarkModeLib | module | library |  | no | AutoDarkModeLib | dotnet | AutoDarkModeLib/AutoDarkModeLib.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net9.0-windows10.0.22621.0", "declared_in": "AutoDarkModeLib/AutoDarkModeLib.csproj:4"}, {"tool": "dotnet", "version": "9.0", "declared_in": ".vsconfig:4"}]` | csharp, dotnet, yamldotnet, msbuild-exec-git |  |  | Shared library with the YAML configuration model and helpers used by the app and the service. |
| AutoDarkModeShell | module | cli |  | yes | AutoDarkModeShell | dotnet | AutoDarkModeShell/AutoDarkModeShell.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net9.0-windows10.0.22621.0", "declared_in": "AutoDarkModeShell/AutoDarkModeShell.csproj:5"}, {"tool": "dotnet", "version": "9.0", "declared_in": ".vsconfig:4"}]` | csharp, dotnet, sharprompt, named-pipes | `{"command": "dotnet run", "declared_in": "AutoDarkModeShell/Properties/launchSettings.json:4", "surface": "tui"}` |  | Console shell that sends commands to the Auto Dark Mode service, with an interactive command prompt. |
| AutoDarkModeSvc | module | app | windows | yes | AutoDarkModeSvc | dotnet | AutoDarkModeSvc/AutoDarkModeSvc.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net9.0-windows10.0.22621.0", "declared_in": "AutoDarkModeSvc/AutoDarkModeSvc.csproj:5"}, {"tool": "dotnet", "version": "9.0", "declared_in": ".vsconfig:4"}]` | csharp, dotnet, winforms, nlog, taskscheduler, wmi, winrt-geolocation, winrt-light-sensor, toast-notifications, named-pipes, com-interop, yamldotnet, system-drawing, system-management, vsix-color-compiler, system-text-encoding-codepages | `{"command": "dotnet run", "declared_in": "AutoDarkModeSvc/Properties/launchSettings.json:4", "surface": "windows"}` |  | WinForms tray service that switches the Windows theme on schedule and answers commands on a named pipe. |
| AutoDarkModeUpdater | module | cli |  | yes | AutoDarkModeUpdater | dotnet | AutoDarkModeUpdater/AutoDarkModeUpdater.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net5.0-windows10.0.19041.0", "declared_in": "AutoDarkModeUpdater/AutoDarkModeUpdater.csproj:5"}, {"tool": "dotnet", "version": "9.0", "declared_in": ".vsconfig:4"}]` | csharp, dotnet, nlog, named-pipes, microsoft-win32-registry |  |  | Legacy .NET updater executable that replaces the installed files, superseded by adm-updater-rs. |
| adm-updater-rs | module | cli |  | yes | adm-updater-rs | cargo | adm-updater-rs/Cargo.toml | adm-updater-rs/Cargo.lock | rust, toml, handlebars, html, json, batchfile | `[{"tool": "rust-edition", "version": "2021", "declared_in": "adm-updater-rs/Cargo.toml:5"}]` | rust, cargo, windows-rs, winreg, named_pipe, sysinfo, fern, winres, static_vcruntime, cargo-about, whoami, walkdir, windows-permissions, platform-dirs, chrono, rand, lazy_static, log |  | `{"command": "cargo test", "declared_in": "adm-updater-rs/Cargo.toml:1"}` | Rust updater executable that stops the service, replaces the installed files and restarts it. |
| adm-downloader-rs | module | cli |  | yes | adm-downloader-rs | cargo | adm-downloader-rs/Cargo.toml | adm-downloader-rs/Cargo.lock | rust, toml, handlebars, html, markdown | `[{"tool": "rust-edition", "version": "2024", "declared_in": "adm-downloader-rs/Cargo.toml:5"}]` | rust, cargo, reqwest, sha2, windows-rs, winres, static_vcruntime, cargo-about, anyhow, hex | `{"command": "adm-downloader-rs /verysilent", "declared_in": "adm-downloader-rs/README.md:10"}` |  | Rust helper that downloads the right Auto Dark Mode installer, verifies its SHA256, runs it and forwards its exit code. |

## 7. Edges between modules

| kind | from | to | at | via | note |
| --- | --- | --- | --- | --- | --- |
| project-reference | AutoDarkModeApp | AutoDarkModeLib | AutoDarkModeApp/AutoDarkModeApp.csproj:71 | project_reference |  |
| project-reference | AutoDarkModeApp | AutoDarkModeComms | AutoDarkModeApp/AutoDarkModeApp.csproj:72 | project_reference |  |
| project-reference | AutoDarkModeShell | AutoDarkModeComms | AutoDarkModeShell/AutoDarkModeShell.csproj:43 | project_reference |  |
| project-reference | AutoDarkModeSvc | AutoDarkModeLib | AutoDarkModeSvc/AutoDarkModeSvc.csproj:117 | project_reference |  |
| project-reference | AutoDarkModeUpdater | AutoDarkModeComms | AutoDarkModeUpdater/AutoDarkModeUpdater.csproj:29 | project_reference | net5.0 project referencing a net9.0 project: the reference cannot restore. |
| dependency | AutoDarkModeComms | AutoDarkModeSvc | AutoDarkModeComms/AutoDarkModeComms.csproj:15 | linked_source | Compiles AutoDarkModeSvc/Communication/Command.cs (commands, pipe names, ApiResponse) into the client library. |
| dependency | AutoDarkModeApp | AutoDarkModeSvc | AutoDarkModeComms/PipeClient.cs:30 | named_pipe | Through AutoDarkModeComms.PipeClient. |
| dependency | AutoDarkModeShell | AutoDarkModeSvc | AutoDarkModeShell/Program.cs:112 | named_pipe |  |
| dependency | AutoDarkModeUpdater | AutoDarkModeSvc | AutoDarkModeUpdater/Program.cs:92 | named_pipe |  |
| dependency | adm-updater-rs | AutoDarkModeSvc | adm-updater-rs/src/comms.rs:56 | named_pipe |  |
| dependency | AutoDarkModeApp | AutoDarkModeSvc | AutoDarkModeApp/ViewModels/SystemAreasViewModel.cs:153 | shared_file | The app saves config.yaml; the service watches it (AdmConfigMonitor.cs:79). |
| launches | AutoDarkModeSvc | adm-updater-rs | AutoDarkModeSvc/Handlers/UpdateHandler.cs:374 | process_spawn | Launches adm-updater/AutoDarkModeUpdater.exe, which publish.bat copies from the adm-updater-rs build. |
| dependency | AutoDarkModeSvc | adm-updater-rs | AutoDarkModeSvc/Handlers/UpdateHandler.cs:505 | shared_file | Unpacked update in adm-update-data, read by io_v3::patch. |
| launches | AutoDarkModeSvc | AutoDarkModeApp | AutoDarkModeSvc/Service.cs:466 | process_spawn |  |
| launches | AutoDarkModeApp | AutoDarkModeSvc | AutoDarkModeApp/Services/ActivationService.cs:164 | process_spawn |  |
| launches | AutoDarkModeShell | AutoDarkModeSvc | AutoDarkModeShell/Program.cs:52 | process_spawn |  |
| launches | adm-updater-rs | AutoDarkModeSvc | adm-updater-rs/src/main.rs:284 | process_spawn |  |
| launches | adm-updater-rs | AutoDarkModeApp | adm-updater-rs/src/main.rs:298 | process_spawn |  |

## 8. External services and projects

| name | type | declared_in | registry | url | used_by |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | AutoDarkModeSvc/Handlers/UpdateHandler.cs:41, AutoDarkModeSvc/Handlers/UpdateHandler.cs:42, adm-downloader-rs/src/main.rs:76, AutoDarkModeApp/ViewModels/SettingsViewModel.cs:231 | github | https://raw.githubusercontent.com/AutoDarkMode/AutoDarkModeVersion/master/version.yaml | AutoDarkModeSvc/Handlers/UpdateHandler.cs::FetchVersionYaml, AutoDarkModeSvc/Handlers/UpdateHandler.cs::GetPatchData, adm-downloader-rs/src/main.rs::download_file, adm-downloader-rs/src/main.rs::fetch_expected_sha256 |
|  | gateway | AutoDarkModeApp/Views/DonationPage.xaml.cs:120 | paypal | https://www.paypal.com/donate/?hosted_button_id=H65KZYMHKCB6E | AutoDarkModeApp/Views/DonationPage.xaml.cs:131 |
| Windows PC | dispositivo | AutoDarkModeApp/AutoDarkModeApp.csproj:11 |  |  | AutoDarkModeSvc/Handlers/LocationHandler.cs:109, AutoDarkModeSvc/Governors/AmbientLightGovernor.cs:292, AutoDarkModeSvc/Handlers/TaskSchdHandler.cs:55, AutoDarkModeSvc/Handlers/ThemeHandler.cs:230, AutoDarkModeSvc/Handlers/ToastHandler.cs:90, AutoDarkModeSvc/Handlers/WMIHandler.cs:33, AutoDarkModeSvc/Handlers/RegistryHandler.cs:189 |
|  | servizio o API | .github/workflows/stale.yml:15 | github.actions |  |  |

## 9. Entry points

### route

None.

### main

| module | symbol | at |
| --- | --- | --- |
| AutoDarkModeApp | AutoDarkModeApp/App.xaml.cs::OnLaunched | AutoDarkModeApp/App.xaml.cs:159 |
| AutoDarkModeSvc | AutoDarkModeSvc/Program.cs::Main | AutoDarkModeSvc/Program.cs:52 |
| AutoDarkModeShell | AutoDarkModeShell/Program.cs::Main | AutoDarkModeShell/Program.cs:36 |
| AutoDarkModeUpdater | AutoDarkModeUpdater/Program.cs::Main | AutoDarkModeUpdater/Program.cs:27 |
| adm-updater-rs | adm-updater-rs/src/main.rs::main | adm-updater-rs/src/main.rs:73 |
| adm-downloader-rs | adm-downloader-rs/src/main.rs::main | adm-downloader-rs/src/main.rs:59 |

### page

| name | module | title | template | symbol | at |
| --- | --- | --- | --- | --- | --- |
| AutoSwitchPage | AutoDarkModeApp | Auto Switch | AutoDarkModeApp/Views/AutoSwitchPage.xaml | AutoDarkModeApp/Views/AutoSwitchPage.xaml.cs::AutoSwitchPage | AutoDarkModeApp/Services/PageService.cs:15 |
| ConditionsPage | AutoDarkModeApp | Conditions | AutoDarkModeApp/Views/ConditionsPage.xaml | AutoDarkModeApp/Views/ConditionsPage.xaml.cs::ConditionsPage | AutoDarkModeApp/Services/PageService.cs:16 |
| HotkeysPage | AutoDarkModeApp | Hotkeys | AutoDarkModeApp/Views/HotkeysPage.xaml | AutoDarkModeApp/Views/HotkeysPage.xaml.cs::HotkeysPage | AutoDarkModeApp/Services/PageService.cs:17 |
| SystemAreasPage | AutoDarkModeApp | System areas | AutoDarkModeApp/Views/SystemAreasPage.xaml | AutoDarkModeApp/Views/SystemAreasPage.xaml.cs::SystemAreasPage | AutoDarkModeApp/Services/PageService.cs:18 |
| PersonalizationPage | AutoDarkModeApp | Personalization | AutoDarkModeApp/Views/PersonalizationPage.xaml | AutoDarkModeApp/Views/PersonalizationPage.xaml.cs::PersonalizationPage | AutoDarkModeApp/Services/PageService.cs:19 |
| ScriptsPage | AutoDarkModeApp | Scripts | AutoDarkModeApp/Views/ScriptsPage.xaml | AutoDarkModeApp/Views/ScriptsPage.xaml.cs::ScriptsPage | AutoDarkModeApp/Services/PageService.cs:20 |
| DonationPage | AutoDarkModeApp | Donate | AutoDarkModeApp/Views/DonationPage.xaml | AutoDarkModeApp/Views/DonationPage.xaml.cs::DonationPage | AutoDarkModeApp/Services/PageService.cs:21 |
| AboutPage | AutoDarkModeApp | About | AutoDarkModeApp/Views/AboutPage.xaml | AutoDarkModeApp/Views/AboutPage.xaml.cs::AboutPage | AutoDarkModeApp/Services/PageService.cs:22 |
| SettingsPage | AutoDarkModeApp | Settings | AutoDarkModeApp/Views/SettingsPage.xaml | AutoDarkModeApp/Views/SettingsPage.xaml.cs::SettingsPage | AutoDarkModeApp/Services/PageService.cs:23 |
| WallpaperPickerPage | AutoDarkModeApp | Background | AutoDarkModeApp/Views/WallpaperPickerPage.xaml | AutoDarkModeApp/Views/WallpaperPickerPage.xaml.cs::WallpaperPickerPage | AutoDarkModeApp/Services/PageService.cs:24 |
| ColorizationPage | AutoDarkModeApp | Accent color | AutoDarkModeApp/Views/ColorizationPage.xaml | AutoDarkModeApp/Views/ColorizationPage.xaml.cs::ColorizationPage | AutoDarkModeApp/Services/PageService.cs:25 |
| CursorsPage | AutoDarkModeApp | Mouse pointers | AutoDarkModeApp/Views/CursorsPage.xaml | AutoDarkModeApp/Views/CursorsPage.xaml.cs::CursorsPage | AutoDarkModeApp/Services/PageService.cs:26 |
| ThemePickerPage | AutoDarkModeApp | Theme | AutoDarkModeApp/Views/ThemePickerPage.xaml | AutoDarkModeApp/Views/ThemePickerPage.xaml.cs::ThemePickerPage | AutoDarkModeApp/Services/PageService.cs:27 |
| MainWindow | AutoDarkModeApp | Auto Dark Mode | AutoDarkModeApp/MainWindow.xaml | AutoDarkModeApp/MainWindow.xaml.cs::MainWindow | AutoDarkModeApp/MainWindow.xaml:38 |

### tray

| module | what | handler | at |
| --- | --- | --- | --- |
| AutoDarkModeSvc | Exit | AutoDarkModeSvc/Service.cs::RequestExit | AutoDarkModeSvc/Service.cs:154 |
| AutoDarkModeSvc | Open config directory | AutoDarkModeSvc/Service.cs::OpenConfigDir | AutoDarkModeSvc/Service.cs:155 |
| AutoDarkModeSvc | Force dark theme | AutoDarkModeSvc/Service.cs::ForceMode | AutoDarkModeSvc/Service.cs:156 |
| AutoDarkModeSvc | Force light theme | AutoDarkModeSvc/Service.cs::ForceMode | AutoDarkModeSvc/Service.cs:157 |
| AutoDarkModeSvc | Automatic theme switch toggle | AutoDarkModeSvc/Service.cs::ToggleAutoThemeSwitching | AutoDarkModeSvc/Service.cs:158 |
| AutoDarkModeSvc | Toggle theme | AutoDarkModeSvc/Service.cs::ToggleTheme | AutoDarkModeSvc/Service.cs:159 |
| AutoDarkModeSvc | Pause theme switch | AutoDarkModeSvc/Service.cs::PauseThemeSwitch | AutoDarkModeSvc/Service.cs:160 |
| AutoDarkModeSvc | Try to fix theme | AutoDarkModeSvc/Service.cs::TryFixTheme | AutoDarkModeSvc/Service.cs:161 |
| AutoDarkModeSvc | Left click on the icon opens the app | AutoDarkModeSvc/Service.cs::OpenApp | AutoDarkModeSvc/Service.cs:165 |

### ipc

| module | declared_in | transport | handler | at |
| --- | --- | --- | --- | --- |
| AutoDarkModeSvc | AutoDarkModeSvc/Communication/Command.cs:24 | named pipe admpipe_request_<username> with per-request admpipe_response_<id> | AutoDarkModeSvc/Communication/AsyncPipeServer.cs | AutoDarkModeSvc/Communication/AsyncPipeServer.cs:152 |

### scheduled

| module | declared_in | what | at |
| --- | --- | --- | --- |
| AutoDarkModeSvc | AutoDarkModeSvc/Timers/TimerFrequency.cs:22 | Main module timer, 60 s or the first command-line argument | AutoDarkModeSvc/Service.cs:97 |
| AutoDarkModeSvc | AutoDarkModeSvc/Timers/TimerFrequency.cs:27 | IO timer for the update check, 2 h | AutoDarkModeSvc/Service.cs:99 |
| AutoDarkModeSvc | AutoDarkModeSvc/Timers/TimerFrequency.cs:29 | Geoposition timer, 1 h | AutoDarkModeSvc/Service.cs:100 |
|  |  | Stale issue workflow, cron 42 16 * * * | .github/workflows/stale.yml:10 |

### event

| module | what | handler | at |
| --- | --- | --- | --- |
| AutoDarkModeSvc | config.yaml, scripts.yaml and location_data.yaml file watchers | AutoDarkModeSvc/Monitors/AdmConfigMonitor.cs::OnChangedConfigCached | AutoDarkModeSvc/Monitors/AdmConfigMonitor.cs:79 |
| AutoDarkModeSvc | battery status change | AutoDarkModeSvc/Handlers/SystemEventHandler.cs::PowerManager_BatteryStatusChanged | AutoDarkModeSvc/Handlers/SystemEventHandler.cs:128 |
| AutoDarkModeSvc | energy saver change | AutoDarkModeSvc/Handlers/SystemEventHandler.cs::EnergySaverRegistryChanged | AutoDarkModeSvc/Handlers/SystemEventHandler.cs:146 |
| AutoDarkModeSvc | session unlock and resume | AutoDarkModeSvc/Handlers/SystemEventHandler.cs::SystemEvents_Windows11_SessionSwitch | AutoDarkModeSvc/Handlers/SystemEventHandler.cs:226 |
| AutoDarkModeSvc | system time change | AutoDarkModeSvc/Handlers/SystemEventHandler.cs::RegisterTimeChangedEvent | AutoDarkModeSvc/Handlers/SystemEventHandler.cs:387 |
| AutoDarkModeSvc | night light registry value change via WMI | AutoDarkModeSvc/Governors/NightLightGovernor.cs::UpdateNightLightState | AutoDarkModeSvc/Governors/NightLightGovernor.cs:194 |
| AutoDarkModeSvc | ambient light sensor reading | AutoDarkModeSvc/Governors/AmbientLightGovernor.cs::OnReadingChanged | AutoDarkModeSvc/Governors/AmbientLightGovernor.cs:292 |
| AutoDarkModeSvc | global hotkey WM_HOTKEY | AutoDarkModeSvc/Service.cs::WndProc | AutoDarkModeSvc/Service.cs:488 |
| AutoDarkModeSvc | toast button activation | AutoDarkModeSvc/Handlers/ToastHandler.cs::HandleToastAction | AutoDarkModeSvc/Program.cs:217 |
| AutoDarkModeApp | config, script and location file watchers that refresh the pages | AutoDarkModeApp/Utils/Handlers/StateUpdateHandler.cs | AutoDarkModeApp/Utils/Handlers/StateUpdateHandler.cs:215 |

### cli

| module | command | role | at |
| --- | --- | --- | --- |
| AutoDarkModeSvc | AutoDarkModeSvc <milliseconds> | main timer override | AutoDarkModeSvc/Program.cs:193 |
| AutoDarkModeSvc | AutoDarkModeSvc /debug \| /trace | log level override | AutoDarkModeSvc/Program.cs:148 |
| AutoDarkModeShell | AutoDarkModeShell <command> [timeout] [--and-launch-service] | send one command to the service | AutoDarkModeShell/Program.cs:43 |
| AutoDarkModeShell | AutoDarkModeShell | interactive command picker | AutoDarkModeShell/Program.cs:101 |
| AutoDarkModeApp | AutoDarkModeApp <command> | jump list argument forwarded to the service | AutoDarkModeApp/App.xaml.cs:169 |
| adm-updater-rs | adm-updater-rs --notify <restartShell> <restartApp> | update run started by the service | adm-updater-rs/src/main.rs:86 |
| adm-updater-rs | adm-updater-rs --info | show licences | adm-updater-rs/src/main.rs:98 |
| adm-downloader-rs | adm-downloader-rs [installer args] | download and run the installer | adm-downloader-rs/src/main.rs:59 |
| adm-downloader-rs | adm-downloader-rs --updater-licenses | open the embedded licence page | adm-downloader-rs/src/main.rs:68 |

### workflow

| module | what | at |
| --- | --- | --- |
|  | Mark stale issues and pull requests, on schedule | .github/workflows/stale.yml:6 |

### test

| module | symbol | at | runner |
| --- | --- | --- | --- |
| adm-updater-rs | adm-updater-rs/src/comms.rs::test_message_capabilities | adm-updater-rs/src/comms.rs:130 | cargo test |
| adm-updater-rs | adm-updater-rs/src/extensions.rs::print_updater_paths | adm-updater-rs/src/extensions.rs:103 | cargo test |
| adm-updater-rs | adm-updater-rs/src/io_v2.rs::get_service_version | adm-updater-rs/src/io_v2.rs:337 | cargo test |
| adm-updater-rs | adm-updater-rs/src/io_v2.rs::test_dir_traverser | adm-updater-rs/src/io_v2.rs:345 | cargo test |
| adm-updater-rs | adm-updater-rs/src/io_v2.rs::clean_adm_test | adm-updater-rs/src/io_v2.rs:353 | cargo test |
| adm-updater-rs | adm-updater-rs/src/main.rs::test_adm_shutdown | adm-updater-rs/src/main.rs:408 | cargo test |
| adm-updater-rs | adm-updater-rs/src/main.rs::try_relaunch_adm | adm-updater-rs/src/main.rs:419 | cargo test |
| adm-updater-rs | adm-updater-rs/src/regedit.rs::change_version_test | adm-updater-rs/src/regedit.rs:45 | cargo test |

## 10. Routes and their callers

| kind | module | method | path | from | handler | at | caller | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| named_pipe | AutoDarkModeSvc | RPC | --switch | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:50 | AutoDarkModeApp/ViewModels/AutoSwitchViewModel.Postpone.cs:109 |  |
| named_pipe | AutoDarkModeSvc | RPC | --switch | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:50 | AutoDarkModeApp/Services/ThemeSwitchService.cs:9 |  |
| named_pipe | AutoDarkModeSvc | RPC | --swap |  | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:62 |  | No caller in the repository; reachable from AutoDarkModeShell's list or custom input. |
| named_pipe | AutoDarkModeSvc | RPC | --add-autostart | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:74 | AutoDarkModeApp/ViewModels/SettingsViewModel.cs:582 |  |
| named_pipe | AutoDarkModeSvc | RPC | --add-autostart | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:74 | AutoDarkModeApp/ViewModels/SettingsViewModel.cs:642 |  |
| named_pipe | AutoDarkModeSvc | RPC | --add-autostart | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:74 | AutoDarkModeApp/Utils/Handlers/AutostartHandler.cs:53 |  |
| named_pipe | AutoDarkModeSvc | RPC | --remove-autostart | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:81 | AutoDarkModeApp/ViewModels/SettingsViewModel.cs:607 |  |
| named_pipe | AutoDarkModeSvc | RPC | --get-autostart-state | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:88 | AutoDarkModeApp/ViewModels/SettingsViewModel.cs:258 |  |
| named_pipe | AutoDarkModeSvc | RPC | --validate-autostart | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:95 | AutoDarkModeApp/ViewModels/SettingsViewModel.cs:134 |  |
| named_pipe | AutoDarkModeSvc | RPC | --validate-autostart | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:95 | AutoDarkModeApp/Utils/Handlers/AutostartHandler.cs:36 |  |
| named_pipe | AutoDarkModeSvc | RPC | --location-access | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:110 | AutoDarkModeApp/ViewModels/AutoSwitchViewModel.TimeLocation.cs:95 |  |
| named_pipe | AutoDarkModeSvc | RPC | --location-access | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:110 | AutoDarkModeApp/ViewModels/AutoSwitchViewModel.TimeLocation.cs:137 |  |
| named_pipe | AutoDarkModeSvc | RPC | --location-access | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:110 | AutoDarkModeApp/ViewModels/AutoSwitchViewModel.TimeLocation.cs:238 |  |
| named_pipe | AutoDarkModeSvc | RPC | --geolocator-is-updating | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:134 | AutoDarkModeApp/ViewModels/AutoSwitchViewModel.TimeLocation.cs:115 |  |
| named_pipe | AutoDarkModeSvc | RPC | --check-for-update | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:154 | AutoDarkModeApp/ViewModels/SettingsViewModel.cs:510 |  |
| named_pipe | AutoDarkModeSvc | RPC | --check-for-update-notify | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:161 | AutoDarkModeApp/Utils/Handlers/Updater.cs:15 |  |
| named_pipe | AutoDarkModeSvc | RPC | --update | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:178 | AutoDarkModeApp/Utils/Handlers/Updater.cs:36 |  |
| named_pipe | AutoDarkModeSvc | RPC | --check-for-downgrade-notify | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:209 | AutoDarkModeApp/ViewModels/SettingsViewModel.cs:511 |  |
| named_pipe | AutoDarkModeSvc | RPC | --exit | AutoDarkModeUpdater | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:226 | AutoDarkModeUpdater/Program.cs:92 |  |
| named_pipe | AutoDarkModeSvc | RPC | --exit | adm-updater-rs | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:226 | adm-updater-rs/src/main.rs:173 |  |
| named_pipe | AutoDarkModeSvc | RPC | --restart | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:237 | AutoDarkModeApp/ViewModels/SettingsViewModel.cs:103 |  |
| named_pipe | AutoDarkModeSvc | RPC | --restart | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:237 | AutoDarkModeApp/ViewModels/SettingsViewModel.cs:380 |  |
| named_pipe | AutoDarkModeSvc | RPC | --test-error |  | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:248 |  | No caller in the repository; reachable from AutoDarkModeShell's list or custom input. |
| named_pipe | AutoDarkModeSvc | RPC | --alive | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:259 | AutoDarkModeApp/Services/ActivationService.cs:180 |  |
| named_pipe | AutoDarkModeSvc | RPC | --alive | AutoDarkModeUpdater | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:259 | AutoDarkModeUpdater/Program.cs:111 |  |
| named_pipe | AutoDarkModeSvc | RPC | --alive | adm-updater-rs | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:259 | adm-updater-rs/src/main.rs:183 |  |
| named_pipe | AutoDarkModeSvc | RPC | --alive | AutoDarkModeShell | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:259 | AutoDarkModeShell/Program.cs:74 |  |
| named_pipe | AutoDarkModeSvc | RPC | --light | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:269 | AutoDarkModeApp/App.xaml.cs:169 | Jump list entry created in ActivationService.cs (Command.Light / Command.Dark) and forwarded as a launch argument. |
| named_pipe | AutoDarkModeSvc | RPC | --dark | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:281 | AutoDarkModeApp/App.xaml.cs:169 | Jump list entry created in ActivationService.cs (Command.Light / Command.Dark) and forwarded as a launch argument. |
| named_pipe | AutoDarkModeSvc | RPC | --force-light |  | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:290 |  | No caller in the repository; reachable from AutoDarkModeShell's list or custom input. |
| named_pipe | AutoDarkModeSvc | RPC | --force-dark |  | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:303 |  | No caller in the repository; reachable from AutoDarkModeShell's list or custom input. |
| named_pipe | AutoDarkModeSvc | RPC | --no-force |  | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:313 |  | No caller in the repository; reachable from AutoDarkModeShell's list or custom input. |
| named_pipe | AutoDarkModeSvc | RPC | --toggle-skip-next | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:325 | AutoDarkModeApp/ViewModels/AutoSwitchViewModel.Postpone.cs:104 |  |
| named_pipe | AutoDarkModeSvc | RPC | --get-postpone-status | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:337 | AutoDarkModeApp/ViewModels/AutoSwitchViewModel.Postpone.cs:26 |  |
| named_pipe | AutoDarkModeSvc | RPC | --clear-postpone-queue | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:348 | AutoDarkModeApp/ViewModels/AutoSwitchViewModel.Postpone.cs:108 |  |
| named_pipe | AutoDarkModeSvc | RPC | --delay-by | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:358 | AutoDarkModeApp/ViewModels/AutoSwitchViewModel.Postpone.cs:100 |  |
| named_pipe | AutoDarkModeSvc | RPC | --get-requested-theme |  | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:379 |  | No caller in the repository; reachable from AutoDarkModeShell's list or custom input. |
| named_pipe | AutoDarkModeSvc | RPC | --get-colorization | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:390 | AutoDarkModeApp/ViewModels/ColorizationViewModel.cs:123 |  |
| named_pipe | AutoDarkModeSvc | RPC | --get-colorization | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:390 | AutoDarkModeApp/ViewModels/ColorizationViewModel.cs:211 |  |
| named_pipe | AutoDarkModeSvc | RPC | --detect-monitors | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:416 | AutoDarkModeApp/Views/WallpaperPickerPage.xaml.cs:35 |  |
| named_pipe | AutoDarkModeSvc | RPC | --clean-monitors | AutoDarkModeApp | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:427 | AutoDarkModeApp/Views/WallpaperPickerPage.xaml.cs:93 |  |
| named_pipe | AutoDarkModeSvc | RPC | --update-failed | AutoDarkModeUpdater | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:438 | AutoDarkModeUpdater/Program.cs:316 |  |
| named_pipe | AutoDarkModeSvc | RPC | --update-failed | adm-updater-rs | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:438 | adm-updater-rs/src/main.rs:338 |  |
| named_pipe | AutoDarkModeSvc | RPC | --get-learned-theme-names |  | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:446 |  | No caller in the repository; reachable from AutoDarkModeShell's list or custom input. |
| named_pipe | AutoDarkModeSvc | RPC | --test-notifications |  | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:457 |  | No caller in the repository; reachable from AutoDarkModeShell's list or custom input. |
| named_pipe | AutoDarkModeSvc | RPC | --test-notifications2 |  | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:468 |  | No caller in the repository; reachable from AutoDarkModeShell's list or custom input. |
| named_pipe | AutoDarkModeSvc | RPC | --test |  | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:483 |  | No caller in the repository; reachable from AutoDarkModeShell's list or custom input. |
| named_pipe | AutoDarkModeSvc | RPC | --test2 |  | AutoDarkModeSvc/Communication/MessageParser.cs::Parse | AutoDarkModeSvc/Communication/MessageParser.cs:495 |  | No caller in the repository; reachable from AutoDarkModeShell's list or custom input. |

## 11. Calls to external services

| kind | method | to | url | caller | at | note |
| --- | --- | --- | --- | --- | --- | --- |
| http | GET | GitHub | version.yaml (VersionQueryUrl or the default) | AutoDarkModeSvc/Handlers/UpdateHandler.cs::FetchVersionYaml | AutoDarkModeSvc/Handlers/UpdateHandler.cs:212 |  |
| http | GET | GitHub | changelog URL from version.yaml | AutoDarkModeSvc/Handlers/UpdateHandler.cs::GetPatchData | AutoDarkModeSvc/Handlers/UpdateHandler.cs:446 |  |
| http | GET | GitHub | update hash file | AutoDarkModeSvc/Handlers/UpdateHandler.cs::GetPatchData | AutoDarkModeSvc/Handlers/UpdateHandler.cs:452 |  |
| http | GET | GitHub | update zip archive | AutoDarkModeSvc/Handlers/UpdateHandler.cs::GetPatchData | AutoDarkModeSvc/Handlers/UpdateHandler.cs:474 |  |
| http | GET | GitHub | https://github.com/AutoDarkMode/Windows-Auto-Night-Mode/releases/download/11.1.1.1/AutoDarkMode_Setup_11.1.1.1_<arch>.exe | adm-downloader-rs/src/main.rs::download_file | adm-downloader-rs/src/main.rs:123 |  |
| http | GET | GitHub | <installer url>.sha256 | adm-downloader-rs/src/main.rs::fetch_expected_sha256 | adm-downloader-rs/src/main.rs:160 |  |
| browser_open |  | Paypal | https://www.paypal.com/donate/?hosted_button_id=H65KZYMHKCB6E | AutoDarkModeApp/Views/DonationPage.xaml.cs | AutoDarkModeApp/Views/DonationPage.xaml.cs:131 | Also opens https://github.com/sponsors/AutoDarkMode (line 126). |
| browser_open |  | GitHub | https://github.com/AutoDarkMode/Windows-Auto-Night-Mode/issues | AutoDarkModeApp/Utils/Handlers/Updater.cs | AutoDarkModeApp/Utils/Handlers/Updater.cs:83 |  |
| os_api |  | Windows PC | Windows.Devices.Geolocation.Geolocator | AutoDarkModeSvc/Handlers/LocationHandler.cs::UpdateGeoposition | AutoDarkModeSvc/Handlers/LocationHandler.cs:109 |  |
| os_api |  | Windows PC | Windows.Devices.Sensors.LightSensor | AutoDarkModeSvc/Governors/AmbientLightGovernor.cs::OnReadingChanged | AutoDarkModeSvc/Governors/AmbientLightGovernor.cs:292 |  |
| os_api |  | Windows PC | Task Scheduler logon task | AutoDarkModeSvc/Handlers/TaskSchdHandler.cs::CreateLogonTask | AutoDarkModeSvc/Handlers/TaskSchdHandler.cs:55 |  |
| os_api |  | Windows PC | ThemeManagerClass.ApplyTheme (COM) | AutoDarkModeSvc/Handlers/ThemeHandler.cs | AutoDarkModeSvc/Handlers/ThemeHandler.cs:230 |  |
| os_api |  | Windows PC | WMI RegistryValueChangeEvent | AutoDarkModeSvc/Handlers/WMIHandler.cs::CreateHKCURegistryValueMonitor | AutoDarkModeSvc/Handlers/WMIHandler.cs:33 |  |
| os_api |  | Windows PC | toast notifications | AutoDarkModeSvc/Handlers/ToastHandler.cs::InvokeDelayAutoSwitchNotifyToast | AutoDarkModeSvc/Handlers/ToastHandler.cs:90 |  |
| os_api |  | Windows PC | HKCU Themes\Personalize registry values | AutoDarkModeSvc/Handlers/RegistryHandler.cs::SetAppsTheme | AutoDarkModeSvc/Handlers/RegistryHandler.cs:189 |  |

## 12. Stores

| store | kind | declared_in | path_note | writes | reads |
| --- | --- | --- | --- | --- | --- |
| config.yaml | filesystem | AutoDarkModeLib/AdmConfigBuilder.cs:42 | %APPDATA%/AutoDarkMode/config.yaml (YAML via YamlDotNet) | AutoDarkModeLib/AdmConfigBuilder.cs:152, AutoDarkModeApp/ViewModels/SystemAreasViewModel.cs:153, AutoDarkModeSvc/Service.cs:396, AutoDarkModeSvc/Program.cs:119 | AutoDarkModeLib/AdmConfigBuilder.cs:169, AutoDarkModeSvc/Program.cs:103, AutoDarkModeSvc/Monitors/AdmConfigMonitor.cs:79, AutoDarkModeApp/Utils/Handlers/StateUpdateHandler.cs:87 |
| scripts.yaml | filesystem | AutoDarkModeLib/AdmConfigBuilder.cs:45 | %APPDATA%/AutoDarkMode/scripts.yaml, edited by hand; AdmConfigBuilder.SaveScripts has no caller |  | AutoDarkModeSvc/Program.cs:131, AutoDarkModeSvc/Monitors/AdmConfigMonitor.cs:158 |
| location_data.yaml | filesystem | AutoDarkModeLib/AdmConfigBuilder.cs:43 | %APPDATA%/AutoDarkMode/location_data.yaml | AutoDarkModeSvc/Handlers/LocationHandler.cs:78 | AutoDarkModeSvc/Program.cs:140, AutoDarkModeSvc/Monitors/AdmConfigMonitor.cs:145, AutoDarkModeApp/ViewModels/AutoSwitchViewModel.Core.cs:29 |
| postpone_data.yaml | filesystem | AutoDarkModeLib/AdmConfigBuilder.cs:46 | %APPDATA%/AutoDarkMode/postpone_data.yaml | AutoDarkModeSvc/Core/PostponeManager.cs:447 | AutoDarkModeSvc/Core/PostponeManager.cs:396 |
| update.yaml | filesystem | AutoDarkModeLib/AdmConfigBuilder.cs:44 | %APPDATA%/AutoDarkMode/update.yaml | AutoDarkModeSvc/Handlers/UpdateHandler.cs:82 | AutoDarkModeSvc/Modules/UpdaterModule.cs:36, AutoDarkModeApp/ViewModels/SettingsViewModel.cs:160 |
| service.log | filesystem | AutoDarkModeSvc/Core/LoggerSetup.cs:33 | %APPDATA%/AutoDarkMode/service.log (NLog) | AutoDarkModeSvc/Core/LoggerSetup.cs:33 |  |
| updater.log | filesystem | adm-updater-rs/src/main.rs:350 | <config dir>/AutoDarkMode/updater.log (fern) | adm-updater-rs/src/main.rs:350 |  |
| ADMTheme.theme | filesystem | AutoDarkModeLib/Helper.cs:50 | %LOCALAPPDATA%/Microsoft/Windows/Themes/ADMTheme.theme and the ADMUnmanaged copies | AutoDarkModeSvc/Handlers/ThemeFiles/ThemeFile.cs:238, AutoDarkModeSvc/Core/ThemeManager.cs:377 | AutoDarkModeSvc/Handlers/ThemeFiles/ThemeFile.cs:149, AutoDarkModeSvc/Handlers/ThemeHandler.cs:230 |
| adm-update-data | filesystem | AutoDarkModeLib/Helper.cs:215 | <install>/adm-update-data with update.zip and unpacked/ | AutoDarkModeSvc/Handlers/UpdateHandler.cs:505 | adm-updater-rs/src/io_v3.rs:61 |
| Windows personalization registry | os_config | AutoDarkModeSvc/Handlers/RegistryHandler.cs:186 | HKCU Software/Microsoft/Windows/CurrentVersion/Themes/Personalize and DWM keys | AutoDarkModeSvc/Handlers/RegistryHandler.cs:189, AutoDarkModeSvc/Handlers/RegistryHandler.cs:199, AutoDarkModeSvc/Handlers/RegistryHandler.cs:209 | AutoDarkModeSvc/Handlers/RegistryHandler.cs:243 |
| Logon task | os_config | AutoDarkModeSvc/Handlers/TaskSchdHandler.cs:33 | Windows Task Scheduler logon task that starts the service | AutoDarkModeSvc/Handlers/TaskSchdHandler.cs:55 | AutoDarkModeSvc/Handlers/AutostartHandler.cs:116 |
| App local settings | app_settings | AutoDarkModeApp/Services/LocalSettingsService.cs:15 | ApplicationData.GetForUnpackaged("AutoDarkMode", "Windows-Auto-Night-Mode") | AutoDarkModeApp/Services/ActivationService.cs:202 |  |

## 13. Configuration

| name | at | keys | note |
| --- | --- | --- | --- |
| appsettings.json | AutoDarkModeApp/appsettings.json:2 | LocalSettingsOptions |  |
| AdmConfig (config.yaml) | AutoDarkModeLib/Configs/AdmConfig.cs:25 |  | The whole user configuration; Updater.VersionQueryUrl, DownloadBaseUrl, ZipCustomUrl and HashCustomUrl override the update sources. |
| Install mode variables | AutoDarkModeLib/Helper.cs:221 | ProgramFiles(x86), ProgramFiles |  |
| Publish profiles | AutoDarkModeApp/Properties/PublishProfiles/AppPublish.pubxml:11 |  | Each published project has an x64 and an ARM64 FileSystem profile; AutoDarkModeApp.csproj:12 names win-$(Platform).pubxml, which is not tracked. |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | shell | needs | note | in_daodan | runner | scope | evidence | launcher | surface | interactive | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| builds |  |  |  | . | publish.bat | project | dichiarato | publish.bat:1 | REM DOTNET BUILD AND PUBLISH x86 | Publishes the app, service and shell for x64 and ARM64 and builds the Rust updater and downloader into bin/Publish. | yes | yes | `{"tools": [{"name": ".NET 9 SDK with the Windows App SDK and Windows 10 SDK 19041 workloads", "at": ".vsconfig:4"}, {"name": "cargo", "at": "publish.bat:13"}, {"name": "Rust target aarch64-pc-windows-msvc", "at": "publish.bat:14"}]}` | A Windows batch file; it calls dotnet publish with $(SolutionDir) in the profile path and copies the updater as AutoDarkModeUpdater.exe. | not measured |  |  |  |  |  |  |  |
| builds | AutoDarkModeApp |  | publish.bat | . | call, dotnet, publish, AutoDarkModeApp\AutoDarkModeApp.csproj, /p:PublishProfile=$(SolutionDir)AutoDarkModeApp\Properties\PublishProfiles\AppPublish.pubxml | project | dichiarato | publish.bat:2 | dotnet publish AutoDarkModeApp | Publishes AutoDarkModeApp self-contained for x64 into bin/Publish. |  | yes | `{"tools": [{"name": ".NET 9 SDK with the Windows App SDK and Windows 10 SDK 19041 workloads", "at": ".vsconfig:4"}]}` | $(SolutionDir) is not a cmd variable: MSBuild evaluates it, and it is empty when a single project is published outside Visual Studio; whether the profile path then resolves was not established. | not measured |  |  |  |  |  |  |  |
| builds | AutoDarkModeSvc |  | publish.bat | . | call, dotnet, publish, AutoDarkModeSvc\AutoDarkModeSvc.csproj, /p:PublishProfile=$(SolutionDir)\AutoDarkModeSvc\Properties\PublishProfiles\ServicePublish.pubxml | project | dichiarato | publish.bat:3 | dotnet publish AutoDarkModeSvc | Publishes AutoDarkModeSvc self-contained for x64 into bin/Publish. |  | yes | `{"tools": [{"name": ".NET 9 SDK with the Windows App SDK and Windows 10 SDK 19041 workloads", "at": ".vsconfig:4"}]}` | $(SolutionDir) is not a cmd variable: MSBuild evaluates it, and it is empty when a single project is published outside Visual Studio; whether the profile path then resolves was not established. | not measured |  |  |  |  |  |  |  |
| builds | AutoDarkModeShell |  | publish.bat | . | call, dotnet, publish, AutoDarkModeShell\AutoDarkModeShell.csproj, /p:PublishProfile=$(SolutionDir)\AutoDarkModeShell\Properties\PublishProfiles\ShellPublish.pubxml | project | dichiarato | publish.bat:4 | dotnet publish AutoDarkModeShell | Publishes AutoDarkModeShell self-contained for x64 into bin/Publish. |  | yes | `{"tools": [{"name": ".NET 9 SDK with the Windows App SDK and Windows 10 SDK 19041 workloads", "at": ".vsconfig:4"}]}` | $(SolutionDir) is not a cmd variable: MSBuild evaluates it, and it is empty when a single project is published outside Visual Studio; whether the profile path then resolves was not established. | not measured |  |  |  |  |  |  |  |
| builds | AutoDarkModeApp |  | publish.bat | . | call, dotnet, publish, AutoDarkModeApp\AutoDarkModeApp.csproj, /p:PublishProfile=$(SolutionDir)AutoDarkModeApp\Properties\PublishProfiles\AppPublishARM64.pubxml | project | dichiarato | publish.bat:8 | dotnet publish AutoDarkModeApp | Publishes AutoDarkModeApp self-contained for ARM64 into bin/Publish. |  | yes | `{"tools": [{"name": ".NET 9 SDK with the Windows App SDK and Windows 10 SDK 19041 workloads", "at": ".vsconfig:4"}]}` | $(SolutionDir) is not a cmd variable: MSBuild evaluates it, and it is empty when a single project is published outside Visual Studio; whether the profile path then resolves was not established. | not measured |  |  |  |  |  |  |  |
| builds | AutoDarkModeSvc |  | publish.bat | . | call, dotnet, publish, AutoDarkModeSvc\AutoDarkModeSvc.csproj, /p:PublishProfile=$(SolutionDir)\AutoDarkModeSvc\Properties\PublishProfiles\ServicePublishARM64.pubxml | project | dichiarato | publish.bat:9 | dotnet publish AutoDarkModeSvc | Publishes AutoDarkModeSvc self-contained for ARM64 into bin/Publish. |  | yes | `{"tools": [{"name": ".NET 9 SDK with the Windows App SDK and Windows 10 SDK 19041 workloads", "at": ".vsconfig:4"}]}` | $(SolutionDir) is not a cmd variable: MSBuild evaluates it, and it is empty when a single project is published outside Visual Studio; whether the profile path then resolves was not established. | not measured |  |  |  |  |  |  |  |
| builds | AutoDarkModeShell |  | publish.bat | . | call, dotnet, publish, AutoDarkModeShell\AutoDarkModeShell.csproj, /p:PublishProfile=$(SolutionDir)\AutoDarkModeShell\Properties\PublishProfiles\ShellPublishARM64.pubxml | project | dichiarato | publish.bat:10 | dotnet publish AutoDarkModeShell | Publishes AutoDarkModeShell self-contained for ARM64 into bin/Publish. |  | yes | `{"tools": [{"name": ".NET 9 SDK with the Windows App SDK and Windows 10 SDK 19041 workloads", "at": ".vsconfig:4"}]}` | $(SolutionDir) is not a cmd variable: MSBuild evaluates it, and it is empty when a single project is published outside Visual Studio; whether the profile path then resolves was not established. | not measured |  |  |  |  |  |  |  |
| builds | adm-updater-rs |  | publish.bat | . | cargo, build, --release, --manifest-path, adm-updater-rs\Cargo.toml | project | dichiarato | publish.bat:13 | cargo build --release --manifest-path adm-updater-rs\Cargo.toml | Builds the updater for x64 in release mode. |  |  |  | build.rs embeds the icon and manifest with winres and links the static VC runtime on Windows. | not measured |  |  |  |  |  |  |  |
| builds | adm-updater-rs |  | publish.bat | . | cargo, build, --release, --manifest-path, adm-updater-rs\Cargo.toml, --target, aarch64-pc-windows-msvc | project | dichiarato | publish.bat:14 | cargo build --release --manifest-path adm-updater-rs\Cargo.toml | Builds the updater for ARM64 in release mode. |  |  | `{"tools": [{"name": "Rust target aarch64-pc-windows-msvc", "at": "publish.bat:14"}]}` | build.rs embeds the icon and manifest with winres and links the static VC runtime on Windows. | not measured |  |  |  |  |  |  |  |
| builds | adm-downloader-rs |  | publish.bat | . | cargo, build, --release, --manifest-path, adm-downloader-rs\Cargo.toml | project | dichiarato | publish.bat:15 | cargo build --release --manifest-path adm-downloader-rs\Cargo.toml | Builds the installer downloader in release mode. |  |  |  | build.rs embeds the icon and manifest with winres and links the static VC runtime on Windows. | not measured |  |  |  |  |  |  |  |
| builds | adm-updater-rs |  |  | adm-updater-rs | cargo, build | project | dichiarato | adm-updater-rs/.vscode/tasks.json:6 | "command": "build" | Default VS Code build task of the updater (debug build). |  |  |  |  | not measured |  |  |  |  |  |  |  |
| tests | adm-updater-rs |  |  | adm-updater-rs | cargo, test | convention | dichiarato | adm-updater-rs/Cargo.toml:2 | name = "adm-updater-rs" | Runs the #[test] functions of the updater. |  |  |  | Not hermetic: comms::test_message_capabilities sends --alive to a running service, main.rs tests shut down and relaunch an installed Auto Dark Mode, and regedit::change_version_test writes HKEY_USERS; they only make sense on Windows with Auto Dark Mode installed. | not measured | cargo test | integration | adm-updater-rs/src/io_v2.rs:345, adm-updater-rs/src/comms.rs:130, adm-updater-rs/src/main.rs:408 |  |  |  |  |
| debug | adm-updater-rs |  |  | adm-updater-rs |  | project | dichiarato | adm-updater-rs/.vscode/launch.json:12 | Debug executable 'adm-updater-rs' | Builds and debugs the updater binary with CodeLLDB. |  |  |  | Runs the full update flow with no arguments: it tries to stop and patch an installed Auto Dark Mode. | not measured |  |  |  | `{"tool": "vscode", "type": "lldb", "request": "launch", "cargo": ["build", "--bin=adm-updater-rs", "--package=adm-updater-rs"]}` |  |  |  |
| debug | adm-updater-rs |  |  | adm-updater-rs |  | project | dichiarato | adm-updater-rs/.vscode/launch.json:31 | Debug unit tests in executable 'adm-updater-rs' | Builds the updater tests and debugs them with CodeLLDB. |  |  |  |  | not measured |  |  |  | `{"tool": "vscode", "type": "lldb", "request": "launch", "cargo": ["test", "--no-run", "--bin=adm-updater-rs", "--package=adm-updater-rs"]}` |  |  |  |
| debug | adm-updater-rs |  |  | adm-updater-rs |  | project | dichiarato | adm-updater-rs/.vscode/launch.json:48 | "name": "Debug Rust" | Debugs the debug build of the updater with the Visual Studio debugger after the default cargo build task. |  |  | `{"commands": [{"name": "builds of adm-updater-rs (cargo build task)", "at": "adm-updater-rs/.vscode/tasks.json:6"}]}` |  | not measured |  |  |  | `{"tool": "vscode", "type": "cppvsdbg", "request": "launch", "program": "${workspaceRoot}/target/debug/adm-updater-rs.exe", "preLaunchTask": "${defaultBuildTask}"}` |  |  |  |
| starts | AutoDarkModeApp | Settings app |  | AutoDarkModeApp | dotnet, run | convention | dichiarato | AutoDarkModeApp/AutoDarkModeApp.csproj:3 | <OutputType>WinExe</OutputType> | Builds and opens the WinUI settings app; at start it launches the service from adm-app/core when it is not running. |  |  | `{"tools": [{"name": ".NET 9 SDK with the Windows App SDK and Windows 10 SDK 19041 workloads", "at": ".vsconfig:4"}], "files": [{"name": "bin/Debug/adm-app/core/AutoDarkModeSvc.exe", "at": "AutoDarkModeLib/Helper.cs:168"}]}` | Helper.GetValidatedBasePath (AutoDarkModeLib/Helper.cs:145) throws unless the executable sits in an adm-app/ui or adm-app/core folder; the Debug OutputPath of the project puts it there. The app builds to bin/Debug/adm-app/ui (csproj line 29); it skips starting the service when a debugger is attached (ActivationService.cs:157). No port: the app talks to the service over a named pipe. Whether dotnet run packages the app as MSIX (EnableMsixTooling without a Package.appxmanifest) was not established. | not measured |  |  |  |  | windows |  |  |
| starts | AutoDarkModeSvc | Tray menu |  | AutoDarkModeSvc | dotnet, run | convention | dichiarato | AutoDarkModeSvc/AutoDarkModeSvc.csproj:4 | <OutputType>WinExe</OutputType> | Builds and starts the tray service, which creates %APPDATA%/AutoDarkMode, loads config.yaml and opens the named-pipe API. |  |  | `{"tools": [{"name": ".NET 9 SDK with the Windows App SDK and Windows 10 SDK 19041 workloads", "at": ".vsconfig:4"}]}` | Helper.GetValidatedBasePath (AutoDarkModeLib/Helper.cs:145) throws unless the executable sits in an adm-app/ui or adm-app/core folder; the Debug OutputPath of the project puts it there. The Debug output is bin/Debug/adm-app/core (csproj line 40). An optional first argument overrides the main timer in milliseconds (Program.cs:193). No port: the API is the named pipe admpipe_request_<user>. | not measured |  |  |  |  | windows |  |  |
| starts | AutoDarkModeShell | Command shell |  | AutoDarkModeShell | dotnet, run | convention | dichiarato | AutoDarkModeShell/AutoDarkModeShell.csproj:4 | <OutputType>Exe</OutputType> | Opens the interactive command picker that sends commands to the running service. |  |  | `{"tools": [{"name": ".NET 9 SDK with the Windows App SDK and Windows 10 SDK 19041 workloads", "at": ".vsconfig:4"}], "services": [{"name": "Auto Dark Mode service (starts of AutoDarkModeSvc)", "at": "AutoDarkModeComms/PipeClient.cs:30"}]}` | With a command as first argument it sends that one command and exits (Program.cs:66); --and-launch-service starts the service first. | not measured |  |  |  |  |  | yes |  |
| starts | adm-downloader-rs | Installer downloader |  | adm-downloader-rs | adm-downloader-rs, /verysilent | project | dichiarato | adm-downloader-rs/README.md:10 | adm-downloader-rs /verysilent | Downloads the Auto Dark Mode 11.1.1.1 installer for the machine's architecture from GitHub, verifies it and runs it silently. |  |  | `{"commands": [{"name": "builds of adm-downloader-rs", "at": "publish.bat:15"}]}` | Needs network access to github.com and installs Auto Dark Mode on the machine; the release URL is fixed in src/main.rs:76. | not measured |  |  |  |  |  |  | yes |
| debug | AutoDarkModeApp |  |  | AutoDarkModeApp |  | project | dichiarato | AutoDarkModeApp/Properties/launchSettings.json:3 | "AutoDarkModeApp" | Visual Studio launch profile that builds and debugs AutoDarkModeApp. |  |  |  |  | not measured |  |  |  | `{"tool": "Visual Studio", "type": "Project", "profile": "AutoDarkModeApp", "workingDirectory": "..\\bin\\Debug\\adm-app\\"}` | windows |  |  |
| debug | AutoDarkModeSvc |  |  | AutoDarkModeSvc |  | project | dichiarato | AutoDarkModeSvc/Properties/launchSettings.json:3 | "AutoDarkModeSvc" | Visual Studio launch profile that builds and debugs AutoDarkModeSvc. |  |  |  |  | not measured |  |  |  | `{"tool": "Visual Studio", "type": "Project", "profile": "AutoDarkModeSvc", "nativeDebugging": false}` | windows |  |  |
| debug | AutoDarkModeShell |  |  | AutoDarkModeShell |  | project | dichiarato | AutoDarkModeShell/Properties/launchSettings.json:3 | "AutoDarkModeShell" | Visual Studio launch profile that builds and debugs AutoDarkModeShell. |  |  |  |  | not measured |  |  |  | `{"tool": "Visual Studio", "type": "Project", "profile": "AutoDarkModeShell"}` |  |  |  |
| builds | AutoDarkModeComms |  |  | AutoDarkModeComms | dotnet, build | convention | dichiarato | AutoDarkModeComms/AutoDarkModeComms.csproj:4 | <OutputType>Library</OutputType> | Compiles the pipe client library; it has no tests of its own. |  |  |  |  | not measured |  |  |  |  |  |  |  |
| builds | AutoDarkModeLib |  |  | AutoDarkModeLib | dotnet, build | convention | dichiarato | AutoDarkModeLib/AutoDarkModeLib.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Compiles the shared library; it has no tests of its own. |  |  |  |  | not measured |  |  |  |  |  |  |  |
| builds | AutoDarkModeUpdater |  |  | AutoDarkModeUpdater | dotnet, build | convention | dichiarato | AutoDarkModeUpdater/AutoDarkModeUpdater.csproj:4 | <OutputType>WinExe</OutputType> | Compiles the legacy updater project. |  |  |  | The project is outside WindowsAutoDarkMode.slnx and targets net5.0 while referencing the net9.0 AutoDarkModeComms (AutoDarkModeUpdater.csproj:5 and :29), so the build may stop at restore; see its not_started gap. | not measured |  |  |  |  |  |  |  |
| starts | adm-updater-rs |  |  | adm-updater-rs | cargo, run | convention | dichiarato | adm-updater-rs/Cargo.toml:2 | name = "adm-updater-rs" | Runs the updater from source; it stops the running Auto Dark Mode, swaps adm-app with adm-update-data/unpacked and relaunches it. |  |  |  | Destructive outside an installed Auto Dark Mode: it expects adm-app and adm-update-data next to its working directory (extensions.rs:87, 93). | not measured |  |  |  |  |  |  |  |
| starts | adm-downloader-rs |  |  | adm-downloader-rs | cargo, run | convention | dichiarato | adm-downloader-rs/Cargo.toml:2 | name = "adm-downloader-rs" | Runs the installer downloader from source (src/main.rs). |  |  |  |  | not measured |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | surface | before | rests_on | needs | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Settings app | . | bin\Debug\adm-app\ui\AutoDarkModeApp.exe | proposal | proposto | Builds the solution and opens the settings app, which starts the tray service. | No file starts the parts together; a Debug build of the solution puts the app in bin/Debug/adm-app/ui and the service in bin/Debug/adm-app/core, and the app starts the service from there. | yes | windows | `[{"root": ".", "argv": ["dotnet", "build", "WindowsAutoDarkMode.slnx"], "declared_in": "WindowsAutoDarkMode.slnx:1"}]` | AutoDarkModeApp/AutoDarkModeApp.csproj:29, AutoDarkModeSvc/AutoDarkModeSvc.csproj:46, AutoDarkModeLib/Helper.cs:168, AutoDarkModeApp/Services/ActivationService.cs:164, WindowsAutoDarkMode.slnx:30 | `{"tools": [{"name": ".NET 9 SDK with the Windows App SDK and Windows 10 SDK 19041 workloads", "at": ".vsconfig:4"}]}` | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ProgramFiles(x86) | Windows Program Files folder, compared with the installation folder to tell a per-user from an all-users install. | no | AutoDarkModeLib | starts | AutoDarkModeLib/Helper.cs:221 | no | in-app updates are refused for an installation under Program Files |  |  |
| ProgramFiles | Windows Program Files folder, compared with the installation folder to tell a per-user from an all-users install. | no | AutoDarkModeLib | starts | AutoDarkModeLib/Helper.cs:222 | no | in-app updates are refused for an installation under Program Files |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| IThemeManager2Bridge executable | AutoDarkModeSvc/Handlers/ThemeDllHandler.cs launches core/IThemeManager2Bridge, which is not built from this repository, and no code calls SetThemeViaBridge; no node or flow is drawn for it |
| translation synchronisation | crowdin.yml names /AutoDarkModeLib/Properties/Resources.resx, which does not exist, and the README points to Weblate; no flow can be cited |
| donation and community links | the Donate and About pages open PayPal, GitHub Sponsors, Telegram and wiki links in the browser; they are links, not services the program uses, so no external node is drawn and the payments area is absent |
| app local settings store | LocalSettingsService keeps app-only values (for example TwelveHourClock) in ApplicationData.GetForUnpackaged; where Windows App SDK stores them for an unpackaged app was not established, so it is not a node |
| unshipped code | AutoDarkModeComms/ZeroMQClient.cs and AutoDarkModeSvc/Communication/ZeroMQServer.cs are fully commented out; AutoDarkModeUpdater (Legacy updater) is not in the solution and cannot restore against the net9.0 AutoDarkModeComms; no flow uses them |
| documentation, assets and repository metadata | docs/, Wiki/, .github/README.md, .github/assets/, .github/ISSUE_TEMPLATE/, .github/FUNDING.yml, CODEOWNERS, PRIVACY.md, CODE_OF_CONDUCT.md and LICENSE are documentation; the root .ico files are icons embedded at build; version.xml is an old version file that no code reads |
| postpone modules and governors are not separate nodes | the idle, process block list and GPU modules and the three governors are kept inside Switch scheduler, the job a person names; docs/backend-flow.md describes them |
| the switch components are not separate nodes | apps, system, wallpaper, accent colour, cursor, colour filter, taskbar, touch keyboard and script components stay inside Theme switching engine; each writes the registry, a COM interface or the theme file of Windows PC |

### Of the graph

| what | class |
| --- | --- |
| No HTTP routes: the service API is a named pipe; its 35 command strings are listed in routes with method RPC and joined to their callers. | no_http_server |
| AutoDarkModeShell can send every command marked [Includable] in Command.cs and any custom text (Program.cs:112, 118); these generic calls are not enumerated per command. | generic_caller |
| The IThemeManager2Bridge executable launched by ThemeDllHandler.cs:37 is not built here, and the method that launches it has no caller. | outside_repository |
| ZeroMQClient.cs and ZeroMQServer.cs are commented out; Command.cs still declares DefaultPort 54345, which nothing uses. | dead_code |
| AutoDarkModeUpdater (net5.0) references AutoDarkModeComms (net9.0), is not in WindowsAutoDarkMode.slnx and its publish line is commented out. | not_buildable |
| Hyperlinks written in XAML (About page credits, Telegram, wiki and discussion links on Scripts and Auto Switch pages) are not listed as external calls; only links opened from code are. | not_enumerated |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Auto Dark Mode has no login | All parts run locally for the signed-in Windows user; the pipe name carries the user name and nothing asks for credentials. | no_login |
| AutoDarkModeApp | AutoDarkModeApp has no tests | No test project or test file exists for the app. | no_tests |
| AutoDarkModeComms | AutoDarkModeComms has no tests | No test project or test file exists for the pipe client. | no_tests |
| AutoDarkModeLib | AutoDarkModeLib has no tests | No test project or test file exists for the configuration library. | no_tests |
| AutoDarkModeShell | AutoDarkModeShell has no tests | No test project or test file exists for the shell. | no_tests |
| AutoDarkModeSvc | AutoDarkModeSvc has no tests | No test project or test file exists for the service; WindowsAutoDarkMode.slnx lists no test project. | no_tests |
| AutoDarkModeUpdater | AutoDarkModeUpdater has no tests | No test files exist for the legacy updater. | no_tests |
| adm-downloader-rs | adm-downloader-rs has no tests | src/main.rs has no #[test] function. | no_tests |
| AutoDarkModeApp | Settings app has no interface tests | No UI automation (WinAppDriver, FlaUI, Playwright) or test project exists in the repository. | no_ui_tests |
| AutoDarkModeSvc | Tray menu has no interface tests | No UI automation (WinAppDriver, FlaUI, Playwright) or test project exists in the repository. | no_ui_tests |
| adm-downloader-rs | Installer downloader has no interface tests | No UI automation (WinAppDriver, FlaUI, Playwright) or test project exists in the repository. | no_ui_tests |
| AutoDarkModeUpdater | AutoDarkModeUpdater is not started | Legacy .NET 5 updater outside WindowsAutoDarkMode.slnx; its publish line is commented out (publish.bat:5) and it references the net9.0 AutoDarkModeComms, so it cannot restore. The shipped updater is adm-updater-rs. | not_started |
| adm-downloader-rs | adm-downloader-rs has no debug configuration | No launch configuration exists and Rust has no attach convention to propose. | no_debug |
| adm-updater-rs | launch_vscode.bat (code .), rustfmt.toml and about.toml | Opening the editor, formatter settings and the cargo-about licence template that produced license.html; none is a test, start, build, preparation or debug, and the cargo about command itself is not written in the repository. | other_kind |
|  | .github/workflows/stale.yml and crowdin.yml | Repository maintenance (stale issue labelling with GITHUB_TOKEN) and translation upload configuration; no CI workflow builds or tests the code. | other_kind |
|  | installer and store packaging | The Inno Setup installer AutoDarkMode_Setup_*.exe that adm-downloader-rs fetches and the Microsoft Store package are built outside this repository; no setup script or packaging project is tracked. | outside_repository |
| AutoDarkModeSvc | IThemeManager2Bridge | ThemeDllHandler.cs:37 launches core/IThemeManager2Bridge, which is not built here. | outside_repository |
| AutoDarkModeApp | publish profile win-$(Platform).pubxml | AutoDarkModeApp.csproj:12 names Properties\PublishProfiles\win-$(Platform).pubxml, which is not tracked; publish.bat passes AppPublish.pubxml explicitly, so only a publish without that property would hit the missing file. | not_established |
