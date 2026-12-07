# ILSpy (`ilspy`)

Written by `python tests/references/case_pages.py` from the references in `examples/ilspy/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/icsharpcode/ILSpy |
| commit | 4008485e638a9554c7b913fb61af462d69cc718b |
| licence | MIT |
| why | Cross-platform Avalonia desktop assembly browser, shared C# and BAML decompiler libraries, ilspycmd .NET tool and PowerShell bindings. The repository has an XML solution with desktop and cross-platform filters, central NuGet versions, NUnit on Microsoft.Testing.Platform, and separate Windows installer and Visual Studio extension solutions. Third-party notices are tracked separately. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 16 |
| flows | 8 |
| flow steps | 30 |
| modules | 21 |
| entry points | 9 |
| routes joined to callers | 0 |
| external calls | 4 |
| stores | 3 |
| declared commands | 48 |
| proposed commands | 0 |
| environment variables | 3 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | evidence | family | registry | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ILSpy | applicazione |  |  | Desktop and CLI fronts for browsing and translating .NET assemblies. | `[{"at": "README.md:3", "has": "assembly browser and decompiler"}]` | ILSpy.slnx, ILSpy, ICSharpCode.ILSpyCmd |  |  |  |  |  |
| Avalonia desktop window | schermata |  | ILSpy | Avalonia desktop composition, assembly tree and decompiled text tabs. | `[{"at": "ILSpy/Program.cs:52", "has": "StartWithClassicDesktopLifetime"}, {"at": "ILSpy/Views/MainWindow.axaml.cs:92", "has": "AssemblyTreeModel.Initialize"}]` | ILSpy/Program.cs, ILSpy/App.axaml.cs, ILSpy/Views/MainWindow.axaml.cs, ILSpy/AssemblyTree, ILSpy/TextView |  |  |  |  |  |
| Assembly loading and metadata | funzionalità |  | ILSpy | Loads local assemblies and metadata from supported files for the decompiler. | `[{"at": "ICSharpCode.ILSpyX/LoadedAssembly.cs:485", "has": "PEFileLoader.LoadPEFile"}, {"at": "ICSharpCode.ILSpyCmd/InputFileLoader.cs:94", "has": "new PEFile"}]` | ICSharpCode.ILSpyX/LoadedAssembly.cs, ICSharpCode.ILSpyCmd/InputFileLoader.cs, ICSharpCode.Decompiler/Metadata |  |  |  |  |  |
| C# decompiler pipeline | funzionalità |  | ILSpy | Uses metadata and IL to generate and print transformed C# syntax. | `[{"at": "ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:2404", "has": "new ILReader"}, {"at": "ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:1387", "has": "RunTransforms"}, {"at": "ILSpy/Languages/CSharpLanguage.cs:381", "has": "WriteCode"}]` | ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs, ICSharpCode.Decompiler/IL, ILSpy/Languages/CSharpLanguage.cs |  |  |  |  |  |
| ILSpy command-line tool | funzionalità |  | ILSpy | Runs the cross-platform command-line tool for local file input and text output. | `[{"at": "ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs:98", "has": "Task<int> Main"}, {"at": "ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs:980", "has": "output.Write(decompiler.DecompileWholeModuleAsString())"}]` | ICSharpCode.ILSpyCmd |  |  |  |  |  |
| Project and XAML export | funzionalità |  | ILSpy | Exports projects and converts supported embedded BAML resources to XAML. | `[{"at": "ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs:314", "has": "DecompileAsProject"}, {"at": "ICSharpCode.ILSpyCmd/BamlAwareWholeProjectDecompiler.cs:86", "has": "result.Xaml.Save"}, {"at": "ICSharpCode.BamlDecompiler/XamlDecompiler.cs:39", "has": "class XamlDecompiler"}]` | ICSharpCode.ILSpyCmd/BamlAwareWholeProjectDecompiler.cs, ICSharpCode.BamlDecompiler |  |  |  |  |  |
| Application settings | funzionalità |  | ILSpy | Loads local XML settings and replaces the file after persisting a changed document. | `[{"at": "ICSharpCode.ILSpyX/Settings/ILSpySettings.cs:77", "has": "XDocument.Load"}, {"at": "ICSharpCode.ILSpyX/Settings/ILSpySettings.cs:140", "has": "File.Move(temporary, config"}]` | ICSharpCode.ILSpyX/Settings |  |  |  |  |  |
| Build, test and package automation | altro |  | ILSpy | Restores packages, builds the selected solution and invokes NUnit test runners and packaging steps. | `[{"at": ".github/workflows/build-ilspy.yml:86", "has": "dotnet restore"}, {"at": ".github/workflows/build-ilspy.yml:110", "has": "dotnet test"}, {"at": ".github/workflows/build-ilspy.yml:148", "has": "publish.ps1"}]` | .github/workflows/build-ilspy.yml, .github/workflows/build-frontends.yml, Directory.Packages.props, BuildTools, ILSpy.Tests, ICSharpCode.Decompiler.Tests |  |  |  |  |  |
| Assembly browser user | attore | external |  | Browses local assembly data or calls the command-line tool. | `[{"at": "ILSpy/Commands/DecompileInNewViewCommand.cs:70", "has": "OpenNodeInNewTab"}, {"at": "ICSharpCode.ILSpyCmd/README.md:115", "has": "ilspycmd sample.dll"}]` |  | ILSpy/Commands/DecompileInNewViewCommand.cs:70, ICSharpCode.ILSpyCmd/README.md:115 |  |  |  |  |
| Project developer | attore | external |  | Builds and tests worktrees or prepares local packages. | `[{"at": "README.md:73", "has": "dotnet build ILSpy.Desktop.slnf"}, {"at": "runuitests.ps1:6", "has": "Build first"}]` |  | README.md:73, runuitests.ps1:6 |  |  |  |  |
| Local assembly input | filesystem | external |  | Local .NET assembly or supported container used as input. | `[{"at": "ICSharpCode.ILSpyCmd/InputFileLoader.cs:80", "has": "LoadMetadata"}, {"at": "ICSharpCode.ILSpyX/LoadedAssembly.cs:485", "has": "LoadPEFile"}]` |  | ICSharpCode.ILSpyCmd/InputFileLoader.cs:80, ICSharpCode.ILSpyX/LoadedAssembly.cs:485 |  |  |  |  |
| Local export folder | filesystem | external |  | Directory receiving local project output and converted XAML resources. | `[{"at": "ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs:313", "has": "projectFileName"}, {"at": "ICSharpCode.ILSpyCmd/BamlAwareWholeProjectDecompiler.cs:86", "has": "result.Xaml.Save"}]` |  | ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs:313, ICSharpCode.ILSpyCmd/BamlAwareWholeProjectDecompiler.cs:86 |  |  |  |  |
| Local settings XML | filesystem | external |  | XML settings read on startup and updated by ILSpy. | `[{"at": "ICSharpCode.ILSpyX/Settings/ILSpySettings.cs:56", "has": "ILSpySettings Load()"}, {"at": "ICSharpCode.ILSpyX/Settings/ILSpySettings.cs:140", "has": "File.Move(temporary, config"}]` |  | ICSharpCode.ILSpyX/Settings/ILSpySettings.cs:56, ICSharpCode.ILSpyX/Settings/ILSpySettings.cs:140 |  |  |  |  |
| Avalonia desktop runtime | servizio o API | external |  | Local cross-platform desktop window and XAML framework. | `[{"at": "ILSpy/Program.cs:52", "has": "StartWithClassicDesktopLifetime"}, {"at": "ILSpy/App.axaml.cs:52", "has": "AvaloniaXamlLoader.Load"}]` |  | ILSpy/Program.cs:52, ILSpy/App.axaml.cs:52 | provider | avalonia | desktop rendering and event loop | local .NET API |
| Github Actions | servizio o API | external |  | Runs native platform builds and records test results. | `[{"at": ".github/workflows/build-ilspy.yml:30", "has": "windows-2025-vs2026"}, {"at": ".github/workflows/build-ilspy.yml:369", "has": "runuitests.ps1"}]` |  | .github/workflows/build-ilspy.yml:30, .github/workflows/build-ilspy.yml:369 | provider | github.actions | CI build, test and artifacts | GitHub Actions workflow |
| NuGet package index | servizio o API | external |  | Hosts packages used for dependency restore and command-line tool version checking. | `[{"at": "ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs:36", "has": "api.nuget.org"}, {"at": ".github/workflows/build-ilspy.yml:86", "has": "dotnet restore"}]` |  | ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs:36, .github/workflows/build-ilspy.yml:86 | provider | nuget | NuGet package/version metadata | HTTPS |

## 4. Flows

### Start the desktop assembly browser

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Assembly browser user, Avalonia desktop window, Avalonia desktop runtime, Assembly loading and metadata |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Assembly browser user | Starts ILSpy. |

**Effects**

| node | what |
| --- | --- |
| Avalonia desktop window | A new Avalonia window opens if an existing instance has not accepted the launch. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Assembly browser user | Avalonia desktop window | local process start | attiva | ILSpy/Program.cs:34 | public static void Main |
| 2 | Avalonia desktop window | Avalonia desktop runtime | initialize desktop lifetime after the single-instance decision | chiama | ILSpy/Program.cs:52 | StartWithClassicDesktopLifetime |
| 3 | Avalonia desktop runtime | Avalonia desktop window | desktop window lifecycle | trasferisce | ILSpy/App.axaml.cs:106 | desktop.MainWindow = |
| 4 | Avalonia desktop window | Assembly loading and metadata | initialize the assembly tree and handle launch arguments | attiva | ILSpy/Views/MainWindow.axaml.cs:95 | HandleCommandLineArgumentsAsync |

### Browse decompiled assembly members

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Assembly browser user, Avalonia desktop window, Local assembly input, Assembly loading and metadata, C# decompiler pipeline |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Assembly browser user | Selects an assembly member for inspection. |

**Effects**

| node | what |
| --- | --- |
| Avalonia desktop window | Decompiled syntax is rendered in the desktop text view. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Assembly browser user | Avalonia desktop window | open selected node in a tab | attiva | ILSpy/Commands/DecompileInNewViewCommand.cs:70 | OpenNodeInNewTab |
| 2 | Local assembly input | Assembly loading and metadata | local PE metadata | legge | ICSharpCode.ILSpyX/LoadedAssembly.cs:485 | PEFileLoader.LoadPEFile |
| 3 | Assembly loading and metadata | C# decompiler pipeline | module and resolver | trasferisce | ILSpy/Languages/CSharpLanguage.cs:324 | new CSharpDecompiler(module |
| 4 | Avalonia desktop window | C# decompiler pipeline | decompile selected member | chiama | ILSpy/Languages/CSharpLanguage.cs:381 | decompiler.Decompile(property.MetadataToken) |
| 5 | C# decompiler pipeline | Avalonia desktop window | write syntax tree as source text | trasferisce | ILSpy/Languages/CSharpLanguage.cs:748 | static void WriteCode |

### Print a local assembly as C# source

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Assembly browser user, ILSpy command-line tool, Local assembly input, Assembly loading and metadata, C# decompiler pipeline |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Assembly browser user | Invokes ilspycmd with a local assembly argument. |

**Effects**

| node | what |
| --- | --- |
| ILSpy command-line tool | The selected assembly is translated to C# text written to console or file. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Assembly browser user | ILSpy command-line tool | ilspycmd assembly input | attiva | ICSharpCode.ILSpyCmd/README.md:115 | ilspycmd sample.dll |
| 2 | Local assembly input | Assembly loading and metadata | local assembly metadata | legge | ICSharpCode.ILSpyCmd/InputFileLoader.cs:94 | new PEFile |
| 3 | ILSpy command-line tool | Assembly loading and metadata | load the selected local module | chiama | ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs:627 | LoadInputModule(assemblyFileName) |
| 4 | ILSpy command-line tool | C# decompiler pipeline | perform decompilation | chiama | ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs:976 | GetDecompiler(assemblyFileName) |
| 5 | C# decompiler pipeline | ILSpy command-line tool | decompiler result as C# text | trasferisce | ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs:980 | output.Write |

### Export a project with converted XAML resources

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Assembly browser user, Local export folder, ILSpy command-line tool, Project and XAML export, Local assembly input |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Assembly browser user | Requests local project export for an assembly. |

**Effects**

| node | what |
| --- | --- |
| Local export folder | Creates the project and converts BAML resources where supported. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Assembly browser user | ILSpy command-line tool | request project export | attiva | ICSharpCode.ILSpyCmd/README.md:121 | ilspycmd -p -o |
| 2 | ILSpy command-line tool | Project and XAML export | create project file | chiama | ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs:314 | DecompileAsProject(InputAssemblyNames[0] |
| 3 | Local assembly input | Project and XAML export | read embedded resource | legge | ICSharpCode.ILSpyCmd/BamlAwareWholeProjectDecompiler.cs:60 | decompiler.Decompile(entryStream) |
| 4 | Project and XAML export | Local export folder | save emitted XAML file | scrive | ICSharpCode.ILSpyCmd/BamlAwareWholeProjectDecompiler.cs:86 | result.Xaml.Save |

### Persist desktop settings

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Avalonia desktop window, Local settings XML, Application settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Avalonia desktop window | Desktop app exits. |

**Effects**

| node | what |
| --- | --- |
| Local settings XML | The local XML document is updated with changes. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Avalonia desktop window | Application settings | save current settings | chiama | ILSpy/App.axaml.cs:112 | GetExport<SettingsService>().Save |
| 2 | Local settings XML | Application settings | load existing XML before writing | legge | ICSharpCode.ILSpyX/Settings/ILSpySettings.cs:107 | LoadFile(config) |
| 3 | Application settings | Local settings XML | replace XML file after completed write | scrive | ICSharpCode.ILSpyX/Settings/ILSpySettings.cs:140 | File.Move(temporary, config |

### Check the installed command-line tool version

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | ILSpy command-line tool, NuGet package index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | ILSpy command-line tool | Runs a CLI invocation with its update check enabled. |

**Effects**

| node | what |
| --- | --- |
| ILSpy command-line tool | The optional update check compares available package versions to the installed one. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | ILSpy command-line tool | NuGet package index | fetch version index | chiama | ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs:43 | http.GetFromJsonAsync |
| 2 | NuGet package index | ILSpy command-line tool | published stable package versions | trasferisce | ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs:47 | LatestStableVersion |

### Build and run declared CI tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Build, test and package automation, NuGet package index, ILSpy |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Runs a configured build workflow. |

**Effects**

| node | what |
| --- | --- |
| Build, test and package automation | Packages are restored, the solution is compiled and test logs are published. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build, test and package automation | CI build job | attiva | .github/workflows/build-ilspy.yml:93 | dotnet build |
| 2 | Build, test and package automation | NuGet package index | restore package dependencies | chiama | .github/workflows/build-ilspy.yml:86 | dotnet restore |
| 3 | Build, test and package automation | ILSpy | compile selected projects | chiama | .github/workflows/build-ilspy.yml:93 | dotnet build |
| 4 | Build, test and package automation | Github Actions | test result files | trasferisce | .github/workflows/build-ilspy.yml:115 | Upload Test Logs |

### Run the headless desktop UI test suite

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Project developer, Build, test and package automation, Avalonia desktop window, Avalonia desktop runtime |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Project developer | Runs the UI test wrapper after building the project. |

**Effects**

| node | what |
| --- | --- |
| Build, test and package automation | Fixture filters are split over test hosts and results are returned per shard. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Project developer | Build, test and package automation | headless UI test command | attiva | runuitests.ps1:8 | ./runuitests.ps1 |
| 2 | Build, test and package automation | Avalonia desktop window | run filtered tests in separate hosts | chiama | runuitests.ps1:89 | Start-Process dotnet |
| 3 | Avalonia desktop window | Avalonia desktop runtime | headless Avalonia integration tests | chiama | ILSpy.Tests/Editor/DecompilerViewTests.cs:24 | Avalonia.Headless.NUnit |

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
| dotnet-project | ICSharpCode.BamlDecompiler | ICSharpCode.BamlDecompiler/ICSharpCode.BamlDecompiler.csproj |
| dotnet-project | ICSharpCode.Decompiler.AotTest | ICSharpCode.Decompiler.AotTest/ICSharpCode.Decompiler.AotTest.csproj |
| dotnet-project | ICSharpCode.Decompiler.Generators | ICSharpCode.Decompiler.Generators/ICSharpCode.Decompiler.Generators.csproj |
| dotnet-project | ICSharpCode.Decompiler.PowerShell | ICSharpCode.Decompiler.PowerShell/ICSharpCode.Decompiler.PowerShell.csproj |
| dotnet-project | ICSharpCode.Decompiler.TestRunner | ICSharpCode.Decompiler.TestRunner/ICSharpCode.Decompiler.TestRunner.csproj |
| dotnet-project | ICSharpCode.Decompiler.Tests | ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj |
| dotnet-project | ICSharpCode.Decompiler | ICSharpCode.Decompiler/ICSharpCode.Decompiler.csproj |
| dotnet-project | ICSharpCode.ILSpyCmd.Tests | ICSharpCode.ILSpyCmd.Tests/ICSharpCode.ILSpyCmd.Tests.csproj |
| dotnet-project | ICSharpCode.ILSpyCmd | ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj |
| dotnet-project | ICSharpCode.ILSpyX | ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj |
| dotnet-project | ILSpy.AddIn.VS2022 | ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj |
| dotnet-project | ILSpy.BamlDecompiler.Tests.Windows | ILSpy.BamlDecompiler.Tests.Windows/ILSpy.BamlDecompiler.Tests.Windows.csproj |
| dotnet-project | ILSpy.BamlDecompiler.Tests | ILSpy.BamlDecompiler.Tests/ILSpy.BamlDecompiler.Tests.csproj |
| dotnet-project | ILSpy.Installer | ILSpy.Installer/ILSpy.Installer.csproj |
| dotnet-project | ILSpy.ReadyToRun | ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj |
| dotnet-project | ILSpy.Tests.Windows | ILSpy.Tests.Windows/ILSpy.Tests.Windows.csproj |
| dotnet-project | ILSpy.Tests | ILSpy.Tests/ILSpy.Tests.csproj |
| dotnet-project | ILSpy | ILSpy/ILSpy.csproj |
| dotnet-project | TestFixtures.Resources | TestFixtures.Resources/TestFixtures.Resources.csproj |
| dotnet-project | TestPlugin | TestPlugin/TestPlugin.csproj |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | technologies | target_framework | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ICSharpCode.BamlDecompiler | library | ICSharpCode.BamlDecompiler | dotnet | ICSharpCode.BamlDecompiler/ICSharpCode.BamlDecompiler.csproj | ICSharpCode.BamlDecompiler/packages.lock.json | csharp, xml | dotnet, nuget, Microsoft.Sbom.Targets | net10.0 | no | Cross-platform library that decompiles BAML resources back to XAML. |
| ICSharpCode.Decompiler.AotTest | cli | ICSharpCode.Decompiler.AotTest | dotnet | ICSharpCode.Decompiler.AotTest/ICSharpCode.Decompiler.AotTest.csproj |  | csharp, xml | dotnet, nuget | net10.0 | yes | Console program of the Native AOT gate: it decompiles one assembly to a file so the native and the managed build of the decompiler can be compared. |
| ICSharpCode.Decompiler.Generators | plugin | ICSharpCode.Decompiler.Generators | dotnet | ICSharpCode.Decompiler.Generators/ICSharpCode.Decompiler.Generators.csproj | ICSharpCode.Decompiler.Generators/packages.lock.json | csharp, xml | dotnet, nuget, Microsoft.CodeAnalysis.CSharp | netstandard2.0 | no | Roslyn source generators that write the decompiler's settings and syntax tree boilerplate at compile time. |
| ICSharpCode.Decompiler.PowerShell | plugin | ICSharpCode.Decompiler.PowerShell | dotnet | ICSharpCode.Decompiler.PowerShell/ICSharpCode.Decompiler.PowerShell.csproj | ICSharpCode.Decompiler.PowerShell/packages.lock.json | csharp, xml | dotnet, nuget, PowerShellStandard.Library, Mono.Cecil, System.Memory | netstandard2.0 | no | PowerShell binary module with cmdlets that decompile assemblies through the ILSpy decompiler engine. |
| ICSharpCode.Decompiler.TestRunner | cli | ICSharpCode.Decompiler.TestRunner | dotnet | ICSharpCode.Decompiler.TestRunner/ICSharpCode.Decompiler.TestRunner.csproj | ICSharpCode.Decompiler.TestRunner/packages.lock.json | csharp, xml | dotnet, nuget | net11.0 | yes | Console host that loads a compiled test assembly in its own load context and runs its entry point, used out of process by the decompiler tests. |
| ICSharpCode.Decompiler.Tests | library | ICSharpCode.Decompiler.Tests | dotnet | ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj | ICSharpCode.Decompiler.Tests/packages.lock.json | csharp, xml | dotnet, nuget, DiffLib, CliWrap, Microsoft.Extensions.Configuration, Microsoft.Extensions.Configuration.Json, NuGet.Protocol, System.Collections.Immutable, System.Reflection.Metadata, Microsoft.CodeAnalysis.CSharp, Microsoft.CodeAnalysis.VisualBasic, NUnit3TestAdapter, coverlet.MTP, NUnit, AwesomeAssertions, Microsoft.Testing.Extensions.TrxReport, Microsoft.Testing.Extensions.VSTestBridge, System.Memory, Mono.Cecil, Microsoft.NETCore.ILAsm, Microsoft.NETCore.ILDAsm, System.Resources.Extensions | net11.0 | no | NUnit test project of the decompiler engine: pretty, correctness, IL, PDB and type system tests over compiled test cases. |
| ICSharpCode.Decompiler | library | ICSharpCode.Decompiler | dotnet | ICSharpCode.Decompiler/ICSharpCode.Decompiler.csproj | ICSharpCode.Decompiler/packages.lock.json | csharp, xml | dotnet, nuget, Microsoft.Sbom.Targets, System.Collections.Immutable, System.Reflection.Metadata, Microsoft.SourceLink.GitHub, Microsoft.CodeAnalysis.NetAnalyzers, TunnelVisionLabs.ReferenceAssemblyAnnotator | netstandard2.0 | no | The decompiler engine used in ILSpy, a library that turns .NET assemblies into C# and IL. |
| ICSharpCode.ILSpyCmd.Tests | library | ICSharpCode.ILSpyCmd.Tests | dotnet | ICSharpCode.ILSpyCmd.Tests/ICSharpCode.ILSpyCmd.Tests.csproj | ICSharpCode.ILSpyCmd.Tests/packages.lock.json | csharp, xml | dotnet, nuget, Microsoft.CodeAnalysis.CSharp, NUnit, NUnit3TestAdapter, Microsoft.Testing.Extensions.TrxReport, Microsoft.Testing.Extensions.VSTestBridge | net11.0 | no | NUnit test project of the ilspycmd command line: argument parsing and the output of its options. |
| ICSharpCode.ILSpyCmd | cli | ICSharpCode.ILSpyCmd | dotnet | ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj | ICSharpCode.ILSpyCmd/packages.lock.json | csharp, xml | dotnet, nuget, McMaster.Extensions.Hosting.CommandLine, Microsoft.Extensions.Hosting, System.Security.Cryptography.Pkcs | net10.0 | yes | ilspycmd, the command-line decompiler packaged as a .NET tool on the ILSpy decompilation engine. |
| ICSharpCode.ILSpyX | library | ICSharpCode.ILSpyX | dotnet | ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj | ICSharpCode.ILSpyX/packages.lock.json | csharp, xml | dotnet, nuget, System.Composition.AttributedModel, System.Reflection.Metadata, System.Runtime.CompilerServices.Unsafe, Mono.Cecil, K4os.Compression.LZ4, Microsoft.SourceLink.GitHub, Microsoft.Sbom.Targets | net10.0 | no | Core cross-platform library shared by the ILSpy front ends: assembly lists, loaded assemblies, analyzers, search and PDB providers. |
| ILSpy.AddIn.VS2022 | plugin | ILSpy.AddIn.VS2022 | dotnet | ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj | ILSpy.AddIn.VS2022/packages.lock.json | csharp, xml | dotnet, nuget, Microsoft.VisualStudio.SDK, Microsoft.CodeAnalysis, Microsoft.CodeAnalysis.CSharp, Microsoft.VisualStudio.LanguageServices, Microsoft.VSSDK.BuildTools, Mono.Cecil, TunnelVisionLabs.ReferenceAssemblyAnnotator | net472 | no | Visual Studio 2022 extension (VSIX) that opens references, projects and code elements in ILSpy. |
| ILSpy.BamlDecompiler.Tests.Windows | library | ILSpy.BamlDecompiler.Tests.Windows | dotnet | ILSpy.BamlDecompiler.Tests.Windows/ILSpy.BamlDecompiler.Tests.Windows.csproj | ILSpy.BamlDecompiler.Tests.Windows/packages.lock.json | csharp, xml | dotnet, nuget, NUnit, NUnit3TestAdapter, AwesomeAssertions, Microsoft.Testing.Extensions.TrxReport, Microsoft.Testing.Extensions.VSTestBridge, coverlet.MTP | net11.0-windows | no | Windows-only NUnit test project that compiles WPF XAML fixtures to BAML and checks the BAML decompiler against them. |
| ILSpy.BamlDecompiler.Tests | library | ILSpy.BamlDecompiler.Tests | dotnet | ILSpy.BamlDecompiler.Tests/ILSpy.BamlDecompiler.Tests.csproj | ILSpy.BamlDecompiler.Tests/packages.lock.json | csharp, xml | dotnet, nuget, NUnit, NUnit3TestAdapter, AwesomeAssertions, Microsoft.Testing.Extensions.TrxReport, Microsoft.Testing.Extensions.VSTestBridge, coverlet.MTP | net11.0 | no | Cross-platform NUnit test project of the BAML decompiler. |
| ILSpy.Installer | cli | ILSpy.Installer | dotnet | ILSpy.Installer/ILSpy.Installer.csproj | ILSpy.Installer/packages.lock.json | csharp, xml | dotnet, nuget, WixSharp_wix4 | net472 | yes | WixSharp builder program that produces the ILSpy MSI installers from the published binaries; the project runs it as its post-build step. |
| ILSpy.ReadyToRun | plugin | ILSpy.ReadyToRun | dotnet | ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj | ILSpy.ReadyToRun/packages.lock.json | csharp, xml | dotnet, nuget, Avalonia, CommunityToolkit.Mvvm, Iced, ILCompiler.Reflection.ReadyToRun.Experimental, System.Reflection.Metadata, System.Runtime.CompilerServices.Unsafe | net10.0 | no | ILSpy plugin that adds a ReadyToRun language, disassembling the native code of ReadyToRun images. |
| ILSpy.Tests.Windows | library | ILSpy.Tests.Windows | dotnet | ILSpy.Tests.Windows/ILSpy.Tests.Windows.csproj | ILSpy.Tests.Windows/packages.lock.json | csharp, xml | dotnet, nuget, Avalonia, Avalonia.Headless.NUnit, Avalonia.Themes.Simple, NUnit, NUnit3TestAdapter, coverlet.MTP, Microsoft.Testing.Extensions.TrxReport, Microsoft.Testing.Extensions.VSTestBridge, AwesomeAssertions, NSubstitute, System.Resources.Extensions | net11.0-windows | no | Windows-only NUnit test project of the ILSpy app: native PDB dumping, process modules, GAC dialog and image lists. |
| ILSpy.Tests | library | ILSpy.Tests | dotnet | ILSpy.Tests/ILSpy.Tests.csproj | ILSpy.Tests/packages.lock.json | csharp, xml | dotnet, nuget, Avalonia, Avalonia.Headless.NUnit, Avalonia.Themes.Simple, NUnit, NUnit3TestAdapter, coverlet.MTP, Microsoft.Testing.Extensions.TrxReport, Microsoft.Testing.Extensions.VSTestBridge, AwesomeAssertions, NSubstitute | net11.0 | no | Headless Avalonia NUnit test project of the ILSpy desktop app. |
| ILSpy | desktop | ILSpy | dotnet | ILSpy/ILSpy.csproj | ILSpy/packages.lock.json | csharp, xml | dotnet, nuget, Avalonia, Avalonia.Desktop, Avalonia.Themes.Simple, Svg.Controls.Skia.Avalonia, AvaloniaUI.DiagnosticsSupport, Avalonia.AvaloniaEdit, AvaloniaEdit.TextMate, Xaml.Behaviors.Avalonia, Dock.Avalonia, Dock.Avalonia.Themes.Simple, Dock.Controls.Recycling, Dock.Model.Mvvm, ProDataGrid, CommunityToolkit.Mvvm, Microsoft.Extensions.DependencyInjection.Abstractions, System.Composition.AttributedModel, System.Composition.Hosting, System.Composition.TypedParts, System.Formats.Nrbf, McMaster.Extensions.CommandLineUtils, NuGet.Protocol, NuGet.Frameworks | net10.0 | yes | ILSpy, the cross-platform Avalonia desktop assembly browser and decompiler. |
| Generate | cli | TestFixtures.Resources | dotnet | TestFixtures.Resources/Generate.csproj |  | csharp, xml | dotnet, nuget, Magick.NET-Q8-AnyCPU | net10.0 | yes | One-shot console tool that writes the binary resource fixtures (images, icons, .resources) into TestFixtures.Resources/fixtures. |
| TestFixtures.Resources | library | TestFixtures.Resources | dotnet | TestFixtures.Resources/TestFixtures.Resources.csproj | TestFixtures.Resources/packages.lock.json | csharp, xml | dotnet, nuget | net10.0 | no | Fixture assembly that embeds sample resources of every kind for manual testing of ILSpy's resource nodes. |
| TestPlugin | plugin | TestPlugin | dotnet | TestPlugin/TestPlugin.csproj | TestPlugin/packages.lock.json | csharp, xml | dotnet, nuget, Avalonia, Avalonia.AvaloniaEdit, CommunityToolkit.Mvvm | net10.0 | no | Sample ILSpy plugin that exercises the plugin extension points: a language, menu commands, an options page and an about-page addition. |

## 7. Edges between modules

| kind | from | to | at |
| --- | --- | --- | --- |
| project-reference | ICSharpCode.BamlDecompiler | ICSharpCode.Decompiler | ICSharpCode.BamlDecompiler/ICSharpCode.BamlDecompiler.csproj:76 |
| project-reference | ICSharpCode.Decompiler.AotTest | ICSharpCode.Decompiler | ICSharpCode.Decompiler.AotTest/ICSharpCode.Decompiler.AotTest.csproj:42 |
| project-reference | ICSharpCode.Decompiler.PowerShell | ICSharpCode.Decompiler | ICSharpCode.Decompiler.PowerShell/ICSharpCode.Decompiler.PowerShell.csproj:21 |
| project-reference | ICSharpCode.Decompiler.Tests | ICSharpCode.ILSpyX | ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj:97 |
| project-reference | ICSharpCode.Decompiler.Tests | ICSharpCode.Decompiler | ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj:98 |
| project-reference | ICSharpCode.Decompiler | ICSharpCode.Decompiler.Generators | ICSharpCode.Decompiler/ICSharpCode.Decompiler.csproj:123 |
| project-reference | ICSharpCode.ILSpyCmd.Tests | ICSharpCode.ILSpyCmd | ICSharpCode.ILSpyCmd.Tests/ICSharpCode.ILSpyCmd.Tests.csproj:25 |
| project-reference | ICSharpCode.ILSpyCmd | ICSharpCode.ILSpyX | ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:95 |
| project-reference | ICSharpCode.ILSpyCmd | ICSharpCode.Decompiler | ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:96 |
| project-reference | ICSharpCode.ILSpyCmd | ICSharpCode.BamlDecompiler | ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:97 |
| project-reference | ICSharpCode.ILSpyX | ICSharpCode.Decompiler | ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj:109 |
| project-reference | ILSpy.BamlDecompiler.Tests.Windows | ICSharpCode.Decompiler.Tests | ILSpy.BamlDecompiler.Tests.Windows/ILSpy.BamlDecompiler.Tests.Windows.csproj:57 |
| project-reference | ILSpy.BamlDecompiler.Tests.Windows | ICSharpCode.BamlDecompiler | ILSpy.BamlDecompiler.Tests.Windows/ILSpy.BamlDecompiler.Tests.Windows.csproj:58 |
| project-reference | ILSpy.BamlDecompiler.Tests | ICSharpCode.BamlDecompiler | ILSpy.BamlDecompiler.Tests/ILSpy.BamlDecompiler.Tests.csproj:42 |
| project-reference | ILSpy.Installer | ICSharpCode.Decompiler | ILSpy.Installer/ILSpy.Installer.csproj:36 |
| project-reference | ILSpy.ReadyToRun | ILSpy | ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj:36 |
| project-reference | ILSpy.ReadyToRun | ICSharpCode.Decompiler | ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj:37 |
| project-reference | ILSpy.ReadyToRun | ICSharpCode.ILSpyX | ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj:38 |
| project-reference | ILSpy.Tests.Windows | ILSpy.Tests | ILSpy.Tests.Windows/ILSpy.Tests.Windows.csproj:55 |
| project-reference | ILSpy.Tests.Windows | ILSpy | ILSpy.Tests.Windows/ILSpy.Tests.Windows.csproj:56 |
| project-reference | ILSpy.Tests | ILSpy | ILSpy.Tests/ILSpy.Tests.csproj:45 |
| project-reference | ILSpy.Tests | TestPlugin | ILSpy.Tests/ILSpy.Tests.csproj:49 |
| project-reference | ILSpy | ICSharpCode.ILSpyX | ILSpy/ILSpy.csproj:128 |
| project-reference | ILSpy | ICSharpCode.Decompiler | ILSpy/ILSpy.csproj:129 |
| project-reference | ILSpy | ICSharpCode.BamlDecompiler | ILSpy/ILSpy.csproj:130 |
| project-reference | TestPlugin | ILSpy | TestPlugin/TestPlugin.csproj:10 |
| project-reference | TestPlugin | ICSharpCode.Decompiler | TestPlugin/TestPlugin.csproj:11 |

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Avalonia desktop runtime | servizio o API | ILSpy/Program.cs:52, ILSpy/App.axaml.cs:52 | avalonia |
| Github Actions | servizio o API | .github/workflows/build-ilspy.yml:30, .github/workflows/build-ilspy.yml:369 | github.actions |
| NuGet package index | servizio o API | ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs:36, .github/workflows/build-ilspy.yml:86 | nuget |

## 9. Entry points

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| ILSpy | Avalonia desktop startup | ILSpy/Program.cs::Main | ILSpy/Program.cs:34 |
| ICSharpCode.ILSpyCmd | CLI entry point | ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs::Main | ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs:98 |

### library

| module | symbol | at |
| --- | --- | --- |
| ICSharpCode.Decompiler | ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs::DecompileWholeModuleAsString | ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:1359 |
| ICSharpCode.BamlDecompiler | ICSharpCode.BamlDecompiler/XamlDecompiler.cs::XamlDecompiler | ICSharpCode.BamlDecompiler/XamlDecompiler.cs:39 |
| ICSharpCode.ILSpyX | ICSharpCode.ILSpyX/LoadedAssembly.cs::GetMetadataFileAsync | ICSharpCode.ILSpyX/LoadedAssembly.cs:210 |
| ILSpy.ReadyToRun | ILSpy.ReadyToRun/ReadyToRunLanguage.cs::DecompileAssembly | ILSpy.ReadyToRun/ReadyToRunLanguage.cs:131 |

### screen

| module | what | at |
| --- | --- | --- |
| ILSpy | Assembly browser and document workspace | ILSpy/Views/MainWindow.axaml |

### test

| module | at | runner |
| --- | --- | --- |
| ICSharpCode.Decompiler.Tests | ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs:52 | NUnit |
| ILSpy.Tests | ILSpy.Tests/Editor/DecompilerViewTests.cs:43 | NUnit |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | caller | at | operation |
| --- | --- | --- | --- | --- |
| desktop API | Avalonia desktop runtime | ILSpy/Program.cs:52 | ILSpy/Program.cs:52 | StartWithClassicDesktopLifetime |
| desktop API | Avalonia desktop runtime | ILSpy/App.axaml.cs:52 | ILSpy/App.axaml.cs:52 | Load Avalonia XAML |
| HTTP | NuGet package index | ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs:43 | ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs:43 | GET package index |
| build-time restore | NuGet package index | .github/workflows/build-ilspy.yml:86 | .github/workflows/build-ilspy.yml:86 | Restore NuGet packages |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| local settings XML | filesystem | ICSharpCode.ILSpyX/Settings/ILSpySettings.cs:56 | ICSharpCode.ILSpyX/Settings/ILSpySettings.cs:77 | ICSharpCode.ILSpyX/Settings/ILSpySettings.cs:140 |
| local assemblies | filesystem |  | ICSharpCode.ILSpyX/LoadedAssembly.cs:485, ICSharpCode.ILSpyCmd/InputFileLoader.cs:94 |  |
| local exported project | filesystem |  |  | ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs:314, ICSharpCode.ILSpyCmd/BamlAwareWholeProjectDecompiler.cs:86 |

## 13. Configuration

| what | at |
| --- | --- |
| SDK selection | global.json:3 |
| Microsoft.Testing.Platform test runner | global.json:8 |
| Central NuGet versions | Directory.Packages.props:3 |
| Generate and honor per-project NuGet locks | Directory.Build.props:26 |
| Desktop and UI-test solution filter | ILSpy.Desktop.slnf |
| CLI and PowerShell build filter | ILSpy.XPlat.slnf |
| Assembly test fixture checkout | .gitmodules:2 |
| CoreCLR fallback launch profile | .vscode/launch.json:20 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | whole_system | from_docs | also_in | needs | shell | env | surface | before | launcher | targets | runner | scope | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | git, submodule, update, --init, --recursive | project | dichiarato | README.md:48 | git submodule update --init --recursive | Fetches the fixture submodule used by some tests. | not measured | yes | yes | README.md:72 |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | pwsh, -File, ./restore.ps1 | project | dichiarato | restore.ps1:2 | Restore all NuGet packages | Restores NuGet packages for the checked-in solution. | not measured | yes |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}, {"name": "PowerShell", "at": "README.md:70"}]}` |  |  |  |  |  |  |  |  |  |
| prepares | ICSharpCode.ILSpyCmd |  | . | dotnet, tool, install, --global, ilspycmd | project | dichiarato | ICSharpCode.ILSpyCmd/README.md:6 | dotnet tool install --global ilspycmd | Installs the published CLI tool. | not measured |  | yes |  | `{"tools": [{"name": ".NET SDK 10.0.100 or newer for tool installation", "at": "ICSharpCode.ILSpyCmd/README.md:18"}]}` |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | dotnet, restore, ILSpy.slnx, /p:RestoreEnablePackagePruning=false, /p:Configuration=${{ matrix.configuration }}, /p:Platform=$env:BuildPlatform | ci | dichiarato | .github/workflows/build-ilspy.yml:86 | dotnet restore ILSpy.slnx | Restores Windows main solution packages for the CI configuration. | not measured | yes |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` | yes | `{"BuildPlatform": "Any CPU"}` |  |  |  |  |  |  |  |
| prepares |  |  | . | dotnet, restore, ILSpy.Desktop.slnf, /p:RestoreEnablePackagePruning=false, /p:Configuration=Release, /p:Platform=Any CPU | ci | dichiarato | .github/workflows/build-ilspy.yml:354 | dotnet restore ILSpy.Desktop.slnf | Restores the cross-platform desktop selection. | not measured | yes |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | pwsh, -File, ./build.ps1 | project | dichiarato | build.ps1:3 | ./build.ps1 | Builds the full solution in Debug unless an alternate configuration is passed. | not measured | yes |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}, {"name": "PowerShell", "at": "README.md:70"}]}` |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | dotnet, build, ILSpy.Desktop.slnf | project | dichiarato | README.md:73 | dotnet build ILSpy.Desktop.slnf | Builds the Avalonia desktop-and-tests solution filter. | not measured | yes | yes |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | dotnet, build, ILSpy.XPlat.slnf | project | dichiarato | README.md:74 | dotnet build ILSpy.XPlat.slnf | Builds the cross-platform selection with the CLI tool and PowerShell cmdlets. | not measured | yes | yes |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  |  |  |  |  |  |  |
| starts | ILSpy | Avalonia desktop window | . | dotnet, run, --project, ILSpy | project | dichiarato | README.md:73 | dotnet run --project ILSpy | Launches the Avalonia assembly browser. | not measured |  | yes |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  | desktop | `[{"root": ".", "argv": ["dotnet", "build", "ILSpy.Desktop.slnf"], "declared_in": "README.md:73"}]` |  |  |  |  |  |
| starts | ICSharpCode.ILSpyCmd |  | . | ilspycmd, sample.dll | project | dichiarato | ICSharpCode.ILSpyCmd/README.md:115 | ilspycmd sample.dll | Prints C# decompilation of the supplied local assembly. sample.dll is a documentation example argument. | not measured |  | yes |  |  |  |  |  | `[{"root": ".", "argv": ["dotnet", "tool", "install", "--global", "ilspycmd"], "declared_in": "ICSharpCode.ILSpyCmd/README.md:6"}]` |  |  |  |  |  |
| starts | ICSharpCode.ILSpyCmd |  | . | ilspycmd, -p, -o, c:\decompiled, sample.dll | project | dichiarato | ICSharpCode.ILSpyCmd/README.md:121 | ilspycmd -p -o c:\decompiled sample.dll | Exports the supplied local assembly into the chosen directory as a C# project. | not measured |  | yes |  |  |  |  |  | `[{"root": ".", "argv": ["dotnet", "tool", "install", "--global", "ilspycmd"], "declared_in": "ICSharpCode.ILSpyCmd/README.md:6"}]` |  |  |  |  |  |
| debug | ILSpy | Avalonia desktop window | . |  | project | dichiarato | .vscode/launch.json:8 | .NET Core Debugger (launch) | Launches the active desktop target under VS Code CoreCLR and DotRush. | not measured |  |  |  | `{"tools": [{"name": "VS Code with DotRush and CoreCLR debugger", "at": ".vscode/launch.json:11"}]}` |  |  | desktop |  | `{"tool": "vscode", "profile": ".NET Core Debugger (launch)", "args": ["--newinstance"]}` |  |  |  |  |
| debug | ILSpy | Avalonia desktop window | . |  | project | dichiarato | .vscode/launch.json:20 | ILSpy (no dotrush) | Builds and launches the ILSpy desktop target using the VS Code fallback profile. | not measured |  |  |  | `{"tools": [{"name": "VS Code CoreCLR debugger", "at": ".vscode/launch.json:21"}]}` |  |  | desktop | `[{"root": ".", "argv": ["dotnet", "build", "/property:GenerateFullPaths=true", "/t:build", "/consoleloggerparameters:NoSummary", "ILSpy/ILSpy.csproj"], "declared_in": ".vscode/tasks.json:17"}]` | `{"tool": "vscode", "profile": "ILSpy (no dotrush)", "args": ["--newinstance"]}` |  |  |  |  |
| debug | ILSpy |  | . |  | project | dichiarato | .vscode/launch.json:31 | .NET Core Debugger (attach) | Attaches the configured VS Code CoreCLR debugger to a process chosen with DotRush. | not measured |  |  |  |  |  |  | desktop |  | `{"tool": "vscode", "profile": ".NET Core Debugger (attach)", "action": "attach"}` |  |  |  |  |
| debug | ICSharpCode.ILSpyCmd |  | . |  | project | dichiarato | ICSharpCode.ILSpyCmd/Properties/launchSettings.json:7 | print help | CLI debug profile launches ilspycmd with the help flag. | not measured |  |  |  |  |  |  |  |  | `{"tool": "dotnet", "profile": "print help", "args": ["--help"]}` |  |  |  |  |
| builds |  |  | . | dotnet, build, -mt, ILSpy.slnx, --no-restore, -c, ${{ matrix.configuration }}, /p:Platform=$env:BuildPlatform | ci | dichiarato | .github/workflows/build-ilspy.yml:93 | dotnet build -mt ILSpy.slnx --no-restore | Builds the full solution across the Windows CI configurations. | not measured | yes |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` | yes | `{"BuildPlatform": "Any CPU"}` |  | `[{"root": ".", "argv": ["dotnet", "restore", "ILSpy.slnx", "/p:RestoreEnablePackagePruning=false", "/p:Configuration=${{ matrix.configuration }}", "/p:Platform=$env:BuildPlatform"], "declared_in": ".github/workflows/build-ilspy.yml:86", "shell": true}]` |  | ICSharpCode.BamlDecompiler, ICSharpCode.Decompiler.Generators, ICSharpCode.Decompiler.PowerShell, ICSharpCode.Decompiler.TestRunner, ICSharpCode.Decompiler.Tests, ICSharpCode.Decompiler, ICSharpCode.ILSpyCmd.Tests, ICSharpCode.ILSpyCmd, ICSharpCode.ILSpyX, ILSpy.BamlDecompiler.Tests.Windows, ILSpy.BamlDecompiler.Tests, ILSpy.ReadyToRun, ILSpy.Tests.Windows, ILSpy.Tests, ILSpy, TestPlugin |  |  |  |
| builds |  |  | . | dotnet, build, ILSpy.Desktop.slnf, --no-restore, -c, Release, /p:Platform=Any CPU, /m | ci | dichiarato | .github/workflows/build-ilspy.yml:361 | dotnet build ILSpy.Desktop.slnf --no-restore | Builds the filtered desktop solution in Release. | not measured | yes |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  | `[{"root": ".", "argv": ["dotnet", "restore", "ILSpy.Desktop.slnf", "/p:RestoreEnablePackagePruning=false", "/p:Configuration=Release", "/p:Platform=Any CPU"], "declared_in": ".github/workflows/build-ilspy.yml:354"}]` |  |  |  |  |  |
| builds | ILSpy.AddIn.VS2022 |  | . | dotnet, build, ILSpy.VSExtensions.slnx, -c, Release | ci | dichiarato | .github/workflows/build-ilspy.yml:191 | dotnet build ILSpy.VSExtensions.slnx | Builds the Visual Studio extension solution in its Windows release job. | not measured |  |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}, {"name": "Visual Studio extension development workload", "at": "README.md:51"}]}` |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | pwsh, -File, ./publish.ps1, -Configuration, ${{ matrix.configuration }} | ci | dichiarato | .github/workflows/build-ilspy.yml:148 | publish.ps1 -Configuration | Publishes the Windows desktop build variants. | not measured | yes |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}, {"name": "PowerShell", "at": "README.md:70"}]}` | yes |  |  | `[{"root": ".", "argv": ["dotnet", "restore", "ILSpy.slnx", "/p:RestoreEnablePackagePruning=false", "/p:Configuration=${{ matrix.configuration }}", "/p:Platform=$env:BuildPlatform"], "declared_in": ".github/workflows/build-ilspy.yml:86", "shell": true}, {"root": ".", "argv": ["dotnet", "build", "-mt", "ILSpy.slnx", "--no-restore", "-c", "${{ matrix.configuration }}", "/p:Platform=$env:BuildPlatform"], "declared_in": ".github/workflows/build-ilspy.yml:93", "shell": true}]` |  |  |  |  |  |
| tests |  |  | . | dotnet, test, --solution, ILSpy.slnx, --configuration, ${{ matrix.configuration }}, --no-build, --report-trx, --results-directory, test-results/${{ matrix.configuration }} | ci | dichiarato | .github/workflows/build-ilspy.yml:110 | dotnet test --solution ILSpy.slnx | Runs the main solution test executables in Windows CI. | not measured | yes |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` | yes | `{"DOTNET_gcServer": "0"}` |  | `[{"root": ".", "argv": ["git", "submodule", "update", "--init", "--recursive"], "declared_in": "README.md:48"}, {"root": ".", "argv": ["dotnet", "restore", "ILSpy.slnx", "/p:RestoreEnablePackagePruning=false", "/p:Configuration=${{ matrix.configuration }}", "/p:Platform=$env:BuildPlatform"], "declared_in": ".github/workflows/build-ilspy.yml:86", "shell": true}, {"root": ".", "argv": ["dotnet", "build", "-mt", "ILSpy.slnx", "--no-restore", "-c", "${{ matrix.configuration }}", "/p:Platform=$env:BuildPlatform"], "declared_in": ".github/workflows/build-ilspy.yml:93", "shell": true}]` |  | ICSharpCode.Decompiler.Tests, ICSharpCode.ILSpyCmd.Tests, ILSpy.BamlDecompiler.Tests.Windows, ILSpy.BamlDecompiler.Tests, ILSpy.Tests.Windows, ILSpy.Tests | Microsoft.Testing.Platform/NUnit | integration |  |
| tests | ILSpy.Tests |  | . | pwsh, -File, ./runuitests.ps1 | project | dichiarato | runuitests.ps1:8 | ./runuitests.ps1 | Runs the headless Avalonia tests in four Debug shards by default. | not measured |  |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}, {"name": "PowerShell", "at": "README.md:70"}]}` |  |  | desktop | `[{"root": ".", "argv": ["pwsh", "-File", "./restore.ps1"], "declared_in": "restore.ps1:2"}, {"root": ".", "argv": ["pwsh", "-File", "./build.ps1"], "declared_in": "build.ps1:3"}]` |  |  | Microsoft.Testing.Platform/NUnit | ui |  |
| tests | ILSpy.Tests |  | . | pwsh, -File, ./runuitests.ps1, -Shards, 2, -Configuration, Release, -ResultsDirectory, test-results | ci | dichiarato | .github/workflows/build-ilspy.yml:369 | ./runuitests.ps1 -Shards 2 | Runs the headless Avalonia test fixtures in two concurrent CI test hosts. | not measured |  |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}, {"name": "PowerShell", "at": "README.md:70"}]}` |  |  | desktop | `[{"root": ".", "argv": ["git", "submodule", "update", "--init", "--recursive"], "declared_in": "README.md:48"}, {"root": ".", "argv": ["dotnet", "restore", "ILSpy.Desktop.slnf", "/p:RestoreEnablePackagePruning=false", "/p:Configuration=Release", "/p:Platform=Any CPU"], "declared_in": ".github/workflows/build-ilspy.yml:354"}, {"root": ".", "argv": ["dotnet", "build", "ILSpy.Desktop.slnf", "--no-restore", "-c", "Release", "/p:Platform=Any CPU", "/m"], "declared_in": ".github/workflows/build-ilspy.yml:361"}]` |  |  | Microsoft.Testing.Platform/NUnit | ui |  |
| tests | ICSharpCode.Decompiler.Tests |  | . | dotnet, test, --project, ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj, --configuration, Release, --no-build, --report-trx, --results-directory, test-results | ci | dichiarato | .github/workflows/build-ilspy.yml:375 | dotnet test --project | Runs the decompiler tests on the filtered release build. | not measured |  |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  | `[{"root": ".", "argv": ["git", "submodule", "update", "--init", "--recursive"], "declared_in": "README.md:48"}, {"root": ".", "argv": ["dotnet", "restore", "ILSpy.Desktop.slnf", "/p:RestoreEnablePackagePruning=false", "/p:Configuration=Release", "/p:Platform=Any CPU"], "declared_in": ".github/workflows/build-ilspy.yml:354"}, {"root": ".", "argv": ["dotnet", "build", "ILSpy.Desktop.slnf", "--no-restore", "-c", "Release", "/p:Platform=Any CPU", "/m"], "declared_in": ".github/workflows/build-ilspy.yml:361"}]` |  |  | Microsoft.Testing.Platform/NUnit | integration | The platform job excludes this test step on macOS. |
| tests | ICSharpCode.ILSpyCmd.Tests |  | . | dotnet, test, --project, ICSharpCode.ILSpyCmd.Tests/ICSharpCode.ILSpyCmd.Tests.csproj, --configuration, Release, --no-build, --report-trx, --results-directory, test-results | ci | dichiarato | .github/workflows/build-ilspy.yml:382 | dotnet test --project | Runs the ilspycmd tests on the filtered release build. | not measured |  |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  | `[{"root": ".", "argv": ["git", "submodule", "update", "--init", "--recursive"], "declared_in": "README.md:48"}, {"root": ".", "argv": ["dotnet", "restore", "ILSpy.Desktop.slnf", "/p:RestoreEnablePackagePruning=false", "/p:Configuration=Release", "/p:Platform=Any CPU"], "declared_in": ".github/workflows/build-ilspy.yml:354"}, {"root": ".", "argv": ["dotnet", "build", "ILSpy.Desktop.slnf", "--no-restore", "-c", "Release", "/p:Platform=Any CPU", "/m"], "declared_in": ".github/workflows/build-ilspy.yml:361"}]` |  |  | Microsoft.Testing.Platform/NUnit | integration |  |
| tests | ILSpy.BamlDecompiler.Tests |  | . | dotnet, test, --project, ILSpy.BamlDecompiler.Tests/ILSpy.BamlDecompiler.Tests.csproj, --configuration, Release, --no-build, --report-trx, --results-directory, test-results | ci | dichiarato | .github/workflows/build-ilspy.yml:389 | dotnet test --project | Runs the BAML decompiler tests on the filtered release build. | not measured |  |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  | `[{"root": ".", "argv": ["git", "submodule", "update", "--init", "--recursive"], "declared_in": "README.md:48"}, {"root": ".", "argv": ["dotnet", "restore", "ILSpy.Desktop.slnf", "/p:RestoreEnablePackagePruning=false", "/p:Configuration=Release", "/p:Platform=Any CPU"], "declared_in": ".github/workflows/build-ilspy.yml:354"}, {"root": ".", "argv": ["dotnet", "build", "ILSpy.Desktop.slnf", "--no-restore", "-c", "Release", "/p:Platform=Any CPU", "/m"], "declared_in": ".github/workflows/build-ilspy.yml:361"}]` |  |  | Microsoft.Testing.Platform/NUnit | integration |  |
| prepares |  |  | . | dotnet, restore, ILSpy.XPlat.slnf, -p:RestoreEnablePackagePruning=false | ci | dichiarato | .github/workflows/build-frontends.yml:38 | dotnet restore ILSpy.XPlat.slnf | Restores the CLI and PowerShell filter before the cross-platform build. | not measured | yes |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | dotnet, msbuild, -mt, ILSpy.XPlat.slnf, -p:Configuration=Debug, -bl:Debug.binlog | ci | dichiarato | .github/workflows/build-frontends.yml:41 | dotnet msbuild | Builds the cross-platform frontends in Debug and writes an MSBuild log. | not measured | yes |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  | `[{"root": ".", "argv": ["dotnet", "restore", "ILSpy.XPlat.slnf", "-p:RestoreEnablePackagePruning=false"], "declared_in": ".github/workflows/build-frontends.yml:38"}]` |  |  |  |  |  |
| builds |  |  | . | dotnet, msbuild, -mt, ILSpy.XPlat.slnf, -p:Configuration=Release, -bl:Release.binlog | ci | dichiarato | .github/workflows/build-frontends.yml:44 | dotnet msbuild | Builds the cross-platform frontends in Release and writes an MSBuild log. | not measured | yes |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  | `[{"root": ".", "argv": ["dotnet", "restore", "ILSpy.XPlat.slnf", "-p:RestoreEnablePackagePruning=false"], "declared_in": ".github/workflows/build-frontends.yml:38"}]` |  |  |  |  |  |
| builds | ICSharpCode.Decompiler |  | . | dotnet, pack, ICSharpCode.Decompiler, --no-restore | ci | dichiarato | .github/workflows/build-ilspy.yml:178 | dotnet pack ICSharpCode.Decompiler --no-restore | Packs the library and generates its software bill of materials in Windows release CI. | not measured |  |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  | `{"DOTNET_CLI_USE_MSBUILD_SERVER": "false"}` |  |  |  |  |  |  |  |
| builds | ICSharpCode.BamlDecompiler |  | . | dotnet, pack, ICSharpCode.BamlDecompiler, --no-restore | ci | dichiarato | .github/workflows/build-ilspy.yml:179 | dotnet pack ICSharpCode.BamlDecompiler --no-restore | Packs the library and generates its software bill of materials in Windows release CI. | not measured |  |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  | `{"DOTNET_CLI_USE_MSBUILD_SERVER": "false"}` |  |  |  |  |  |  |  |
| builds | ICSharpCode.ILSpyX |  | . | dotnet, pack, ICSharpCode.ILSpyX, --no-restore | ci | dichiarato | .github/workflows/build-ilspy.yml:180 | dotnet pack ICSharpCode.ILSpyX --no-restore | Packs the library and generates its software bill of materials in Windows release CI. | not measured |  |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  | `{"DOTNET_CLI_USE_MSBUILD_SERVER": "false"}` |  |  |  |  |  |  |  |
| prepares |  |  | . | dotnet, msbuild, ILSpy.Installer.slnx, /t:Restore, /p:Configuration=Release, /p:Platform=Any CPU | ci | dichiarato | .github/workflows/build-ilspy.yml:185 | dotnet msbuild ILSpy.Installer.slnx /t:Restore | Restores the Windows installer solution. | not measured | yes |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}, {"name": "WiX Toolset 6.0.2", "at": ".github/workflows/build-ilspy.yml:73"}]}` |  |  |  | `[{"root": ".", "argv": ["dotnet", "tool", "install", "--global", "wix", "--version", "6.0.2"], "declared_in": ".github/workflows/build-ilspy.yml:73"}, {"root": ".", "argv": ["wix.exe", "extension", "add", "-g", "WixToolset.UI.wixext/6.0.2"], "declared_in": ".github/workflows/build-ilspy.yml:76"}]` |  |  |  |  |  |
| builds |  |  | . | dotnet, msbuild, ILSpy.Installer.slnx, /p:Configuration=Release, /p:Platform=Any CPU | ci | dichiarato | .github/workflows/build-ilspy.yml:186 | dotnet msbuild ILSpy.Installer.slnx | Builds the framework-dependent x64 installer in Windows release CI. | not measured | yes |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}, {"name": "WiX Toolset 6.0.2", "at": ".github/workflows/build-ilspy.yml:73"}]}` |  |  |  | `[{"root": ".", "argv": ["dotnet", "msbuild", "ILSpy.Installer.slnx", "/t:Restore", "/p:Configuration=Release", "/p:Platform=Any CPU"], "declared_in": ".github/workflows/build-ilspy.yml:185"}]` |  | ILSpy.Installer, ICSharpCode.Decompiler |  |  |  |
| builds |  |  | . | dotnet, msbuild, ILSpy.Installer.slnx, /p:Configuration=Release, /p:Platform=Any CPU, /p:PlatformForInstaller=ARM64 | ci | dichiarato | .github/workflows/build-ilspy.yml:187 | dotnet msbuild ILSpy.Installer.slnx | Builds the framework-dependent ARM64 installer in Windows release CI. | not measured | yes |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}, {"name": "WiX Toolset 6.0.2", "at": ".github/workflows/build-ilspy.yml:73"}]}` |  |  |  | `[{"root": ".", "argv": ["dotnet", "msbuild", "ILSpy.Installer.slnx", "/t:Restore", "/p:Configuration=Release", "/p:Platform=Any CPU"], "declared_in": ".github/workflows/build-ilspy.yml:185"}]` |  | ILSpy.Installer, ICSharpCode.Decompiler |  |  |  |
| builds | ILSpy |  | . | pwsh, -File, ./publish.ps1, -Configuration, Release, -Platform, ${{ matrix.platform }} | ci | dichiarato | .github/workflows/build-ilspy.yml:417 | ./publish.ps1 -Configuration Release -Platform | Publishes the self-contained desktop application for the job platform. | not measured |  |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}, {"name": "PowerShell", "at": "README.md:70"}]}` | yes |  |  |  |  |  |  |  |  |
| builds | ICSharpCode.ILSpyCmd |  | . | dotnet, pack, ICSharpCode.ILSpyCmd, -c, Release, -r, ${{ matrix.rid }}, -p:IlspyCmdRidPackages=true, -p:RestoreEnablePackagePruning=false, -o, ridpackages | ci | dichiarato | .github/workflows/build-ilspy.yml:514 | dotnet pack ICSharpCode.ILSpyCmd -c Release -r | Packs the Native AOT CLI for the job runtime identifier. | not measured |  |  | .github/workflows/build-ilspy.yml:515, .github/workflows/build-ilspy.yml:516 | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` | yes |  |  |  |  |  |  |  |  |
| builds | ICSharpCode.ILSpyCmd |  | . | dotnet, pack, ICSharpCode.ILSpyCmd, -c, Release, -p:IlspyCmdRidPackages=true, -p:RestoreEnablePackagePruning=false, -o, ridpackages | ci | dichiarato | .github/workflows/build-ilspy.yml:521 | dotnet pack ICSharpCode.ILSpyCmd -c Release | Packs the CLI pointer package in the win-x64 job. | not measured |  |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  |  |  |  |  |  |  |
| builds | ICSharpCode.ILSpyCmd |  | . | dotnet, pack, ICSharpCode.ILSpyCmd, -c, Release, -r, any, -p:IlspyCmdRidPackages=true, -p:RestoreEnablePackagePruning=false, -o, ridpackages | ci | dichiarato | .github/workflows/build-ilspy.yml:522 | dotnet pack ICSharpCode.ILSpyCmd -c Release -r any | Packs the framework-dependent CLI fallback in the win-x64 job. | not measured |  |  |  | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  |  |  |  |  |  |  |
| tests | ICSharpCode.ILSpyCmd |  | . |  | ci | dichiarato | .github/workflows/build-ilspy.yml:524 | Smoke test the native binary | Checks the version and project and diagram exports against the built decompiler library. | not measured |  |  | .github/workflows/build-ilspy.yml:532, .github/workflows/build-ilspy.yml:533, .github/workflows/build-ilspy.yml:536 | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}, {"name": "PowerShell", "at": "README.md:70"}]}` |  |  |  | `[{"root": ".", "argv": ["dotnet", "pack", "ICSharpCode.ILSpyCmd", "-c", "Release", "-r", "${{ matrix.rid }}", "-p:IlspyCmdRidPackages=true", "-p:RestoreEnablePackagePruning=false", "-o", "ridpackages"], "declared_in": ".github/workflows/build-ilspy.yml:514"}]` | `{"tool": "GitHub Actions", "type": "Smoke test the native binary"}` |  | PowerShell | integration |  |
| tests | ICSharpCode.ILSpyCmd |  | . |  | ci | dichiarato | .github/workflows/build-ilspy.yml:539 | Install through the pointer package | Installs the CLI from the job-local package source and checks the installed shim version. | not measured |  |  | .github/workflows/build-ilspy.yml:547, .github/workflows/build-ilspy.yml:549 | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}, {"name": "PowerShell", "at": "README.md:70"}]}` |  |  |  | `[{"root": ".", "argv": ["dotnet", "pack", "ICSharpCode.ILSpyCmd", "-c", "Release", "-p:IlspyCmdRidPackages=true", "-p:RestoreEnablePackagePruning=false", "-o", "ridpackages"], "declared_in": ".github/workflows/build-ilspy.yml:521"}, {"root": ".", "argv": ["dotnet", "pack", "ICSharpCode.ILSpyCmd", "-c", "Release", "-r", "any", "-p:IlspyCmdRidPackages=true", "-p:RestoreEnablePackagePruning=false", "-o", "ridpackages"], "declared_in": ".github/workflows/build-ilspy.yml:522"}]` | `{"tool": "GitHub Actions", "type": "Install through the pointer package"}` |  | PowerShell | integration |  |
| builds | ICSharpCode.Decompiler.AotTest |  | . | dotnet, publish, ICSharpCode.Decompiler.AotTest, -c, Release, -r, linux-x64, -p:RestoreEnablePackagePruning=false, -o, aotgate/native | ci | dichiarato | .github/workflows/build-ilspy.yml:601 | dotnet publish ICSharpCode.Decompiler.AotTest | Publishes the Linux Native AOT test app with the decompiler library rooted. | not measured |  |  | .github/workflows/build-ilspy.yml:602 | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  |  |  |  |  |  |  |
| builds | ICSharpCode.Decompiler.AotTest |  | . | dotnet, publish, ICSharpCode.Decompiler.AotTest, -c, Release, -r, linux-x64, -p:RootDecompiler=false, -p:RestoreEnablePackagePruning=false, -o, aotgate/native-trimmed | ci | dichiarato | .github/workflows/build-ilspy.yml:606 | dotnet publish ICSharpCode.Decompiler.AotTest | Publishes the Linux Native AOT test app with decompiler trimming enabled. | not measured |  |  | .github/workflows/build-ilspy.yml:607 | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  |  |  |  |  |  |  |
| builds | ICSharpCode.Decompiler.AotTest |  | . | dotnet, build, ICSharpCode.Decompiler.AotTest, -c, Release, -p:PublishAot=false, -p:InvariantGlobalization=false, -p:RestoreEnablePackagePruning=false, -o, aotgate/managed | ci | dichiarato | .github/workflows/build-ilspy.yml:614 | dotnet build ICSharpCode.Decompiler.AotTest | Builds the managed reference app for the Native AOT output comparison. | not measured |  |  | .github/workflows/build-ilspy.yml:615 | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}]}` |  |  |  |  |  |  |  |  |  |
| tests | ICSharpCode.Decompiler.AotTest |  | . |  | ci | dichiarato | .github/workflows/build-ilspy.yml:617 | Compare native and managed output | Compares hashes of decompiled output across the managed, rooted Native AOT and trimmed Native AOT test apps. | not measured |  |  | .github/workflows/build-ilspy.yml:625, .github/workflows/build-ilspy.yml:638, .github/workflows/build-ilspy.yml:639 | `{"tools": [{"name": ".NET 11 SDK", "at": "global.json:3"}, {"name": "PowerShell", "at": "README.md:70"}]}` |  |  |  | `[{"root": ".", "argv": ["dotnet", "publish", "ICSharpCode.Decompiler.AotTest", "-c", "Release", "-r", "linux-x64", "-p:RestoreEnablePackagePruning=false", "-o", "aotgate/native"], "declared_in": ".github/workflows/build-ilspy.yml:601"}, {"root": ".", "argv": ["dotnet", "publish", "ICSharpCode.Decompiler.AotTest", "-c", "Release", "-r", "linux-x64", "-p:RootDecompiler=false", "-p:RestoreEnablePackagePruning=false", "-o", "aotgate/native-trimmed"], "declared_in": ".github/workflows/build-ilspy.yml:606"}, {"root": ".", "argv": ["dotnet", "build", "ICSharpCode.Decompiler.AotTest", "-c", "Release", "-p:PublishAot=false", "-p:InvariantGlobalization=false", "-p:RestoreEnablePackagePruning=false", "-o", "aotgate/managed"], "declared_in": ".github/workflows/build-ilspy.yml:614"}]` | `{"tool": "GitHub Actions", "type": "Compare native and managed output"}` |  | PowerShell | integration |  |
| starts | ICSharpCode.Decompiler.AotTest |  | . | aotgate/managed/ICSharpCode.Decompiler.AotTest, aotgate/managed/ICSharpCode.Decompiler.dll, managed.cs | project | dichiarato | ICSharpCode.Decompiler.AotTest/README.md:29 | aotgate/managed/ICSharpCode.Decompiler.AotTest aotgate/managed/ICSharpCode.Decompiler.dll managed.cs | Runs the managed build of the gate program on the decompiler assembly and writes the decompiled C# to managed.cs. | not measured |  | yes |  |  |  |  |  | `[{"root": ".", "argv": ["dotnet", "build", "ICSharpCode.Decompiler.AotTest", "-c", "Release", "-p:PublishAot=false", "-p:InvariantGlobalization=false", "-p:RestoreEnablePackagePruning=false", "-o", "aotgate/managed"], "declared_in": "ICSharpCode.Decompiler.AotTest/README.md:27"}]` |  |  |  |  |  |
| starts | ICSharpCode.Decompiler.TestRunner |  | ICSharpCode.Decompiler.TestRunner | dotnet, run | convention | dichiarato | ICSharpCode.Decompiler.TestRunner/ICSharpCode.Decompiler.TestRunner.csproj:4 | <OutputType>Exe</OutputType> | Runs the test host from source. | not measured |  |  |  |  |  |  |  |  |  |  |  |  | Main loads the assembly whose path is its first argument (Program.cs:34); the decompiler tests start it with one. |
| starts | Generate |  | TestFixtures.Resources | dotnet, run, --project, Generate.csproj | project | dichiarato | TestFixtures.Resources/Generate.cs:21 | dotnet run --project Generate.csproj | Runs the generator that rewrites the binary fixture files under fixtures/. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | TestFixtures.Resources |  | TestFixtures.Resources | dotnet, build, TestFixtures.Resources.csproj | convention | dichiarato | TestFixtures.Resources/TestFixtures.Resources.csproj:4 | <AssemblyName>TestFixtures.Resources</AssemblyName> | Compiles the fixture assembly with its embedded resources. | not measured |  |  |  |  |  |  |  |  |  |  |  |  | The folder holds two project files (Generate.csproj beside it), so the project is named; it is in no solution. |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | units | secret | required | used_for | read_in | default_in |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BuildPlatform | The Windows workflow sets the MSBuild platform to Any CPU. | ILSpy | no | no | prepares, builds | .github/workflows/build-ilspy.yml:89, .github/workflows/build-ilspy.yml:95 | .github/workflows/build-ilspy.yml:36 |
| DOTNET_gcServer | CI overrides the test host garbage collector setting for concurrent solution tests. | ILSpy.Tests, ICSharpCode.Decompiler.Tests | no | no | tests | .github/workflows/build-ilspy.yml:108 |  |
| DOTNET_CLI_USE_MSBUILD_SERVER | CI disables the persistent MSBuild server for the library pack steps. | ICSharpCode.Decompiler, ICSharpCode.BamlDecompiler, ICSharpCode.ILSpyX | no | no | builds | .github/workflows/build-ilspy.yml:176 |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| External test fixture submodule | ILSpy-tests supplies additional assemblies for some tests. This review uses the pinned application checkout. |
| Complete transformation inventory | The mapped flows show metadata loading, C# output and representative XAML export rather than each compiler transform. |
| Packaged artifacts and released platform tools | The build and install declarations are recorded statically. Runtime availability varies with target operating system and .NET runtime. |

