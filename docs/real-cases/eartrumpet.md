# EarTrumpet desktop app (`eartrumpet`)

Written by `python tests/references/case_pages.py` from the references in `examples/eartrumpet/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/File-New-Project/EarTrumpet |
| commit | e6d957f75bdba105cf580d379d5f5e2591af652d |
| licence | MIT text with an exclusion for Yellow Elephant Productions, Tidal Media Inc., and Articent Group LLC (LICENSE:1–15) |
| why | Native x86 Windows audio utility with .NET Framework WPF tray and mixer, Core Audio and Win32 interop, a separate WPF color inspection tool, and a Desktop Bridge package. The Visual Studio solution has local and packaged debug modes, NuGet restore, and distinct Store, AppInstaller, and Chocolatey build paths. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 14 |
| flows | 6 |
| flow steps | 17 |
| modules | 3 |
| entry points | 6 |
| routes joined to callers | 0 |
| external calls | 4 |
| stores | 1 |
| declared commands | 10 |
| proposed commands | 2 |
| environment variables | 3 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | what | members | proof | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EarTrumpet desktop app | applicazione |  | WPF startup initializes settings and reporting, enforces one instance, and initializes Windows audio and the tray. | EarTrumpet/App.xaml, EarTrumpet/App.xaml.cs, EarTrumpet/Extensibility | `[{"at": "EarTrumpet/App.xaml.cs:45", "has": "void OnAppStartup"}]` |  |  |  |  |
| Tray mixer and settings | schermata |  | Notification-area flyout, full mixer, settings window and global shortcut actions. | EarTrumpet/UI, EarTrumpet/AppSettings.cs | `[{"at": "EarTrumpet/App.xaml.cs:91", "has": "new FlyoutWindow"}]` |  |  |  |  |
| Audio device and session control | funzionalità |  | Enumerates playback endpoints and sessions and invokes Windows Core Audio for volume, mute and routing. | EarTrumpet/DataModel/WindowsAudio, EarTrumpet/Interop/MMDeviceAPI | `[{"at": "EarTrumpet/DataModel/WindowsAudio/Internal/AudioDeviceSession.cs:52", "has": "_simpleVolume.SetMasterVolume"}]` |  |  |  |  |
| Settings storage | funzionalità |  | Uses Windows package-local storage when the process has package identity, and HKCU for unpackaged launches. | EarTrumpet/DataModel/Storage | `[{"at": "EarTrumpet/DataModel/Storage/StorageFactory.cs:9", "has": "new Internal.WindowsStorageSettingsBag()"}]` |  |  |  |  |
| Error reporter | funzionalità |  | Bugsnag reporting, local diagnostics and trace capture. | EarTrumpet/Diagnosis | `[{"at": "EarTrumpet/Diagnosis/ErrorReporter.cs:48", "has": "_bugsnagClient?.Notify"}]` |  |  |  |  |
| Color tool | applicazione |  | Separate WPF developer tool with its own main window. | EarTrumpet.ColorTool | `[{"at": "EarTrumpet.ColorTool/App.xaml:5", "has": "StartupUri=\"MainWindow.xaml\""}]` |  |  |  |  |
| Desktop packaging | altro |  | Desktop Bridge packages the WPF app with a startup task. Release scripts also package the unpackaged executable for Chocolatey. | EarTrumpet.Package, Packaging, .chocolatey, EarTrumpet.vs15.sln | `[{"at": "EarTrumpet.Package/EarTrumpet.Package.wapproj:47", "has": "ProjectReference Include="}]` |  |  |  |  |
| Windows build and distribution | altro |  | Builds x86 channel artifacts and runs separate signing and publishing stages. | .github/workflows, .azure-pipelines.yml, GitVersion.yml | `[{"at": ".github/workflows/main.yml:34", "has": "channel: [AppInstaller, Store, Chocolatey]"}]` |  |  |  |  |
| Windows user | attore | external | Uses the Windows mixer, tray UI and settings. |  | `[{"at": "EarTrumpet/App.xaml.cs:91", "has": "new FlyoutWindow"}]` |  |  |  |  |
| Windows PC | dispositivo | external | Windows desktop host providing shell startup and the audio stack. |  | `[{"at": "EarTrumpet.Package/Package.appxmanifest:10", "has": "Name=\"Windows.Desktop\""}]` |  |  |  |  |
| Windows Core Audio | servizio o API | external | OS audio controls for devices and app sessions. |  | `[{"at": "EarTrumpet/DataModel/WindowsAudio/Internal/AudioDeviceSession.cs:52", "has": "SetMasterVolume"}]` | piattaforma di integrazione | Device and session volume and routing | Windows COM interop |  |
| Windows settings store | filesystem | external | Windows local settings or the per-user registry according to packaging identity. |  | `[{"at": "EarTrumpet/DataModel/Storage/StorageFactory.cs:9", "has": "new Internal.RegistrySettingsBag()"}]` |  |  |  |  |
| Bugsnag | servizio o API | external | Receives configured application error reports. |  | `[{"at": "EarTrumpet/README.md:56", "has": "notify.bugsnag.com"}]` | provider | Error reporting | Bugsnag .NET SDK over TLS | bugsnag |
| Github Actions | servizio o API | external | Runs Windows build and distribution jobs upon configured repository events. |  | `[{"at": ".github/workflows/main.yml:1", "has": "name: EarTrumpet-CI"}]` | provider | CI and distribution automation | GitHub Actions workflow | github.actions |

## 4. Flows

### Windows tray startup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Windows PC, EarTrumpet desktop app, Audio device and session control, Tray mixer and settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Windows PC | Windows launches the packaged application |

**Effects**

| node | what |
| --- | --- |
| Tray mixer and settings | Mixer flyout and notification tray initialized |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows PC | EarTrumpet desktop app | Packaged startup task | attiva | EarTrumpet.Package/Package.appxmanifest:30 | StartupTask TaskId="EarTrumpet" |
| 2 | EarTrumpet desktop app | Audio device and session control | Initialize playback device manager | chiama | EarTrumpet/App.xaml.cs:82 | WindowsAudioFactory.Create |
| 3 | EarTrumpet desktop app | Tray mixer and settings | Create shell notification icon and mixer | chiama | EarTrumpet/App.xaml.cs:86 | new ShellNotifyIcon |

### Per-application volume adjustment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Windows user, Tray mixer and settings, Audio device and session control, Windows Core Audio |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Windows user | Adjust application volume |

**Effects**

| node | what |
| --- | --- |
| Windows Core Audio | Session volume updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows user | Tray mixer and settings | Change a session volume from the mixer | attiva | EarTrumpet/UI/Views/AppItemView.xaml:86 | Value="{Binding Volume, Mode=TwoWay}" |
| 2 | Tray mixer and settings | Audio device and session control | Update application session volume | chiama | EarTrumpet/DataModel/WindowsAudio/Internal/AudioDeviceSession.cs:52 | _simpleVolume.SetMasterVolume |
| 3 | Audio device and session control | Windows Core Audio | Write new session master volume | scrive | EarTrumpet/DataModel/WindowsAudio/Internal/AudioDeviceSession.cs:52 | _simpleVolume.SetMasterVolume |

### Per-application output routing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Windows user, Tray mixer and settings, Audio device and session control, Windows Core Audio |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Windows user | Chooses an output device for an individual application session. |

**Effects**

| node | what |
| --- | --- |
| Windows Core Audio | Windows persists the requested output endpoint for the application. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows user | Tray mixer and settings | Choose an output device from the mixer | attiva | EarTrumpet/UI/ViewModels/DeviceCollectionViewModel.cs:195 | app.MoveToDevice(device?.Id |
| 2 | Tray mixer and settings | Audio device and session control | Request application session movement | chiama | EarTrumpet/UI/ViewModels/AppItemViewModel.cs:114 | MoveToDevice(id, hide) |
| 3 | Audio device and session control | Windows Core Audio | Persist endpoint for an individual application | scrive | EarTrumpet/DataModel/WindowsAudio/Internal/AudioPolicyConfigService.cs:59 | SetPersistedDefaultAudioEndpoint |

### Packaged and unpackaged settings

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | EarTrumpet desktop app, Settings storage, Windows settings store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | EarTrumpet desktop app | Initialize persistent preferences |

**Effects**

| node | what |
| --- | --- |
| Settings storage | Preferences read or saved using Windows storage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | EarTrumpet desktop app | Settings storage | Initialize app settings during startup | chiama | EarTrumpet/App.xaml.cs:55 | Settings = new AppSettings() |
| 2 | Windows settings store | Settings storage | Read packaged app preferences from local settings | legge | EarTrumpet/DataModel/Storage/Internal/WindowsStorageSettingsBag.cs:69 | _appDataManager.LocalSettings.Values[key] |
| 3 | Settings storage | Windows settings store | Persist settings in the unpackaged registry store | scrive | EarTrumpet/DataModel/Storage/Internal/RegistrySettingsBag.cs:73 | regKey.SetValue(key, value) |

### Configured error reporting

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | EarTrumpet desktop app, Error reporter, Bugsnag |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | EarTrumpet desktop app | Reporter initialized during startup |

**Effects**

| node | what |
| --- | --- |
| Bugsnag | Receives a report when client initialization and reporting policy permit it |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | EarTrumpet desktop app | Error reporter | Initialize the Bugsnag client when telemetry is enabled | chiama | EarTrumpet/Diagnosis/ErrorReporter.cs:25 | _settings.IsTelemetryEnabled |
| 2 | Error reporter | Bugsnag | Send reported warning via the configured client | chiama | EarTrumpet/Diagnosis/ErrorReporter.cs:48 | _bugsnagClient?.Notify |

### Windows release artifact build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Windows build and distribution, EarTrumpet desktop app, Desktop packaging |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Run CI on configured repository events |

**Effects**

| node | what |
| --- | --- |
| Desktop packaging | Release packages staged for follow-on signing or upload |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Windows build and distribution | Push or pull request triggers CI | attiva | .github/workflows/main.yml:3 | push: |
| 2 | Windows build and distribution | EarTrumpet desktop app | Produce loose x86 executable for Chocolatey | chiama | .github/workflows/main.yml:158 | msbuild EarTrumpet/EarTrumpet.csproj |
| 3 | Windows build and distribution | Desktop packaging | Create Windows package uploads and sideload bundles | chiama | .github/workflows/main.yml:174 | msbuild EarTrumpet.Package/EarTrumpet.Package.wapproj |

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
| dotnet-project | EarTrumpet | EarTrumpet/EarTrumpet.csproj |
| dotnet-project | EarTrumpet.ColorTool | EarTrumpet.ColorTool/EarTrumpet.ColorTool.csproj |
| dotnet-project | EarTrumpet.Package | EarTrumpet.Package/EarTrumpet.Package.wapproj |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EarTrumpet | windows | EarTrumpet | msbuild | EarTrumpet/EarTrumpet.csproj |  | csharp, xml | wpf, .NET Framework, nuget, Core Audio, Bugsnag, Newtonsoft.Json, XamlAnimatedGif, GitVersionTask | yes | WPF tray app for Windows that controls the volume of each audio device and application through Core Audio. |
| EarTrumpet.ColorTool | tooling | EarTrumpet.ColorTool | msbuild | EarTrumpet.ColorTool/EarTrumpet.ColorTool.csproj |  | csharp, xml | wpf, .NET Framework | no | Developer WPF tool that lists the system and theme colors EarTrumpet draws with, searchable by name. |
| EarTrumpet.Package | config | EarTrumpet.Package | msbuild | EarTrumpet.Package/EarTrumpet.Package.wapproj |  | xml | msbuild, desktop-bridge, windows-sdk | no | Desktop Bridge packaging project: the appx manifest, assets and startup task that package EarTrumpet for the Store and AppInstaller. |

## 7. Edges between modules

| kind | from | to | at |
| --- | --- | --- | --- |
| project-reference | EarTrumpet.ColorTool | EarTrumpet | EarTrumpet.ColorTool/EarTrumpet.ColorTool.csproj:77 |
| project-reference | EarTrumpet.Package | EarTrumpet | EarTrumpet.Package/EarTrumpet.Package.wapproj:47 |

## 8. External services and projects

| name | type | used_by | registry |
| --- | --- | --- | --- |
| Windows Core Audio | servizio o API | EarTrumpet/DataModel/WindowsAudio/Internal/AudioDeviceSession.cs:52, EarTrumpet/DataModel/WindowsAudio/Internal/AudioDeviceManager.cs:131 |  |
| Bugsnag | servizio o API | EarTrumpet/Diagnosis/ErrorReporter.cs:48 | bugsnag |
| Github Actions | servizio o API | .github/workflows/main.yml:1 | github.actions |

## 9. Entry points

### main

| module | at | symbol |
| --- | --- | --- |
| EarTrumpet | EarTrumpet/App.xaml.cs:45 | EarTrumpet/App.xaml.cs::OnAppStartup |
| EarTrumpet.ColorTool | EarTrumpet.ColorTool/App.xaml:5 |  |
| EarTrumpet.Package | EarTrumpet.Package/Package.appxmanifest:30 |  |

### page

| name | module | at |
| --- | --- | --- |
| Tray volume flyout | EarTrumpet | EarTrumpet/App.xaml.cs:91 |
| Full mixer | EarTrumpet | EarTrumpet/App.xaml.cs:278 |
| Settings | EarTrumpet | EarTrumpet/App.xaml.cs:263 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | caller | operation | note |
| --- | --- | --- | --- | --- |
| COM interop | Windows Core Audio | EarTrumpet/DataModel/WindowsAudio/Internal/AudioDeviceSession.cs:52 | ISimpleAudioVolume.SetMasterVolume |  |
| COM interop | Windows Core Audio | EarTrumpet/DataModel/WindowsAudio/Internal/AudioDeviceManager.cs:131 | IPolicyConfig.SetDefaultEndpoint |  |
| COM interop | Windows Core Audio | EarTrumpet/DataModel/WindowsAudio/Internal/AudioPolicyConfigService.cs:59 | SetPersistedDefaultAudioEndpoint |  |
| SDK | bugsnag | EarTrumpet/Diagnosis/ErrorReporter.cs:48 | Notify | SDK notification call; the checkout does not set the endpoint here. |

## 12. Stores

| store | kind | declared_in | reads | writes | note |
| --- | --- | --- | --- | --- | --- |
| settings | Windows app settings | EarTrumpet/DataModel/Storage/StorageFactory.cs:9 | EarTrumpet/DataModel/Storage/Internal/RegistrySettingsBag.cs:59, EarTrumpet/DataModel/Storage/Internal/WindowsStorageSettingsBag.cs:69 | EarTrumpet/DataModel/Storage/Internal/RegistrySettingsBag.cs:73, EarTrumpet/DataModel/Storage/Internal/WindowsStorageSettingsBag.cs:82 | Packaged builds use Windows package-local storage, while unpackaged builds use HKCU. |

## 13. Configuration

| name | at |
| --- | --- |
| x86 Debug, VSDebug and Release | EarTrumpet/EarTrumpet.csproj:29 |
| Package identity and startup task | EarTrumpet.Package/Package.appxmanifest:30 |
| Release channel matrix | .github/workflows/main.yml:34 |
| Build-time package version from GitVersionTask | EarTrumpet/EarTrumpet.csproj:522 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | whole_system | also_in | needs | from_docs | launcher | before | shell | env | note | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | nuget, restore, EarTrumpet.vs15.sln | ci | dichiarato | .github/workflows/main.yml:94 | nuget restore EarTrumpet.vs15.sln | Restore solution NuGet packages, including the legacy packages.config dependencies. | not measured | yes | .azure-pipelines.yml:82 | `{"tools": [{"name": "NuGet CLI", "at": ".github/workflows/main.yml:89"}]}` |  |  |  |  |  |  |  |
| prepares | EarTrumpet |  | . | winget, install, File-New-Project.EarTrumpet | project | dichiarato | README.md:63 | winget install File-New-Project.EarTrumpet | Install the published Windows application from Winget. | not measured |  |  |  | yes |  |  |  |  |  |  |
| prepares | EarTrumpet |  | . | choco, install, eartrumpet | project | dichiarato | README.md:64 | choco install eartrumpet | Install the published Windows application from Chocolatey. | not measured |  |  |  | yes |  |  |  |  |  |  |
| builds | EarTrumpet.Package |  | . |  | project | dichiarato | COMPILING.md:17 | build the `EarTrumpet.Package` project | Open the solution in Visual Studio, select x86 and build the package project. | not measured |  |  | `{"tools": [{"name": "Visual Studio MSBuild with .NET desktop development and Windows packaging tools", "at": "COMPILING.md:11"}]}` | yes | `{"tool": "visual-studio", "solution": "EarTrumpet.vs15.sln", "project": "EarTrumpet.Package", "platform": "x86", "action": "build"}` | `[{"root": ".", "argv": ["nuget", "restore", "EarTrumpet.vs15.sln"], "declared_in": ".github/workflows/main.yml:94"}]` |  |  |  |  |
| builds | EarTrumpet.Package |  | . | msbuild, EarTrumpet.Package/EarTrumpet.Package.wapproj, /p:Platform=%BUILD_PLATFORM%, /p:Configuration=%BUILD_CONFIGURATION%, /p:AppxBundle=Always, /p:Channel=${{ matrix.channel }}, /p:AppxPackageDir=%ARTIFACTS_BASE%\appxupload\, /p:AppxPackageSigningEnabled=false, /p:UapAppxPackageBuildMode=CI, -maxcpucount | ci | dichiarato | .github/workflows/main.yml:140 | msbuild EarTrumpet.Package/EarTrumpet.Package.wapproj | Build the unsigned Store appxupload bundle. | not measured |  |  | `{"tools": [{"name": "Visual Studio MSBuild with .NET desktop development and Windows packaging tools", "at": "COMPILING.md:11"}]}` |  |  | `[{"root": ".", "argv": ["nuget", "restore", "EarTrumpet.vs15.sln"], "declared_in": ".github/workflows/main.yml:94"}]` | yes | `{"BUILD_PLATFORM": "x86", "BUILD_CONFIGURATION": "Release"}` | Executed in the GitHub Actions Store path. Matrix and artifact path substitutions refer to that workflow. |  |
| builds | EarTrumpet | EarTrumpet desktop app | . | msbuild, EarTrumpet/EarTrumpet.csproj, /p:Platform=%BUILD_PLATFORM%, /p:Configuration=%BUILD_CONFIGURATION%, /p:Channel=${{ matrix.channel }}, /p:OutputPath=%ARTIFACTS_BASE%\loose\, -maxcpucount | ci | dichiarato | .github/workflows/main.yml:158 | msbuild EarTrumpet/EarTrumpet.csproj | Build the loose Release x86 executable for Chocolatey. | not measured |  |  | `{"tools": [{"name": "Visual Studio MSBuild with .NET desktop development and Windows packaging tools", "at": "COMPILING.md:11"}]}` |  |  | `[{"root": ".", "argv": ["nuget", "restore", "EarTrumpet.vs15.sln"], "declared_in": ".github/workflows/main.yml:94"}]` | yes | `{"BUILD_PLATFORM": "x86", "BUILD_CONFIGURATION": "Release"}` | Executed in the GitHub Actions Chocolatey path. Matrix and artifact path substitutions refer to that workflow. |  |
| builds | EarTrumpet.Package |  | . | msbuild, EarTrumpet.Package/EarTrumpet.Package.wapproj, /p:Platform=%BUILD_PLATFORM%, /p:Configuration=%BUILD_CONFIGURATION%, /p:AppxBundle=Always, /p:Channel=${{ matrix.channel }}, /p:AppxPackageDir=%ARTIFACTS_BASE%\sideload\, /p:AppxPackageSigningEnabled=false, /p:UapAppxPackageBuildMode=SideloadOnly, /p:GenerateAppInstallerFile=true, /p:AppxPackageTestDir=%ARTIFACTS_BASE%\sideload\, /p:AppInstallerUri="https://install.eartrumpet.app", -maxcpucount | ci | dichiarato | .github/workflows/main.yml:174 | msbuild EarTrumpet.Package/EarTrumpet.Package.wapproj | Build unsigned sideload bundles and AppInstaller metadata. | not measured |  |  | `{"tools": [{"name": "Visual Studio MSBuild with .NET desktop development and Windows packaging tools", "at": "COMPILING.md:11"}]}` |  |  | `[{"root": ".", "argv": ["nuget", "restore", "EarTrumpet.vs15.sln"], "declared_in": ".github/workflows/main.yml:94"}]` | yes | `{"BUILD_PLATFORM": "x86", "BUILD_CONFIGURATION": "Release"}` | Executed in the GitHub Actions AppInstaller and Chocolatey path. Matrix and artifact path substitutions refer to that workflow. |  |
| builds | EarTrumpet.Package |  | . | choco, pack, $env:ARTIFACTS_BASE\chocolatey\eartrumpet.nuspec, --out, $env:ARTIFACTS_BASE\chocolatey | ci | dichiarato | .github/workflows/main.yml:410 | choco pack | Assemble the Chocolatey package after release signing and staging. | not measured |  |  |  |  |  |  | yes |  | PowerShell CI context. Requires staged and signed release.zip and the version-adjusted nuspec. |  |
| debug | EarTrumpet | EarTrumpet desktop app | . |  | project | dichiarato | EarTrumpet/README.md:216 | EarTrumpet can be debugged via | Debug the unpackaged WPF application in Visual Studio. | not measured |  |  | `{"tools": [{"name": "Visual Studio MSBuild with .NET desktop development and Windows packaging tools", "at": "COMPILING.md:11"}]}` | yes | `{"tool": "visual-studio", "solution": "EarTrumpet.vs15.sln", "project": "EarTrumpet", "platform": "x86", "action": "debug"}` |  |  |  | The solution supports Debug and VSDebug. VSDebug has its own documented behavior. | windows |
| debug | EarTrumpet.Package | EarTrumpet desktop app | . |  | project | dichiarato | EarTrumpet/README.md:216 | EarTrumpet can be debugged via | Debug the packaged Desktop Bridge application in Visual Studio. | not measured |  |  | `{"tools": [{"name": "Visual Studio MSBuild with .NET desktop development and Windows packaging tools", "at": "COMPILING.md:11"}]}` | yes | `{"tool": "visual-studio", "solution": "EarTrumpet.vs15.sln", "project": "EarTrumpet.Package", "platform": "x86", "action": "debug"}` |  |  |  | The solution supports Debug and VSDebug. VSDebug has its own documented behavior. | windows |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | in_daodan | surface | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | EarTrumpet | EarTrumpet desktop app | . | .\Build\Debug\EarTrumpet.exe | proposal | proposto | Start the locally compiled unpackaged tray executable. | The WPF WinExe emits to Build/Debug under x86 Debug or VSDebug. | EarTrumpet/EarTrumpet.csproj:31, EarTrumpet/App.xaml.cs:45 | not measured | windows | `[{"root": ".", "argv": ["nuget", "restore", "EarTrumpet.vs15.sln"], "declared_in": ".github/workflows/main.yml:94"}, {"root": ".", "argv": ["msbuild", "EarTrumpet/EarTrumpet.csproj", "/p:Configuration=Debug", "/p:Platform=x86"], "declared_in": "EarTrumpet/EarTrumpet.csproj:29"}]` |
| starts | EarTrumpet.ColorTool | Color tool | . | .\Build\Debug\EarTrumpet.ColorTool.exe | proposal | proposto | Open the locally compiled WPF color inspection tool. | The independent ColorTool WPF application emits to Build/Debug in Debug x86. | EarTrumpet.ColorTool/EarTrumpet.ColorTool.csproj:24, EarTrumpet.ColorTool/App.xaml:5 | not measured | windows | `[{"root": ".", "argv": ["nuget", "restore", "EarTrumpet.vs15.sln"], "declared_in": ".github/workflows/main.yml:94"}, {"root": ".", "argv": ["msbuild", "EarTrumpet.ColorTool/EarTrumpet.ColorTool.csproj", "/p:Configuration=Debug", "/p:Platform=x86"], "declared_in": "EarTrumpet.ColorTool/EarTrumpet.ColorTool.csproj:22"}]` |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | used_for | set_in | units |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BUILD_CONFIGURATION | Release configuration passed to MSBuild. | no | yes | .github/workflows/main.yml:141 | .github/workflows/main.yml:25 | builds | `[{"where": "ci", "at": ".github/workflows/main.yml:25", "how": "literal"}]` | EarTrumpet, EarTrumpet.Package |
| BUILD_PLATFORM | x86 platform passed to MSBuild. | no | yes | .github/workflows/main.yml:141 | .github/workflows/main.yml:26 | builds | `[{"where": "ci", "at": ".github/workflows/main.yml:26", "how": "literal"}]` | EarTrumpet, EarTrumpet.Package |
| ARTIFACTS_BASE | Root of CI-generated artifact and version metadata staging directories. | no | yes | .github/workflows/main.yml:143 | .github/workflows/main.yml:27 | builds | `[{"where": "ci", "at": ".github/workflows/main.yml:27", "how": "literal"}]` | EarTrumpet, EarTrumpet.Package |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Distribution credentials and linked services | Release signing and publication are handled by pipeline steps. External account contents are outside the checkout. |
| OS and UI detail | Hotkeys, shell hooks, accessibility, localization and optional add-ons share the desktop process and are not separate processes or server routes. |

### Of the graph

| what | why |
| --- | --- |
| No network server routes | The application is a Windows desktop utility with native API calls and shell interaction. |
| Release signing setup | CI workflows declare the release phases and reference externally managed authorization. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| EarTrumpet | No end-user account is required by the local audio mixer. | The local application uses Windows interfaces. Optional error reporting and release signing are separate from app usage. | no_login |
|  | Release signing and publication depend on externally managed credentials. | The workflows use managed signing and external publishing accounts, which are outside the checkout. | external_account_required |
| EarTrumpet.ColorTool | No separate ColorTool debug launcher is documented. | The documented Visual Studio debug paths select EarTrumpet or EarTrumpet.Package; ColorTool is an independent WPF executable. | no_debug |
| EarTrumpet | No automated tests for EarTrumpet. | The solution has no test project and no test file; EarTrumpet/README.md:223 documents manual Windows smoke checks only. | no_tests |
