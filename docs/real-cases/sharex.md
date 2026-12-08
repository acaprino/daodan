# ShareX (`sharex`)

Written by `python tests/references/case_pages.py` from the references in `examples/sharex/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/ShareX/ShareX |
| commit | 9a806cad31da045b8d474f406a2ddc20280a86df |
| licence | GPL-3.0-only |
| why | Windows Avalonia desktop capture application with region capture and editing, local screenshots and history, screen recording, and optional destination-based upload. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 16 |
| flows | 7 |
| flow steps | 24 |
| modules | 18 |
| entry points | 4 |
| routes joined to callers | 0 |
| external calls | 1 |
| stores | 3 |
| declared commands | 11 |
| proposed commands | 0 |
| environment variables | 2 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ShareX | applicazione |  |  | Windows desktop tool for screen capture, image editing, recording and exporting files. | `[{"at": "ShareX/ShareX.csproj:7", "has": "Screen capture, file sharing and productivity tool"}]` | . |  |  |  |  |
| Desktop user | attore | external |  | Starts a capture from the client or its configured keyboard shortcut and chooses the intended result. | `[{"at": "ShareX/HotkeyManager.cs:227", "has": "HotkeyType.RectangleRegion"}]` |  |  |  |  |  |
| Avalonia capture app | applicazione |  | ShareX | Avalonia application presents capture options, task history and capture outcomes. | `[{"at": "ShareX/Program.cs:107", "has": "AvaloniaBootstrapper.Initialize(args"}]` | ShareX/Program.cs, ShareX/Presentation/MainWindow |  |  |  |  |
| Windows desktop | dispositivo | external |  | Interactive Windows desktop supplies screen images and displays capture selection. | `[{"at": "ShareX.ScreenCaptureLib/Screenshot.cs:56", "has": "CaptureHelpers.GetScreenBounds()"}]` |  |  |  |  |  |
| Capture hotkeys | funzionalità |  | Avalonia capture app | Resolves registered keyboard shortcuts into configured capture actions. | `[{"at": "ShareX/HotkeyManager.cs:97", "has": "HotkeyTrigger?.Invoke(hotkeySetting)"}]` | ShareX/HotkeyManager.cs |  |  |  |  |
| Region capture | funzionalità |  | ShareX | Freezes the selected monitor or full desktop, opens region selection and returns the chosen bitmap. | `[{"at": "ShareX/CaptureHelpers/CaptureRegion.cs:98", "has": "RegionCaptureIntegration.CaptureAsync(request)"}]` | ShareX/CaptureHelpers, ShareX.ScreenCaptureLib/Screenshot.cs, ShareX.ScreenCaptureLib/Presentation/RegionCapture |  |  |  |  |
| Image editing | schermata |  | ShareX | Lets users annotate and edit the image through the Avalonia editor integration. | `[{"at": "ShareX/WorkerTask.cs:593", "has": "TaskHelpers.AnnotateImage(Image, null, Info.TaskSettings, true)"}]` | ShareX.ImageEditor, ShareX.PhotoEditor |  |  |  |  |
| Capture task processing | funzionalità |  | ShareX | Processes the selected after-capture actions, including editing, saving and optional upload. | `[{"at": "ShareX/UploadManager.cs:368", "has": "WorkerTask.CreateImageUploaderTask("}]` | ShareX/UploadManager.cs, ShareX/WorkerTask.cs, ShareX/TaskManager.cs |  |  |  |  |
| Screenshot files | filesystem |  | ShareX | Screenshot files are retained in the configured screenshot directory. | `[{"at": "ShareX/Infrastructure/AppPaths.cs:96", "has": "Path.Combine(PersonalFolder, \"Screenshots\")"}]` | ShareX/Infrastructure/AppPaths.cs |  |  |  |  |
| Task history | database |  | ShareX | SQLite retains eligible history items including local file paths and destination results. | `[{"at": "ShareX/SettingManager.cs:275", "has": "new HistoryManagerSQLite(AppPaths.HistoryFilePath)"}]` | ShareX.HistoryLib |  |  |  |  |
| Application settings | filesystem |  | ShareX | Local JSON settings hold application choices and configured hotkeys. | `[{"at": "ShareX/SettingManager.cs:150", "has": "ApplicationConfig.Load(ApplicationConfigFilePath"}]` | ShareX/SettingManager.cs, ShareX/Infrastructure/PersonalPathManager.cs |  |  |  |  |
| Imgur | servizio o API | external |  | One optional image destination. Receives the user-selected image only when the configured task runs an allowed upload. | `[{"at": "ShareX.UploadersLib/ImageUploaders/Imgur.cs:309", "has": "SendRequestFileAsync(\"https://api.imgur.com/3/upload\""}]` |  | provider | User-selected image hosting | HTTPS upload through the Imgur integration |  |
| Screen recording | funzionalità |  | ShareX | Records the configured screen or region with Windows native capture or FFmpeg depending on task settings. | `[{"at": "ShareX/ScreenRecordManager.cs:292", "has": "RecordNativeAsync(path, captureWindow, taskSettings"}]` | ShareX/ScreenRecordManager.cs, ShareX.ScreenRecordingLib, ShareX.ScreenCaptureLib/ScreenRecording |  |  |  |  |
| Windows build and package | funzionalità |  | ShareX | The main solution builds release and debug Windows variants. A separate Setup program packages staged output. | `[{"at": ".github/workflows/build.yml:113", "has": "dotnet publish --no-build"}]` | ShareX.sln, Directory.build.props, Directory.Packages.props, ShareX.Setup |  |  |  |  |
| Resource tooling checks | funzionalità |  | ShareX | PowerShell scripts test localization tooling and validate translation catalogues and accent-resource conventions. | `[{"at": "Scripts/Test-ResxTools.ps1:15", "has": "function Assert("}]` | Scripts/Test-ResxTools.ps1, Scripts/ValidateTranslations.ps1, Scripts/ValidateAccentContrast.ps1 |  |  |  |  |
| Github Actions | servizio o API | external |  | Restores and builds the Windows SDK matrix. The branch build also publishes self-contained output. | `[{"at": ".github/workflows/pr.yml:60", "has": "dotnet build --no-restore"}]` |  | provider | Windows build and packaging checks | GitHub Actions workflow | github.actions |

## 4. Flows

### Initialize the desktop client

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, tecnico |
| nodes | Desktop user, Avalonia capture app, Application settings, Capture hotkeys, Windows desktop |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Desktop user | Open ShareX on the interactive Windows desktop. |

**Effects**

| node | what |
| --- | --- |
| Avalonia capture app | The app starts in its configured main window or tray mode. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Avalonia capture app | Start the desktop executable | attiva | ShareX/Program.cs:47 | Main( |
| 2 | Application settings | Avalonia capture app | Load saved application preferences and paths | legge | ShareX/SettingManager.cs:150 | ApplicationConfig.Load(ApplicationConfigFilePath |
| 3 | Avalonia capture app | Capture hotkeys | Initialize the native hotkey host | attiva | ShareX/Program.cs:136 | hotkeyHost.Initialize() |
| 4 | Avalonia capture app | Windows desktop | Initialize the tray and main window as configured | scrive | ShareX/Program.cs:142 | MainWindowIntegration.Initialize( |

### Capture a region and save it locally

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Desktop user, Capture hotkeys, Region capture, Windows desktop, Capture task processing, Image editing, Screenshot files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop user | Choose region capture and select the area. |

**Effects**

| node | what |
| --- | --- |
| Screenshot files | The selected after-capture save action produces a local image file. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Capture hotkeys | Trigger the configured region capture | attiva | ShareX/HotkeyManager.cs:65 | OnHotkeyTrigger(hotkeySetting) |
| 2 | Capture hotkeys | Region capture | Enter the selected region capture flow | attiva | ShareX/CaptureHelpers/CaptureRegion.cs:51 | ExecuteRegionCaptureAvaloniaAsync(taskSettings) |
| 3 | Windows desktop | Region capture | Read a frozen screen image | legge | ShareX/CaptureHelpers/CaptureRegion.cs:67 | screenshot.CaptureFullscreen() |
| 4 | Region capture | Capture task processing | Pass capture metadata and image to the task runner | trasferisce | ShareX/CaptureHelpers/CaptureBase.cs:156 | UploadManager.RunImageTask(metadata, taskSettings) |
| 5 | Capture task processing | Image editing | Optionally annotate the selected image | chiama | ShareX/WorkerTask.cs:593 | TaskHelpers.AnnotateImage( |
| 6 | Capture task processing | Screenshot files | Write the image to the selected screenshot path | scrive | ShareX/WorkerTask.cs:646 | imageData.Write(Info.FilePath) |

### Record the desktop region

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Desktop user, Screen recording, Windows desktop, Capture task processing |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop user | Configure and start a desktop recording. |

**Effects**

| node | what |
| --- | --- |
| Capture task processing | The completed recording path is available to subsequent local actions. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Screen recording | Start a configured screen recording | attiva | ShareX/ScreenRecordManager.cs:66 | StartRecording(outputType, taskSettings, startMethod) |
| 2 | Windows desktop | Screen recording | Read frames from the configured desktop capture target | legge | ShareX.ScreenRecordingLib/ScreenRecorder.cs:171 | GraphicsCapture.GetTargets(options |
| 3 | Screen recording | Capture task processing | Offer the saved recording path to the configured after-capture actions | trasferisce | ShareX/ScreenRecordManager.cs:469 | TaskHelpers.ShowAfterCaptureWindow(taskSettings |

### Record task history when enabled

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Capture task processing, Task history, Avalonia capture app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Capture task processing | A capture task completes and matches the configured history rules. |

**Effects**

| node | what |
| --- | --- |
| Avalonia capture app | The qualifying item appears in the local history view. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Capture task processing | Task history | Append eligible results to the application history | scrive | ShareX/TaskManager.cs:444 | ApplicationState.HistoryManager.AppendHistoryItem(historyItem) |
| 2 | Task history | Avalonia capture app | Read stored history items for the history viewer | legge | ShareX.HistoryLib/Managers/HistoryManagerSQLite.cs:91 | SELECT * FROM History; |

### Upload only when the task selects a destination

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Avalonia capture app, Capture task processing, Imgur |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Avalonia capture app | Choose a configured workflow that includes upload to an authorized destination. |

**Effects**

| node | what |
| --- | --- |
| Avalonia capture app | The task displays the result URL. Local capture workflows do not require an upload service. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Avalonia capture app | Capture task processing | Include an upload action in the chosen workflow | attiva | ShareX/Presentation/AfterCapture/AfterCaptureGoals.cs:127 | tasks.Add(AfterCaptureTasks.UploadImageToHost) |
| 2 | Capture task processing | Imgur | Send selected media through the configured Imgur integration after upload policy and any configured confirmation | chiama | ShareX.UploadersLib/ImageUploaders/Imgur.cs:309 | SendRequestFileAsync("https://api.imgur.com/3/upload" |
| 3 | Imgur | Capture task processing | Read the result link for the completed task | trasferisce | ShareX.UploadersLib/ImageUploaders/Imgur.cs:322 | !string.IsNullOrEmpty(imageData.link) |
| 4 | Capture task processing | Avalonia capture app | Return the capture outcome to the desktop task list | trasferisce | ShareX/TaskManager.cs:213 | RecentManager.Add(task) |

### Restore, build and package the Windows matrix

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Windows build and package, ShareX |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | A pull request or branch workflow triggers the configured Windows builds. |

**Effects**

| node | what |
| --- | --- |
| Windows build and package | Build outputs feed the documented package stage for the branch workflow. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Windows build and package | Restore the selected Windows runtime packages | attiva | .github/workflows/pr.yml:53 | dotnet restore --runtime |
| 2 | Github Actions | Windows build and package | Build the solution for the configured variant | chiama | .github/workflows/pr.yml:60 | dotnet build --no-restore |
| 3 | Windows build and package | ShareX | Publish the self-contained desktop application | scrive | .github/workflows/build.yml:113 | dotnet publish --no-build |

### Check localization resources

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Desktop user, Resource tooling checks, ShareX |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Desktop user | Run the resource checks from the development checkout. |

**Effects**

| node | what |
| --- | --- |
| Resource tooling checks | Reports resource-tooling assertions and validation results. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Resource tooling checks | Run the fixture-driven PowerShell resource tooling checks | attiva | Scripts/Test-ResxTools.ps1:1 | #requires -Version 7.2 |
| 2 | ShareX | Resource tooling checks | Read the checked-in translation catalogues for validation | legge | Scripts/ValidateTranslations.ps1:193 | function Read-ResourceCatalog( |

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
| dotnet-project | ShareX.Avalonia | ShareX.Avalonia/ShareX.Avalonia.csproj |
| dotnet-project | ShareX.HelpersLib | ShareX.HelpersLib/ShareX.HelpersLib.csproj |
| dotnet-project | ShareX.HistoryLib | ShareX.HistoryLib/ShareX.HistoryLib.csproj |
| dotnet-project | ShareX.Icons | ShareX.Icons/ShareX.Icons.csproj |
| dotnet-project | ShareX.ImageEditor.App | ShareX.ImageEditor.App/ShareX.ImageEditor.App.csproj |
| dotnet-project | ShareX.ImageEditor | ShareX.ImageEditor/ShareX.ImageEditor.csproj |
| dotnet-project | ShareX.ImageEffectsLib | ShareX.ImageEffectsLib/ShareX.ImageEffectsLib.csproj |
| dotnet-project | ShareX.NativeMessagingHost | ShareX.NativeMessagingHost/ShareX.NativeMessagingHost.csproj |
| dotnet-project | ShareX.OCR | ShareX.OCR/ShareX.OCR.csproj |
| dotnet-project | ShareX.PhotoEditor | ShareX.PhotoEditor/ShareX.PhotoEditor.csproj |
| dotnet-project | ShareX.PixelEditor | ShareX.PixelEditor/ShareX.PixelEditor.csproj |
| dotnet-project | ShareX.ScreenCaptureLib | ShareX.ScreenCaptureLib/ShareX.ScreenCaptureLib.csproj |
| dotnet-project | ShareX.ScreenRecordingLib | ShareX.ScreenRecordingLib/ShareX.ScreenRecordingLib.csproj |
| dotnet-project | ShareX.Setup | ShareX.Setup/ShareX.Setup.csproj |
| dotnet-project | ShareX.Steam | ShareX.Steam/ShareX.Steam.csproj |
| dotnet-project | ShareX.Tools | ShareX.Tools/ShareX.Tools.csproj |
| dotnet-project | ShareX.UploadersLib | ShareX.UploadersLib/ShareX.UploadersLib.csproj |
| dotnet-project | ShareX | ShareX/ShareX.csproj |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | target_framework | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ShareX.Avalonia | module | library |  | no | ShareX.Avalonia | dotnet | ShareX.Avalonia/ShareX.Avalonia.csproj |  | csharp, xml | dotnet, nuget, avalonia, skiasharp | net11.0 | Shared Avalonia UI layer of ShareX: theming, controls, imaging and input helpers used by the other projects. |
| ShareX.HelpersLib | module | library |  | no | ShareX.HelpersLib | dotnet | ShareX.HelpersLib/ShareX.HelpersLib.csproj |  | csharp, xml | dotnet, nuget | net11.0-windows | General helpers of ShareX: file, native interop, settings and localization utilities. |
| ShareX.HistoryLib | module | library |  | no | ShareX.HistoryLib | dotnet | ShareX.HistoryLib/ShareX.HistoryLib.csproj |  | csharp, xml | dotnet, nuget, sqlite, avalonia | net11.0-windows | Capture and upload history of ShareX stored in SQLite, with its views. |
| ShareX.Icons | module | library |  | no | ShareX.Icons | dotnet | ShareX.Icons/ShareX.Icons.csproj |  | csharp, xml | dotnet, nuget | net11.0 | SVG icon packs of ShareX embedded as resources, with the catalog and Avalonia drawing code. |
| ShareX.ImageEditor.App | support | example |  | no | ShareX.ImageEditor.App | dotnet | ShareX.ImageEditor.App/ShareX.ImageEditor.App.csproj |  | csharp, xml | dotnet, nuget, avalonia | net11.0 | Standalone Avalonia host that opens the ShareX image editor on its own, outside the delivered application. |
| ShareX.ImageEditor | module | library |  | no | ShareX.ImageEditor | dotnet | ShareX.ImageEditor/ShareX.ImageEditor.csproj |  | csharp, xml | dotnet, nuget, avalonia, skiasharp | net11.0 | Avalonia image editor of ShareX: annotation tools, image effects and the editor window. |
| ShareX.ImageEffectsLib | module | library |  | no | ShareX.ImageEffectsLib | dotnet | ShareX.ImageEffectsLib/ShareX.ImageEffectsLib.csproj |  | csharp, xml | dotnet, nuget | net11.0-windows | Image effects and effect presets of ShareX with their configuration UI. |
| ShareX.NativeMessagingHost | module | cli |  | yes | ShareX.NativeMessagingHost | dotnet | ShareX.NativeMessagingHost/ShareX.NativeMessagingHost.csproj |  | csharp, xml | dotnet, nuget | net11.0-windows | Native messaging host that receives data from the ShareX browser extension and passes it to ShareX.exe. |
| ShareX.OCR | module | library |  | no | ShareX.OCR | dotnet | ShareX.OCR/ShareX.OCR.csproj |  | csharp, xml | dotnet, nuget, onnxruntime, skiasharp | net11.0 | Offline OCR using PaddleOCR ONNX models. |
| ShareX.PhotoEditor | module | library |  | no | ShareX.PhotoEditor | dotnet | ShareX.PhotoEditor/ShareX.PhotoEditor.csproj |  | csharp, xml | dotnet, nuget, avalonia, skiasharp | net11.0-windows | Avalonia photo editor of ShareX built on the image editor. |
| ShareX.PixelEditor | module | library |  | no | ShareX.PixelEditor | dotnet | ShareX.PixelEditor/ShareX.PixelEditor.csproj |  | csharp, xml | dotnet, nuget, avalonia, skiasharp | net11.0-windows | Avalonia pixel art editor of ShareX built on the photo editor. |
| ShareX.ScreenCaptureLib | module | library |  | no | ShareX.ScreenCaptureLib | dotnet | ShareX.ScreenCaptureLib/ShareX.ScreenCaptureLib.csproj |  | csharp, xml | dotnet, nuget, direct3d11, gdi | net11.0-windows | Screen and region capture of ShareX using Direct3D 11 and GDI. |
| ShareX.ScreenRecordingLib | module | library |  | no | ShareX.ScreenRecordingLib | dotnet | ShareX.ScreenRecordingLib/ShareX.ScreenRecordingLib.csproj |  | csharp, xml | dotnet, nuget, mediafoundation, direct3d11 | net11.0-windows10.0.22621.0 | Windows-native GPU screen recording and WASAPI audio capture with Media Foundation. |
| ShareX.Setup | support | tooling |  | no | ShareX.Setup | dotnet | ShareX.Setup/ShareX.Setup.csproj |  | csharp, xml | dotnet, nuget, inno setup | net11.0-windows | Release tool that packages ShareX into the installer, portable, Steam and Microsoft Store outputs. |
| ShareX.Steam | module | cli |  | yes | ShareX.Steam | dotnet | ShareX.Steam/ShareX.Steam.csproj |  | csharp, xml | dotnet, nuget, net framework | net48 | Steam launcher of ShareX that installs updates from the Steam folder and starts ShareX.exe. |
| ShareX.Tools | module | library |  | no | ShareX.Tools | dotnet | ShareX.Tools/ShareX.Tools.csproj |  | csharp, xml | dotnet, nuget | net11.0-windows | Utility tool windows of ShareX such as the color picker, window inspector, monitor test and remote storage browser. |
| ShareX.UploadersLib | module | library |  | no | ShareX.UploadersLib | dotnet | ShareX.UploadersLib/ShareX.UploadersLib.csproj |  | csharp, xml | dotnet, nuget, http, fluentftp, ssh.net | net11.0-windows | Upload destinations of ShareX: HTTP, FTP, SFTP and custom uploaders. |
| ShareX | module | app | desktop | yes | ShareX | dotnet | ShareX/ShareX.csproj |  | csharp, xml | dotnet, nuget, avalonia, skiasharp, win32 | net11.0-windows10.0.22621.0 | Main ShareX application: an Avalonia desktop app for screen capture, recording, editing, history and upload to configured destinations. |

## 7. Edges between modules

| kind | from | to | at |
| --- | --- | --- | --- |
| project-reference | ShareX.Avalonia | ShareX.Icons | ShareX.Avalonia/ShareX.Avalonia.csproj |
| project-reference | ShareX.HelpersLib | ShareX.Avalonia | ShareX.HelpersLib/ShareX.HelpersLib.csproj |
| project-reference | ShareX.HistoryLib | ShareX.Avalonia | ShareX.HistoryLib/ShareX.HistoryLib.csproj |
| project-reference | ShareX.HistoryLib | ShareX.HelpersLib | ShareX.HistoryLib/ShareX.HistoryLib.csproj |
| project-reference | ShareX.ImageEditor.App | ShareX.Avalonia | ShareX.ImageEditor.App/ShareX.ImageEditor.App.csproj |
| project-reference | ShareX.ImageEditor.App | ShareX.ImageEditor | ShareX.ImageEditor.App/ShareX.ImageEditor.App.csproj |
| project-reference | ShareX.ImageEditor | ShareX.Avalonia | ShareX.ImageEditor/ShareX.ImageEditor.csproj |
| project-reference | ShareX.ImageEffectsLib | ShareX.Avalonia | ShareX.ImageEffectsLib/ShareX.ImageEffectsLib.csproj |
| project-reference | ShareX.ImageEffectsLib | ShareX.HelpersLib | ShareX.ImageEffectsLib/ShareX.ImageEffectsLib.csproj |
| project-reference | ShareX.NativeMessagingHost | ShareX.HelpersLib | ShareX.NativeMessagingHost/ShareX.NativeMessagingHost.csproj |
| project-reference | ShareX.PhotoEditor | ShareX.Avalonia | ShareX.PhotoEditor/ShareX.PhotoEditor.csproj |
| project-reference | ShareX.PhotoEditor | ShareX.HelpersLib | ShareX.PhotoEditor/ShareX.PhotoEditor.csproj |
| project-reference | ShareX.PhotoEditor | ShareX.ImageEditor | ShareX.PhotoEditor/ShareX.PhotoEditor.csproj |
| project-reference | ShareX.PixelEditor | ShareX.Avalonia | ShareX.PixelEditor/ShareX.PixelEditor.csproj |
| project-reference | ShareX.PixelEditor | ShareX.HelpersLib | ShareX.PixelEditor/ShareX.PixelEditor.csproj |
| project-reference | ShareX.PixelEditor | ShareX.PhotoEditor | ShareX.PixelEditor/ShareX.PixelEditor.csproj |
| project-reference | ShareX.ScreenCaptureLib | ShareX.Avalonia | ShareX.ScreenCaptureLib/ShareX.ScreenCaptureLib.csproj |
| project-reference | ShareX.ScreenCaptureLib | ShareX.HelpersLib | ShareX.ScreenCaptureLib/ShareX.ScreenCaptureLib.csproj |
| project-reference | ShareX.ScreenCaptureLib | ShareX.ImageEditor | ShareX.ScreenCaptureLib/ShareX.ScreenCaptureLib.csproj |
| project-reference | ShareX.ScreenRecordingLib | ShareX.HelpersLib | ShareX.ScreenRecordingLib/ShareX.ScreenRecordingLib.csproj |
| project-reference | ShareX.Setup | ShareX.HelpersLib | ShareX.Setup/ShareX.Setup.csproj |
| project-reference | ShareX.Tools | ShareX.Avalonia | ShareX.Tools/ShareX.Tools.csproj |
| project-reference | ShareX.Tools | ShareX.HelpersLib | ShareX.Tools/ShareX.Tools.csproj |
| project-reference | ShareX.Tools | ShareX.OCR | ShareX.Tools/ShareX.Tools.csproj |
| project-reference | ShareX.UploadersLib | ShareX.Avalonia | ShareX.UploadersLib/ShareX.UploadersLib.csproj |
| project-reference | ShareX.UploadersLib | ShareX.HelpersLib | ShareX.UploadersLib/ShareX.UploadersLib.csproj |
| project-reference | ShareX | ShareX.Avalonia | ShareX/ShareX.csproj |
| project-reference | ShareX | ShareX.Tools | ShareX/ShareX.csproj |
| project-reference | ShareX | ShareX.HistoryLib | ShareX/ShareX.csproj |
| project-reference | ShareX | ShareX.ImageEditor | ShareX/ShareX.csproj |
| project-reference | ShareX | ShareX.PhotoEditor | ShareX/ShareX.csproj |
| project-reference | ShareX | ShareX.PixelEditor | ShareX/ShareX.csproj |
| project-reference | ShareX | ShareX.ImageEffectsLib | ShareX/ShareX.csproj |
| project-reference | ShareX | ShareX.NativeMessagingHost | ShareX/ShareX.csproj |
| project-reference | ShareX | ShareX.ScreenCaptureLib | ShareX/ShareX.csproj |
| project-reference | ShareX | ShareX.ScreenRecordingLib | ShareX/ShareX.csproj |
| project-reference | ShareX | ShareX.HelpersLib | ShareX/ShareX.csproj |
| project-reference | ShareX | ShareX.UploadersLib | ShareX/ShareX.csproj |

## 8. External services and projects

| name | type | used_by | registry |
| --- | --- | --- | --- |
| Imgur | servizio o API | ShareX.UploadersLib/ImageUploaders/Imgur.cs:309 |  |
| Github Actions | servizio o API | .github/workflows/build.yml:1, .github/workflows/pr.yml:1 | github.actions |

## 9. Entry points

### main

| name | module | at | symbol |
| --- | --- | --- | --- |
| Capture application | ShareX | ShareX/Program.cs:47 | ShareX/Program.cs::Main |
| Standalone editor | ShareX.ImageEditor.App | ShareX.ImageEditor.App/Program.cs:37 | ShareX.ImageEditor.App/Program.cs::Main |
| Packaging helper | ShareX.Setup | ShareX.Setup/Program.cs:95 | ShareX.Setup/Program.cs::Main |

### test

| name | module | at |
| --- | --- | --- |
| Resource tooling tests | ShareX | Scripts/Test-ResxTools.ps1:15 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | caller | operation |
| --- | --- | --- | --- |
| HTTPS upload | Imgur | ShareX.UploadersLib/ImageUploaders/Imgur.cs:309 | Send a user-selected image to the configured Imgur destination |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Screenshot files | local images | ShareX/Infrastructure/AppPaths.cs:96 |  | ShareX/WorkerTask.cs:646 |
| Task history | SQLite | ShareX/Infrastructure/AppPaths.cs:50 | ShareX.HistoryLib/Managers/HistoryManagerSQLite.cs:91 | ShareX/TaskManager.cs:444, ShareX.HistoryLib/Managers/HistoryManagerSQLite.cs:145 |
| Application settings | local JSON | ShareX/SettingManager.cs:150 | ShareX/SettingManager.cs:150, ShareX/SettingManager.cs:189 | ShareX/SettingManager.cs:368, ShareX/SettingManager.cs:379 |

## 13. Configuration

| name | at |
| --- | --- |
| Central NuGet version definitions | Directory.Packages.props:3 |
| Supported Windows runtime architecture mappings | Directory.build.props:13 |
| Personal data path selection | ShareX/Infrastructure/AppPaths.cs:46 |
| After-capture task selection | ShareX/Presentation/AfterCapture/AfterCaptureGoals.cs:107 |
| Optional upload confirmation | ShareX/WorkerTask.cs:395 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | whole_system | also_in | needs | before | targets | surface | runner | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | dotnet, restore, --runtime, ${{ env.RUNTIME_ID }}, ${{ env.SOLUTION_FILE_PATH }} | ci | dichiarato | .github/workflows/pr.yml:53 | dotnet restore --runtime | Restore NuGet packages for the selected Windows runtime and main solution. | not measured | yes | .github/workflows/build.yml:101 | `{"tools": [{"name": "Windows .NET SDK 11.0.x as configured in CI", "at": ".github/workflows/pr.yml:43"}], "env": [{"name": "RUNTIME_ID", "at": ".github/workflows/pr.yml:49"}, {"name": "SOLUTION_FILE_PATH", "at": ".github/workflows/pr.yml:34"}]}` |  |  |  |  |  |
| prepares | ShareX.Setup |  | . | dotnet, restore, --runtime, win-x64, ShareX.Setup/ShareX.Setup.csproj | ci | dichiarato | .github/workflows/pr.yml:56 | dotnet restore --runtime "win-x64" | Restore x64 packages for the setup helper in ARM64 build jobs. | not measured |  | .github/workflows/build.yml:104 | `{"tools": [{"name": "Windows .NET SDK 11.0.x as configured in CI", "at": ".github/workflows/pr.yml:43"}]}` |  |  |  |  |  |
| builds |  |  | . | dotnet, build, --no-restore, --configuration, ${{ matrix.configuration }}, -p:Platform=${{ matrix.platform }}, --self-contained, true, /m, ${{ env.SOLUTION_FILE_PATH }} | ci | dichiarato | .github/workflows/pr.yml:60 | dotnet build --no-restore | Build the restored solution for the selected configuration and architecture. Steam jobs build x64 only. | not measured | yes | .github/workflows/build.yml:108 | `{"tools": [{"name": "Windows .NET SDK 11.0.x as configured in CI", "at": ".github/workflows/pr.yml:43"}], "env": [{"name": "SOLUTION_FILE_PATH", "at": ".github/workflows/pr.yml:34"}]}` | `[{"argv": ["dotnet", "restore", "--runtime", "${{ env.RUNTIME_ID }}", "${{ env.SOLUTION_FILE_PATH }}"], "root": ".", "declared_in": ".github/workflows/pr.yml:53"}]` | ShareX.Avalonia, ShareX.HelpersLib, ShareX.HistoryLib, ShareX.Icons, ShareX.ImageEditor, ShareX.ImageEffectsLib, ShareX.OCR, ShareX.PhotoEditor, ShareX.PixelEditor, ShareX.ScreenCaptureLib, ShareX.ScreenRecordingLib, ShareX.Tools, ShareX.UploadersLib |  |  |  |
| builds | ShareX |  | . | dotnet, publish, --no-build, --configuration, ${{ matrix.configuration }}, -p:Platform=${{ matrix.platform }}, --self-contained, true, -o, ShareX/bin/${{ matrix.configuration }}/${{ env.RUNTIME_ID }}, ShareX/ShareX.csproj | ci | dichiarato | .github/workflows/build.yml:113 | dotnet publish --no-build | Publish the already-built desktop app as self-contained output under its configuration and Windows runtime folder. | not measured |  |  | `{"tools": [{"name": "Windows .NET SDK 11.0.x as configured in CI", "at": ".github/workflows/pr.yml:43"}], "env": [{"name": "RUNTIME_ID", "at": ".github/workflows/build.yml:62"}]}` | `[{"argv": ["dotnet", "restore", "--runtime", "${{ env.RUNTIME_ID }}", "${{ env.SOLUTION_FILE_PATH }}"], "root": ".", "declared_in": ".github/workflows/build.yml:101"}, {"argv": ["dotnet", "build", "--no-restore", "--configuration", "${{ matrix.configuration }}", "-p:Platform=${{ matrix.platform }}", "--self-contained", "true", "/m", "${{ env.SOLUTION_FILE_PATH }}"], "root": ".", "declared_in": ".github/workflows/build.yml:108"}]` |  |  |  |  |
| builds | ShareX.Setup |  | . | dotnet, build, --configuration, ${{ matrix.configuration }}, -p:Platform=x64, --self-contained, true, ShareX.Setup/ShareX.Setup.csproj | ci | dichiarato | .github/workflows/build.yml:188 | dotnet build --configuration | Build the package helper as an x64 executable for execution on the Windows runner. | not measured |  |  | `{"tools": [{"name": "Windows .NET SDK 11.0.x as configured in CI", "at": ".github/workflows/pr.yml:43"}]}` |  |  |  |  |  |
| builds | ShareX.Setup |  | . | ShareX.Setup/bin/${{ matrix.configuration }}/win-x64/ShareX.Setup.exe, -silent, -job, ${{ matrix.configuration }}, -platform, ${{ matrix.platform }} | ci | dichiarato | .github/workflows/build.yml:193 | ShareX.Setup.exe" -silent -job | Package the prepared desktop outputs using the selected Windows configuration and target architecture. | not measured |  |  | `{"tools": [{"name": "Windows .NET SDK 11.0.x as configured in CI", "at": ".github/workflows/pr.yml:43"}, {"name": "Inno Setup for the desktop installer recipe", "at": "ShareX.Setup/Program.cs:273"}]}` | `[{"argv": ["dotnet", "publish", "--no-build", "--configuration", "${{ matrix.configuration }}", "-p:Platform=${{ matrix.platform }}", "--self-contained", "true", "-o", "ShareX/bin/${{ matrix.configuration }}/${{ env.RUNTIME_ID }}", "ShareX/ShareX.csproj"], "root": ".", "declared_in": ".github/workflows/build.yml:113"}, {"argv": ["dotnet", "build", "--configuration", "${{ matrix.configuration }}", "-p:Platform=x64", "--self-contained", "true", "ShareX.Setup/ShareX.Setup.csproj"], "root": ".", "declared_in": ".github/workflows/build.yml:188"}]` |  |  |  |  |
| starts | ShareX.ImageEditor.App | Image editing | ShareX.ImageEditor.App | dotnet, run | convention | dichiarato | ShareX.ImageEditor.App/ShareX.ImageEditor.App.csproj:4 | <OutputType>WinExe</OutputType> | Propose launching the stand-alone desktop editor from its companion project. | not measured |  |  | `{"tools": [{"name": "Windows .NET SDK 11.0.x as configured in CI", "at": ".github/workflows/pr.yml:43"}], "devices": [{"name": "Interactive Windows desktop compatible with the main project platform", "at": "ShareX/ShareX.csproj:8"}]}` |  |  | desktop |  |  |
| tests |  |  | . | pwsh, -NoProfile, -File, Scripts/Test-ResxTools.ps1 | convention | dichiarato | Scripts/Test-ResxTools.ps1:1 | #requires -Version 7.2 | Run fixture-driven resource tooling assertions in a temporary artifact area. | not measured | yes |  | `{"tools": [{"name": "PowerShell 7.2 or newer for the resource test harness", "at": "Scripts/Test-ResxTools.ps1:1"}]}` |  |  |  | PowerShell resource fixture assertions | integration |
| starts | ShareX.NativeMessagingHost |  | ShareX.NativeMessagingHost | dotnet, run | convention | dichiarato | ShareX.NativeMessagingHost/ShareX.NativeMessagingHost.csproj:5 | <OutputType>WinExe</OutputType> | Runs the native messaging host from source with the .NET CLI. | not measured |  |  |  |  |  |  |  |  |
| starts | ShareX.Steam |  | ShareX.Steam | dotnet, run | convention | dichiarato | ShareX.Steam/ShareX.Steam.csproj:4 | <OutputType>WinExe</OutputType> | Runs the Steam launcher from source with the .NET CLI. | not measured |  |  |  |  |  |  |  |  |
| starts | ShareX |  | ShareX | dotnet, run | convention | dichiarato | ShareX/ShareX.csproj:4 | <OutputType>WinExe</OutputType> | Runs the Avalonia desktop app from source with the .NET CLI. | not measured |  |  |  |  |  | desktop |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOLUTION_FILE_PATH | Selects the primary solution for the CI restore and build steps. | no | no | .github/workflows/pr.yml:53, .github/workflows/pr.yml:60, .github/workflows/build.yml:101 |  | ShareX, ShareX.Setup | prepares, builds | `[{"where": "ci", "how": "literal", "at": ".github/workflows/pr.yml:34"}, {"where": "ci", "how": "literal", "at": ".github/workflows/build.yml:42"}]` |
| RUNTIME_ID | The CI matrix maps x64 and ARM64 to the corresponding win-x64 or win-arm64 runtime used for restore and publish. | no | no | .github/workflows/pr.yml:53, .github/workflows/build.yml:113 |  | ShareX, ShareX.Setup | prepares, builds | `[{"where": "ci", "how": "reference", "at": ".github/workflows/pr.yml:49"}, {"where": "ci", "how": "reference", "at": ".github/workflows/build.yml:62"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Desktop end-to-end verification | The source describes capture and packaging, and includes resource-tooling checks. The pinned Windows CI steps establish compilation. |

### Of the graph

| what | why |
| --- | --- |
| No public application HTTP routes | ShareX is a GUI capture client. Optional desktop IPC and outbound destination integrations are separate from an application server. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Project-declared command-line debugger launch | The main window provides access to the application debug log, and the solution exposes a Debug build configuration. | no_debug |
|  | Credentials for optional configured upload destinations | Account or service setup belongs to the selected destination. A standard local screen capture does not require destination credentials. | outside_repository |
|  | Translation and accent contrast checks. | Scripts/ValidateTranslations.ps1 and Scripts/ValidateAccentContrast.ps1 validate resource conventions. Scripts/Test-ResxTools.ps1 is the fixture-driven test harness. | other_kind |
| ShareX | Tests of the ShareX application | No test project in ShareX.sln and no test file under ShareX; Scripts/Test-ResxTools.ps1 tests the resource scripts, not the application. | no_tests |
| ShareX.NativeMessagingHost | Tests of the native messaging host | No test file under ShareX.NativeMessagingHost and no test project in ShareX.sln. | no_tests |
| ShareX.Steam | Tests of the Steam launcher | No test file under ShareX.Steam and no test project in ShareX.sln. | no_tests |