### Of the graph

| what | why |
| --- | --- |
| No hosted HTTP routes for the decompiler. | The application is a desktop and command-line tool operating on local files. The CLI has an optional outbound NuGet version check. |
| Source checkouts of external fixtures. | The pinned test gitlink is present without its tracked file contents in this checkout. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| ICSharpCode.Decompiler | The decompiler library has no standalone app target. | The Avalonia desktop project, CLI tool and PowerShell module expose the shared libraries. | not_started |
| ILSpy | Browsing a local assembly does not need an account. | The mapped desktop and command-line flows take a local file. | no_login |
| ICSharpCode.Decompiler.Tests | Some tests use separate checkout fixtures. | The repository references ILSpy-tests by gitlink. | outside_repository |
|  | Release uploads and signing are workflow operations. | Packaging records describe the artifacts built by CI. Hosted release publishing takes place in separate workflow steps. | other_kind |
| ILSpy | No tests inside the ILSpy project. | No test file under ILSpy; the app's tests are the separate projects ILSpy.Tests and ILSpy.Tests.Windows, which have their own commands. | no_tests |
| ICSharpCode.Decompiler.TestRunner | No tests of the test host. | ICSharpCode.Decompiler.TestRunner holds only Program.cs, no test file; the decompiler tests launch it as their out-of-process host. | no_tests |
| Generate | No tests of the fixture generator. | TestFixtures.Resources holds Generate.cs and fixtures only, no test file, and the project is in no solution. | no_tests |
| ILSpy.Installer | No start of the installer builder on its own. | The builder runs as the project's post-build step (ILSpy.Installer.csproj:32) when the installer solution is built; no file starts it separately. | not_started |
| ILSpy.Installer | No tests of the installer builder. | ILSpy.Installer holds setup.cs and AppPackage.cs only, and no test project references it. | no_tests |
