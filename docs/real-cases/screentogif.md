# ScreenToGif (`screentogif`)

Written by `python tests/references/case_pages.py` from the references in `examples/screentogif/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/NickeManarin/ScreenToGif |
| commit | a4d0a67c2131cd048ceec86cd40afc2f1a06f2fd |
| licence | MS-PL |
| why | Windows-only .NET 9 / WPF native desktop application in a multi-project Visual Studio solution with Central Package Management, Direct3D11/DirectShow/Win32 interop, local filesystem project storage, external CLI/DLL codecs (FFmpeg, Gifski), OAuth cloud uploaders, and a separate .NET 8 WPF companion Translator app. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 61 |
| flows | 21 |
| flow steps | 151 |
| modules | 7 |
| entry points | 68 |
| routes joined to callers | 0 |
| external calls | 32 |
| stores | 13 |
| declared commands | 13 |
| proposed commands | 1 |
| environment variables | 7 |
| of which secret | 2 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ScreenToGif | altro |  |  |  | Windows desktop screen, webcam, and sketchboard recorder with an integrated frame editor, multi-format encoder, cloud uploaders, auto-updater, and standalone localization translator. | GifRecorder.sln, Directory.Build.props, Directory.Packages.props, ScreenToGif, ScreenToGif.Model, ScreenToGif.Native, ScreenToGif.Util, ScreenToGif.ViewModel, ScreenToGif.Test, Other, .github | `[{"at": "GifRecorder.sln:16", "has": "ScreenToGif\\ScreenToGif.csproj"}, {"at": "Directory.Build.props:15", "has": "Screen, webcam and sketchboard recorder, with integrated editor!"}]` |  |  |  |  |  |
| Desktop app | applicazione |  | ScreenToGif | Windows PC | The main .NET 9 WPF desktop application hosting the launcher, screen/webcam/board recorders, frame editor, encoder status window, options, updater, feedback dialog, and notification tray icon. | ScreenToGif | `[{"at": "ScreenToGif/ScreenToGif.csproj:5", "has": "<OutputType>WinExe</OutputType>"}, {"at": "ScreenToGif/App.xaml:8", "has": "Startup=\"App_Startup\""}]` |  |  |  |  |  |
| Translator app | applicazione |  | ScreenToGif | Windows PC | Standalone .NET 8 WPF companion utility for fetching, editing, and exporting ScreenToGif XAML string resource localizations. | Other/Translator | `[{"at": "Other/Translator/Translator.csproj:4", "has": "<OutputType>WinExe</OutputType>"}, {"at": "Other/Translator/TranslatorWindow.xaml:6", "has": "Title=\"ScreenToGif - Translator\""}]` |  |  |  |  |  |
| Domain model library | altro |  | ScreenToGif |  | Shared .NET 9 class library (ScreenToGif.Domain) declaring enums, domain models, interfaces, events, exceptions, structs, and base view models. | ScreenToGif.Model | `[{"at": "ScreenToGif.Model/ScreenToGif.Domain.csproj:3", "has": "<TargetFramework>net9.0-windows7.0</TargetFramework>"}]` |  |  |  |  |  |
| Native interop library | altro |  | ScreenToGif |  | Windows P/Invoke wrapper library exposing User32, Gdi32, DwmApi, Kernel32, ShCore, Shell32, WinMm, monitor DPI enumeration, global hotkeys, and native structs. | ScreenToGif.Native | `[{"at": "ScreenToGif.Native/ScreenToGif.Native.csproj:3", "has": "<TargetFramework>net9.0-windows7.0</TargetFramework>"}, {"at": "ScreenToGif.Native/External/User32.cs:1", "has": "using"}]` |  |  |  |  |  |
| Utilities and codecs library | altro |  | ScreenToGif |  | Shared runtime library providing GIF/APNG/PSD codecs, Gifski P/Invoke interop, XAML user settings and migrations, named-pipe IPC channels, CLI argument parsing, logging, and HTTP/GitHub/localization helpers. | ScreenToGif.Util | `[{"at": "ScreenToGif.Util/ScreenToGif.Util.csproj:3", "has": "<TargetFramework>net9.0-windows7.0</TargetFramework>"}, {"at": "ScreenToGif.Util/Settings/UserSettings.cs:30", "has": "public class UserSettings"}]` |  |  |  |  |  |
| View models and presets library | altro |  | ScreenToGif |  | MVVM view models for recorders, editor, video import, plugin management, export presets, upload presets, and automated tasks. | ScreenToGif.ViewModel | `[{"at": "ScreenToGif.ViewModel/ScreenToGif.ViewModel.csproj:3", "has": "<TargetFramework>net9.0-windows7.0</TargetFramework>"}, {"at": "ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:16", "has": "class PluginSettingsViewModel"}]` |  |  |  |  |  |
| Test suite | altro |  | ScreenToGif |  | xUnit test project checking WCAG theme contrast across WPF color dictionaries, bitmap frame difference calculation, and live Yandex.Disk upload. | ScreenToGif.Test | `[{"at": "ScreenToGif.Test/ScreenToGif.Test.csproj:13", "has": "xunit"}, {"at": "ScreenToGif.Test/A11Y/ThemeContrastTests.cs:68", "has": "ThemeContrastShouldMeetWCAG"}]` |  |  |  |  |  |
| Repository automation | altro |  | ScreenToGif |  | GitHub workflow, funding metadata, and issue templates maintained in the repository. | .github | `[{"at": ".github/workflows/discord-releases.yml:2", "has": "Discord"}]` |  |  |  |  |  |
| StartUp | schermata |  | Desktop app | Windows PC | Launcher window with buttons and shortcuts to open Screen Recorder, Webcam Recorder, Board Recorder, Editor, Options, or a pending update. | ScreenToGif/Windows/Other/Startup.xaml, ScreenToGif/Windows/Other/Startup.xaml.cs | `[{"at": "ScreenToGif/Windows/Other/Startup.xaml:5", "has": "S.StartUp.Title"}, {"at": "ScreenToGif/Windows/Other/Startup.xaml:61", "has": "OpenRecorder"}]` |  |  |  |  |  |
| Screen Recorder | schermata |  | Desktop app | Windows PC | Classic and modern screen capture windows with region selection, magnifier, frame-rate controls, pause/discard, and stop handoff to the Editor. | ScreenToGif/Windows/Recorder.xaml, ScreenToGif/Windows/Recorder.xaml.cs, ScreenToGif/Windows/NewRecorder.xaml, ScreenToGif/Windows/NewRecorder.xaml.cs, ScreenToGif/Windows/Other/RegionSelection.xaml, ScreenToGif/Windows/Other/RegionSelection.xaml.cs, ScreenToGif/Windows/Other/RegionSelector.xaml, ScreenToGif/Windows/Other/RegionSelector.xaml.cs, ScreenToGif/Windows/Other/RegionMagnifier.xaml, ScreenToGif/Windows/Other/RegionMagnifier.xaml.cs | `[{"at": "ScreenToGif/Windows/Recorder.xaml.cs:37", "has": "public partial class Recorder"}, {"at": "ScreenToGif/Windows/NewRecorder.xaml.cs:35", "has": "public partial class NewRecorder"}]` |  |  |  |  |  |
| Webcam Recorder | schermata |  | Desktop app | Windows PC | Live webcam preview and frame recorder window that enumerates DirectShow video devices and captures frames to a project. | ScreenToGif/Windows/Webcam.xaml, ScreenToGif/Windows/Webcam.xaml.cs, ScreenToGif/Controls/WebcamControl.xaml, ScreenToGif/Controls/WebcamControl.xaml.cs | `[{"at": "ScreenToGif/Windows/Webcam.xaml:8", "has": "S.Webcam.Title"}, {"at": "ScreenToGif/Windows/Webcam.xaml.cs:340", "has": "RecordPauseButton_Click"}]` |  |  |  |  |  |
| Board Recorder | schermata |  | Desktop app | Windows PC | Interactive InkCanvas sketchboard window that records freehand drawings as PNG frames into a project. | ScreenToGif/Windows/Board.xaml, ScreenToGif/Windows/Board.xaml.cs | `[{"at": "ScreenToGif/Windows/Board.xaml:9", "has": "S.Board.Title"}, {"at": "ScreenToGif/Windows/Board.xaml.cs:136", "has": "private void RecordPause()"}]` |  |  |  |  |  |
| Editor | schermata |  | Desktop app | Windows PC | Main frame-by-frame editing workspace for loading recordings and media, importing video frames, editing/undoing frames, configuring export presets, and launching encoding. | ScreenToGif/Windows/Editor.xaml, ScreenToGif/Windows/Editor.xaml.cs, ScreenToGif/UserControls/BorderPanel.xaml, ScreenToGif/UserControls/BorderPanel.xaml.cs, ScreenToGif/UserControls/DelayPanel.xaml, ScreenToGif/UserControls/DelayPanel.xaml.cs, ScreenToGif/UserControls/ExportPanel.xaml, ScreenToGif/UserControls/ExportPanel.xaml.cs, ScreenToGif/UserControls/ImageViewer.xaml, ScreenToGif/UserControls/ImageViewer.xaml.cs, ScreenToGif/UserControls/KGySoftGifOptionsPanel.xaml, ScreenToGif/UserControls/KGySoftGifOptionsPanel.xaml.cs, ScreenToGif/UserControls/KeyStrokesPanel.xaml, ScreenToGif/UserControls/KeyStrokesPanel.xaml.cs, ScreenToGif/UserControls/MouseClicksPanel.xaml, ScreenToGif/UserControls/MouseClicksPanel.xaml.cs, ScreenToGif/UserControls/ProgressPanel.xaml, ScreenToGif/UserControls/ProgressPanel.xaml.cs, ScreenToGif/UserControls/ResizePanel.xaml, ScreenToGif/UserControls/ResizePanel.xaml.cs, ScreenToGif/UserControls/ShadowPanel.xaml, ScreenToGif/UserControls/ShadowPanel.xaml.cs, ScreenToGif/Windows/Other/Insert.xaml, ScreenToGif/Windows/Other/Insert.xaml.cs, ScreenToGif/Windows/Other/VideoSource.xaml, ScreenToGif/Windows/Other/VideoSource.xaml.cs, ScreenToGif/Windows/Other/GoTo.xaml, ScreenToGif/Windows/Other/GoTo.xaml.cs, ScreenToGif/Windows/Other/ColorSelector.xaml, ScreenToGif/Windows/Other/ColorSelector.xaml.cs, ScreenToGif/Windows/Other/AutomatedTask.xaml, ScreenToGif/Windows/Other/AutomatedTask.xaml.cs, ScreenToGif/Windows/Other/Preset.xaml, ScreenToGif/Windows/Other/Preset.xaml.cs, ScreenToGif/Windows/Other/KeyStrokes.xaml, ScreenToGif/Windows/Other/KeyStrokes.xaml.cs, ScreenToGif/Windows/Other/PickAlbumDialog.xaml, ScreenToGif/Windows/Other/PickAlbumDialog.xaml.cs | `[{"at": "ScreenToGif/Windows/Editor.xaml:14", "has": "S.Editor.Title"}, {"at": "ScreenToGif/Windows/Editor.xaml.cs:5373", "has": "EncodingManager.StartEncoding"}]` |  |  |  |  |  |
| Options | schermata |  | Desktop app | Windows PC | Settings window navigating eleven configuration pages including startup, shortcuts, language, storage, cloud upload presets, external plugins, donations, and about. | ScreenToGif/Windows/Options.xaml, ScreenToGif/Windows/Options.xaml.cs, ScreenToGif/Views/Settings, ScreenToGif/Windows/Other/Upload.xaml, ScreenToGif/Windows/Other/Upload.xaml.cs, ScreenToGif/UserControls/ImgurPanel.xaml, ScreenToGif/UserControls/ImgurPanel.xaml.cs, ScreenToGif/UserControls/YandexPanel.xaml, ScreenToGif/UserControls/YandexPanel.xaml.cs, ScreenToGif/Windows/Other/UploadHistory.xaml, ScreenToGif/Windows/Other/UploadHistory.xaml.cs, ScreenToGif/Windows/Other/Localization.xaml, ScreenToGif/Windows/Other/Localization.xaml.cs, ScreenToGif/Windows/Other/CacheDialog.xaml, ScreenToGif/Windows/Other/CacheDialog.xaml.cs | `[{"at": "ScreenToGif/Windows/Options.xaml:5", "has": "S.Options.Title"}, {"at": "ScreenToGif/Windows/Options.xaml.cs:81", "has": "private void Navigate(int tabIndex)"}]` |  |  |  |  |  |
| Encoder | schermata |  | Desktop app | Windows PC | Background encoding status window displaying active and completed export tasks, upload URLs, and command outputs. | ScreenToGif/Windows/Other/Encoder.xaml, ScreenToGif/Windows/Other/Encoder.xaml.cs, ScreenToGif/Windows/Other/CommandPreviewer.xaml, ScreenToGif/Windows/Other/CommandPreviewer.xaml.cs | `[{"at": "ScreenToGif/Windows/Other/Encoder.xaml.cs:9", "has": "public partial class Encoder : IEncoding"}, {"at": "ScreenToGif/Windows/Other/Encoder.xaml.cs:72", "has": "public EncoderListViewItem EncodingAdded"}]` |  |  |  |  |  |
| Updater | schermata |  | Desktop app | Windows PC | Release update confirmation dialog and legacy standalone CLI downloader window (-download mode). | ScreenToGif/Windows/Other/DownloadDialog.xaml, ScreenToGif/Windows/Other/DownloadDialog.xaml.cs, ScreenToGif/Windows/Other/Downloader.xaml, ScreenToGif/Windows/Other/Downloader.xaml.cs | `[{"at": "ScreenToGif/Windows/Other/DownloadDialog.xaml.cs:17", "has": "public partial class DownloadDialog"}, {"at": "ScreenToGif/Windows/Other/Downloader.xaml.cs:12", "has": "public partial class Downloader"}]` |  |  |  |  |  |
| Feedback | schermata |  | Desktop app | Windows PC | Feedback composer collecting user report text, hardware/OS diagnostics, log files, and Settings.xaml into a queued HTML report and zip bundle. | ScreenToGif/Windows/Other/Feedback.xaml, ScreenToGif/Windows/Other/Feedback.xaml.cs, ScreenToGif/Windows/Other/FeedbackPreview.xaml, ScreenToGif/Windows/Other/FeedbackPreview.xaml.cs | `[{"at": "ScreenToGif/Windows/Other/Feedback.xaml:6", "has": "S.Feedback.Feedback"}, {"at": "ScreenToGif/Windows/Other/Feedback.xaml.cs:381", "has": "private async void Persist()"}]` |  |  |  |  |  |
| System tray and diagnostics | schermata |  | Desktop app | Windows PC | Windows notification-area tray icon context menu and modal diagnostic, error, exception, and graphics troubleshooting dialogs. | ScreenToGif/App.xaml, ScreenToGif/Windows/Other/Troubleshoot.xaml, ScreenToGif/Windows/Other/Troubleshoot.xaml.cs, ScreenToGif/Windows/Other/Dialog.xaml, ScreenToGif/Windows/Other/Dialog.xaml.cs, ScreenToGif/Windows/Other/ErrorDialog.xaml, ScreenToGif/Windows/Other/ErrorDialog.xaml.cs, ScreenToGif/Windows/Other/ExceptionDialog.xaml, ScreenToGif/Windows/Other/ExceptionDialog.xaml.cs, ScreenToGif/Windows/Other/ExceptionViewer.xaml, ScreenToGif/Windows/Other/ExceptionViewer.xaml.cs, ScreenToGif/Windows/Other/GraphicsConfigurationDialog.xaml, ScreenToGif/Windows/Other/GraphicsConfigurationDialog.xaml.cs | `[{"at": "ScreenToGif/App.xaml:89", "has": "x:Key=\"NotifyIcon\""}, {"at": "ScreenToGif/Windows/Other/Troubleshoot.xaml.cs:16", "has": "public partial class Troubleshoot"}]` |  |  |  |  |  |
| Application lifecycle and updater | funzionalità |  | Desktop app |  | Startup orchestration, CLI argument dispatch, single-instance mutex and IPC listener, global hotkeys, background cache cleanup, GitHub/FossHub auto-updater, feedback dispatcher, and graceful shutdown. | ScreenToGif/App.xaml.cs, ScreenToGif/ViewModel/ApplicationViewModel.cs, ScreenToGif/ViewModel/ApplicationBaseViewModel.cs, ScreenToGif/Util/NotificationManager.cs, ScreenToGif/Util/StorageUtils.cs, ScreenToGif/Util/ThemeHelper.cs, ScreenToGif/Util/FrameworkHelper.cs, ScreenToGif/Util/Extensions/SettingsExtension.cs | `[{"at": "ScreenToGif/App.xaml.cs:47", "has": "private void App_Startup"}, {"at": "ScreenToGif/ViewModel/ApplicationViewModel.cs:883", "has": "CheckForUpdates"}]` |  |  |  |  |  |
| Screen capture engine | funzionalità |  | Desktop app |  | Asynchronous screen frame capture pipeline supporting GDI+ BitBlt (ImageCapture, CachedCapture) and Direct3D 11 Desktop Duplication via SharpDX (DirectImageCapture, DirectCachedCapture). | ScreenToGif/Capture | `[{"at": "ScreenToGif/Capture/BaseCapture.cs:9", "has": "public abstract class BaseCapture"}, {"at": "ScreenToGif/Capture/DirectImageCapture.cs:34", "has": "internal class DirectImageCapture"}]` |  |  |  |  |  |
| Webcam capture engine | funzionalità |  | Desktop app |  | DirectShow and DirectX video input device enumeration and live preview graph management. | ScreenToGif/Webcam | `[{"at": "ScreenToGif/Webcam/DirectX/CaptureWebcam.cs:24", "has": "public class CaptureWebcam"}]` |  |  |  |  |  |
| Encoding and export pipeline | funzionalità |  | Desktop app |  | Background encoding queue exporting frames to GIF, APNG, WebP, AVIF, video formats, PSD, images, and .stg archives, plus frame undo/redo history, clipboard copy, and post-export cloud upload or shell commands. | ScreenToGif/Util/EncodingManager.cs, ScreenToGif/ImageUtil, ScreenToGif/Util/ActionStack.cs, ScreenToGif/Util/ClipBoard.cs, ScreenToGif/Model/ProjectInfo.cs, ScreenToGif/Model/FrameInfo.cs | `[{"at": "ScreenToGif/Util/EncodingManager.cs:77", "has": "internal static void StartEncoding"}, {"at": "ScreenToGif/Util/ActionStack.cs:13", "has": "public static class ActionStack"}]` |  |  |  |  |  |
| Cloud uploaders | funzionalità |  | Desktop app |  | Uploader factory and HTTP/OAuth clients for Imgur (anonymous/authenticated image upload, PIN token exchange, token refresh, album list) and Yandex.Disk (OAuth upload and download link retrieval). | ScreenToGif/Cloud | `[{"at": "ScreenToGif/Cloud/CloudFactory.cs:9", "has": "public static IUploader CreateCloud"}, {"at": "ScreenToGif/Cloud/Imgur.cs:21", "has": "public async Task<IHistory> UploadFileAsync"}, {"at": "ScreenToGif/Cloud/YandexDisk.cs:19", "has": "public async Task<IHistory> UploadFileAsync"}]` |  |  |  |  |  |
| Feedback sender | funzionalità |  | Desktop app |  | Dispatches queued HTML feedback reports and zip attachments to the feedback relay API or falls back to SMTP over SSL. | ScreenToGif/Util/FeedbackHelper.cs | `[{"at": "ScreenToGif/Util/FeedbackHelper.cs:13", "has": "internal static bool Send"}, {"at": "ScreenToGif/Util/FeedbackHelper.cs:85", "has": "private static bool? SendToServer"}]` |  |  |  |  |  |
| Recording cache folder | filesystem |  | Desktop app |  | Temporary recording directory (%temp%\ScreenToGif\Recording\<timestamp>) storing captured frame PNGs, compressed Frames.cache, Project.json, ActionStack Undo/Redo snapshots, Import frames, and Encode copies. | ScreenToGif/Model/ProjectInfo.cs, store:filesystem/temp-recording-cache | `[{"at": "ScreenToGif/Model/ProjectInfo.cs:81", "has": "Path.Combine(UserSettings.All.TemporaryFolderResolved, \"ScreenToGif\", \"Recording\", RelativePath)"}, {"at": "ScreenToGif/Model/ProjectInfo.cs:86", "has": "Project.json"}]` |  |  |  |  |  |
| Exported output files | filesystem |  | Desktop app |  | User-selected destination folder (or temp folder when uploading without saving) where encoded GIF, APNG, WebP, AVIF, video, PSD, PNG/JPG/BMP, ZIP, or .stg project files are written. | ScreenToGif/Util/EncodingManager.cs, store:filesystem/exported-media | `[{"at": "ScreenToGif/Util/EncodingManager.cs:497", "has": "preset.FullPath = Path.Combine"}]` |  |  |  |  |  |
| Feedback queue folder | filesystem |  | Desktop app |  | Temporary queue directory (%temp%\ScreenToGif\Feedback) holding pending .html feedback reports and .zip attachments until delivered. | ScreenToGif/Windows/Other/Feedback.xaml.cs, ScreenToGif/ViewModel/ApplicationViewModel.cs, store:filesystem/feedback-queue | `[{"at": "ScreenToGif/Windows/Other/Feedback.xaml.cs:385", "has": "Path.Combine(UserSettings.All.TemporaryFolderResolved, \"ScreenToGif\", \"Feedback\")"}, {"at": "ScreenToGif/ViewModel/ApplicationViewModel.cs:851", "has": "\"Feedback\""}]` |  |  |  |  |  |
| Updates cache folder | filesystem |  | Desktop app |  | Temporary directory (%temp%\ScreenToGif\Updates) storing downloaded .msi, .zip, or .msix release packages before installation and periodic cleanup. | ScreenToGif/ViewModel/ApplicationViewModel.cs::DownloadUpdate, store:filesystem/updates-cache | `[{"at": "ScreenToGif/ViewModel/ApplicationViewModel.cs:1194", "has": "Path.Combine(UserSettings.All.TemporaryFolderResolved, \"ScreenToGif\", \"Updates\")"}]` |  |  |  |  |  |
| Windows Registry | filesystem |  | Desktop app |  | Windows Registry entries read and written for run-at-login (HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Run), Windows light/dark theme detection, and installed .NET Framework version checks. | ScreenToGif/Views/Settings/ApplicationSettings.xaml.cs, ScreenToGif/Util/ThemeHelper.cs, ScreenToGif/Util/FrameworkHelper.cs, store:registry/hkcu-run-and-theme | `[{"at": "ScreenToGif/Views/Settings/ApplicationSettings.xaml.cs:43", "has": "SOFTWARE\\\\Microsoft\\\\Windows\\\\CurrentVersion\\\\Run"}, {"at": "ScreenToGif/Util/ThemeHelper.cs:52", "has": "Themes\\Personalize"}]` |  |  |  |  |  |
| Windows Clipboard | altro |  | Desktop app |  | Windows system clipboard receiving exported media files, paths, or upload links after encoding. | ScreenToGif/Util/EncodingManager.cs::EncodingManager, ScreenToGif/Controls/EncoderListViewItem.cs::SetClipboard, store:os/windows-clipboard | `[{"at": "ScreenToGif/Util/EncodingManager.cs:1225", "has": "System.Windows.Clipboard.SetDataObject"}, {"at": "ScreenToGif/Controls/EncoderListViewItem.cs:772", "has": "Clipboard.SetDataObject(data, true)"}]` |  |  |  |  |  |
| Built-in codecs and Gifski interop | funzionalità |  | Utilities and codecs library |  | Managed GIF, APNG, and PSD encoders/decoders and dynamic P/Invoke interop wrapper for native gifski.dll. | ScreenToGif.Util/Codification, ScreenToGif.Util/GifskiInterop.cs | `[{"at": "ScreenToGif.Util/Codification/Gif/Encoder/GifFile.cs:1", "has": "using"}, {"at": "ScreenToGif.Util/GifskiInterop.cs:17", "has": "public class GifskiInterop"}]` |  |  |  |  |  |
| Inter-process named pipes | coda |  | Utilities and codecs library |  | Local Windows named-pipe IPC channels forwarding CLI arguments to an already-running instance and serialized settings to an elevated (-settings) helper instance. | ScreenToGif.Util/InterProcessChannel | `[{"at": "ScreenToGif.Util/InterProcessChannel/InstanceSwitcherChannel.cs:17", "has": "ScreenToGit.InstanceSwitcher"}, {"at": "ScreenToGif.Util/InterProcessChannel/SettingsPersistenceChannel.cs:25", "has": "ScreenToGit.SettingsPersistence"}]` |  |  |  |  |  |
| User settings file | filesystem |  | Utilities and codecs library |  | XAML ResourceDictionary file (Settings.xaml) in %AppData%\ScreenToGif\ or beside the executable storing preferences, shortcuts, upload/export presets, and OAuth tokens, with automatic migrations. | ScreenToGif.Util/Settings, store:filesystem/settings-xaml | `[{"at": "ScreenToGif.Util/Settings/UserSettings.cs:66", "has": "Settings.xaml"}, {"at": "ScreenToGif.Util/Settings/UserSettings.cs:312", "has": "XamlWriter.Save"}]` |  |  |  |  |  |
| Application logs folder | filesystem |  | Utilities and codecs library |  | Daily diagnostic and exception log files stored under Documents\ScreenToGif\Logs (or a user-configured logs folder). | ScreenToGif.Util/LogWritter.cs, store:filesystem/logs | `[{"at": "ScreenToGif.Util/LogWritter.cs:54", "has": "Path.Combine(documents, \"ScreenToGif\", \"Logs\")"}]` |  |  |  |  |  |
| Localization cache and fetcher | funzionalità |  | Utilities and codecs library |  | Selects embedded WPF localization dictionaries, checks GitHub commits for newer StringResources.*.xaml files cached in %temp%\ScreenToGif\Localization, and queries GitHub releases for plugin downloads. | ScreenToGif.Util/LocalizationHelper.cs, ScreenToGif.Util/GitHubHelper.cs, ScreenToGif.Util/WebHelper.cs | `[{"at": "ScreenToGif.Util/LocalizationHelper.cs:173", "has": "CheckForUpdates"}, {"at": "ScreenToGif.Util/GitHubHelper.cs:9", "has": "GetLatestRelease"}]` |  |  |  |  |  |
| Localization cache folder | filesystem |  | Utilities and codecs library |  | Temporary localization cache (%temp%\ScreenToGif\Localization) holding downloaded StringResources.<culture>.new.xaml translation dictionaries. | ScreenToGif.Util/LocalizationHelper.cs::CheckForUpdates, store:filesystem/localization-cache | `[{"at": "ScreenToGif.Util/LocalizationHelper.cs:180", "has": "Path.Combine(UserSettings.All.TemporaryFolderResolved, \"ScreenToGif\", \"Localization\")"}, {"at": "ScreenToGif.Util/LocalizationHelper.cs:317", "has": "File.WriteAllTextAsync(file, decoded)"}]` |  |  |  |  |  |
| Plugin binaries folder | filesystem |  | Utilities and codecs library |  | Local plugin storage (%AppData%\ScreenToGif\Plugins, %ProgramData%\ScreenToGif, PATH, or custom location) holding optional ffmpeg.exe and gifski.dll binaries. | ScreenToGif.Util/PathHelper.cs, store:filesystem/plugins | `[{"at": "ScreenToGif.Util/PathHelper.cs:78", "has": "%ProgramData%\\ScreenToGif\\ffmpeg.exe"}, {"at": "ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:302", "has": "%appdata%\\\\ScreenToGif\\\\Plugins"}]` |  |  |  |  |  |
| Plugin manager | funzionalità |  | View models and presets library |  | Downloads FFmpeg (.7z) and Gifski (.tar.xz) release archives from GitHub, unpacks binaries via SharpCompress, and verifies them. | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs | `[{"at": "ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:190", "has": "public async void DownloadFFmpeg()"}, {"at": "ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:242", "has": "public async void DownloadGifski()"}]` |  |  |  |  |  |
| Video importer | funzionalità |  | View models and presets library |  | Previews and extracts frames from external video files using either WPF MediaPlayer or an external FFmpeg process. | ScreenToGif.ViewModel/VideoSourceViewModel.cs | `[{"at": "ScreenToGif.ViewModel/VideoSourceViewModel.cs:271", "has": "public async Task LoadPreview()"}, {"at": "ScreenToGif.ViewModel/VideoSourceViewModel.cs:650", "has": "public async Task Import()"}]` |  |  |  |  |  |
| Translator window | schermata |  | Translator app | Windows PC | WPF window for downloading English and target StringResources.*.xaml files from GitHub, fetching language codes from DataHub, editing translations, and exporting XAML resource files. | Other/Translator/TranslatorWindow.xaml, Other/Translator/TranslatorWindow.xaml.cs, Other/Translator/App.xaml, Other/Translator/App.xaml.cs | `[{"at": "Other/Translator/TranslatorWindow.xaml:6", "has": "Title=\"ScreenToGif - Translator\""}, {"at": "Other/Translator/TranslatorWindow.xaml.cs:381", "has": "DownloadResourcesAsync"}]` |  |  |  |  |  |
| Translator files and logs | filesystem |  | Translator app |  | Local XAML translation files loaded and exported by Translator plus its diagnostic logs. | Other/Translator/Util/LogWriter.cs, store:filesystem/translator-xaml-and-logs | `[{"at": "Other/Translator/TranslatorWindow.xaml.cs:619", "has": "File.WriteAllText(path"}, {"at": "Other/Translator/Util/LogWriter.cs:25", "has": "Path.Combine(documents, \"ScreenToGif\", \"Logs\")"}]` |  |  |  |  |  |
| Discord release workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow triggered on published GitHub releases or manual dispatch that posts release notes to a Discord channel via webhook. | .github/workflows/discord-releases.yml | `[{"at": ".github/workflows/discord-releases.yml:7", "has": "release:"}, {"at": ".github/workflows/discord-releases.yml:26", "has": "nhevia/discord-styled-releases@main"}]` |  |  |  |  |  |
| User | attore | external |  |  | Desktop user who records the screen, webcam, or sketchboard, edits and exports animations, configures options, uploads outputs, or submits feedback. |  | `[{"at": "ScreenToGif/Windows/Other/Startup.xaml:59", "has": "S.StartUp.Recorder"}]` | ScreenToGif/Windows/Other/Startup.xaml:59, ScreenToGif/Windows/Editor.xaml:545 |  |  |  |  |
| Translator contributor | attore | external |  |  | Volunteer contributor using the Translator desktop utility to create or update ScreenToGif UI translations. |  | `[{"at": "Other/Translator/TranslatorWindow.xaml:51", "has": "RefreshButton"}]` | Other/Translator/TranslatorWindow.xaml:51, LOCALIZATION.md:1 |  |  |  |  |
| Maintainer | attore | external |  |  | Project maintainer who builds/publishes ScreenToGif releases and can manually trigger the Discord release announcement workflow. |  | `[{"at": ".github/workflows/discord-releases.yml:11", "has": "workflow_dispatch:"}]` | .github/workflows/discord-releases.yml:11, ScreenToGif/Properties/PublishProfiles/Publish as x64.pubxml:6 |  |  |  |  |
| Windows PC | dispositivo | external |  |  | Windows 7+ x86, x64, or ARM64 desktop computer providing displays, input devices, .NET Windows Desktop runtime, Win32/DirectX APIs, and local filesystem. |  | `[{"at": "ScreenToGif/ScreenToGif.csproj:3", "has": "net9.0-windows7.0"}, {"at": "ScreenToGif/app.manifest:54", "has": "PerMonitorV2"}]` | ScreenToGif/ScreenToGif.csproj:3, ScreenToGif/app.manifest:54, Other/Translator/Translator.csproj:3 |  |  |  |  |
| Webcam | dispositivo | external |  |  | Physical or virtual video capture camera exposed through Windows DirectShow. |  | `[{"at": "ScreenToGif/Windows/Webcam.xaml.cs:109", "has": "VideoInputDevices"}]` | ScreenToGif/Webcam/DirectX/CaptureWebcam.cs:24, ScreenToGif/Windows/Webcam.xaml.cs:107 |  |  |  |  |
| FFmpeg | altro | external |  |  | Optional user-supplied or auto-downloaded ffmpeg.exe invoked as a child process to encode MP4, MKV, MOV, AVI, WebM, GIF, WebP, APNG, and AVIF and to decode video files during import. |  | `[{"at": "ScreenToGif/Util/EncodingManager.cs:1779", "has": "UserSettings.All.FfmpegLocation"}, {"at": "ScreenToGif.ViewModel/VideoSourceViewModel.cs:706", "has": "UserSettings.All.FfmpegLocation"}]` | ScreenToGif/Util/EncodingManager.cs:1779, ScreenToGif.ViewModel/VideoSourceViewModel.cs:348, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:374 | ffmpeg | provider | external video and animation encoder and decoder | local child process invocation via ffmpeg.exe |
| Gifski | altro | external |  |  | Optional x64 native gifski.dll dynamically loaded via LoadLibrary/GetProcAddress for high-quality GIF encoding. |  | `[{"at": "ScreenToGif.Util/GifskiInterop.cs:53", "has": "gifski_new"}]` | ScreenToGif.Util/GifskiInterop.cs:53, ScreenToGif/Util/EncodingManager.cs:796 |  | provider | high-quality cross-frame GIF encoder library | native DLL P/Invoke via gifski.dll |
| GitHub | servizio o API | external |  |  | GitHub REST API hosting latest ScreenToGif releases, GyanD/codexffmpeg and ImageOptim/gifski plugin releases, and live StringResources XAML localization files. |  | `[{"at": "ScreenToGif/ViewModel/ApplicationViewModel.cs:973", "has": "https://api.github.com/repos/NickeManarin/ScreenToGif/releases/latest"}, {"at": "ScreenToGif.Util/GitHubHelper.cs:17", "has": "https://api.github.com/repos/{repository}/releases/latest"}]` | ScreenToGif/ViewModel/ApplicationViewModel.cs:973, ScreenToGif.Util/GitHubHelper.cs:17, ScreenToGif.Util/LocalizationHelper.cs:242, ScreenToGif.Util/LocalizationHelper.cs:283, Other/Translator/TranslatorWindow.xaml.cs:336 | github | provider | release update, plugin binary, and localization source | HTTPS REST API calls to api.github.com |
| FossHub | servizio o API | external |  |  | Fallback JSON release feed queried when checking for ScreenToGif updates on GitHub fails. |  | `[{"at": "ScreenToGif/ViewModel/ApplicationViewModel.cs:1158", "has": "https://www.fosshub.com/feed/5bfc6fce8c9fe8186f809d24.json"}]` | ScreenToGif/ViewModel/ApplicationViewModel.cs:1158 |  | provider | fallback release update feed | HTTPS GET JSON feed |
| Github Pages | servizio o API | external |  |  | nickemanarin.github.io static download host used by the legacy Downloader window to fetch Gifski.zip and FFmpeg zip archives. |  | `[{"at": "ScreenToGif/Windows/Other/Downloader.xaml.cs:35", "has": "https://nickemanarin.github.io/ScreenToGif-Website/downloads/Gifski.zip"}]` | ScreenToGif/Windows/Other/Downloader.xaml.cs:35, ScreenToGif/Windows/Other/Downloader.xaml.cs:38 | github.pages | provider | legacy host for plugin zip downloads | HTTPS file downloads in -download CLI mode |
| Imgur | servizio o API | external |  |  | Imgur API supporting anonymous and OAuth-authenticated GIF/image uploads, token exchange/refresh, and album retrieval. |  | `[{"at": "ScreenToGif/Cloud/Imgur.cs:164", "has": "https://api.imgur.com/3/image"}]` | ScreenToGif/Cloud/Imgur.cs:65, ScreenToGif/Cloud/Imgur.cs:120, ScreenToGif/Cloud/Imgur.cs:144, ScreenToGif/Cloud/Imgur.cs:164 |  | piattaforma di integrazione | image and GIF cloud hosting | OAuth 2.0 browser PIN flow and HTTPS REST API calls |
| Yandex.Disk | servizio o API | external |  |  | Yandex.Disk REST API and OAuth endpoint for uploading exported files and retrieving shareable download links. |  | `[{"at": "ScreenToGif/Cloud/YandexDisk.cs:26", "has": "https://cloud-api.yandex.net/v1/disk/resources/upload"}]` | ScreenToGif/Cloud/YandexDisk.cs:26, ScreenToGif/Cloud/YandexDisk.cs:36, ScreenToGif/Cloud/YandexDisk.cs:117 |  | piattaforma di integrazione | cloud file hosting | OAuth browser flow and HTTPS REST upload calls |
| Feedback relay API | servizio o API | external |  |  | Maintainer-hosted HTTP relay endpoint (api/v1/relay/send) configured via compile-time Secret.ServerAddress to receive user feedback HTML and attachments. |  | `[{"at": "ScreenToGif/Util/FeedbackHelper.cs:103", "has": "api/v1/relay/send"}]` | ScreenToGif/Util/FeedbackHelper.cs:92, ScreenToGif/Util/FeedbackHelper.cs:103 |  | provider | primary user feedback submission endpoint | HTTPS multipart POST to compile-time Secret.ServerAddress |
| SMTP mail server | servizio o API | external |  |  | Fallback SMTP server configured via compile-time Secret.Host/Port/Email/Password sending feedback emails to the maintainer. |  | `[{"at": "ScreenToGif/Util/FeedbackHelper.cs:41", "has": "new SmtpClient"}]` | ScreenToGif/Util/FeedbackHelper.cs:41, ScreenToGif/Util/FeedbackHelper.cs:70 |  | provider | fallback outgoing feedback e-mail delivery | SMTP over SSL with compile-time credentials |
| DataHub | servizio o API | external |  |  | datahub.io language-codes datapackage queried to fetch IETF language tags for localization import and the Translator app. |  | `[{"at": "ScreenToGif/Windows/Other/Localization.xaml.cs:435", "has": "https://datahub.io/core/language-codes/datapackage.json"}]` | ScreenToGif/Windows/Other/Localization.xaml.cs:435, Other/Translator/TranslatorWindow.xaml.cs:728 |  | provider | ISO language code catalog | HTTPS GET JSON datapackage |
| Github Actions | servizio o API | external |  |  | GitHub Actions ubuntu-latest runner executing the Discord release announcement workflow and supplying webhook secrets. |  | `[{"at": ".github/workflows/discord-releases.yml:18", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/discord-releases.yml:18 | github.actions | provider | runner of the release announcement workflow | workflow file triggered by GitHub release events |
| Discord | servizio o API | external |  |  | Discord News channel receiving styled release announcements via webhook ID and token secrets. |  | `[{"at": ".github/workflows/discord-releases.yml:19", "has": "Discord/News channel"}]` | .github/workflows/discord-releases.yml:26 | discord | piattaforma di integrazione | release announcement channel | webhook POST from GitHub Actions |
| NuGet | altro | external |  |  | NuGet package source supplying centrally versioned KGySoft, SharpDX, SharpCompress, System.Management, xUnit, and analyzer packages. |  | `[{"at": "Directory.Packages.props:3", "has": "ManagePackageVersionsCentrally"}]` | Directory.Packages.props:3 | nuget | provider | package registry for .NET dependencies | package restore at build time |

## 4. Flows

### Screen recording to editor

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, StartUp, Application lifecycle and updater, Screen Recorder, Screen capture engine, Windows PC, Recording cache folder, Editor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | StartUp | Recorder button or Ctrl+N shortcut |
| controllo dell'interfaccia | Screen Recorder | Record and Stop controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Recording cache folder | captured frames persisted on disk |
| shown value | Editor | recorded animation opened in the frame editor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | StartUp | click on Recorder | attiva | ScreenToGif/Windows/Other/Startup.xaml:61 | OpenRecorder |
| 2 | StartUp | Application lifecycle and updater | OpenRecorder command | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:125 | public ICommand OpenRecorder |
| 3 | Application lifecycle and updater | Screen Recorder | classic or new recorder window instance | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:146 | new NewRecorder() |
| 4 | User | Screen Recorder | click on Record and Stop | attiva | ScreenToGif/Windows/Recorder.xaml:328 | RecordCommand |
| 5 | Screen Recorder | Recording cache folder | new timestamped project and ActionStack folders | scrive | ScreenToGif/Windows/NewRecorder.xaml.cs:1033 | CreateProjectFolder(ProjectByType.ScreenRecorder) |
| 6 | Screen Recorder | Screen capture engine | capture region, DPI scale, interval, and project | chiama | ScreenToGif/Windows/Recorder.xaml.cs:1561 | Capture.Start( |
| 7 | Windows PC | Screen capture engine | desktop pixels via GDI BitBlt or Direct3D11 Desktop Duplication | legge | ScreenToGif/Capture/ImageCapture.cs:60 | Gdi32.StretchBlt |
| 8 | Screen capture engine | Recording cache folder | captured frame PNG files or compressed Frames.cache stream | scrive | ScreenToGif/Capture/ImageCapture.cs:171 | frame.Image.Save(frame.Path) |
| 9 | Screen Recorder | Application lifecycle and updater | recorded ProjectInfo on recorder close | trasferisce | ScreenToGif/ViewModel/ApplicationViewModel.cs:155 | ShowEditor(window.Project) |
| 10 | Application lifecycle and updater | Editor | recorded project opened in Editor | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:552 | new Editor { Project = project } |
| 11 | Recording cache folder | Editor | cached frame bytes and PNG frames loaded into timeline | legge | ScreenToGif/Windows/Editor.xaml.cs:3405 | Project.CachePath |
| 12 | Editor | User | recorded frame timeline ready for editing | trasferisce | ScreenToGif/Windows/Editor.xaml.cs:3381 | LoadCallback(result) |

### Webcam recording to editor

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, StartUp, Application lifecycle and updater, Webcam Recorder, Webcam capture engine, Webcam, Recording cache folder, Editor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | StartUp | Webcam button or Ctrl+W shortcut |
| controllo dell'interfaccia | Webcam Recorder | Record and Stop buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Recording cache folder | webcam frames written as PNG files |
| shown value | Editor | recorded webcam frames loaded into Editor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | StartUp | click on Webcam | attiva | ScreenToGif/Windows/Other/Startup.xaml:66 | OpenWebcamRecorder |
| 2 | StartUp | Application lifecycle and updater | OpenWebcamRecorder command | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:213 | OpenWebcamRecorder |
| 3 | Application lifecycle and updater | Webcam Recorder | webcam window instance | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:232 | new Windows.Webcam() |
| 4 | Webcam Recorder | Webcam capture engine | enumerate video devices and start DirectShow preview | chiama | ScreenToGif/Controls/WebcamControl.xaml.cs:69 | new CaptureWebcam(VideoDevice) |
| 5 | Webcam | Webcam capture engine | live video stream through DirectShow filter graph | legge | ScreenToGif/Webcam/DirectX/CaptureWebcam.cs:24 | ISampleGrabberCB |
| 6 | Webcam capture engine | Webcam Recorder | live preview rendered inside WebcamControl | trasferisce | ScreenToGif/Controls/WebcamControl.xaml.cs:69 | PreviewWindow = this |
| 7 | User | Webcam Recorder | click on Record and Stop | attiva | ScreenToGif/Windows/Webcam.xaml:147 | RecordPauseButton_Click |
| 8 | Webcam Recorder | Recording cache folder | project folder and captured webcam frame PNGs | scrive | ScreenToGif/Windows/Webcam.xaml.cs:269 | bitmap.Save(filename) |
| 9 | Webcam Recorder | Application lifecycle and updater | recorded ProjectInfo on close | trasferisce | ScreenToGif/ViewModel/ApplicationViewModel.cs:241 | ShowEditor(window.Project) |
| 10 | Application lifecycle and updater | Editor | webcam recording opened in Editor | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:568 | editor.LoadProject(project |
| 11 | Recording cache folder | Editor | webcam PNG frames | legge | ScreenToGif/Windows/Editor.xaml.cs:3380 | Task.Run(Load) |

### Sketchboard recording to editor

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, StartUp, Application lifecycle and updater, Board Recorder, Recording cache folder, Editor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | StartUp | Board button or Ctrl+B shortcut |
| controllo dell'interfaccia | Board Recorder | InkCanvas strokes and Stop button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Recording cache folder | rendered drawing frames stored on disk |
| shown value | Editor | board recording opened in Editor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | StartUp | click on Board | attiva | ScreenToGif/Windows/Other/Startup.xaml:71 | OpenBoardRecorder |
| 2 | StartUp | Application lifecycle and updater | OpenBoardRecorder command | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:266 | OpenBoardRecorder |
| 3 | Application lifecycle and updater | Board Recorder | board window instance | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:285 | new Board() |
| 4 | User | Board Recorder | drawing strokes and Stop button | attiva | ScreenToGif/Windows/Board.xaml:187 | MainInkCanvas_OnPreviewMouseDown |
| 5 | Board Recorder | Recording cache folder | rendered InkCanvas PNG frames | scrive | ScreenToGif/Windows/Board.xaml.cs:75 | encoder.Save(stream) |
| 6 | Board Recorder | Application lifecycle and updater | recorded ProjectInfo on close | trasferisce | ScreenToGif/ViewModel/ApplicationViewModel.cs:294 | ShowEditor(window.Project) |
| 7 | Application lifecycle and updater | Editor | board recording opened in Editor | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:552 | new Editor { Project = project } |
| 8 | Recording cache folder | Editor | sketchboard PNG frames | legge | ScreenToGif/Windows/Editor.xaml.cs:3380 | Task.Run(Load) |

### Video frame import into editor

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Editor, Video importer, FFmpeg, Recording cache folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Editor | Open Media / Import Video dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Recording cache folder | video frames extracted into project Import folder |
| shown value | Editor | imported frames added to the timeline |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Editor | selection of a video file to import | attiva | ScreenToGif/Windows/Editor.xaml.cs:4332 | new VideoSource |
| 2 | Editor | Video importer | video path, target frame rate, and time range | chiama | ScreenToGif/Windows/Other/VideoSource.xaml.cs:106 | _viewModel.Import() |
| 3 | Video importer | FFmpeg | ffmpeg frame-extraction command when FFmpeg importer is selected | chiama | ScreenToGif.ViewModel/VideoSourceViewModel.cs:706 | new ProcessStartInfo(UserSettings.All.FfmpegLocation) |
| 4 | FFmpeg | Recording cache folder | extracted video PNG frames written into Import folder | scrive | ScreenToGif.ViewModel/VideoSourceViewModel.cs:690 | Path.Combine(RootFolder, "Import") |
| 5 | Recording cache folder | Editor | imported frames inserted into the active project | legge | ScreenToGif/Windows/Editor.xaml.cs:4340 | vid.Frames |

### Frame editing and undo history

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, Editor, Encoding and export pipeline, Recording cache folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Editor | editing tools, Undo, and Redo commands |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Recording cache folder | undo and redo frame snapshots maintained on disk |
| shown value | Editor | updated or restored frame list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Editor | frame edit, removal, Undo, or Redo command | attiva | ScreenToGif/Windows/Editor.xaml:233 | Undo_Executed |
| 2 | Editor | Encoding and export pipeline | ActionStack.SaveState before frame mutations | chiama | ScreenToGif/Windows/Editor.xaml.cs:1106 | ActionStack.SaveState |
| 3 | Encoding and export pipeline | Recording cache folder | copied frame backups under ActionStack\Undo | scrive | ScreenToGif/Util/ActionStack.cs:72 | File.Copy(frame.Path, savedFrame) |
| 4 | Editor | Encoding and export pipeline | Undo or Redo request | chiama | ScreenToGif/Windows/Editor.xaml.cs:1050 | ActionStack.Undo( |
| 5 | Recording cache folder | Encoding and export pipeline | saved snapshot frames restored from ActionStack | legge | ScreenToGif/Util/ActionStack.cs:418 | File.Copy(frame.Path, file) |
| 6 | Encoding and export pipeline | Editor | restored frame list displayed on timeline | trasferisce | ScreenToGif/Windows/Editor.xaml.cs:1050 | Project.Frames = ActionStack.Undo |

### Project export and encoding

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, Editor, Encoding and export pipeline, Recording cache folder, Built-in codecs and Gifski interop, Gifski, FFmpeg, Exported output files, Windows Clipboard, Encoder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Editor | Save As / Export panel |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Exported output files | encoded media file written to disk |
| state change | Windows Clipboard | optional clipboard copy populated |
| shown value | Encoder | progress and completion item displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Editor | click on Save / Export preset | attiva | ScreenToGif/Windows/Editor.xaml:227 | SaveAs_Executed |
| 2 | Editor | Encoding and export pipeline | copied frames and selected ExportPreset | chiama | ScreenToGif/Windows/Editor.xaml.cs:5373 | EncodingManager.StartEncoding(copied, preset) |
| 3 | Recording cache folder | Encoding and export pipeline | project PNG frames copied to Encode subfolder | legge | ScreenToGif/Model/ProjectInfo.cs:303 | File.Copy(info.Path, filename, true) |
| 4 | Encoding and export pipeline | Encoder | task creation and encoding progress updates | chiama | ScreenToGif/Util/EncodingManager.cs:81 | Encoder.Start(preset.Scale) |
| 5 | Encoding and export pipeline | Built-in codecs and Gifski interop | frame stream for built-in GIF, APNG, PSD, or Gifski encoding | chiama | ScreenToGif/Util/EncodingManager.cs:655 | new GifFile(stream) |
| 6 | Built-in codecs and Gifski interop | Exported output files | encoded GIF, APNG, or PSD stream written to output file | scrive | ScreenToGif/Util/EncodingManager.cs:1100 | stream.WriteTo(fileStream) |
| 7 | Built-in codecs and Gifski interop | Gifski | P/Invoke gifski_new and frame calls when Gifski encoder is selected | chiama | ScreenToGif.Util/GifskiInterop.cs:72 | _new(new GifskiSettings |
| 8 | Gifski | Exported output files | encoded cross-frame GIF written to destination path | scrive | ScreenToGif.Util/GifskiInterop.cs:139 | _setFileOutput(handle, destination) |
| 9 | Encoding and export pipeline | FFmpeg | ffmpeg command-line arguments for video, WebP, AVIF, or FFmpeg GIF | chiama | ScreenToGif/Util/EncodingManager.cs:1779 | new ProcessStartInfo(UserSettings.All.FfmpegLocation) |
| 10 | FFmpeg | Exported output files | encoded video or animated image file written by ffmpeg.exe | scrive | ScreenToGif/Util/EncodingManager.cs:1789 | Process.Start(process) |
| 11 | Encoding and export pipeline | Exported output files | exported images, KGySoft GIF, or .stg zip project archive | scrive | ScreenToGif/Util/EncodingManager.cs:1123 | ZipFile.CreateFromDirectory |
| 12 | Encoding and export pipeline | Windows Clipboard | exported file drop list, path, or link when SaveToClipboard is enabled | scrive | ScreenToGif/Util/EncodingManager.cs:1225 | System.Windows.Clipboard.SetDataObject |
| 13 | Encoder | User | completion status, file size, and open-file actions | trasferisce | ScreenToGif/Windows/Other/Encoder.xaml.cs:82 | UpdateEncoding(id) |

### Cloud upload to Imgur

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Exported output files, Encoding and export pipeline, Cloud uploaders, Imgur, User settings file, Encoder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Encoding and export pipeline | completion of an export preset with UploadFile enabled for Imgur |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Imgur | encoded media hosted on Imgur |
| state change | User settings file | ImgurHistory entry saved |
| shown value | Encoder | Imgur share and delete links shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Exported output files | Encoding and export pipeline | encoded file path ready for upload | legge | ScreenToGif/Util/EncodingManager.cs:1149 | preset.UploadFile && File.Exists(preset.FullPath) |
| 2 | Encoding and export pipeline | Cloud uploaders | ImgurPreset and encoded file path | chiama | ScreenToGif/Util/EncodingManager.cs:1166 | cloud.UploadFileAsync |
| 3 | Cloud uploaders | Imgur | multipart image upload to api.imgur.com/3/image with Client-ID or Bearer token | chiama | ScreenToGif/Cloud/Imgur.cs:164 | https://api.imgur.com/3/image |
| 4 | Imgur | Cloud uploaders | upload JSON response with link and deletehash | trasferisce | ScreenToGif/Cloud/Imgur.cs:165 | Serializer.Deserialize<ImgurUploadResponse>(result) |
| 5 | Cloud uploaders | Encoding and export pipeline | ImgurHistory with share and deletion links | trasferisce | ScreenToGif/Util/EncodingManager.cs:1166 | var history = await cloud.UploadFileAsync |
| 6 | Encoding and export pipeline | User settings file | persisted upload history record | scrive | ScreenToGif/Util/EncodingManager.cs:1169 | UserSettings.Save() |
| 7 | Encoding and export pipeline | Encoder | uploaded URL and deletion link | chiama | ScreenToGif/Util/EncodingManager.cs:1174 | SetUpload(id, true |

### Cloud upload to Yandex.Disk

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Exported output files, Encoding and export pipeline, Cloud uploaders, Yandex.Disk, User settings file, Encoder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Encoding and export pipeline | completion of an export preset with UploadFile enabled for Yandex.Disk |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Yandex.Disk | encoded media stored in app folder on Yandex.Disk |
| state change | User settings file | History entry saved |
| shown value | Encoder | Yandex.Disk download link shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Exported output files | Encoding and export pipeline | encoded file path ready for upload | legge | ScreenToGif/Util/EncodingManager.cs:1149 | preset.UploadFile && File.Exists(preset.FullPath) |
| 2 | Encoding and export pipeline | Cloud uploaders | YandexPreset and encoded file path | chiama | ScreenToGif/Util/EncodingManager.cs:1166 | cloud.UploadFileAsync |
| 3 | Cloud uploaders | Yandex.Disk | upload-slot request, PUT file stream, and download-link query with OAuth token | chiama | ScreenToGif/Cloud/YandexDisk.cs:26 | https://cloud-api.yandex.net/v1/disk/resources/upload |
| 4 | Yandex.Disk | Cloud uploaders | download URL for the uploaded file | trasferisce | ScreenToGif/Cloud/YandexDisk.cs:36 | https://cloud-api.yandex.net/v1/disk/resources/download |
| 5 | Cloud uploaders | Encoding and export pipeline | History record with uploaded link | trasferisce | ScreenToGif/Util/EncodingManager.cs:1166 | var history = await cloud.UploadFileAsync |
| 6 | Encoding and export pipeline | User settings file | persisted upload history record | scrive | ScreenToGif/Util/EncodingManager.cs:1169 | UserSettings.Save() |
| 7 | Encoding and export pipeline | Encoder | uploaded download link | chiama | ScreenToGif/Util/EncodingManager.cs:1174 | SetUpload(id, true |

### Imgur OAuth authorization

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Options, Cloud uploaders, Imgur, User settings file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Options | Upload Service dialog ImgurPanel token and Authorize controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings file | Imgur OAuth access and refresh tokens saved in Settings.xaml |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Options | click on Get Token link and Authorize button with OAuth PIN | attiva | ScreenToGif/UserControls/ImgurPanel.xaml:72 | AuthorizeButton_Click |
| 2 | Options | Cloud uploaders | request authorization URL, exchange PIN for tokens, and load albums | chiama | ScreenToGif/UserControls/ImgurPanel.xaml.cs:66 | Imgur.GetTokens(preset) |
| 3 | Cloud uploaders | Imgur | OAuth2 authorize URL, POST /oauth2/token, and GET /3/account/me/albums | chiama | ScreenToGif/Cloud/Imgur.cs:144 | https://api.imgur.com/oauth2/token |
| 4 | Imgur | Cloud uploaders | OAuth2 access token, refresh token, expiry, and album list | trasferisce | ScreenToGif/Cloud/Imgur.cs:154 | preset.AccessToken = token.AccessToken |
| 5 | Cloud uploaders | Options | authorized ImgurPreset and user albums | trasferisce | ScreenToGif/UserControls/ImgurPanel.xaml.cs:106 | Imgur.GetAlbums(preset) |
| 6 | Options | User settings file | ImgurPreset with access token, refresh token, expiry, and albums | scrive | ScreenToGif/Windows/Options.xaml.cs:78 | UserSettings.Save() |

### Yandex.Disk OAuth authorization

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Options, Cloud uploaders, Yandex.Disk, User settings file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Options | Upload Service dialog YandexPanel Get Token link and token box |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings file | Yandex.Disk OAuth token saved in Settings.xaml |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Options | click on Get Token link and paste OAuth token | attiva | ScreenToGif/UserControls/YandexPanel.xaml:47 | TokenHyperlink_RequestNavigate |
| 2 | Options | Cloud uploaders | build Yandex OAuth authorization address | chiama | ScreenToGif/UserControls/YandexPanel.xaml.cs:36 | YandexDisk.GetAuthorizationAdress() |
| 3 | Cloud uploaders | Yandex.Disk | OAuth authorize request opened in browser | chiama | ScreenToGif/Cloud/YandexDisk.cs:117 | oauth.yandex. |
| 4 | Yandex.Disk | User | OAuth token displayed in browser to copy into YandexPanel | trasferisce | ScreenToGif/Cloud/YandexDisk.cs:114 | "response_type", "token" |
| 5 | Options | User settings file | YandexPreset with OAuth token | scrive | ScreenToGif/Windows/Options.xaml.cs:78 | UserSettings.Save() |

### Plugin download and installation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Options, Plugin manager, Localization cache and fetcher, GitHub, Plugin binaries folder, User settings file, FFmpeg, Gifski |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Options | Extras page Download FFmpeg and Download Gifski buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Plugin binaries folder | ffmpeg.exe or gifski.dll installed |
| state change | User settings file | plugin binary paths and version saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Options | click Download FFmpeg or Download Gifski in Extras settings | attiva | ScreenToGif/Views/Settings/PluginSettings.xaml.cs:29 | DownloadFFmpegCommand |
| 2 | Options | Plugin manager | DownloadFFmpeg or DownloadGifski invocation | chiama | ScreenToGif/Views/Settings/PluginSettings.xaml.cs:35 | DownloadGifski() |
| 3 | Plugin manager | Localization cache and fetcher | latest release lookup for GyanD/codexffmpeg or ImageOptim/gifski | chiama | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:200 | GitHubHelper.GetLatestRelease("GyanD/codexffmpeg") |
| 4 | Localization cache and fetcher | GitHub | GET latest release metadata and archive download stream | chiama | ScreenToGif.Util/GitHubHelper.cs:17 | https://api.github.com/repos/{repository}/releases/latest |
| 5 | GitHub | Localization cache and fetcher | release JSON metadata and .7z or .tar.xz archive stream | trasferisce | ScreenToGif.Util/GitHubHelper.cs:24 | Deserialize<GitHubRelease> |
| 6 | Localization cache and fetcher | Plugin manager | release asset stream for unpacking | trasferisce | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:219 | WebHelper.GetStream(asset.BrowserDownloadUrl) |
| 7 | Plugin manager | Plugin binaries folder | extracted ffmpeg.exe or gifski.dll in %AppData%\ScreenToGif\Plugins | scrive | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:312 | entry.WriteToDirectory(destinationPath |
| 8 | Plugin manager | FFmpeg | ffmpeg -version verification check | chiama | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:374 | FFmpegPath + " -version" |
| 9 | FFmpeg | Plugin manager | detected FFmpeg version string | trasferisce | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:377 | FfmpegHelper.IdentifyVersion(output) |
| 10 | Plugin manager | Gifski | GifskiInterop DLL load check | chiama | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:411 | new GifskiInterop(GifskiPath) |
| 11 | Gifski | Plugin manager | Gifski readiness flag | trasferisce | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:413 | interop.IsProperlySetup |
| 12 | Plugin manager | User settings file | detected FfmpegLocation, FfmpegVersionText, or GifskiLocation | scrive | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:36 | UserSettings.All.FfmpegLocation = value |

### Legacy CLI plugin download

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Windows PC, Application lifecycle and updater, Updater, Github Pages, Plugin binaries folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Application lifecycle and updater | ScreenToGif.exe -download <mode> <path> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Plugin binaries folder | downloaded plugin archive extracted to target path |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows PC | Application lifecycle and updater | -download <mode> <destination> CLI arguments | attiva | ScreenToGif/App.xaml.cs:76 | Arguments.IsInDownloadMode |
| 2 | Application lifecycle and updater | Updater | DownloadMode and DestinationPath | chiama | ScreenToGif/App.xaml.cs:78 | new Downloader |
| 3 | Updater | Github Pages | HTTPS GET Gifski.zip or FFmpeg zip archive | chiama | ScreenToGif/Windows/Other/Downloader.xaml.cs:75 | DownloadFileTaskAsync |
| 4 | Github Pages | Updater | zip archive bytes downloaded to temp file | trasferisce | ScreenToGif/Windows/Other/Downloader.xaml.cs:85 | ZipFile.Open(temp |
| 5 | Updater | Plugin binaries folder | extracted gifski.dll, ffmpeg.exe, or sharpdx DLLs | scrive | ScreenToGif/Windows/Other/Downloader.xaml.cs:96 | ExtractToFile(DestinationPath |

### User feedback submission

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, operativo |
| nodes | User, Feedback, Application logs folder, User settings file, Feedback queue folder, Application lifecycle and updater, Feedback sender, Feedback relay API, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Feedback | Send button in Feedback window |
| avvio di un processo | Application lifecycle and updater | background SendFeedback task on startup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Feedback queue folder | report queued on submit and deleted after successful send |
| state change | Feedback relay API | feedback submitted to relay server |
| state change | SMTP mail server | fallback feedback e-mail dispatched |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Feedback | feedback title, message, email, and click on Send | attiva | ScreenToGif/Windows/Other/Feedback.xaml:179 | SendButton_Click |
| 2 | Application logs folder | Feedback | default diagnostic log files attached to report | legge | ScreenToGif/Windows/Other/Feedback.xaml.cs:113 | Directory.GetFiles(logFolder) |
| 3 | User settings file | Feedback | Settings.xaml attached for diagnostics | legge | ScreenToGif/Windows/Other/Feedback.xaml.cs:107 | Settings.xaml |
| 4 | Feedback | Feedback queue folder | rendered HTML report and zipped attachments | scrive | ScreenToGif/Windows/Other/Feedback.xaml.cs:398 | File.WriteAllText(name + ".html" |
| 5 | Feedback queue folder | Application lifecycle and updater | queued .html and .zip feedback files read on dialog close or startup | legge | ScreenToGif/ViewModel/ApplicationViewModel.cs:868 | File.ReadAllText(file.FullName) |
| 6 | Application lifecycle and updater | Feedback sender | HTML body and zip attachment path | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:868 | FeedbackHelper.Send( |
| 7 | Feedback sender | Feedback relay API | multipart POST to api/v1/relay/send when Secret.ServerAddress is configured | chiama | ScreenToGif/Util/FeedbackHelper.cs:103 | api/v1/relay/send |
| 8 | Feedback sender | SMTP mail server | fallback SSL SMTP feedback e-mail with attachments | chiama | ScreenToGif/Util/FeedbackHelper.cs:70 | smtp.Send(mail) |

### Automatic update check and installation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, funzionale |
| nodes | Windows PC, Application lifecycle and updater, GitHub, FossHub, Updates cache folder, Updater |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application lifecycle and updater | CheckForUpdates task launched in App_Startup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Updates cache folder | installer or portable update cached |
| state change | Windows PC | msiexec or shell launches downloaded update |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows PC | Application lifecycle and updater | application startup triggers background CheckForUpdates task | attiva | ScreenToGif/App.xaml.cs:204 | MainViewModel.CheckForUpdates() |
| 2 | Application lifecycle and updater | GitHub | GET latest ScreenToGif release metadata and download asset | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:973 | releases/latest |
| 3 | GitHub | Application lifecycle and updater | release tag, changelog, and MSI/zip asset URL | trasferisce | ScreenToGif/ViewModel/ApplicationViewModel.cs:984 | ParseDownloadUrls(release, version) |
| 4 | Application lifecycle and updater | FossHub | fallback GET FossHub JSON release feed when GitHub check fails | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:1158 | fosshub.com/feed/5bfc6fce8c9fe8186f809d24.json |
| 5 | FossHub | Application lifecycle and updater | fallback release version and manual download links | trasferisce | ScreenToGif/ViewModel/ApplicationViewModel.cs:1169 | ParseDownloadUrls(release, version) |
| 6 | Application lifecycle and updater | Updates cache folder | downloaded MSI installer, portable zip, or MSIX package | scrive | ScreenToGif/ViewModel/ApplicationViewModel.cs:1236 | stream.CopyToAsync(fileStream) |
| 7 | Application lifecycle and updater | Updater | prompt user with release notes and update options | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:1280 | new DownloadDialog |
| 8 | Updater | Application lifecycle and updater | user approval to download and install update | chiama | ScreenToGif/Windows/Other/DownloadDialog.xaml.cs:219 | App.MainViewModel.DownloadUpdate() |
| 9 | Updates cache folder | Application lifecycle and updater | downloaded installer file path | legge | ScreenToGif/ViewModel/ApplicationViewModel.cs:1290 | File.Exists(Global.UpdateAvailable.ActivePath) |
| 10 | Application lifecycle and updater | Windows PC | msiexec or OS shell launch of update package | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:1318 | FileName = "msiexec" |

### Application startup and single-instance handoff

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | User, Application lifecycle and updater, User settings file, Inter-process named pipes, StartUp, System tray and diagnostics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application lifecycle and updater | App_Startup entry point |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | StartUp | configured startup window opened |
| state change | System tray and diagnostics | tray icon and global hotkeys active |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Application lifecycle and updater | process launch with optional CLI arguments | attiva | ScreenToGif/App.xaml.cs:66 | Arguments.Prepare(e.Args) |
| 2 | User settings file | Application lifecycle and updater | persisted AppData and local Settings.xaml preferences | legge | ScreenToGif.Util/Settings/UserSettings.cs:84 | Load(appData) |
| 3 | Application lifecycle and updater | Inter-process named pipes | register server or forward CLI args to existing single instance | scrive | ScreenToGif/App.xaml.cs:138 | InstanceSwitcherChannel.SendMessage |
| 4 | Inter-process named pipes | Application lifecycle and updater | forwarded arguments delivered to running instance | legge | ScreenToGif/App.xaml.cs:151 | InstanceSwitcherChannel.RegisterServer |
| 5 | Application lifecycle and updater | System tray and diagnostics | initialize tray NotifyIcon and register global hotkeys | chiama | ScreenToGif/App.xaml.cs:169 | FindResource("NotifyIcon") |
| 6 | Application lifecycle and updater | StartUp | open default startup window | chiama | ScreenToGif/ViewModel/ApplicationViewModel.cs:108 | new Startup() |

### User settings save and elevated persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico, dati |
| nodes | User, Options, Application lifecycle and updater, User settings file, Windows Registry, Inter-process named pipes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Options | Options window changes and close |
| avvio di un processo | Application lifecycle and updater | App_Exit ForceSave and -settings elevated helper |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings file | Settings.xaml persisted locally or in AppData |
| state change | Windows Registry | optional Windows startup registration updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Options | preference changes and closing Options | attiva | ScreenToGif/Windows/Options.xaml.cs:56 | Window_Closing |
| 2 | Options | Windows Registry | add or remove HKCU Run autostart entry | scrive | ScreenToGif/Views/Settings/ApplicationSettings.xaml.cs:127 | sub.SetValue("ScreenToGif", name) |
| 3 | Options | User settings file | serialized Settings.xaml dictionary | scrive | ScreenToGif/Windows/Options.xaml.cs:78 | UserSettings.Save() |
| 4 | Application lifecycle and updater | Inter-process named pipes | serialized Settings.xaml sent to elevated -settings helper on UnauthorizedAccessException | scrive | ScreenToGif/Util/Extensions/SettingsExtension.cs:55 | SettingsPersistenceChannel.SendMessage |
| 5 | Inter-process named pipes | User settings file | elevated helper writes Settings.xaml with backup | scrive | ScreenToGif.Util/InterProcessChannel/SettingsPersistenceChannel.cs:88 | SaveFromAnotherInstance |

### Temporary cache cleanup and disk check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Windows PC, Application lifecycle and updater, Recording cache folder, Updates cache folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application lifecycle and updater | ClearTemporaryFiles task in App_Startup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Recording cache folder | expired recording directories removed |
| state change | Updates cache folder | expired update installers removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows PC | Application lifecycle and updater | startup triggers background ClearTemporaryFiles task | attiva | ScreenToGif/App.xaml.cs:203 | MainViewModel.ClearTemporaryFiles |
| 2 | Application lifecycle and updater | Recording cache folder | delete expired unlocked recording folders and check free disk space | scrive | ScreenToGif/ViewModel/ApplicationViewModel.cs:788 | Directory.Delete(folder.FullName, true) |
| 3 | Application lifecycle and updater | Updates cache folder | delete expired cached update files | scrive | ScreenToGif/ViewModel/ApplicationViewModel.cs:810 | File.Delete(file.FullName) |

### Live localization update and customization

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico, funzionale |
| nodes | User, Options, Localization cache and fetcher, Localization cache folder, GitHub, DataHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Options | Language settings page and Localization dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Localization cache folder | updated XAML resource dictionary cached on disk |
| state change | Localization cache and fetcher | updated XAML resource dictionary merged into application resources |
| shown value | Options | available and custom localizations updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Options | language change or open Localization manager | attiva | ScreenToGif/Views/Settings/LanguageSettings.xaml.cs:30 | LocalizationHelper.SelectCulture |
| 2 | Options | Localization cache and fetcher | load culture dictionary and check for newer translation commit | chiama | ScreenToGif.Util/LocalizationHelper.cs:144 | CheckForUpdates(culture) |
| 3 | Localization cache and fetcher | GitHub | GET commits and base64 contents of StringResources.{culture}.xaml | chiama | ScreenToGif.Util/LocalizationHelper.cs:283 | api.github.com/repos/NickeManarin/ScreenToGif/contents |
| 4 | GitHub | Localization cache and fetcher | base64-encoded XAML string dictionary | trasferisce | ScreenToGif.Util/LocalizationHelper.cs:315 | FromBase64String(contentBase64) |
| 5 | Localization cache and fetcher | Localization cache folder | decoded StringResources.{culture}.new.xaml file written to cache | scrive | ScreenToGif.Util/LocalizationHelper.cs:317 | File.WriteAllTextAsync(file, decoded) |
| 6 | Localization cache folder | Localization cache and fetcher | cached XAML resource dictionary loaded and merged into app resources | legge | ScreenToGif.Util/LocalizationHelper.cs:212 | new FileStream(file, FileMode.Open, FileAccess.Read |
| 7 | Options | DataHub | GET IETF language codes datapackage in Localization dialog | chiama | ScreenToGif/Windows/Other/Localization.xaml.cs:435 | datahub.io/core/language-codes/datapackage.json |
| 8 | DataHub | Options | language tag list used to validate imported XAML resources | trasferisce | ScreenToGif/Windows/Other/Localization.xaml.cs:455 | ietf-language-tags_json |

### Translation authoring in Translator app

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Translator contributor, Translator window, GitHub, DataHub, Translator files and logs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Translator window | Refresh, Open, and Save commands in TranslatorWindow |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Translator files and logs | translated StringResources XAML file saved to disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Translator contributor | Translator window | launch Translator, select language, edit strings, and Save | attiva | Other/Translator/TranslatorWindow.xaml:53 | Click="Refresh_Click" |
| 2 | Translator window | DataHub | GET IETF language codes datapackage | chiama | Other/Translator/TranslatorWindow.xaml.cs:728 | datahub.io/core/language-codes/datapackage.json |
| 3 | DataHub | Translator window | IETF language code options | trasferisce | Other/Translator/TranslatorWindow.xaml.cs:701 | WebRequest.Create(path) |
| 4 | Translator window | GitHub | GET StringResources localization list and XAML resource files | chiama | Other/Translator/TranslatorWindow.xaml.cs:385 | api.github.com/repos/NickeManarin/ScreenToGif/contents/ScreenToGif/Resources/Localization |
| 5 | GitHub | Translator window | base English and target StringResources XAML files | trasferisce | Other/Translator/TranslatorWindow.xaml.cs:410 | DownloadFileAsync(new Uri(downloadUrl), name) |
| 6 | Translator files and logs | Translator window | existing local XAML translation file imported via Open | legge | Other/Translator/TranslatorWindow.xaml.cs:235 | File.ReadAllText(ofd.FileName |
| 7 | Translator window | Translator files and logs | exported StringResources.<culture>.xaml file | scrive | Other/Translator/TranslatorWindow.xaml.cs:619 | File.WriteAllText(path |

### Solution restore and publish

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, ScreenToGif, NuGet, Desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | ScreenToGif | dotnet restore / dotnet build / dotnet publish on GifRecorder.sln |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Desktop app | built Windows executable artifacts and PostBuildEvent/AfterBuild outputs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | ScreenToGif | dotnet restore, build, or publish using GifRecorder.sln and PublishProfiles | attiva | GifRecorder.sln:16 | ScreenToGif\ScreenToGif.csproj |
| 2 | ScreenToGif | NuGet | restore centrally versioned packages from Directory.Packages.props | usa | Directory.Packages.props:3 | ManagePackageVersionsCentrally |
| 3 | ScreenToGif | Desktop app | compiled x86, x64, or ARM64 single-file or self-contained binaries | scrive | ScreenToGif/Properties/PublishProfiles/Publish as x64.pubxml:9 | <PublishDir>bin\Publish\Full-Single\x64</PublishDir> |

### Release announcement on Discord

| field | value |
| --- | --- |
| area | comunicazioni |
| types | devops, operativo |
| nodes | Maintainer, GitHub, Github Actions, Discord release workflow, Discord |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Discord release workflow | release published or manual workflow_dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Discord | release announcement message posted in Discord News channel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | GitHub | publish release or manually dispatch workflow | attiva | .github/workflows/discord-releases.yml:7 | release: |
| 2 | GitHub | Github Actions | release published or workflow_dispatch event | attiva | .github/workflows/discord-releases.yml:11 | workflow_dispatch: |
| 3 | Github Actions | Discord release workflow | run released job on ubuntu-latest with webhook secrets | chiama | .github/workflows/discord-releases.yml:18 | runs-on: ubuntu-latest |
| 4 | Discord release workflow | Discord | styled release notes posted via webhook | chiama | .github/workflows/discord-releases.yml:26 | nhevia/discord-styled-releases@main |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| dotnet-project | ScreenToGif | ScreenToGif/ScreenToGif.csproj |
| dotnet-project | ScreenToGif.Model | ScreenToGif.Model/ScreenToGif.Domain.csproj |
| dotnet-project | ScreenToGif.Native | ScreenToGif.Native/ScreenToGif.Native.csproj |
| dotnet-project | ScreenToGif.Util | ScreenToGif.Util/ScreenToGif.Util.csproj |
| dotnet-project | ScreenToGif.ViewModel | ScreenToGif.ViewModel/ScreenToGif.ViewModel.csproj |
| dotnet-project | ScreenToGif.Test | ScreenToGif.Test/ScreenToGif.Test.csproj |
| dotnet-project | Other/Translator | Other/Translator/Translator.csproj |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | runnable | description | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ScreenToGif | windows | ScreenToGif | dotnet | ScreenToGif/ScreenToGif.csproj |  | csharp, xml, css | `[{"tool": "dotnet", "version": "net9.0-windows7.0", "declared_in": "ScreenToGif/ScreenToGif.csproj:3"}]` | csharp, dotnet, wpf, winforms, sharpdx, direct3d11, directshow, kgysoft-drawing, kgysoft-drawing-wpf, system-management, wmi, win32, ffmpeg, gifski | `{"command": "dotnet run", "declared_in": "ScreenToGif/ScreenToGif.csproj:5", "surface": "windows"}` | yes | WPF desktop app that records the screen, a webcam or a sketch board, with an editor that exports to GIF, video and other formats. |  |
| ScreenToGif.Domain | library | ScreenToGif.Model | dotnet | ScreenToGif.Model/ScreenToGif.Domain.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net9.0-windows7.0", "declared_in": "ScreenToGif.Model/ScreenToGif.Domain.csproj:3"}]` | csharp, dotnet, wpf |  | no | Class library of the domain: enums, events, exceptions, interfaces, models and structs shared by the other projects. |  |
| ScreenToGif.Native | library | ScreenToGif.Native | dotnet | ScreenToGif.Native/ScreenToGif.Native.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net9.0-windows7.0", "declared_in": "ScreenToGif.Native/ScreenToGif.Native.csproj:3"}]` | csharp, dotnet, wpf, winforms, win32 |  | no | Class library of the Win32 interop: external declarations, structs, constants and helpers. |  |
| ScreenToGif.Util | library | ScreenToGif.Util | dotnet | ScreenToGif.Util/ScreenToGif.Util.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net9.0-windows7.0", "declared_in": "ScreenToGif.Util/ScreenToGif.Util.csproj:3"}]` | csharp, dotnet, wpf, kgysoft-corelibraries, sharpcompress, system-drawing-common, named-pipes, ffmpeg, gifski |  | no | Class library of utilities: settings, codecs and encoders interop, inter-process channel, localization and helpers. |  |
| ScreenToGif.ViewModel | library | ScreenToGif.ViewModel | dotnet | ScreenToGif.ViewModel/ScreenToGif.ViewModel.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net9.0-windows7.0", "declared_in": "ScreenToGif.ViewModel/ScreenToGif.ViewModel.csproj:3"}]` | csharp, dotnet, wpf, kgysoft-drawing-core, sharpcompress, ffmpeg, gifski |  | no | Class library of the view models of the recorders and the editor, with export and upload presets and tasks. |  |
| ScreenToGif.Test | library | ScreenToGif.Test | dotnet | ScreenToGif.Test/ScreenToGif.Test.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net9.0-windows7.0", "declared_in": "ScreenToGif.Test/ScreenToGif.Test.csproj:3"}]` | csharp, dotnet, xunit, coverlet, wpf |  | no | xUnit test project: theme contrast, image comparison and Yandex upload tests. | `{"command": "dotnet test", "declared_in": "ScreenToGif.Test/ScreenToGif.Test.csproj:13", "runner": "xunit", "source": "convention"}` |
| Translator | windows | Other/Translator | dotnet | Other/Translator/Translator.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net8.0-windows", "declared_in": "Other/Translator/Translator.csproj:3"}]` | csharp, dotnet, wpf, microsoft-windows-compatibility | `{"command": "dotnet run", "declared_in": "Other/Translator/Translator.csproj:4", "surface": "windows"}` | yes | WPF companion app to translate the localization resources of ScreenToGif. |  |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| project_reference | ScreenToGif | ScreenToGif.Native | ScreenToGif/ScreenToGif.csproj:167 |
| project_reference | ScreenToGif | ScreenToGif.ViewModel | ScreenToGif/ScreenToGif.csproj:168 |
| project_reference | ScreenToGif.Native | ScreenToGif.Domain | ScreenToGif.Native/ScreenToGif.Native.csproj:75 |
| project_reference | ScreenToGif.Util | ScreenToGif.Domain | ScreenToGif.Util/ScreenToGif.Util.csproj:91 |
| project_reference | ScreenToGif.Util | ScreenToGif.Native | ScreenToGif.Util/ScreenToGif.Util.csproj:92 |
| project_reference | ScreenToGif.ViewModel | ScreenToGif.Domain | ScreenToGif.ViewModel/ScreenToGif.ViewModel.csproj:15 |
| project_reference | ScreenToGif.ViewModel | ScreenToGif.Util | ScreenToGif.ViewModel/ScreenToGif.ViewModel.csproj:16 |
| project_reference | ScreenToGif.Test | ScreenToGif.ViewModel | ScreenToGif.Test/ScreenToGif.Test.csproj:27 |
| project_reference | ScreenToGif.Test | ScreenToGif | ScreenToGif.Test/ScreenToGif.Test.csproj:28 |

## 8. External services and projects

| name | type | declared_in | registry | url | used_by |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | ScreenToGif/ViewModel/ApplicationViewModel.cs:973, ScreenToGif.Util/GitHubHelper.cs:17, ScreenToGif.Util/LocalizationHelper.cs:242, ScreenToGif.Util/LocalizationHelper.cs:283, Other/Translator/TranslatorWindow.xaml.cs:336 | github | https://api.github.com | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.CheckOnGithub, ScreenToGif.Util/GitHubHelper.cs::GitHubHelper.GetLatestRelease, ScreenToGif.Util/LocalizationHelper.cs::LocalizationHelper.GetWhenResourceWasUpdatedAsync, ScreenToGif.Util/LocalizationHelper.cs::LocalizationHelper.DownloadLatestAsync, Other/Translator/TranslatorWindow.xaml.cs::TranslatorWindow.DownloadSingleResourceAsync, Other/Translator/TranslatorWindow.xaml.cs::TranslatorWindow.DownloadResourcesAsync |
| FossHub | servizio o API | ScreenToGif/ViewModel/ApplicationViewModel.cs:1158 |  | https://www.fosshub.com/feed/5bfc6fce8c9fe8186f809d24.json | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.CheckOnFosshub |
|  | servizio o API | ScreenToGif/Windows/Other/Downloader.xaml.cs:35, ScreenToGif/Windows/Other/Downloader.xaml.cs:38, ScreenToGif/Windows/Other/Downloader.xaml.cs:39 | github.pages | https://nickemanarin.github.io/ScreenToGif-Website/downloads/ | ScreenToGif/Windows/Other/Downloader.xaml.cs::Downloader.Download |
| Imgur | servizio o API | ScreenToGif/Cloud/Imgur.cs:65, ScreenToGif/Cloud/Imgur.cs:120, ScreenToGif/Cloud/Imgur.cs:144, ScreenToGif/Cloud/Imgur.cs:164 |  | https://api.imgur.com | ScreenToGif/Cloud/Imgur.cs::Imgur.UploadFileAsync, ScreenToGif/Cloud/Imgur.cs::Imgur.GetAuthorizationAdress, ScreenToGif/Cloud/Imgur.cs::Imgur.GetTokens, ScreenToGif/Cloud/Imgur.cs::Imgur.RefreshToken, ScreenToGif/Cloud/Imgur.cs::Imgur.GetAlbums |
| Yandex.Disk | servizio o API | ScreenToGif/Cloud/YandexDisk.cs:26, ScreenToGif/Cloud/YandexDisk.cs:36, ScreenToGif/Cloud/YandexDisk.cs:117 |  | https://cloud-api.yandex.net | ScreenToGif/Cloud/YandexDisk.cs::YandexDisk.UploadFileAsync, ScreenToGif/Cloud/YandexDisk.cs::YandexDisk.GetAuthorizationAdress, ScreenToGif.Test/Facts/YandexUpload.cs::YandexUpload.CanUploadFile |
| Feedback relay API | servizio o API | ScreenToGif.Util/Secret.cs:5, ScreenToGif/Util/FeedbackHelper.cs:92, ScreenToGif/Util/FeedbackHelper.cs:103 |  |  | ScreenToGif/Util/FeedbackHelper.cs::FeedbackHelper.SendToServer |
| SMTP mail server | servizio o API | ScreenToGif.Util/Secret.cs:7, ScreenToGif.Util/Secret.cs:13, ScreenToGif/Util/FeedbackHelper.cs:41 |  |  | ScreenToGif/Util/FeedbackHelper.cs::FeedbackHelper.SendInternal |
| DataHub | servizio o API | ScreenToGif/Windows/Other/Localization.xaml.cs:435, Other/Translator/TranslatorWindow.xaml.cs:728 |  | https://datahub.io/core/language-codes/datapackage.json | ScreenToGif/Windows/Other/Localization.xaml.cs::Localization.GetLanguageCodesPathAsync, Other/Translator/TranslatorWindow.xaml.cs::TranslatorWindow.GetLanguageCodesPathAsync |
|  | altro | ScreenToGif/Util/EncodingManager.cs:1779, ScreenToGif.ViewModel/VideoSourceViewModel.cs:348, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:374, ScreenToGif.Util/PathHelper.cs:126 | ffmpeg |  | ScreenToGif/Util/EncodingManager.cs::EncodingManager.EncodeWithFfmpeg, ScreenToGif/Util/EncodingManager.cs::EncodingManager.SecondPassFfmpeg, ScreenToGif.ViewModel/VideoSourceViewModel.cs::VideoSourceViewModel.LoadPreview, ScreenToGif.ViewModel/VideoSourceViewModel.cs::VideoSourceViewModel.GetScreencap, ScreenToGif.ViewModel/VideoSourceViewModel.cs::VideoSourceViewModel.Import, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs::PluginSettingsViewModel.VerifyFFmpeg, ScreenToGif.Util/PathHelper.cs::PathHelper.CheckFfmpegVersion |
| Gifski | altro | ScreenToGif.Util/GifskiInterop.cs:53, ScreenToGif/Util/EncodingManager.cs:796 |  |  | ScreenToGif.Util/GifskiInterop.cs::GifskiInterop, ScreenToGif/Util/EncodingManager.cs::EncodingManager.Encode, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs::PluginSettingsViewModel.VerifyGifski |
|  | servizio o API | .github/workflows/discord-releases.yml:18 | github.actions |  | .github/workflows/discord-releases.yml |
|  | servizio o API | .github/workflows/discord-releases.yml:26 | discord |  | .github/workflows/discord-releases.yml |
|  | altro | Directory.Packages.props:3 | nuget |  | ScreenToGif/ScreenToGif.csproj, ScreenToGif.Util/ScreenToGif.Util.csproj, ScreenToGif.ViewModel/ScreenToGif.ViewModel.csproj, ScreenToGif.Test/ScreenToGif.Test.csproj, Other/Translator/Translator.csproj |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| ScreenToGif | ScreenToGif/App.xaml.cs::App.App_Startup | ScreenToGif/App.xaml.cs:47 | WPF Application Startup event (StartupObject ScreenToGif.App in ScreenToGif/ScreenToGif.csproj:27) |
| Translator | Other/Translator/App.xaml.cs::App.App_Startup | Other/Translator/App.xaml.cs:11 | WPF Application Startup event launching TranslatorWindow.xaml (Other/Translator/App.xaml:4) |

### window

| module | template | title | symbol | at |
| --- | --- | --- | --- | --- |
| ScreenToGif | ScreenToGif/Windows/Other/Startup.xaml | ScreenToGif - StartUp | ScreenToGif/Windows/Other/Startup.xaml.cs::Startup | ScreenToGif/Windows/Other/Startup.xaml.cs:14 |
| ScreenToGif | ScreenToGif/Windows/Recorder.xaml | ScreenToGif | ScreenToGif/Windows/Recorder.xaml.cs::Recorder | ScreenToGif/Windows/Recorder.xaml.cs:37 |
| ScreenToGif | ScreenToGif/Windows/NewRecorder.xaml | ScreenToGif | ScreenToGif/Windows/NewRecorder.xaml.cs::NewRecorder | ScreenToGif/Windows/NewRecorder.xaml.cs:35 |
| ScreenToGif | ScreenToGif/Windows/Webcam.xaml | ScreenToGif - Webcam Recorder | ScreenToGif/Windows/Webcam.xaml.cs::Webcam | ScreenToGif/Windows/Webcam.xaml.cs:23 |
| ScreenToGif | ScreenToGif/Windows/Board.xaml | ScreenToGif - Board Recorder | ScreenToGif/Windows/Board.xaml.cs::Board | ScreenToGif/Windows/Board.xaml.cs:23 |
| ScreenToGif | ScreenToGif/Windows/Editor.xaml | ScreenToGif - Editor | ScreenToGif/Windows/Editor.xaml.cs::Editor | ScreenToGif/Windows/Editor.xaml.cs:60 |
| ScreenToGif | ScreenToGif/Windows/Options.xaml | ScreenToGif - Options | ScreenToGif/Windows/Options.xaml.cs::Options | ScreenToGif/Windows/Options.xaml.cs:14 |
| ScreenToGif | ScreenToGif/Windows/Other/Encoder.xaml | Encoder | ScreenToGif/Windows/Other/Encoder.xaml.cs::Encoder | ScreenToGif/Windows/Other/Encoder.xaml.cs:9 |
| ScreenToGif | ScreenToGif/Windows/Other/DownloadDialog.xaml | ScreenToGif - Updater | ScreenToGif/Windows/Other/DownloadDialog.xaml.cs::DownloadDialog | ScreenToGif/Windows/Other/DownloadDialog.xaml.cs:17 |
| ScreenToGif | ScreenToGif/Windows/Other/Downloader.xaml | ScreenToGif - Downloader | ScreenToGif/Windows/Other/Downloader.xaml.cs::Downloader | ScreenToGif/Windows/Other/Downloader.xaml.cs:12 |
| ScreenToGif | ScreenToGif/Windows/Other/Feedback.xaml | Feedback | ScreenToGif/Windows/Other/Feedback.xaml.cs::Feedback | ScreenToGif/Windows/Other/Feedback.xaml.cs:25 |
| ScreenToGif | ScreenToGif/Windows/Other/Upload.xaml | Upload Service | ScreenToGif/Windows/Other/Upload.xaml.cs::Upload | ScreenToGif/Windows/Other/Upload.xaml.cs:14 |
| ScreenToGif | ScreenToGif/Windows/Other/UploadHistory.xaml | Upload History | ScreenToGif/Windows/Other/UploadHistory.xaml.cs::UploadHistory | ScreenToGif/Windows/Other/UploadHistory.xaml.cs:10 |
| ScreenToGif | ScreenToGif/Windows/Other/Localization.xaml | Localization | ScreenToGif/Windows/Other/Localization.xaml.cs::Localization | ScreenToGif/Windows/Other/Localization.xaml.cs:22 |
| ScreenToGif | ScreenToGif/Windows/Other/VideoSource.xaml | Import frames from video | ScreenToGif/Windows/Other/VideoSource.xaml.cs::VideoSource | ScreenToGif/Windows/Other/VideoSource.xaml.cs:11 |
| ScreenToGif | ScreenToGif/Windows/Other/Troubleshoot.xaml | Troubleshoot | ScreenToGif/Windows/Other/Troubleshoot.xaml.cs::Troubleshoot | ScreenToGif/Windows/Other/Troubleshoot.xaml.cs:16 |
| Translator | Other/Translator/TranslatorWindow.xaml | ScreenToGif - Translator | Other/Translator/TranslatorWindow.xaml.cs::TranslatorWindow | Other/Translator/TranslatorWindow.xaml.cs:27 |

### page

| module | template | title | symbol | at | rendered_by |
| --- | --- | --- | --- | --- | --- |
| ScreenToGif | ScreenToGif/Views/Settings/ApplicationSettings.xaml | Application | ScreenToGif/Views/Settings/ApplicationSettings.xaml.cs::ApplicationSettings | ScreenToGif/Views/Settings/ApplicationSettings.xaml.cs:14 | ScreenToGif/Windows/Options.xaml.cs::Options.Navigate |
| ScreenToGif | ScreenToGif/Views/Settings/RecorderSettings.xaml | Recorder | ScreenToGif/Views/Settings/RecorderSettings.xaml.cs::RecorderSettings | ScreenToGif/Views/Settings/RecorderSettings.xaml.cs:5 | ScreenToGif/Windows/Options.xaml.cs::Options.Navigate |
| ScreenToGif | ScreenToGif/Views/Settings/EditorSettings.xaml | Editor | ScreenToGif/Views/Settings/EditorSettings.xaml.cs::EditorSettings | ScreenToGif/Views/Settings/EditorSettings.xaml.cs:11 | ScreenToGif/Windows/Options.xaml.cs::Options.Navigate |
| ScreenToGif | ScreenToGif/Views/Settings/TasksSettings.xaml | Tasks | ScreenToGif/Views/Settings/TasksSettings.xaml.cs::TasksSettings | ScreenToGif/Views/Settings/TasksSettings.xaml.cs:13 | ScreenToGif/Windows/Options.xaml.cs::Options.Navigate |
| ScreenToGif | ScreenToGif/Views/Settings/ShortcutsSettings.xaml | Shortcuts | ScreenToGif/Views/Settings/ShortcutsSettings.xaml.cs::ShortcutsSettings | ScreenToGif/Views/Settings/ShortcutsSettings.xaml.cs:14 | ScreenToGif/Windows/Options.xaml.cs::Options.Navigate |
| ScreenToGif | ScreenToGif/Views/Settings/LanguageSettings.xaml | Language | ScreenToGif/Views/Settings/LanguageSettings.xaml.cs::LanguageSettings | ScreenToGif/Views/Settings/LanguageSettings.xaml.cs:15 | ScreenToGif/Windows/Options.xaml.cs::Options.Navigate |
| ScreenToGif | ScreenToGif/Views/Settings/StorageSettings.xaml | Storage | ScreenToGif/Views/Settings/StorageSettings.xaml.cs::StorageSettings | ScreenToGif/Views/Settings/StorageSettings.xaml.cs:18 | ScreenToGif/Windows/Options.xaml.cs::Options.Navigate |
| ScreenToGif | ScreenToGif/Views/Settings/UploadSettings.xaml | Cloud | ScreenToGif/Views/Settings/UploadSettings.xaml.cs::UploadSettings | ScreenToGif/Views/Settings/UploadSettings.xaml.cs:16 | ScreenToGif/Windows/Options.xaml.cs::Options.Navigate |
| ScreenToGif | ScreenToGif/Views/Settings/PluginSettings.xaml | Extras | ScreenToGif/Views/Settings/PluginSettings.xaml.cs::PluginSettings | ScreenToGif/Views/Settings/PluginSettings.xaml.cs:16 | ScreenToGif/Windows/Options.xaml.cs::Options.Navigate |
| ScreenToGif | ScreenToGif/Views/Settings/DonateSettings.xaml | Donate | ScreenToGif/Views/Settings/DonateSettings.xaml.cs::DonateSettings | ScreenToGif/Views/Settings/DonateSettings.xaml.cs:9 | ScreenToGif/Windows/Options.xaml.cs::Options.Navigate |
| ScreenToGif | ScreenToGif/Views/Settings/AboutSettings.xaml | About | ScreenToGif/Views/Settings/AboutSettings.xaml.cs::AboutSettings | ScreenToGif/Views/Settings/AboutSettings.xaml.cs:9 | ScreenToGif/Windows/Options.xaml.cs::Options.Navigate |

### action

| module | label | in | at | handler |
| --- | --- | --- | --- | --- |
| ScreenToGif | Recorder | ScreenToGif/Windows/Other/Startup.xaml | ScreenToGif/Windows/Other/Startup.xaml:61 | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.OpenRecorder |
| ScreenToGif | Webcam | ScreenToGif/Windows/Other/Startup.xaml | ScreenToGif/Windows/Other/Startup.xaml:66 | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.OpenWebcamRecorder |
| ScreenToGif | Board | ScreenToGif/Windows/Other/Startup.xaml | ScreenToGif/Windows/Other/Startup.xaml:71 | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.OpenBoardRecorder |
| ScreenToGif | Editor | ScreenToGif/Windows/Other/Startup.xaml | ScreenToGif/Windows/Other/Startup.xaml:76 | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.OpenEditor |
| ScreenToGif | Options | ScreenToGif/Windows/Other/Startup.xaml | ScreenToGif/Windows/Other/Startup.xaml:48 | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.OpenOptions |
| ScreenToGif | New Release update link | ScreenToGif/Windows/Other/Startup.xaml | ScreenToGif/Windows/Other/Startup.xaml:39 | ScreenToGif/Windows/Other/Startup.xaml.cs::Startup.Update_Executed |
| ScreenToGif | Tray menu Feedback | ScreenToGif/App.xaml | ScreenToGif/App.xaml:99 | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.OpenFeedback |
| ScreenToGif | Tray menu Exit | ScreenToGif/App.xaml | ScreenToGif/App.xaml:102 | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.ExitApplication |
| ScreenToGif | Record (Classic Recorder) | ScreenToGif/Windows/Recorder.xaml | ScreenToGif/Windows/Recorder.xaml:328 | ScreenToGif/Windows/Recorder.xaml.cs::Recorder.Record |
| ScreenToGif | Record (New Recorder) | ScreenToGif/Windows/NewRecorder.xaml | ScreenToGif/Windows/NewRecorder.xaml:306 | ScreenToGif/Windows/NewRecorder.xaml.cs::NewRecorder.Record |
| ScreenToGif | Record / Pause (Webcam) | ScreenToGif/Windows/Webcam.xaml | ScreenToGif/Windows/Webcam.xaml:147 | ScreenToGif/Windows/Webcam.xaml.cs::Webcam.RecordPauseButton_Click |
| ScreenToGif | Draw / Record (Board) | ScreenToGif/Windows/Board.xaml | ScreenToGif/Windows/Board.xaml:187 | ScreenToGif/Windows/Board.xaml.cs::Board.RecordPause |
| ScreenToGif | Save As / Export | ScreenToGif/Windows/Editor.xaml | ScreenToGif/Windows/Editor.xaml:227 | ScreenToGif/Windows/Editor.xaml.cs::Editor.SaveAs_Executed |
| ScreenToGif | Undo / Redo | ScreenToGif/Windows/Editor.xaml | ScreenToGif/Windows/Editor.xaml:233 | ScreenToGif/Windows/Editor.xaml.cs::Editor.Undo_Executed |
| ScreenToGif | Download FFmpeg | ScreenToGif/Views/Settings/PluginSettings.xaml | ScreenToGif/Views/Settings/PluginSettings.xaml:33 | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs::PluginSettingsViewModel.DownloadFFmpeg |
| ScreenToGif | Download Gifski | ScreenToGif/Views/Settings/PluginSettings.xaml | ScreenToGif/Views/Settings/PluginSettings.xaml:55 | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs::PluginSettingsViewModel.DownloadGifski |
| ScreenToGif | Imgur Authorize | ScreenToGif/UserControls/ImgurPanel.xaml | ScreenToGif/UserControls/ImgurPanel.xaml:72 | ScreenToGif/UserControls/ImgurPanel.xaml.cs::ImgurPanel.AuthorizeButton_Click |
| ScreenToGif | Yandex Get Token | ScreenToGif/UserControls/YandexPanel.xaml | ScreenToGif/UserControls/YandexPanel.xaml:47 | ScreenToGif/UserControls/YandexPanel.xaml.cs::YandexPanel.TokenHyperlink_RequestNavigate |
| ScreenToGif | Send Feedback | ScreenToGif/Windows/Other/Feedback.xaml | ScreenToGif/Windows/Other/Feedback.xaml:179 | ScreenToGif/Windows/Other/Feedback.xaml.cs::Feedback.SendButton_Click |
| Translator | Refresh / Load / Export Translation | Other/Translator/TranslatorWindow.xaml | Other/Translator/TranslatorWindow.xaml:53 | Other/Translator/TranslatorWindow.xaml.cs::TranslatorWindow.Refresh_Click |

### command

| module | what | symbol | at |
| --- | --- | --- | --- |
| ScreenToGif.Util | -lang <code> \| -download <mode> <path> \| -softmode \| -hardmode \| -settings \| -new \| -open <window> \| -region <rect> \| -framerate <rate> \| -limit <timespan> \| -capture \| <files...> | ScreenToGif.Util/Arguments.cs::Arguments.Prepare | ScreenToGif.Util/Arguments.cs:85 |

### ipc

| module | what | symbol | at |
| --- | --- | --- | --- |
| ScreenToGif.Util | Named pipe ScreenToGit.InstanceSwitcher<pid> forwarding CLI arguments to the primary instance | ScreenToGif.Util/InterProcessChannel/InstanceSwitcherChannel.cs::InstanceSwitcherChannel.RegisterServer | ScreenToGif.Util/InterProcessChannel/InstanceSwitcherChannel.cs:22 |
| ScreenToGif.Util | Named pipe ScreenToGit.SettingsPersistence<pid> receiving serialized Settings.xaml in elevated -settings mode | ScreenToGif.Util/InterProcessChannel/SettingsPersistenceChannel.cs::SettingsPersistenceChannel.RegisterServer | ScreenToGif.Util/InterProcessChannel/SettingsPersistenceChannel.cs:30 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| ScreenToGif | ScreenToGif/App.xaml.cs::App.App_Exit | ScreenToGif/App.xaml.cs:290 | on WPF application shutdown; releases mutexes, cancels encodings, force-saves settings, disposes tray icon and hotkeys |
| ScreenToGif | ScreenToGif/App.xaml.cs::App.App_DispatcherUnhandledException | ScreenToGif/App.xaml.cs:239 | on unhandled WPF dispatcher exception |
| ScreenToGif | ScreenToGif/App.xaml.cs::App.CurrentDomain_UnhandledException | ScreenToGif/App.xaml.cs:258 | on unhandled AppDomain exception |
| ScreenToGif | ScreenToGif/App.xaml.cs::App.SystemEvents_UserPreferenceChanged | ScreenToGif/App.xaml.cs:275 | on Windows system theme/preference change |
| ScreenToGif | ScreenToGif/App.xaml.cs::App.RegisterShortcuts | ScreenToGif/App.xaml.cs:392 | registers global Win32 hotkeys for recorders, editor, options, and exit |
| Translator | Other/Translator/App.xaml.cs::App.App_OnDispatcherUnhandledException | Other/Translator/App.xaml.cs:17 | on unhandled Translator UI exception |

### job

| module | what | symbol | at |
| --- | --- | --- | --- |
| ScreenToGif | Startup background cleanup of expired recording and update temp folders plus low-disk check | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.ClearTemporaryFiles | ScreenToGif/App.xaml.cs:203 |
| ScreenToGif | Startup background release update check against GitHub with FossHub fallback | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.CheckForUpdates | ScreenToGif/App.xaml.cs:204 |
| ScreenToGif | Background delivery of queued HTML/zip feedback files | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.SendFeedback | ScreenToGif/App.xaml.cs:205 |
| ScreenToGif | Long-running background encoding and post-export upload/clipboard/command task | ScreenToGif/Util/EncodingManager.cs::EncodingManager.StartEncoding | ScreenToGif/Util/EncodingManager.cs:77 |

### workflow

| module | what | at |
| --- | --- | --- |
|  | Discord Releases workflow on GitHub release published or workflow_dispatch | .github/workflows/discord-releases.yml:2 |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| ScreenToGif.Test | ScreenToGif.Test/A11Y/ThemeContrastTests.cs:68 | ScreenToGif.Test/A11Y/ThemeContrastTests.cs::ThemeContrastTests.ThemeContrastShouldMeetWCAG | xunit |
| ScreenToGif.Test | ScreenToGif.Test/Facts/ImageComparison.cs:9 | ScreenToGif.Test/Facts/ImageComparison.cs::ImageComparison.CanCalculateDifference | xunit |
| ScreenToGif.Test | ScreenToGif.Test/Facts/YandexUpload.cs:16 | ScreenToGif.Test/Facts/YandexUpload.cs::YandexUpload.CanUploadFile | xunit |
| ScreenToGif.Test | ScreenToGif.Test/Facts/YandexUpload.cs:39 | ScreenToGif.Test/Facts/YandexUpload.cs::YandexUpload.ThrowExceptionWhenUploadFileWithInvalidToken | xunit |

## 10. Routes and their callers

None.

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| GET | /repos/NickeManarin/ScreenToGif/releases/latest | github | Checks for latest ScreenToGif release and installer/portable assets | ScreenToGif/ViewModel/ApplicationViewModel.cs:973 | ScreenToGif/App.xaml.cs:204 |
| GET |  | github | Downloads latest MSI, portable zip, or MSIX release asset into Updates cache | ScreenToGif/ViewModel/ApplicationViewModel.cs:1229 | ScreenToGif/ViewModel/ApplicationViewModel.cs:991, ScreenToGif/Windows/Other/DownloadDialog.xaml.cs:219 |
| GET | /feed/5bfc6fce8c9fe8186f809d24.json | FossHub | Fallback update version check when GitHub release query fails | ScreenToGif/ViewModel/ApplicationViewModel.cs:1158 | ScreenToGif/ViewModel/ApplicationViewModel.cs:902 |
| GET | /repos/{repository}/releases/latest | github | Queries latest GyanD/codexffmpeg and ImageOptim/gifski releases | ScreenToGif.Util/GitHubHelper.cs:17 | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:200, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:252 |
| GET |  | github | Downloads FFmpeg .7z release archive | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:219 | ScreenToGif/Views/Settings/PluginSettings.xaml.cs:29 |
| GET |  | github | Downloads Gifski .tar.xz release archive | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:271 | ScreenToGif/Views/Settings/PluginSettings.xaml.cs:35 |
| GET | /repos/NickeManarin/ScreenToGif/commits | github | Checks last commit timestamp for StringResources.{culture}.xaml | ScreenToGif.Util/LocalizationHelper.cs:255 | ScreenToGif.Util/LocalizationHelper.cs:186 |
| GET | /repos/NickeManarin/ScreenToGif/contents/ScreenToGif/Resources/Localization/StringResources.{culture}.xaml | github | Downloads base64-encoded updated XAML string dictionary | ScreenToGif.Util/LocalizationHelper.cs:297 | ScreenToGif.Util/LocalizationHelper.cs:199 |
| GET | /repos/NickeManarin/ScreenToGif/contents/ScreenToGif/Resources/Localization | github | Lists and downloads a single localization XAML resource in Translator app | Other/Translator/TranslatorWindow.xaml.cs:339 | Other/Translator/TranslatorWindow.xaml.cs:58 |
| GET | /repos/NickeManarin/ScreenToGif/contents/ScreenToGif/Resources/Localization | github | Lists and downloads base and target localization XAML resources in Translator app | Other/Translator/TranslatorWindow.xaml.cs:388 | Other/Translator/TranslatorWindow.xaml.cs:121 |
| GET |  | github.pages | Downloads legacy Gifski.zip or FFmpeg zip archive in -download CLI mode | ScreenToGif/Windows/Other/Downloader.xaml.cs:75 | ScreenToGif/App.xaml.cs:83 |
| GET | /oauth2/authorize | Imgur | Builds browser OAuth2 authorization URL for Imgur PIN flow | ScreenToGif/Cloud/Imgur.cs:65 | ScreenToGif/UserControls/ImgurPanel.xaml.cs:41 |
| POST | /oauth2/token | Imgur | Exchanges OAuth PIN or refresh token for Imgur access/refresh tokens | ScreenToGif/Cloud/Imgur.cs:144 | ScreenToGif/UserControls/ImgurPanel.xaml.cs:66, ScreenToGif/Cloud/Imgur.cs:107 |
| GET | /3/account/me/albums | Imgur | Fetches authenticated user's Imgur albums | ScreenToGif/Cloud/Imgur.cs:120 | ScreenToGif/UserControls/ImgurPanel.xaml.cs:106 |
| POST | /3/image | Imgur | Uploads encoded image or GIF to Imgur anonymously or with Bearer token | ScreenToGif/Cloud/Imgur.cs:164 | ScreenToGif/Util/EncodingManager.cs:1166 |
| GET | /authorize | Yandex.Disk | Builds browser OAuth token URL on oauth.yandex.ru or oauth.yandex.com | ScreenToGif/Cloud/YandexDisk.cs:117 | ScreenToGif/UserControls/YandexPanel.xaml.cs:36 |
| GET | /v1/disk/resources/upload | Yandex.Disk | Requests signed upload URL for app:/<filename> with OAuth header | ScreenToGif/Cloud/YandexDisk.cs:26 | ScreenToGif/Util/EncodingManager.cs:1166, ScreenToGif.Test/Facts/YandexUpload.cs:25 |
| PUT |  | Yandex.Disk | Streams exported file bytes to signed Yandex.Disk upload href | ScreenToGif/Cloud/YandexDisk.cs:104 | ScreenToGif/Cloud/YandexDisk.cs:33 |
| GET | /v1/disk/resources/download | Yandex.Disk | Retrieves download URL for uploaded Yandex.Disk file | ScreenToGif/Cloud/YandexDisk.cs:36 | ScreenToGif/Util/EncodingManager.cs:1166 |
| POST | /api/v1/relay/send | Feedback relay API | Posts multipart feedback HTML and zip file to compile-time Secret.ServerAddress | ScreenToGif/Util/FeedbackHelper.cs:103 | ScreenToGif/ViewModel/ApplicationViewModel.cs:868 |
|  |  | SMTP mail server | Fallback SSL SMTP dispatch of HTML feedback and attachments | ScreenToGif/Util/FeedbackHelper.cs:70 | ScreenToGif/Util/FeedbackHelper.cs:30 |
| GET | /core/language-codes/datapackage.json | DataHub | Fetches IETF language tags metadata to validate imported localizations | ScreenToGif/Windows/Other/Localization.xaml.cs:435 | ScreenToGif/Windows/Other/Localization.xaml.cs:402 |
| GET | /core/language-codes/datapackage.json | DataHub | Fetches IETF language tags metadata for Translator language picker | Other/Translator/TranslatorWindow.xaml.cs:728 | Other/Translator/TranslatorWindow.xaml.cs:696 |
|  |  | ffmpeg | Spawns ffmpeg.exe child process for first-pass video/GIF/WebP/APNG/AVIF encoding | ScreenToGif/Util/EncodingManager.cs:1789 | ScreenToGif/Util/EncodingManager.cs:601, ScreenToGif/Util/EncodingManager.cs:774, ScreenToGif/Util/EncodingManager.cs:1057 |
|  |  | ffmpeg | Spawns ffmpeg.exe child process for second-pass encoding | ScreenToGif/Util/EncodingManager.cs:1878 | ScreenToGif/Util/EncodingManager.cs:1856 |
|  |  | ffmpeg | Spawns ffmpeg.exe child process to probe video metadata for import preview | ScreenToGif.ViewModel/VideoSourceViewModel.cs:361 | ScreenToGif/Windows/Other/VideoSource.xaml.cs:92, ScreenToGif.ViewModel/VideoSourceViewModel.cs:116 |
|  |  | ffmpeg | Spawns ffmpeg.exe child process to extract a single preview frame | ScreenToGif.ViewModel/VideoSourceViewModel.cs:613 | ScreenToGif.ViewModel/VideoSourceViewModel.cs:547, ScreenToGif.ViewModel/VideoSourceViewModel.cs:572 |
|  |  | ffmpeg | Spawns ffmpeg.exe child process to extract all video frames during import | ScreenToGif.ViewModel/VideoSourceViewModel.cs:706 | ScreenToGif.ViewModel/VideoSourceViewModel.cs:683 |
|  |  | ffmpeg | Runs ffmpeg.exe -version to verify plugin installation in Extras settings | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:374 | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:224, ScreenToGif/Views/Settings/PluginSettings.xaml.cs:45 |
|  |  | ffmpeg | Runs ffmpeg.exe -version when probing local/ProgramData/PATH FFmpeg binary | ScreenToGif.Util/PathHelper.cs:126 | ScreenToGif.Util/PathHelper.cs:62, ScreenToGif.Util/PathHelper.cs:73, ScreenToGif.Util/PathHelper.cs:83, ScreenToGif.Util/PathHelper.cs:111 |
|  |  | Gifski | Dynamically loads native gifski.dll exports via LoadLibrary/GetProcAddress | ScreenToGif.Util/GifskiInterop.cs:53 | ScreenToGif/Util/EncodingManager.cs:796, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:411 |
| POST |  | discord | Posts styled release notes to Discord webhook via nhevia/discord-styled-releases@main | .github/workflows/discord-releases.yml:26 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| filesystem/temp-recording-cache | %temp%/ScreenToGif/Recording/<timestamp>/ (Project.json, PNG frames, Frames.cache, ActionStack Undo/Redo, Encode, Import) | ScreenToGif/Model/ProjectInfo.cs:81, ScreenToGif/Model/ProjectInfo.cs:86, ScreenToGif/Model/ProjectInfo.cs:106 | filesystem | ScreenToGif/Model/ProjectInfo.cs::ProjectInfo.CreateProjectFolder, ScreenToGif/Model/ProjectInfo.cs::ProjectInfo.Persist, ScreenToGif/Model/ProjectInfo.cs::ProjectInfo.CopyToExport, ScreenToGif/Capture/ImageCapture.cs::ImageCapture.Save, ScreenToGif/Capture/CachedCapture.cs::CachedCapture.Start, ScreenToGif/Capture/CachedCapture.cs::CachedCapture.Save, ScreenToGif/Capture/DirectImageCapture.cs::DirectImageCapture.Save, ScreenToGif/Capture/DirectCachedCapture.cs::DirectCachedCapture.Start, ScreenToGif/Capture/DirectCachedCapture.cs::DirectCachedCapture.Save, ScreenToGif/Windows/Webcam.xaml.cs::Webcam.AddFrames, ScreenToGif/Windows/Board.xaml.cs::Board.AddFrames, ScreenToGif/Util/ActionStack.cs::ActionStack.SaveState, ScreenToGif/Util/ActionStack.cs::ActionStack.Undo, ScreenToGif/Util/ActionStack.cs::ActionStack.Redo, ScreenToGif/Util/ClipBoard.cs::Clipboard.Copy, ScreenToGif/Util/ClipBoard.cs::Clipboard.Cut, ScreenToGif.ViewModel/VideoSourceViewModel.cs::VideoSourceViewModel.Import, ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.ClearRecordingCache, ScreenToGif/Util/StorageUtils.cs::StorageUtils.PurgeCache | ScreenToGif/Windows/Editor.xaml.cs::Editor.Load, ScreenToGif/Model/ProjectInfo.cs::ProjectInfo.CopyToExport, ScreenToGif/Util/ActionStack.cs::ActionStack.SaveState, ScreenToGif/Util/ActionStack.cs::ActionStack.Undo, ScreenToGif/Util/ActionStack.cs::ActionStack.Redo, ScreenToGif/Util/ClipBoard.cs::Clipboard.Paste |
| filesystem/exported-media | User-selected output folder or temp folder holding exported GIF, APNG, WebP, AVIF, video, PSD, image, ZIP, and .stg files | ScreenToGif/Util/EncodingManager.cs:497 | filesystem | ScreenToGif/Util/EncodingManager.cs::EncodingManager.Encode, ScreenToGif/Util/EncodingManager.cs::EncodingManager.EncodeKGySoftGif, ScreenToGif/Util/EncodingManager.cs::EncodingManager.EncodeWithFfmpeg, ScreenToGif.Util/GifskiInterop.cs::GifskiInterop.SetOutput | ScreenToGif/Util/EncodingManager.cs::EncodingManager.Encode, ScreenToGif/Cloud/Imgur.cs::Imgur.UploadFileAsync, ScreenToGif/Cloud/YandexDisk.cs::YandexDisk.UploadFileAsync |
| filesystem/settings-xaml | %AppData%/ScreenToGif/Settings.xaml and optional portable Settings.xaml beside executable | ScreenToGif.Util/Settings/UserSettings.cs:66, ScreenToGif.Util/Settings/UserSettings.cs:67 | filesystem | ScreenToGif.Util/Settings/UserSettings.cs::UserSettings.Save, ScreenToGif.Util/Settings/UserSettings.cs::UserSettings.SaveFromAnotherInstance, ScreenToGif.Util/Settings/UserSettings.cs::UserSettings.CreateLocalSettings, ScreenToGif.Util/Settings/UserSettings.cs::UserSettings.RemoveLocalSettings, ScreenToGif.Util/Settings/UserSettings.cs::UserSettings.RemoveAppDataSettings | ScreenToGif.Util/Settings/UserSettings.cs::UserSettings.LoadSettings, ScreenToGif/Windows/Other/Feedback.xaml.cs::Feedback.LoadFiles |
| filesystem/feedback-queue | %temp%/ScreenToGif/Feedback/ (.html reports and .zip attachment archives) | ScreenToGif/Windows/Other/Feedback.xaml.cs:385, ScreenToGif/ViewModel/ApplicationViewModel.cs:851 | filesystem | ScreenToGif/Windows/Other/Feedback.xaml.cs::Feedback.Persist, ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.SendFeedback | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.SendFeedback |
| filesystem/updates-cache | %temp%/ScreenToGif/Updates/ (.msi, .zip, .msix installers) | ScreenToGif/ViewModel/ApplicationViewModel.cs:801, ScreenToGif/ViewModel/ApplicationViewModel.cs:1194 | filesystem | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.DownloadUpdate, ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.ClearUpdateCache | ScreenToGif/ViewModel/ApplicationViewModel.cs::ApplicationViewModel.InstallUpdate |
| filesystem/logs | Documents/ScreenToGif/Logs/ (or custom LogsFolder) daily .txt error logs | ScreenToGif.Util/LogWritter.cs:54 | filesystem | ScreenToGif.Util/LogWritter.cs::LogWriter.Log | ScreenToGif/Windows/Other/Feedback.xaml.cs::Feedback.LoadFiles |
| filesystem/plugins | %AppData%/ScreenToGif/Plugins/ (and %ProgramData%/ScreenToGif/ or PATH) holding ffmpeg.exe and gifski.dll | ScreenToGif.Util/PathHelper.cs:78, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:302, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:335 | filesystem | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs::PluginSettingsViewModel.UnpackFFmpeg, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs::PluginSettingsViewModel.UnpackGifski, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs::PluginSettingsViewModel.RemoveFFmpeg, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs::PluginSettingsViewModel.RemoveGifski, ScreenToGif/Windows/Other/Downloader.xaml.cs::Downloader.Download | ScreenToGif.Util/PathHelper.cs::PathHelper.IsFfmpegPresent, ScreenToGif.Util/PathHelper.cs::PathHelper.IsGifskiPresent, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs::PluginSettingsViewModel.VerifyFFmpeg, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs::PluginSettingsViewModel.VerifyGifski, ScreenToGif.Util/GifskiInterop.cs::GifskiInterop |
| filesystem/localization-cache | %temp%/ScreenToGif/Localization/ cached StringResources.*.xaml updates | ScreenToGif.Util/LocalizationHelper.cs:180 | filesystem | ScreenToGif.Util/LocalizationHelper.cs::LocalizationHelper.DownloadLatestAsync | ScreenToGif.Util/LocalizationHelper.cs::LocalizationHelper.CheckForUpdates |
| filesystem/translator-xaml-and-logs | Local StringResources.*.xaml files and Translator error logs | Other/Translator/TranslatorWindow.xaml.cs:619, Other/Translator/Util/LogWriter.cs:25 | filesystem | Other/Translator/TranslatorWindow.xaml.cs::TranslatorWindow.ExportTranslation, Other/Translator/Util/LogWriter.cs::LogWriter.Log | Other/Translator/TranslatorWindow.xaml.cs::TranslatorWindow.Load_Executed |
| registry/hkcu-run-and-theme | Windows Registry keys (HKCU Run startup entry, AppsUseLightTheme, HKLM .NET Framework version) | ScreenToGif/Views/Settings/ApplicationSettings.xaml.cs:43, ScreenToGif/Util/ThemeHelper.cs:52, ScreenToGif/Util/FrameworkHelper.cs:14 | filesystem | ScreenToGif/Views/Settings/ApplicationSettings.xaml.cs::ApplicationSettings.StartAutomaticallyCheckBox_Checked, ScreenToGif/Views/Settings/ApplicationSettings.xaml.cs::ApplicationSettings.StartAutomaticallyCheckBox_Unchecked | ScreenToGif/Views/Settings/ApplicationSettings.xaml.cs::ApplicationSettings.ApplicationSettings_Loaded, ScreenToGif/Util/ThemeHelper.cs::ThemeHelper.IsSystemUsingDarkTheme, ScreenToGif/Util/FrameworkHelper.cs::FrameworkHelper.QueryFrameworkVersion |
| os/windows-clipboard | Windows system clipboard (file drop list, path, or upload link) | ScreenToGif/Util/EncodingManager.cs:1225, ScreenToGif/Controls/EncoderListViewItem.cs:772 | altro | ScreenToGif/Util/EncodingManager.cs::EncodingManager.Encode, ScreenToGif/Controls/EncoderListViewItem.cs::EncoderListViewItem.SetClipboard |  |
| ipc/instance-switcher | Windows NamedPipe ScreenToGit.InstanceSwitcher<pid> | ScreenToGif.Util/InterProcessChannel/InstanceSwitcherChannel.cs:17 | coda | ScreenToGif.Util/InterProcessChannel/InstanceSwitcherChannel.cs::InstanceSwitcherChannel.SendMessage | ScreenToGif/App.xaml.cs::App.InstanceSwitch_Received |
| ipc/settings-persistence | Windows NamedPipe ScreenToGit.SettingsPersistence<pid> | ScreenToGif.Util/InterProcessChannel/SettingsPersistenceChannel.cs:25 | coda | ScreenToGif.Util/InterProcessChannel/SettingsPersistenceChannel.cs::SettingsPersistenceChannel.SendMessage | ScreenToGif.Util/InterProcessChannel/SettingsPersistenceChannel.cs::SettingsPersistenceChannel.ServerOnMessageReceived |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
| CI secret | .github/workflows/discord-releases.yml:30 | DISCORD_WEBHOOK_ID | .github/workflows/discord-releases.yml:30 |
| CI secret | .github/workflows/discord-releases.yml:31 | DISCORD_WEBHOOK_TOKEN | .github/workflows/discord-releases.yml:31 |
| Windows environment variable expanded from default %temp% TemporaryFolder | ScreenToGif.Util/Settings/UserSettings.cs:1468 | TEMP | ScreenToGif.Util/Settings/UserSettings.cs:1470 |
| Windows environment variable expanded from %appdata%\ScreenToGif\Plugins | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:302 | APPDATA | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:302, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:335 |
| Windows environment variable expanded from %ProgramData%\ScreenToGif\ffmpeg.exe | ScreenToGif.Util/PathHelper.cs:78 | ProgramData | ScreenToGif.Util/PathHelper.cs:78 |
| Machine and User PATH searched for ffmpeg.exe and gifski.dll | ScreenToGif.Util/PathHelper.cs:94 | PATH | ScreenToGif.Util/PathHelper.cs:94, ScreenToGif.Util/PathHelper.cs:95, ScreenToGif.Util/PathHelper.cs:158, ScreenToGif.Util/PathHelper.cs:159 |
| Visual Studio environment variable checked in ScreenToGif.csproj PostBuildEvent for editbin | ScreenToGif/ScreenToGif.csproj:150 | DevEnvDir | ScreenToGif/ScreenToGif.csproj:150 |
| Compile-time placeholder properties (all empty or 0 in public source) | ScreenToGif.Util/Secret.cs:3 | Secret.ServerAddress / Email / Password / Port / Host / ImgurId / ImgurSecret / YandexId | ScreenToGif/Cloud/Imgur.cs:47, ScreenToGif/Cloud/Imgur.cs:73, ScreenToGif/Cloud/YandexDisk.cs:113, ScreenToGif/Util/FeedbackHelper.cs:26, ScreenToGif/Util/FeedbackHelper.cs:87 |
| MSBuild DefineConstants symbol enabled in Debug (Store) configuration; disables self-updater and custom commands | ScreenToGif/ScreenToGif.csproj:48, ScreenToGif.ViewModel/ScreenToGif.ViewModel.csproj:29 | FULL_MULTI_MSIX_STORE | ScreenToGif/ViewModel/ApplicationViewModel.cs:887, ScreenToGif/Util/EncodingManager.cs:1254, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:196 |
| XAML ResourceDictionary persisted in %AppData%/ScreenToGif/ or beside executable with embedded defaults | ScreenToGif/Resources/Settings.xaml, ScreenToGif.Util/Settings/UserSettings.cs:66 | Settings.xaml | ScreenToGif.Util/Settings/UserSettings.cs:56 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | whole_system | targets | needs | in_daodan | before | note | port | surface | runner | scope | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | dotnet, restore, GifRecorder.sln | convention | dichiarato | GifRecorder.sln:1 | Microsoft Visual Studio Solution File | Restores NuGet dependencies for all seven .NET projects in the solution using Central Package Management. | yes | ScreenToGif, ScreenToGif.Domain, ScreenToGif.Native, ScreenToGif.Util, ScreenToGif.ViewModel, ScreenToGif.Test, Translator | `{"files": [{"name": "Directory.Packages.props", "at": "Directory.Packages.props:3"}, {"name": "Directory.Build.props", "at": "Directory.Build.props:1"}], "tools": [{"name": "dotnet", "at": "ScreenToGif/ScreenToGif.csproj:1"}]}` | not measured |  |  |  |  |  |  |  |
| builds |  |  | . | dotnet, build, GifRecorder.sln | convention | dichiarato | GifRecorder.sln:1 | Microsoft Visual Studio Solution File | Builds all seven .NET projects in GifRecorder.sln (six net9.0-windows7.0 projects and one net8.0-windows project). | yes |  | `{"env": [{"name": "DevEnvDir", "at": "ScreenToGif/ScreenToGif.csproj:150"}], "tools": [{"name": "dotnet", "at": "ScreenToGif/ScreenToGif.csproj:3"}]}` | not measured | `[{"root": ".", "argv": ["dotnet", "restore", "GifRecorder.sln"], "declared_in": "GifRecorder.sln:1"}]` | ScreenToGif.csproj defines an AfterBuild target copying binaries to ../ScreenToGif.UWP/win32/ and an optional PostBuildEvent calling editbin when Visual Studio DevEnvDir is set; building Windows Desktop targets on non-Windows requires EnableWindowsTargeting=true and cannot run WPF executables. |  |  |  |  |  |
| builds | ScreenToGif |  | ScreenToGif | dotnet, build | convention | dichiarato | ScreenToGif/ScreenToGif.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the main ScreenToGif WPF desktop executable and its referenced libraries. |  |  | `{"env": [{"name": "DevEnvDir", "at": "ScreenToGif/ScreenToGif.csproj:150"}], "tools": [{"name": "dotnet", "at": "ScreenToGif/ScreenToGif.csproj:3"}]}` | not measured |  |  |  |  |  |  |  |
| builds | ScreenToGif.Domain |  | ScreenToGif.Model | dotnet, build | convention | dichiarato | ScreenToGif.Model/ScreenToGif.Domain.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the ScreenToGif.Domain class library. |  |  | `{"tools": [{"name": "dotnet", "at": "ScreenToGif.Model/ScreenToGif.Domain.csproj:3"}]}` | not measured |  |  |  |  |  |  |  |
| builds | ScreenToGif.Native |  | ScreenToGif.Native | dotnet, build | convention | dichiarato | ScreenToGif.Native/ScreenToGif.Native.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the ScreenToGif.Native Win32 interop library. |  |  | `{"tools": [{"name": "dotnet", "at": "ScreenToGif.Native/ScreenToGif.Native.csproj:3"}]}` | not measured |  |  |  |  |  |  |  |
| builds | ScreenToGif.Util |  | ScreenToGif.Util | dotnet, build | convention | dichiarato | ScreenToGif.Util/ScreenToGif.Util.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the ScreenToGif.Util codecs, settings, and IPC library. |  |  | `{"tools": [{"name": "dotnet", "at": "ScreenToGif.Util/ScreenToGif.Util.csproj:3"}]}` | not measured |  |  |  |  |  |  |  |
| builds | ScreenToGif.ViewModel |  | ScreenToGif.ViewModel | dotnet, build | convention | dichiarato | ScreenToGif.ViewModel/ScreenToGif.ViewModel.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the ScreenToGif.ViewModel library. |  |  | `{"tools": [{"name": "dotnet", "at": "ScreenToGif.ViewModel/ScreenToGif.ViewModel.csproj:3"}]}` | not measured |  |  |  |  |  |  |  |
| builds | ScreenToGif.Test |  | ScreenToGif.Test | dotnet, build | convention | dichiarato | ScreenToGif.Test/ScreenToGif.Test.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the ScreenToGif.Test xUnit test assembly. |  |  | `{"tools": [{"name": "dotnet", "at": "ScreenToGif.Test/ScreenToGif.Test.csproj:3"}]}` | not measured |  |  |  |  |  |  |  |
| builds | Translator |  | Other/Translator | dotnet, build | convention | dichiarato | Other/Translator/Translator.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the standalone .NET 8 WPF Translator utility. |  |  | `{"tools": [{"name": "dotnet", "at": "Other/Translator/Translator.csproj:3"}]}` | not measured |  |  |  |  |  |  |  |
| starts | ScreenToGif | Desktop app | ScreenToGif | dotnet, run | convention | dichiarato | ScreenToGif/ScreenToGif.csproj:5 | <OutputType>WinExe</OutputType> | Starts the ScreenToGif Windows WPF desktop application. |  |  | `{"env": [{"name": "TEMP", "at": "ScreenToGif.Util/Settings/UserSettings.cs:1470"}, {"name": "APPDATA", "at": "ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:302"}, {"name": "ProgramData", "at": "ScreenToGif.Util/PathHelper.cs:78"}, {"name": "PATH", "at": "ScreenToGif.Util/PathHelper.cs:94"}], "tools": [{"name": "dotnet", "at": "ScreenToGif/ScreenToGif.csproj:3"}]}` | not measured |  | Native Windows-only WPF GUI (net9.0-windows7.0); listens on no network port. Accepts optional CLI flags (-open, -region, -framerate, -limit, -capture, -download, -settings, -new, -lang, -softmode, -hardmode) or media file paths. |  | windows |  |  |  |
| starts | Translator | Translator app | Other/Translator | dotnet, run | convention | dichiarato | Other/Translator/Translator.csproj:4 | <OutputType>WinExe</OutputType> | Starts the standalone ScreenToGif Translator WPF desktop utility. |  |  | `{"tools": [{"name": "dotnet", "at": "Other/Translator/Translator.csproj:3"}]}` | not measured |  | Native Windows-only WPF GUI (net8.0-windows); listens on no network port. |  | windows |  |  |  |
| tests | ScreenToGif.Test |  | ScreenToGif.Test | dotnet, test | convention | dichiarato | ScreenToGif.Test/ScreenToGif.Test.csproj:13 | <PackageReference Include="xunit" /> | Runs the xUnit test suite covering WPF theme WCAG contrast, bitmap frame difference, and Yandex.Disk upload. |  |  | `{"tools": [{"name": "dotnet", "at": "ScreenToGif.Test/ScreenToGif.Test.csproj:3"}]}` | not measured |  | Requires Windows Desktop runtime for WPF ResourceDictionary loading in ThemeContrastTests; YandexUpload tests make live HTTPS requests against cloud-api.yandex.net. |  |  | xunit | unit | ScreenToGif.Test/A11Y/ThemeContrastTests.cs:66, ScreenToGif.Test/Facts/ImageComparison.cs:8, ScreenToGif.Test/Facts/YandexUpload.cs:15 |
| tests |  |  | . | dotnet, test, GifRecorder.sln | convention | dichiarato | GifRecorder.sln:26 | ScreenToGif.Test\ScreenToGif.Test.csproj | Runs the solution test suite via GifRecorder.sln. | yes |  | `{"tools": [{"name": "dotnet", "at": "ScreenToGif.Test/ScreenToGif.Test.csproj:3"}]}` | not measured |  |  |  |  | xunit | unit | ScreenToGif.Test/A11Y/ThemeContrastTests.cs:66 |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | port | surface | before | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Desktop app | . | dotnet, run, --project, ScreenToGif/ScreenToGif.csproj | proposal | proposto | Starts the ScreenToGif desktop application from the repository root. | ScreenToGif is a single-process desktop application whose referenced libraries compile with it; no root script starts it, so dotnet run --project from the repository root launches the full product. | yes |  | windows | `[{"root": ".", "argv": ["dotnet", "restore", "GifRecorder.sln"], "declared_in": "GifRecorder.sln:1"}]` | GifRecorder.sln:16, ScreenToGif/ScreenToGif.csproj:5, ScreenToGif/App.xaml.cs:47 | Other/Translator is an independent companion app for translators and is not needed to run ScreenToGif. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DISCORD_WEBHOOK_ID | Discord webhook ID used by the GitHub Actions release announcement workflow. | yes |  | release | .github/workflows/discord-releases.yml:30 | yes |  | `[{"where": "ci", "at": ".github/workflows/discord-releases.yml:30", "how": "secret"}]` |  |
| DISCORD_WEBHOOK_TOKEN | Discord webhook token used by the GitHub Actions release announcement workflow. | yes |  | release | .github/workflows/discord-releases.yml:31 | yes |  | `[{"where": "ci", "at": ".github/workflows/discord-releases.yml:31", "how": "secret"}]` |  |
| TEMP | Windows temporary folder variable expanded from default %temp% TemporaryFolder for recording, update, localization, download, and feedback caches. | no | ScreenToGif.Util | starts | ScreenToGif.Util/Settings/UserSettings.cs:1470 | no | ScreenToGif.Util/Settings/UserSettings.cs:1468 |  |  |
| APPDATA | Windows roaming AppData variable expanded from %appdata%\ScreenToGif\Plugins when unpacking FFmpeg and Gifski. | no | ScreenToGif.ViewModel | starts | ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:302, ScreenToGif.ViewModel/Settings/PluginSettingsViewModel.cs:335 | no |  |  | extracting downloaded FFmpeg and Gifski plugins into user AppData |
| ProgramData | Windows ProgramData variable expanded from %ProgramData%\ScreenToGif\ffmpeg.exe when probing for FFmpeg. | no | ScreenToGif.Util | starts | ScreenToGif.Util/PathHelper.cs:78 | no |  |  | auto-detecting shared FFmpeg installation |
| PATH | Windows Machine and User PATH searched when locating ffmpeg.exe and gifski.dll. | no | ScreenToGif.Util | starts | ScreenToGif.Util/PathHelper.cs:94, ScreenToGif.Util/PathHelper.cs:95, ScreenToGif.Util/PathHelper.cs:158, ScreenToGif.Util/PathHelper.cs:159 | no |  |  | auto-detecting ffmpeg.exe and gifski.dll on machine/user PATH |
| DevEnvDir | Visual Studio IDE directory checked by PostBuildEvent to invoke vsvars32.bat and editbin. | no | ScreenToGif | builds | ScreenToGif/ScreenToGif.csproj:150 | no |  |  | running editbin /largeaddressaware in PostBuildEvent |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Options | external provider | Imgur.GetAuthorizationAdress() | Optional Imgur OAuth 2.0 PIN sign-in configured in Options -> Cloud -> Upload Service for authenticated uploads and album selection; anonymous Imgur uploads still need compile-time Secret.ImgurId. | Imgur | ScreenToGif/UserControls/ImgurPanel.xaml.cs:41 | ScreenToGif/Cloud/Imgur.cs:144 | `{"from": "external", "env": [], "at": "ScreenToGif/UserControls/ImgurPanel.xaml.cs:66"}` | Imgur OAuth authorization, Cloud upload to Imgur |
|  | Options | external provider | YandexDisk.GetAuthorizationAdress() | Optional Yandex.Disk OAuth token sign-in configured in Options -> Cloud -> Upload Service for cloud uploads (and required by the YandexUpload live integration test). | Yandex.Disk | ScreenToGif/UserControls/YandexPanel.xaml.cs:36 | ScreenToGif/Cloud/YandexDisk.cs:65 | `{"from": "external", "env": [], "at": "ScreenToGif/UserControls/YandexPanel.xaml.cs:65"}` | Yandex.Disk OAuth authorization, Cloud upload to Yandex.Disk, tests of ScreenToGif.Test |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Compile-time credentials in ScreenToGif.Util/Secret.cs | ServerAddress, Email, Password, Port, Host, ImgurId, ImgurSecret, and YandexId are empty/zero placeholders in the open-source repository; real values are supplied outside this repository for official builds. |
| UWP/MSIX packaging project referenced by AfterBuild target | ScreenToGif/ScreenToGif.csproj copies build outputs to ../ScreenToGif.UWP/win32/, which lives outside this repository checkout. |
| Donation links in DonateSettings | ScreenToGif/Views/Settings/DonateSettings.xaml.cs only opens external PayPal, Patreon, Ko-fi, Stripe, Steam, and GOG URLs via the OS shell; there is no payment API, webhook, or subscription logic. |
| Non-compiled tracked files and documentation | ScreenToGif/Util/Commands.cs and ScreenToGif/Themes/Old.xaml are explicitly excluded from compilation in ScreenToGif/ScreenToGif.csproj; root Markdown and license files are project documentation. |
| CI build and test automation | No CI build or test workflow is committed in .github/workflows; only discord-releases.yml exists, while building and publishing rely on local dotnet/MSBuild tooling and PublishProfiles. |

### Of the graph

| what | class |
| --- | --- |
| ScreenToGif is a native Windows WPF desktop GUI and exposes no HTTP server routes; graph.routes is empty and entry_points uses WPF-specific kinds (window, page, action, command, ipc, hook, job, workflow, test). | no_http_server |
| ScreenToGif/Windows contains 37 Window XAML files in total; the 16 primary functional windows are listed in entry_points.window, while the remaining 21 secondary modal dialogs, region overlays, and test/splash helpers (AutomatedTask, CacheDialog, ColorSelector, CommandPreviewer, Dialog, ErrorDialog, ExceptionDialog, ExceptionViewer, FeedbackPreview, GoTo, GraphicsConfigurationDialog, Insert, KeyStrokes, PickAlbumDialog, Preset, RegionMagnifier, RegionSelection, RegionSelector, Splash, TestField, TextDialog) plus 3 secondary Translator dialogs (Dialog, ExceptionDialog, ExceptionViewer) and 12 Editor/Upload UserControls are not individually enumerated as actions. | unenumerated_ui_dialogs |
| WPF XAML bindings dispatch many UI buttons via StaticResource AppViewModel ICommand properties, RoutedUICommand CommandBindings, and InputBindings rather than direct C# method calls. | framework_callback |
| ScreenToGif.Util/Secret.cs defines empty strings and zero port in this open-source checkout; Feedback relay API host, SMTP credentials, Imgur client_id/client_secret, and Yandex client_id are injected outside this repository for official builds. | outside_repository |
| ScreenToGif/ScreenToGif.csproj:136-137 excludes tracked files ScreenToGif/Util/Commands.cs (Compile Remove) and ScreenToGif/Themes/Old.xaml (Page Remove) from compilation, and line 141 copies build output to ../ScreenToGif.UWP/win32/ outside this repository. | build_exclusions_and_external_target |
| ScreenToGif/Views/Settings/DonateSettings.xaml.cs opens PayPal, Patreon, Ko-fi, Stripe, Steam, and GOG URLs via ProcessHelper.StartWithShell only; they are external browser links, not programmatic API calls. | note |
| ScreenToGif.Test/Facts/YandexUpload.cs:21 embeds a literal OAuthToken for live Yandex.Disk integration testing (value not read), and ScreenToGif.Test/Facts/ImageComparison.cs:13 references ./Data/b1.bmp while tracked bitmaps reside under ScreenToGif.Test/Data/ImageComparison/ without CopyToOutputDirectory. | test_quirk |
| Inter-process named pipes carry the literal prefix ScreenToGit.* (ScreenToGif.Util/InterProcessChannel/InstanceSwitcherChannel.cs:17 and SettingsPersistenceChannel.cs:25) suffixed with the target process ID at runtime. | dynamic_ipc_name |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| ScreenToGif.Domain | no start command for ScreenToGif.Domain | class library without WinExe/Exe OutputType or entry point | not_started |
| ScreenToGif.Native | no start command for ScreenToGif.Native | Win32 P/Invoke class library | not_started |
| ScreenToGif.Util | no start command for ScreenToGif.Util | utilities and codecs class library | not_started |
| ScreenToGif.ViewModel | no start command for ScreenToGif.ViewModel | MVVM view-model class library | not_started |
| ScreenToGif.Test | no start command for ScreenToGif.Test | xUnit test library executed via dotnet test | not_started |
| ScreenToGif | no tests inside ScreenToGif module | tests live in the separate ScreenToGif.Test project | no_tests |
| ScreenToGif.Domain | no tests for ScreenToGif.Domain | no test files exist in ScreenToGif.Model | no_tests |
| ScreenToGif.Native | no tests for ScreenToGif.Native | no test files exist in ScreenToGif.Native | no_tests |
| ScreenToGif.Util | no tests for ScreenToGif.Util | no test files exist in ScreenToGif.Util | no_tests |
| ScreenToGif.ViewModel | no tests for ScreenToGif.ViewModel | no test files exist in ScreenToGif.ViewModel | no_tests |
| Translator | no tests for Translator | no test project or test files cover Other/Translator | no_tests |
| ScreenToGif | no automated Windows GUI / UI automation tests for Desktop app | ScreenToGif.Test only loads theme XAML color dictionaries in ThemeContrastTests and runs no WinAppDriver/UIAutomation window tests | no_ui_tests |
| Translator | no automated UI tests for Translator app | Other/Translator has no tests | no_ui_tests |
| ScreenToGif | no declared debug launch configuration for ScreenToGif | no .vscode/launch.json or Properties/launchSettings.json exists; debugging attaches via Visual Studio or vsdbg using embedded PDBs | no_debug |
| Translator | no declared debug launch configuration for Translator | no .vscode/launch.json or Properties/launchSettings.json exists | no_debug |
| ScreenToGif.Test | hardcoded Yandex.Disk test OAuthToken literal at ScreenToGif.Test/Facts/YandexUpload.cs:21 (and invalid token literal at line 44) | credential literal committed directly in test source instead of read from an environment variable; value was masked and not read | secret_in_source |
| ScreenToGif | Imgur OAuth app keys, Yandex.Disk OAuth client/account, Feedback relay API / SMTP credentials, and Discord release webhook | cloud upload flows, feedback delivery, YandexUpload live tests, and Discord release posting require real third-party accounts/credentials | external_account_required |
| ScreenToGif.Util | real compile-time credentials for ScreenToGif.Util/Secret.cs | ServerAddress, Email, Password, Port, Host, ImgurId, ImgurSecret, and YandexId are empty/zero in this checkout and populated outside the repository for official builds | outside_repository |
| ScreenToGif | UWP/MSIX packaging project at ../ScreenToGif.UWP/win32/ and MSI/Chocolatey release scripts | referenced by ScreenToGif/ScreenToGif.csproj:141 AfterBuild target and README.md but absent from this repository | outside_repository |
| ScreenToGif | nine Visual Studio release PublishProfiles under ScreenToGif/Properties/PublishProfiles/*.pubxml (x64, x86, ARM64 in light, self-contained, and single-file variants) and .github/workflows/discord-releases.yml | release packaging profiles and release announcement automation are outside the five command kinds | other_kind |
| ScreenToGif.Test | whether ImageComparison.CanCalculateDifference resolves ./Data/b1.bmp and ./Data/b2.bmp at test runtime | the tracked bitmaps live at ScreenToGif.Test/Data/ImageComparison/b1.bmp and b2.bmp and ScreenToGif.Test.csproj only copies Data/Upload/Test.txt to the output directory | not_established |
