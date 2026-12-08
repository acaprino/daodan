# Fluent M3U8 (`fluent-m3u8`)

Written by `python tests/references/case_pages.py` from the references in `examples/fluent-m3u8/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/zhiyiYo/Fluent-M3U8 |
| commit | b78f52cc7b63fea803b112a113511697b13a3336 |
| licence | GPL-3.0 |
| why | Cross-platform Python native desktop GUI built with PySide6 and QFluentWidgets that orchestrates N_m3u8DL-RE and FFmpeg child processes, persists task history in SQLite and settings in JSON, and packages standalone releases for Windows, macOS, and Linux via Nuitka, PyInstaller, and Inno Setup. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 37 |
| flows | 13 |
| flow steps | 99 |
| modules | 1 |
| entry points | 64 |
| routes joined to callers | 0 |
| external calls | 24 |
| stores | 9 |
| declared commands | 10 |
| proposed commands | 2 |
| environment variables | 2 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fluent M3U8 | altro |  |  |  | Cross-platform PySide6 and QFluentWidgets desktop GUI for downloading M3U8 and MPD video streams and live broadcasts using N_m3u8DL-RE and FFmpeg. | . | `[{"at": "Fluent-M3U8.py:25", "has": "SingletonApplication(sys.argv, \"Fluent-M3U8\")"}, {"at": "app/view/main_window.py:77", "has": "setWindowTitle('Fluent M3U8')"}]` |  |  |  |  |  |
| Desktop app | applicazione |  | Fluent M3U8 | Windows PC, macOS computer, Linux PC | Native PySide6 desktop application containing the main navigation window, download configuration, task management, settings, media parsing, subprocess orchestration, and local file storage. | Fluent-M3U8.py, app/view, app/components, app/service, app/common/application.py, app/common/config.py, app/common/setting.py, app/common/signal_bus.py, app/common/media_parser.py, app/common/logger.py, app/common/exception_handler.py, app/common/utils.py, app/common/icon.py, app/common/style_sheet.py, app/common/concurrent, app/common/speed_badge, app/common/resource.py, app/resource | `[{"at": "Fluent-M3U8.py:42", "has": "w = MainWindow()"}, {"at": "Fluent-M3U8.py:46", "has": "app.exec()"}]` |  |  |  |  |  |
| Task database | database |  | Fluent M3U8 | SQLite | Local SQLite database (AppData/database.db) accessed through an asynchronous Qt DatabaseThread and TaskDao to store finished and failed download tasks. | app/common/database | `[{"at": "app/common/database/db_initializer.py:20", "has": "QSqlDatabase.addDatabase('QSQLITE'"}, {"at": "app/common/database/__init__.py:72", "has": "class DatabaseThread(QThread)"}]` |  |  |  |  |  |
| Desktop packaging | altro |  | Fluent M3U8 |  | Build and packaging definitions: Nuitka/PyInstaller build launcher, Windows Inno Setup installer script, and Qt Linguist project file. | deploy.py, Fluent-M3U8.iss, Fluent-M3U8.pro | `[{"at": "deploy.py:7", "has": "'nuitka'"}, {"at": "Fluent-M3U8.iss:16", "has": "AppName={#MyAppName}"}, {"at": "Fluent-M3U8.pro:11", "has": "TRANSLATIONS +="}]` |  |  |  |  |  |
| Repository automation | altro |  | Fluent M3U8 | Github Actions | GitHub Actions workflows for building and publishing Windows, macOS, and Linux binaries, plus issue templates and funding links. | .github | `[{"at": ".github/workflows/release.yml:1", "has": "name: Release"}, {"at": ".github/workflows/build-Windows.yml:1", "has": "name: Build Windows"}]` |  |  |  |  |  |
| Test suite | altro |  | Fluent M3U8 |  | Four unittest test files exercising M3U8DL command-line parsing, remote M3U8/MPD stream parsing, FFmpeg cover extraction, and GitHub version checks. | tests | `[{"at": "tests/test_command_line_parser.py:7", "has": "class TestCommandLineParser"}, {"at": "tests/test_media_parser.py:6", "has": "class TestM3U8DLService"}]` |  |  |  |  |  |
| Main window | schermata |  | Desktop app | Windows PC, macOS computer, Linux PC | Main Fluent navigation window hosting Home, Task, and Settings tabs, sponsor link, splash screen, single-instance local IPC, system tray icon, macOS menu bar, exception reporting dialog, and update prompts. | Fluent-M3U8.py, app/view/main_window.py, app/common/application.py, app/components/system_tray_icon.py, app/components/menu_bar.py, app/common/signal_bus.py | `[{"at": "app/view/main_window.py:29", "has": "class MainWindow(MSFluentWindow)"}, {"at": "app/components/system_tray_icon.py:13", "has": "class SystemTrayIcon(QSystemTrayIcon)"}, {"at": "app/components/menu_bar.py:7", "has": "class MenuBar(QMenuBar)"}]` |  |  |  |  |  |
| Home | schermata |  | Desktop app | Windows PC, macOS computer, Linux PC | Primary download setup screen with URL or batch-file input (including drag-and-drop), stream quality selector, basic/live/decryption/mux/proxy/advanced setting cards, and the N_m3u8DL-RE info card. | app/view/home_interface.py, app/components/config_card.py, app/components/info_card.py, app/components/statistic_widget.py | `[{"at": "app/view/home_interface.py:18", "has": "class HomeInterface(ScrollArea)"}, {"at": "app/view/main_window.py:65", "has": "self.tr('Home')"}]` |  |  |  |  |  |
| Task | schermata |  | Desktop app | Windows PC, macOS computer, Linux PC | Task management screen with Downloading, Finished, and Failed tabs, VOD and live progress cards, multi-select action bar, video cover thumbnails, and macOS Dock speed badge. | app/view/task_interface.py, app/components/task_card.py, app/components/interface.py, app/components/empty_status_widget.py, app/common/speed_badge | `[{"at": "app/view/task_interface.py:24", "has": "class TaskInterface(Interface)"}, {"at": "app/view/main_window.py:66", "has": "self.tr('Task')"}]` |  |  |  |  |  |
| Settings | schermata |  | Desktop app | Windows PC, macOS computer, Linux PC | Settings screen controlling theme, accent color, interface zoom, language, N_m3u8DL-RE and FFmpeg paths, auto-reset link, startup update check, help page, feedback, and manual update check. | app/view/setting_interface.py, app/common/icon.py | `[{"at": "app/view/setting_interface.py:30", "has": "class SettingInterface(ScrollArea)"}, {"at": "app/view/main_window.py:71", "has": "self.tr('Settings')"}]` |  |  |  |  |  |
| Media stream parser | funzionalità |  | Desktop app |  | Asynchronous M3U8 and MPEG-DASH parser executed on a Qt thread pool to inspect available video streams and detect live broadcasts. | app/common/media_parser.py, app/common/concurrent | `[{"at": "app/common/media_parser.py:23", "has": "class MediaParser:"}, {"at": "app/common/concurrent/task_manager.py:86", "has": "class TaskExecutor(BaseTaskExecutor)"}]` |  |  |  |  |  |
| Download orchestrator | funzionalità |  | Desktop app |  | Orchestrates N_m3u8DL-RE child processes via QProcess, parses stdout progress and aggregate download speed, triggers FFmpeg cover capture, handles restarts/cancellations/deletions, and reveals files in the OS explorer. | app/service/m3u8dl_service.py, app/service/download_task_service.py, app/service/speed_service.py, app/service/ffmpeg_service.py, app/common/utils.py | `[{"at": "app/service/m3u8dl_service.py:178", "has": "class M3U8DLService(QObject)"}, {"at": "app/service/download_task_service.py:14", "has": "class DownloadTaskService(QObject)"}, {"at": "app/service/ffmpeg_service.py:41", "has": "class FFmpegService(QObject)"}]` |  |  |  |  |  |
| Update checker | funzionalità |  | Desktop app |  | Checks the GitHub Releases API through the detected OS/environment proxy and compares the latest tag against the running version. | app/service/version_service.py | `[{"at": "app/service/version_service.py:12", "has": "class VersionService:"}, {"at": "app/service/version_service.py:46", "has": "def hasNewVersion(self)"}]` |  |  |  |  |  |
| Application config file | filesystem |  | Desktop app |  | JSON settings file (AppData/config.json or OS AppData/Fluent-M3U8/config.json) loaded and saved by QConfig for UI options, binary paths, and N_m3u8DL-RE defaults. | app/common/config.py, store:config/config.json | `[{"at": "app/common/setting.py:29", "has": "CONFIG_FILE = CONFIG_FOLDER / \"config.json\""}, {"at": "app/common/config.py:89", "has": "qconfig.load(str(CONFIG_FILE.absolute()), cfg)"}]` |  |  |  |  |  |
| Downloaded videos | filesystem |  | Desktop app |  | User-selected download folder holding temporary segment folders and merged MP4 or TS video files. | app/common/database/entity/task.py::Task.videoPath, store:filesystem/save_folder | `[{"at": "app/common/config.py:42", "has": "saveFolder = ConfigItem"}, {"at": "app/common/database/entity/task.py:48", "has": "def videoPath(self)"}]` |  |  |  |  |  |
| Cover images | filesystem |  | Desktop app |  | AppData/Cover folder holding JPEG first-frame thumbnails captured by FFmpeg for completed downloads. | app/common/database/entity/task.py::Task.coverPath, store:filesystem/cover_folder | `[{"at": "app/common/setting.py:32", "has": "COVER_FOLDER = CONFIG_FOLDER / \"Cover\""}, {"at": "app/common/database/entity/task.py:70", "has": "def coverPath(self)"}]` |  |  |  |  |  |
| Application and task logs | filesystem |  | Desktop app |  | AppData/Log folder holding application, database, cache, download, version, and per-task N_m3u8DL-RE output log files. | app/common/logger.py, app/common/exception_handler.py, store:filesystem/log_folder | `[{"at": "app/common/logger.py:9", "has": "LOG_FOLDER = CONFIG_FOLDER / \"Log\""}, {"at": "app/service/m3u8dl_service.py:218", "has": "Logger(\"Tasks/\" + currentTime"}]` |  |  |  |  |  |
| Batch task file | filesystem |  | Desktop app |  | User-supplied text file with FileName,URL lines read to queue multiple video downloads at once. | app/service/m3u8dl_service.py::BatchM3U8FileParser, store:filesystem/batch_txt | `[{"at": "app/service/m3u8dl_service.py:113", "has": "class BatchM3U8FileParser:"}, {"at": "app/service/m3u8dl_service.py:130", "has": "with open(file, encoding='utf-8')"}]` |  |  |  |  |  |
| Download task | entità |  | Task database | Task database | Persisted task entity (URL, live flag, filename, save folder, size, merge flags, command line, status, log path, timestamp) stored in table tbl_task. | app/common/database/entity/task.py, store:sqlite/tbl_task | `[{"at": "app/common/database/entity/task.py:22", "has": "class Task(Entity):"}, {"at": "app/common/database/dao/task_dao.py:16", "has": "CREATE TABLE IF NOT EXISTS {self.table}"}]` |  |  |  |  |  |
| Platform build workflows | altro |  | Repository automation | Github Actions | Manual dispatch GitHub Actions workflows that build Windows, Linux, and macOS packages, bundle external CLI tools, and upload workflow artifacts. | .github/workflows/build-Windows.yml, .github/workflows/build-Linux.yml, .github/workflows/build-macOS-Apple.yml, .github/workflows/build-macOS-Intel.yml | `[{"at": ".github/workflows/build-Windows.yml:4", "has": "workflow_dispatch:"}, {"at": ".github/workflows/build-Linux.yml:4", "has": "workflow_dispatch:"}]` |  |  |  |  |  |
| Release workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow triggered on published releases that builds all platform bundles and uploads ZIP, Windows Setup EXE, and macOS DMG assets to the release. | .github/workflows/release.yml | `[{"at": ".github/workflows/release.yml:4", "has": "release:"}, {"at": ".github/workflows/release.yml:75", "has": "softprops/action-gh-release@v2"}]` |  |  |  |  |  |
| User | attore | external |  |  | Desktop user who enters stream links or batch lists, starts and manages video downloads, and configures application preferences. |  | `[{"at": "app/components/config_card.py:56", "has": "self.downloadButton = PrimaryPushButton"}]` | app/view/home_interface.py:152, app/view/task_interface.py:98, app/view/setting_interface.py:239 |  |  |  |  |
| Maintainer | attore | external |  |  | Project maintainer who triggers manual platform builds, runs local packaging, and publishes GitHub releases. |  | `[{"at": ".github/workflows/release.yml:5", "has": "types: [published]"}]` | .github/workflows/release.yml:5, .github/workflows/build-Windows.yml:4, deploy.py:52 |  |  |  |  |
| Windows PC | dispositivo | external |  |  | Windows desktop device running Fluent M3U8, with Explorer file selection, registry proxy lookup, and Inno Setup packaging. |  | `[{"at": "deploy.py:5", "has": "sys.platform == \"win32\""}]` | app/common/config.py:35, app/common/utils.py:70, deploy.py:5, Fluent-M3U8.iss:29 |  |  |  |  |
| macOS computer | dispositivo | external |  |  | macOS desktop device running Fluent M3U8, with native menu bar, AppKit Dock speed badge, Finder selection via osascript, scutil proxy lookup, and DMG bundles. |  | `[{"at": "Fluent-M3U8.py:28", "has": "sys.platform == \"darwin\""}]` | Fluent-M3U8.py:28, app/common/speed_badge/mac.py:4, app/view/main_window.py:104, deploy.py:26 |  |  |  |  |
| Linux PC | dispositivo | external |  |  | Linux desktop device running Fluent M3U8, with http_proxy environment lookup, QDesktopServices file opening, and PyInstaller builds. |  | `[{"at": ".github/workflows/build-Linux.yml:11", "has": "runs-on: ubuntu-20.04"}]` | app/common/speed_badge/__init__.py:8, deploy.py:44, .github/workflows/build-Linux.yml:11 |  |  |  |  |
| SQLite | database | external |  |  | Embedded SQLite engine used via PySide6 QtSql to persist download task records. |  | `[{"at": "app/common/database/db_initializer.py:20", "has": "QSqlDatabase.addDatabase('QSQLITE'"}]` | app/common/database/db_initializer.py:20, app/common/setting.py:30 | sqlite | provider | embedded relational database engine | Qt QSQLITE driver persisting tasks to local database.db |
| N_m3u8DL-RE | altro | external |  |  | External cross-platform M3U8/MPD/ISM command-line downloader placed in tools/ and spawned for every download task. |  | `[{"at": "app/common/config.py:43", "has": "tools/N_m3u8DL-RE"}, {"at": "app/service/m3u8dl_service.py:233", "has": "process.start(self.downloaderPath, options)"}]` | app/common/config.py:43, app/service/m3u8dl_service.py:226, app/service/m3u8dl_service.py:233 |  | provider | stream download and live recording CLI tool | local child process started via QProcess with CLI flags and stdout progress parsing |
| FFmpeg | altro | external |  |  | External FFmpeg binary used to capture a first-frame JPEG cover after downloads complete and optionally passed as decryption/mux engine. |  | `[{"at": "app/service/ffmpeg_service.py:50", "has": "ffmpeg.input(str(videoPath), ss=0)"}]` | app/common/config.py:44, app/service/ffmpeg_service.py:50, app/components/config_card.py:610 | ffmpeg | provider | video thumbnail extractor and optional decryption/muxing tool | local child process invoked through ffmpeg-python subprocess and configured for N_m3u8DL-RE |
| Media stream servers | servizio o API | external |  |  | Arbitrary user-provided remote HTTP servers hosting M3U8, M3U, or MPD manifests and video/audio/subtitle segments. |  | `[{"at": "app/common/media_parser.py:83", "has": "m3u8.load(self.url, timeout=3)"}, {"at": "app/common/media_parser.py:122", "has": "MPEGDASHParser.parse(self.url)"}]` | app/common/media_parser.py:83, app/common/media_parser.py:122, app/service/m3u8dl_service.py:233 |  | piattaforma di integrazione | remote hosts serving HLS/DASH playlists and media segments | HTTP GET manifest parsing in Python and segment downloading by N_m3u8DL-RE |
| GitHub | servizio o API | external |  |  | Hosts the Fluent-M3U8 repository, Releases API for update checks, issue tracker, N_m3u8DL-RE repository page, Fluent-M3U8-Tools archives, and Inno Setup translation files. |  | `[{"at": "app/service/version_service.py:23", "has": "https://api.github.com/repos/zhiyiYo/Fluent-M3U8/releases/latest"}, {"at": ".github/workflows/release.yml:34", "has": "github.com/zhiyiYo/Fluent-M3U8-Tools/releases"}]` | app/service/version_service.py:23, app/common/setting.py:16, app/common/setting.py:17, app/components/info_card.py:26, .github/workflows/release.yml:34, .github/workflows/release.yml:67, .github/workflows/release.yml:75 | github | provider | release update API, tool archive host, issue tracker, and release distribution | HTTPS REST request for latest release, browser links, and CI downloads/uploads |
| Github Actions | servizio o API | external |  |  | Runs Windows, macOS, and Linux packaging jobs and uploads artifacts and GitHub release assets. |  | `[{"at": ".github/workflows/release.yml:12", "has": "runs-on: windows-2019"}]` | .github/workflows/release.yml:1, .github/workflows/build-Windows.yml:1, .github/workflows/build-Linux.yml:1, .github/workflows/build-macOS-Apple.yml:1, .github/workflows/build-macOS-Intel.yml:1 | github.actions | provider | CI/CD runner for desktop builds and releases | workflow files triggered manually or on published releases |
| PyPI | servizio o API | external |  |  | Default Python package repository from which pip installs PySide6, QFluentWidgets, parsers, Nuitka, and PyInstaller. |  | `[{"at": ".github/workflows/release.yml:24", "has": "pip install -r requirements.txt"}]` | .github/workflows/release.yml:24, .github/workflows/build-Linux.yml:23 |  | provider | Python package index for dependencies and packagers | pip install during CI builds and local setup |
| Fluent M3U8 website | servizio o API | external |  |  | Documentation website at https://fluent-m3u8.org opened in the user's browser. |  | `[{"at": "app/common/setting.py:14", "has": "HELP_URL = \"https://fluent-m3u8.org\""}]` | app/common/setting.py:14, app/view/setting_interface.py:124, app/view/main_window.py:111 |  | provider | official product documentation site | browser links opened from Settings and macOS Help menu |
| Afdian | servizio o API | external |  |  | Creator sponsorship page at https://afdian.com/a/zhiyiYo opened when the UI language is zh_CN. |  | `[{"at": "app/view/main_window.py:221", "has": "openUrl(AFDIAN_URL)"}]` | app/common/setting.py:19, app/view/main_window.py:221 |  | provider | sponsorship page for Simplified Chinese users | browser link opened from Sponsor navigation or macOS Help menu |
| Ko-fi | servizio o API | external |  |  | Creator sponsorship page at https://ko-fi.com/zhiyiyo opened when the UI language is not zh_CN. |  | `[{"at": "app/view/main_window.py:223", "has": "openUrl(KOFI_URL)"}]` | app/common/setting.py:21, app/view/main_window.py:223 |  | provider | sponsorship page for non-zh_CN users | browser link opened from Sponsor navigation or macOS Help menu |
| Bilibili | servizio o API | external |  |  | Video tutorial hosted on Bilibili opened from the macOS menu bar Help menu. |  | `[{"at": "app/view/main_window.py:113", "has": "openUrl(VIDEO_URL)"}]` | app/common/setting.py:20, app/view/main_window.py:113 |  | provider | video tutorial hosting | browser link opened from macOS Help menu |

## 4. Flows

### Stream preview inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Home, Media stream parser, Media stream servers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home | Download URL text change with supported .m3u8, .m3u, or .mpd suffix |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Home | Stream Info combo box displays parsed resolutions, codecs, and frame rates or resets to Default |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Home | M3U8 or MPD URL typed into Download URL input | attiva | app/components/config_card.py:192 | urlLineEdit.textChanged.connect(self._onUrlChanged) |
| 2 | Home | Media stream parser | stream URL for asynchronous playlist inspection | chiama | app/components/config_card.py:155 | TaskExecutor.runTask(self.mediaParser.getStreamInfos) |
| 3 | Media stream parser | Media stream servers | HTTP request for M3U8 or MPD manifest | chiama | app/common/media_parser.py:83 | m3u8.load(self.url, timeout=3) |
| 4 | Media stream parser | Home | list of StreamInfo resolutions, codecs, and frame rates | trasferisce | app/components/config_card.py:157 | def _onStreamInfosFetched |
| 5 | Home | User | populated stream quality dropdown options | trasferisce | app/components/config_card.py:176 | streamInfoComboBox.addItem |

### Single video download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Home, Download orchestrator, Media stream parser, Media stream servers, Application config file, Application and task logs, N_m3u8DL-RE, Downloaded videos, FFmpeg, Cover images, Task, Main window, Download task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home | Download button on BasicConfigCard |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Downloaded videos | merged MP4 or TS video written to Save Folder |
| state change | Cover images | JPEG video thumbnail written to AppData/Cover |
| state change | Download task | task row inserted into tbl_task with SUCCESS or FAILED status |
| state change | Application and task logs | download command and N_m3u8DL-RE output written to download.log and Tasks/<timestamp>.log |
| shown value | Task | task moves from Downloading tab to Finished or Failed tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Home | click on Download button | attiva | app/view/home_interface.py:152 | downloadButton.clicked.connect(self._onDownloadButtonClicked) |
| 2 | Home | Download orchestrator | assembled CLI options from basic, live, decryption, mux, proxy, and advanced cards | chiama | app/view/home_interface.py:102 | m3u8Service.download(options, self.basicSettingCard.mediaParser) |
| 3 | Download orchestrator | Media stream parser | live stream detection query | chiama | app/service/m3u8dl_service.py:207 | TaskExecutor.runTask(parser.isLive) |
| 4 | Media stream parser | Media stream servers | manifest fetch when not already cached | chiama | app/common/media_parser.py:106 | self._parse() |
| 5 | Application config file | Download orchestrator | N_m3u8DL-RE path, FFmpeg path, and keepImageSegments setting | legge | app/service/m3u8dl_service.py:342 | cfg.get(cfg.m3u8dlPath) |
| 6 | Download orchestrator | Application and task logs | download command and merged process output log | scrive | app/service/m3u8dl_service.py:223 | taskLogger.info(message) |
| 7 | Download orchestrator | N_m3u8DL-RE | download CLI arguments and optional RE_KEEP_IMAGE_SEGMENTS env var | chiama | app/service/m3u8dl_service.py:233 | process.start(self.downloaderPath, options) |
| 8 | N_m3u8DL-RE | Media stream servers | HTTP requests for playlist and media segments | chiama | app/service/m3u8dl_service.py:233 | process.start(self.downloaderPath, options) |
| 9 | N_m3u8DL-RE | Downloaded videos | temporary segment chunks and merged MP4 or TS video file | scrive | app/components/config_card.py:203 | M3U8DLCommand.SAVE_DIR.command |
| 10 | N_m3u8DL-RE | Download orchestrator | stdout progress lines for VOD chunks or live recording status | trasferisce | app/service/m3u8dl_service.py:251 | process.readAllStandardOutput() |
| 11 | Download orchestrator | Task | downloadCreated, downloadProgressChanged, downloadFinished, and coverSaved signals | trasferisce | app/view/task_interface.py:107 | m3u8Service.downloadCreated.connect |
| 12 | Downloaded videos | FFmpeg | completed video file read for first-frame extraction | legge | app/service/ffmpeg_service.py:50 | ffmpeg.input(str(videoPath), ss=0) |
| 13 | Download orchestrator | FFmpeg | cover frame capture command on normal exit | chiama | app/service/m3u8dl_service.py:305 | TaskExecutor.runTask(ffmpegService.saveVideoCover |
| 14 | FFmpeg | Cover images | JPEG thumbnail saved under AppData/Cover | scrive | app/service/ffmpeg_service.py:50 | output(str(savePath), vframes=1 |
| 15 | Cover images | Task | extracted cover thumbnail displayed on finished task card | legge | app/components/task_card.py:272 | imageLabel.setImage(str(self.task.coverPath)) |
| 16 | Download orchestrator | Download task | finished or failed task record inserted into tbl_task | scrive | app/service/m3u8dl_service.py:317 | sqlRequest("taskService", "add", task=task) |
| 17 | Download orchestrator | Main window | completion or failure status for system tray notification | trasferisce | app/view/main_window.py:60 | m3u8Service.downloadFinished.connect(self.onDownloadFinished) |
| 18 | Task | User | live progress bar, speed, macOS Dock badge, and completed/failed card | trasferisce | app/view/task_interface.py:79 | card.setInfo(info) |
| 19 | Main window | User | OS system tray notification when task finishes or fails | trasferisce | app/view/main_window.py:182 | systemTrayIcon.showMessage |

### Batch download from text file

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Main window, Home, Batch task file, Download orchestrator, N_m3u8DL-RE, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home | Drop .txt file (or type path) and click Download |
| controllo dell'interfaccia | Main window | macOS File -> Open File menu action |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | N_m3u8DL-RE | one N_m3u8DL-RE process spawned for each line in the text file |
| shown value | Task | downloading task cards added for each queued item |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window | File -> Open File action on macOS selecting a .txt batch file | attiva | app/view/main_window.py:108 | openFileAct.triggered.connect(self.openFile) |
| 2 | Main window | Home | selected batch file path set in Download URL input | chiama | app/view/main_window.py:231 | homeInterface.setDownloadLink(path) |
| 3 | User | Home | drag-and-drop of .txt file and click on Download button | attiva | app/view/home_interface.py:145 | path.lower().endswith(".txt") |
| 4 | Batch task file | Home | parsed (fileName, url) pairs from comma-separated lines | legge | app/components/config_card.py:232 | BatchM3U8FileParser().parse(url) |
| 5 | Home | Download orchestrator | one download invocation per parsed entry | chiama | app/view/home_interface.py:102 | m3u8Service.download(options |
| 6 | Download orchestrator | N_m3u8DL-RE | one child process per batch item | chiama | app/service/m3u8dl_service.py:233 | process.start(self.downloaderPath, options) |
| 7 | Download orchestrator | Task | downloadCreated signal for each batch task | trasferisce | app/service/m3u8dl_service.py:238 | self.downloadCreated.emit(task) |
| 8 | Task | User | batch downloading cards displayed in Downloading tab | trasferisce | app/view/task_interface.py:62 | downloadingTaskView.addTask(task) |

### Live stream recording stop

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Task, Download orchestrator, N_m3u8DL-RE, Downloaded videos, FFmpeg, Cover images, Download task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Task | Stop recording button on LiveDownloadingTaskCard |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | N_m3u8DL-RE | live recording child process terminated |
| state change | Download task | recorded task saved to tbl_task |
| state change | Downloaded videos | temporary recording folder deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Task | click on Stop recording button and confirmation | attiva | app/components/task_card.py:504 | stopButton.clicked.connect(self._onStopButtonClicked) |
| 2 | Task | Download orchestrator | request to finish live recording task | chiama | app/components/task_card.py:515 | downloadTaskService.finishLiveRecordingTask(self.task) |
| 3 | Download orchestrator | N_m3u8DL-RE | termination signal to stop live recording process | chiama | app/service/m3u8dl_service.py:361 | process.terminate() |
| 4 | Download orchestrator | Downloaded videos | removal of temporary segment folder | scrive | app/service/download_task_service.py:38 | self._removeTmpFolder(task) |
| 5 | Downloaded videos | FFmpeg | recorded video file for cover thumbnail capture | legge | app/service/ffmpeg_service.py:50 | ffmpeg.input(str(videoPath), ss=0) |
| 6 | Download orchestrator | FFmpeg | cover capture invoked during normal-exit finish handler | chiama | app/service/m3u8dl_service.py:305 | ffmpegService.saveVideoCover |
| 7 | FFmpeg | Cover images | JPEG cover thumbnail | scrive | app/service/ffmpeg_service.py:50 | output(str(savePath), vframes=1 |
| 8 | Download orchestrator | Download task | completed live recording record persisted in tbl_task | scrive | app/service/m3u8dl_service.py:317 | sqlRequest("taskService", "add", task=task) |

### Task history loading and inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Main window, Task database, Download task, Task, Cover images, Download orchestrator, Downloaded videos, Application and task logs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main window | Application startup initializes Task database and loads saved Finished/Failed tasks |
| controllo dell'interfaccia | Task | Show in folder or View log button on task cards |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Task | Finished and Failed tabs populated from SQLite with thumbnails |
| shown value | Download orchestrator | OS file manager opened on the downloaded video or error toast if deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main window | Task database | database connection initialization and tbl_task creation at startup | chiama | app/view/main_window.py:96 | DBInitializer.init() |
| 2 | Task | Task database | asynchronous listBy queries for SUCCESS and FAILED tasks | chiama | app/view/task_interface.py:303 | sqlRequest( |
| 3 | Download task | Task database | SQL SELECT rows mapped to Task entities | legge | app/common/database/service/task_service.py:26 | return self.taskDao.listBy(**condition) |
| 4 | Task database | Task | persisted finished and failed task records ordered by createTime | trasferisce | app/view/task_interface.py:312 | def _loadTasks(self, tasks: List[Task]) |
| 5 | Cover images | Task | saved JPEG thumbnails loaded onto finished cards | legge | app/components/task_card.py:235 | if self.task.coverPath.exists(): |
| 6 | Task | User | rendered finished and failed task cards | trasferisce | app/view/task_interface.py:317 | self.addTask(task) |
| 7 | User | Task | click on Show in folder or View log action on a task card | attiva | app/components/task_card.py:293 | openFolderButton.clicked.connect(self._onOpenButtonClicked) |
| 8 | Task | Download orchestrator | request to reveal downloaded video in OS file manager | chiama | app/components/task_card.py:276 | downloadTaskService.showInFolder(self.task) |
| 9 | Downloaded videos | Download orchestrator | existence check and resolved path of MP4 or TS file | legge | app/service/download_task_service.py:27 | showInFolder(task.availableVideoPath()) |
| 10 | Application and task logs | Task | per-task log file opened via OS default viewer | legge | app/components/task_card.py:374 | openUrl(self.task.logFile) |

### Task restart

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Task, Download orchestrator, N_m3u8DL-RE |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Task | Restart button on SuccessTaskCard, FailedTaskCard, or TaskCommandBarView |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | N_m3u8DL-RE | new download process launched for the selected task |
| shown value | Task | restarted task appears in Downloading tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Task | click on Restart button on a finished/failed card or multi-select bar | attiva | app/components/task_card.py:295 | redownloadButton.clicked.connect(self.redownload) |
| 2 | Task | Download orchestrator | stored task command line for re-execution | chiama | app/view/task_interface.py:131 | downloadTaskService.redownload(task) |
| 3 | Download orchestrator | N_m3u8DL-RE | new child process spawned with original command options | chiama | app/service/download_task_service.py:23 | return m3u8Service.download(options) |
| 4 | Download orchestrator | Task | new downloading task card signal | trasferisce | app/service/m3u8dl_service.py:238 | self.downloadCreated.emit(task) |

### Task deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Task, Download orchestrator, N_m3u8DL-RE, Download task, Downloaded videos |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Task | Delete button on task card or multi-select command bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Download task | task row deleted from tbl_task |
| state change | Downloaded videos | video file or temporary directory deleted when Remove file is checked |
| state change | N_m3u8DL-RE | running child process terminated when removing an active download |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Task | click on Delete button and confirmation with optional Remove file checkbox | attiva | app/components/task_card.py:66 | DeleteTaskDialog(self.window() |
| 2 | Task | Download orchestrator | task removal request with deleteFile flag | chiama | app/components/task_card.py:286 | downloadTaskService.removedSuccessTask(self.task, deleteFile) |
| 3 | Download orchestrator | N_m3u8DL-RE | process termination when deleting an active download | chiama | app/service/download_task_service.py:31 | m3u8Service.terminateTask(task) |
| 4 | Download orchestrator | Download task | DELETE by task id in tbl_task for finished or failed tasks | scrive | app/service/download_task_service.py:42 | sqlRequest("taskService", "removeById", id=task.id) |
| 5 | Download orchestrator | Downloaded videos | optional deletion of video file or temporary segment directory | scrive | app/service/download_task_service.py:45 | removeFile(task.availableVideoPath()) |

### Application settings configuration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, Settings, Home, Application config file, Main window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main window | Application boot reads config.json |
| controllo dell'interfaccia | Settings | Settings cards for appearance, tool paths, and updates |
| controllo dell'interfaccia | Home | Download option cards persisting defaults |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application config file | config.json updated with new user preferences |
| shown value | Main window | theme, accent color, language, and scaling applied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application config file | Main window | saved DPI scale, UI language, and startup update toggle loaded at boot | legge | Fluent-M3U8.py:20 | cfg.get(cfg.dpiScale) |
| 2 | User | Settings | changes to theme, accent color, zoom, language, tool paths, or update toggle | attiva | app/view/setting_interface.py:239 | m3u8dlPathCard.clicked.connect(self._onM3U8DLPathCardClicked) |
| 3 | Settings | Application config file | updated personalization, binary paths, and update preferences | scrive | app/view/setting_interface.py:211 | cfg.set(cfg.m3u8dlPath, path) |
| 4 | User | Home | changes to save folder, thread count, proxy, decryption, mux, and advanced options | attiva | app/components/config_card.py:195 | saveFolderButton.clicked.connect(self._chooseSaveFolder) |
| 5 | Home | Application config file | updated download defaults saved via QConfig | scrive | app/components/config_card.py:184 | cfg.set(cfg.saveFolder, folder) |

### Application update check

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | User, Settings, Application config file, Main window, Update checker, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main window | Automatic update check on startup when CheckUpdateAtStartUp is enabled |
| controllo dell'interfaccia | Settings | Check update button in About group |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Main window | MessageBox announcing available version or confirming latest version |
| shown value | GitHub | Releases page opened in system browser on user confirmation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application config file | Main window | checkUpdateAtStartUp flag checked after window initialization | legge | app/view/main_window.py:215 | if cfg.get(cfg.checkUpdateAtStartUp): |
| 2 | User | Settings | click on Check update button on About card | attiva | app/view/setting_interface.py:247 | aboutCard.clicked.connect(signalBus.checkUpdateSig) |
| 3 | Settings | Main window | checkUpdateSig signal | chiama | app/view/main_window.py:58 | signalBus.checkUpdateSig.connect(self.checkUpdate) |
| 4 | Main window | Update checker | asynchronous hasNewVersion check on thread pool | chiama | app/view/main_window.py:162 | TaskExecutor.runTask(self.versionManager.hasNewVersion) |
| 5 | Update checker | GitHub | GET request for latest Fluent-M3U8 release metadata using system proxy | chiama | app/service/version_service.py:34 | requests.get(url, headers=headers |
| 6 | Update checker | Main window | boolean indicating whether a newer release tag exists | trasferisce | app/view/main_window.py:163 | self.onVersionInfoFetched(success, ignore) |
| 7 | Main window | User | update availability message box | trasferisce | app/view/main_window.py:167 | self.tr('Updates available') |
| 8 | Main window | GitHub | browser launch to releases page when user confirms download | chiama | app/view/main_window.py:171 | openUrl(RELEASE_URL) |

### External help, feedback, and sponsorship links

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Main window, Settings, Home, Fluent M3U8 website, GitHub, Afdian, Ko-fi, Bilibili |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main window | Sponsor navigation button and macOS Help menu actions |
| controllo dell'interfaccia | Settings | Open help page and Provide feedback cards |
| controllo dell'interfaccia | Home | Nilaoda hyperlink on M3U8DL info card |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Fluent M3U8 website | documentation site opened in browser |
| shown value | GitHub | issues or N_m3u8DL-RE repository page opened in browser |
| shown value | Afdian | Afdian sponsor page opened for zh_CN |
| shown value | Ko-fi | Ko-fi sponsor page opened for other locales |
| shown value | Bilibili | video tutorial opened on macOS |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window | click on Sponsor navigation item or macOS Help menu items | attiva | app/view/main_window.py:69 | 'sponsor', FIF.HEART |
| 2 | Main window | Fluent M3U8 website | documentation page opened via system browser | chiama | app/view/main_window.py:111 | openUrl(DOC_URL) |
| 3 | Main window | Bilibili | video tutorial URL opened via system browser on macOS | chiama | app/view/main_window.py:113 | openUrl(VIDEO_URL) |
| 4 | Main window | GitHub | issue tracker opened from macOS Help menu | chiama | app/view/main_window.py:114 | openUrl(FEEDBACK_URL) |
| 5 | Main window | Afdian | sponsorship URL opened when UI language is zh_CN | chiama | app/view/main_window.py:221 | openUrl(AFDIAN_URL) |
| 6 | Main window | Ko-fi | sponsorship URL opened when UI language is not zh_CN | chiama | app/view/main_window.py:223 | openUrl(KOFI_URL) |
| 7 | User | Settings | click on Open help page or Provide feedback cards | attiva | app/view/setting_interface.py:123 | self.helpCard = HyperlinkCard |
| 8 | Settings | Fluent M3U8 website | help URL opened from HyperlinkCard | chiama | app/view/setting_interface.py:124 | HELP_URL, |
| 9 | Settings | GitHub | issue tracker opened from Provide feedback card | chiama | app/view/setting_interface.py:251 | QDesktopServices.openUrl(QUrl(FEEDBACK_URL)) |
| 10 | User | Home | click on Nilaoda hyperlink in M3U8DL info card | attiva | app/components/info_card.py:25 | self.companyLabel = HyperlinkLabel |
| 11 | Home | GitHub | N_m3u8DL-RE repository opened in system browser | chiama | app/components/info_card.py:26 | https://github.com/nilaoda/N_m3u8DL-RE |

### Single-instance activation

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | User, Main window, Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main window | Second process attaches to QSharedMemory and sends message over QLocalSocket |
| controllo dell'interfaccia | Main window | System tray menu Show panel action |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Main window | running window is restored and focused instead of launching a duplicate instance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window | launch of a second Fluent M3U8 process or System Tray Show panel click | attiva | app/common/application.py:31 | if self.memory.attach(): |
| 2 | Main window | Main window | show message or CLI args forwarded over QLocalSocket to existing QLocalServer | chiama | app/common/application.py:49 | signalBus.appMessageSig.emit |
| 3 | Main window | Home | navigation switch to Home when a non-show CLI message arrives | chiama | app/view/main_window.py:140 | self.switchTo(self.homeInterface) |
| 4 | Main window | User | existing window restored and raised to front | trasferisce | app/view/main_window.py:136 | self.raise_() |

### Unhandled exception logging and reporting

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Main window, Application and task logs, User, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Main window | Uncaught Python exception triggers sys.excepthook |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application and task logs | traceback appended to AppData/Log/application.log |
| shown value | GitHub | GitHub Issues page opened if user accepts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main window | Application and task logs | unhandled exception traceback logged by sys.excepthook | scrive | app/common/application.py:76 | SingletonApplication.logger.error("Unhandled exception" |
| 2 | Main window | User | traceback copied to clipboard and error reporting MessageBox shown | trasferisce | app/view/main_window.py:123 | Unhandled exception occurred |
| 3 | User | Main window | confirmation to report the error | attiva | app/view/main_window.py:151 | if w.exec() and yesSlot is not None: |
| 4 | Main window | GitHub | issue tracker opened in browser for bug reporting | chiama | app/view/main_window.py:127 | openUrl(FEEDBACK_URL) |

### Cross-platform build and release packaging

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Platform build workflows, Release workflow, PyPI, Desktop packaging, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Platform build workflows | Manual workflow_dispatch on build-Windows, build-Linux, build-macOS-Apple, or build-macOS-Intel |
| evento del repository | Release workflow | GitHub release published event |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | standalone platform packages and Windows installer attached to the GitHub release or workflow artifacts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Platform build workflows | manual workflow_dispatch trigger | attiva | .github/workflows/build-Windows.yml:4 | workflow_dispatch: |
| 2 | Maintainer | Release workflow | published GitHub release event | attiva | .github/workflows/release.yml:5 | types: [published] |
| 3 | Platform build workflows | Github Actions | build jobs for Windows, Linux, and macOS runners | chiama | .github/workflows/build-Linux.yml:11 | runs-on: ubuntu-20.04 |
| 4 | Release workflow | Github Actions | release matrix jobs across Windows, macOS, and Linux | chiama | .github/workflows/release.yml:12 | runs-on: windows-2019 |
| 5 | Github Actions | PyPI | pip install of requirements.txt dependencies and Nuitka/PyInstaller | chiama | .github/workflows/release.yml:24 | pip install -r requirements.txt |
| 6 | Github Actions | Desktop packaging | execution of deploy.py and Fluent-M3U8.iss Inno Setup packaging | chiama | .github/workflows/release.yml:28 | python deploy.py |
| 7 | GitHub | Github Actions | Fluent-M3U8-Tools v0.2.0 archives and Inno Setup ChineseSimplified.isl | legge | .github/workflows/release.yml:34 | github.com/zhiyiYo/Fluent-M3U8-Tools/releases/download/v0.2.0 |
| 8 | Github Actions | GitHub | uploaded Windows ZIP/Setup EXE, macOS DMG, and Linux ZIP release assets | scrive | .github/workflows/release.yml:75 | softprops/action-gh-release@v2 |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-project | . | requirements.txt |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | module | app | desktop | yes | . | pip | requirements.txt |  | python, xml, qmake, inno-setup, yaml, svg, markdown | `[{"tool": "python", "version": "3.11", "declared_in": ".github/workflows/build-Windows.yml:19"}, {"tool": "python", "version": "3.11", "declared_in": ".github/workflows/build-Linux.yml:19"}, {"tool": "python", "version": "3.11", "declared_in": ".github/workflows/build-macOS-Apple.yml:20"}, {"tool": "python", "version": "3.11", "declared_in": ".github/workflows/build-macOS-Intel.yml:24"}, {"tool": "python", "version": "3.11", "declared_in": ".github/workflows/release.yml:20"}]` | python, pyside6, qt6, qfluentwidgets, qframelesswindow, sqlite, m3u8, mpegdash, requests, ffmpeg-python, ffmpeg, n_m3u8dl-re, mp4decrypt, shaka-packager, nuitka, pyinstaller, inno-setup, qmake, unittest, pyobjc, github.actions, pip, homebrew | `{"command": "python Fluent-M3U8.py", "declared_in": "README.md:56"}` | `{"command": "python -m unittest discover -s tests", "declared_in": "requirements.txt:1", "runner": "unittest", "source": "convention"}` | Fluent M3U8, a PySide6 and QFluentWidgets desktop app that downloads M3U8 and DASH streams by driving N_m3u8DL-RE and FFmpeg, with its task history in SQLite. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | app/common/database/db_initializer.py:20, app/common/setting.py:30 | sqlite | app/common/database/db_initializer.py::DBInitializer.init, app/common/database/dao/dao_base.py::DaoBase, app/common/database/dao/task_dao.py::TaskDao, app/common/database/service/task_service.py::TaskService, app/view/main_window.py::MainWindow.initDatabase, app/view/main_window.py::MainWindow.onExit |  |
| N_m3u8DL-RE | altro | app/common/config.py:43, tools/README.md:3 |  | app/service/m3u8dl_service.py::M3U8DLService.download, app/service/m3u8dl_service.py::M3U8DLService.terminateTask, app/service/m3u8dl_service.py::M3U8DLService.stopLiveTask, app/service/m3u8dl_service.py::M3U8DLService.clearTasks |  |
|  | altro | app/common/config.py:44, requirements.txt:6, tools/README.md:3 | ffmpeg | app/service/ffmpeg_service.py::FFmpegService.saveVideoCover, app/service/ffmpeg_service.py::patched_run_async, app/components/config_card.py::DecryptionConfigCard |  |
| Media stream servers | servizio o API | app/common/media_parser.py:83, app/common/media_parser.py:122, app/service/m3u8dl_service.py:233 |  | app/common/media_parser.py::M3U8MediaParser._parse, app/common/media_parser.py::MPDMediaParser._parse, app/service/m3u8dl_service.py::M3U8DLService.download |  |
|  | servizio o API | app/service/version_service.py:23, app/common/setting.py:15, app/common/setting.py:16, app/common/setting.py:17, app/components/info_card.py:26, .github/workflows/release.yml:34, .github/workflows/release.yml:67, .github/workflows/release.yml:75 | github | app/service/version_service.py::VersionService.getLatestVersion, app/view/main_window.py::MainWindow.onVersionInfoFetched, app/view/main_window.py::MainWindow.onAppError, app/view/main_window.py::MainWindow.initMenuBar, app/view/setting_interface.py::SettingInterface._connectSignalToSlot, app/components/info_card.py::M3U8DLInfoCard, .github/workflows/build-Windows.yml, .github/workflows/build-Linux.yml, .github/workflows/build-macOS-Apple.yml, .github/workflows/build-macOS-Intel.yml, .github/workflows/release.yml | https://api.github.com/repos/zhiyiYo/Fluent-M3U8/releases/latest |
|  | servizio o API | .github/workflows/build-Windows.yml:1, .github/workflows/build-Linux.yml:1, .github/workflows/build-macOS-Apple.yml:1, .github/workflows/build-macOS-Intel.yml:1, .github/workflows/release.yml:1 | github.actions | .github/workflows/build-Windows.yml, .github/workflows/build-Linux.yml, .github/workflows/build-macOS-Apple.yml, .github/workflows/build-macOS-Intel.yml, .github/workflows/release.yml |  |
| PyPI | servizio o API | .github/workflows/build-Windows.yml:23, .github/workflows/build-Linux.yml:23, .github/workflows/build-macOS-Apple.yml:24, .github/workflows/build-macOS-Intel.yml:28, .github/workflows/release.yml:24 |  | .github/workflows/build-Windows.yml, .github/workflows/build-Linux.yml, .github/workflows/build-macOS-Apple.yml, .github/workflows/build-macOS-Intel.yml, .github/workflows/release.yml |  |
| Fluent M3U8 website | servizio o API | app/common/setting.py:14, app/common/setting.py:18, Fluent-M3U8.iss:7 |  | app/view/setting_interface.py::SettingInterface, app/view/main_window.py::MainWindow.initMenuBar | https://fluent-m3u8.org |
| Afdian | servizio o API | app/common/setting.py:19, .github/FUNDING.yml:13 |  | app/view/main_window.py::MainWindow.support | https://afdian.com/a/zhiyiYo |
| Ko-fi | servizio o API | app/common/setting.py:21, .github/FUNDING.yml:6 |  | app/view/main_window.py::MainWindow.support | https://ko-fi.com/zhiyiyo |
| Bilibili | servizio o API | app/common/setting.py:20 |  | app/view/main_window.py::MainWindow.initMenuBar | https://www.bilibili.com/video/BV1SHNDebE2d |
| Homebrew | servizio o API | .github/workflows/build-macOS-Intel.yml:18, .github/workflows/build-macOS-Intel.yml:40, .github/workflows/release.yml:165, .github/workflows/release.yml:187 |  | .github/workflows/build-macOS-Intel.yml, .github/workflows/release.yml |  |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| . | Fluent-M3U8.py::app | Fluent-M3U8.py:25 | python Fluent-M3U8.py (README.md:56); starts SingletonApplication and MainWindow |
| . | deploy.py | deploy.py:52 | python deploy.py (README.md:64, CI workflows); invokes Nuitka on Windows/macOS and PyInstaller on Linux |

### screen

| kind | module | title | symbol | at |
| --- | --- | --- | --- | --- |
| MSFluentWindow shell hosting navigation, splash screen, system tray, and macOS menu bar | . | Fluent M3U8 | app/view/main_window.py::MainWindow | app/view/main_window.py:29 |
| sub-interface for stream URL/batch input and download configuration cards | . | Home | app/view/home_interface.py::HomeInterface | app/view/home_interface.py:18 |
| sub-interface with Downloading, Finished, and Failed tabs | . | Task | app/view/task_interface.py::TaskInterface | app/view/task_interface.py:24 |
| sub-interface for personalization, binary paths, updates, and about links | . | Settings | app/view/setting_interface.py::SettingInterface | app/view/setting_interface.py:30 |

### action

| module | label | in | at | handler | does |
| --- | --- | --- | --- | --- | --- |
| . | Download URL input | app/components/config_card.py | app/components/config_card.py:192 | app/components/config_card.py::BasicConfigCard._onUrlChanged | parses M3U8/MPD stream metadata asynchronously and toggles Download button state |
| . | File Name input | app/components/config_card.py | app/components/config_card.py:194 | app/components/config_card.py::BasicConfigCard._onTextChanged | enables or disables the Download button |
| . | Save Folder Choose button | app/components/config_card.py | app/components/config_card.py:195 | app/components/config_card.py::BasicConfigCard._chooseSaveFolder | opens folder picker and saves cfg.saveFolder |
| . | Download Threads spinbox | app/components/config_card.py | app/components/config_card.py:196 |  | persists cfg.threadCount |
| . | Download button | app/view/home_interface.py | app/view/home_interface.py:152 | app/view/home_interface.py::HomeInterface._onDownloadButtonClicked | collects CLI options from all six config cards and calls m3u8Service.download |
| . | Drag-and-drop .txt batch file | app/view/home_interface.py | app/view/home_interface.py:138 | app/view/home_interface.py::HomeInterface.dropEvent | populates Download URL input with dropped .txt batch file path |
| . | Nilaoda hyperlink | app/components/info_card.py | app/components/info_card.py:25 |  | opens https://github.com/nilaoda/N_m3u8DL-RE in default browser |
| . | Advance Settings controls | app/components/config_card.py | app/components/config_card.py:415 | app/components/config_card.py::AdvanceConfigCard._connectSignalToSlot | persists speed limit, timeout, retry count, subtitle format, HTTP headers, and switch toggles to QConfig |
| . | System Proxy switch | app/components/config_card.py | app/components/config_card.py:462 |  | enables or disables Custom Proxy input and persists cfg.useSystemProxy |
| . | Decryption Engine selector | app/components/config_card.py | app/components/config_card.py:679 | app/components/config_card.py::DecryptionConfigCard._onEngineChanged | switches engine icon and persists cfg.decryptionEngine |
| . | Choose decryption engine binary | app/components/config_card.py | app/components/config_card.py:680 | app/components/config_card.py::DecryptionConfigCard._onChooseEngineButtonClicked | opens file dialog and persists cfg.decryptionBinaryPath |
| . | Choose key text file | app/components/config_card.py | app/components/config_card.py:681 | app/components/config_card.py::DecryptionConfigCard._onChooseKeyTextFileButtonClicked | selects a KID:KEY text file for --key-text-file |
| . | Live Settings switches and record limit | app/components/config_card.py | app/components/config_card.py:535 | app/components/config_card.py::LiveConfigCard.parseOptions | persists live merge/segment/mux/VTT toggles to QConfig and supplies live recording CLI flags |
| . | Mux Settings inputs | app/components/config_card.py | app/components/config_card.py:730 | app/components/config_card.py::MuxConfigCard.parseOptions | persists cfg.muxAfterDone and collects --mux-after-done / --mux-import flags |
| . | Task status tabs (Downloading / Finished / Failed) | app/view/task_interface.py | app/view/task_interface.py:98 | app/view/task_interface.py::TaskInterface._onCurrentWidgetChanged | switches stacked task view and clears selection mode |
| . | Batch Restart selected tasks | app/view/task_interface.py | app/view/task_interface.py:277 | app/view/task_interface.py::TaskCardView._restartSelectedTasks | re-queues all checked finished or failed tasks |
| . | Batch Delete selected tasks | app/view/task_interface.py | app/view/task_interface.py:278 | app/view/task_interface.py::TaskCardView._removeSelectedTasks | confirms deletion and removes all checked tasks |
| . | Batch Select All / Cancel | app/view/task_interface.py | app/view/task_interface.py:279 | app/view/task_interface.py::TaskCardView.selectAll | selects all cards in current view or exits selection mode |
| . | VOD task Show in folder / Remove task | app/components/task_card.py | app/components/task_card.py:168 | app/components/task_card.py::VODDownloadingTaskCard._onOpenButtonClicked | reveals temporary download folder or terminates and deletes running VOD task |
| . | Live task Show in folder / Stop recording / Remove task | app/components/task_card.py | app/components/task_card.py:504 | app/components/task_card.py::LiveDownloadingTaskCard._onStopButtonClicked | stops live recording cleanly, reveals temp folder, or removes active live task |
| . | Finished task Restart / Show in folder / Remove task | app/components/task_card.py | app/components/task_card.py:293 | app/components/task_card.py::SuccessTaskCard._onOpenButtonClicked | re-downloads, opens saved video in OS file manager, or deletes task row and optional video file |
| . | Failed task Restart / View log / Remove task | app/components/task_card.py | app/components/task_card.py:384 | app/components/task_card.py::FailedTaskCard._onLogButtonClicked | re-downloads, opens per-task log file, or deletes failed task row and optional temp folder |
| . | Personalization and preference cards | app/view/setting_interface.py | app/view/setting_interface.py:243 | app/view/setting_interface.py::SettingInterface._onAccentColorChanged | updates theme, accent color, interface zoom, language, auto-reset link, and startup update check in QConfig |
| . | Choose N_m3u8DL-RE binary | app/view/setting_interface.py | app/view/setting_interface.py:239 | app/view/setting_interface.py::SettingInterface._onM3U8DLPathCardClicked | selects N_m3u8DL-RE executable and saves cfg.m3u8dlPath |
| . | Choose FFmpeg binary | app/view/setting_interface.py | app/view/setting_interface.py:240 | app/view/setting_interface.py::SettingInterface._onFFmpegPathCardClicked | selects ffmpeg executable and saves cfg.ffmpegPath |
| . | Check update button | app/view/setting_interface.py | app/view/setting_interface.py:247 |  | emits signalBus.checkUpdateSig to query GitHub Releases |
| . | Open help page / Provide feedback | app/view/setting_interface.py | app/view/setting_interface.py:250 |  | opens https://fluent-m3u8.org or GitHub Issues in browser |
| . | Sponsor navigation item | app/view/main_window.py | app/view/main_window.py:69 | app/view/main_window.py::MainWindow.support | opens Afdian (zh_CN) or Ko-fi (other locales) in browser |
| . | System tray Show panel / Exit | app/components/system_tray_icon.py | app/components/system_tray_icon.py:21 |  | restores main window via signalBus.appMessageSig or exits QApplication |
| . | System tray notification click | app/view/main_window.py | app/view/main_window.py:62 | app/view/main_window.py::MainWindow.onSystemTrayMessageClicked | switches to Task interface Finished tab |
| . | macOS menu bar File and Help actions | app/view/main_window.py | app/view/main_window.py:108 | app/view/main_window.py::MainWindow.openFile | opens local txt/m3u8/mpd file, switches to Settings, closes window, or opens docs/video/feedback/sponsor URLs |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| . | QLocalServer newConnection from second process | app/common/application.py::SingletonApplication.__onNewConnection | app/common/application.py:42 |
| . | QProcess readyRead stdout progress output from N_m3u8DL-RE | app/service/m3u8dl_service.py::M3U8DLService._onDownloadMessage | app/service/m3u8dl_service.py:231 |
| . | QProcess finished exit callback for N_m3u8DL-RE | app/service/m3u8dl_service.py::M3U8DLService._onDownloadFinished | app/service/m3u8dl_service.py:232 |
| . | QApplication aboutToQuit cleanup | app/view/main_window.py::MainWindow.onExit | Fluent-M3U8.py:43 |
| . | MainWindow closeEvent hides window instead of quitting | app/view/main_window.py::MainWindow.closeEvent | app/view/main_window.py:207 |
| . | sqlSignalBus.fetchDataSig queues async database call on DatabaseThread | app/common/database/__init__.py::DatabaseThread.onFetchData | app/common/database/__init__.py:95 |
| . | sqlSignalBus.dataFetched delivers SQL query results to GUI slots | app/view/main_window.py::MainWindow.onDataFetched | app/view/main_window.py:101 |
| . | signalBus.appMessageSig restores window or switches to Home | app/view/main_window.py::MainWindow.onAppMessage | app/view/main_window.py:57 |
| . | signalBus.appErrorSig copies traceback to clipboard and shows report dialog | app/view/main_window.py::MainWindow.onAppError | app/view/main_window.py:56 |
| . | signalBus.checkUpdateSig launches GitHub update check | app/view/main_window.py::MainWindow.checkUpdate | app/view/main_window.py:58 |
| . | m3u8Service download lifecycle signals update TaskInterface and SystemTrayIcon | app/view/task_interface.py::TaskInterface._connectSignalToSlot | app/view/task_interface.py:107 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| . | app/common/application.py::exception_hook | app/common/application.py:82 | installed on sys.excepthook to log unhandled exceptions and emit signalBus.appErrorSig |
| . | app/service/ffmpeg_service.py::patched_run_async | app/service/ffmpeg_service.py:38 | monkey-patches ffmpeg._run.run_async to pass CREATE_NO_WINDOW on Windows |

### workflow

| module | what | at |
| --- | --- | --- |
| . | manual Windows x86_64 Nuitka + Inno Setup build | .github/workflows/build-Windows.yml:4 |
| . | manual Linux x86_64/arm64 PyInstaller build | .github/workflows/build-Linux.yml:4 |
| . | manual macOS Apple Silicon Nuitka + DMG build | .github/workflows/build-macOS-Apple.yml:4 |
| . | manual macOS Intel Nuitka + DMG build | .github/workflows/build-macOS-Intel.yml:4 |
| . | release published multi-platform build and GitHub Release upload | .github/workflows/release.yml:5 |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| . | tests/test_command_line_parser.py:13 | tests/test_command_line_parser.py::TestCommandLineParser.test_binary_merge | unittest |
| . | tests/test_ffmpeg_service.py:13 | tests/test_ffmpeg_service.py::TestFFmpegService.test_get_stream_infos | unittest |
| . | tests/test_media_parser.py:11 | tests/test_media_parser.py::TestM3U8DLService.test_get_stream_infos | unittest |
| . | tests/test_media_parser.py:16 | tests/test_media_parser.py::TestM3U8DLService.test_get_empty_stream_infos | unittest |
| . | tests/test_media_parser.py:21 | tests/test_media_parser.py::TestM3U8DLService.test_get_timer_stream_infos | unittest |
| . | tests/test_media_parser.py:26 | tests/test_media_parser.py::TestM3U8DLService.test_get_live_stream_infos | unittest |
| . | tests/test_media_parser.py:31 | tests/test_media_parser.py::TestM3U8DLService.test_get_encrypted_live_stream_infos | unittest |
| . | tests/test_media_parser.py:37 | tests/test_media_parser.py::TestM3U8DLService.test_mpd_stream_infos | unittest |
| . | tests/test_version_manager.py:13 | tests/test_version_manager.py::TestVersionService.test_has_new_version | unittest |

## 10. Routes and their callers

None.

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| GET | /repos/zhiyiYo/Fluent-M3U8/releases/latest | github | fetches latest GitHub release tag JSON using OS/env proxy | app/service/version_service.py:34 | app/view/main_window.py:162, tests/test_version_manager.py:14 |
| GET |  | Media stream servers | loads remote .m3u8/.m3u playlist via m3u8.load with 3s timeout | app/common/media_parser.py:83 | app/components/config_card.py:155, app/service/m3u8dl_service.py:207, tests/test_media_parser.py:13 |
| GET |  | Media stream servers | loads remote .mpd MPEG-DASH manifest via MPEGDASHParser.parse | app/common/media_parser.py:122 | app/components/config_card.py:155, app/service/m3u8dl_service.py:207, tests/test_media_parser.py:39 |
|  |  | N_m3u8DL-RE | spawns local N_m3u8DL-RE executable via QProcess with assembled download options | app/service/m3u8dl_service.py:233 | app/view/home_interface.py:102, app/service/download_task_service.py:23 |
|  |  | ffmpeg | spawns local ffmpeg executable via ffmpeg-python to extract first video frame as JPEG cover | app/service/ffmpeg_service.py:50 | app/service/m3u8dl_service.py:305, tests/test_ffmpeg_service.py:16 |
|  |  | github | opens Fluent-M3U8 GitHub Releases page in default browser when user confirms update | app/view/main_window.py:171 |  |
|  |  | github | opens GitHub Issues page in default browser from unhandled exception dialog | app/view/main_window.py:127 |  |
|  |  | github | opens GitHub Issues page in default browser from macOS Help menu | app/view/main_window.py:114 |  |
|  |  | github | opens GitHub Issues page in default browser from Settings Provide feedback card | app/view/setting_interface.py:251 |  |
|  |  | github | hyperlink to nilaoda/N_m3u8DL-RE GitHub repository on Home info card | app/components/info_card.py:26 |  |
|  |  | Fluent M3U8 website | opens https://fluent-m3u8.org from Settings Help HyperlinkCard | app/view/setting_interface.py:124 |  |
|  |  | Fluent M3U8 website | opens https://fluent-m3u8.org from macOS Help menu Documentation item | app/view/main_window.py:111 |  |
|  |  | Afdian | opens https://afdian.com/a/zhiyiYo in browser when UI language is zh_CN | app/view/main_window.py:221 |  |
|  |  | Ko-fi | opens https://ko-fi.com/zhiyiyo in browser when UI language is not zh_CN | app/view/main_window.py:223 |  |
|  |  | Bilibili | opens Bilibili video tutorial in browser from macOS Help menu | app/view/main_window.py:113 |  |
|  |  | PyPI | installs requirements.txt packages during CI builds | .github/workflows/build-Windows.yml:23 |  |
|  |  | PyPI | installs requirements.txt packages including pyinstaller during Linux CI build | .github/workflows/build-Linux.yml:23 |  |
|  |  | PyPI | installs requirements.txt packages during macOS Apple Silicon CI build | .github/workflows/build-macOS-Apple.yml:24 |  |
|  |  | PyPI | installs requirements.txt packages during macOS Intel CI build | .github/workflows/build-macOS-Intel.yml:28 |  |
|  |  | PyPI | installs requirements.txt packages across Windows, macOS, and Linux release jobs | .github/workflows/release.yml:24 |  |
| GET |  | github | downloads zhiyiYo/Fluent-M3U8-Tools v0.2.0 prebuilt archives for Windows, macOS, and Linux | .github/workflows/release.yml:39 |  |
| GET |  | github | downloads Inno Setup ChineseSimplified.isl translation file from raw.githubusercontent.com/jrsoftware/issrc | .github/workflows/release.yml:67 |  |
|  |  | github | uploads Windows ZIP/Setup EXE, macOS DMG, and Linux ZIP release assets via softprops/action-gh-release@v2 | .github/workflows/release.yml:75 |  |
|  |  | Homebrew | removes and reinstalls openssl@3 around Nuitka build on macOS Intel runner | .github/workflows/build-macOS-Intel.yml:40 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| sqlite/tbl_task | SQLite table in AppData/database.db | app/common/database/dao/task_dao.py:8, app/common/database/entity/task.py:22, app/common/database/db_initializer.py:20 | entità | app/common/database/dao/task_dao.py::TaskDao.createTable, app/common/database/service/task_service.py::TaskService.add, app/common/database/service/task_service.py::TaskService.removeById | app/common/database/service/task_service.py::TaskService.listBy | `{"writes": ["app/service/m3u8dl_service.py::M3U8DLService._onDownloadFinished", "app/service/download_task_service.py::DownloadTaskService.removedSuccessTask", "app/service/download_task_service.py::DownloadTaskService.removeFailedTask"], "reads": ["app/view/task_interface.py::SuccessTaskView.__init__", "app/view/task_interface.py::FailedTaskView.__init__"]}` |
| filesystem/database.db | local SQLite file at CONFIG_FOLDER/database.db | app/common/setting.py:30, app/common/database/db_initializer.py:15 | database | app/common/database/db_initializer.py::DBInitializer.init | app/common/database/db_initializer.py::DBInitializer.init |  |
| config/config.json | QConfig JSON preferences file at CONFIG_FOLDER/config.json | app/common/setting.py:29, app/common/config.py:89 | filesystem | app/view/setting_interface.py::SettingInterface._onM3U8DLPathCardClicked, app/view/setting_interface.py::SettingInterface._onFFmpegPathCardClicked, app/components/config_card.py::M3U8GroupHeaderCardWidget.addSwitchOption, app/components/config_card.py::BasicConfigCard._chooseSaveFolder, app/components/config_card.py::BasicConfigCard._connectSignalToSlot, app/components/config_card.py::AdvanceConfigCard._connectSignalToSlot, app/components/config_card.py::ProxyConfigCard.parseOptions, app/components/config_card.py::DecryptionConfigCard._onEngineChanged, app/components/config_card.py::DecryptionConfigCard._onChooseEngineButtonClicked, app/components/config_card.py::MuxConfigCard.parseOptions | app/common/config.py::cfg, Fluent-M3U8.py:20, Fluent-M3U8.py:33, app/view/main_window.py::MainWindow.onInitFinished, app/view/main_window.py::MainWindow.support, app/view/main_window.py::MainWindow.openFile, app/view/home_interface.py::HomeInterface._onDownloadButtonClicked, app/view/setting_interface.py::SettingInterface, app/components/config_card.py::M3U8GroupHeaderCardWidget.addSwitchOption, app/components/config_card.py::BasicConfigCard._initWidgets, app/components/config_card.py::BasicConfigCard._initLayout, app/components/config_card.py::AdvanceConfigCard._initWidgets, app/components/config_card.py::ProxyConfigCard._initWidgets, app/components/config_card.py::DecryptionConfigCard._initWidgets, app/components/config_card.py::DecryptionConfigCard._initLayout, app/components/config_card.py::DecryptionConfigCard.parseOptions, app/components/config_card.py::MuxConfigCard._initWidgets, app/service/m3u8dl_service.py::M3U8DLService._setupEnv, app/service/m3u8dl_service.py::M3U8DLService.downloaderPath, app/service/ffmpeg_service.py::FFmpegService.path |  |
| filesystem/save_folder | user-selected download folder holding merged MP4/TS videos and temporary segment directories | app/common/config.py:42, app/common/database/entity/task.py:48 | filesystem | app/service/m3u8dl_service.py::M3U8DLService.download, app/service/download_task_service.py::DownloadTaskService.removedSuccessTask, app/service/download_task_service.py::DownloadTaskService._removeTmpFolder | app/common/database/entity/task.py::Task.hasAvailableVideo, app/service/ffmpeg_service.py::FFmpegService.saveVideoCover, app/service/download_task_service.py::DownloadTaskService.showInFolder, app/components/task_card.py::VODDownloadingTaskCard._onOpenButtonClicked, app/components/task_card.py::LiveDownloadingTaskCard._onOpenButtonClicked |  |
| filesystem/cover_folder | AppData/Cover folder holding JPEG thumbnails generated by FFmpeg | app/common/setting.py:32, app/common/database/entity/task.py:70 | filesystem | app/service/ffmpeg_service.py::FFmpegService.saveVideoCover | app/components/task_card.py::SuccessTaskCard._initWidget, app/components/task_card.py::SuccessTaskCard.updateCover |  |
| filesystem/log_folder | AppData/Log folder holding application, database, cache, download, version, and Tasks/<timestamp>.log files | app/common/logger.py:9, app/service/m3u8dl_service.py:218 | filesystem | app/common/logger.py::Logger, app/common/application.py::SingletonApplication.sendMessage, app/common/application.py::exception_hook, app/common/database/db_initializer.py::DBInitializer.init, app/common/database/dao/sql_query.py::SqlQuery.check, app/common/exception_handler.py::exceptionHandler, app/common/exception_handler.py::exceptionTracebackHandler, app/common/media_parser.py::MediaParser.parse, app/service/m3u8dl_service.py::M3U8DLService.download, app/service/m3u8dl_service.py::M3U8DLService._onDownloadMessage | app/service/m3u8dl_service.py::M3U8DLService.showDownloadLog, app/components/task_card.py::FailedTaskCard._onLogButtonClicked |  |
| filesystem/batch_txt | user-provided .txt file with FileName,URL lines for batch downloads | app/service/m3u8dl_service.py:113, app/view/home_interface.py:145 | filesystem |  | app/service/m3u8dl_service.py::BatchM3U8FileParser.parse |  |
| filesystem/tools | tools/ folder expected to hold external N_m3u8DL-RE and ffmpeg executables (gitignored) | app/common/config.py:43, app/common/config.py:44, tools/README.md:3 | filesystem |  | app/service/m3u8dl_service.py::M3U8DLService.isAvailable, app/service/m3u8dl_service.py::M3U8DLService.download, app/service/ffmpeg_service.py::FFmpegService.saveVideoCover |  |
| ipc/Fluent-M3U8 | QSharedMemory and QLocalServer/QLocalSocket single-instance IPC channel named Fluent-M3U8 | Fluent-M3U8.py:25, app/common/application.py:24 | altro | app/common/application.py::SingletonApplication.sendMessage | app/common/application.py::SingletonApplication.__onNewConnection |  |

## 13. Configuration

| kind | declared_in | key | reads | note | writes | value |
| --- | --- | --- | --- | --- | --- | --- |
| environment variable | app/common/utils.py:131 | http_proxy | app/common/utils.py:131 | fallback HTTP proxy on Linux or when Windows registry / macOS scutil returns no proxy |  |  |
| environment variable set by application | Fluent-M3U8.py:21 | QT_ENABLE_HIGHDPI_SCALING |  | set to '0' before QApplication creation when cfg.dpiScale != 'Auto' | Fluent-M3U8.py:21 |  |
| environment variable set by application | Fluent-M3U8.py:22 | QT_SCALE_FACTOR |  | set from cfg.dpiScale before QApplication creation | Fluent-M3U8.py:22 |  |
| child process environment variable | app/service/m3u8dl_service.py:81 | RE_KEEP_IMAGE_SEGMENTS |  | passed as RE_KEEP_IMAGE_SEGMENTS=1 to N_m3u8DL-RE when cfg.keepImageSegments is enabled | app/service/m3u8dl_service.py:245 |  |
| JSON file path | app/common/setting.py:29 | CONFIG_FILE | app/common/config.py:89 | switches to QStandardPaths.AppDataLocation/Fluent-M3U8 on compiled Windows builds (app/common/setting.py:25-26) |  | AppData/config.json |
| SQLite file path | app/common/setting.py:30 | DB_PATH | app/common/database/db_initializer.py:15 |  |  | AppData/database.db |
| directory path | app/common/setting.py:32 | COVER_FOLDER | app/common/database/entity/task.py:71 |  |  | AppData/Cover |
| literal constant and CI env var | app/common/setting.py:12, Fluent-M3U8.iss:5 | VERSION | app/service/version_service.py:16, app/view/setting_interface.py:144, deploy.py:20, deploy.py:37, .github/workflows/build-Windows.yml:27 |  |  | 0.11.0 |
| OS setting | app/common/utils.py:115, app/common/utils.py:123 | OS Proxy (Windows registry / macOS scutil) | app/service/version_service.py:28 |  |  |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | also_in | needs | in_daodan | from_docs | port | surface | before | note | whole_system | shell |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | . |  |  | . | pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/build-Windows.yml:23 | pip install -r requirements.txt | Installs Python runtime and packaging dependencies from requirements.txt in CI. | .github/workflows/build-Linux.yml:23, .github/workflows/build-macOS-Apple.yml:24, .github/workflows/build-macOS-Intel.yml:28, .github/workflows/release.yml:24, .github/workflows/release.yml:99, .github/workflows/release.yml:175, .github/workflows/release.yml:235 | `{"files": [{"name": "requirements.txt", "at": ".github/workflows/build-Windows.yml:23"}], "tools": [{"name": "python", "at": ".github/workflows/build-Windows.yml:17"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | . |  |  | . | conda, create, -n, fluent-m3u8, python=3.11 | project | dichiarato | README.md:43 | conda create -n fluent-m3u8 python=3.11 | Creates the documented Python 3.11 Conda environment for local development. | docs/README_zh.md:45 | `{"tools": [{"name": "conda", "at": "README.md:43"}]}` | not measured | yes |  |  |  |  |  |  |
| prepares | . |  |  | . | pip, install, -r, requirements.txt | project | dichiarato | README.md:45 | pip install -r requirements.txt | Installs Python dependencies locally as documented in the quick start guide. | docs/README_zh.md:47 | `{"files": [{"name": "requirements.txt", "at": "README.md:45"}], "tools": [{"name": "python", "at": "README.md:43"}]}` | not measured | yes |  |  |  |  |  |  |
| starts | . | Desktop app |  | . | python, Fluent-M3U8.py | project | dichiarato | README.md:56 | python Fluent-M3U8.py | Starts the PySide6 Fluent M3U8 desktop GUI application. | docs/README_zh.md:58 | `{"commands": [{"name": "pip install -r requirements.txt", "at": "README.md:45"}], "files": [{"name": "tools/N_m3u8DL-RE", "at": "README.md:50"}, {"name": "tools/ffmpeg", "at": "README.md:50"}]}` | not measured | yes |  | desktop | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "README.md:45"}]` | Native desktop GUI with no TCP listening port (uses QSharedMemory and QLocalServer named Fluent-M3U8 for single-instance IPC). The GUI launches without tools/N_m3u8DL-RE and tools/ffmpeg, which are required to execute downloads and extract covers. |  |  |
| starts |  | Desktop app |  | . | python, Fluent-M3U8.py | project | dichiarato | README.md:56 | python Fluent-M3U8.py | Starts the complete single-process desktop application, initializing its embedded SQLite database and QConfig store. | docs/README_zh.md:58 | `{"commands": [{"name": "pip install -r requirements.txt", "at": "README.md:45"}], "files": [{"name": "tools/N_m3u8DL-RE", "at": "README.md:50"}, {"name": "tools/ffmpeg", "at": "README.md:50"}]}` | not measured | yes |  | desktop | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "README.md:45"}]` |  | yes |  |
| builds | . |  |  | . | python, deploy.py | ci | dichiarato | .github/workflows/build-Windows.yml:30 | python deploy.py | Builds the standalone desktop application bundle in CI using Nuitka on Windows/macOS and PyInstaller on Linux. | .github/workflows/build-Linux.yml:29, .github/workflows/build-macOS-Apple.yml:30, .github/workflows/build-macOS-Intel.yml:34, .github/workflows/release.yml:28, .github/workflows/release.yml:105, .github/workflows/release.yml:181, .github/workflows/release.yml:241 | `{"tools": [{"name": "python", "at": ".github/workflows/build-Windows.yml:17"}]}` | not measured |  |  |  | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/build-Windows.yml:23"}]` |  |  |  |
| builds | . |  |  | . | python, deploy.py | project | dichiarato | README.md:64 | python deploy.py | Runs the local packaging script to build the standalone desktop bundle. | docs/README_zh.md:66 | `{"commands": [{"name": "pip install -r requirements.txt", "at": "README.md:45"}]}` | not measured | yes |  |  | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "README.md:45"}]` |  |  |  |
| builds | . |  | deploy.py | . | nuitka, --standalone, --windows-disable-console, --plugin-enable=pyside6, --include-qt-plugins=sensible,sqldrivers, --assume-yes-for-downloads, --mingw64, --show-memory, --show-progress, --windows-icon-from-ico=app/resource/images/logo.ico, --windows-file-version=$VERSION, --windows-product-version=$VERSION, --windows-file-description="Fluent M3U8", --output-dir=dist, Fluent-M3U8.py | project | dichiarato | deploy.py:7 | 'nuitka' | Compiles the standalone Windows executable into dist/Fluent-M3U8.dist using Nuitka and MinGW64. |  | `{"tools": [{"name": "nuitka", "at": "requirements.txt:7"}]}` | not measured |  |  |  |  | deploy.py interpolates VERSION from app/common/setting.py:12 and executes the joined command via os.system. |  | yes |
| builds | . |  | deploy.py | . | python3, -m, nuitka, --standalone, --plugin-enable=pyside6, --include-qt-plugins=sensible,sqldrivers, --show-memory, --show-progress, --macos-create-app-bundle, --assume-yes-for-download, --macos-disable-console, --macos-app-version=$VERSION, --macos-app-name=Fluent-M3U8, --macos-app-icon=app/resource/images/logo.icns, --copyright=zhiyiYo, --output-dir=dist, Fluent-M3U8.py | project | dichiarato | deploy.py:28 | 'python3 -m nuitka' | Compiles the standalone macOS .app bundle into dist/Fluent-M3U8.app using Nuitka. |  | `{"tools": [{"name": "nuitka", "at": "requirements.txt:7"}]}` | not measured |  |  |  |  | deploy.py interpolates VERSION from app/common/setting.py:12 and executes the joined command via os.system. |  | yes |
| builds | . |  | deploy.py | . | pyinstaller, -w, Fluent-M3U8.py | project | dichiarato | deploy.py:46 | 'pyinstaller' | Packages the standalone Linux desktop bundle into dist/Fluent-M3U8 using PyInstaller. |  | `{"tools": [{"name": "pyinstaller", "at": "requirements.txt:8"}]}` | not measured |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | runner | scope | evidence | before | note | in_daodan | rests_on | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | . |  | . | python, -m, unittest, discover, -s, tests | proposal | proposto | Runs the four unittest TestCase modules in tests/. | The four test modules are unittest TestCases and no file writes the command that runs them. | unittest | unit | tests/test_command_line_parser.py:1, tests/test_ffmpeg_service.py:1, tests/test_media_parser.py:1, tests/test_version_manager.py:1 | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/build-Windows.yml:23"}]` | Only tests/test_command_line_parser.py is offline; tests/test_media_parser.py and tests/test_version_manager.py hit live network URLs, and tests/test_ffmpeg_service.py:14 requires ffmpeg and a hardcoded local macOS video path. | not measured | tests/test_command_line_parser.py:1, tests/test_ffmpeg_service.py:1, tests/test_media_parser.py:1, tests/test_version_manager.py:1 |  |
| debug | . | Desktop app | . | python, -m, debugpy, --listen, 5678, Fluent-M3U8.py | proposal | proposto | Starts the PySide6 desktop application under debugpy listening on port 5678. | No debug configuration is declared in the repository; debugpy is the documented convention for attaching a debugger to a Python application launched from Fluent-M3U8.py. |  |  |  | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/build-Windows.yml:23"}]` | debugpy is not declared in requirements.txt and must be installed separately. | not measured | Fluent-M3U8.py:46, README.md:56 | desktop |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| http_proxy | Fallback HTTP proxy address returned by getSystemProxy() for VersionService.getLatestVersion(). | no | . | starts, tests | app/common/utils.py:131 | no | HTTP proxy for GitHub release update check on Linux or when OS proxy settings are unavailable |  |  |
| VERSION | Application version exported to GITHUB_ENV in CI workflows from app.common.setting.VERSION to name archives, DMGs, and release artifacts. | no |  | builds, release | .github/workflows/build-Windows.yml:64, .github/workflows/build-Linux.yml:53, .github/workflows/build-macOS-Apple.yml:62, .github/workflows/build-macOS-Intel.yml:64, .github/workflows/release.yml:79 | no |  | app/common/setting.py:12 | `[{"where": "ci", "at": ".github/workflows/build-Windows.yml:29", "how": "variable"}, {"where": "ci", "at": ".github/workflows/build-Linux.yml:28", "how": "variable"}, {"where": "ci", "at": ".github/workflows/build-macOS-Apple.yml:29", "how": "variable"}, {"where": "ci", "at": ".github/workflows/build-macOS-Intel.yml:33", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:55", "how": "variable"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| docs/, README.md, LICENSE, and tools/README.md are not mapped as functional nodes | documentation files and a placeholder instructions file for the untracked tools/ directory |
| app/common/resource.py and app/resource/i18n/*.qm are generated artifacts | compiled by Qt Resource Compiler (pyside6-rcc) and lrelease from app/resource/resource.qrc and .ts XML files |
| N_m3u8DL-RE, FFmpeg, and optional decryption binaries (MP4Decrypt, Shaka Packager) are outside the repository | tools/ holds only tools/README.md; binaries are downloaded separately or fetched from zhiyiYo/Fluent-M3U8-Tools in CI, and MP4Decrypt/Shaka Packager are only passed as CLI arguments to N_m3u8DL-RE |
| Update and Share buttons on M3U8DLInfoCard (app/components/info_card.py:24, 37) have no connected flows | no signal handler is wired to updateButton and the shareButton connection is commented out at line 54 |
| HintWidget (app/components/hint_widget.py) and StyleSheet (app/common/style_sheet.py) are unreferenced modules | neither class is imported by Home, Settings, or any other module in the repository, and no .qss files exist under app/resource/ |
| CLI arguments forwarded to a running instance are not parsed | MainWindow.onAppMessage (app/view/main_window.py:138) switches to Home and leaves argument parsing as a TODO |
| WindowsSpeedBadge and LinuxSpeedBadge have no visible effect | app/common/speed_badge/win32.py and linux.py are empty no-op stubs; only mac.py updates the macOS Dock tile badge |
| Dynamic SQL dispatch via sqlRequest('taskService', method, ...) | DatabaseThread.onFetchData (app/common/database/__init__.py:104-105) resolves service and method names dynamically with getattr |
| No automated test workflow runs tests/ in CI | the five workflows under .github/workflows/ only build and release packages; three of the four tests depend on live network URLs or a developer-local macOS file path |

### Of the graph

| what | class |
| --- | --- |
| native PySide6 desktop application with no HTTP server or web routes; UI interactions flow through Qt signals, slots, and SignalBus rather than HTTP routes | framework_callback |
| DatabaseThread.onFetchData (app/common/database/__init__.py:104-105) resolves service and method names dynamically with getattr from sqlRequest('taskService', method, ...) | dynamic_dispatch |
| N_m3u8DL-RE and ffmpeg binaries are external executables expected under gitignored tools/ and fetched from zhiyiYo/Fluent-M3U8-Tools in CI; MP4Decrypt and Shaka Packager are optional engines forwarded only via CLI flags to N_m3u8DL-RE | dependency_outside_manifest |
| macOS-only AppKit and Foundation imports (Fluent-M3U8.py:29, app/common/speed_badge/mac.py:3-4) and transitive qframelesswindow import (app/view/setting_interface.py:10) are not declared in requirements.txt | dependency_outside_manifest |
| M3U8DLInfoCard.updateButton and shareButton (app/components/info_card.py:24, 37, 54), StyleSheet (app/common/style_sheet.py), and HintWidget (app/components/hint_widget.py) are unreferenced or have no connected handlers | no_caller_in_repository |
| MainWindow.onAppMessage (app/view/main_window.py:137-141) receives CLI arguments from second instances over QLocalSocket but leaves parsing as a TODO | note |
| MuxConfigCard.parseOptions (app/components/config_card.py:752-755) mutates and iterates the same list variable `options`, which would loop indefinitely whenever muxImportEdit is non-empty | note |
| tests/test_media_parser.py and tests/test_version_manager.py issue live network requests to public M3U8/MPD test streams and api.github.com, and tests/test_ffmpeg_service.py:14 hardcodes a developer-local macOS video path | needs_live_service |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| . | Fluent M3U8 has no user authentication or login screen | local desktop GUI application with no accounts, sessions, or sign-in endpoints | no_login |
| . | Desktop app has no automated GUI tests | tests/ covers only M3U8DLCommandLineParser, MediaParser, FFmpegService, and VersionService | no_ui_tests |
| . | a sample KID:KEY decryption key literal is written at tests/test_media_parser.py:33 | unused local variable in test_get_encrypted_live_stream_infos; its value was omitted | secret_in_source |
| . | release packaging, archive creation, and macOS Homebrew OpenSSL workarounds in CI: hdiutil create (.github/workflows/build-macOS-Apple.yml:60, build-macOS-Intel.yml:64, release.yml:135, 211), Compress-Archive (release.yml:62, 270), Minionguyjpro/Inno-Setup-Action on Fluent-M3U8.iss (build-Windows.yml:57, release.yml:70), softprops/action-gh-release@v2 (release.yml:75, 149, 214, 274), and brew remove/install openssl@3 (build-macOS-Intel.yml:18, 40, release.yml:165, 187) | release artifact packaging, GitHub release publishing, and runner workaround steps outside the five command kinds | other_kind |
| . | external N_m3u8DL-RE and ffmpeg executables required in tools/ plus Inno Setup ChineseSimplified.isl | tools/* is gitignored; developers download them manually (README.md:48-50), and CI fetches prebuilt archives from https://github.com/zhiyiYo/Fluent-M3U8-Tools/releases/download/v0.2.0/ and raw.githubusercontent.com/jrsoftware/issrc | outside_repository |
| . | whether the unittest suite passes offline or outside the author's macOS environment | tests/test_ffmpeg_service.py:14 hardcodes /Users/shokokawaii/Downloads/西瓜视频.mp4, while tests/test_media_parser.py and tests/test_version_manager.py make live HTTP requests to external hosts | not_established |
| . | commands to regenerate app/common/resource.py from app/resource/resource.qrc or compile .qm translations from Fluent-M3U8.pro | no script or workflow declares pyside6-rcc, pyside6-lupdate, or lrelease; compiled resource.py and .qm files are committed directly | not_established |
| . | installation of macOS PyObjC packages (AppKit, Foundation) imported by Fluent-M3U8.py:29 and app/common/speed_badge/mac.py:3-4 | neither requirements.txt nor the macOS CI workflows explicitly install pyobjc-framework-Cocoa | not_established |
