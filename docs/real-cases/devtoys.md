# DevToys (`devtoys`)

Written by `python tests/references/case_pages.py` from the references in `examples/devtoys/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/DevToys-app/DevToys |
| commit | 2dbbc8aa594978d11165a0e8112243c96a277dbc |
| licence | MIT |
| why | Cross-platform .NET 8 Blazor Hybrid desktop and CLI developer-tools host with three native OS shells (WPF/WebView2 on Windows, AppKit/WKWebView on macOS, GTK4/WebKitGTK on Linux), MEF plugin architecture, Central Package Management, Roslyn source generator, co-located npm/Gulp/TypeScript/Sass asset pipeline, and NUKE build automation. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 64 |
| flows | 19 |
| flow steps | 124 |
| modules | 13 |
| entry points | 43 |
| routes joined to callers | 11 |
| external calls | 8 |
| stores | 6 |
| declared commands | 37 |
| proposed commands | 2 |
| environment variables | 9 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DevToys | altro |  |  |  | Cross-platform .NET 8 Blazor Hybrid desktop and CLI host for offline developer utilities loaded as MEF extensions. | src, tools, chocolatey, assets, .github, .nuke, .vscode, build.cmd, build.ps1, build.sh, init.cmd, init.ps1, init.sh, global.json, nuget.config, crowdin.yml | `[{"at": "src/DevToys-Windows.sln:63", "has": "DevToys.Windows"}, {"at": "src/app/dev/DevToys.Core/Mef/MefComposer.cs:10", "has": "class MefComposer"}]` |  |  |  |  |  |  |  |
| Windows desktop shell | applicazione |  | DevToys | Windows PC | WPF and WinForms Windows desktop host embedding the shared Blazor UI inside WebView2 with native Mica styling, taskbar jump lists, and Win32 interop. | src/app/dev/platforms/desktop/DevToys.Windows | `[{"at": "src/app/dev/platforms/desktop/DevToys.Windows/DevToys.Windows.csproj:7", "has": "<UseWPF>true</UseWPF>"}, {"at": "src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml.cs:156", "has": "AddWpfBlazorWebView()"}]` |  |  |  |  |  |  |  |
| macOS desktop shell | applicazione |  | DevToys | macOS computer | Native macOS AppKit desktop host embedding the shared Blazor UI inside a custom WKWebView bridge with menu bar and NSUserDefaults settings. | src/app/dev/platforms/desktop/DevToys.MacOS | `[{"at": "src/app/dev/platforms/desktop/DevToys.MacOS/DevToys.MacOS.csproj:4", "has": "<TargetFramework>$(NetMacOS)</TargetFramework>"}, {"at": "src/app/dev/platforms/desktop/DevToys.MacOS/Program.cs:3", "has": "NSApplication.Init();"}]` |  |  |  |  |  |  |  |
| Linux desktop shell | applicazione |  | DevToys | Linux desktop | Native Linux GTK4 desktop host embedding the shared Blazor UI inside a custom WebKitGTK 6.0 BlazorWebView bridge. | src/app/dev/platforms/desktop/DevToys.Linux | `[{"at": "src/app/dev/platforms/desktop/DevToys.Linux/DevToys.Linux.csproj:13", "has": "GirCore.Gtk-4.0"}, {"at": "src/app/dev/platforms/desktop/DevToys.Linux/LinuxProgram.cs:34", "has": "Gtk.Application.New"}]` |  |  |  |  |  |  |  |
| Blazor WebView UI | applicazione |  | DevToys | Windows desktop shell, macOS desktop shell, Linux desktop shell | Shared Razor class library implementing the Blazor Hybrid workspace, built-in Settings and Extensions Manager tools, smart-detection detectors, Monaco editor, and Fluent-style component library. | src/app/dev/DevToys.Blazor | `[{"at": "src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:1", "has": "Microsoft.NET.Sdk.Razor"}, {"at": "src/app/dev/DevToys.Blazor/Main.razor:1", "has": "typeof(Main).Assembly"}]` |  |  |  |  |  |  |  |
| CLI application | applicazione |  | DevToys | Developer workstation terminal | Cross-platform console runner discovering MEF ICommandLineTool plugins and executing them via System.CommandLine with stdin piping. | src/app/dev/platforms/desktop/DevToys.CLI | `[{"at": "src/app/dev/platforms/desktop/DevToys.CLI/DevToys.CLI.csproj:16", "has": "System.CommandLine"}, {"at": "src/app/dev/platforms/desktop/DevToys.CLI/Program.cs:70", "has": "new RootCommand(\"DevToys\")"}]` |  |  |  |  |  |  |  |
| Core runtime engine | funzionalità |  | DevToys |  | Shared non-UI runtime providing MEF plugin composition, tool cataloging, Smart Detection, MVVM view models, settings management, update checks, file logging, and localization resources. | src/app/dev/DevToys.Core, src/app/dev/DevToys.Business, src/app/dev/DevToys.Localization, src/app/dev/shared | `[{"at": "src/app/dev/DevToys.Core/DevToys.Core.csproj:1", "has": "Microsoft.NET.Sdk"}, {"at": "src/app/dev/DevToys.Business/ViewModels/MainWindowViewModel.cs:20", "has": "class MainWindowViewModel"}]` |  |  |  |  |  |  |  |
| Extension SDK | servizio o API |  | DevToys |  | Public NuGet SDK defining IGuiTool, ICommandLineTool, IDataTypeDetector, UI component contracts, settings, clipboard, and file storage interfaces for DevToys extensions. | src/app/dev/DevToys.Api | `[{"at": "src/app/dev/DevToys.Api/DevToys.Api.csproj:12", "has": "SDK for developing extensions for DevToys"}, {"at": "src/app/dev/DevToys.Api/Tool/GUI/IGuiTool.cs:1", "has": "namespace DevToys.Api;"}]` |  |  |  |  |  |  |  |
| Local application storage | filesystem |  | DevToys |  | Per-user local application data, cache, and macOS Library directories storing settings, installed NuGet plugins, scheduled removals, rotating logs, and temporary files. | src/app/dev/platforms/desktop/DevToys.Windows/Core/Constants.cs, src/app/dev/platforms/desktop/DevToys.Linux/Core/Constants.cs, src/app/dev/platforms/desktop/DevToys.MacOS/Core/Constants.cs, src/app/dev/platforms/desktop/DevToys.CLI/Core/Constants.cs | `[{"at": "src/app/dev/platforms/desktop/DevToys.Windows/Core/Constants.cs:8", "has": "AppCacheDirectory"}, {"at": "src/app/dev/platforms/desktop/DevToys.MacOS/Core/Constants.cs:9", "has": "PluginInstallationFolder"}]` |  |  |  |  |  |  |  |
| Build and CI pipeline | funzionalità |  | DevToys |  | NUKE build automation, bootstrap scripts, Roslyn Resx culture source generator, frontend asset pipeline, xUnit test suite, GitHub Actions CI, and Chocolatey packaging. | src/build, src/generators/ResxHelperGenerator, tools, chocolatey, .github, .nuke, .vscode, build.cmd, build.ps1, build.sh, init.cmd, init.ps1, init.sh, global.json, nuget.config, crowdin.yml, src/DevToys-Windows.sln, src/DevToys-MacOS.sln, src/DevToys-Linux.sln, src/Build.sln, src/Directory.Build.props, src/Directory.Build.targets, src/Directory.Packages.props, src/Environment.props, src/app/tests/DevToys.UnitTests | `[{"at": "src/build/Build.cs:19", "has": "class Build : NukeBuild"}, {"at": ".github/workflows/ci.yml:23", "has": "./build.cmd RunTests"}]` |  |  |  |  |  |  |  |
| Windows WPF window and WebView2 host | schermata |  | Windows desktop shell | Windows PC | WPF MicaWindowWithOverlay main window hosting CustomBlazorWebView (WebView2) with wwwroot/index.html and DevToys.Blazor.Main. | src/app/dev/platforms/desktop/DevToys.Windows/App.xaml, src/app/dev/platforms/desktop/DevToys.Windows/App.xaml.cs, src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml, src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml.cs, src/app/dev/platforms/desktop/DevToys.Windows/Controls, src/app/dev/platforms/desktop/DevToys.Windows/Native, src/app/dev/platforms/desktop/DevToys.Windows/wwwroot/index.html | `[{"at": "src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml:25", "has": "CustomBlazorWebView"}, {"at": "src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml.cs:64", "has": "new MefComposer("}]` |  |  |  |  |  |  |  |
| Windows platform services | funzionalità |  | Windows desktop shell |  | MEF-exported Windows implementations of clipboard, Win32 file dialogs and storage, INI settings persistence, system fonts, dark/light theme detection, window state, and EcoQoS efficiency mode. | src/app/dev/platforms/desktop/DevToys.Windows/Core/Clipboard.cs, src/app/dev/platforms/desktop/DevToys.Windows/Core/FileStorage.cs, src/app/dev/platforms/desktop/DevToys.Windows/Core/FontProvider.cs, src/app/dev/platforms/desktop/DevToys.Windows/Core/SettingsStorage.cs, src/app/dev/platforms/desktop/DevToys.Windows/Core/ThemeListener.cs, src/app/dev/platforms/desktop/DevToys.Windows/Core/WindowService.cs, src/app/dev/platforms/desktop/DevToys.Windows/Core/EfficiencyModeService.cs | `[{"at": "src/app/dev/platforms/desktop/DevToys.Windows/Core/SettingsStorage.cs:11", "has": "SettingsFileName = \"settings.ini\""}, {"at": "src/app/dev/platforms/desktop/DevToys.Windows/Core/Clipboard.cs:17", "has": "[Export(typeof(Api.IClipboard))]"}]` |  |  |  |  |  |  |  |
| Windows taskbar jump list | funzionalità |  | Windows desktop shell |  | Synchronizes user favorite tools to the Windows taskbar JumpList so tools can be launched directly via --tool arguments. | src/app/dev/platforms/desktop/DevToys.Windows/Core/TaskbarJumpListService.cs | `[{"at": "src/app/dev/platforms/desktop/DevToys.Windows/Core/TaskbarJumpListService.cs:20", "has": "FavoriteToolsChanged +="}, {"at": "src/app/dev/platforms/desktop/DevToys.Windows/Core/TaskbarJumpListService.cs:52", "has": "jumpList.Apply();"}]` |  |  |  |  |  |  |  |
| macOS AppKit window and WKWebView host | schermata |  | macOS desktop shell | macOS computer | NSApplicationDelegate, AppMenuBar, NSWindow MainWindow, and custom BlazorWkWebView/BlazorWebViewManager mounting DevToys.Blazor.Main. | src/app/dev/platforms/desktop/DevToys.MacOS/Program.cs, src/app/dev/platforms/desktop/DevToys.MacOS/AppDelegate.cs, src/app/dev/platforms/desktop/DevToys.MacOS/Views, src/app/dev/platforms/desktop/DevToys.MacOS/Controls | `[{"at": "src/app/dev/platforms/desktop/DevToys.MacOS/AppDelegate.cs:65", "has": "new MefComposer("}, {"at": "src/app/dev/platforms/desktop/DevToys.MacOS/Views/MainWindow.cs:173", "has": "ComponentType = typeof(Main)"}]` |  |  |  |  |  |  |  |
| macOS platform services | funzionalità |  | macOS desktop shell |  | MEF-exported macOS implementations of NSPasteboard clipboard, file storage, NSUserDefaults settings persistence, fonts, theme detection, and window management. | src/app/dev/platforms/desktop/DevToys.MacOS/Core/Clipboard.cs, src/app/dev/platforms/desktop/DevToys.MacOS/Core/FileStorage.cs, src/app/dev/platforms/desktop/DevToys.MacOS/Core/FontProvider.cs, src/app/dev/platforms/desktop/DevToys.MacOS/Core/SettingsStorage.cs, src/app/dev/platforms/desktop/DevToys.MacOS/Core/ThemeListener.cs, src/app/dev/platforms/desktop/DevToys.MacOS/Core/WindowService.cs | `[{"at": "src/app/dev/platforms/desktop/DevToys.MacOS/Core/SettingsStorage.cs:26", "has": "NSUserDefaults.StandardUserDefaults"}, {"at": "src/app/dev/platforms/desktop/DevToys.MacOS/Core/Clipboard.cs:29", "has": "NSPasteboard.GeneralPasteboard"}]` |  |  |  |  |  |  |  |
| Linux GTK4 window and WebKitGTK host | schermata |  | Linux desktop shell | Linux desktop | GTK4 ApplicationWindow and custom WebKitGTK BlazorWebView/BlazorWebViewManager mounting DevToys.Blazor.Main. | src/app/dev/platforms/desktop/DevToys.Linux/Program.cs, src/app/dev/platforms/desktop/DevToys.Linux/LinuxProgram.cs, src/app/dev/platforms/desktop/DevToys.Linux/MainWindow.cs, src/app/dev/platforms/desktop/DevToys.Linux/Components | `[{"at": "src/app/dev/platforms/desktop/DevToys.Linux/LinuxProgram.cs:68", "has": "new MefComposer("}, {"at": "src/app/dev/platforms/desktop/DevToys.Linux/MainWindow.cs:66", "has": "ComponentType = typeof(Main)"}]` |  |  |  |  |  |  |  |
| Linux platform services | funzionalità |  | Linux desktop shell |  | MEF-exported Linux implementations of GDK clipboard, GTK file pickers and storage, INI settings persistence, fonts, theme detection, and window management. | src/app/dev/platforms/desktop/DevToys.Linux/Core/Clipboard.cs, src/app/dev/platforms/desktop/DevToys.Linux/Core/FileStorage.cs, src/app/dev/platforms/desktop/DevToys.Linux/Core/FontProvider.cs, src/app/dev/platforms/desktop/DevToys.Linux/Core/SettingsStorage.cs, src/app/dev/platforms/desktop/DevToys.Linux/Core/ThemeListener.cs, src/app/dev/platforms/desktop/DevToys.Linux/Core/WindowService.cs | `[{"at": "src/app/dev/platforms/desktop/DevToys.Linux/Core/FileStorage.cs:8", "has": "[Export(typeof(IFileStorage))]"}, {"at": "src/app/dev/platforms/desktop/DevToys.Linux/Core/Clipboard.cs:12", "has": "[Export(typeof(IClipboard))]"}]` |  |  |  |  |  |  |  |
| Main workspace shell | schermata |  | Blazor WebView UI | Windows desktop shell, macOS desktop shell, Linux desktop shell | Root Blazor page (/) rendering the navigation sidebar, search bar, update indicators, theme container, compact overlay toggle, and active tool or group host. | src/app/dev/DevToys.Blazor/Main.razor, src/app/dev/DevToys.Blazor/Pages/MainLayout.razor, src/app/dev/DevToys.Blazor/Pages/MainLayout.razor.cs, src/app/dev/DevToys.Blazor/Pages/Index.razor, src/app/dev/DevToys.Blazor/Pages/Index.razor.cs | `[{"at": "src/app/dev/DevToys.Blazor/Pages/Index.razor:1", "has": "@page \"/\""}, {"at": "src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:95", "has": "ViewModel.Startup();"}]` | GET / |  |  |  |  |  |  |
| Tool group gallery | schermata |  | Blazor WebView UI | Windows desktop shell, macOS desktop shell, Linux desktop shell | Grid view displaying tools inside All Tools or any built-in/plugin tool group with open-in-new-window and issue suggestion actions. | src/app/dev/DevToys.Blazor/Pages/SubPages/ToolGroup.razor, src/app/dev/DevToys.Blazor/Pages/SubPages/ToolGroup.razor.cs, src/app/dev/DevToys.Blazor/BuiltInGroups | `[{"at": "src/app/dev/DevToys.Blazor/Pages/SubPages/ToolGroup.razor.cs:68", "has": "private void OnToolSelected"}, {"at": "src/app/dev/DevToys.Blazor/Pages/SubPages/ToolGroup.razor.cs:76", "has": "CommandLineLauncherService.LaunchTool"}]` |  |  |  |  |  |  |  |
| Active tool host page | schermata |  | Blazor WebView UI | Windows desktop shell, macOS desktop shell, Linux desktop shell | Dynamic presenter rendering an IGuiTool's declarative UIToolView element tree, dialogs, full-screen toggle, favorite toggle, and hot-reload refresh. | src/app/dev/DevToys.Blazor/Pages/SubPages/ToolPage.razor, src/app/dev/DevToys.Blazor/Pages/SubPages/ToolPage.razor.cs, src/app/dev/DevToys.Blazor/Components/UIElements | `[{"at": "src/app/dev/DevToys.Blazor/Pages/SubPages/ToolPage.razor.cs:48", "has": "ViewModel.Load(GuiToolViewItem);"}, {"at": "src/app/dev/DevToys.Blazor/Pages/SubPages/ToolPage.razor.cs:125", "has": "ToggleSelectedMenuItemFavoriteCommand.Execute"}]` |  |  |  |  |  |  |  |
| First start and changelog dialogs | schermata |  | Blazor WebView UI | Windows desktop shell, macOS desktop shell, Linux desktop shell | Modal onboarding dialog capturing initial update-check preference and What's New changelog dialog rendering embedded Markdown release notes via Markdig. | src/app/dev/DevToys.Blazor/Pages/Dialogs/FirstStartDialog.razor, src/app/dev/DevToys.Blazor/Pages/Dialogs/FirstStartDialog.razor.cs, src/app/dev/DevToys.Blazor/Pages/Dialogs/WhatsNewDialog.razor, src/app/dev/DevToys.Blazor/Pages/Dialogs/WhatsNewDialog.razor.cs, src/app/dev/DevToys.Blazor/Assets/changelog.md | `[{"at": "src/app/dev/DevToys.Blazor/Pages/Dialogs/FirstStartDialog.razor.cs:40", "has": "PredefinedSettings.CheckForUpdate"}, {"at": "src/app/dev/DevToys.Blazor/Pages/Dialogs/WhatsNewDialog.razor.cs:33", "has": "Markdown.ToHtml(parts[1])"}]` |  |  |  |  |  |  |  |
| Extensions Manager screen | schermata |  | Blazor WebView UI | Windows desktop shell, macOS desktop shell, Linux desktop shell | Built-in footer GUI tool for listing installed extensions, picking .nupkg packages to install, scheduling removals, and opening NuGet update or discovery links. | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs | `[{"at": "src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:30", "has": "class ExtensionsManagerGuiTool : IGuiTool"}, {"at": "src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:159", "has": "ExtensionInstallationManager.InstallExtensionAsync"}]` |  |  |  |  |  |  |  |
| Extension installation manager | funzionalità |  | Blazor WebView UI |  | Extracts .nupkg extensions with path-traversal protection and OS/arch runtime filtering, schedules uninstall.txt removals on startup, and queries NuGet flat-container API for updates. | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs, src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationResult.cs | `[{"at": "src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:88", "has": "InstallExtensionAsync(SandboxedFileReader nugetPackageFile)"}, {"at": "src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:162", "has": "https://api.nuget.org/v3-flatcontainer/{0}/index.json"}]` |  |  |  |  |  |  |  |
| Settings screen | schermata |  | Blazor WebView UI | Windows desktop shell, macOS desktop shell, Linux desktop shell | Built-in footer GUI tool for configuring language, theme, compact mode, update checks, Smart Detection, Monaco text editor options, opening the log folder, and launching external project links. | src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs | `[{"at": "src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs:23", "has": "class SettingsGuiTool : IGuiTool"}, {"at": "src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs:318", "has": "_settingsProvider.SetSetting(PredefinedSettings.Language"}]` |  |  |  |  |  |  |  |
| Built-in data type detectors | funzionalità |  | Blazor WebView UI |  | Thirteen MEF-exported IDataTypeDetector implementations classifying clipboard/input data as text, JSON, JSON array, XML, XSD, Base64 text/image, GZip, Date, Image, or files. | src/app/dev/DevToys.Blazor/BuiltInDataTypeDetectors | `[{"at": "src/app/dev/DevToys.Blazor/BuiltInDataTypeDetectors/JsonDataTypeDetector.cs:1", "has": "using"}, {"at": "src/app/dev/DevToys.Blazor/BuiltInDataTypeDetectors/TextDataTypeDetector.cs:1", "has": "namespace"}]` |  |  |  |  |  |  |  |
| Monaco editor and Blazor JS bridge | funzionalità |  | Blazor WebView UI |  | JSInterop bridge connecting Blazor components and plugin language services to Monaco Editor, DOM focus/popover helpers, and embedded wwwroot static assets. | src/app/dev/DevToys.Blazor/Components/Text/MonacoEditor, src/app/dev/DevToys.Blazor/Core/Services/MonacoLanguageService.cs, src/app/dev/DevToys.Blazor/Core/Services/DocumentEventService.cs, src/app/dev/DevToys.Blazor/Assets/javascript, src/app/dev/DevToys.Blazor/wwwroot | `[{"at": "src/app/dev/DevToys.Blazor/Core/Services/MonacoLanguageService.cs:47", "has": "[JSInvokable]"}, {"at": "src/app/dev/DevToys.Blazor/Components/Text/MonacoEditor/RicherMonacoEditorBase.cs:326", "has": "[JSInvokable]"}]` |  |  |  |  |  |  |  |
| Blazor UI component library and services | funzionalità |  | Blazor WebView UI |  | Reusable Fluent-inspired Blazor UI controls, dialog/popover/context-menu services, third-party font loader, culture switcher, and embedded file provider. | src/app/dev/DevToys.Blazor/Components/BasicInput, src/app/dev/DevToys.Blazor/Components/Collections, src/app/dev/DevToys.Blazor/Components/Layout, src/app/dev/DevToys.Blazor/Components/Menu, src/app/dev/DevToys.Blazor/Core/Services/ContextMenuService.cs, src/app/dev/DevToys.Blazor/Core/Services/FontService.cs, src/app/dev/DevToys.Blazor/Core/Services/GlobalDialogService.cs, src/app/dev/DevToys.Blazor/Core/Services/PopoverService.cs, src/app/dev/DevToys.Blazor/Core/Services/UIDialogService.cs, src/app/dev/DevToys.Blazor/Core/Languages, src/app/dev/DevToys.Blazor/Core/DevToysBlazorEmbeddedFileProvider.cs | `[{"at": "src/app/dev/DevToys.Blazor/Components/Menu/NavBar/NavBar.razor.cs:189", "has": "[JSInvokable]"}, {"at": "src/app/dev/DevToys.Blazor/Pages/MainLayout.razor.cs:50", "has": "FontService.ImportThirdPartyFontsAsync()"}]` |  |  |  |  |  |  |  |
| CLI command dispatcher | funzionalità |  | CLI application |  | Maps discovered MEF ICommandLineTool plugins and their OneOf options onto System.CommandLine subcommands, reads redirected stdin, and executes the requested tool. | src/app/dev/platforms/desktop/DevToys.CLI/Program.cs, src/app/dev/platforms/desktop/DevToys.CLI/CommandToICommandLineToolMap.cs, src/app/dev/platforms/desktop/DevToys.CLI/OptionToICommandLineToolMap.cs, src/app/dev/platforms/desktop/DevToys.CLI/CommandLineToolMetadata.cs, src/app/dev/platforms/desktop/DevToys.CLI/Core/OneOfParser.cs, src/app/dev/platforms/desktop/DevToys.CLI/Core/OneOfOption.cs | `[{"at": "src/app/dev/platforms/desktop/DevToys.CLI/Program.cs:86", "has": "ImportMany<ICommandLineTool, CommandLineToolMetadata>()"}, {"at": "src/app/dev/platforms/desktop/DevToys.CLI/Program.cs:120", "has": "rootCommand.InvokeAsync(args)"}]` |  |  |  |  |  |  |  |
| CLI storage services | funzionalità |  | CLI application |  | MEF-exported CLI file storage and INI settings persistence in the DevToys-CLI local application data folder. | src/app/dev/platforms/desktop/DevToys.CLI/Core/FileStorage/FileStorage.cs, src/app/dev/platforms/desktop/DevToys.CLI/Core/Settings/SettingsStorage.cs | `[{"at": "src/app/dev/platforms/desktop/DevToys.CLI/Core/Settings/SettingsStorage.cs:10", "has": "SettingsFileName = \"settings.ini\""}, {"at": "src/app/dev/platforms/desktop/DevToys.CLI/Core/FileStorage/FileStorage.cs:7", "has": "[Export(typeof(IFileStorage))]"}]` |  |  |  |  |  |  |  |
| MEF plugin composer | funzionalità |  | Core runtime engine |  | Composes built-in assemblies, Plugins directories, and the optional EXTRAPLUGIN directory into a System.ComponentModel.Composition container with cross-assembly resolution. | src/app/dev/DevToys.Core/Mef | `[{"at": "src/app/dev/DevToys.Core/Mef/MefComposer.cs:33", "has": "Environment.GetEnvironmentVariable(ExtraPluginEnvironmentVariableName)"}, {"at": "src/app/dev/DevToys.Core/Mef/MefComposer.cs:125", "has": "new RecursiveDirectoryCatalog(pluginFolder)"}]` |  |  |  |  |  |  |  |
| GUI tool registry and search | funzionalità |  | Core runtime engine |  | Orders MEF-imported GUI tools and groups, tracks favorite and recently used tools in settings, and performs FuzzySharp fuzzy search across titles and keywords. | src/app/dev/DevToys.Core/Tools/GuiToolProvider.cs, src/app/dev/DevToys.Core/Tools/GuiToolInstance.cs, src/app/dev/DevToys.Core/Tools/ViewItems, src/app/dev/DevToys.Core/Tools/Metadata, src/app/dev/DevToys.Core/ExtensionOrderer.cs | `[{"at": "src/app/dev/DevToys.Core/Tools/GuiToolProvider.cs:56", "has": "public GuiToolProvider("}, {"at": "src/app/dev/DevToys.Core/Tools/GuiToolProvider.cs:187", "has": "SetToolIsFavorite"}]` |  |  |  |  |  |  |  |
| Smart Detection engine | funzionalità |  | Core runtime engine |  | Runs hierarchical IDataTypeDetector trees against raw clipboard or input payloads and ranks compatible GUI tools. | src/app/dev/DevToys.Core/Tools/SmartDetectionService.cs, src/app/dev/DevToys.Core/Tools/SmartDetectedTool.cs | `[{"at": "src/app/dev/DevToys.Core/Tools/SmartDetectionService.cs:45", "has": "DetectAsync(object? rawData"}, {"at": "src/app/dev/DevToys.Core/Tools/SmartDetectionService.cs:172", "has": "detector.TryDetectDataAsync"}]` |  |  |  |  |  |  |  |
| Main window coordinator | funzionalità |  | Core runtime engine |  | MVVM view models and launcher coordinating tool navigation history, fuzzy search, clipboard Smart Detection triggers, update checks, and spawning secondary windows via --tool. | src/app/dev/DevToys.Business/ViewModels/MainWindowViewModel.cs, src/app/dev/DevToys.Business/ViewModels/ToolGroupPageViewModel.cs, src/app/dev/DevToys.Business/ViewModels/ToolPageViewModel.cs, src/app/dev/DevToys.Business/Services/CommandLineLauncherService.cs, src/app/dev/DevToys.Core/TitleBarInfoProvider.cs | `[{"at": "src/app/dev/DevToys.Business/ViewModels/MainWindowViewModel.cs:207", "has": "RunSmartDetectionAsync"}, {"at": "src/app/dev/DevToys.Business/Services/CommandLineLauncherService.cs:41", "has": "LaunchTool(string toolInternalName)"}]` |  |  |  |  |  |  |  |
| Settings provider | funzionalità |  | Core runtime engine |  | Typed serialization, deserialization, change notification, and defaults layer over platform-specific ISettingsStorage backends. | src/app/dev/DevToys.Core/Settings/SettingsProvider.cs, src/app/dev/DevToys.Core/Settings/PredefinedSettings.cs, src/app/dev/DevToys.Core/Settings/ISettingsStorage.cs | `[{"at": "src/app/dev/DevToys.Core/Settings/SettingsProvider.cs:25", "has": "_settingsStorage.TryReadSetting"}, {"at": "src/app/dev/DevToys.Core/Settings/SettingsProvider.cs:88", "has": "_settingsStorage.WriteSetting"}]` |  |  |  |  |  |  |  |
| Update check and HTTP client | funzionalità |  | Core runtime engine |  | Shared HttpClient wrapper and release comparator querying GitHub Releases API for newer stable or preview versions of DevToys. | src/app/dev/DevToys.Core/AppHelper.cs, src/app/dev/DevToys.Core/Web/WebClientService.cs, src/app/dev/DevToys.Core/Web/IWebClientService.cs, src/app/dev/DevToys.Core/Version, src/app/dev/DevToys.Core/Models/GitHubRelease.cs | `[{"at": "src/app/dev/DevToys.Core/AppHelper.cs:90", "has": "https://api.github.com/repos/DevToys-app/DevToys/releases"}, {"at": "src/app/dev/DevToys.Core/Web/WebClientService.cs:22", "has": "_httpClient.GetStringAsync"}]` |  |  |  |  |  |  |  |
| Diagnostic file logger | funzionalità |  | Core runtime engine |  | Asynchronous queue-backed Microsoft.Extensions.Logging file logger writing per-session log files and pruning logs older than two days. | src/app/dev/DevToys.Core/Logging | `[{"at": "src/app/dev/DevToys.Core/Logging/FileLoggerProvider.cs:27", "has": "logFileName = $\"log-"}, {"at": "src/app/dev/DevToys.Core/Logging/FileLoggerProvider.cs:112", "has": "ClearOlderLogFiles()"}]` |  |  |  |  |  |  |  |
| OS shell launcher and file helper | funzionalità |  | Core runtime engine |  | Cross-platform OS helpers launching external URLs, folders, and child app windows (UseShellExecute/xdg-open/open), managing temp files, and forwarding .NET hot-reload notifications. | src/app/dev/DevToys.Core/OSHelper.cs, src/app/dev/DevToys.Core/FileHelper.cs, src/app/dev/DevToys.Core/Debugger | `[{"at": "src/app/dev/DevToys.Core/OSHelper.cs:53", "has": "Process.Start(new ProcessStartInfo"}, {"at": "src/app/dev/DevToys.Core/FileHelper.cs:12", "has": "CreateTempFile"}]` |  |  |  |  |  |  |  |
| Localization resources | funzionalità |  | Core runtime engine |  | Shared .resx string tables across dozens of locales compiled with ResxHelperGenerator to expose supported cultures to LanguageManager. | src/app/dev/DevToys.Localization | `[{"at": "src/app/dev/DevToys.Localization/DevToys.Localization.csproj:82", "has": "AdditionalFiles Include=\"**\\*.resx\""}, {"at": "src/app/dev/DevToys.Localization/DevToys.Localization.csproj:87", "has": "ResxHelperGenerator.dll"}]` |  |  |  |  |  |  |  |
| User settings store | entità |  | Local application storage | Local application storage | Persisted user preferences (theme, language, editor options, recent/favorite tools, window bounds, update check toggle) kept in settings.ini on Windows/Linux/CLI and NSUserDefaults on macOS. | store:local_storage/settings.ini, store:macos_defaults/NSUserDefaults | `[{"at": "src/app/dev/platforms/desktop/DevToys.Windows/Core/SettingsStorage.cs:84", "has": "OpenWriteFile(SettingsFileName"}, {"at": "src/app/dev/platforms/desktop/DevToys.MacOS/Core/SettingsStorage.cs:55", "has": "userDefaults.SetString"}]` |  |  |  |  |  |  |  |
| Installed plugins directory | entità |  | Local application storage | Local application storage | Extracted NuGet extension folders containing plugin assemblies and .nuspec manifests scanned by MEF at startup and by Extensions Manager. | store:local_storage/Plugins | `[{"at": "src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:126", "has": "reader.ExtractFile(packagedFile"}, {"at": "src/app/dev/DevToys.Core/Mef/MefComposer.cs:179", "has": "Directory.EnumerateDirectories(pluginFolder"}]` |  |  |  |  |  |  |  |
| Scheduled extension removal queue | entità |  | Local application storage | Local application storage | Line-delimited text file recording extension paths queued for deletion on the next single-instance startup before MEF locks their DLLs. | store:local_storage/Plugins/uninstall.txt | `[{"at": "src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:26", "has": "uninstall.txt"}, {"at": "src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:84", "has": "File.AppendAllLines(scheduledForUninstallFilePath"}]` |  |  |  |  |  |  |  |
| Application log files | entità |  | Local application storage | Local application storage | Per-session timestamped diagnostic text logs (Logs/log-*.txt) retained for 48 hours and accessible from Settings. | store:local_storage/Logs | `[{"at": "src/app/dev/DevToys.Core/Logging/FileLoggerProvider.cs:28", "has": "Path.Combine(LogFolderName, logFileName)"}, {"at": "src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs:458", "has": "OSHelper.OpenFileInShell(logsFolder)"}]` |  |  |  |  |  |  |  |
| Temporary workspace files | entità |  | Local application storage | Local application storage | Transient files created in AppTempFolder for tools and image preview export, cleared at application startup and shutdown. | store:local_storage/Temp | `[{"at": "src/app/dev/DevToys.Core/FileHelper.cs:26", "has": "File.Create(tempFilePath).Dispose();"}, {"at": "src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml.cs:50", "has": "FileHelper.ClearTempFiles(Constants.AppTempFolder);"}]` |  |  |  |  |  |  |  |
| NUKE build orchestrator | funzionalità |  | Build and CI pipeline |  | C# NUKE build program executing Clean, Restore, SetVersion, CompileGenerators, Compile, RunTests, GenerateSdkNuGet, and platform-specific PublishApp targets. | src/build, build.cmd, build.ps1, build.sh, .nuke | `[{"at": "src/build/Build.cs:114", "has": "Target RunTests"}, {"at": "src/build/Build.cs:146", "has": "Target PublishApp"}]` |  |  |  |  |  |  |  |
| Bootstrap and Monaco restore scripts | funzionalità |  | Build and CI pipeline |  | Cross-platform PowerShell and POSIX shell scripts installing the pinned .NET 8 SDK, macOS workload, NuGet/npm packages, and downloading the Monaco Editor tarball. | init.cmd, init.ps1, init.sh, tools | `[{"at": "init.ps1:24", "has": "restore -p:RestoreNpm=true"}, {"at": "tools/Restore-MonacoEditor.ps1:24", "has": "https://registry.npmjs.org/monaco-editor/"}]` |  |  |  |  |  |  |  |
| Frontend Gulp and TypeScript pipeline | funzionalità |  | Build and CI pipeline |  | MSBuild-triggered npm restore, TypeScript ES2015 compilation, Rollup JS bundling (devtoys.g.js), and Dart Sass compilation (devtoys.g.css) for DevToys.Blazor. | src/app/dev/DevToys.Blazor/package.json, src/app/dev/DevToys.Blazor/gulpfile.js, src/app/dev/DevToys.Blazor/tsconfig.json | `[{"at": "src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:139", "has": "gulp devtoysJavaScript"}, {"at": "src/app/dev/DevToys.Blazor/gulpfile.js:32", "has": "function devtoysSass()"}]` |  |  |  |  |  |  |  |
| Resx culture source generator | funzionalità |  | Build and CI pipeline |  | Roslyn C# ISourceGenerator compiled ahead of the main solutions to inspect .resx files and emit supported culture lists for DevToys.Localization. | src/generators/ResxHelperGenerator | `[{"at": "src/generators/ResxHelperGenerator/CultureHelperGenerator.cs:14", "has": "class CultureHelperGenerator : ISourceGenerator"}, {"at": "src/build/Build.cs:68", "has": "Target CompileGenerators"}]` |  |  |  |  |  |  |  |
| Unit test suite | funzionalità |  | Build and CI pipeline |  | xUnit, Moq, and FluentAssertions test suite covering MEF composition, Smart Detection, data type detectors, CLI OneOf parsing, extension installation security, and Blazor helpers. | src/app/tests/DevToys.UnitTests | `[{"at": "src/app/tests/DevToys.UnitTests/DevToys.UnitTests.csproj:13", "has": "Include=\"xunit\""}, {"at": "src/build/Build.cs:119", "has": "GlobFiles(\"**/*Tests.csproj\")"}]` |  |  |  |  |  |  |  |
| CI workflows and Chocolatey packaging | funzionalità |  | Build and CI pipeline |  | GitHub Actions cross-platform pull request verification, issue auto-labeling, Crowdin localization configuration, and legacy Windows Chocolatey packaging scripts. | .github/workflows, chocolatey, crowdin.yml | `[{"at": ".github/workflows/ci.yml:38", "has": "./build.cmd RunTests"}, {"at": "crowdin.yml:2", "has": "source: /src/**/*.resx"}]` |  |  |  |  |  |  |  |
| Developer | attore | external |  |  | End user running DevToys desktop GUI or CLI to inspect, transform, and format developer data offline. |  | `[{"at": "src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:186", "has": "OnSearchQueryChanged"}]` |  | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:186, src/app/dev/platforms/desktop/DevToys.CLI/Program.cs:46 |  |  |  |  |  |
| Extension author | attore | external |  |  | Third-party or first-party plugin developer building MEF extensions against DevToys.Api and testing them with EXTRAPLUGIN. |  | `[{"at": "src/app/dev/DevToys.Api/DevToys.Api.csproj:12", "has": "SDK for developing extensions"}]` |  | src/app/dev/DevToys.Api/DevToys.Api.csproj:12, src/app/dev/DevToys.Core/Mef/MefComposer.cs:12 |  |  |  |  |  |
| Maintainer | attore | external |  |  | Repository maintainer running NUKE targets to compile, test, pack the DevToys.Api SDK, and publish desktop and CLI binaries. |  | `[{"at": "src/build/Build.cs:127", "has": "Target GenerateSdkNuGet"}]` |  | src/build/Build.cs:127, build.ps1:27 |  |  |  |  |  |
| Windows PC | dispositivo | external |  |  | Windows 10/11 desktop host running the WPF and WebView2 edition of DevToys. |  | `[{"at": "src/app/dev/platforms/desktop/DevToys.Windows/DevToys.Windows.csproj:4", "has": "<TargetFramework>$(NetCoreWindows)</TargetFramework>"}]` |  | src/app/dev/platforms/desktop/DevToys.Windows/DevToys.Windows.csproj:4 |  |  |  |  |  |
| macOS computer | dispositivo | external |  |  | macOS 12+ Apple Silicon or Intel computer running the AppKit and WKWebView edition of DevToys. |  | `[{"at": "src/app/dev/platforms/desktop/DevToys.MacOS/DevToys.MacOS.csproj:4", "has": "<TargetFramework>$(NetMacOS)</TargetFramework>"}]` |  | src/app/dev/platforms/desktop/DevToys.MacOS/DevToys.MacOS.csproj:4 |  |  |  |  |  |
| Linux desktop | dispositivo | external |  |  | Linux desktop environment with GTK4 and WebKitGTK 6.0 running the Linux GUI edition of DevToys. |  | `[{"at": "src/app/dev/platforms/desktop/DevToys.Linux/DevToys.Linux.csproj:5", "has": "__LINUX__"}]` |  | src/app/dev/platforms/desktop/DevToys.Linux/DevToys.Linux.csproj:3 |  |  |  |  |  |
| Developer workstation terminal | dispositivo | external |  |  | Command-line shell on Windows, macOS, or Linux invoking DevToys.CLI with arguments or redirected stdin. |  | `[{"at": "src/app/dev/platforms/desktop/DevToys.CLI/DevToys.CLI.csproj:4", "has": "<OutputType>Exe</OutputType>"}]` |  | src/app/dev/platforms/desktop/DevToys.CLI/DevToys.CLI.csproj:4 |  |  |  |  |  |
| OS clipboard | dispositivo | external |  |  | Native operating system clipboard read on window activation for Smart Detection and written when copying values. |  | `[{"at": "src/app/dev/platforms/desktop/DevToys.Windows/Core/Clipboard.cs:28", "has": "GetClipboardDataAsync()"}]` |  | src/app/dev/platforms/desktop/DevToys.Windows/Core/Clipboard.cs:28, src/app/dev/platforms/desktop/DevToys.MacOS/Core/Clipboard.cs:29, src/app/dev/platforms/desktop/DevToys.Linux/Core/Clipboard.cs:25 |  |  |  |  |  |
| User filesystem | filesystem | external |  |  | User-selected .nupkg extension archives and input/output files accessed via native open/save dialogs or CLI file arguments. |  | `[{"at": "src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:155", "has": "PickOpenFilesAsync(\"nupkg\")"}]` |  | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:155, src/app/dev/platforms/desktop/DevToys.Windows/Core/FileStorage.cs:7 |  |  |  |  |  |
| GitHub | servizio o API | external |  |  | GitHub REST API checked for new DevToys releases and GitHub repository pages opened in the system browser. |  | `[{"at": "src/app/dev/DevToys.Core/AppHelper.cs:90", "has": "https://api.github.com/repos/DevToys-app/DevToys/releases"}]` |  | src/app/dev/DevToys.Core/AppHelper.cs:90, src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:238 | github | provider | application release update feed and source repository | HTTPS JSON API calls and browser links |  |
| NuGet | servizio o API | external |  |  | NuGet.org flat-container API queried for newer extension versions and NuGet gallery pages opened to browse or download DevToys extensions. |  | `[{"at": "src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:162", "has": "https://api.nuget.org/v3-flatcontainer/{0}/index.json"}]` |  | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:162, src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:143 | nuget | piattaforma di integrazione | extension package registry and version update feed | HTTPS flat-container JSON API requests and browser links |  |
| npm | servizio o API | external |  |  | Public npm registry providing Gulp/TypeScript/Sass build dependencies and the pinned monaco-editor tarball restored into wwwroot/lib/monaco-editor. |  | `[{"at": "tools/Restore-MonacoEditor.ps1:24", "has": "https://registry.npmjs.org/monaco-editor/"}]` |  | tools/Restore-MonacoEditor.ps1:24, src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:124 | npm | provider | JavaScript package and Monaco Editor tarball registry | HTTPS tarball download and npm install during restore |  |
| Crowdin | servizio o API | external |  |  | Crowdin translation project linked from Settings and synchronized against /src/**/*.resx via crowdin.yml. |  | `[{"at": "src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs:311", "has": "https://crowdin.com/project/devtoys"}]` |  | crowdin.yml:1, src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs:311 | crowdin | piattaforma di integrazione | community localization management platform | automated resx synchronization and browser link |  |
| Github Actions | servizio o API | external |  |  | GitHub Actions hosted runners executing ./build.cmd RunTests across Windows, Ubuntu, and macOS on pull requests and labeling newly opened issues. |  | `[{"at": ".github/workflows/ci.yml:11", "has": "runs-on: windows-latest"}]` |  | .github/workflows/ci.yml:11, .github/workflows/issue_labeler.yml:11 | github.actions | provider | cross-platform continuous integration runner | pull request build and test workflows on Windows, Ubuntu, and macOS |  |
| DevToys.Tools extensions | altro | unseen |  |  | Default converter/formatter/encoder/generator tools and third-party GUI/CLI plugins loaded dynamically at runtime via MEF outside this repository. |  | `[{"at": "CONTRIBUTING.md:126", "has": "DevToys-app/DevToys.Tools"}]` |  | CONTRIBUTING.md:126, src/app/dev/DevToys.Core/Mef/MefComposer.cs:120 |  |  |  |  | External repository https://github.com/DevToys-app/DevToys.Tools and third-party NuGet extension packages installed under Plugins/ or pointed to via EXTRAPLUGIN |

## 4. Flows

### Windows desktop startup and WebView2 boot

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Developer, Windows WPF window and WebView2 host, Temporary workspace files, Extension installation manager, MEF plugin composer, Installed plugins directory, Main workspace shell, Main window coordinator |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | Launches DevToys.Windows executable on Windows PC |
| cambio di un dato | Installed plugins directory | Installed extension DLLs scanned during MEF boot |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Temporary workspace files | Stale temporary files deleted |
| state change | Extension installation manager | Extensions scheduled for removal are deleted |
| shown value | Main window coordinator | Blazor Hybrid workspace rendered inside WebView2 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Windows WPF window and WebView2 host | Windows desktop application launch | attiva | src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml.cs:37 | public MainWindow() |
| 2 | Windows WPF window and WebView2 host | Temporary workspace files | stale temp file cleanup | scrive | src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml.cs:50 | FileHelper.ClearTempFiles(Constants.AppTempFolder); |
| 3 | Windows WPF window and WebView2 host | Extension installation manager | plugin folder configuration and pending removal trigger | chiama | src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml.cs:61 | ExtensionInstallationManager.UninstallExtensionsScheduledForRemoval(); |
| 4 | Installed plugins directory | MEF plugin composer | plugin assemblies from Plugins directories | legge | src/app/dev/DevToys.Core/Mef/MefComposer.cs:125 | new RecursiveDirectoryCatalog(pluginFolder) |
| 5 | Windows WPF window and WebView2 host | MEF plugin composer | built-in assemblies and plugin folder paths | chiama | src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml.cs:65 | new MefComposer( |
| 6 | MEF plugin composer | Main workspace shell | composed IMefProvider service container | trasferisce | src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml.cs:178 | AddSingleton(provider => _mefComposer.Provider) |
| 7 | Windows WPF window and WebView2 host | Main workspace shell | WebView2 root component mount of DevToys.Blazor.Main | chiama | src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml:31 | ComponentType="{x:Type devtoysblazor:Main}" |
| 8 | Main workspace shell | Main window coordinator | initial workspace startup trigger | chiama | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:95 | ViewModel.Startup(); |

### macOS desktop startup and WKWebView boot

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Developer, macOS AppKit window and WKWebView host, Temporary workspace files, Extension installation manager, MEF plugin composer, Main workspace shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | Launches DevToys.app on macOS computer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Temporary workspace files | Stale macOS cache temp files cleared |
| state change | Extension installation manager | Pending plugin removals processed |
| shown value | Main workspace shell | Blazor Hybrid workspace rendered inside WKWebView |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | macOS AppKit window and WKWebView host | macOS app bundle launch | attiva | src/app/dev/platforms/desktop/DevToys.MacOS/Program.cs:5 | NSApplication.Main(args); |
| 2 | macOS AppKit window and WKWebView host | Temporary workspace files | stale temp file cleanup | scrive | src/app/dev/platforms/desktop/DevToys.MacOS/AppDelegate.cs:52 | FileHelper.ClearTempFiles(Constants.AppTempFolder); |
| 3 | macOS AppKit window and WKWebView host | Extension installation manager | macOS bundle and Library plugin folders | chiama | src/app/dev/platforms/desktop/DevToys.MacOS/AppDelegate.cs:62 | ExtensionInstallationManager.UninstallExtensionsScheduledForRemoval(); |
| 4 | macOS AppKit window and WKWebView host | MEF plugin composer | built-in assemblies and macOS plugin folders | chiama | src/app/dev/platforms/desktop/DevToys.MacOS/AppDelegate.cs:66 | new MefComposer( |
| 5 | MEF plugin composer | Main workspace shell | composed IMefProvider singleton | trasferisce | src/app/dev/platforms/desktop/DevToys.MacOS/AppDelegate.cs:132 | AddSingleton(_ => MefComposer!.Provider) |
| 6 | macOS AppKit window and WKWebView host | Main workspace shell | BlazorWkWebView mount of DevToys.Blazor.Main | chiama | src/app/dev/platforms/desktop/DevToys.MacOS/Views/MainWindow.cs:173 | ComponentType = typeof(Main) |

### Linux desktop startup and WebKitGTK boot

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Developer, Linux GTK4 window and WebKitGTK host, Temporary workspace files, Extension installation manager, MEF plugin composer, Main workspace shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | Launches DevToys.Linux GTK4 application |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Temporary workspace files | Stale Linux temp files cleared |
| state change | Extension installation manager | Pending plugin removals processed |
| shown value | Main workspace shell | Blazor Hybrid workspace rendered inside WebKitGTK |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Linux GTK4 window and WebKitGTK host | Linux desktop process launch | attiva | src/app/dev/platforms/desktop/DevToys.Linux/Program.cs:10 | linuxProgram.Application.Run(0, null); |
| 2 | Linux GTK4 window and WebKitGTK host | Temporary workspace files | stale temp file cleanup | scrive | src/app/dev/platforms/desktop/DevToys.Linux/LinuxProgram.cs:58 | FileHelper.ClearTempFiles(Constants.AppTempFolder); |
| 3 | Linux GTK4 window and WebKitGTK host | Extension installation manager | Linux plugin folders and pending uninstall check | chiama | src/app/dev/platforms/desktop/DevToys.Linux/LinuxProgram.cs:65 | ExtensionInstallationManager.UninstallExtensionsScheduledForRemoval(); |
| 4 | Linux GTK4 window and WebKitGTK host | MEF plugin composer | built-in assemblies and Linux plugin folders | chiama | src/app/dev/platforms/desktop/DevToys.Linux/LinuxProgram.cs:69 | new MefComposer( |
| 5 | MEF plugin composer | Main workspace shell | composed IMefProvider singleton | trasferisce | src/app/dev/platforms/desktop/DevToys.Linux/LinuxProgram.cs:121 | AddSingleton(provider => MefComposer!.Provider) |
| 6 | Linux GTK4 window and WebKitGTK host | Main workspace shell | WebKitGTK BlazorWebView mount of DevToys.Blazor.Main | chiama | src/app/dev/platforms/desktop/DevToys.Linux/MainWindow.cs:66 | ComponentType = typeof(Main) |

### MEF plugin discovery and EXTRAPLUGIN loading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico, operativo |
| nodes | Extension author, DevToys.Tools extensions, Installed plugins directory, MEF plugin composer, Extension SDK, GUI tool registry and search, Main workspace shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Extension author | Starts DevToys with EXTRAPLUGIN pointing to an extension build directory |
| cambio di un dato | DevToys.Tools extensions | External extension assemblies present on disk |
| cambio di un dato | Installed plugins directory | Installed .nupkg plugin assemblies present on disk |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Extension SDK | Shared DevToys.Api contract types bound into MEF container |
| shown value | Main workspace shell | Discovered plugin tools appear in sidebar and groups |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Extension author | MEF plugin composer | EXTRAPLUGIN environment variable directory path | attiva | src/app/dev/DevToys.Core/Mef/MefComposer.cs:33 | Environment.GetEnvironmentVariable(ExtraPluginEnvironmentVariableName) |
| 2 | DevToys.Tools extensions | MEF plugin composer | external MEF plugin assemblies from EXTRAPLUGIN | legge | src/app/dev/DevToys.Core/Mef/MefComposer.cs:169 | Directory.Exists(_extraPlugin) |
| 3 | Installed plugins directory | MEF plugin composer | installed extension assemblies from Plugins folders | legge | src/app/dev/DevToys.Core/Mef/MefComposer.cs:179 | Directory.EnumerateDirectories(pluginFolder |
| 4 | MEF plugin composer | Extension SDK | shared DevToys.Api assembly resolution for plugins | usa | src/app/dev/DevToys.Core/Mef/MefComposer.cs:105 | typeof(IMefProvider).Assembly |
| 5 | MEF plugin composer | GUI tool registry and search | exported IGuiTool and GuiToolGroup MEF parts | chiama | src/app/dev/DevToys.Core/Tools/GuiToolProvider.cs:57 | IEnumerable<Lazy<IGuiTool, GuiToolMetadata>> guiTools |
| 6 | GUI tool registry and search | Main workspace shell | ordered navigation sidebar tool and group items | trasferisce | src/app/dev/DevToys.Business/ViewModels/MainWindowViewModel.cs:70 | _guiToolProvider.HeaderAndBodyToolViewItems |

### Tool gallery navigation and active tool rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Tool group gallery, Main window coordinator, Active tool host page, Monaco editor and Blazor JS bridge |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Selects a tool card from the group gallery |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Monaco editor and Blazor JS bridge | Tool UI rendered and focused with interactive Monaco editors |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Tool group gallery | click on a tool card in the group grid | attiva | src/app/dev/DevToys.Blazor/Pages/SubPages/ToolGroup.razor.cs:68 | private void OnToolSelected |
| 2 | Tool group gallery | Main window coordinator | selected GuiToolInstance via ToolSelectedCommand | chiama | src/app/dev/DevToys.Business/ViewModels/ToolGroupPageViewModel.cs:57 | Messenger.Send(new ChangeSelectedMenuItemMessage(tool)); |
| 3 | Main window coordinator | Active tool host page | selected GuiToolViewItem and UIToolView tree | chiama | src/app/dev/DevToys.Blazor/Pages/SubPages/ToolPage.razor.cs:48 | ViewModel.Load(GuiToolViewItem); |
| 4 | Active tool host page | Monaco editor and Blazor JS bridge | DOM focus and Monaco editor JSInterop commands | chiama | src/app/dev/DevToys.Blazor/Pages/SubPages/ToolPage.razor.cs:83 | JSRuntime.InvokeVoidWithErrorHandlingAsync("devtoys.DOM.setFocus" |

### Fuzzy tool search from navigation bar

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Main workspace shell, Main window coordinator, GUI tool registry and search, Active tool host page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Types a search query and picks a tool in the navigation bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Active tool host page | Matching tool opened in the main workspace |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Main workspace shell | search query typed and submitted in navigation search box | attiva | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:186 | private void OnSearchQueryChanged(string searchQuery) |
| 2 | Main workspace shell | Main window coordinator | SearchBoxTextChanged and SearchBoxQuerySubmitted commands | chiama | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:189 | ViewModel.SearchBoxTextChangedCommand.Execute(null); |
| 3 | Main window coordinator | GUI tool registry and search | query string for FuzzySharp matching | chiama | src/app/dev/DevToys.Business/ViewModels/MainWindowViewModel.cs:335 | _guiToolProvider.SearchTools(SearchQuery, SearchResults); |
| 4 | GUI tool registry and search | Main window coordinator | ranked GuiToolViewItem search results | trasferisce | src/app/dev/DevToys.Core/Tools/GuiToolProvider.cs:332 | public void SearchTools(string searchQuery |
| 5 | Main window coordinator | Active tool host page | chosen tool selection navigating to ToolPage | chiama | src/app/dev/DevToys.Business/ViewModels/MainWindowViewModel.cs:357 | SelectedMenuItem = GetBestMenuItemToSelect(selectedSearchResultItem); |

### Clipboard Smart Detection and automatic tool recommendation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Windows PC, OS clipboard, Windows platform services, Main workspace shell, Main window coordinator, Smart Detection engine, Built-in data type detectors, Active tool host page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Windows PC | DevToys desktop window gains focus |
| cambio di un dato | OS clipboard | New text, image, or file content present on OS clipboard |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Active tool host page | Recommended tools highlighted and single-match tool auto-opened with clipboard input |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows PC | Main workspace shell | window activation event | attiva | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:134 | WindowService_WindowActivated |
| 2 | Main workspace shell | Main window coordinator | Smart Detection request with overlay and dialog flags | chiama | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:140 | ViewModel.RunSmartDetectionAsync( |
| 3 | OS clipboard | Windows platform services | raw clipboard text, image, or file paths | legge | src/app/dev/platforms/desktop/DevToys.Windows/Core/Clipboard.cs:28 | GetClipboardDataAsync() |
| 4 | Windows platform services | Main window coordinator | clipboard payload object | trasferisce | src/app/dev/DevToys.Business/ViewModels/MainWindowViewModel.cs:229 | _clipboard.GetClipboardDataAsync() |
| 5 | Main window coordinator | Smart Detection engine | raw clipboard payload for strict detection | chiama | src/app/dev/DevToys.Business/ViewModels/MainWindowViewModel.cs:239 | _smartDetectionService.DetectAsync(rawClipboardData |
| 6 | Smart Detection engine | Built-in data type detectors | hierarchical data classification probes | chiama | src/app/dev/DevToys.Core/Tools/SmartDetectionService.cs:172 | detector.TryDetectDataAsync( |
| 7 | Built-in data type detectors | Smart Detection engine | DataDetectionResult parsed data and type match | trasferisce | src/app/dev/DevToys.Core/Tools/SmartDetectionService.cs:178 | return await detectionTask |
| 8 | Smart Detection engine | Main window coordinator | matched SmartDetectedTool list | trasferisce | src/app/dev/DevToys.Core/Tools/SmartDetectionService.cs:100 | return detectedTools; |
| 9 | Main window coordinator | Active tool host page | auto-selected tool and pasted detected payload | trasferisce | src/app/dev/DevToys.Business/ViewModels/MainWindowViewModel.cs:271 | PassSmartDetectedData( |

### Favorite tool pinning and Windows taskbar JumpList sync

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Developer, Active tool host page, Main window coordinator, GUI tool registry and search, Settings provider, Windows platform services, User settings store, Windows taskbar jump list, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Clicks favorite button on an active tool page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings store | Tool favorite status persisted in settings |
| state change | Windows PC | Windows taskbar JumpList updated with favorite tool shortcuts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Active tool host page | favorite star button click | attiva | src/app/dev/DevToys.Blazor/Pages/SubPages/ToolPage.razor.cs:122 | private void OnToggleFavorite() |
| 2 | Active tool host page | Main window coordinator | toggle favorite command | chiama | src/app/dev/DevToys.Blazor/Pages/SubPages/ToolPage.razor.cs:125 | ToggleSelectedMenuItemFavoriteCommand.Execute(null); |
| 3 | Main window coordinator | GUI tool registry and search | tool instance and new favorite flag | chiama | src/app/dev/DevToys.Business/ViewModels/ToolPageViewModel.cs:68 | _guiToolProvider.SetToolIsFavorite( |
| 4 | GUI tool registry and search | Settings provider | per-tool favorite boolean setting | chiama | src/app/dev/DevToys.Core/Tools/GuiToolProvider.cs:190 | _settingsProvider.SetSetting(isFavoriteSettingDefinition, isFavorite); |
| 5 | Settings provider | Windows platform services | serialized favorite setting key and value | chiama | src/app/dev/DevToys.Core/Settings/SettingsProvider.cs:88 | _settingsStorage.WriteSetting( |
| 6 | Windows platform services | User settings store | updated settings.ini entries | scrive | src/app/dev/platforms/desktop/DevToys.Windows/Core/SettingsStorage.cs:84 | OpenWriteFile(SettingsFileName |
| 7 | GUI tool registry and search | Windows taskbar jump list | FavoriteToolsChanged notification | attiva | src/app/dev/DevToys.Core/Tools/GuiToolProvider.cs:251 | FavoriteToolsChanged?.Invoke(this, EventArgs.Empty); |
| 8 | Windows taskbar jump list | Windows PC | Windows taskbar JumpTask entries with --tool arguments | scrive | src/app/dev/platforms/desktop/DevToys.Windows/Core/TaskbarJumpListService.cs:52 | jumpList.Apply(); |

### Secondary window launch for a specific tool

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Tool group gallery, Main window coordinator, OS shell launcher and file helper, Windows WPF window and WebView2 host |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Clicks Open in new window on a tool card or sidebar context menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Main window coordinator | New window opens directly to the requested tool |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Tool group gallery | open-in-new-window context action | attiva | src/app/dev/DevToys.Blazor/Pages/SubPages/ToolGroup.razor.cs:74 | private void OnOpenInNewWindow(GuiToolInstance item) |
| 2 | Tool group gallery | Main window coordinator | internal tool component name | chiama | src/app/dev/DevToys.Blazor/Pages/SubPages/ToolGroup.razor.cs:76 | CommandLineLauncherService.LaunchTool(item.InternalComponentName); |
| 3 | Main window coordinator | OS shell launcher and file helper | current executable path and --tool argument | chiama | src/app/dev/DevToys.Business/Services/CommandLineLauncherService.cs:47 | OSHelper.OpenFileInShell(appStartExe |
| 4 | OS shell launcher and file helper | Windows WPF window and WebView2 host | new DevToys process started with --tool argument | attiva | src/app/dev/DevToys.Core/OSHelper.cs:53 | Process.Start(new ProcessStartInfo |
| 5 | Windows WPF window and WebView2 host | Main window coordinator | startup command-line argument handling selecting requested tool | chiama | src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml.cs:203 | CommandLineLauncherService>().HandleCommandLineArguments(); |

### CLI plugin execution and stdin piping

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Developer workstation terminal, CLI command dispatcher, Installed plugins directory, MEF plugin composer, DevToys.Tools extensions, CLI storage services, Temporary workspace files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | Invokes DevToys.CLI with a plugin command and options |
| cambio di un dato | Installed plugins directory | Installed CLI plugin DLLs discovered at runtime |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | DevToys.Tools extensions | Plugin command writes output to stdout and returns exit code |
| state change | Temporary workspace files | CLI temporary directory cleaned up on exit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Developer workstation terminal | CLI subcommand arguments and optional piped stdin | attiva | src/app/dev/platforms/desktop/DevToys.CLI/Program.cs:46 | private static void Main(string[] args) |
| 2 | Developer workstation terminal | CLI command dispatcher | args array and redirected Console.In stream | chiama | src/app/dev/platforms/desktop/DevToys.CLI/Program.cs:105 | Console.In.ReadToEndAsync |
| 3 | Installed plugins directory | MEF plugin composer | CLI plugin assemblies from Plugins folder | legge | src/app/dev/platforms/desktop/DevToys.CLI/Program.cs:81 | Path.Combine(AppContext.BaseDirectory, "Plugins") |
| 4 | CLI command dispatcher | MEF plugin composer | MEF composition request for ICommandLineTool parts | chiama | src/app/dev/platforms/desktop/DevToys.CLI/Program.cs:86 | ImportMany<ICommandLineTool, CommandLineToolMetadata>() |
| 5 | MEF plugin composer | CLI command dispatcher | discovered ICommandLineTool plugins and metadata | trasferisce | src/app/dev/platforms/desktop/DevToys.CLI/Program.cs:93 | CreateCommandForTool(commandLineTool) |
| 6 | CLI command dispatcher | DevToys.Tools extensions | parsed option values and invocation cancellation token | chiama | src/app/dev/platforms/desktop/DevToys.CLI/Program.cs:162 | commandLineTool.Value.InvokeAsync(logger |
| 7 | CLI command dispatcher | CLI storage services | CLI log and temp directory access | chiama | src/app/dev/platforms/desktop/DevToys.CLI/Program.cs:28 | AddFile(new FileStorage()) |
| 8 | CLI storage services | Temporary workspace files | temp file cleanup before and after CLI execution | scrive | src/app/dev/platforms/desktop/DevToys.CLI/Program.cs:129 | FileHelper.ClearTempFiles(Constants.AppTempFolder); |

### First-start onboarding and changelog presentation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Developer, Main workspace shell, First start and changelog dialogs, Settings provider, Windows platform services, User settings store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Accepts first-start dialog or dismisses What's New release notes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings store | IsFirstStart, CheckForUpdate, and LastVersionRan persisted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Main workspace shell | first launch or post-upgrade workspace render | attiva | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:248 | ShowFirstStartAndOrWhatsNewDialogsAsync() |
| 2 | Main workspace shell | First start and changelog dialogs | open request for FirstStartDialog or WhatsNewDialog | chiama | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:253 | await _firstStartDialog.OpenAsync(); |
| 3 | First start and changelog dialogs | Settings provider | CheckForUpdate consent and IsFirstStart=false | chiama | src/app/dev/DevToys.Blazor/Pages/Dialogs/FirstStartDialog.razor.cs:40 | SettingsProvider.SetSetting(PredefinedSettings.CheckForUpdate |
| 4 | Main workspace shell | Settings provider | current informational version saved to LastVersionRan | chiama | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:264 | SettingsProvider.SetSetting(PredefinedSettings.LastVersionRan |
| 5 | Settings provider | Windows platform services | serialized onboarding preference values | chiama | src/app/dev/DevToys.Core/Settings/SettingsProvider.cs:88 | _settingsStorage.WriteSetting( |
| 6 | Windows platform services | User settings store | persisted onboarding flags and last-run version | scrive | src/app/dev/platforms/desktop/DevToys.Windows/Core/SettingsStorage.cs:84 | OpenWriteFile(SettingsFileName |

### User preference and theme configuration

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Developer, Settings screen, Settings provider, Windows platform services, macOS platform services, Linux platform services, User settings store, Crowdin |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Changes a preference or clicks Help translating in Settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings store | Preference saved in OS-native settings store |
| external message | Crowdin | Crowdin localization project opened in browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Settings screen | language, theme, Smart Detection, or editor preference change | attiva | src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs:314 | private void OnLanguageSelected |
| 2 | Settings screen | Settings provider | typed PredefinedSettings update | chiama | src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs:318 | _settingsProvider.SetSetting(PredefinedSettings.Language |
| 3 | Settings provider | Windows platform services | setting key/value for Windows INI backend | chiama | src/app/dev/DevToys.Core/Settings/SettingsProvider.cs:88 | _settingsStorage.WriteSetting( |
| 4 | Windows platform services | User settings store | settings.ini write on Windows | scrive | src/app/dev/platforms/desktop/DevToys.Windows/Core/SettingsStorage.cs:84 | OpenWriteFile(SettingsFileName |
| 5 | Settings provider | macOS platform services | setting key/value for macOS defaults backend | chiama | src/app/dev/platforms/desktop/DevToys.MacOS/Core/SettingsStorage.cs:39 | public void WriteSetting |
| 6 | macOS platform services | User settings store | NSUserDefaults string write on macOS | scrive | src/app/dev/platforms/desktop/DevToys.MacOS/Core/SettingsStorage.cs:55 | userDefaults.SetString(valueString, settingName); |
| 7 | Settings provider | Linux platform services | setting key/value for Linux INI backend | chiama | src/app/dev/platforms/desktop/DevToys.Linux/Core/SettingsStorage.cs:42 | public void WriteSetting |
| 8 | Linux platform services | User settings store | settings.ini write on Linux | scrive | src/app/dev/platforms/desktop/DevToys.Linux/Core/SettingsStorage.cs:83 | OpenWriteFile(SettingsFileName |
| 9 | Settings screen | Crowdin | Help translate DevToys browser link | chiama | src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs:311 | https://crowdin.com/project/devtoys |

### Window bounds persistence and restore

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, dati |
| nodes | User settings store, Windows platform services, Settings provider, Windows WPF window and WebView2 host |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | User settings store | Window position and size read at startup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings store | Final window position and maximized state written on close |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User settings store | Windows platform services | saved MainWindowBounds and MainWindowMaximized entries | legge | src/app/dev/platforms/desktop/DevToys.Windows/Core/SettingsStorage.cs:55 | OpenReadFile(SettingsFileName) |
| 2 | Windows platform services | Settings provider | serialized rectangle and boolean strings | trasferisce | src/app/dev/DevToys.Core/Settings/SettingsProvider.cs:25 | _settingsStorage.TryReadSetting( |
| 3 | Settings provider | Windows WPF window and WebView2 host | deserialized window rectangle and maximized state | trasferisce | src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml.cs:214 | PredefinedSettings.MainWindowBounds |
| 4 | Windows WPF window and WebView2 host | Settings provider | current window bounds on window close | chiama | src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml.cs:253 | _settingsProvider.SetSetting( |
| 5 | Settings provider | Windows platform services | serialized rectangle bounds | chiama | src/app/dev/DevToys.Core/Settings/SettingsProvider.cs:88 | _settingsStorage.WriteSetting( |
| 6 | Windows platform services | User settings store | updated window geometry in settings.ini | scrive | src/app/dev/platforms/desktop/DevToys.Windows/Core/SettingsStorage.cs:84 | OpenWriteFile(SettingsFileName |

### Local extension installation from NuGet package

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, Extensions Manager screen, Windows platform services, User filesystem, Extension installation manager, Installed plugins directory, NuGet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Clicks Install an extension or Find more extensions in Extensions Manager |
| cambio di un dato | User filesystem | Downloaded .nupkg extension archive on disk |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Installed plugins directory | Extension unpacked into Plugins/<PackageId> ready for next launch |
| external message | NuGet | NuGet extension search opened in system browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Extensions Manager screen | Install extension or Find more extensions button click | attiva | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:151 | OnInstallExtensionButtonClickAsync() |
| 2 | Extensions Manager screen | NuGet | browser search for devtoys-app tagged NuGet packages | chiama | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:143 | https://www.nuget.org/packages?q=Tags |
| 3 | Extensions Manager screen | Windows platform services | native .nupkg file picker request | chiama | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:155 | _fileStorage.PickOpenFilesAsync("nupkg") |
| 4 | User filesystem | Windows platform services | selected .nupkg archive stream | legge | src/app/dev/platforms/desktop/DevToys.Windows/Core/FileStorage.cs:120 | PickOpenFilesAsync(params string[] fileTypes) |
| 5 | Windows platform services | Extensions Manager screen | SandboxedFileReader handles for chosen .nupkg files | trasferisce | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:155 | SandboxedFileReader[] nugetPackages |
| 6 | Extensions Manager screen | Extension installation manager | SandboxedFileReader .nupkg package | chiama | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:159 | ExtensionInstallationManager.InstallExtensionAsync( |
| 7 | Extension installation manager | Installed plugins directory | validated, OS-filtered plugin assemblies and .nuspec | scrive | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:126 | reader.ExtractFile(packagedFile |

### Scheduled extension uninstallation on next launch

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, operativo |
| nodes | Developer, Extensions Manager screen, Extension installation manager, Scheduled extension removal queue, Installed plugins directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | Clicks Uninstall on an installed extension in Extensions Manager |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Installed plugins directory | Plugin directory removed on next single-instance startup and uninstall.txt deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Extensions Manager screen | delete extension button click | attiva | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:180 | OnUninstallExtensionButtonClick |
| 2 | Extensions Manager screen | Extension installation manager | extension installation folder path | chiama | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:182 | ScheduleExtensionToBeUninstalled(extensionInstallationPath); |
| 3 | Extension installation manager | Scheduled extension removal queue | appended plugin folder path in uninstall.txt | scrive | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:84 | File.AppendAllLines(scheduledForUninstallFilePath |
| 4 | Scheduled extension removal queue | Extension installation manager | queued plugin folder paths read on next single-instance start | legge | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:35 | File.ReadAllLines(scheduledForUninstallFilePath) |
| 5 | Extension installation manager | Installed plugins directory | recursive directory deletion of uninstalled plugin | scrive | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:48 | Directory.Delete(extensionInstallationPath, true); |

### Application and extension update checking

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Main workspace shell, Main window coordinator, Update check and HTTP client, GitHub, Installed plugins directory, Extension installation manager, NuGet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main workspace shell | Main Blazor page initializes with CheckForUpdate enabled |
| cambio di un dato | Installed plugins directory | Installed .nuspec manifests enumerated for version comparison |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | GitHub | Latest DevToys release metadata fetched to toggle UpdateAvailable banner |
| external message | NuGet | Latest NuGet extension versions fetched to toggle extension update badge |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main workspace shell | Main window coordinator | startup update-check invocation when CheckForUpdate is enabled | chiama | src/app/dev/DevToys.Business/ViewModels/MainWindowViewModel.cs:184 | CheckForUpdateAsync().ForgetSafely(); |
| 2 | Main window coordinator | Update check and HTTP client | app update query with current assembly version | chiama | src/app/dev/DevToys.Business/ViewModels/MainWindowViewModel.cs:381 | AppHelper.CheckForUpdateAsync(_webClientService, _versionService, token); |
| 3 | Update check and HTTP client | GitHub | HTTPS GET /repos/DevToys-app/DevToys/releases | chiama | src/app/dev/DevToys.Core/AppHelper.cs:90 | https://api.github.com/repos/DevToys-app/DevToys/releases |
| 4 | Main window coordinator | Main workspace shell | CheckForExtensionUpdateRequested event | attiva | src/app/dev/DevToys.Business/ViewModels/MainWindowViewModel.cs:379 | CheckForExtensionUpdateRequested?.Invoke(this, EventArgs.Empty); |
| 5 | Main workspace shell | Extension installation manager | extension update check request | chiama | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:121 | ExtensionInstallationManager.CheckForAnyUpdateAsync(WebClientService); |
| 6 | Installed plugins directory | Extension installation manager | installed extension .nuspec IDs and versions | legge | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:145 | Directory.EnumerateFiles(ExtensionInstallationFolders[i], "*.nuspec" |
| 7 | Extension installation manager | Update check and HTTP client | NuGet flat-container index URL per installed package | chiama | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:168 | webClientService.SafeGetStringAsync(new Uri(url) |
| 8 | Update check and HTTP client | NuGet | HTTPS GET /v3-flatcontainer/{id}/index.json | chiama | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:162 | https://api.nuget.org/v3-flatcontainer/{0}/index.json |

### Diagnostic file logging and log inspection

| field | value |
| --- | --- |
| area | amministrazione |
| types | tecnico, funzionale |
| nodes | Windows WPF window and WebView2 host, Diagnostic file logger, Application log files, Developer, Settings screen, OS shell launcher and file helper |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Windows WPF window and WebView2 host | Host registers FileLoggerProvider during service initialization |
| controllo dell'interfaccia | Developer | Clicks Open logs in Settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application log files | Session log written under Logs/ and directory opened in OS file explorer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows WPF window and WebView2 host | Diagnostic file logger | structured ILogger entries from startup and runtime | chiama | src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml.cs:172 | builder.AddFile(new FileStorage()); |
| 2 | Diagnostic file logger | Application log files | queued timestamped log lines and 48-hour log pruning | scrive | src/app/dev/DevToys.Core/Logging/FileLoggerProvider.cs:101 | textWriter.WriteLine(message); |
| 3 | Developer | Settings screen | Open logs button click | attiva | src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs:455 | private void OnOpenLogsButtonClick() |
| 4 | Settings screen | OS shell launcher and file helper | local Logs folder path | chiama | src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs:458 | OSHelper.OpenFileInShell(logsFolder); |
| 5 | OS shell launcher and file helper | Application log files | OS file manager launch on Logs directory | usa | src/app/dev/DevToys.Core/OSHelper.cs:53 | Process.Start(new ProcessStartInfo |

### Workspace bootstrap, Monaco restore, and frontend asset build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Bootstrap and Monaco restore scripts, npm, Frontend Gulp and TypeScript pipeline, Blazor WebView UI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | Runs init.ps1/init.sh and builds DevToys.Blazor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | npm | Monaco tarball and npm packages fetched from registry.npmjs.org |
| state change | Blazor WebView UI | Monaco files and generated devtoys.g.js / devtoys.g.css written into wwwroot |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Bootstrap and Monaco restore scripts | init.ps1 or init.sh execution | attiva | init.ps1:24 | restore -p:RestoreNpm=true |
| 2 | Bootstrap and Monaco restore scripts | npm | HTTPS download of pinned monaco-editor 0.39.0 tarball | chiama | tools/Restore-MonacoEditor.ps1:39 | Invoke-WebRequest -Uri $monaco_tgz_url |
| 3 | Bootstrap and Monaco restore scripts | Blazor WebView UI | extracted Monaco Editor assets in wwwroot/lib/monaco-editor/min | scrive | tools/Restore-MonacoEditor.ps1:47 | Copy-Item -Path |
| 4 | Bootstrap and Monaco restore scripts | Frontend Gulp and TypeScript pipeline | MSBuild NodeJsRestoreTarget invoking npm install | chiama | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:124 | Command="npm install" |
| 5 | Frontend Gulp and TypeScript pipeline | npm | npm devDependencies installation | chiama | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:124 | Command="npm install" |
| 6 | Frontend Gulp and TypeScript pipeline | Blazor WebView UI | compiled TypeScript, Rollup bundle devtoys.g.js, and Sass bundle devtoys.g.css | scrive | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:139 | gulp devtoysJavaScript |

### Cross-platform CI build, Roslyn codegen, testing, and SDK publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Maintainer, CI workflows and Chocolatey packaging, NUKE build orchestrator, Resx culture source generator, Localization resources, Unit test suite, Extension SDK |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Pull request targeting main triggers ci.yml across 3 OS runners |
| comando | Maintainer | Runs NUKE PublishApp or GenerateSdkNuGet target |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Localization resources | Culture helper source generated during compilation |
| shown value | Unit test suite | xUnit test suite passes across Windows, Linux, and macOS |
| state change | Extension SDK | DevToys.Api NuGet SDK package emitted under publish/Sdk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI workflows and Chocolatey packaging | pull request CI trigger on Windows, Ubuntu, and macOS | attiva | .github/workflows/ci.yml:23 | ./build.cmd RunTests |
| 2 | CI workflows and Chocolatey packaging | NUKE build orchestrator | RunTests target execution via build wrapper | chiama | build.ps1:27 | run --project $BuildProjectFile |
| 3 | Maintainer | NUKE build orchestrator | PublishApp and GenerateSdkNuGet target invocation | attiva | src/build/Build.cs:146 | Target PublishApp |
| 4 | NUKE build orchestrator | Resx culture source generator | CompileGenerators dotnet build of ResxHelperGenerator | chiama | src/build/Build.cs:76 | DotNetBuild( |
| 5 | Resx culture source generator | Localization resources | generated available culture list compiled into DevToys.Localization | scrive | src/generators/ResxHelperGenerator/CultureHelperGenerator.cs:38 | GenerateAvailableCultureListSourceFile( |
| 6 | NUKE build orchestrator | Unit test suite | dotnet test execution across DevToys.UnitTests | chiama | src/build/Build.cs:121 | DotNetTest( |
| 7 | NUKE build orchestrator | Extension SDK | dotnet pack of DevToys.Api NuGet SDK package | chiama | src/build/Build.cs:136 | DotNetPack( |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| dotnet-project | src/app/dev/DevToys.Api | src/app/dev/DevToys.Api/DevToys.Api.csproj |
| dotnet-project | src/app/dev/DevToys.Core | src/app/dev/DevToys.Core/DevToys.Core.csproj |
| dotnet-project | src/app/dev/DevToys.Localization | src/app/dev/DevToys.Localization/DevToys.Localization.csproj |
| dotnet-project | src/app/dev/DevToys.Business | src/app/dev/DevToys.Business/DevToys.Business.csproj |
| dotnet-project | src/app/dev/DevToys.Blazor | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj |
| npm-package | src/app/dev/DevToys.Blazor | src/app/dev/DevToys.Blazor/package.json |
| dotnet-project | src/app/dev/platforms/desktop/DevToys.Windows | src/app/dev/platforms/desktop/DevToys.Windows/DevToys.Windows.csproj |
| dotnet-project | src/app/dev/platforms/desktop/DevToys.MacOS | src/app/dev/platforms/desktop/DevToys.MacOS/DevToys.MacOS.csproj |
| dotnet-project | src/app/dev/platforms/desktop/DevToys.Linux | src/app/dev/platforms/desktop/DevToys.Linux/DevToys.Linux.csproj |
| dotnet-project | src/app/dev/platforms/desktop/DevToys.CLI | src/app/dev/platforms/desktop/DevToys.CLI/DevToys.CLI.csproj |
| dotnet-project | src/app/tests/DevToys.UnitTests | src/app/tests/DevToys.UnitTests/DevToys.UnitTests.csproj |
| dotnet-project | src/generators/ResxHelperGenerator | src/generators/ResxHelperGenerator/ResxHelperGenerator.csproj |
| dotnet-project | src/build | src/build/_build.csproj |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DevToys.Api | src/app/dev/DevToys.Api | dotnet | src/app/dev/DevToys.Api/DevToys.Api.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "8.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net8.0", "declared_in": "src/Directory.Build.props"}]` | dotnet, csharp, mef, communitytoolkit, oneof, imagesharp, nuget |  |  |
| DevToys.Core | src/app/dev/DevToys.Core | dotnet | src/app/dev/DevToys.Core/DevToys.Core.csproj |  | csharp | `[{"tool": "dotnet", "version": "8.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net8.0", "declared_in": "src/Directory.Build.props"}]` | dotnet, csharp, mef, communitytoolkit-mvvm, fuzzysharp, microsoft-extensions-logging, system-text-json |  |  |
| DevToys.Localization | src/app/dev/DevToys.Localization | dotnet | src/app/dev/DevToys.Localization/DevToys.Localization.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "8.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net8.0", "declared_in": "src/Directory.Build.props"}]` | dotnet, csharp, resx, roslyn-source-generator, mef |  |  |
| DevToys.Business | src/app/dev/DevToys.Business | dotnet | src/app/dev/DevToys.Business/DevToys.Business.csproj |  | csharp | `[{"tool": "dotnet", "version": "8.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net8.0", "declared_in": "src/Directory.Build.props"}]` | dotnet, csharp, communitytoolkit-mvvm, fuzzysharp, system-text-json, mef |  |  |
| DevToys.Blazor | src/app/dev/DevToys.Blazor | dotnet | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj |  | csharp, razor, typescript, javascript, scss, css, xml | `[{"tool": "dotnet", "version": "8.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net8.0", "declared_in": "src/Directory.Build.props"}]` | dotnet, csharp, blazor, razor, markdig, nuget-packaging, monaco-editor, typescript, sass, gulp |  |  |
| devtoys | src/app/dev/DevToys.Blazor | npm | src/app/dev/DevToys.Blazor/package.json |  | javascript, typescript, scss, css | `[{"tool": "node", "version": "14.0+", "declared_in": "CONTRIBUTING.md"}]` | nodejs, npm, gulp, rollup, sass, typescript, eslint, stylelint, monaco-editor, popper, split-grid |  |  |
| DevToys.Windows | src/app/dev/platforms/desktop/DevToys.Windows | dotnet | src/app/dev/platforms/desktop/DevToys.Windows/DevToys.Windows.csproj |  | csharp, xaml, html, xml | `[{"tool": "dotnet", "version": "8.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net8.0-windows", "declared_in": "src/Directory.Build.props"}]` | dotnet, csharp, wpf, winforms, blazor-hybrid, webview2, cswin32, mef | `{"command": "dotnet run --project src/app/dev/platforms/desktop/DevToys.Windows", "declared_in": ".vscode/tasks.json:119"}` |  |
| DevToys.MacOS | src/app/dev/platforms/desktop/DevToys.MacOS | dotnet | src/app/dev/platforms/desktop/DevToys.MacOS/DevToys.MacOS.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "8.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net8.0-macos", "declared_in": "src/Directory.Build.props"}, {"tool": "xcode", "version": "26.1.1", "declared_in": ".github/workflows/ci.yml"}]` | dotnet, csharp, dotnet-macos, appkit, wkwebview, blazor-hybrid, mef | `{"command": "dotnet run --project src/app/dev/platforms/desktop/DevToys.MacOS", "declared_in": ".vscode/tasks.json:104"}` |  |
| DevToys.Linux | src/app/dev/platforms/desktop/DevToys.Linux | dotnet | src/app/dev/platforms/desktop/DevToys.Linux/DevToys.Linux.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "8.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net8.0", "declared_in": "src/Directory.Build.props"}]` | dotnet, csharp, gtk4, gircore, webkitgtk, blazor-hybrid, mef | `{"command": "dotnet run --project src/app/dev/platforms/desktop/DevToys.Linux", "declared_in": ".vscode/tasks.json:89"}` |  |
| DevToys.CLI | src/app/dev/platforms/desktop/DevToys.CLI | dotnet | src/app/dev/platforms/desktop/DevToys.CLI/DevToys.CLI.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "8.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net8.0", "declared_in": "src/Directory.Build.props"}]` | dotnet, csharp, system-commandline, mef |  |  |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests | dotnet | src/app/tests/DevToys.UnitTests/DevToys.UnitTests.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "8.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net8.0", "declared_in": "src/Directory.Build.props"}]` | dotnet, csharp, xunit, moq, fluentassertions, coverlet |  | `{"command": "./build.cmd RunTests", "declared_in": ".github/workflows/ci.yml:23", "runner": "xunit", "source": "ci"}` |
| ResxHelperGenerator | src/generators/ResxHelperGenerator | dotnet | src/generators/ResxHelperGenerator/ResxHelperGenerator.csproj |  | csharp | `[{"tool": "dotnet", "version": "8.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "netstandard2.0", "declared_in": "src/generators/ResxHelperGenerator/ResxHelperGenerator.csproj"}]` | dotnet, csharp, roslyn-source-generator |  |  |
| _build | src/build | dotnet | src/build/_build.csproj |  | csharp | `[{"tool": "dotnet", "version": "8.0.100", "declared_in": "global.json"}, {"tool": "dotnet", "version": "net8.0", "declared_in": "src/Directory.Build.props"}]` | dotnet, csharp, nuke-build, serilog |  |  |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| project-reference | DevToys.Core | DevToys.Api | src/app/dev/DevToys.Core/DevToys.Core.csproj:6 |
| project-reference | DevToys.Core | DevToys.Localization | src/app/dev/DevToys.Core/DevToys.Core.csproj:7 |
| project-reference | DevToys.Localization | DevToys.Api | src/app/dev/DevToys.Localization/DevToys.Localization.csproj:90 |
| analyzer-assembly | DevToys.Localization | ResxHelperGenerator | src/app/dev/DevToys.Localization/DevToys.Localization.csproj:87 |
| project-reference | DevToys.Business | DevToys.Api | src/app/dev/DevToys.Business/DevToys.Business.csproj:6 |
| project-reference | DevToys.Business | DevToys.Core | src/app/dev/DevToys.Business/DevToys.Business.csproj:7 |
| project-reference | DevToys.Business | DevToys.Localization | src/app/dev/DevToys.Business/DevToys.Business.csproj:8 |
| project-reference | DevToys.Blazor | DevToys.Api | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:27 |
| project-reference | DevToys.Blazor | DevToys.Business | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:28 |
| project-reference | DevToys.Blazor | DevToys.Core | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:29 |
| project-reference | DevToys.Blazor | DevToys.Localization | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:30 |
| msbuild-exec | DevToys.Blazor | devtoys | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:124 |
| project-reference | DevToys.Windows | DevToys.Blazor | src/app/dev/platforms/desktop/DevToys.Windows/DevToys.Windows.csproj:36 |
| project-reference | DevToys.Windows | DevToys.Localization | src/app/dev/platforms/desktop/DevToys.Windows/DevToys.Windows.csproj:37 |
| project-reference | DevToys.MacOS | DevToys.Blazor | src/app/dev/platforms/desktop/DevToys.MacOS/DevToys.MacOS.csproj:70 |
| project-reference | DevToys.MacOS | DevToys.Localization | src/app/dev/platforms/desktop/DevToys.MacOS/DevToys.MacOS.csproj:71 |
| linked-content | DevToys.MacOS | DevToys.Windows | src/app/dev/platforms/desktop/DevToys.MacOS/DevToys.MacOS.csproj:75 |
| project-reference | DevToys.Linux | DevToys.Blazor | src/app/dev/platforms/desktop/DevToys.Linux/DevToys.Linux.csproj:24 |
| project-reference | DevToys.Linux | DevToys.Localization | src/app/dev/platforms/desktop/DevToys.Linux/DevToys.Linux.csproj:25 |
| linked-content | DevToys.Linux | DevToys.Windows | src/app/dev/platforms/desktop/DevToys.Linux/DevToys.Linux.csproj:29 |
| project-reference | DevToys.CLI | DevToys.Api | src/app/dev/platforms/desktop/DevToys.CLI/DevToys.CLI.csproj:22 |
| project-reference | DevToys.CLI | DevToys.Core | src/app/dev/platforms/desktop/DevToys.CLI/DevToys.CLI.csproj:23 |
| project-reference | DevToys.UnitTests | DevToys.Api | src/app/tests/DevToys.UnitTests/DevToys.UnitTests.csproj:25 |
| project-reference | DevToys.UnitTests | DevToys.Blazor | src/app/tests/DevToys.UnitTests/DevToys.UnitTests.csproj:26 |
| project-reference | DevToys.UnitTests | DevToys.Business | src/app/tests/DevToys.UnitTests/DevToys.UnitTests.csproj:27 |
| project-reference | DevToys.UnitTests | DevToys.Core | src/app/tests/DevToys.UnitTests/DevToys.UnitTests.csproj:28 |
| project-reference | DevToys.UnitTests | DevToys.CLI | src/app/tests/DevToys.UnitTests/DevToys.UnitTests.csproj:29 |

## 8. External services and projects

| type | declared_in | registry | used_by |
| --- | --- | --- | --- |
| servizio o API | src/app/dev/DevToys.Core/AppHelper.cs:90, src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:238 | github | src/app/dev/DevToys.Core/AppHelper.cs::AppHelper.CheckForUpdateAsync, src/app/dev/DevToys.Blazor/Pages/Index.razor.cs::Index.OnUpdateAvailableButtonClick |
| altro | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:162, src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:143 | nuget | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs::ExtensionInstallationManager.CheckForUpdateAsync, src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs::ExtensionsManagerGuiTool.OnFindMoreExtensionsOnlineButtonClick |
| altro | tools/Restore-MonacoEditor.ps1:24, tools/Restore-MonacoEditor.sh:22, src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:124 | npm | tools/Restore-MonacoEditor.ps1, tools/Restore-MonacoEditor.sh, src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj |
| servizio o API | crowdin.yml:1, src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs:311 | crowdin | crowdin.yml, src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs::SettingsGuiTool.OnHelpTranslatingButtonClick |
| servizio o API | .github/workflows/ci.yml:11, .github/workflows/issue_labeler.yml:11 | github.actions | .github/workflows/ci.yml, .github/workflows/issue_labeler.yml |

## 9. Entry points

### main

| module | at | handler |
| --- | --- | --- |
| DevToys.Windows | src/app/dev/platforms/desktop/DevToys.Windows/App.xaml:1 | src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml.cs::MainWindow |
| DevToys.MacOS | src/app/dev/platforms/desktop/DevToys.MacOS/Program.cs:5 | src/app/dev/platforms/desktop/DevToys.MacOS/AppDelegate.cs::AppDelegate |
| DevToys.Linux | src/app/dev/platforms/desktop/DevToys.Linux/Program.cs:7 | src/app/dev/platforms/desktop/DevToys.Linux/LinuxProgram.cs::LinuxProgram |
| DevToys.CLI | src/app/dev/platforms/desktop/DevToys.CLI/Program.cs:46 | src/app/dev/platforms/desktop/DevToys.CLI/Program.cs::Program.Main |
| _build | src/build/Build.cs:27 | src/build/Build.cs::Build.Main |

### route

| module | method | path | literal | handler | at |
| --- | --- | --- | --- | --- | --- |
| DevToys.Blazor | GET | / | @page "/" | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs::Index | src/app/dev/DevToys.Blazor/Pages/Index.razor:1 |

### page

| module | template | route | at |
| --- | --- | --- | --- |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Pages/Index.razor | / | src/app/dev/DevToys.Blazor/Pages/Index.razor:1 |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Pages/MainLayout.razor |  | src/app/dev/DevToys.Blazor/Pages/MainLayout.razor:1 |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Pages/SubPages/ToolGroup.razor |  | src/app/dev/DevToys.Blazor/Pages/SubPages/ToolGroup.razor:1 |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Pages/SubPages/ToolPage.razor |  | src/app/dev/DevToys.Blazor/Pages/SubPages/ToolPage.razor:1 |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Pages/Dialogs/FirstStartDialog.razor |  | src/app/dev/DevToys.Blazor/Pages/Dialogs/FirstStartDialog.razor:1 |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Pages/Dialogs/WhatsNewDialog.razor |  | src/app/dev/DevToys.Blazor/Pages/Dialogs/WhatsNewDialog.razor:1 |

### js_interop

| module | handler | at |
| --- | --- | --- |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Components/Menu/NavBar/NavBar.razor.cs::NavBar.OnComponentResize | src/app/dev/DevToys.Blazor/Components/Menu/NavBar/NavBar.razor.cs:189 |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Components/Menu/NavBar/NavBar.razor.cs::NavBar.OnFindRequested | src/app/dev/DevToys.Blazor/Components/Menu/NavBar/NavBar.razor.cs:199 |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Components/Text/MonacoEditor/RicherMonacoEditorBase.cs::RicherMonacoEditorBase.EventCallbackAsync | src/app/dev/DevToys.Blazor/Components/Text/MonacoEditor/RicherMonacoEditorBase.cs:326 |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Components/Text/MonacoEditor/RicherMonacoEditorBase.cs::RicherMonacoEditorBase.ExecuteEditsCallback | src/app/dev/DevToys.Blazor/Components/Text/MonacoEditor/RicherMonacoEditorBase.cs:627 |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Components/Text/MonacoEditor/RicherMonacoEditorDiffBase.cs::RicherMonacoEditorDiffBase.EventCallbackAsync | src/app/dev/DevToys.Blazor/Components/Text/MonacoEditor/RicherMonacoEditorDiffBase.cs:312 |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Components/UIElements/UITextInputWrapper.razor.cs::UITextInputWrapper.OnComponentResize | src/app/dev/DevToys.Blazor/Components/UIElements/UITextInputWrapper.razor.cs:120 |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Core/Services/DocumentEventService.cs::DocumentEventService.EventCallback | src/app/dev/DevToys.Blazor/Core/Services/DocumentEventService.cs:40 |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Core/Services/MonacoLanguageService.cs::MonacoLanguageService.GetAutoCompletionItemsAsync | src/app/dev/DevToys.Blazor/Core/Services/MonacoLanguageService.cs:47 |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/Core/Services/MonacoLanguageService.cs::MonacoLanguageService.GetSemanticTokensAsync | src/app/dev/DevToys.Blazor/Core/Services/MonacoLanguageService.cs:125 |

### mef_tool

| module | handler | at |
| --- | --- | --- |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs::ExtensionsManagerGuiTool | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:12 |
| DevToys.Blazor | src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs::SettingsGuiTool | src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs:9 |

### source_generator

| module | handler | at |
| --- | --- | --- |
| ResxHelperGenerator | src/generators/ResxHelperGenerator/CultureHelperGenerator.cs::CultureHelperGenerator | src/generators/ResxHelperGenerator/CultureHelperGenerator.cs:14 |

### test

| module | at |
| --- | --- |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Api/Core/ObservableHashSetTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Api/Core/Threading/AsyncLazyTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Api/Core/Threading/DisposableSemaphoreTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Blazor/BuiltInDataTypeDetectors/Base64TextDataTypeDetectorTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Blazor/BuiltInDataTypeDetectors/GZipDataTypeDetectorTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Blazor/BuiltInDataTypeDetectors/JsonArrayDataTypeDetectorTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Blazor/BuiltInDataTypeDetectors/JsonDataTypeDetectorTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Blazor/BuiltInDataTypeDetectors/XmlDataTypeDetectorTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Blazor/BuiltInTools/ExtensionInstallationManagerTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Blazor/Components/NavBar/NavBarStateTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Blazor/Core/Extensions/IJSRuntimeExtensionsTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Blazor/Core/Helpers/CssBuilderTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Blazor/Core/Helpers/StyleBuilderTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Core/AppHelperTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Core/ExtensionOrdererTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Core/OneOfParserTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Core/Tools/GuiToolProviderTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Core/Tools/SmartDetectionServiceTests.cs:1 |
| DevToys.UnitTests | src/app/tests/DevToys.UnitTests/Tool/GUI/Components/UIElementWithChildrenTests.cs:1 |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| DevToys.Blazor | GET | / | src/app/dev/platforms/desktop/DevToys.Windows/MainWindow.xaml:31 | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs::Index |
| DevToys.Blazor | GET | / | src/app/dev/platforms/desktop/DevToys.MacOS/Views/MainWindow.cs:173 | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs::Index |
| DevToys.Blazor | GET | / | src/app/dev/platforms/desktop/DevToys.Linux/MainWindow.cs:66 | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs::Index |
| DevToys.Blazor | INVOKE | js://NavBar/OnComponentResize | src/app/dev/DevToys.Blazor/Components/Menu/NavBar/NavBar.razor.ts:11 | src/app/dev/DevToys.Blazor/Components/Menu/NavBar/NavBar.razor.cs::NavBar.OnComponentResize |
| DevToys.Blazor | INVOKE | js://NavBar/OnFindRequested | src/app/dev/DevToys.Blazor/Components/Menu/NavBar/NavBar.razor.ts:31 | src/app/dev/DevToys.Blazor/Components/Menu/NavBar/NavBar.razor.cs::NavBar.OnFindRequested |
| DevToys.Blazor | INVOKE | js://RicherMonacoEditorBase/EventCallbackAsync | src/app/dev/DevToys.Blazor/Assets/javascript/monacoEditor.ts:543 | src/app/dev/DevToys.Blazor/Components/Text/MonacoEditor/RicherMonacoEditorBase.cs::RicherMonacoEditorBase.EventCallbackAsync |
| DevToys.Blazor | INVOKE | js://RicherMonacoEditorDiffBase/EventCallbackAsync | src/app/dev/DevToys.Blazor/Assets/javascript/monacoEditor.ts:543 | src/app/dev/DevToys.Blazor/Components/Text/MonacoEditor/RicherMonacoEditorDiffBase.cs::RicherMonacoEditorDiffBase.EventCallbackAsync |
| DevToys.Blazor | INVOKE | js://UITextInputWrapper/OnComponentResize | src/app/dev/DevToys.Blazor/Components/UIElements/UITextInputWrapper.razor.ts:6 | src/app/dev/DevToys.Blazor/Components/UIElements/UITextInputWrapper.razor.cs::UITextInputWrapper.OnComponentResize |
| DevToys.Blazor | INVOKE | js://MonacoLanguageService/GetAutoCompletionItemsAsync | src/app/dev/DevToys.Blazor/Assets/javascript/monacoEditorLanguage.ts:48 | src/app/dev/DevToys.Blazor/Core/Services/MonacoLanguageService.cs::MonacoLanguageService.GetAutoCompletionItemsAsync |
| DevToys.Blazor | INVOKE | js://MonacoLanguageService/GetSemanticTokensAsync | src/app/dev/DevToys.Blazor/Assets/javascript/monacoEditorLanguage.ts:73 | src/app/dev/DevToys.Blazor/Core/Services/MonacoLanguageService.cs::MonacoLanguageService.GetSemanticTokensAsync |
| DevToys.Blazor | INVOKE | js://DocumentEventService/EventCallback | src/app/dev/DevToys.Blazor/Assets/javascript/dom.ts:171 | src/app/dev/DevToys.Blazor/Core/Services/DocumentEventService.cs::DocumentEventService.EventCallback |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| github | HTTPS GET https://api.github.com/repos/DevToys-app/DevToys/releases to check for newer DevToys versions | src/app/dev/DevToys.Core/AppHelper.cs:89 |
| github | Opens https://github.com/DevToys-app/DevToys/releases in OS browser | src/app/dev/DevToys.Blazor/Pages/Index.razor.cs:238 |
| nuget | HTTPS GET https://api.nuget.org/v3-flatcontainer/{id}/index.json to check installed extensions for updates | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:168 |
| nuget | Opens NuGet gallery search for devtoys-app extensions in OS browser | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs:143 |
| crowdin | Opens Crowdin localization project page in OS browser | src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs:311 |
| npm | Downloads pinned monaco-editor tarball from https://registry.npmjs.org/monaco-editor/ | tools/Restore-MonacoEditor.ps1:39 |
| npm | Downloads pinned monaco-editor tarball from https://registry.npmjs.org/monaco-editor/ | tools/Restore-MonacoEditor.sh:36 |
| npm | Runs npm install during MSBuild NodeJsRestoreTarget | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:124 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| local_storage/settings.ini | INI key-value file in AppCacheDirectory | src/app/dev/platforms/desktop/DevToys.Windows/Core/SettingsStorage.cs:11, src/app/dev/platforms/desktop/DevToys.Linux/Core/SettingsStorage.cs:10, src/app/dev/platforms/desktop/DevToys.CLI/Core/Settings/SettingsStorage.cs:10 | entità | src/app/dev/platforms/desktop/DevToys.Windows/Core/SettingsStorage.cs::SettingsStorage.SaveAllSettingsAsync, src/app/dev/platforms/desktop/DevToys.Linux/Core/SettingsStorage.cs::SettingsStorage.SaveAllSettingsAsync, src/app/dev/platforms/desktop/DevToys.CLI/Core/Settings/SettingsStorage.cs::SettingsStorage.SaveAllSettingsAsync | src/app/dev/platforms/desktop/DevToys.Windows/Core/SettingsStorage.cs::SettingsStorage.LoadAllSettings, src/app/dev/platforms/desktop/DevToys.Linux/Core/SettingsStorage.cs::SettingsStorage.LoadAllSettings, src/app/dev/platforms/desktop/DevToys.CLI/Core/Settings/SettingsStorage.cs::SettingsStorage.LoadAllSettings |
| macos_defaults/NSUserDefaults | macOS NSUserDefaults preference store | src/app/dev/platforms/desktop/DevToys.MacOS/Core/SettingsStorage.cs:26 | entità | src/app/dev/platforms/desktop/DevToys.MacOS/Core/SettingsStorage.cs::SettingsStorage.WriteSetting, src/app/dev/platforms/desktop/DevToys.MacOS/Core/SettingsStorage.cs::SettingsStorage.ResetSetting | src/app/dev/platforms/desktop/DevToys.MacOS/Core/SettingsStorage.cs::SettingsStorage.TryReadSetting |
| local_storage/Plugins | extracted NuGet extension directories | src/app/dev/platforms/desktop/DevToys.Windows/Core/Constants.cs:10, src/app/dev/platforms/desktop/DevToys.Linux/Core/Constants.cs:9, src/app/dev/platforms/desktop/DevToys.MacOS/Core/Constants.cs:9 | entità | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs::ExtensionInstallationManager.InstallExtensionAsync, src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs::ExtensionInstallationManager.UninstallExtensionsScheduledForRemoval | src/app/dev/DevToys.Core/Mef/MefComposer.cs::MefComposer.GetPotentialPluginFolders, src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs::ExtensionInstallationManager.CheckForAnyUpdateAsync, src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionsManagerGuiTool.cs::ExtensionsManagerGuiTool.LoadExtensionListAsync |
| local_storage/Plugins/uninstall.txt | line-delimited extension removal queue file | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:26, src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs:78 | entità | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs::ExtensionInstallationManager.ScheduleExtensionToBeUninstalled, src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs::ExtensionInstallationManager.UninstallExtensionsScheduledForRemoval | src/app/dev/DevToys.Blazor/BuiltInTools/ExtensionsManager/ExtensionInstallationManager.cs::ExtensionInstallationManager.UninstallExtensionsScheduledForRemoval |
| local_storage/Logs | per-session diagnostic text log directory | src/app/dev/DevToys.Core/Logging/FileLoggerProvider.cs:9 | entità | src/app/dev/DevToys.Core/Logging/FileLoggerProvider.cs::FileLoggerProvider.WriteMessage, src/app/dev/DevToys.Core/Logging/FileLoggerProvider.cs::FileLoggerProvider.ClearOlderLogFiles | src/app/dev/DevToys.Blazor/BuiltInTools/Settings/SettingsGuiTool.cs::SettingsGuiTool.OnOpenLogsButtonClick |
| local_storage/Temp | temporary files directory cleared on startup and exit | src/app/dev/platforms/desktop/DevToys.Windows/Core/Constants.cs:12, src/app/dev/platforms/desktop/DevToys.Linux/Core/Constants.cs:11, src/app/dev/platforms/desktop/DevToys.MacOS/Core/Constants.cs:11, src/app/dev/platforms/desktop/DevToys.CLI/Core/Constants.cs:9 | entità | src/app/dev/DevToys.Core/FileHelper.cs::FileHelper.CreateTempFile, src/app/dev/DevToys.Core/FileHelper.cs::FileHelper.ClearTempFiles | src/app/dev/DevToys.Blazor/Components/UIElements/UIImageViewerPresenter.razor.cs::UIImageViewerPresenter |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| src/app/dev/DevToys.Core/Mef/MefComposer.cs:12, CONTRIBUTING.md:126 | EXTRAPLUGIN | src/app/dev/DevToys.Core/Mef/MefComposer.cs:33 |
| src/app/dev/platforms/desktop/DevToys.Linux/Core/Constants.cs:19 | XDG_DATA_HOME | src/app/dev/platforms/desktop/DevToys.Linux/Core/Constants.cs:19 |
| tools/Install-DotNet.ps1:43, tools/Install-DotNet.sh:60 | DOTNET_EXE | build.ps1:22, build.sh:13, init.ps1:24, init.sh:34 |
| tools/Install-DotNet.ps1:27, tools/Install-DotNet.sh:24 | DOTNET_SKIP_FIRST_TIME_EXPERIENCE | tools/Install-DotNet.ps1:27 |
| tools/Install-DotNet.ps1:28, tools/Install-DotNet.sh:23 | DOTNET_CLI_TELEMETRY_OPTOUT | tools/Install-DotNet.ps1:28 |
| tools/Install-DotNet.ps1:29, tools/Install-DotNet.sh:25 | DOTNET_MULTILEVEL_LOOKUP | tools/Install-DotNet.ps1:29 |
| src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:115, init.ps1:24, init.sh:34 | RestoreNpm | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:115 |
| chocolatey/DevToys/tools/chocolateyinstall.ps1:20 | ChocolateyPackageName | chocolatey/DevToys/tools/chocolateyinstall.ps1:20 |
| chocolatey/DevToys/tools/chocolateyinstall.ps1:35 | ChocolateyForce | chocolatey/DevToys/tools/chocolateyinstall.ps1:35 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | runner | scope | also_in | needs | note | in_daodan | before | evidence | surface | port | shell | targets | from_docs | configured_in | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests |  |  |  | . | ./build.cmd, RunTests | ci | dichiarato | .github/workflows/ci.yml:23 | ./build.cmd RunTests | Runs the NUKE Clean, Restore, CompileGenerators, Compile, and RunTests pipeline across Windows, Ubuntu, and macOS in GitHub Actions. | yes | xunit | unit | .github/workflows/ci.yml:38, .github/workflows/ci.yml:57 | `{"tools": [{"name": "dotnet", "at": "global.json:3"}, {"name": "xcode", "at": ".github/workflows/ci.yml:47"}]}` | On macOS, ci.yml selects Xcode 26.1.1 before invoking ./build.cmd RunTests (a cross-platform polyglot script that delegates to build.ps1 on Windows and build.sh on Unix). | not measured |  |  |  |  |  |  |  |  |  |
| tests | DevToys.UnitTests |  | src/build/Build.cs | . | dotnet, test, src/app/tests/DevToys.UnitTests/DevToys.UnitTests.csproj | project | dichiarato | src/build/Build.cs:121 | DotNetTest( | Executes the xUnit test suite inside NUKE's RunTests target after compiling generators and the OS solution. |  | xunit | unit |  | `{"tools": [{"name": "dotnet", "at": "global.json:3"}]}` |  | not measured | `[{"root": ".", "argv": ["dotnet", "build", "src/generators/ResxHelperGenerator/ResxHelperGenerator.csproj"], "declared_in": "src/build/Build.cs:76"}, {"root": ".", "argv": ["dotnet", "build", "src/DevToys-Windows.sln"], "declared_in": "src/build/Build.cs:108"}]` |  |  |  |  |  |  |  |  |
| tests | DevToys.UnitTests |  |  | src/app/tests/DevToys.UnitTests | dotnet, test | convention | dichiarato | src/app/tests/DevToys.UnitTests/DevToys.UnitTests.csproj:6 | <IsTestProject>true</IsTestProject> | Runs the DevToys.UnitTests xUnit test project directly using the standard .NET CLI convention. |  | xunit | unit |  | `{"tools": [{"name": "dotnet", "at": "global.json:3"}]}` |  | not measured |  | src/app/tests/DevToys.UnitTests/Core/AppHelperTests.cs:1 |  |  |  |  |  |  |  |
| starts | DevToys.Windows | Windows desktop shell |  | . | dotnet, run, --project, src/app/dev/platforms/desktop/DevToys.Windows | project | dichiarato | .vscode/tasks.json:119 | "label": "Run DevToys Windows" | Starts the Windows WPF and WebView2 DevToys desktop application. |  |  |  |  | `{"tools": [{"name": "dotnet", "at": "global.json:3"}]}` | Desktop GUI shell without a network listening port; loads optional external extensions if EXTRAPLUGIN is set. | not measured | `[{"root": ".", "argv": [".\\init.ps1"], "declared_in": "CONTRIBUTING.md:31"}]` |  | desktop |  |  |  |  |  |  |
| starts | DevToys.MacOS | macOS desktop shell |  | . | dotnet, run, --project, src/app/dev/platforms/desktop/DevToys.MacOS | project | dichiarato | .vscode/tasks.json:104 | "label": "Run DevToys MacOS" | Starts the macOS AppKit and WKWebView DevToys desktop application. |  |  |  |  | `{"tools": [{"name": "dotnet", "at": "global.json:3"}, {"name": "xcode", "at": ".github/workflows/ci.yml:47"}]}` | Desktop GUI shell without a network listening port; requires macOS 12+ and the dotnet macos workload. | not measured | `[{"root": ".", "argv": ["sh", "init.sh"], "declared_in": "CONTRIBUTING.md:65"}]` |  | desktop |  |  |  |  |  |  |
| starts | DevToys.Linux | Linux desktop shell |  | . | dotnet, run, --project, src/app/dev/platforms/desktop/DevToys.Linux | project | dichiarato | .vscode/tasks.json:89 | "label": "Run DevToys Linux" | Starts the Linux GTK4 and WebKitGTK DevToys desktop application. |  |  |  |  | `{"tools": [{"name": "dotnet", "at": "global.json:3"}]}` | Desktop GUI shell without a network listening port; requires GTK4 and WebKitGTK 6.0 system libraries. | not measured | `[{"root": ".", "argv": ["bash", "init.sh"], "declared_in": "CONTRIBUTING.md:107"}]` |  | desktop |  |  |  |  |  |  |
| starts | _build |  | build.ps1 | . | $env:DOTNET_EXE, run, --project, $BuildProjectFile, --no-build, --, $BuildArguments | project | dichiarato | build.ps1:27 | run --project $BuildProjectFile --no-build -- $BuildArguments | Runs the compiled NUKE _build orchestrator on Windows PowerShell with forwarded target arguments. |  |  |  |  | `{"env": [{"name": "DOTNET_EXE", "at": "build.ps1:27"}]}` |  | not measured | `[{"root": ".", "argv": ["&", "$PSScriptRoot\\tools\\Install-DotNet.ps1", "-RootFolder", "$PSScriptRoot"], "declared_in": "build.ps1:16"}, {"root": ".", "argv": ["$env:DOTNET_EXE", "build", "$BuildProjectFile", "/nodeReuse:false", "/p:UseSharedCompilation=false", "-nologo", "-clp:NoSummary", "--verbosity", "quiet"], "declared_in": "build.ps1:22"}]` |  |  |  | yes |  |  |  |  |
| starts | _build |  | build.sh | . | "$DOTNET_EXE", run, --project, "$BUILD_PROJECT_FILE", --no-build, --, "$@" | project | dichiarato | build.sh:18 | "$DOTNET_EXE" run --project "$BUILD_PROJECT_FILE" --no-build -- "$@" | Runs the compiled NUKE _build orchestrator on Linux/macOS with forwarded target arguments. |  |  |  |  | `{"env": [{"name": "DOTNET_EXE", "at": "build.sh:18"}]}` |  | not measured | `[{"root": ".", "argv": [".", "\"./tools/Install-DotNet.sh\"", "$SCRIPT_DIR"], "declared_in": "build.sh:7"}, {"root": ".", "argv": ["\"$DOTNET_EXE\"", "build", "\"$BUILD_PROJECT_FILE\"", "/nodeReuse:false", "/p:UseSharedCompilation=false", "-nologo", "-clp:NoSummary", "--verbosity", "quiet"], "declared_in": "build.sh:13"}]` |  |  |  | yes |  |  |  |  |
| prepares | _build |  |  | . | .\init.ps1 | project | dichiarato | CONTRIBUTING.md:31 | .\init.ps1 | Bootstraps .NET 8 SDK, restores NuGet and npm dependencies for DevToys-Windows.sln, and downloads Monaco Editor on Windows. |  |  |  |  |  |  | not measured |  |  |  |  |  | DevToys.Windows, DevToys.Blazor, devtoys, DevToys.CLI, DevToys.Core, DevToys.Business, DevToys.Api, DevToys.Localization, DevToys.UnitTests | yes | init.ps1:17 |  |
| prepares | _build |  | init.ps1 | . | $env:DOTNET_EXE, restore, -p:RestoreNpm=true, -p:PublishReadyToRun=true, -v:quiet, $SolutionPath | project | dichiarato | init.ps1:24 | restore -p:RestoreNpm=true -p:PublishReadyToRun=true -v:quiet $SolutionPath | Restores all NuGet packages and triggers MSBuild NodeJsRestoreTarget (npm install) for DevToys-Windows.sln. |  |  |  |  | `{"env": [{"name": "DOTNET_EXE", "at": "init.ps1:24"}]}` |  | not measured |  |  |  |  | yes | DevToys.Windows, DevToys.Blazor, devtoys, DevToys.CLI, DevToys.Core, DevToys.Business, DevToys.Api, DevToys.Localization, DevToys.UnitTests |  |  |  |
| prepares | _build |  |  | . | bash, init.sh | project | dichiarato | CONTRIBUTING.md:107 | bash init.sh | Bootstraps .NET 8 SDK, installs macOS workload on Darwin, restores NuGet/npm packages, and downloads Monaco Editor on Linux/macOS. |  |  |  | CONTRIBUTING.md:65 |  |  | not measured |  |  |  |  |  | DevToys.Linux, DevToys.MacOS, DevToys.Blazor, devtoys, DevToys.CLI, DevToys.Core, DevToys.Business, DevToys.Api, DevToys.Localization, DevToys.UnitTests | yes | init.sh:15 |  |
| prepares | _build |  | init.sh | . | "$DOTNET_EXE", restore, -p:RestoreNpm=true, -v:quiet, $SOLUTION_FILE | project | dichiarato | init.sh:34 | "$DOTNET_EXE" restore -p:RestoreNpm=true -v:quiet $SOLUTION_FILE | Restores NuGet packages and runs npm install via RestoreNpm=true for DevToys-MacOS.sln or DevToys-Linux.sln. |  |  |  |  | `{"env": [{"name": "DOTNET_EXE", "at": "init.sh:34"}]}` |  | not measured |  |  |  |  | yes | DevToys.Linux, DevToys.MacOS, DevToys.Blazor, devtoys, DevToys.CLI, DevToys.Core, DevToys.Business, DevToys.Api, DevToys.Localization, DevToys.UnitTests |  |  |  |
| prepares | DevToys.MacOS |  | init.sh | . | sudo, dotnet, workload, install, macos | project | dichiarato | init.sh:20 | sudo dotnet workload install macos | Installs the .NET macOS AppKit workload required to compile DevToys.MacOS on macOS. |  |  |  |  | `{"tools": [{"name": "dotnet", "at": "global.json:3"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | DevToys.Blazor |  |  | src/app/dev/DevToys.Blazor | npm, install | project | dichiarato | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:124 | Command="npm install" | Installs Gulp, Rollup, Sass, TypeScript, and runtime frontend npm packages for DevToys.Blazor when RestoreNpm=true. |  |  |  |  | `{"files": [{"name": "src/app/dev/DevToys.Blazor/package.json", "at": "src/app/dev/DevToys.Blazor/package.json"}], "tools": [{"name": "node", "at": "src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:117"}]}` |  | not measured |  |  |  |  |  | DevToys.Blazor, devtoys |  |  |  |
| prepares | DevToys.Blazor |  | init.ps1 | . | &, $PSScriptRoot\tools\Restore-MonacoEditor.ps1, -RootFolder, $PSScriptRoot | project | dichiarato | init.ps1:32 | Restore-MonacoEditor.ps1 -RootFolder $PSScriptRoot | Downloads and extracts Monaco Editor 0.39.0 into src/app/dev/DevToys.Blazor/wwwroot/lib/monaco-editor/min on Windows. |  |  |  |  | `{"files": [{"name": "tools/monaco-editor-version-number.txt", "at": "tools/Restore-MonacoEditor.ps1:23"}]}` |  | not measured |  |  |  |  | yes |  |  |  |  |
| prepares | DevToys.Blazor |  | init.sh | . | ., "$SCRIPT_DIR/tools/Restore-MonacoEditor.sh", "$SCRIPT_DIR" | project | dichiarato | init.sh:42 | Restore-MonacoEditor.sh | Downloads and extracts Monaco Editor 0.39.0 into src/app/dev/DevToys.Blazor/wwwroot/lib/monaco-editor/min on Unix. |  |  |  |  | `{"files": [{"name": "tools/monaco-editor-version-number.txt", "at": "tools/Restore-MonacoEditor.sh:21"}]}` |  | not measured |  |  |  |  | yes |  |  |  |  |
| prepares | _build |  |  | . | dotnet, tool, install, Nuke.GlobalTool, --global | project | dichiarato | CONTRIBUTING.md:27 | dotnet tool install Nuke.GlobalTool --global | Installs the optional global NUKE CLI tool documented for contributors. |  |  |  | CONTRIBUTING.md:61, CONTRIBUTING.md:103 |  |  | not measured |  |  |  |  |  |  | yes |  |  |
| builds | _build |  | build.ps1 | . | $env:DOTNET_EXE, build, $BuildProjectFile, /nodeReuse:false, /p:UseSharedCompilation=false, -nologo, -clp:NoSummary, --verbosity, quiet | project | dichiarato | build.ps1:22 | build $BuildProjectFile /nodeReuse:false | Builds the src/build/_build.csproj NUKE orchestrator on Windows. |  |  |  |  | `{"env": [{"name": "DOTNET_EXE", "at": "build.ps1:22"}]}` |  | not measured |  |  |  |  | yes |  |  |  |  |
| builds | _build |  | build.sh | . | "$DOTNET_EXE", build, "$BUILD_PROJECT_FILE", /nodeReuse:false, /p:UseSharedCompilation=false, -nologo, -clp:NoSummary, --verbosity, quiet | project | dichiarato | build.sh:13 | build "$BUILD_PROJECT_FILE" /nodeReuse:false | Builds the src/build/_build.csproj NUKE orchestrator on Unix. |  |  |  |  | `{"env": [{"name": "DOTNET_EXE", "at": "build.sh:13"}]}` |  | not measured |  |  |  |  | yes |  |  |  |  |
| builds | ResxHelperGenerator |  | src/build/Build.cs | . | dotnet, build, src/generators/ResxHelperGenerator/ResxHelperGenerator.csproj | project | dichiarato | src/build/Build.cs:76 | DotNetBuild( | Compiles the Roslyn ResxHelperGenerator analyzer DLL required before building DevToys.Localization. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | DevToys.Windows |  |  | . | dotnet, build, src/DevToys-Windows.sln, -c:${input:configuration}, /consoleloggerparameters:NoSummary | project | dichiarato | .vscode/tasks.json:53 | "label": "Build DevToys Windows" | Builds the Windows solution including DevToys.Windows, DevToys.Blazor, DevToys.CLI, and shared libraries. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | DevToys.MacOS |  |  | . | dotnet, build, src/DevToys-MacOS.sln, -c:${input:configuration}, /consoleloggerparameters:NoSummary | project | dichiarato | .vscode/tasks.json:35 | "label": "Build DevToys MacOS" | Builds the macOS solution including DevToys.MacOS, DevToys.Blazor, DevToys.CLI, and shared libraries. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | DevToys.Linux |  |  | . | dotnet, build, src/DevToys-Linux.sln, -c:${input:configuration}, /consoleloggerparameters:NoSummary | project | dichiarato | .vscode/tasks.json:71 | "label": "Build DevToys Linux" | Builds the Linux solution including DevToys.Linux, DevToys.Blazor, DevToys.CLI, and shared libraries. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | DevToys.CLI |  |  | . | dotnet, build, src/app/dev/platforms/desktop/DevToys.CLI/DevToys.CLI.csproj, -c:${input:configuration}, /consoleloggerparameters:NoSummary | project | dichiarato | .vscode/tasks.json:17 | "label": "Build DevToys CLI" | Builds the DevToys.CLI executable project. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | DevToys.Blazor |  |  | src/app/dev/DevToys.Blazor | node_modules\.bin\gulp, devtoysJavaScript | project | dichiarato | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:139 | Command="node_modules\.bin\gulp devtoysJavaScript" | Bundles compiled TypeScript modules into wwwroot/js/devtoys.g.js with Rollup during MSBuild GulpPrecompileTarget. |  |  |  |  | `{"commands": [{"name": "npm install", "at": "src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:124"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | DevToys.Blazor |  |  | src/app/dev/DevToys.Blazor | node_modules\.bin\gulp, devtoysSass | project | dichiarato | src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:140 | Command="node_modules\.bin\gulp devtoysSass" | Compiles and minifies Sass stylesheets into wwwroot/css/devtoys.g.css during MSBuild GulpPrecompileTarget. |  |  |  |  | `{"commands": [{"name": "npm install", "at": "src/app/dev/DevToys.Blazor/DevToys.Blazor.csproj:124"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | devtoys |  |  | src/app/dev/DevToys.Blazor | npx, gulp, devtoysJavaScript | project | dichiarato | src/app/dev/DevToys.Blazor/gulpfile.js:93 | exports.devtoysJavaScript = devtoysJavascript; | Exports the Gulp JavaScript Rollup bundle task from gulpfile.js. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | devtoys |  |  | src/app/dev/DevToys.Blazor | npx, gulp, devtoysSass | project | dichiarato | src/app/dev/DevToys.Blazor/gulpfile.js:91 | exports.devtoysSass = devtoysSass; | Exports the Gulp Sass compilation and clean-css task from gulpfile.js. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | DevToys.Api |  | src/build/Build.cs | . | dotnet, pack, src/app/dev/DevToys.Api/DevToys.Api.csproj | project | dichiarato | src/build/Build.cs:136 | DotNetPack( | Packs the DevToys.Api extension SDK into a NuGet package under publish/Sdk. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | DevToys.Core |  |  | src/app/dev/DevToys.Core | dotnet, build | convention | dichiarato | src/app/dev/DevToys.Core/DevToys.Core.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the DevToys.Core library via standard .NET CLI convention. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | DevToys.Localization |  |  | src/app/dev/DevToys.Localization | dotnet, build | convention | dichiarato | src/app/dev/DevToys.Localization/DevToys.Localization.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds DevToys.Localization with ResxHelperGenerator analyzer after the generator DLL is compiled. |  |  |  |  |  |  | not measured | `[{"root": ".", "argv": ["dotnet", "build", "src/generators/ResxHelperGenerator/ResxHelperGenerator.csproj"], "declared_in": "src/build/Build.cs:76"}]` |  |  |  |  |  |  |  |  |
| builds | DevToys.Business |  |  | src/app/dev/DevToys.Business | dotnet, build | convention | dichiarato | src/app/dev/DevToys.Business/DevToys.Business.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the DevToys.Business view-model library via standard .NET CLI convention. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| debug | DevToys.CLI | CLI application |  | . |  | project | dichiarato | .vscode/launch.json:8 | "name": "DevToys CLI" | Launches DevToys.CLI under the VS Code .NET debugger after running Build DevToys CLI. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | `{"tool": "vscode", "name": "DevToys CLI", "type": "dotnet", "request": "launch", "preLaunchTask": "Build DevToys CLI", "projectPath": "${workspaceFolder}/src/app/dev/platforms/desktop/DevToys.CLI/DevToys.CLI.csproj"}` |
| debug | DevToys.Windows | Windows desktop shell |  | . |  | project | dichiarato | .vscode/launch.json:39 | "name": "DevToys Windows" | Launches DevToys.Windows under the VS Code .NET debugger with WebView2 DevTools enabled in Debug. |  |  |  |  |  |  | not measured |  |  | desktop |  |  |  |  |  | `{"tool": "vscode", "name": "DevToys Windows", "type": "dotnet", "request": "launch", "preLaunchTask": "Build DevToys Windows", "projectPath": "${workspaceFolder}/src/app/dev/platforms/desktop/DevToys.Windows/DevToys.Windows.csproj"}` |
| debug | DevToys.MacOS | macOS desktop shell |  | src/app/dev/platforms/desktop/DevToys.MacOS |  | project | dichiarato | .vscode/launch.json:15 | "name": "DevToys MacOS arm64" | Launches the Apple Silicon (osx-arm64) DevToys.app bundle under VS Code coreclr debugger. |  |  |  |  |  |  | not measured |  |  | desktop |  |  |  |  |  | `{"tool": "vscode", "name": "DevToys MacOS arm64", "type": "coreclr", "request": "launch", "preLaunchTask": "Build DevToys MacOS", "program": "${workspaceFolder}/bin/Debug/AnyCPU/DevToys.MacOS/net8.0-macos/osx-arm64/DevToys.app/Contents/MacOS/DevToys"}` |
| debug | DevToys.MacOS | macOS desktop shell |  | src/app/dev/platforms/desktop/DevToys.MacOS |  | project | dichiarato | .vscode/launch.json:27 | "name": "DevToys MacOS x64" | Launches the Intel (osx-x64) DevToys.app bundle under VS Code coreclr debugger. |  |  |  |  |  |  | not measured |  |  | desktop |  |  |  |  |  | `{"tool": "vscode", "name": "DevToys MacOS x64", "type": "coreclr", "request": "launch", "preLaunchTask": "Build DevToys MacOS", "program": "${workspaceFolder}/bin/Debug/AnyCPU/DevToys.MacOS/net8.0-macos/osx-x64/DevToys.app/Contents/MacOS/DevToys"}` |
| debug | DevToys.Linux | Linux desktop shell |  | . |  | project | dichiarato | .vscode/launch.json:46 | "name": "DevToys Linux" | Launches DevToys.Linux under the VS Code .NET debugger with WebKitGTK inspector enabled in Debug. |  |  |  |  |  |  | not measured |  |  | desktop |  |  |  |  |  | `{"tool": "vscode", "name": "DevToys Linux", "type": "dotnet", "request": "launch", "preLaunchTask": "Build DevToys Linux", "projectPath": "${workspaceFolder}/src/app/dev/platforms/desktop/DevToys.Linux/DevToys.Linux.csproj"}` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | in_daodan | whole_system | surface | port | before | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | DevToys.CLI | CLI application | . | dotnet, run, --project, src/app/dev/platforms/desktop/DevToys.CLI/DevToys.CLI.csproj | proposal | proposto | Runs the DevToys command-line runner with discovered MEF ICommandLineTool plugins. | DevToys.CLI is an executable .NET console project with a VS Code build/debug task but no declared run task. | src/app/dev/platforms/desktop/DevToys.CLI/DevToys.CLI.csproj:4, src/app/dev/platforms/desktop/DevToys.CLI/Program.cs:46, src/app/dev/platforms/desktop/DevToys.CLI/Properties/launchSettings.json:3 | not measured |  |  |  |  |  |
| starts |  | Blazor WebView UI | . | dotnet, run, --project, src/app/dev/platforms/desktop/DevToys.Linux | proposal | proposto | Bootstraps dependencies, compiles generators and the Linux solution, and launches the complete DevToys desktop workspace. | No single root script starts the complete GUI workspace; launching the OS-specific desktop shell (DevToys.Linux on Linux, DevToys.Windows on Windows, DevToys.MacOS on macOS) boots the embedded Blazor WebView UI and Core runtime engine together. | .vscode/tasks.json:89, src/app/dev/platforms/desktop/DevToys.Linux/MainWindow.cs:66, src/build/Build.cs:68 | not measured | yes | desktop |  | `[{"root": ".", "argv": ["bash", "init.sh"], "declared_in": "CONTRIBUTING.md:107"}, {"root": ".", "argv": ["dotnet", "build", "src/generators/ResxHelperGenerator/ResxHelperGenerator.csproj"], "declared_in": "src/build/Build.cs:76"}, {"root": ".", "argv": ["dotnet", "build", "src/DevToys-Linux.sln"], "declared_in": ".vscode/tasks.json:71"}]` | Replace init.sh / DevToys-Linux.sln / DevToys.Linux with init.ps1 / DevToys-Windows.sln / DevToys.Windows on Windows or DevToys-MacOS.sln / DevToys.MacOS on macOS. |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXTRAPLUGIN | Absolute path to an extra plugin directory scanned by MefComposer at startup. | no | DevToys.Core, DevToys.Windows, DevToys.MacOS, DevToys.Linux, DevToys.CLI | starts, debug | src/app/dev/DevToys.Core/Mef/MefComposer.cs:33 | no | loading an external MEF plugin assembly directory such as DevToys.Tools without installing it |  | `[{"where": "docs", "at": "CONTRIBUTING.md:146", "how": "literal"}]` |
| XDG_DATA_HOME | Fallback XDG base directory on Linux when SpecialFolder.LocalApplicationData is empty (defaults to ~/.local/share). | no | DevToys.Linux | starts | src/app/dev/platforms/desktop/DevToys.Linux/Core/Constants.cs:19 | no |  | src/app/dev/platforms/desktop/DevToys.Linux/Core/Constants.cs:26 |  |
| DOTNET_EXE | Path to the dotnet CLI executable resolved or installed into .nuke/temp by Install-DotNet scripts. | no | _build | prepares, builds, tests | build.ps1:22, build.ps1:27, build.sh:13, build.sh:18, init.ps1:24, init.sh:34 | no |  | tools/Install-DotNet.ps1:43 | `[{"where": "script", "at": "tools/Install-DotNet.ps1:43", "how": "reference"}, {"where": "script", "at": "tools/Install-DotNet.sh:37", "how": "reference"}]` |
| DOTNET_SKIP_FIRST_TIME_EXPERIENCE | Suppresses .NET SDK first-time welcome experience during scripted restore and build. | no | _build | prepares, builds, tests | tools/Install-DotNet.ps1:27, tools/Install-DotNet.sh:24 | no |  | tools/Install-DotNet.ps1:27 | `[{"where": "script", "at": "tools/Install-DotNet.ps1:27", "how": "literal"}, {"where": "script", "at": "tools/Install-DotNet.sh:24", "how": "literal"}]` |
| DOTNET_CLI_TELEMETRY_OPTOUT | Disables .NET CLI telemetry during scripted restore and build. | no | _build | prepares, builds, tests | tools/Install-DotNet.ps1:28, tools/Install-DotNet.sh:23 | no |  | tools/Install-DotNet.ps1:28 | `[{"where": "script", "at": "tools/Install-DotNet.ps1:28", "how": "literal"}, {"where": "script", "at": "tools/Install-DotNet.sh:23", "how": "literal"}]` |
| DOTNET_MULTILEVEL_LOOKUP | Disables multi-level .NET SDK lookup so the local .nuke/temp SDK is isolated. | no | _build | prepares, builds, tests | tools/Install-DotNet.ps1:29, tools/Install-DotNet.sh:25 | no |  | tools/Install-DotNet.ps1:29 | `[{"where": "script", "at": "tools/Install-DotNet.ps1:29", "how": "literal"}, {"where": "script", "at": "tools/Install-DotNet.sh:25", "how": "literal"}]` |
| GITHUB_TOKEN | GitHub Actions token used by issue_labeler.yml to apply labels to newly opened bug report issues. | yes |  | release | .github/workflows/issue_labeler.yml:35 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/issue_labeler.yml:35", "how": "secret"}]` |
| ChocolateyPackageName | Chocolatey runtime package name variable consumed by the legacy Windows installer script. | no |  | release | chocolatey/DevToys/tools/chocolateyinstall.ps1:20 | yes |  |  |  |
| ChocolateyForce | Chocolatey --force flag triggering removal of an existing MSIX package before reinstalling. | no |  | release | chocolatey/DevToys/tools/chocolateyinstall.ps1:35 | no |  |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Root documentation, governance, and legal files (README.md, CONTRIBUTING.md, CODE-OF-CONDUCT.md, EXTENSIONS-TERM-AND-CONDITIONS.md, LICENSE.md, PRIVACY-POLICY.md, SECURITY.md, THIRD-PARTY-NOTICES.md, vs2022.vsconfig, .gitignore, .gitattributes) are not runtime node members. | Documentation, legal notices, editor configuration, and git metadata outside runtime execution. |
| Static design sources and promotional media under assets/ (screenshots, hero image, Figma file, SVG icon sources, .sfd/.afm font sources) are not runtime code. | Only assets/font/DevToys-Tools-Icons.ttf (embedded by DevToys.Blazor.csproj:53) and platform icons under assets/logo/ are consumed at build time. |
| SupportDevelopmentGuidTools (src/app/dev/DevToys.Blazor/BuiltInTools/SupportDevelopment/SupportDevelopmentGuidTools.cs) is not mapped as an active screen or payment flow. | Its [Export(typeof(IGuiTool))] attribute is commented out at line 5 with a TODO comment and its buttons have no click handlers. |
| Concrete developer tools (JSON formatter, Base64, JWT, Hash, etc.) are absent from this repository. | DevToys 2.0 hosts tools as external MEF plugins distributed in the separate DevToys-app/DevToys.Tools repository and on NuGet.org; only Settings and Extensions Manager are exported built-in GUI tools here. |
| External browser hyperlinks opened from Settings, Extensions Manager, and ToolGroup (GitHub issues, X/Twitter profiles, devtoys.app/doc) are not modeled as individual API integration nodes. | They are fire-and-forget OSHelper.OpenFileInShell URL launches without API communication or data exchange. |

### Of the graph

| what | class |
| --- | --- |
| DevToys uses MEF (System.ComponentModel.Composition) dynamic composition to load IGuiTool, ICommandLineTool, GuiToolGroup, and IDataTypeDetector extensions at runtime from Plugins/ and EXTRAPLUGIN rather than static compile-time references. | dynamic_plugin_loading |
| Only 13 built-in IDataTypeDetector classes, 7 built-in GuiToolGroup classes, and 2 exported built-in IGuiTool classes (SettingsGuiTool and ExtensionsManagerGuiTool) live in this repository; SupportDevelopmentGuidTools has its [Export] attribute commented out and all utility converters live in the separate DevToys-app/DevToys.Tools repository. | external_plugins |
| C#-to-JS Blazor IJSRuntime calls (over 80 MonacoEditor.TextModel, DOM, popover, and component interop calls) are not individually enumerated as route entries; only the primary [JSInvokable] callbacks and Blazor root page route are joined. | large_surface_not_enumerated |
| No NuGet lockfile (packages.lock.json) or npm lockfile (package-lock.json) is committed in the repository. | no_lockfile |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | DevToys has no user accounts, authentication, or sign-in flow. | It is a local offline desktop and CLI developer tool host with no backend server or user identity layer. | no_login |
| DevToys.Api | DevToys.Api is an extension SDK class library and is not started directly. | Compiled as a NuGet library referenced by host applications and plugins. | not_started |
| DevToys.Core | DevToys.Core is a shared runtime library and is not started directly. | Loaded by desktop hosts and DevToys.CLI. | not_started |
| DevToys.Localization | DevToys.Localization is a resource library and is not started directly. | Provides localized .resx string tables to host applications. | not_started |
| DevToys.Business | DevToys.Business is a ViewModel library and is not started directly. | Hosted inside DevToys.Blazor and the desktop shells. | not_started |
| DevToys.Blazor | DevToys.Blazor is a Razor Class Library and cannot be started standalone. | It is rendered inside WebView2, WKWebView, or WebKitGTK by DevToys.Windows, DevToys.MacOS, or DevToys.Linux. | not_started |
| devtoys | The npm package at src/app/dev/DevToys.Blazor/package.json is a build-time Gulp/Sass/Rollup pipeline and is not started. | It only compiles JavaScript and Sass assets for DevToys.Blazor. | not_started |
| DevToys.UnitTests | DevToys.UnitTests is an xUnit test assembly and is not started as a service. | Executed via dotnet test or NUKE RunTests. | not_started |
| ResxHelperGenerator | ResxHelperGenerator is a compile-time Roslyn source generator and is not started. | Loaded by the C# compiler as an analyzer DLL for DevToys.Localization. | not_started |
| devtoys | src/app/dev/DevToys.Blazor/package.json declares only npm's default failing placeholder test script. | Line 7 is `echo "Error: no test specified" && exit 1`; no JavaScript test suite exists. | no_tests |
| DevToys.Windows | DevToys.Windows has no unit or UI tests of its own. | DevToys.UnitTests references only DevToys.Api, DevToys.Blazor, DevToys.Business, DevToys.Core, and DevToys.CLI. | no_tests |
| DevToys.MacOS | DevToys.MacOS has no unit or UI tests of its own. | Platform shell code is excluded from DevToys.UnitTests. | no_tests |
| DevToys.Linux | DevToys.Linux has no unit or UI tests of its own. | Platform shell code is excluded from DevToys.UnitTests. | no_tests |
| ResxHelperGenerator | ResxHelperGenerator has no test project. | Only DevToys.UnitTests exists under src/app/tests. | no_tests |
| _build | _build NUKE automation project has no test suite. | Only DevToys.UnitTests exists in the repository. | no_tests |
| DevToys.Blazor | None of the desktop GUI shells or Blazor WebView UI have automated UI/E2E tests. | DevToys.UnitTests contains only headless xUnit tests (no Playwright, Appium, or WinAppDriver). | no_ui_tests |
| _build | No VS Code debug launch configuration is declared for _build. | .vscode/launch.json declares launch entries only for DevToys.CLI, DevToys.Windows, DevToys.MacOS (arm64/x64), and DevToys.Linux. | no_debug |
| _build | NUKE declares non-core lifecycle targets Clean, SetVersion, and PublishApp in src/build/Build.cs (lines 41, 60, 146) and chocolatey/DevToys/update.ps1 updates legacy MSIX releases. | Cleaning, version stamping, and multi-RID release publishing are outside tests/starts/builds/prepares/debug. | other_kind |
| devtoys | gulpfile.js exports watchDevtoysSass, watchDevtoysJavaScript, and devtoysCleanup (lines 92, 94, 95) and .eslintrc.json configures ESLint. | File watchers, cleanup, and linting are outside tests/starts/builds/prepares/debug. | other_kind |
| DevToys.MacOS | Commented-out macOS signing blocks in src/app/dev/platforms/desktop/DevToys.MacOS/DevToys.MacOS.csproj (lines 42, 55, 57) contain literal Apple Developer/Installer signing identity names. | Lines were detected by the masking scan and left unread; no literal signing identity values are copied here. | secret_in_source |
|  | Default DevToys utility plugins (DevToys.Tools) and the DevToys GUI debug launch profile live in the separate DevToys-app/DevToys.Tools repository. | CONTRIBUTING.md lines 124-154 explain cloning and building DevToys.Tools alongside this repository and passing it via EXTRAPLUGIN. | outside_repository |
