# WinUI Gallery (`winui-gallery`)

Written by `python tests/references/case_pages.py` from the references in `examples/winui-gallery/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/microsoft/WinUI-Gallery |
| commit | 6da9e3ab57e4bdfd00082d47b151ac96b5d7ce9a |
| licence | MIT |
| why | Native WinUI 3 sample gallery with a compile-time source generator, independent sample-index CLI and test suites. The live gallery reads its bundled metadata while the CLI regenerates the separately consumable index. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 9 |
| flows | 4 |
| flow steps | 9 |
| modules | 6 |
| entry points | 5 |
| routes joined to callers | 0 |
| external calls | 0 |
| stores | 2 |
| declared commands | 13 |
| proposed commands | 0 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WinUI Gallery | altro |  |  | Interactive gallery app showcasing WinUI 3 controls, source generator, and catalog tools. | . | `[{"at": "WinUIGallery/App.xaml.cs:47", "has": "new MainWindow()"}]` |  |  |  |  |
| Windows developer | attore | external |  | Starts the Windows app or regenerates the sample index. |  | `[{"at": "README.md:85", "has": "winapp run"}]` |  |  |  |  |
| WinUI Gallery app | applicazione |  | WinUI Gallery | Hosts the navigation frame and interactive sample pages. | WinUIGallery | `[{"at": "WinUIGallery/App.xaml.cs:47", "has": "new MainWindow()"}]` |  |  |  |  |
| Button sample | schermata |  | WinUI Gallery app | Demonstrates live Button interaction and updates the sample status. | WinUIGallery/Samples/Button | `[{"at": "WinUIGallery/Samples/Button/ButtonPage.xaml.cs:25", "has": "Control1Output.Text"}]` |  |  |  |  |
| Gallery control metadata | filesystem |  | WinUI Gallery app | Bundled catalog of gallery control groups. | WinUIGallery/SampleSupport/Data | `[{"at": "WinUIGallery/Helpers/ControlInfoDataSource.cs:93", "has": "ControlInfoData.json"}]` |  |  |  |  |
| Sample catalog exporter | funzionalità |  | WinUI Gallery | Generates or verifies the published sample index as a separate task. | tools/CatalogExporter | `[{"at": "tools/CatalogExporter/Program.cs:23", "has": "generate"}]` |  |  |  |  |
| Generated sample catalog | filesystem |  | WinUI Gallery | Generated JSON index for external tooling. | catalog | `[{"at": "catalog/README.md:39", "has": "CatalogExporter.Tests"}]` |  |  |  |  |
| UI test suite | funzionalità |  | WinUI Gallery | Runs packaged Windows UI tests through VSTest. | tests/WinUIGallery.UITests | `[{"at": ".pipelines/azure-pipelines.yml:98", "has": "Run UI Tests"}]` |  |  |  |  |
| Azure Pipelines | servizio o API | external |  | Publishes a Debug x64 package, installs the resulting gallery and runs the published UI tests via WinAppDriver. |  | `[{"at": ".pipelines/azure-pipelines.yml:45", "has": "Build WinUI Gallery Package"}]` | azure-pipelines | provider | Package and test the x64 Windows gallery | Azure Pipelines Windows agent and tasks |

## 4. Flows

### Start the gallery and load control metadata

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Windows developer, WinUI Gallery app, Gallery control metadata |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Windows developer | Starts the app using the documented Windows launcher. |

**Effects**

| node | what |
| --- | --- |
| Gallery control metadata | Reads the bundled control groups for navigation. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows developer | WinUI Gallery app | Build and run the Windows app | attiva | README.md:85 | winapp run |
| 2 | Gallery control metadata | WinUI Gallery app | Load the shipped sample group metadata | legge | WinUIGallery/Helpers/ControlInfoDataSource.cs:93 | FileLoader.LoadText( |

### Open and use the Button example

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Windows developer, WinUI Gallery app, Button sample |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Windows developer | Opens a control sample and interacts with a button. |

**Effects**

| node | what |
| --- | --- |
| Button sample | Updates the output label with the clicked control name. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows developer | WinUI Gallery app | Navigate to a sample in the frame | attiva | WinUIGallery/MainWindow.xaml.cs:196 | rootFrame.Navigate( |
| 2 | WinUI Gallery app | Button sample | Dispatch the selected Button click | attiva | WinUIGallery/Samples/Button/ButtonPage.xaml.cs:16 | Button_Click( |

### Regenerate the sample index

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Windows developer, Sample catalog exporter, Generated sample catalog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Windows developer | Invokes the catalog export tool with generate. |

**Effects**

| node | what |
| --- | --- |
| Generated sample catalog | Writes the new reproducible index JSON. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows developer | Sample catalog exporter | Call the generator from the repo root | attiva | catalog/README.md:31 | dotnet run --project tools/CatalogExporter -- generate |
| 2 | Sample catalog exporter | Generated sample catalog | Write the generated JSON index | scrive | tools/CatalogExporter/Program.cs:57 | File.WriteAllText(absolutePath, content) |

### Run installed-gallery UI tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Azure Pipelines, UI test suite, WinUI Gallery app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Azure Pipelines | A main-branch pipeline run builds and installs the gallery package. |

**Effects**

| node | what |
| --- | --- |
| WinUI Gallery app | Exercises the installed app using the Windows application driver. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Azure Pipelines | WinUI Gallery app | Publish the x64 gallery package | attiva | .pipelines/azure-pipelines.yml:45 | Build WinUI Gallery Package |
| 2 | Azure Pipelines | UI test suite | Start the Windows application driver and run the published test assembly | attiva | .pipelines/azure-pipelines.yml:97 | VSTest@2 |
| 3 | UI test suite | WinUI Gallery app | Exercise the previously installed gallery package | chiama | .pipelines/azure-pipelines.yml:86 | ./Install.ps1 -Force |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| dotnet-project | WinUIGallery | WinUIGallery/WinUIGallery.csproj |
| dotnet-project | WinUIGallery.SourceGenerator | WinUIGallery.SourceGenerator/WinUIGallery.SourceGenerator.csproj |
| dotnet-project | tools/CatalogExporter | tools/CatalogExporter/CatalogExporter.csproj |
| dotnet-project | tests/WinUIGallery.CatalogExporter.Tests | tests/WinUIGallery.CatalogExporter.Tests/WinUIGallery.CatalogExporter.Tests.csproj |
| dotnet-project | tests/WinUIGallery.UnitTests | tests/WinUIGallery.UnitTests/WinUIGallery.UnitTests.csproj |
| dotnet-project | tests/WinUIGallery.UITests | tests/WinUIGallery.UITests/WinUIGallery.UITests.csproj |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WinUIGallery | module | app | windows | yes | WinUIGallery | dotnet | WinUIGallery/WinUIGallery.csproj |  | csharp, xaml | Windows App SDK, WinUI 3, MSBuild, Roslyn, MSIX | WinUI 3 gallery app that shows the WinUI controls, styles and samples with their XAML and C# code. |
| WinUIGallery.SourceGenerator | module | plugin |  | no | WinUIGallery.SourceGenerator | dotnet | WinUIGallery.SourceGenerator/WinUIGallery.SourceGenerator.csproj |  | csharp | Roslyn | Roslyn source generator that turns the gallery's control metadata into navigation code at build time. |
| CatalogExporter | support | tooling |  | no | tools/CatalogExporter | dotnet | tools/CatalogExporter/CatalogExporter.csproj |  | csharp | .NET 10, Roslyn | Console tool that generates and checks the committed machine-readable sample index catalog/windows-samples.json. |
| WinUIGallery.CatalogExporter.Tests | support | test |  | no | tests/WinUIGallery.CatalogExporter.Tests | dotnet | tests/WinUIGallery.CatalogExporter.Tests/WinUIGallery.CatalogExporter.Tests.csproj |  | csharp | MSTest | MSTest suite that checks the catalog exporter and that the committed sample index is current and conforms to its contract. |
| WinUIGallery.UnitTests | support | test |  | no | tests/WinUIGallery.UnitTests | dotnet | tests/WinUIGallery.UnitTests/WinUIGallery.UnitTests.csproj |  | csharp | MSTest, WinUI | MSTest unit tests of the WinUI Gallery app. |
| WinUIGallery.UITests | support | test |  | no | tests/WinUIGallery.UITests | dotnet | tests/WinUIGallery.UITests/WinUIGallery.UITests.csproj |  | csharp | MSTest, Appium, Windows Application Driver | MSTest UI tests that drive the packaged gallery app through Appium and WinAppDriver. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| build-dependency | WinUIGallery | WinUIGallery.SourceGenerator | WinUIGallery/WinUIGallery.csproj | compile-time analyzer |
| project-reference | WinUIGallery.UnitTests | WinUIGallery | tests/WinUIGallery.UnitTests/WinUIGallery.UnitTests.csproj | project reference |
| project-reference | WinUIGallery.CatalogExporter.Tests | CatalogExporter | tests/WinUIGallery.CatalogExporter.Tests/WinUIGallery.CatalogExporter.Tests.csproj | project reference |

## 8. External services and projects

| name | type | registry | used_by |
| --- | --- | --- | --- |
| Azure Pipelines | servizio o API | azure-pipelines | .pipelines/azure-pipelines.yml:45, .pipelines/azure-pipelines.yml:97 |

## 9. Entry points

### main

| name | module | at | symbol |
| --- | --- | --- | --- |
| WinUI launch lifecycle | WinUIGallery | WinUIGallery/App.xaml.cs:43 | WinUIGallery/App.xaml.cs::OnLaunched |
| CatalogExporter generate and check commands | CatalogExporter | tools/CatalogExporter/Program.cs:23 |  |

### test

| name | module | at |
| --- | --- | --- |
| CI UI test assemblies | WinUIGallery.UITests | .pipelines/azure-pipelines.yml:102 |
| Catalog conformance and drift tests | WinUIGallery.CatalogExporter.Tests | .pipelines/azure-pipelines.yml:36 |
| Local WinUI unit tests | WinUIGallery.UnitTests | tests/WinUIGallery.UnitTests/UnitTests.cs:28 |

## 10. Routes and their callers

None.

## 11. Calls to external services

None.

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Control catalog metadata | bundled JSON | WinUIGallery/Helpers/ControlInfoDataSource.cs:93 | WinUIGallery/Helpers/ControlInfoDataSource.cs:93 |  |
| Generated sample catalog | generated JSON | catalog/windows-samples.json | tools/CatalogExporter/Program.cs:63 | tools/CatalogExporter/Program.cs:57 |

## 13. Configuration

| name | at |
| --- | --- |
| Pinned Windows App SDK experimental runtime | standalone.props:5 |
| Windows target framework | Directory.Build.props:10 |
| CI x64 Debug publish profile | .pipelines/azure-pipelines.yml:50 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | whole_system | surface | interactive | before | note | needs | also_in | runner | scope | targets | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | WinUIGallery |  | . | winget, install, --id, Microsoft.WinAppCli, --exact, --source, winget | project | dichiarato | README.md:69 | winget install --id Microsoft.WinAppCli --exact --source winget | Installs the alternative Windows App CLI launcher. | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | dotnet, restore, WinUIGallery.slnx | project | dichiarato | .github/copilot-instructions.md:9 | dotnet restore WinUIGallery.slnx | Restores packages for all projects of the solution. | not measured | yes | yes |  |  |  |  |  |  |  |  |  |  |
| starts | WinUIGallery | WinUI Gallery app | . | winapp, run, WinUIGallery\WinUIGallery.csproj | project | dichiarato | README.md:85 | winapp run | Builds and launches the Windows app using the documented CLI path. | not measured | yes |  | windows | yes | `[{"root": ".", "argv": ["winget", "install", "--id", "Microsoft.WinAppCli", "--exact", "--source", "winget"], "declared_in": "README.md:69"}]` | Requires Windows with Developer Mode and the .NET 10 SDK. | `{"tools": [{"name": ".NET 10 SDK", "at": "README.md:66"}, {"name": "Windows App CLI", "at": "README.md:69"}], "devices": [{"name": "Windows desktop and development mode", "at": "README.md:66"}]}` | README.md:80 |  |  |  |  |
| builds |  |  | . | msbuild, WinUIGallery.slnx, /p:Configuration=Debug, /p:Platform=x64 | project | dichiarato | .github/copilot-instructions.md:10 | msbuild WinUIGallery.slnx | Builds the x64 Debug solution in the Visual Studio developer environment. | not measured | yes | yes |  |  | `[{"root": ".", "argv": ["dotnet", "restore", "WinUIGallery.slnx"], "declared_in": ".github/copilot-instructions.md:9"}]` |  |  |  |  |  |  |  |
| tests | WinUIGallery.UnitTests |  | . | dotnet, test, tests\WinUIGallery.UnitTests\WinUIGallery.UnitTests.csproj | project | dichiarato | .github/copilot-instructions.md:13 | dotnet test tests\WinUIGallery.UnitTests | Runs the local Windows WinUI unit-test project independently of the Azure packaged-gallery UI test step. | not measured | yes |  |  |  | `[{"root": ".", "argv": ["dotnet", "restore", "WinUIGallery.slnx"], "declared_in": ".github/copilot-instructions.md:9"}]` |  | `{"tools": [{"name": ".NET 10 SDK", "at": "README.md:66"}], "devices": [{"name": "Windows desktop and development mode", "at": "README.md:66"}]}` |  | MSTest | unit | WinUIGallery |  |
| tests | WinUIGallery.UITests |  | . | dotnet, test, tests\WinUIGallery.UITests\WinUIGallery.UITests.csproj | project | dichiarato | .github/copilot-instructions.md:19 | dotnet test tests\WinUIGallery.UITests | Runs the documented WinUI UI tests after preparing the installed app and driver. | not measured | yes |  | windows |  | `[{"root": ".", "argv": ["dotnet.exe", "publish", "WinUIGallery.slnx", "/p:AppxPackageDir=AppxPackages\\", "/p:platform=x64", "/p:PublishProfile=./WinUIGallery/Properties/PublishProfiles/win-x64.pubxml"], "declared_in": "tests/WinUIGallery.UITests/README.md:20"}]` |  | `{"tools": [{"name": ".NET 10 SDK", "at": "README.md:66"}, {"name": "WinAppDriver running on the Windows test host", "at": "tests/WinUIGallery.UITests/README.md:38"}], "services": [{"name": "Published WinUI Gallery test package installed on the Windows test host", "at": "tests/WinUIGallery.UITests/README.md:26"}]}` | tests/WinUIGallery.UITests/README.md:64 | MSTest / WinAppDriver | ui | WinUIGallery |  |
| tests | WinUIGallery.CatalogExporter.Tests |  | . | dotnet, test, tests/WinUIGallery.CatalogExporter.Tests/WinUIGallery.CatalogExporter.Tests.csproj | ci | dichiarato | .pipelines/azure-pipelines.yml:36 | tests/WinUIGallery.CatalogExporter.Tests/WinUIGallery.CatalogExporter.Tests.csproj | Checks that the generated site-independent catalog matches the sources and contract. | not measured |  |  |  |  |  |  |  |  | MSTest | integration |  |  |
| prepares | CatalogExporter |  | . | dotnet, run, --project, tools/CatalogExporter, --, generate | project | dichiarato | catalog/README.md:31 | dotnet run --project tools/CatalogExporter -- generate | Regenerates the separate sample catalog. | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | dotnet, restore, WinUIGallery.slnx, --configfile, $(System.DefaultWorkingDirectory)\nuget.config | ci | dichiarato | .pipelines/azure-pipelines.yml:29 | --configfile | Restore the solution in Azure Pipelines with the checkout NuGet config. | not measured |  | yes |  |  |  |  | `{"tools": [{"name": ".NET 10 SDK", "at": "README.md:66"}]}` | .pipelines/azure-pipelines.yml:27, .pipelines/azure-pipelines.yml:28 |  |  |  |  |
| builds |  |  | . | dotnet.exe, publish, WinUIGallery.slnx, /p:AppxPackageDir=AppxPackages\, /p:platform=x64, /p:PublishProfile=./WinUIGallery/Properties/PublishProfiles/win-x64.pubxml | project | dichiarato | tests/WinUIGallery.UITests/README.md:20 | dotnet.exe publish WinUIGallery.slnx | Publish the local x64 package that the UI test guide installs before running WinAppDriver. | not measured | yes | yes |  |  |  |  | `{"tools": [{"name": ".NET 10 SDK", "at": "README.md:66"}, {"name": "Windows App SDK build tooling", "at": "README.md:64"}]}` |  |  |  |  |  |
| builds |  |  | . | dotnet, publish, WinUIGallery.slnx, /p:AppxPackageDir=$(appxPackageDir), /p:platform=x64, /p:configuration=Debug, /p:PublishProfile=./WinUIGallery/Properties/PublishProfiles/win-x64.pubxml | ci | dichiarato | .pipelines/azure-pipelines.yml:47 | command: 'publish' | Publish the Debug x64 solution and stage its packaged gallery with the x64 publish profile in Azure. | not measured |  | yes |  |  | `[{"root": ".", "argv": ["dotnet", "restore", "WinUIGallery.slnx", "--configfile", "$(System.DefaultWorkingDirectory)\\nuget.config"], "declared_in": ".pipelines/azure-pipelines.yml:29"}]` |  | `{"tools": [{"name": ".NET 10 SDK", "at": "README.md:66"}], "files": [{"name": "Pipeline-generated test signing material", "at": ".pipelines/azure-pipelines.yml:42"}]}` | .pipelines/azure-pipelines.yml:9, .pipelines/azure-pipelines.yml:10, .pipelines/azure-pipelines.yml:50 |  |  |  |  |
| tests | WinUIGallery.UITests |  | . |  | ci | dichiarato | .pipelines/azure-pipelines.yml:97 | VSTest@2 | Run the published UI test assembly after the pipeline installs the gallery app package and starts WinAppDriver. | not measured |  |  |  |  | `[{"root": ".", "argv": ["dotnet", "publish", "WinUIGallery.slnx", "/p:AppxPackageDir=$(appxPackageDir)", "/p:platform=x64", "/p:configuration=Debug", "/p:PublishProfile=./WinUIGallery/Properties/PublishProfiles/win-x64.pubxml"], "declared_in": ".pipelines/azure-pipelines.yml:47"}]` |  | `{"tools": [{"name": "WinAppDriver running on the Windows test host", "at": "tests/WinUIGallery.UITests/README.md:38"}], "services": [{"name": "Published WinUI Gallery test package installed on the Windows test host", "at": "tests/WinUIGallery.UITests/README.md:26"}]}` | .pipelines/azure-pipelines.yml:86, .pipelines/azure-pipelines.yml:91, .pipelines/azure-pipelines.yml:102 | VSTest with WinAppDriver | ui |  | Azure Pipelines VSTest@2 |
| builds | WinUIGallery.SourceGenerator |  | WinUIGallery.SourceGenerator | dotnet, build | convention | dichiarato | WinUIGallery.SourceGenerator/WinUIGallery.SourceGenerator.csproj:1 | <Project Sdk="Microsoft.NET.Sdk" | Builds the Roslyn source generator. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

None.

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Live gallery and UI automation depend on Windows. | The catalog tool and its tests target .NET 10 without the Gallery's WinUI project reference. |

### Of the graph

| what | why |
| --- | --- |
| Live gallery and UI automation depend on Windows. | The catalog tool and its tests target .NET 10 without the Gallery's WinUI project reference. |

### Of the commands

| what | why | class |
| --- | --- | --- |
| Windows UI automation prerequisites | The Windows App Driver and interactive desktop session are provided by the configured runner. | outside_repository |
| Catalog verification CLI | The standalone index check is declared at catalog/README.md:34. The CatalogExporter MSTest project separately exercises conformance and drift in Azure. | other_kind |
