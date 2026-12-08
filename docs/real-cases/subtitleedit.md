# Subtitle Edit (`subtitleedit`)

Written by `python tests/references/case_pages.py` from the references in `examples/subtitleedit/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/SubtitleEdit/subtitleedit |
| commit | 65e74c985991acec4bbb6813c72f39dc7807b7ca |
| licence | MIT |
| why | Cross-platform Avalonia subtitle editor with timing and video preview, a shared subtitle format library, and the headless SeConv converter. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 14 |
| flows | 6 |
| flow steps | 24 |
| modules | 9 |
| entry points | 5 |
| routes joined to callers | 0 |
| external calls | 0 |
| stores | 2 |
| declared commands | 21 |
| proposed commands | 0 |
| environment variables | 4 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Subtitle Edit | applicazione |  |  | Cross-platform subtitle editor and batch conversion tools. | `[{"at": "src/ui/UI.csproj:10", "has": "SubtitleEdit"}]` | . |  |  |  |  |
| Subtitle editor user | attore | external |  | Loads a chosen subtitle file, edits timed cues and saves in a supported format. | `[{"at": "src/ui/Features/Main/MainViewModel.cs:27800", "has": "Subtitle.Parse(fileName, fileEncoding)"}]` |  |  |  |  |  |
| Avalonia subtitle editor | applicazione |  | Subtitle Edit | Avalonia desktop window for opening, editing and saving subtitle files. | `[{"at": "src/ui/Program.cs:142", "has": "AppBuilder.Configure<Application>()"}]` | src/ui/Program.cs, src/ui/Features/Main |  |  |  |  |
| Subtitle documents | filesystem |  | Subtitle Edit | Local subtitle input and output, including SubRip files with timestamped text cues. | `[{"at": "src/ui/Features/Main/MainViewModel.cs:30314", "has": "File.WriteAllTextAsync(_subtitleFileName, text"}]` | src/libse/Common/Subtitle.cs |  |  |  |  |
| Subtitle format library | funzionalità |  | Subtitle Edit | LibSE detects and parses subtitle formats and serializes the selected format. | `[{"at": "src/libse/Common/Subtitle.cs:526", "has": "format.ToText(this, Path.GetFileNameWithoutExtension(FileName))"}]` | src/libse |  |  |  |  |
| Subtitle cue grid | schermata |  | Avalonia subtitle editor | Displays timed lines as editable rows in the subtitle grid. | `[{"at": "src/ui/Features/Main/MainViewModel.cs:30096", "has": "SubtitleGrid.ItemsSource = Subtitles"}]` | src/ui/Features/Main/SubtitleLineViewModel.cs |  |  |  |  |
| Video preview player | funzionalità |  | Avalonia subtitle editor | Optional video preview selects a player backend such as libmpv or FFmpeg. | `[{"at": "src/ui/Features/Main/Layout/InitVideoPlayer.cs:169", "has": "new LibMpvDynamicPlayer()"}]` | src/ui/Controls/VideoPlayer, src/ui/Features/Main/Layout/InitVideoPlayer.cs |  |  |  |  |
| Local media files | filesystem | external |  | Local video files provide timing and display context for cues. | `[{"at": "src/ui/Features/Main/MainViewModel.cs:11747", "has": "_fileHelper.PickOpenVideoFile("}]` |  |  |  |  |  |
| Desktop preferences | filesystem |  | Avalonia subtitle editor | Editor preferences are read and written as JSON using the typed configuration model. | `[{"at": "src/ui/Logic/Config/Se.cs:806", "has": "JsonSerializer.Serialize(stream, Settings, SeJsonContext.Default.Se)"}]` | src/ui/Logic/Config |  |  |  |  |
| SeConv converter | applicazione |  | Subtitle Edit | Headless utility converts subtitle files using shared format and editing libraries. | `[{"at": "src/seconv/Program.cs:138", "has": "new CommandApp<ConvertCommand>()"}]` | src/seconv |  |  |  |  |
| Library and converter tests | funzionalità |  | Subtitle Edit | xUnit checks subtitle format fidelity, UI logic and the standalone converter. | `[{"at": "tests/libse/SubtitleFormats/SubRipTest.cs:245", "has": "ToTextRoundTrip("}]` | tests/libse, tests/libuilogic, tests/seconv |  |  |  |  |
| Headless editor tests | funzionalità |  | Subtitle Edit | Headless Avalonia tests exercise UI workflows, including opening and saving with selected encoding. | `[{"at": "tests/UI/Features/Main/SubtitleOpenEncodingPresetTests.cs:106", "has": "OpeningPresetsTheChosenVariantAndSaveWritesItsBom("}]` | tests/UI |  |  |  |  |
| Platform builds | funzionalità |  | Subtitle Edit | Publishes native desktop and command-line artifacts for Windows, macOS and Linux. | `[{"at": ".github/workflows/build-ui.yml:414", "has": "dotnet publish src/ui/UI.csproj"}]` | .github/workflows/build-ui.yml, .github/workflows/build-seconv.yml, installer |  |  |  |  |
| Github Actions | servizio o API | external |  | Builds and tests the solution and the three headless UI shards. Dedicated workflows publish platform artifacts. | `[{"at": ".github/workflows/tests.yml:82", "has": "dotnet test \"$p\" --no-build"}]` |  | github.actions | provider | Build, test and package automation | GitHub Actions workflow |

## 4. Flows

### Open and parse a subtitle document

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Subtitle editor user, Avalonia subtitle editor, Desktop preferences, Subtitle format library, Subtitle documents, Subtitle cue grid |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Subtitle editor user | Select a local subtitle file in the editor. |

**Effects**

| node | what |
| --- | --- |
| Subtitle cue grid | Displays timed text cues from the parsed subtitle. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Subtitle editor user | Avalonia subtitle editor | Open the desktop editor | attiva | src/ui/Program.cs:705 | MainWindowFactory.Create(isPrimary: true) |
| 2 | Desktop preferences | Avalonia subtitle editor | Read persisted preferences | legge | src/ui/Logic/Config/Se.cs:884 | JsonSerializer.Deserialize(stream, SeJsonContext.Default.Se) |
| 3 | Avalonia subtitle editor | Subtitle format library | Select encoding and parse the opened subtitle document | chiama | src/ui/Features/Main/MainViewModel.cs:27800 | Subtitle.Parse(fileName, fileEncoding) |
| 4 | Subtitle documents | Subtitle format library | Read the local subtitle text | legge | src/libse/Common/Subtitle.cs:484 | FileUtil.ReadAllTextShared(fileName |
| 5 | Subtitle format library | Subtitle cue grid | Convert recognized subtitle paragraphs into editable rows | trasferisce | src/ui/Features/Main/MainViewModel.cs:30013 | new SubtitleLineViewModel(p, SelectedSubtitleFormat) |

### Edit and save timed cues

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Subtitle editor user, Subtitle cue grid, Avalonia subtitle editor, Subtitle format library, Subtitle documents |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Subtitle editor user | Save edited cues using the selected subtitle format and encoding. |

**Effects**

| node | what |
| --- | --- |
| Subtitle documents | The output contains the edited timed cues in the chosen format. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Subtitle editor user | Subtitle cue grid | Edit the subtitle grid and its cue data | attiva | src/ui/Features/Main/MainViewModel.cs:30096 | SubtitleGrid.ItemsSource = Subtitles |
| 2 | Subtitle cue grid | Avalonia subtitle editor | Reconstruct the subtitle document from edited cue data | trasferisce | src/ui/Features/Main/MainViewModel.cs:30289 | GetSaveSubtitle() |
| 3 | Avalonia subtitle editor | Subtitle format library | Serialize to the selected subtitle format | chiama | src/ui/Features/Main/MainViewModel.cs:30299 | subtitleToSave.ToText(SelectedSubtitleFormat) |
| 4 | Avalonia subtitle editor | Subtitle documents | Write the formatted content with the chosen character encoding | scrive | src/ui/Features/Main/MainViewModel.cs:30318 | File.WriteAllTextAsync(_subtitleFileName, text, SelectedEncoding.Encoding) |

### Preview timing against media

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Subtitle editor user, Avalonia subtitle editor, Local media files, Video preview player |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Subtitle editor user | Open a matching video and preview the subtitle timing. |

**Effects**

| node | what |
| --- | --- |
| Avalonia subtitle editor | The editor can display video playback alongside subtitle cues. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Subtitle editor user | Avalonia subtitle editor | Select a local video | attiva | src/ui/Features/Main/MainViewModel.cs:11747 | _fileHelper.PickOpenVideoFile( |
| 2 | Local media files | Avalonia subtitle editor | Open the selected video file | legge | src/ui/Features/Main/MainViewModel.cs:11760 | VideoOpenFile(videoFileName) |
| 3 | Avalonia subtitle editor | Video preview player | Create the configured libmpv player backend | attiva | src/ui/Features/Main/Layout/InitVideoPlayer.cs:169 | new LibMpvDynamicPlayer() |
| 4 | Video preview player | Avalonia subtitle editor | Control preview playback from the editor | trasferisce | src/ui/Controls/VideoPlayer/VideoPlayerControl.cs:574 | _videoPlayerInstance.PlayOrPause() |

### Convert subtitle files with SeConv

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Subtitle editor user, SeConv converter, Subtitle documents, Subtitle format library |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Subtitle editor user | Select a subtitle input and request an output format. |

**Effects**

| node | what |
| --- | --- |
| Subtitle documents | The standalone converter writes the selected output format. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Subtitle editor user | SeConv converter | Invoke the headless converter | attiva | src/seconv/Program.cs:138 | new CommandApp<ConvertCommand>() |
| 2 | Subtitle documents | SeConv converter | Process subtitle input selected for conversion | legge | src/seconv/Core/SubtitleConverter.cs:246 | ConvertFileAsync(inputFile, outputFile, options, warnings) |
| 3 | SeConv converter | Subtitle format library | Share core format dependencies with the desktop editor | usa | src/seconv/SeConv.csproj:36 | LibSE.csproj |
| 4 | SeConv converter | Subtitle documents | Write converted content using the file writer | scrive | src/seconv/Core/AtomicFileWriter.cs:19 | writer.Write(content) |

### Run library and headless GUI tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Library and converter tests, Headless editor tests, Subtitle format library, Avalonia subtitle editor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | A pull request, push to main or manual test trigger runs the configured test jobs. |

**Effects**

| node | what |
| --- | --- |
| Github Actions | TRX reports are retained and a failing job can retry once in a fresh test process. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Library and converter tests | Run xUnit for the libraries and converter | attiva | .github/workflows/tests.yml:42 | tests/libse/LibSETests.csproj |
| 2 | Github Actions | Headless editor tests | Run the selected headless UI namespace shard | attiva | .github/workflows/tests.yml:47 | FullyQualifiedName~UITests.Features.Main. |
| 3 | Library and converter tests | Subtitle format library | Check SubRip formatting and round-trip behavior | usa | tests/libse/SubtitleFormats/SubRipTest.cs:249 | new SubRip().ToText(s, "title") |
| 4 | Headless editor tests | Avalonia subtitle editor | Open a subtitle and verify its save behavior under headless Avalonia | usa | tests/UI/Features/Main/SubtitleOpenEncodingPresetTests.cs:133 | vm.CommandFileSaveCommand.ExecuteAsync(null) |

### Publish platform artifacts

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Platform builds, Avalonia subtitle editor, SeConv converter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Start the configured platform packaging workflow. |

**Effects**

| node | what |
| --- | --- |
| Platform builds | Produces separate desktop and SeConv artifacts. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Platform builds | Run the platform-specific publish workflow | attiva | .github/workflows/build-ui.yml:414 | dotnet publish src/ui/UI.csproj |
| 2 | Platform builds | Avalonia subtitle editor | Prepare a self-contained macOS application build | scrive | .github/workflows/build-ui.yml:704 | --self-contained true |
| 3 | Platform builds | SeConv converter | Build the standalone Windows converter distribution | scrive | .github/workflows/build-seconv.yml:92 | dotnet publish src/seconv/SeConv.csproj |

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
| dotnet-project | src/libse | src/libse/LibSE.csproj |
| dotnet-project | src/libuilogic | src/libuilogic/LibUiLogic.csproj |
| dotnet-project | src/seconv | src/seconv/SeConv.csproj |
| dotnet-project | src/ui | src/ui/UI.csproj |
| dotnet-project | tests/UI | tests/UI/UITests.csproj |
| dotnet-project | tests/benchmarks | tests/benchmarks/UiBenchmarks.csproj |
| dotnet-project | tests/libse | tests/libse/LibSETests.csproj |
| dotnet-project | tests/libuilogic | tests/libuilogic/LibUiLogicTests.csproj |
| dotnet-project | tests/seconv | tests/seconv/SeConvTests.csproj |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | target_frameworks | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LibSE | module | library |  | no | src/libse | dotnet | src/libse/LibSE.csproj |  | csharp, xml | dotnet, nuget, skiasharp, utf.unknown | netstandard2.1, net10.0 | Core subtitle library that reads, writes and converts hundreds of subtitle formats, shared by the editor and SeConv. |
| LibUiLogic | module | library |  | no | src/libuilogic | dotnet | src/libuilogic/LibUiLogic.csproj |  | csharp, xml | dotnet, nuget, communitytoolkit.mvvm, harfbuzz, hunspell | net10.0 | UI-independent application logic (spell checking, OCR, text shaping) shared by the Avalonia editor and SeConv. |
| SeConv | module | cli |  | yes | src/seconv | dotnet | src/seconv/SeConv.csproj |  | csharp, xml | dotnet, nuget, spectre.console, skiasharp | net10.0 | Headless seconv command-line tool that batch converts subtitle files between formats. |
| UI | module | app | desktop | yes | src/ui | dotnet | src/ui/UI.csproj | src/ui/packages.lock.json | csharp, xml | dotnet, nuget, avalonia, ffmpeg, mpv, skiasharp | net10.0 | Cross-platform Avalonia Subtitle Edit desktop application for editing and timing subtitles with video preview. |
| UITests | support | test |  | no | tests/UI | dotnet | tests/UI/UITests.csproj |  | csharp, xml | dotnet, nuget, xunit, avalonia.headless | net10.0 | xUnit and Avalonia Headless tests of the desktop application's features and logic. |
| UiBenchmarks | support | benchmark |  | no | tests/benchmarks | dotnet | tests/benchmarks/UiBenchmarks.csproj |  | csharp, xml | dotnet, nuget, benchmarkdotnet, avalonia.headless | net10.0 | BenchmarkDotNet benchmarks of hot paths in the library and the editor. |
| LibSETests | support | test |  | no | tests/libse | dotnet | tests/libse/LibSETests.csproj |  | csharp, xml | dotnet, nuget, xunit | net10.0 | xUnit tests of the LibSE subtitle library. |
| LibUiLogicTests | support | test |  | no | tests/libuilogic | dotnet | tests/libuilogic/LibUiLogicTests.csproj |  | csharp, xml | dotnet, nuget, xunit | net10.0 | xUnit tests of the LibUiLogic shared logic. |
| SeConvTests | support | test |  | no | tests/seconv | dotnet | tests/seconv/SeConvTests.csproj |  | csharp, xml | dotnet, nuget, xunit | net10.0 | xUnit tests of the SeConv command-line converter. |

## 7. Edges between modules

| kind | from | to | at |
| --- | --- | --- | --- |
| project-reference | LibUiLogic | LibSE | src/libuilogic/LibUiLogic.csproj |
| project-reference | SeConv | LibSE | src/seconv/SeConv.csproj |
| project-reference | SeConv | LibUiLogic | src/seconv/SeConv.csproj |
| project-reference | UI | LibSE | src/ui/UI.csproj |
| project-reference | UI | LibUiLogic | src/ui/UI.csproj |
| project-reference | UITests | UI | tests/UI/UITests.csproj |
| project-reference | UiBenchmarks | LibSE | tests/benchmarks/UiBenchmarks.csproj |
| project-reference | UiBenchmarks | UI | tests/benchmarks/UiBenchmarks.csproj |
| project-reference | LibSETests | LibSE | tests/libse/LibSETests.csproj |
| project-reference | LibUiLogicTests | LibUiLogic | tests/libuilogic/LibUiLogicTests.csproj |
| project-reference | SeConvTests | SeConv | tests/seconv/SeConvTests.csproj |

## 8. External services and projects

| name | type | registry | used_by |
| --- | --- | --- | --- |
| Github Actions | servizio o API | github.actions | .github/workflows/tests.yml:1, .github/workflows/build-ui.yml:1, .github/workflows/build-seconv.yml:1 |

## 9. Entry points

### main

| name | module | at | symbol |
| --- | --- | --- | --- |
| Avalonia desktop editor | UI | src/ui/Program.cs:55 | src/ui/Program.cs::Main |
| SeConv converter | SeConv | src/seconv/Program.cs:11 | src/seconv/Program.cs::Main |

### test

| module | at |
| --- | --- |
| LibSETests | tests/libse/SubtitleFormats/SubRipTest.cs:245 |
| SeConvTests | tests/seconv/Core/SubtitleConverterTest.cs:34 |
| UITests | tests/UI/Features/Main/SubtitleOpenEncodingPresetTests.cs:106 |

## 10. Routes and their callers

None.

## 11. Calls to external services

None.

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Subtitle documents | local text and subtitle formats | src/ui/Features/Main/MainViewModel.cs:27800 | src/libse/Common/Subtitle.cs:484 | src/ui/Features/Main/MainViewModel.cs:30314, src/seconv/Core/AtomicFileWriter.cs:19 |
| Desktop preferences | local JSON | src/ui/Logic/Config/Se.cs:791 | src/ui/Logic/Config/Se.cs:884 | src/ui/Logic/Config/Se.cs:806 |

## 13. Configuration

| name | at |
| --- | --- |
| Avalonia .NET target | src/ui/UI.csproj:4 |
| UI package lockfile | src/ui/packages.lock.json |
| Native video player selection | src/ui/Features/Main/Layout/InitVideoPlayer.cs:143 |
| Subtitle save encoding | src/ui/Features/Main/MainViewModel.cs:30308 |
| CI test grouping | .github/workflows/tests.yml:37 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | whole_system | also_in | needs | before | from_docs | surface | runner | targets | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | dotnet, restore, SubtitleEdit.sln | ci | dichiarato | .github/workflows/tests.yml:70 | dotnet restore | Restore NuGet dependencies for the whole solution using its declared framework targets. | not measured | yes | .github/workflows/tests.yml:41, .github/workflows/build-ui.yml:397 | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}]}` |  |  |  |  |  |  |
| builds |  |  | . | dotnet, build, SubtitleEdit.sln, --no-restore | ci | dichiarato | .github/workflows/tests.yml:73 | dotnet build | Compile the restored solution, including desktop, CLI, library and test projects. | not measured | yes | .github/workflows/tests.yml:41, .github/workflows/build-ui.yml:400 | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}]}` | `[{"argv": ["dotnet", "restore", "SubtitleEdit.sln"], "root": ".", "declared_in": ".github/workflows/tests.yml:70"}]` |  |  |  |  |  |
| builds | SeConv |  | . | dotnet, build, src/seconv/SeConv.csproj | project | dichiarato | src/seconv/README.md:22 | dotnet build src/seconv/SeConv.csproj | Build the stand-alone subtitle converter from source. | not measured |  |  | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}]}` |  | yes |  |  |  |  |
| starts | UI | Avalonia subtitle editor | . | flatpak, run, dk.nikse.subtitleedit | project | dichiarato | README.md:45 | flatpak run dk.nikse.subtitleedit | Start the desktop application after its documented Flatpak package has been installed. | not measured |  |  | `{"devices": [{"name": "Interactive desktop session", "at": "src/ui/Program.cs:337"}], "tools": [{"name": "Flatpak", "at": "README.md:44"}]}` | `[{"argv": ["flatpak", "install", "SubtitleEdit-linux-x64.flatpak"], "root": ".", "declared_in": "README.md:44"}]` | yes | desktop |  |  |  |
| starts | SeConv |  | . | seconv, formats | project | dichiarato | src/seconv/README.md:48 | seconv formats | List subtitle formats understood by the installed command-line converter. | not measured |  |  |  |  | yes |  |  |  |  |
| starts | SeConv |  | . | seconv, *.srt, webvtt | project | dichiarato | src/seconv/README.md:33 | seconv *.srt webvtt | Invoke the documented local batch conversion from SubRip to WebVTT. | not measured |  |  |  |  | yes |  |  |  |  |
| tests | LibSETests |  | . | dotnet, test, tests/libse/LibSETests.csproj, --no-build, --logger, trx;LogFileName=tests.trx | ci | dichiarato | .github/workflows/tests.yml:82 | dotnet test "$p" --no-build | Run the selected xUnit project from the CI library and converter test shard. | not measured |  | .github/workflows/tests.yml:42 | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}]}` | `[{"argv": ["dotnet", "restore", "SubtitleEdit.sln"], "root": ".", "declared_in": ".github/workflows/tests.yml:70"}, {"argv": ["dotnet", "build", "SubtitleEdit.sln", "--no-restore"], "root": ".", "declared_in": ".github/workflows/tests.yml:73"}]` |  |  | dotnet test / xUnit v3 | LibSE |  |
| tests | LibUiLogicTests |  | . | dotnet, test, tests/libuilogic/LibUiLogicTests.csproj, --no-build, --logger, trx;LogFileName=tests.trx | ci | dichiarato | .github/workflows/tests.yml:82 | dotnet test "$p" --no-build | Run the selected xUnit project from the CI library and converter test shard. | not measured |  | .github/workflows/tests.yml:42 | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}]}` | `[{"argv": ["dotnet", "restore", "SubtitleEdit.sln"], "root": ".", "declared_in": ".github/workflows/tests.yml:70"}, {"argv": ["dotnet", "build", "SubtitleEdit.sln", "--no-restore"], "root": ".", "declared_in": ".github/workflows/tests.yml:73"}]` |  |  | dotnet test / xUnit v3 | LibUiLogic |  |
| tests | SeConvTests |  | . | dotnet, test, tests/seconv/SeConvTests.csproj, --no-build, --logger, trx;LogFileName=tests.trx | ci | dichiarato | .github/workflows/tests.yml:82 | dotnet test "$p" --no-build | Run the selected xUnit project from the CI library and converter test shard. | not measured |  | .github/workflows/tests.yml:42 | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}]}` | `[{"argv": ["dotnet", "restore", "SubtitleEdit.sln"], "root": ".", "declared_in": ".github/workflows/tests.yml:70"}, {"argv": ["dotnet", "build", "SubtitleEdit.sln", "--no-restore"], "root": ".", "declared_in": ".github/workflows/tests.yml:73"}]` |  |  | dotnet test / xUnit v3 | SeConv |  |
| tests | UITests |  | . | dotnet, test, tests/UI/UITests.csproj, --no-build, --logger, trx;LogFileName=tests.trx, --filter, FullyQualifiedName~UITests.Features.Main. | ci | dichiarato | .github/workflows/tests.yml:82 | dotnet test "$p" --no-build | Run the ui-main namespace selection in an Avalonia Headless test process. | not measured |  | .github/workflows/tests.yml:47 | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}]}` | `[{"argv": ["dotnet", "restore", "tests/UI/UITests.csproj"], "root": ".", "declared_in": ".github/workflows/tests.yml:70"}, {"argv": ["dotnet", "build", "tests/UI/UITests.csproj", "--no-restore"], "root": ".", "declared_in": ".github/workflows/tests.yml:73"}]` |  |  | dotnet test / xUnit v3 with Avalonia Headless | UI | ui |
| tests | UITests |  | . | dotnet, test, tests/UI/UITests.csproj, --no-build, --logger, trx;LogFileName=tests.trx, --filter, FullyQualifiedName~UITests.Features.&FullyQualifiedName!~UITests.Features.Main.&FullyQualifiedName!~UITests.Features.Video | ci | dichiarato | .github/workflows/tests.yml:82 | dotnet test "$p" --no-build | Run the ui-features namespace selection in an Avalonia Headless test process. | not measured |  | .github/workflows/tests.yml:51 | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}]}` | `[{"argv": ["dotnet", "restore", "tests/UI/UITests.csproj"], "root": ".", "declared_in": ".github/workflows/tests.yml:70"}, {"argv": ["dotnet", "build", "tests/UI/UITests.csproj", "--no-restore"], "root": ".", "declared_in": ".github/workflows/tests.yml:73"}]` |  |  | dotnet test / xUnit v3 with Avalonia Headless | UI | ui |
| tests | UITests |  | . | dotnet, test, tests/UI/UITests.csproj, --no-build, --logger, trx;LogFileName=tests.trx, --filter, (FullyQualifiedName!~UITests.Features.)\|(FullyQualifiedName~UITests.Features.Video) | ci | dichiarato | .github/workflows/tests.yml:82 | dotnet test "$p" --no-build | Run the ui-other namespace selection in an Avalonia Headless test process. | not measured |  | .github/workflows/tests.yml:55 | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}]}` | `[{"argv": ["dotnet", "restore", "tests/UI/UITests.csproj"], "root": ".", "declared_in": ".github/workflows/tests.yml:70"}, {"argv": ["dotnet", "build", "tests/UI/UITests.csproj", "--no-restore"], "root": ".", "declared_in": ".github/workflows/tests.yml:73"}]` |  |  | dotnet test / xUnit v3 with Avalonia Headless | UI | ui |
| builds | UI |  | . | dotnet, publish, src/ui/UI.csproj, -c, ${{ inputs.build_configuration }}, -r, win-x64, --self-contained, true, -p:PublishSingleFile=true, -p:DebugSymbols=false, -p:DebugType=none, -p:Version=$env:APP_VER_FULL, -p:FileVersion=$env:APP_VER_FULL, -p:InformationalVersion=$env:APP_VER_DISPLAY, -o, ./publish/windows-x64 | ci | dichiarato | .github/workflows/build-ui.yml:414 | dotnet publish src/ui/UI.csproj | Publish the self-contained Avalonia app for the selected release architecture. | not measured |  |  | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}], "env": [{"name": "APP_VER_FULL", "at": ".github/workflows/build-ui.yml:392"}, {"name": "APP_VER_DISPLAY", "at": ".github/workflows/build-ui.yml:391"}]}` |  |  |  |  |  |  |
| builds | UI |  | . | dotnet, publish, src/ui/UI.csproj, -c, ${{ inputs.build_configuration }}, -r, win-arm64, --self-contained, true, -p:PublishSingleFile=true, -p:DebugSymbols=false, -p:DebugType=none, -p:Version=$env:APP_VER_FULL, -p:FileVersion=$env:APP_VER_FULL, -p:InformationalVersion=$env:APP_VER_DISPLAY, -o, ./publish/windows-arm64 | ci | dichiarato | .github/workflows/build-ui.yml:433 | dotnet publish src/ui/UI.csproj | Publish the self-contained Avalonia app for the selected release architecture. | not measured |  |  | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}], "env": [{"name": "APP_VER_FULL", "at": ".github/workflows/build-ui.yml:392"}, {"name": "APP_VER_DISPLAY", "at": ".github/workflows/build-ui.yml:391"}]}` |  |  |  |  |  |  |
| builds | UI |  | . | dotnet, publish, src/ui/UI.csproj, -c, ${{ inputs.build_configuration }}, -r, ${{ matrix.runtime }}, --self-contained, true, -p:PublishSingleFile=true, -p:DebugSymbols=false, -p:DebugType=none, -p:Version=$APP_VER_FULL, -p:FileVersion=$APP_VER_FULL, -p:InformationalVersion=$APP_VER_DISPLAY, -o, ./publish/macos-${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-ui.yml:704 | dotnet publish src/ui/UI.csproj | Publish the self-contained Avalonia app for the selected release architecture. | not measured |  |  | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}], "env": [{"name": "APP_VER_FULL", "at": ".github/workflows/build-ui.yml:392"}, {"name": "APP_VER_DISPLAY", "at": ".github/workflows/build-ui.yml:391"}]}` |  |  |  |  |  |  |
| builds | UI |  | . | dotnet, publish, src/ui/UI.csproj, -c, ${{ inputs.build_configuration }}, -r, linux-x64, --self-contained, true, -p:PublishSingleFile=true, -p:DebugSymbols=false, -p:DebugType=none, -p:Version=$APP_VER_FULL, -p:FileVersion=$APP_VER_FULL, -p:InformationalVersion=$APP_VER_DISPLAY, -o, ./publish/linux-x64 | ci | dichiarato | .github/workflows/build-ui.yml:889 | dotnet publish src/ui/UI.csproj | Publish the self-contained Avalonia app for the selected release architecture. | not measured |  |  | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}], "env": [{"name": "APP_VER_FULL", "at": ".github/workflows/build-ui.yml:392"}, {"name": "APP_VER_DISPLAY", "at": ".github/workflows/build-ui.yml:391"}]}` |  |  |  |  |  |  |
| builds | UI |  | . | dotnet, publish, src/ui/UI.csproj, -c, ${{ inputs.build_configuration }}, -r, linux-arm64, --self-contained, true, -p:PublishSingleFile=true, -p:DebugSymbols=false, -p:DebugType=none, -p:Version=$APP_VER_FULL, -p:FileVersion=$APP_VER_FULL, -p:InformationalVersion=$APP_VER_DISPLAY, -o, ./publish/linux-arm64 | ci | dichiarato | .github/workflows/build-ui.yml:904 | dotnet publish src/ui/UI.csproj | Publish the self-contained Avalonia app for the selected release architecture. | not measured |  |  | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}], "env": [{"name": "APP_VER_FULL", "at": ".github/workflows/build-ui.yml:392"}, {"name": "APP_VER_DISPLAY", "at": ".github/workflows/build-ui.yml:391"}]}` |  |  |  |  |  |  |
| builds | LibSE |  | . | dotnet, pack, src/libse/LibSE.csproj, -c, Release, -p:Version=${{ inputs.version }}, -p:ContinuousIntegrationBuild=true, -o, nupkg | ci | dichiarato | .github/workflows/publish-nuget.yml:47 | dotnet pack src/libse/LibSE.csproj | Create a LibSE NuGet package after the library test step in the packaging workflow. | not measured |  |  | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}]}` | `[{"argv": ["dotnet", "test", "tests/libse/LibSETests.csproj", "-c", "Release"], "root": ".", "declared_in": ".github/workflows/publish-nuget.yml:43"}]` |  |  |  |  |  |
| builds | SeConv |  | . | dotnet, publish, src/seconv/SeConv.csproj, -c, ${{ inputs.build_configuration }}, -r, win-x64, --self-contained, true, -p:PublishSingleFile=true, -p:Version=$env:APP_VER_FULL, -p:FileVersion=$env:APP_VER_FULL, -p:InformationalVersion=$env:APP_VER_DISPLAY, -o, ./publish/windows-x64 | ci | dichiarato | .github/workflows/build-seconv.yml:92 | dotnet publish src/seconv/SeConv.csproj | Publish the self-contained Windows x64 converter. Parallel release jobs also produce Windows ARM64, macOS and Linux outputs. | not measured |  | .github/workflows/build-seconv.yml:101, .github/workflows/build-seconv.yml:166, .github/workflows/build-seconv.yml:176, .github/workflows/build-seconv.yml:242, .github/workflows/build-seconv.yml:251 | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}]}` |  |  |  |  |  |  |
| starts | UI | Avalonia subtitle editor | src/ui | dotnet, run | convention | dichiarato | src/ui/UI.csproj:3 | <OutputType>WinExe</OutputType> | Run the editor from source on a supported desktop. | not measured |  |  | `{"tools": [{"name": ".NET 10 SDK", "at": ".github/workflows/tests.yml:67"}], "devices": [{"name": "Interactive desktop session", "at": "src/ui/Program.cs:337"}]}` |  |  | desktop |  |  |  |
| starts | SeConv |  | src/seconv | dotnet, run | convention | dichiarato | src/seconv/SeConv.csproj:4 | <OutputType>Exe</OutputType> | Run the seconv command-line converter from source. | not measured |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| APP_VER_FULL | Computed numeric assembly and file version used by release publishing. | no | no | .github/workflows/build-ui.yml:418, .github/workflows/build-seconv.yml:94 |  | UI, SeConv | builds, release | `[{"where": "ci", "how": "reference", "at": ".github/workflows/build-ui.yml:392"}]` |
| APP_VER_DISPLAY | Computed informational version used in release output. | no | no | .github/workflows/build-ui.yml:420, .github/workflows/build-seconv.yml:96 |  | UI, SeConv | builds, release | `[{"where": "ci", "how": "reference", "at": ".github/workflows/build-ui.yml:391"}]` |
| PROJECTS | Whitespace-separated test project paths selected by the CI matrix. | no | no | .github/workflows/tests.yml:81 |  | LibSETests, LibUiLogicTests, SeConvTests, UITests | tests | `[{"where": "ci", "how": "reference", "at": ".github/workflows/tests.yml:58"}]` |
| FILTER | Optional xUnit namespace filter passed to dotnet test for each configured UI shard. | no | no | .github/workflows/tests.yml:82 | .github/workflows/tests.yml:43 | UITests | tests | `[{"where": "ci", "how": "reference", "at": ".github/workflows/tests.yml:59"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Optional media processing integrations | This reference covers the local subtitle, preview and conversion paths. Remote speech and translation providers are separately configured features. |

### Of the graph

| what | why |
| --- | --- |
| No public application server routes in the local editing workflow | The editor and converter read and write subtitle files locally. The source also provides separately configured integrations that this local workflow does not require. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Account requirement for the standard local subtitle workflows | Opening, editing and saving local subtitle files and performing local SeConv conversions use local files. | no_login |
| UI | Standalone debugger CLI command | The app enables developer tools in DEBUG builds. The pinned project does not declare a separate debugger launch command. | no_debug |
