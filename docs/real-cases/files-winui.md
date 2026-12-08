# Files (`files-winui`)

Written by `python tests/references/case_pages.py` from the references in `examples/files-winui/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/files-community/Files |
| commit | 0876258a61b1fbb96bf29543b4327e50195352e6 |
| licence | MIT AND MPL-2.0 (per-file notices; see LICENSE-MIT and LICENSE-MPL) |
| why | Native WinUI file manager with .NET 10 and MSBuild, a separate WinRT/COM server, native C++ launcher and shell dialogs, centrally versioned NuGet dependencies, and Appium/WinAppDriver interaction tests against a packaged Windows app. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 11 |
| flows | 4 |
| flow steps | 12 |
| modules | 14 |
| entry points | 6 |
| routes joined to callers | 2 |
| external calls | 0 |
| stores | 1 |
| declared commands | 15 |
| proposed commands | 1 |
| environment variables | 8 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Files | altro |  |  | Modern Windows file manager built with WinUI 3 and shell extensions. | . | `[{"at": "src/Files.App/Program.cs:153", "has": "Application.Start"}]` |  |  |  |  |
| Files desktop app | applicazione |  | Files | WinUI application entry and Windows activation. | src/Files.App/Program.cs, src/Files.App/App.xaml.cs, src/Files.App/Package.appxmanifest | `[{"at": "src/Files.App/Program.cs:153", "has": "Application.Start"}]` |  |  |  |  |
| File browser and settings | schermata |  | Files | File navigation and setting preferences from the WinUI interface. | src/Files.App/Views, src/Files.App/ViewModels, src/Files.App/Utils/Serialization/Implementation/ServerSettingsDatabase.cs | `[{"at": "src/Files.App/App.xaml.cs:168", "has": "MainWindow.Instance.ShowMainPage"}]` |  |  |  |  |
| Files COM server | applicazione |  | Files | Out-of-process WinRT service activates managed components and persists per-package settings. | src/Files.App.Server/Program.cs, src/Files.App.Server/Services, src/Files.App.Server/Settings | `[{"at": "src/Files.App.Server/Program.cs:73", "has": "RoRegisterActivationFactories"}]` |  |  |  |  |
| Storage and shell integration | funzionalità |  | Files | Storage abstractions and native Windows shell components, including the launcher and Open/Save dialogs. | src/Files.Storage, src/Files.App.OpenDialog, src/Files.App.SaveDialog, src/Files.App.Launcher | `[{"at": "src/Files.App.Launcher/FilesLauncher.cpp:39", "has": "WINAPI WinMain"}]` |  |  |  |  |
| Interaction test automation | altro |  | Files | Solution validation packages the Windows app and runs Appium interaction tests. | tests/Files.InteractionTests, tests/Files.App.UITests, .github/workflows | `[{"at": ".github/workflows/ci.yml:351", "has": "dotnet test"}]` |  |  |  |  |
| Windows user | attore | external |  | Opens the desktop file manager and uses its views. |  | `[{"at": "src/Files.App/App.xaml.cs:168", "has": "ShowMainPage"}]` |  |  |  |  |
| Windows desktop | dispositivo | external |  | Provides WinUI windows, packaged activation and the COM runtime. |  | `[{"at": "src/Files.App.Server/Program.cs:42", "has": "RoInitialize"}]` |  |  |  |  |
| Package-local settings files | filesystem | external |  | Holds settings files in the server package local folder. |  | `[{"at": "src/Files.App.Server/Settings/SettingsStore.cs:35", "has": "ApplicationData.Current.LocalFolder.Path"}]` |  |  |  |  |
| Github Actions | servizio o API | external |  | Builds and tests the Windows artifacts. |  | `[{"at": ".github/workflows/ci.yml:10", "has": "name: Files CI"}]` | github.actions | provider | Windows CI and release automation | GitHub Actions workflow |
| Windows filesystem | filesystem | external |  | Supplies local file and folder entries requested by the browser. |  | `[{"at": "src/Files.App/ViewModels/ShellViewModel.cs:2470", "has": "FindFirstFileExFromAppSafe"}]` |  |  |  |  |

## 4. Flows

### Windows file browser startup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Windows user, Windows desktop, Files desktop app, File browser and settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Windows user | Start Files from Windows |

**Effects**

| node | what |
| --- | --- |
| File browser and settings | Main browser page displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows user | Windows desktop | Launch the file manager | attiva | src/Files.App/Program.cs:49 | Main( |
| 2 | Windows desktop | Files desktop app | Start the WinUI application | attiva | src/Files.App/Program.cs:153 | Application.Start |
| 3 | Files desktop app | File browser and settings | Show the main file browser page | chiama | src/Files.App/App.xaml.cs:168 | MainWindow.Instance.ShowMainPage |

### Directory navigation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Windows user, File browser and settings, Windows filesystem |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Windows user | Request a directory in the navigation toolbar |

**Effects**

| node | what |
| --- | --- |
| File browser and settings | Directory entries are available to the file browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows user | File browser and settings | Enter a directory path in the navigation toolbar | attiva | src/Files.App/ViewModels/UserControls/NavigationToolbarViewModel.cs:709 | NavigateToPath(pathToNavigate) |
| 2 | Windows filesystem | File browser and settings | Read directory entries using Windows enumeration | legge | src/Files.App/ViewModels/ShellViewModel.cs:2470 | FindFirstFileExFromAppSafe |

### Read and update preferences

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | File browser and settings, Files COM server, Package-local settings files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | File browser and settings | Load or update a preference |

**Effects**

| node | what |
| --- | --- |
| Package-local settings files | Updated preferences can be persisted by the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | File browser and settings | Files COM server | Request settings data from the WinRT server | chiama | src/Files.App/Utils/Serialization/Implementation/ServerSettingsDatabase.cs:32 | Server.SettingsService.GetSettings |
| 2 | Package-local settings files | Files COM server | Read values from the package-local settings file | legge | src/Files.App.Server/Services/SettingsService.cs:12 | ReadValues() |
| 3 | File browser and settings | Files COM server | Set a preference via the WinRT settings interface | chiama | src/Files.App/Utils/Serialization/Implementation/ServerSettingsDatabase.cs:75 | Server.SettingsService.SetSetting |
| 4 | Files COM server | Package-local settings files | Flush changes for the selected settings file | scrive | src/Files.App.Server/Services/SettingsService.cs:20 | SettingsStore.Get(fileName).Flush() |

### Windows package and interaction test validation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Interaction test automation, Files desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Run Files CI |

**Effects**

| node | what |
| --- | --- |
| Interaction test automation | Records interaction test results and diagnostics |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Interaction test automation | Run Windows CI for a push or pull request | attiva | .github/workflows/ci.yml:13 | push: |
| 2 | Interaction test automation | Files desktop app | Build and stage a Windows package | chiama | .github/workflows/ci.yml:148 | GenerateAppxPackageOnBuild=true |
| 3 | Interaction test automation | Files desktop app | Run packaged app interaction tests via Appium | chiama | .github/workflows/ci.yml:351 | dotnet test |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| dotnet-project | src/Files.SourceGenerators | src/Files.SourceGenerators/Files.SourceGenerators.csproj |
| dotnet-project | src/Files.Storage | src/Files.Storage/Files.Storage.csproj |
| dotnet-project | src/Files.Shared | src/Files.Shared/Files.Shared.csproj |
| dotnet-project | src/Files.App.BackgroundTasks | src/Files.App.BackgroundTasks/Files.App.BackgroundTasks.csproj |
| dotnet-project | src/Files.App.Controls | src/Files.App.Controls/Files.App.Controls.csproj |
| msbuild-project | src/Files.App.Launcher | src/Files.App.Launcher/Files.App.Launcher.vcxproj |
| msbuild-project | src/Files.App.OpenDialog | src/Files.App.OpenDialog/Files.App.OpenDialog.vcxproj |
| msbuild-project | src/Files.App.OpenDialog | src/Files.App.OpenDialog/Files.App.OpenDialog.Win32.vcxproj |
| msbuild-project | src/Files.App.SaveDialog | src/Files.App.SaveDialog/Files.App.SaveDialog.vcxproj |
| msbuild-project | src/Files.App.SaveDialog | src/Files.App.SaveDialog/Files.App.SaveDialog.Win32.vcxproj |
| dotnet-project | src/Files.App.Server | src/Files.App.Server/Files.App.Server.csproj |
| dotnet-project | src/Files.App | src/Files.App/Files.App.csproj |
| dotnet-project | tests/Files.App.UITests | tests/Files.App.UITests/Files.App.UITests.csproj |
| dotnet-project | tests/Files.InteractionTests | tests/Files.InteractionTests/Files.InteractionTests.csproj |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Files.SourceGenerators | module | plugin |  | no | src/Files.SourceGenerators | msbuild | src/Files.SourceGenerators/Files.SourceGenerators.csproj |  | csharp, xml | .NET, msbuild | Roslyn source generators and analyzers that the compiler loads to generate code for the Files projects. |
| Files.Storage | module | library |  | no | src/Files.Storage | msbuild | src/Files.Storage/Files.Storage.csproj |  | csharp, xml | .NET, msbuild | Storage abstractions and implementations (local, FTP, archives) used by the Files app. |
| Files.Shared | module | library |  | no | src/Files.Shared | msbuild | src/Files.Shared/Files.Shared.csproj |  | csharp, xml | .NET, msbuild | Shared helpers, extensions and services used across the Files projects. |
| Files.App.BackgroundTasks | module | library |  | no | src/Files.App.BackgroundTasks | msbuild | src/Files.App.BackgroundTasks/Files.App.BackgroundTasks.csproj |  | csharp, xml | .NET, msbuild | Windows Runtime component with the background tasks Windows runs for the Files app. |
| Files.App.Controls | module | library |  | no | src/Files.App.Controls | msbuild | src/Files.App.Controls/Files.App.Controls.csproj |  | csharp, xml | .NET, msbuild | WinUI controls of the Files app: breadcrumb bar, omnibar, sidebar, toolbar, themed icons and storage controls. |
| Files.App.Launcher | module | cli |  | yes | src/Files.App.Launcher | msbuild | src/Files.App.Launcher/Files.App.Launcher.vcxproj |  | cpp, xml | msbuild, C++ | Native launcher that Windows runs to open folders in Files instead of File Explorer. |
| Files.App.OpenDialog | module | plugin |  | no | src/Files.App.OpenDialog | msbuild | src/Files.App.OpenDialog/Files.App.OpenDialog.vcxproj |  | cpp, xml | msbuild, C++ | Native COM library that replaces the Windows open-file dialog with Files in other applications (64-bit). |
| Files.App.OpenDialog.Win32 | module | plugin |  | no | src/Files.App.OpenDialog | msbuild | src/Files.App.OpenDialog/Files.App.OpenDialog.Win32.vcxproj |  | cpp, xml | msbuild, C++ | Native COM library that replaces the Windows open-file dialog with Files in other applications (32-bit). |
| Files.App.SaveDialog | module | plugin |  | no | src/Files.App.SaveDialog | msbuild | src/Files.App.SaveDialog/Files.App.SaveDialog.vcxproj |  | cpp, xml | msbuild, C++ | Native COM library that replaces the Windows save-file dialog with Files in other applications (64-bit). |
| Files.App.SaveDialog.Win32 | module | plugin |  | no | src/Files.App.SaveDialog | msbuild | src/Files.App.SaveDialog/Files.App.SaveDialog.Win32.vcxproj |  | cpp, xml | msbuild, C++ | Native COM library that replaces the Windows save-file dialog with Files in other applications (32-bit). |
| Files.App.Server | module | service |  | yes | src/Files.App.Server | msbuild | src/Files.App.Server/Files.App.Server.csproj |  | csharp, xml | .NET, msbuild | Out-of-process Windows Runtime COM server that Windows activates for the Files app. |
| Files.App | module | app | windows | yes | src/Files.App | msbuild | src/Files.App/Files.App.csproj |  | csharp, xml | .NET, msbuild | The Files file manager, a WinUI 3 desktop app for Windows. |
| Files.App.UITests | support | example |  | no | tests/Files.App.UITests | msbuild | tests/Files.App.UITests/Files.App.UITests.csproj |  | csharp, xml | .NET, msbuild | WinUI showcase app that displays the Files.App.Controls controls page by page. |
| Files.InteractionTests | support | test |  | no | tests/Files.InteractionTests | msbuild | tests/Files.InteractionTests/Files.InteractionTests.csproj |  | csharp, xml | .NET, msbuild | MSTest interaction tests that drive the packaged Files app through Appium and WinAppDriver. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| project-reference | Files.Storage | Files.SourceGenerators | src/Files.Storage/Files.Storage.csproj |  |
| project-reference | Files.Storage | Files.Shared | src/Files.Storage/Files.Storage.csproj |  |
| project-reference | Files.App.Controls | Files.SourceGenerators | src/Files.App.Controls/Files.App.Controls.csproj |  |
| project-reference | Files.App.Server | Files.Storage | src/Files.App.Server/Files.App.Server.csproj |  |
| project-reference | Files.App.Server | Files.Shared | src/Files.App.Server/Files.App.Server.csproj |  |
| project-reference | Files.App | Files.App.BackgroundTasks | src/Files.App/Files.App.csproj |  |
| project-reference | Files.App | Files.App.Controls | src/Files.App/Files.App.csproj |  |
| project-reference | Files.App | Files.Storage | src/Files.App/Files.App.csproj |  |
| project-reference | Files.App | Files.Shared | src/Files.App/Files.App.csproj |  |
| project-reference | Files.App | Files.SourceGenerators | src/Files.App/Files.App.csproj |  |
| build-dependency | Files.App | Files.App.Launcher | Files.slnx | solution-build-dependency |
| build-dependency | Files.App | Files.App.OpenDialog | Files.slnx | solution-build-dependency |
| build-dependency | Files.App | Files.App.OpenDialog.Win32 | Files.slnx | solution-build-dependency |
| build-dependency | Files.App | Files.App.SaveDialog | Files.slnx | solution-build-dependency |
| build-dependency | Files.App | Files.App.SaveDialog.Win32 | Files.slnx | solution-build-dependency |
| build-dependency | Files.App | Files.App.Server | Files.slnx | solution-build-dependency |
| project-reference | Files.App.UITests | Files.App.Controls | tests/Files.App.UITests/Files.App.UITests.csproj |  |

## 8. External services and projects

| name | type | registry | used_by |
| --- | --- | --- | --- |
| Github Actions | servizio o API | github.actions | .github/workflows/ci.yml:10 |

## 9. Entry points

### main

| module | symbol | at |
| --- | --- | --- |
| Files.App | src/Files.App/Program.cs::Main | src/Files.App/Program.cs:49 |
| Files.App.Server | src/Files.App.Server/Program.cs::Main | src/Files.App.Server/Program.cs:36 |
| Files.App.Launcher | src/Files.App.Launcher/FilesLauncher.cpp::WinMain | src/Files.App.Launcher/FilesLauncher.cpp:39 |

### page

| name | module | at |
| --- | --- | --- |
| Main browser | Files.App | src/Files.App/Views/MainPage.xaml:3 |
| Test UI gallery | Files.App.UITests | tests/Files.App.UITests/App.xaml:3 |

### test

| module | at |
| --- | --- |
| Files.InteractionTests | tests/Files.InteractionTests/Files.InteractionTests.csproj:18 |

## 10. Routes and their callers

| method | path | caller | handler | at | transport |
| --- | --- | --- | --- | --- | --- |
| RPC | GetSettings | src/Files.App/Utils/Serialization/Implementation/ServerSettingsDatabase.cs:32 | src/Files.App.Server/Services/SettingsService.cs:12 | src/Files.App.Server/Services/SettingsService.cs:12 | out-of-process WinRT/COM |
| RPC | SetSetting | src/Files.App/Utils/Serialization/Implementation/ServerSettingsDatabase.cs:75 | src/Files.App.Server/Services/SettingsService.cs:14 | src/Files.App.Server/Services/SettingsService.cs:14 | out-of-process WinRT/COM |

## 11. Calls to external services

None.

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| settings | package-local filesystem | src/Files.App.Server/Settings/SettingsStore.cs:35 | src/Files.App.Server/Services/SettingsService.cs:12 | src/Files.App.Server/Services/SettingsService.cs:20 |

## 13. Configuration

| name | at |
| --- | --- |
| Central NuGet versions | Directory.Packages.props |
| Windows target and minimum | Directory.Build.props:10 |
| Out-of-process COM packaging | src/Files.App/Package.appxmanifest:201 |
| Debug/Release x64/ARM64 matrix | .github/workflows/ci.yml:89 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | shell | needs | note | whole_system | targets | before | launcher | surface | runner | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  | . | msbuild, $env:SOLUTION_PATH, -t:Restore, -p:Platform=$env:ARCHITECTURE, -p:Configuration=$env:CONFIGURATION, -p:PublishReadyToRun=true, -v:quiet | ci | dichiarato | .github/workflows/ci.yml:111 | msbuild $env:SOLUTION_PATH | Restore NuGet packages for the Windows solution matrix leg. | not measured | yes | `{"tools": [{"name": "Visual Studio MSBuild and Windows desktop/C++ tools", "at": "AGENTS.md:71"}, {"name": ".NET SDK 10.0.403", "at": "global.json:3"}]}` | CI supplies SOLUTION_PATH=Files.slnx and selects ARCHITECTURE and CONFIGURATION from the matrix. | yes |  |  |  |  |  |  |
| builds |  | . | msbuild, -restore, Files.slnx, -p:Configuration=Debug, -p:Platform=x64, -v:quiet, -clp:ErrorsOnly | project | dichiarato | AGENTS.md:68 | msbuild -restore Files.slnx | Build the solution in Debug x64 after restoring NuGet packages. | not measured |  | `{"tools": [{"name": "Visual Studio MSBuild and Windows desktop/C++ tools", "at": "AGENTS.md:71"}, {"name": ".NET SDK 10.0.403", "at": "global.json:3"}]}` |  | yes | Files.Storage, Files.App.BackgroundTasks, Files.App.Controls, Files.App.OpenDialog, Files.App.OpenDialog.Win32, Files.App.SaveDialog, Files.App.SaveDialog.Win32 |  |  |  |  |  |
| builds | Files.Shared | . | msbuild, -restore, src/Files.Shared/Files.Shared.csproj, -p:Configuration=Debug, -p:Platform=x64, -v:quiet, -clp:ErrorsOnly | project | dichiarato | AGENTS.md:85 | msbuild -restore src/Files.Shared/Files.Shared.csproj | Build Files.Shared in Debug x64 after restoring NuGet packages. | not measured |  | `{"tools": [{"name": "Visual Studio MSBuild and Windows desktop/C++ tools", "at": "AGENTS.md:71"}, {"name": ".NET SDK 10.0.403", "at": "global.json:3"}]}` |  |  |  |  |  |  |  |  |
| builds | Files.SourceGenerators | . | msbuild, -restore, src/Files.SourceGenerators/Files.SourceGenerators.csproj, -p:Configuration=Debug, -p:Platform=x64, -v:quiet, -clp:ErrorsOnly | project | dichiarato | AGENTS.md:86 | msbuild -restore src/Files.SourceGenerators/Files.SourceGenerators.csproj | Build Files.SourceGenerators in Debug x64 after restoring NuGet packages. | not measured |  | `{"tools": [{"name": "Visual Studio MSBuild and Windows desktop/C++ tools", "at": "AGENTS.md:71"}, {"name": ".NET SDK 10.0.403", "at": "global.json:3"}]}` |  |  |  |  |  |  |  |  |
| builds | Files.App | . | msbuild, -restore, src/Files.App/Files.App.csproj, -p:Configuration=Debug, -p:Platform=x64, -v:quiet, -clp:ErrorsOnly | project | dichiarato | AGENTS.md:87 | msbuild -restore src/Files.App/Files.App.csproj | Build Files.App in Debug x64 after restoring NuGet packages. | not measured |  | `{"tools": [{"name": "Visual Studio MSBuild and Windows desktop/C++ tools", "at": "AGENTS.md:71"}, {"name": ".NET SDK 10.0.403", "at": "global.json:3"}]}` |  |  |  |  |  |  |  |  |
| builds | Files.App | . | msbuild, -warnaserror, -warnnotaserror:CS0612,CS0618,CS0672,IL2104, $env:APP_PROJECT_PATH, -t:Build, -p:Configuration=$env:CONFIGURATION, -p:Platform=$env:ARCHITECTURE, -p:AppxBundle=Never, -p:GenerateAppxPackageOnBuild=false, -v:quiet | ci | dichiarato | .github/workflows/ci.yml:121 | msbuild | Build the Debug x64 or arm64 app without packaging. | not measured | yes | `{"tools": [{"name": "Visual Studio MSBuild and Windows desktop/C++ tools", "at": "AGENTS.md:71"}, {"name": ".NET SDK 10.0.403", "at": "global.json:3"}]}` |  |  |  | `[{"root": ".", "argv": ["msbuild", "$env:SOLUTION_PATH", "-t:Restore", "-p:Platform=$env:ARCHITECTURE", "-p:Configuration=$env:CONFIGURATION", "-p:PublishReadyToRun=true", "-v:quiet"], "declared_in": ".github/workflows/ci.yml:111", "shell": true}]` |  |  |  |  |
| builds | Files.App | . | msbuild, -warnaserror, -warnnotaserror:CS0612,CS0618,CS0672,IL2104, $env:APP_PROJECT_PATH, -t:Build, -p:Configuration=$env:CONFIGURATION, -p:Platform=$env:ARCHITECTURE, -p:AppxBundlePlatforms=$env:ARCHITECTURE, -p:AppxBundle=Always, -p:GenerateAppxPackageOnBuild=true, -p:UapAppxPackageBuildMode=SideloadOnly, -p:AppxPackageDir=$env:APPX_PACKAGE_DIR, -p:AppxPackageSigningEnabled=false, -v:quiet | ci | dichiarato | .github/workflows/ci.yml:160 | msbuild | Build the unsigned Release arm64 sideload package. | not measured | yes | `{"tools": [{"name": "Visual Studio MSBuild and Windows desktop/C++ tools", "at": "AGENTS.md:71"}, {"name": ".NET SDK 10.0.403", "at": "global.json:3"}]}` |  |  |  | `[{"root": ".", "argv": ["msbuild", "$env:SOLUTION_PATH", "-t:Restore", "-p:Platform=$env:ARCHITECTURE", "-p:Configuration=$env:CONFIGURATION", "-p:PublishReadyToRun=true", "-v:quiet"], "declared_in": ".github/workflows/ci.yml:111", "shell": true}]` |  |  |  |  |
| builds | Files.App | . |  | ci | dichiarato | .github/workflows/ci.yml:137 | Build & package Files | Build the signed Release x64 package for interaction tests. | not measured |  | `{"tools": [{"name": "Visual Studio MSBuild and Windows desktop/C++ tools", "at": "AGENTS.md:71"}, {"name": ".NET SDK 10.0.403", "at": "global.json:3"}]}` | CI generates a self-signed certificate in the previous step. |  |  | `[{"root": ".", "argv": ["msbuild", "$env:SOLUTION_PATH", "-t:Restore", "-p:Platform=$env:ARCHITECTURE", "-p:Configuration=$env:CONFIGURATION", "-p:PublishReadyToRun=true", "-v:quiet"], "declared_in": ".github/workflows/ci.yml:111", "shell": true}]` | `{"tool": "github-actions", "workflow": ".github/workflows/ci.yml", "job": "build", "step": "Build & package Files", "configuration": "Release", "platform": "x64"}` |  |  |  |
| builds | Files.InteractionTests | . | msbuild, $env:AUTOMATED_TESTS_PROJECT_PATH, -t:Build, -p:Configuration=$env:CONFIGURATION, -p:Platform=$env:AUTOMATED_TESTS_ARCHITECTURE, -v:quiet | ci | dichiarato | .github/workflows/ci.yml:203 | msbuild $env:AUTOMATED_TESTS_PROJECT_PATH | Build the Release x64 interaction test assembly before artifact staging. | not measured | yes | `{"tools": [{"name": "Visual Studio MSBuild and Windows desktop/C++ tools", "at": "AGENTS.md:71"}, {"name": ".NET SDK 10.0.403", "at": "global.json:3"}]}` |  |  |  | `[{"root": ".", "argv": ["msbuild", "$env:SOLUTION_PATH", "-t:Restore", "-p:Platform=$env:ARCHITECTURE", "-p:Configuration=$env:CONFIGURATION", "-p:PublishReadyToRun=true", "-v:quiet"], "declared_in": ".github/workflows/ci.yml:111", "shell": true}]` |  |  |  |  |
| prepares | Files.InteractionTests | . | winget, install, Microsoft.WindowsApplicationDriver | project | dichiarato | .github/CONTRIBUTING.md:48 | winget install Microsoft.WindowsApplicationDriver | Install WinAppDriver. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | Files.InteractionTests | . | winget, install, OpenJS.NodeJS | project | dichiarato | .github/CONTRIBUTING.md:49 | winget install OpenJS.NodeJS | Install Node.js for Appium. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | Files.InteractionTests | . | npm, install, --global, appium | project | dichiarato | .github/CONTRIBUTING.md:53 | npm install --global appium | Install Appium on PATH. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | Files.InteractionTests | . | appium, driver, install, --source=npm, appium-windows-driver | project | dichiarato | .github/CONTRIBUTING.md:54 | appium driver install --source=npm appium-windows-driver | Install the Appium Windows driver. | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | Files.InteractionTests | . | dotnet, test, --test-modules, **\Files.InteractionTests.dll, --root-directory, $env:AUTOMATED_TESTS_ASSEMBLY_DIR, --results-directory, $env:AUTOMATED_TESTS_ASSEMBLY_DIR, --report-trx, --report-trx-filename, testResults.trx | ci | dichiarato | .github/workflows/ci.yml:351 | dotnet test | Run the packaged Files app interaction suite and write a TRX report. | not measured | yes | `{"tools": [{"name": "WinAppDriver and installed test MSIX", "at": ".github/workflows/ci.yml:324"}]}` | CI supplies staged test assemblies and installs the Windows App Runtime and signed package before launching Appium (lines 315–341). |  | Files.App | `[{"root": ".", "argv": ["npm", "install", "--global", "appium@3"], "declared_in": ".github/workflows/ci.yml:336"}, {"root": ".", "argv": ["appium", "driver", "install", "--source=npm", "appium-windows-driver@6"], "declared_in": ".github/workflows/ci.yml:337"}, {"root": ".", "argv": ["pwsh", "-Command", "Start-Process -FilePath \"appium.cmd\" -ArgumentList \"--log\",\"$env:AUTOMATED_TESTS_ASSEMBLY_DIR\\appium.log\""], "declared_in": ".github/workflows/ci.yml:341"}]` |  | windows | Microsoft.Testing.Platform / MSTest | ui |
| tests | Files.InteractionTests | . |  | project | dichiarato | .github/CONTRIBUTING.md:59 | test explorer in Visual Studio | Run the interaction suite after registering the debug app package. | not measured |  | `{"tools": [{"name": "Registered Files debug package", "at": ".github/CONTRIBUTING.md:58"}, {"name": "Appium on PATH and WinAppDriver", "at": ".github/CONTRIBUTING.md:56"}]}` |  |  | Files.App |  | `{"tool": "visual-studio", "solution": "Files.slnx", "project": "Files.InteractionTests", "action": "test"}` | windows | Visual Studio Test Explorer / MSTest | ui |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | launcher | rests_on | surface | needs | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | Files.App | Files desktop app | . |  | proposal | proposto | Deploy and launch the debug Files application from the current Visual Studio solution. | The older guide names Files.Package; the pinned solution puts the manifest in Files.App. | `{"tool": "visual-studio", "solution": "Files.slnx", "project": "Files.App", "action": "start"}` | .github/CONTRIBUTING.md:58, Files.slnx:51, src/Files.App/Package.appxmanifest:94 | windows | `{"tools": [{"name": "Visual Studio MSBuild and Windows desktop/C++ tools", "at": "AGENTS.md:71"}, {"name": ".NET SDK 10.0.403", "at": "global.json:3"}]}` | not measured |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOLUTION_PATH | Windows solution path used by CI restore. | no | yes | .github/workflows/ci.yml:111 | .github/workflows/ci.yml:32 | Files.App, Files.InteractionTests | prepares, builds, tests | `[{"where": "ci", "at": ".github/workflows/ci.yml:32", "how": "variable"}]` |
| APP_PROJECT_PATH | App project path used by CI builds. | no | yes | .github/workflows/ci.yml:124 | .github/workflows/ci.yml:33 | Files.App, Files.InteractionTests | prepares, builds, tests | `[{"where": "ci", "at": ".github/workflows/ci.yml:33", "how": "variable"}]` |
| ARCHITECTURE | Target architecture from the CI matrix. | no | yes | .github/workflows/ci.yml:113 | .github/workflows/ci.yml:93 | Files.App, Files.InteractionTests | prepares, builds, tests | `[{"where": "ci", "at": ".github/workflows/ci.yml:93", "how": "variable"}]` |
| CONFIGURATION | Build configuration from the CI matrix. | no | yes | .github/workflows/ci.yml:114 | .github/workflows/ci.yml:92 | Files.App, Files.InteractionTests | prepares, builds, tests | `[{"where": "ci", "at": ".github/workflows/ci.yml:92", "how": "variable"}]` |
| APPX_PACKAGE_DIR | Destination for staged MSIX packages. | no | yes | .github/workflows/ci.yml:171 | .github/workflows/ci.yml:40 | Files.App, Files.InteractionTests | prepares, builds, tests | `[{"where": "ci", "at": ".github/workflows/ci.yml:40", "how": "variable"}]` |
| AUTOMATED_TESTS_PROJECT_PATH | Interaction test project input for CI. | no | yes | .github/workflows/ci.yml:203 | .github/workflows/ci.yml:37 | Files.App, Files.InteractionTests | prepares, builds, tests | `[{"where": "ci", "at": ".github/workflows/ci.yml:37", "how": "variable"}]` |
| AUTOMATED_TESTS_ARCHITECTURE | Architecture of the CI interaction suite. | no | yes | .github/workflows/ci.yml:206 | .github/workflows/ci.yml:34 | Files.App, Files.InteractionTests | prepares, builds, tests | `[{"where": "ci", "at": ".github/workflows/ci.yml:34", "how": "variable"}]` |
| AUTOMATED_TESTS_ASSEMBLY_DIR | Staged test assembly and output directory. | no | yes | .github/workflows/ci.yml:353 | .github/workflows/ci.yml:38 | Files.App, Files.InteractionTests | prepares, builds, tests | `[{"where": "ci", "at": ".github/workflows/ci.yml:38", "how": "variable"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| External services and Windows integrations | The reference covers the local file manager, preference storage, Windows packaging and tests. Optional provider integrations are outside these flows. |
| Test UI controls gallery | Files.App.UITests is a separate WinUI visual exercise app. The CI interaction test runner is the distinct Files.InteractionTests project. |

### Of the graph

| what | why |
| --- | --- |
| Representative WinRT calls | The settings calls represent the out-of-process component boundary. Shell and storage interop are not enumerated as network routes. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| Files.App | No standalone debugger launcher is pinned. | The Visual Studio solution has a debug build command. Local deployment is documented against an older package project name. | no_debug |
|  | Store submission and release signing use external accounts. | Release workflows separate signing, packaging and publishing from development and tests. | outside_repository |
| Files.App.Server | No independent development startup command is declared for the COM server. | The package manifest registers the out-of-process server and Windows activates it on demand. | not_started |
| Files.App.UITests | The UI test project is a controls showcase rather than the CI interaction suite. | Its WinUI application entry contrasts with the MSTest project and the dotnet test workflow. | other_kind |
| Files.App.Launcher | No development start of the launcher is declared. | Windows runs the launcher when a folder is opened once Files is set as the default file manager; no file writes a command that starts it from source. | not_started |
| Files.App.Launcher | The launcher has no tests. | No test file under src/Files.App.Launcher and no test project references it. | no_tests |
| Files.App.Server | The COM server has no tests. | No test file under src/Files.App.Server and no test project references it. | no_tests |
