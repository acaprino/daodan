# Flameshot (`flameshot`)

Written by `python tests/references/case_pages.py` from the references in `examples/flameshot/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/flameshot-org/flameshot |
| commit | 6a50b3a4e6f5fc53d1db57993f150608e2daf36c |
| licence | GPL-3.0-or-later |
| why | Cross-platform C++20 and Qt 6 native desktop screenshot and annotation application built with CMake, combining a system-tray daemon, CLI subcommands, Linux D-Bus and xdg-desktop-portal integration, single-instance IPC, optional Imgur upload, and multi-platform packaging. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 41 |
| flows | 17 |
| flow steps | 127 |
| modules | 3 |
| entry points | 40 |
| routes joined to callers | 0 |
| external calls | 11 |
| stores | 6 |
| declared commands | 32 |
| proposed commands | 3 |
| environment variables | 19 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Flameshot | altro |  |  |  | Cross-platform C++20 and Qt 6 desktop screenshot and annotation software with GUI overlay, CLI subcommands, single-instance daemon, optional Imgur uploader, developer docs, and multi-platform packaging. | src, cmake, data, packaging, tests, docs/dev, .github, CMakeLists.txt, appveyor.yml, flake.nix, flake.lock, default.nix, shell.nix, snapcraft.yaml, PKGBUILD, flameshot.example.ini | `[{"at": "CMakeLists.txt:10", "has": "flameshot"}, {"at": "README.md:10", "has": "Powerful yet simple to use screenshot software."}]` |  |  |  |  |  |
| Desktop application | applicazione |  | Flameshot | Desktop computer | The main Qt 6 desktop executable providing the system-tray daemon, interactive capture and annotation UI, CLI subcommands, and OS integrations on Linux, Windows, and macOS. | CMakeLists.txt, cmake, data, src/CMakeLists.txt, src/main.cpp, src/cli, src/config, src/core, src/tools, src/utils, src/widgets | `[{"at": "src/CMakeLists.txt:75", "has": "add_executable(flameshot)"}, {"at": "src/main.cpp:215", "has": "int main(int argc, char* argv[])"}]` |  |  |  |  |  |
| Windows CLI wrapper | applicazione |  | Flameshot | Windows PC | Console-subsystem Windows executable (flameshot-cli.exe) that spawns sibling flameshot.exe with quoted arguments and relays stdout/stderr and exit codes to the console. | src/windows-cli.cpp | `[{"at": "src/CMakeLists.txt:85", "has": "add_executable(flameshot-cli)"}, {"at": "src/windows-cli.cpp:149", "has": "int wmain(int argc, wchar_t* argv[])"}]` |  |  |  |  |  |
| Developer documentation | applicazione |  | Flameshot | Browser | Static MkDocs and Doxygen (MkDoxy) developer documentation site combining hand-written Markdown guides and generated C++ API reference from src/. | docs/dev | `[{"at": "docs/dev/mkdocs.yml:1", "has": "site_name: Flameshot Developer Docs"}, {"at": "docs/dev/Makefile:1", "has": "serve:"}]` |  |  |  |  |  |
| Manual shell tests | altro |  | Flameshot |  | Interactive POSIX shell scripts exercising CLI capture actions (full, screen, gui, raw, clipboard, pin, geometry) and output path resolution against a flameshot executable. | tests | `[{"at": "tests/action_options.sh:3", "has": "Tests for final action options"}, {"at": "tests/path_option.sh:17", "has": "\"$flameshot\" screen -p blah/blah"}]` |  |  |  |  |  |
| Packaging and CI | altro |  | Flameshot |  | CI workflows, Nix flake, Linux/macOS/Windows packaging recipes (DEB, RPM, AppImage, Flatpak, Snap, DMG, MSI, ZIP), formatting check, and Windows code-signing configuration. | .github, packaging, appveyor.yml, flake.nix, flake.lock, default.nix, shell.nix, snapcraft.yaml, PKGBUILD | `[{"at": ".github/workflows/build_cmake.yml:1", "has": "name: Building(CMake)"}, {"at": ".github/workflows/Linux-pack.yml:1", "has": "name: Packaging(Linux)"}]` |  |  |  |  |  |
| Tray icon menu | schermata |  | Desktop application | Desktop computer | System tray icon and context menu exposing Take Screenshot, Open Launcher, per-monitor Select Screen, Latest Uploads, Open Save Path, Configuration, Check for updates, About, and Quit. | src/widgets/trayicon.cpp, src/widgets/trayicon.h | `[{"at": "src/widgets/trayicon.cpp:21", "has": "TrayIcon::TrayIcon"}, {"at": "src/widgets/trayicon.cpp:112", "has": "tr(\"&Take Screenshot\")"}]` |  |  |  |  |  |
| Capture overlay | schermata |  | Desktop application | Desktop computer | Full-screen interactive capture and annotation overlay with selection handles, radial color picker, magnifier, side tool-settings panel, multi-monitor chooser, and update banner. | src/widgets/capture, src/widgets/panel, src/widgets/colorpickerwidget.cpp, src/widgets/colorpickerwidget.h, src/widgets/draggablewidgetmaker.cpp, src/widgets/draggablewidgetmaker.h, src/widgets/orientablepushbutton.cpp, src/widgets/orientablepushbutton.h, src/widgets/updatenotificationwidget.cpp, src/widgets/updatenotificationwidget.h, src/utils/monitorpreview.cpp, src/utils/monitorpreview.h | `[{"at": "src/widgets/capture/capturewidget.cpp:55", "has": "CaptureWidget::CaptureWidget"}, {"at": "src/widgets/updatenotificationwidget.cpp:18", "has": "UpdateNotificationWidget::UpdateNotificationWidget"}]` |  |  |  |  |  |
| Capture Launcher | schermata |  | Desktop application | Desktop computer | Dialog letting the user pick Rectangular Region or Full Screen capture, select a monitor, set an optional countdown delay, and prefill region coordinates before starting a capture. | src/widgets/capturelauncher.cpp, src/widgets/capturelauncher.h, src/widgets/capturelauncher.ui | `[{"at": "src/widgets/capturelauncher.ui:14", "has": "<string>Capture Launcher</string>"}, {"at": "src/widgets/capturelauncher.cpp:144", "has": "void CaptureLauncher::startCapture()"}]` |  |  |  |  |  |
| Configuration | schermata |  | Desktop application | Desktop computer | Multi-tab preferences window (General, Interface, Filename Editor, Shortcuts) plus configuration import/export, Windows registry shortcut registration, and the configuration error resolver dialog. | src/config | `[{"at": "src/config/configwindow.cpp:44", "has": "setWindowTitle(tr(\"Configuration\"))"}, {"at": "src/config/configresolver.cpp:13", "has": "setWindowTitle(tr(\"Resolve configuration errors\"))"}]` |  |  |  |  |  |
| Pinned screenshot | schermata |  | Desktop application | Desktop computer | Frameless always-on-top floating screenshot window hosted by the daemon, supporting drag, wheel/pinch zoom, rotation, opacity changes, clipboard copy, and saving to disk. | src/tools/pin/pinwidget.cpp, src/tools/pin/pinwidget.h | `[{"at": "src/tools/pin/pinwidget.cpp:43", "has": "setWindowTitle(\"flameshot-pin\")"}, {"at": "src/tools/pin/pinwidget.cpp:276", "has": "void PinWidget::showContextMenu"}]` |  |  |  |  |  |
| Open With | schermata |  | Desktop application | Desktop computer | Application chooser window that scans installed .desktop or .lnk applications, saves the capture to a temporary PNG, and launches the selected desktop or terminal program. | src/tools/launcher/applauncherwidget.cpp, src/tools/launcher/applauncherwidget.h, src/tools/launcher/launcheritemdelegate.cpp, src/tools/launcher/launcheritemdelegate.h, src/tools/launcher/openwithprogram.cpp, src/tools/launcher/openwithprogram.h, src/tools/launcher/terminallauncher.cpp, src/tools/launcher/terminallauncher.h, src/utils/desktopfileparse.cpp, src/utils/desktopfileparse.h, src/utils/winlnkfileparse.cpp, src/utils/winlnkfileparse.h | `[{"at": "src/tools/launcher/applauncherwidget.cpp:53", "has": "setWindowTitle(tr(\"Open With\"))"}, {"at": "src/tools/launcher/applauncherwidget.cpp:171", "has": "QProcess::startDetached"}]` |  |  |  |  |  |
| Upload image | schermata |  | Desktop application | Desktop computer | Optional (ENABLE_IMGUR) upload confirmation dialog, progress and post-upload result window, and Imgur HTTP client supporting upload, URL copy, browser open, save, and remote deletion. | src/widgets/imguploaddialog.cpp, src/widgets/imguploaddialog.h, src/widgets/imagelabel.cpp, src/widgets/imagelabel.h, src/widgets/loadspinner.cpp, src/widgets/loadspinner.h, src/widgets/notificationwidget.cpp, src/widgets/notificationwidget.h, src/tools/imgupload/imguploadermanager.cpp, src/tools/imgupload/imguploadermanager.h, src/tools/imgupload/storages | `[{"at": "src/tools/imgupload/storages/imguploaderbase.cpp:38", "has": "setWindowTitle(tr(\"Upload image\"))"}, {"at": "src/tools/imgupload/storages/imgur/imguruploader.cpp:88", "has": "https://api.imgur.com/3/image"}]` |  |  |  |  |  |
| Upload History | schermata |  | Desktop application | Desktop computer | Optional (ENABLE_IMGUR) window displaying cached thumbnails of uploaded captures with actions to copy the remote URL, open it in a browser, or delete it from the server and local cache. | src/widgets/uploadhistory.cpp, src/widgets/uploadhistory.h, src/widgets/uploadhistory.ui, src/widgets/uploadlineitem.cpp, src/widgets/uploadlineitem.h, src/widgets/uploadlineitem.ui | `[{"at": "src/widgets/uploadhistory.ui:14", "has": "<string>Upload History</string>"}, {"at": "src/widgets/uploadlineitem.cpp:59", "has": "imgUploaderBase->deleteImage"}]` |  |  |  |  |  |
| About | schermata |  | Desktop application | Desktop computer | Information window displaying Flameshot version, build commit hash, Qt version, OS kernel details, license, and a button to copy system info to the clipboard. | src/widgets/infowindow.cpp, src/widgets/infowindow.h, src/widgets/infowindow.ui | `[{"at": "src/widgets/infowindow.ui:14", "has": "<string>About</string>"}, {"at": "src/widgets/infowindow.cpp:58", "has": "FlameshotDaemon::copyToClipboard"}]` |  |  |  |  |  |
| CLI dispatcher | funzionalità |  | Desktop application |  | Program entry point and custom CLI parser handling daemon launch, translations, single-instance lock, and the gui, screen, full, launcher, and config subcommands. | src/main.cpp, src/cli, src/utils/pathinfo.cpp, src/utils/pathinfo.h, src/utils/globalvalues.cpp, src/utils/globalvalues.h, src/utils/colorutils.cpp, src/utils/colorutils.h | `[{"at": "src/main.cpp:281", "has": "CommandLineParser parser;"}, {"at": "src/main.cpp:430", "has": "parser.AddArgument(guiArgument);"}]` |  |  |  |  |  |
| Capture controller | funzionalità |  | Desktop application |  | Central coordinator that acquires desktop pixmaps (via xdg-desktop-portal, X11, Windows, or macOS), manages global hotkeys and windows, and executes capture export tasks. | src/core/flameshot.cpp, src/core/flameshot.h, src/core/capturerequest.cpp, src/core/capturerequest.h, src/core/qguiappcurrentscreen.cpp, src/core/qguiappcurrentscreen.h, src/core/globalshortcutfilter.cpp, src/core/globalshortcutfilter.h, src/utils/screengrabber.cpp, src/utils/screengrabber.h, src/utils/request.cpp, src/utils/request.h, src/utils/desktopinfo.cpp, src/utils/desktopinfo.h, src/utils/screenshotsaver.cpp, src/utils/screenshotsaver.h, src/utils/filenamehandler.cpp, src/utils/filenamehandler.h, src/utils/strfparse.cpp, src/utils/strfparse.h, src/utils/systemnotification.cpp, src/utils/systemnotification.h, src/utils/abstractlogger.cpp, src/utils/abstractlogger.h | `[{"at": "src/core/flameshot.cpp:446", "has": "void Flameshot::requestCapture"}, {"at": "src/core/flameshot.cpp:475", "has": "void Flameshot::exportCapture"}]` |  |  |  |  |  |
| Annotation tools | funzionalità |  | Desktop application |  | Factory and implementations of drawing, redaction, undo/redo, and export action tools invoked inside the capture overlay. | src/tools/toolfactory.cpp, src/tools/toolfactory.h, src/tools/capturetool.h, src/tools/capturecontext.cpp, src/tools/capturecontext.h, src/tools/abstractactiontool.cpp, src/tools/abstractactiontool.h, src/tools/abstractpathtool.cpp, src/tools/abstractpathtool.h, src/tools/abstracttwopointtool.cpp, src/tools/abstracttwopointtool.h, src/tools/accept, src/tools/arrow, src/tools/circle, src/tools/circlecount, src/tools/copy, src/tools/exit, src/tools/imgupload/imguploadertool.cpp, src/tools/imgupload/imguploadertool.h, src/tools/invert, src/tools/launcher/applaunchertool.cpp, src/tools/launcher/applaunchertool.h, src/tools/line, src/tools/marker, src/tools/move, src/tools/pencil, src/tools/pin/pintool.cpp, src/tools/pin/pintool.h, src/tools/pixelate, src/tools/rectangle, src/tools/redo, src/tools/save, src/tools/selection, src/tools/sizedecrease, src/tools/sizeincrease, src/tools/text, src/tools/undo | `[{"at": "src/tools/toolfactory.cpp:35", "has": "ToolFactory::CreateTool"}, {"at": "src/tools/save/savetool.cpp:42", "has": "void SaveTool::pressed"}]` |  |  |  |  |  |
| Background daemon and IPC | servizio o API |  | Desktop application |  | Single-instance resident daemon hosting the tray icon, persistent clipboard ownership, pinned widgets, 24-hour GitHub update checker, Linux D-Bus org.flameshot.Flameshot service, and macOS/Windows KDSingleApplication IPC. | src/core/flameshotdaemon.cpp, src/core/flameshotdaemon.h, src/core/flameshotdbusadapter.cpp, src/core/flameshotdbusadapter.h, src/core/signaldaemon.cpp, src/core/signaldaemon.h, data/dbus/org.flameshot.Flameshot.xml, data/dbus/org.flameshot.Flameshot.service.in | `[{"at": "src/core/flameshotdaemon.cpp:124", "has": "void FlameshotDaemon::start()"}, {"at": "src/core/flameshotdbusadapter.h:11", "has": "org.flameshot.Flameshot"}]` |  |  |  |  |  |
| Configuration file | filesystem |  | Desktop application |  | flameshot.ini (user config directory or portable app folder) managed through QSettings and watched by QFileSystemWatcher, alongside OS autostart files and Windows registry shortcut keys. | src/utils/confighandler.cpp, src/utils/confighandler.h, src/utils/valuehandler.cpp, src/utils/valuehandler.h, flameshot.example.ini | `[{"at": "src/utils/confighandler.cpp:222", "has": "m_settings(QSettings::IniFormat"}, {"at": "src/utils/confighandler.cpp:234", "has": "QFileSystemWatcher"}]` |  |  |  |  |  |
| Last region cache | filesystem |  | Desktop application |  | Binary QDataStream file region.txt under the OS cache directory persisting the most recently accepted capture selection rectangle. | src/config/cacheutils.cpp, src/config/cacheutils.h | `[{"at": "src/config/cacheutils.cpp:24", "has": "getCachePath() + \"/region.txt\""}, {"at": "src/config/cacheutils.cpp:36", "has": "getCachePath() + \"/region.txt\""}]` |  |  |  |  |  |
| Upload history cache | filesystem |  | Desktop application |  | Local directory of scaled PNG thumbnails ($XDG_CACHE_HOME/flameshot/history/ or %APPDATA%/flameshot/history/) whose filenames encode storage type, delete token, and remote image ID. | src/utils/history.cpp, src/utils/history.h | `[{"at": "src/utils/history.cpp:18", "has": "cachepath + \"/flameshot/history/\""}, {"at": "src/utils/history.cpp:49", "has": "pixmapScaled.save(&file, \"PNG\")"}]` |  |  |  |  |  |
| Saved screenshots folder | filesystem |  | Desktop application |  | User-selected output directory (defaulting to the OS Pictures folder) where captured PNG/JPEG files are saved, plus temporary PNG files written for Open With. | src/utils/screenshotsaver.cpp::saveToFilesystem, src/utils/screenshotsaver.cpp::saveToFilesystemGUI | `[{"at": "src/utils/screenshotsaver.cpp:104", "has": "QFile file{ completePath };"}, {"at": "src/utils/screenshotsaver.cpp:368", "has": "QStandardPaths::PicturesLocation"}]` |  |  |  |  |  |
| CMake build workflow | altro |  | Packaging and CI | Github Actions | CI workflows compiling Flameshot with CMake on Ubuntu and Windows MSVC, running CTest, and verifying C++ formatting with clang-format 11. | .github/workflows/build_cmake.yml, .github/workflows/clang-format.yml | `[{"at": ".github/workflows/build_cmake.yml:78", "has": "cmake --build . --config $BUILD_TYPE"}, {"at": ".github/workflows/clang-format.yml:32", "has": "DoozyX/clang-format-lint-action"}]` |  |  |  |  |  |
| Release packaging workflows | altro |  | Packaging and CI | Github Actions | Packaging workflows and platform manifests building DEB, RPM, AppImage, Flatpak, Snap, macOS DMG, Windows MSI/portable ZIP, Arch, and Nix packages. | .github/workflows/Linux-pack.yml, .github/workflows/MacOS-pack.yml, .github/workflows/Windows-pack.yml, packaging, snapcraft.yaml, PKGBUILD, flake.nix, flake.lock, default.nix, shell.nix | `[{"at": ".github/workflows/Linux-pack.yml:32", "has": "deb-pack:"}, {"at": ".github/workflows/MacOS-pack.yml:121", "has": "ninja create_dmg"}, {"at": ".github/workflows/Windows-pack.yml:137", "has": "cpack -G WIX"}]` |  |  |  |  |  |
| Windows signing pipeline | altro |  | Packaging and CI | AppVeyor | AppVeyor build producing Windows MSI installer and portable executable archives and posting them to SignPath for code signing. | appveyor.yml | `[{"at": "appveyor.yml:15", "has": "Visual Studio 17 2022"}, {"at": "appveyor.yml:35", "has": "app.signpath.io"}]` |  |  |  |  |  |
| Docs deployment workflow | altro |  | Packaging and CI | Github Actions | Workflow installing Doxygen, MkDocs, and MkDoxy, running make build in docs/dev, and pushing the generated site to flameshot-org.github.io gh-pages. | .github/workflows/deploy-dev-docs.yml | `[{"at": ".github/workflows/deploy-dev-docs.yml:32", "has": "make build"}, {"at": ".github/workflows/deploy-dev-docs.yml:74", "has": "git push destination gh-pages"}]` |  |  |  |  |  |
| User | attore | external |  |  | Desktop user taking, annotating, saving, pinning, copying, or uploading screenshots through GUI windows, tray menu, hotkeys, or CLI commands. |  | `[{"at": "src/widgets/trayicon.cpp:112", "has": "tr(\"&Take Screenshot\")"}]` | src/widgets/trayicon.cpp:112, src/main.cpp:287 |  |  |  |  |
| Developer | attore | external |  |  | Contributor building Flameshot from source, running manual shell test scripts, previewing developer docs, or pushing commits and pull requests. |  | `[{"at": "README.md:538", "has": "cmake -S . -B \"$BUILD_DIR\""}]` | README.md:538, tests/action_options.sh:10 |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | User's Linux, macOS, or Windows desktop environment providing monitors, screen capture backends (xdg-desktop-portal, X11, Windows, macOS), clipboard, tray, notifications, global hotkeys, and installed external applications. |  | `[{"at": "src/utils/screengrabber.cpp:61", "has": "org.freedesktop.portal.Desktop"}, {"at": "src/utils/systemnotification.cpp:34", "has": "org.freedesktop.Notifications"}]` | src/utils/screengrabber.cpp:61, src/utils/systemnotification.cpp:34, src/core/flameshotdaemon.cpp:98, src/core/globalshortcutfilter.cpp:13 |  |  |  |  |
| Windows PC | dispositivo | external |  |  | Windows desktop host executing the Win32 console wrapper flameshot-cli.exe and sibling GUI binary flameshot.exe. |  | `[{"at": "src/windows-cli.cpp:7", "has": "#include <windows.h>"}]` | src/CMakeLists.txt:84, src/windows-cli.cpp:7 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser displaying the developer documentation site, uploaded Imgur image or deletion pages, and GitHub release download pages. |  | `[{"at": "docs/dev/Makefile:2", "has": "localhost:8080"}, {"at": "src/widgets/updatenotificationwidget.cpp:97", "has": "QDesktopServices::openUrl"}]` | docs/dev/Makefile:2, src/tools/imgupload/storages/imgur/imguruploader.cpp:105, src/widgets/updatenotificationwidget.cpp:97 |  |  |  |  |
| Imgur | servizio o API | external |  |  | Third-party image host receiving PNG uploads at api.imgur.com/3/image and serving hosted images and deletion pages at imgur.com when built with ENABLE_IMGUR=ON. |  | `[{"at": "src/tools/imgupload/storages/imgur/imguruploader.cpp:88", "has": "https://api.imgur.com/3/image"}, {"at": "src/tools/imgupload/storages/imgur/imguruploader.cpp:106", "has": "https://imgur.com/delete/%1"}]` | src/tools/imgupload/storages/imgur/imguruploader.cpp:88, src/tools/imgupload/storages/imgur/imguruploader.cpp:106, src/tools/imgupload/imguploadermanager.cpp:32 | piattaforma di integrazione | image hosting service | HTTPS REST API upload with Client-ID header and browser deletion URL |  |
| GitHub | servizio o API | external |  |  | Hosts the Flameshot repository, provides the latest-release API checked every 24 hours by the daemon, and serves FetchContent dependencies (KDSingleApplication, QHotkey) and build tools (packpack, linuxdeploy). |  | `[{"at": "CMakeLists.txt:7", "has": "https://api.github.com/repos/flameshot-org/flameshot/releases/latest"}, {"at": "CMakeLists.txt:132", "has": "https://github.com/KDAB/KDSingleApplication.git"}]` | CMakeLists.txt:7, CMakeLists.txt:132, CMakeLists.txt:152, src/core/flameshotdaemon.cpp:238 | provider | release update API and Git dependency/repository host | HTTPS GET to Releases API and Git fetches during CMake and CI builds | github |
| Github Actions | servizio o API | external |  |  | Executes CMake builds, clang-format linting, Linux/macOS/Windows packaging matrices, and developer docs deployment. |  | `[{"at": ".github/workflows/build_cmake.yml:27", "has": "runs-on: ${{ matrix.os }}"}]` | .github/workflows/build_cmake.yml, .github/workflows/Linux-pack.yml, .github/workflows/MacOS-pack.yml, .github/workflows/Windows-pack.yml, .github/workflows/clang-format.yml, .github/workflows/deploy-dev-docs.yml | provider | CI build, packaging, and documentation deployment runner | workflow YAML files triggered by push, pull request, and manual dispatch | github.actions |
| Github Pages | servizio o API | external |  |  | Publishes the compiled MkDocs/MkDoxy developer documentation site at flameshot.org/docs/dev/ from the gh-pages branch. |  | `[{"at": ".github/workflows/deploy-dev-docs.yml:38", "has": "ref: 'gh-pages'"}, {"at": ".github/workflows/deploy-dev-docs.yml:74", "has": "git push destination gh-pages"}]` | .github/workflows/deploy-dev-docs.yml:37, .github/workflows/deploy-dev-docs.yml:74 | provider | static hosting for developer documentation | Git push to gh-pages branch of flameshot-org.github.io | github.pages |
| AppVeyor | servizio o API | external |  |  | Runs Visual Studio 2022 builds for Windows MSI and portable artifacts and invokes the SignPath signing webhook. |  | `[{"at": "appveyor.yml:2", "has": "Visual Studio 2022"}]` | appveyor.yml:1, appveyor.yml:33 | provider | Windows CI build and release artifact runner | appveyor.yml build script and webhook deployment | appveyor |
| SignPath | servizio o API | external |  |  | Receives Windows build artifact notifications from AppVeyor to sign Flameshot Windows installers and executables. |  | `[{"at": "appveyor.yml:35", "has": "https://app.signpath.io/API/v1/"}]` | appveyor.yml:35, README.md:594 | provider | Windows binary code signing service | AppVeyor deployment webhook |  |
| Gitlab | servizio o API | external |  |  | Hosts mattbas/Qt-Color-Widgets fetched at build time by CMake, Nix, and Flatpak. |  | `[{"at": "CMakeLists.txt:44", "has": "https://gitlab.com/mattbas/Qt-Color-Widgets.git"}]` | CMakeLists.txt:44, flake.nix:31, packaging/flatpak/org.flameshot.Flameshot.yml:31 | provider | source host of Qt-Color-Widgets dependency | CMake FetchContent Git clone during build | gitlab |
| Quay | altro | external |  |  | Hosts quay.io/flameshot-org/ci-building container images used to build DEB, RPM, and AppImage packages. |  | `[{"at": ".github/workflows/Linux-pack.yml:27", "has": "quay.io/flameshot-org/ci-building"}]` | .github/workflows/Linux-pack.yml:27, .github/workflows/Linux-pack.yml:312 | provider | container registry for Linux build environments | Docker image pull in Linux packaging workflow | quay |
| Flathub | servizio o API | external |  |  | Supplies org.kde.Sdk and org.kde.Platform runtimes when building the org.flameshot.Flameshot Flatpak bundle. |  | `[{"at": ".github/workflows/Linux-pack.yml:468", "has": "https://flathub.org/repo/flathub.flatpakrepo"}]` | .github/workflows/Linux-pack.yml:468, .github/workflows/Linux-pack.yml:478 | provider | Flatpak runtime and SDK repository | flatpak remote-add and flatpak-builder dependency installation |  |

## 4. Flows

### Interactive screenshot capture and annotation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Tray icon menu, Capture controller, Configuration file, Last region cache, Desktop computer, Capture overlay, Annotation tools, Saved screenshots folder, Background daemon and IPC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tray icon menu | Take Screenshot action or tray icon trigger |
| controllo dell'interfaccia | Capture overlay | interactive region selection, annotation drawing, and save/copy tool buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Last region cache | region.txt updated with the latest selection geometry |
| state change | Saved screenshots folder | annotated screenshot written to disk when Save is selected |
| state change | Desktop computer | screenshot copied to clipboard and desktop notification displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tray icon menu | click on Take Screenshot or tray icon | attiva | src/widgets/trayicon.cpp:68 | startGuiCapture(); |
| 2 | Tray icon menu | Capture controller | graphical capture request | chiama | src/widgets/trayicon.cpp:284 | Flameshot::instance()->gui() |
| 3 | Configuration file | Capture controller | save-last-region preference and validation status | legge | src/core/flameshot.cpp:149 | ConfigHandler().saveLastRegion() |
| 4 | Last region cache | Capture controller | previously captured selection rectangle | legge | src/core/flameshot.cpp:150 | getLastRegion() |
| 5 | Capture controller | Capture overlay | capture request opening full-screen overlay | chiama | src/core/flameshot.cpp:185 | new CaptureWidget(request) |
| 6 | Desktop computer | Capture controller | screen pixmap from xdg-desktop-portal, X11, Windows, or macOS | legge | src/utils/screengrabber.cpp:137 | screenshotInterface.call( |
| 7 | Capture controller | Capture overlay | grabbed desktop screenshot | trasferisce | src/widgets/capture/capturewidget.cpp:125 | grabber.grabEntireDesktop |
| 8 | User | Capture overlay | region selection, annotations, and save or copy command | attiva | src/widgets/capture/capturewidget.cpp:1417 | m_activeTool->pressed(m_context) |
| 9 | Capture overlay | Annotation tools | selected drawing or export action tool | chiama | src/widgets/capture/capturewidget.cpp:1417 | m_activeTool->pressed(m_context) |
| 10 | Annotation tools | Capture overlay | capture-done and close-GUI action requests | attiva | src/tools/save/savetool.cpp:47 | emit requestAction(REQ_CLOSE_GUI); |
| 11 | Capture overlay | Last region cache | final scaled selection rectangle | scrive | src/widgets/capture/capturewidget.cpp:324 | setLastRegion(lastRegion) |
| 12 | Capture overlay | Capture controller | annotated screenshot pixmap, geometry, and export tasks | chiama | src/widgets/capture/capturewidget.cpp:327 | Flameshot::instance()->exportCapture |
| 13 | Capture controller | Saved screenshots folder | encoded screenshot image file | scrive | src/core/flameshot.cpp:501 | saveToFilesystemGUI(capture) |
| 14 | Capture controller | Background daemon and IPC | screenshot pixmap for persistent clipboard hosting | chiama | src/core/flameshot.cpp:508 | FlameshotDaemon::copyToClipboard(capture) |
| 15 | Background daemon and IPC | Desktop computer | clipboard image bytes | scrive | src/core/flameshotdaemon.cpp:343 | saveToClipboard(pixmap) |
| 16 | Capture controller | Desktop computer | desktop notification of saved or copied screenshot | trasferisce | src/utils/systemnotification.cpp:100 | asyncCallWithArgumentList(QStringLiteral("Notify") |

### CLI screenshot capture

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, CLI dispatcher, Capture controller, Desktop computer, Saved screenshots folder, Background daemon and IPC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI dispatcher | flameshot full or flameshot screen invocation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Saved screenshots folder | PNG/JPEG file written to disk when --path or default save is active |
| state change | Desktop computer | captured image placed on clipboard via the daemon |
| returned value | User | raw PNG image printed to stdout when --raw is requested |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | CLI dispatcher | flameshot full or screen subcommand with flags | attiva | src/main.cpp:544 | parser.isSet(fullArgument) |
| 2 | CLI dispatcher | Capture controller | CaptureRequest with delay, screen index, and export tasks | chiama | src/main.cpp:69 | flameshot->requestCapture(req) |
| 3 | Desktop computer | Capture controller | full-desktop or single-monitor screenshot pixmap | legge | src/core/flameshot.cpp:270 | ScreenGrabber().grabFullDesktop(ok) |
| 4 | Capture controller | Saved screenshots folder | screenshot saved to --path destination | scrive | src/core/flameshot.cpp:503 | saveToFilesystem(capture, path) |
| 5 | Capture controller | Background daemon and IPC | serialized pixmap sent over D-Bus or KDSingleApplication | chiama | src/core/flameshotdaemon.cpp:177 | attachScreenshotToClipboard |
| 6 | Background daemon and IPC | Desktop computer | clipboard image retained after CLI process exits | scrive | src/core/flameshotdaemon.cpp:343 | saveToClipboard(pixmap) |
| 7 | Capture controller | User | raw PNG bytes on stdout | trasferisce | src/core/flameshot.cpp:494 | file.write(byteArray) |

### Windows CLI console forwarding

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | User, Windows CLI wrapper, CLI dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Windows CLI wrapper | flameshot-cli.exe invocation in a Windows terminal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | User | relayed stdout/stderr output and exit code from flameshot.exe |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Windows CLI wrapper | flameshot-cli.exe command-line arguments | attiva | src/windows-cli.cpp:149 | int wmain(int argc, wchar_t* argv[]) |
| 2 | Windows CLI wrapper | CLI dispatcher | CreateProcessW launch of sibling flameshot.exe with quoted args | chiama | src/windows-cli.cpp:92 | CreateProcessW( |
| 3 | CLI dispatcher | Windows CLI wrapper | piped stdout/stderr stream and exit code | trasferisce | src/windows-cli.cpp:124 | ReadFile(readEnd |
| 4 | Windows CLI wrapper | User | UTF-8 console text and child exit status | trasferisce | src/windows-cli.cpp:125 | std::cout.write(buffer, n) |

### Delayed capture from Capture Launcher

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tray icon menu, Capture controller, Capture Launcher, Last region cache, Capture overlay, Saved screenshots folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tray icon menu | Open Launcher menu item |
| controllo dell'interfaccia | Capture Launcher | Take new screenshot button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Capture overlay | interactive capture overlay opened after countdown in Rectangular Region mode |
| state change | Saved screenshots folder | full-screen screenshot saved via file dialog in Full Screen mode |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tray icon menu | click on Open Launcher | attiva | src/widgets/trayicon.cpp:133 | tr("&Open Launcher") |
| 2 | Tray icon menu | Capture controller | launcher open request | chiama | src/widgets/trayicon.cpp:137 | &Flameshot::launcher |
| 3 | Capture controller | Capture Launcher | window creation and display | chiama | src/core/flameshot.cpp:286 | new CaptureLauncher() |
| 4 | Last region cache | Capture Launcher | last region X, Y, width, and height | legge | src/widgets/capturelauncher.cpp:186 | getLastRegion() |
| 5 | User | Capture Launcher | capture mode, monitor, delay seconds, region, and Launch click | attiva | src/widgets/capturelauncher.cpp:97 | &CaptureLauncher::startCapture |
| 6 | Capture Launcher | Capture controller | delayed CaptureRequest | chiama | src/widgets/capturelauncher.cpp:181 | Flameshot::instance()->requestCapture(req) |
| 7 | Capture controller | Capture overlay | graphical capture start after delay | chiama | src/core/flameshot.cpp:466 | gui(request) |
| 8 | Capture controller | Capture Launcher | captured full-screen pixmap via captureTaken signal | trasferisce | src/widgets/capturelauncher.cpp:196 | &Flameshot::captureTaken |
| 9 | Capture Launcher | Saved screenshots folder | save dialog for full-screen launcher capture | scrive | src/widgets/capturelauncher.cpp:233 | saveToFilesystemGUI(screenshot) |

### Screenshot pinning to the desktop

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Capture overlay, Annotation tools, Capture controller, Background daemon and IPC, Pinned screenshot, Desktop computer, Saved screenshots folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Capture overlay | Pin Tool button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Desktop computer | floating always-on-top pinned screenshot window displayed on desktop |
| state change | Saved screenshots folder | pinned image saved to disk when Save to file is chosen from context menu |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Capture overlay | click on Pin Tool | attiva | src/tools/pin/pintool.cpp:24 | tr("Pin Tool") |
| 2 | Capture overlay | Annotation tools | pin action request adding CaptureRequest::PIN | chiama | src/tools/pin/pintool.cpp:46 | context.request.addTask(CaptureRequest::PIN) |
| 3 | Annotation tools | Capture overlay | capture-done and close-GUI signal triggering export | attiva | src/tools/pin/pintool.cpp:47 | emit requestAction(REQ_CLOSE_GUI); |
| 4 | Capture overlay | Capture controller | captured pixmap, geometry, and PIN export task | chiama | src/widgets/capture/capturewidget.cpp:327 | Flameshot::instance()->exportCapture |
| 5 | Capture controller | Background daemon and IPC | pixmap, geometry, and DPR via D-Bus or KDSingleApplication | chiama | src/core/flameshot.cpp:512 | FlameshotDaemon::createPin(capture, selection) |
| 6 | Background daemon and IPC | Pinned screenshot | PinWidget instantiation hosted by the daemon | chiama | src/core/flameshotdaemon.cpp:324 | new PinWidget(pixmap, geometry) |
| 7 | Pinned screenshot | Desktop computer | always-on-top floating image window and optional clipboard copy | trasferisce | src/tools/pin/pinwidget.cpp:328 | saveToClipboard(m_pixmap) |
| 8 | Pinned screenshot | Saved screenshots folder | pinned screenshot saved via context menu | scrive | src/tools/pin/pinwidget.cpp:333 | saveToFilesystemGUI(m_pixmap) |

### Opening capture in another application

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Capture overlay, Annotation tools, Open With, Desktop computer, Saved screenshots folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Capture overlay | App Launcher tool button |
| controllo dell'interfaccia | Open With | application list item click or Return key |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Saved screenshots folder | temporary PNG written in system temp folder |
| state change | Desktop computer | selected external desktop application launched with screenshot path |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Capture overlay | click on App Launcher (Ctrl+O) | attiva | src/tools/launcher/applaunchertool.cpp:23 | tr("App Launcher") |
| 2 | Capture overlay | Annotation tools | selected screenshot pixmap | chiama | src/tools/launcher/applaunchertool.cpp:46 | void AppLauncher::pressed |
| 3 | Annotation tools | Open With | captured pixmap for external app picker | chiama | src/tools/launcher/applaunchertool.cpp:38 | new AppLauncherWidget(capture) |
| 4 | Desktop computer | Open With | installed .desktop or Windows Start Menu .lnk entries | legge | src/tools/launcher/applauncherwidget.cpp:74 | m_parser.processDirectory |
| 5 | User | Open With | application selection and terminal option | attiva | src/tools/launcher/applauncherwidget.cpp:301 | &AppLauncherWidget::launch |
| 6 | Open With | Saved screenshots folder | temporary PNG capture in QDir::tempPath() | scrive | src/tools/launcher/applauncherwidget.cpp:127 | m_pixmap.save(m_tempFile->fileName()) |
| 7 | Open With | Desktop computer | detached external process or terminal command with temp PNG path | chiama | src/tools/launcher/applauncherwidget.cpp:171 | QProcess::startDetached |

### Screenshot upload to Imgur

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Capture overlay, Annotation tools, Capture controller, Upload image, Configuration file, Imgur, Upload history cache, Background daemon and IPC, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Capture overlay | Image Uploader tool button (when compiled with ENABLE_IMGUR=ON) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Imgur | screenshot image stored on Imgur |
| state change | Upload history cache | thumbnail and delete token persisted in local history folder |
| state change | Desktop computer | uploaded image URL copied to clipboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Capture overlay | click on Image Uploader | attiva | src/tools/imgupload/imguploadertool.cpp:23 | tr("Image Uploader") |
| 2 | Capture overlay | Annotation tools | upload task request adding CaptureRequest::UPLOAD | chiama | src/tools/imgupload/imguploadertool.cpp:45 | context.request.addTask(CaptureRequest::UPLOAD) |
| 3 | Annotation tools | Capture overlay | capture-done and close-GUI signal triggering upload export | attiva | src/tools/imgupload/imguploadertool.cpp:46 | emit requestAction(REQ_CLOSE_GUI); |
| 4 | Capture overlay | Capture controller | annotated screenshot with UPLOAD task | chiama | src/widgets/capture/capturewidget.cpp:327 | Flameshot::instance()->exportCapture |
| 5 | Capture controller | Upload image | confirmation dialog and ImgurUploader creation | chiama | src/core/flameshot.cpp:528 | ImgUploaderManager().uploader(capture) |
| 6 | Configuration file | Upload image | upload client ID and confirmation preference | legge | src/tools/imgupload/storages/imgur/imguruploader.cpp:95 | ConfigHandler().uploadClientSecret() |
| 7 | Upload image | Imgur | PNG image payload and Client-ID header via HTTPS POST | chiama | src/tools/imgupload/storages/imgur/imguruploader.cpp:98 | m_NetworkAM->post(request, byteArray) |
| 8 | Imgur | Upload image | JSON response with hosted image link and deletehash | trasferisce | src/tools/imgupload/storages/imgur/imguruploader.cpp:40 | data[QStringLiteral("link")] |
| 9 | Upload image | Upload history cache | scaled PNG preview packed with storage type and deletehash | scrive | src/tools/imgupload/storages/imgur/imguruploader.cpp:55 | history.save(pixmap(), m_currentImageName) |
| 10 | Upload image | Capture controller | uploadOk signal with hosted image URL | attiva | src/tools/imgupload/storages/imgur/imguruploader.cpp:57 | emit uploadOk(imageURL()); |
| 11 | Capture controller | Background daemon and IPC | uploaded image URL to copy | chiama | src/core/flameshot.cpp:537 | FlameshotDaemon::copyToClipboard( |
| 12 | Background daemon and IPC | Desktop computer | hosted image URL on clipboard | scrive | src/core/flameshotdaemon.cpp:384 | clipboard->setText(text) |

### Upload history review and deletion

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Tray icon menu, Capture controller, Upload History, Upload history cache, Upload image, Browser, Imgur |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tray icon menu | Latest Uploads action |
| controllo dell'interfaccia | Upload History | Delete image or Open in browser button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Upload history cache | cached thumbnail deleted from local disk |
| shown value | Imgur | Imgur deletion page opened in user's browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tray icon menu | click on Latest Uploads | attiva | src/widgets/trayicon.cpp:181 | tr("&Latest Uploads") |
| 2 | Tray icon menu | Capture controller | upload history window request | chiama | src/widgets/trayicon.cpp:185 | &Flameshot::history |
| 3 | Capture controller | Upload History | history window creation and load | chiama | src/core/flameshot.cpp:331 | historyWidget->loadHistory() |
| 4 | Upload history cache | Upload History | cached PNG thumbnails and unpacked delete tokens | legge | src/widgets/uploadhistory.cpp:46 | history.history() |
| 5 | User | Upload History | click on Open in browser or Delete image | attiva | src/widgets/uploadlineitem.cpp:45 | connect(ui->deleteImage |
| 6 | Upload History | Upload image | delete request with image filename and deletehash | chiama | src/widgets/uploadlineitem.cpp:59 | imgUploaderBase->deleteImage |
| 7 | Upload image | Browser | Imgur deletion URL opened via QDesktopServices | chiama | src/tools/imgupload/storages/imgur/imguruploader.cpp:105 | QDesktopServices::openUrl( |
| 8 | Browser | Imgur | navigation to https://imgur.com/delete/<token> | chiama | src/tools/imgupload/storages/imgur/imguruploader.cpp:106 | https://imgur.com/delete/%1 |
| 9 | Upload History | Upload history cache | removal of local thumbnail file | scrive | src/widgets/uploadlineitem.cpp:61 | removeCacheFile(fullFileName) |

### Application configuration and import-export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Tray icon menu, Capture controller, Configuration, Configuration file, Background daemon and IPC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tray icon menu | Configuration menu item |
| controllo dell'interfaccia | Configuration | settings controls, Import, Export, or Reset buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Configuration file | flameshot.ini and OS startup/shortcut settings updated |
| state change | Background daemon and IPC | tray icon visibility and idle-exit mode reloaded live |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tray icon menu | click on Configuration | attiva | src/widgets/trayicon.cpp:138 | tr("&Configuration") |
| 2 | Tray icon menu | Capture controller | configuration window request | chiama | src/widgets/trayicon.cpp:142 | &Flameshot::config |
| 3 | Capture controller | Configuration | ConfigWindow open | chiama | src/core/flameshot.cpp:301 | new ConfigWindow() |
| 4 | Configuration file | Configuration | current preferences, buttons, filename pattern, and shortcuts | legge | src/config/configwindow.cpp:132 | ConfigHandler().hasError() |
| 5 | User | Configuration | edited settings, shortcuts, or import/export file selection | attiva | src/config/generalconf.cpp:195 | void GeneralConf::importConfiguration() |
| 6 | Configuration | Configuration file | updated flameshot.ini, autostart entry, or Windows registry settings | scrive | src/config/generalconf.cpp:216 | config.write(encoder(text)) |
| 7 | Configuration file | Background daemon and IPC | fileChanged notification updating tray icon and daemon persistence | attiva | src/core/flameshotdaemon.cpp:109 | &ConfigHandler::fileChanged |

### Configuration error resolution

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, tecnico |
| nodes | User, Capture controller, Configuration file, Configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Capture controller | pre-capture and pre-config validation in resolveAnyConfigErrors |
| controllo dell'interfaccia | Configuration | Reset, Remove, or Resolve all button in ConfigResolver |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Configuration file | corrupt or obsolete settings cleaned from flameshot.ini |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Capture controller | attempt to capture or open settings with invalid flameshot.ini | attiva | src/core/flameshot.cpp:142 | resolveAnyConfigErrors() |
| 2 | Configuration file | Capture controller | unrecognized or semantically invalid configuration keys | legge | src/core/flameshot.cpp:421 | checkUnrecognizedSettings() |
| 3 | Capture controller | Configuration | modal ConfigResolver error resolution dialog | chiama | src/core/flameshot.cpp:423 | new ConfigResolver() |
| 4 | User | Configuration | click on Reset, Remove, or Resolve all | attiva | src/config/configresolver.cpp:111 | tr("Resolve all") |
| 5 | Configuration | Configuration file | reset of invalid values and removal of unknown keys | scrive | src/config/configresolver.cpp:116 | ConfigHandler().resetValue(key) |

### About window display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tray icon menu, Capture controller, About, Background daemon and IPC, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tray icon menu | About action |
| controllo dell'interfaccia | About | Copy Info button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | About | version, Qt build info, and OS kernel details displayed |
| state change | Desktop computer | diagnostic version string copied to clipboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tray icon menu | click on About | attiva | src/widgets/trayicon.cpp:143 | tr("&About") |
| 2 | Tray icon menu | Capture controller | info window open request | chiama | src/widgets/trayicon.cpp:147 | &Flameshot::info |
| 3 | Capture controller | About | InfoWindow display with version and OS info | chiama | src/core/flameshot.cpp:318 | new InfoWindow() |
| 4 | User | About | click on Copy Info | attiva | src/widgets/infowindow.cpp:25 | &InfoWindow::copyInfo |
| 5 | About | Background daemon and IPC | version and OS kernel string | chiama | src/widgets/infowindow.cpp:58 | FlameshotDaemon::copyToClipboard |
| 6 | Background daemon and IPC | Desktop computer | system version text on clipboard | scrive | src/core/flameshotdaemon.cpp:384 | clipboard->setText(text) |

### Background daemon startup and IPC registration

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | User, CLI dispatcher, Background daemon and IPC, Configuration file, Tray icon menu, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | CLI dispatcher | flameshot launched without CLI arguments (manually, at OS login, or via D-Bus activation) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Tray icon menu | Flameshot icon visible in desktop system tray |
| state change | Desktop computer | org.flameshot.Flameshot D-Bus service or KDSingleApplication IPC endpoint listening |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | CLI dispatcher | launch of flameshot with no arguments | attiva | src/main.cpp:229 | if (argc == 1) |
| 2 | CLI dispatcher | Background daemon and IPC | single-instance lock and daemon start | chiama | src/main.cpp:249 | FlameshotDaemon::start(); |
| 3 | Configuration file | Background daemon and IPC | disabledTrayIcon and autoCloseIdleDaemon settings | legge | src/core/flameshotdaemon.cpp:107 | ConfigHandler().autoCloseIdleDaemon() |
| 4 | Background daemon and IPC | Tray icon menu | tray icon creation when enabled | chiama | src/core/flameshotdaemon.cpp:403 | m_trayIcon = new TrayIcon() |
| 5 | Background daemon and IPC | Desktop computer | registration of D-Bus service org.flameshot.Flameshot, Unix signal handlers, and Windows global hotkeys | chiama | src/main.cpp:270 | dbus.registerService(QStringLiteral("org.flameshot.Flameshot")) |

### Scheduled version update check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Configuration file, Background daemon and IPC, GitHub, Tray icon menu, Capture overlay, User, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Background daemon and IPC | startup check and repeating 24-hour QTimer::singleShot |
| controllo dell'interfaccia | Capture overlay | Update or Ignore button in UpdateNotificationWidget |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Tray icon menu | Download version action added when a newer release exists |
| state change | Configuration file | ignoreUpdateToVersion persisted if user clicks Ignore |
| shown value | Browser | GitHub release page opened if user clicks Update |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Configuration file | Background daemon and IPC | checkForUpdates and ignoreUpdateToVersion settings | legge | src/core/flameshotdaemon.cpp:118 | ConfigHandler().checkForUpdates() |
| 2 | Background daemon and IPC | GitHub | HTTPS GET to latest releases API at startup and every 24 hours | chiama | src/core/flameshotdaemon.cpp:246 | m_networkCheckUpdates->get(requestCheckUpdates) |
| 3 | GitHub | Background daemon and IPC | latest release tag_name and html_url JSON | trasferisce | src/core/flameshotdaemon.cpp:424 | json["tag_name"] |
| 4 | Background daemon and IPC | Tray icon menu | newVersionAvailable signal showing download menu item | attiva | src/core/flameshotdaemon.cpp:429 | emit newVersionAvailable(appLatestVersion) |
| 5 | Background daemon and IPC | Capture overlay | in-overlay update notification banner | chiama | src/core/flameshotdaemon.cpp:230 | widget->showAppUpdateNotification |
| 6 | User | Capture overlay | click on Update or Ignore button | attiva | src/widgets/updatenotificationwidget.cpp:145 | tr("Update") |
| 7 | Capture overlay | Configuration file | ignored version tag stored on Ignore click | scrive | src/widgets/updatenotificationwidget.cpp:82 | setIgnoreUpdateToVersion |
| 8 | Capture overlay | Browser | GitHub release URL opened on Update click | chiama | src/widgets/updatenotificationwidget.cpp:97 | QDesktopServices::openUrl(QUrl(url)) |

### Continuous build and format verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, CMake build workflow, Gitlab, Desktop application, Windows CLI wrapper |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push or pull request on master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Desktop application | Linux and Windows build status and clang-format check result |
| returned value | Windows CLI wrapper | Windows flameshot-cli compilation status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | commit push or pull request | scrive | .github/workflows/build_cmake.yml:4 | push: |
| 2 | GitHub | Github Actions | workflow trigger for CMake build and clang-format lint | attiva | .github/workflows/build_cmake.yml:10 | pull_request: |
| 3 | Github Actions | CMake build workflow | Ubuntu 24.04 and Windows 2022 runner jobs | chiama | .github/workflows/build_cmake.yml:30 | ubuntu-24.04 |
| 4 | Gitlab | CMake build workflow | Qt-Color-Widgets sources fetched via CMake FetchContent | legge | CMakeLists.txt:44 | https://gitlab.com/mattbas/Qt-Color-Widgets.git |
| 5 | GitHub | CMake build workflow | KDSingleApplication and QHotkey sources fetched via CMake FetchContent | legge | CMakeLists.txt:132 | https://github.com/KDAB/KDSingleApplication.git |
| 6 | CMake build workflow | Desktop application | CMake configure, build, ctest, and clang-format check | usa | .github/workflows/build_cmake.yml:78 | cmake --build . --config $BUILD_TYPE |
| 7 | CMake build workflow | Windows CLI wrapper | MSVC compilation of flameshot-cli.exe on Windows runner | usa | .github/workflows/build_cmake.yml:129 | cmake --build . --config $env:BUILD_TYPE |

### Multi-platform release packaging and Windows signing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, Release packaging workflows, Quay, Flathub, Desktop application, AppVeyor, Windows signing pipeline, SignPath |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push, pull request, or workflow_dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Desktop application | platform installer artifacts and SHA-256 checksums uploaded |
| state change | SignPath | Windows binaries queued for SignPath code signing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | push to master or manual workflow dispatch | scrive | .github/workflows/Linux-pack.yml:4 | push: |
| 2 | GitHub | Github Actions | Linux, macOS, and Windows packaging triggers | attiva | .github/workflows/MacOS-pack.yml:19 | workflow_dispatch: |
| 3 | Github Actions | Release packaging workflows | packaging matrix jobs for DEB, RPM, AppImage, Flatpak, Snap, DMG, MSI, and ZIP | chiama | .github/workflows/Linux-pack.yml:32 | deb-pack: |
| 4 | Quay | Release packaging workflows | ci-building Linux container images | legge | .github/workflows/Linux-pack.yml:27 | quay.io/flameshot-org/ci-building |
| 5 | Flathub | Release packaging workflows | org.kde.Sdk and org.kde.Platform Flatpak runtimes | legge | .github/workflows/Linux-pack.yml:469 | org.kde.Sdk//6.9 |
| 6 | Release packaging workflows | Desktop application | compilation and installer bundling with SHA-256 checksums | usa | .github/workflows/Windows-pack.yml:137 | cpack -G WIX |
| 7 | GitHub | AppVeyor | repository build trigger | attiva | appveyor.yml:1 | image: |
| 8 | AppVeyor | Windows signing pipeline | Visual Studio 2022 MSI and portable build script | chiama | appveyor.yml:16 | cmake --build C:\projects\source\build |
| 9 | Windows signing pipeline | SignPath | artifact.zip signing webhook request | chiama | appveyor.yml:35 | app.signpath.io |

### Developer documentation build and publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, Docs deployment workflow, Desktop application, Developer documentation, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to master or docs changing src/** or docs/dev/** |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Pages | published developer docs updated on flameshot-org.github.io gh-pages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | push touching src/** or docs/dev/** | scrive | .github/workflows/deploy-dev-docs.yml:7 | 'src/**' |
| 2 | GitHub | Github Actions | deploy-dev-docs workflow trigger | attiva | .github/workflows/deploy-dev-docs.yml:4 | push: |
| 3 | Github Actions | Docs deployment workflow | Ubuntu runner installing doxygen, mkdocs, mkdocs-material, and mkdoxy | chiama | .github/workflows/deploy-dev-docs.yml:32 | make build |
| 4 | Desktop application | Developer documentation | C++ headers and sources parsed by Doxygen/MkDoxy | legge | docs/dev/mkdocs.yml:21 | src-dirs: ../../src/ |
| 5 | Docs deployment workflow | Developer documentation | MkDocs HTML generation and post-process.sh cleanup | usa | docs/dev/Makefile:4 | mkdocs build |
| 6 | Docs deployment workflow | Github Pages | git push of generated docs/dev HTML to gh-pages branch | scrive | .github/workflows/deploy-dev-docs.yml:74 | git push destination gh-pages |

### Manual CLI capture verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Manual shell tests, CLI dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Manual shell tests | sh tests/action_options.sh or sh tests/path_option.sh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CLI dispatcher | captures saved, pinned, copied, or piped for visual inspection |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Manual shell tests | manual execution of tests/action_options.sh or tests/path_option.sh | attiva | tests/action_options.sh:28 | FLAMESHOT="$1" |
| 2 | Manual shell tests | CLI dispatcher | sequential flameshot full, screen, and gui invocations | chiama | tests/action_options.sh:34 | command "$FLAMESHOT" "$@" --raw |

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
| cmake-target | . | CMakeLists.txt |
| cmake-target | src | src/CMakeLists.txt |
| make-target | docs/dev | docs/dev/Makefile |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| flameshot | module | app | desktop | yes | . | cmake | CMakeLists.txt |  | c++, cmake, xml, shell, fish, nix, makefile, rpm-spec | `[{"tool": "cmake", "version": "3.22", "declared_in": "CMakeLists.txt:1"}, {"tool": "cmake", "version": ">= 3.22~", "declared_in": "packaging/debian/control:6"}, {"tool": "c++", "version": "20", "declared_in": "CMakeLists.txt:106"}, {"tool": "qt", "version": "6", "declared_in": "CMakeLists.txt:20"}, {"tool": "qt", "version": "6.9.3", "declared_in": ".github/workflows/build_cmake.yml:99"}, {"tool": "qt", "version": "6.9.3", "declared_in": ".github/workflows/Windows-pack.yml:39"}, {"tool": "qt", "version": "6.9.3", "declared_in": "appveyor.yml:6"}, {"tool": "qt", "version": ">= 6.2.4~", "declared_in": "packaging/debian/control:8"}, {"tool": "qt", "version": ">= 6.2.4", "declared_in": "packaging/rpm/flameshot.spec:27"}, {"tool": "clang-format", "version": "11", "declared_in": ".github/workflows/clang-format.yml:36"}]` | c++20, cmake, ctest, qt6, qt-core, qt-gui, qt-widgets, qt-network, qt-svg, qt-dbus, qt-linguist, kf6-guiaddons, qt-color-widgets, kdsingleapplication, qhotkey, openssl, xdg-desktop-portal, dbus, wayland, x11, win32, coregraphics, ninja, vcpkg, ccache, cpack, wix, nix, direnv, flatpak, snapcraft, appimage, debian, rpm, docker, github.actions, appveyor, signpath, clang-format, clang-tidy, cppcheck | `{"command": "flameshot", "declared_in": "data/desktopEntry/package/org.flameshot.Flameshot.desktop:40", "port": null}` | `{"command": "sh tests/action_options.sh", "declared_in": "tests/action_options.sh:1", "runner": "sh", "source": "project"}` | Flameshot, a Qt desktop screenshot and annotation application with a tray daemon and command line subcommands. |
| flameshot-cli | module | cli |  | yes | src | cmake | src/CMakeLists.txt |  | c++, cmake | `[{"tool": "cmake", "version": "3.22", "declared_in": "CMakeLists.txt:1"}]` | c++, cmake, win32, msvc | `{"command": "flameshot-cli.exe", "declared_in": "README.md:165", "port": null}` |  | Windows console wrapper around flameshot.exe that runs its command line and prints its output to the console. |
|  | support | docs |  | no | docs/dev | make | docs/dev/Makefile |  | makefile, shell, markdown |  | make, python, pip, mkdocs, mkdocs-material, mkdoxy, doxygen, bash, github.actions, github-pages | `{"command": "make serve", "declared_in": "docs/dev/Makefile:1", "port": 8080}` |  | MkDocs and Doxygen developer documentation site of Flameshot. |

## 7. Edges between modules

| kind | from | to | at | note | via |
| --- | --- | --- | --- | --- | --- |
| launches | flameshot-cli | flameshot | src/windows-cli.cpp:92 | Windows console wrapper launches sibling flameshot.exe via CreateProcessW and relays stdout/stderr and exit code. | process_spawn |
| docs | docs/dev | flameshot | docs/dev/mkdocs.yml:21 | MkDoxy reads C++ headers and sources from ../../src/ to generate API documentation pages. | docs_source |

## 8. External services and projects

| name | type | declared_in | url | used_by | registry |
| --- | --- | --- | --- | --- | --- |
| Imgur | servizio o API | src/tools/imgupload/storages/imgur/imguruploader.cpp:88, src/tools/imgupload/storages/imgur/imguruploader.cpp:106, src/tools/imgupload/imguploadermanager.cpp:32 | https://api.imgur.com/3/image | src/tools/imgupload/storages/imgur/imguruploader.cpp::ImgurUploader::upload, src/tools/imgupload/storages/imgur/imguruploader.cpp::ImgurUploader::handleReply, src/tools/imgupload/storages/imgur/imguruploader.cpp::ImgurUploader::deleteImage |  |
|  | servizio o API | CMakeLists.txt:7, CMakeLists.txt:132, CMakeLists.txt:152, src/CMakeLists.txt:303 | https://api.github.com/repos/flameshot-org/flameshot/releases/latest | src/core/flameshotdaemon.cpp::FlameshotDaemon::getLatestAvailableVersion, src/core/flameshotdaemon.cpp::FlameshotDaemon::handleReplyCheckUpdates | github |
|  | servizio o API | CMakeLists.txt:44, flake.nix:31, packaging/flatpak/org.flameshot.Flameshot.yml:31 | https://gitlab.com/mattbas/Qt-Color-Widgets.git | CMakeLists.txt, flake.nix | gitlab |
|  | servizio o API | .github/workflows/build_cmake.yml, .github/workflows/Linux-pack.yml, .github/workflows/MacOS-pack.yml, .github/workflows/Windows-pack.yml, .github/workflows/clang-format.yml, .github/workflows/deploy-dev-docs.yml |  |  | github.actions |
|  | servizio o API | .github/workflows/deploy-dev-docs.yml:37, docs/dev/mkdocs.yml:2 | https://flameshot.org/docs/dev/ | .github/workflows/deploy-dev-docs.yml | github.pages |
|  | servizio o API | appveyor.yml:1 |  | appveyor.yml | appveyor |
| SignPath | servizio o API | appveyor.yml:35, README.md:594 | https://app.signpath.io | appveyor.yml |  |
|  | altro | .github/workflows/Linux-pack.yml:27, .github/workflows/Linux-pack.yml:312 | quay.io/flameshot-org/ci-building | .github/workflows/Linux-pack.yml | quay |
| Flathub | servizio o API | .github/workflows/Linux-pack.yml:468 | https://flathub.org/repo/flathub.flatpakrepo | .github/workflows/Linux-pack.yml |  |
| xdg-desktop-portal Screenshot | servizio o API | src/utils/screengrabber.cpp:61, src/utils/request.h:31 |  | src/utils/screengrabber.cpp::ScreenGrabber::freeDesktopPortal |  |
| FreeDesktop Notifications | servizio o API | src/utils/systemnotification.cpp:34, data/dbus/org.freedesktop.Notifications.xml:4 |  | src/utils/systemnotification.cpp::SystemNotification::sendMessage |  |

## 9. Entry points

### route

None.

### main

| module | symbol | at |
| --- | --- | --- |
| flameshot | src/main.cpp::main | src/main.cpp:215 |
| flameshot-cli | src/windows-cli.cpp::wmain | src/windows-cli.cpp:149 |

### cli

| module | command | role | handler | at |
| --- | --- | --- | --- | --- |
| flameshot | flameshot | daemon launch with tray icon and D-Bus / KDSingleApplication IPC | src/main.cpp::main | src/main.cpp:229 |
| flameshot | flameshot gui | manual interactive screenshot capture in GUI overlay | src/core/flameshot.cpp::Flameshot::gui | src/main.cpp:482 |
| flameshot | flameshot screen | capture specified monitor or cursor monitor | src/core/flameshot.cpp::Flameshot::screen | src/main.cpp:574 |
| flameshot | flameshot full | capture all monitors at once | src/core/flameshot.cpp::Flameshot::full | src/main.cpp:544 |
| flameshot | flameshot launcher | open Capture Launcher dialog | src/core/flameshot.cpp::Flameshot::launcher | src/main.cpp:477 |
| flameshot | flameshot config | open Configuration window or update/validate settings via CLI flags | src/core/flameshot.cpp::Flameshot::config | src/main.cpp:632 |
| flameshot-cli | flameshot-cli | Windows console wrapper forwarding arguments and stdout/stderr to flameshot.exe | src/windows-cli.cpp::CallFlameshot | src/windows-cli.cpp:149 |

### ipc

| module | method | declared_in | transport | handler | at |
| --- | --- | --- | --- | --- | --- |
| flameshot | captureScreen | data/dbus/org.flameshot.Flameshot.xml:10 | D-Bus (org.flameshot.Flameshot) | src/core/flameshotdbusadapter.cpp::FlameshotDBusAdapter::captureScreen | src/core/flameshotdbusadapter.cpp:14 |
| flameshot | attachPin | data/dbus/org.flameshot.Flameshot.xml:19 | D-Bus (org.flameshot.Flameshot) and KDSingleApplication | src/core/flameshotdbusadapter.cpp::FlameshotDBusAdapter::attachPin | src/core/flameshotdbusadapter.cpp:30 |
| flameshot | attachScreenshotToClipboard | data/dbus/org.flameshot.Flameshot.xml:30 | D-Bus (org.flameshot.Flameshot) and KDSingleApplication | src/core/flameshotdbusadapter.cpp::FlameshotDBusAdapter::attachScreenshotToClipboard | src/core/flameshotdbusadapter.cpp:19 |
| flameshot | attachTextToClipboard | data/dbus/org.flameshot.Flameshot.xml:42 | D-Bus (org.flameshot.Flameshot) and KDSingleApplication | src/core/flameshotdbusadapter.cpp::FlameshotDBusAdapter::attachTextToClipboard | src/core/flameshotdbusadapter.cpp:24 |
| flameshot | messageReceivedFromSecondaryInstance |  | KDSingleApplication (macOS and Windows) | src/core/flameshotdaemon.cpp::FlameshotDaemon::messageReceivedFromSecondaryInstance | src/core/flameshotdaemon.cpp:482 |

### screen

| name | module | title | at | template |
| --- | --- | --- | --- | --- |
| TrayIcon | flameshot | Flameshot | src/widgets/trayicon.cpp:21 |  |
| CaptureWidget | flameshot | Capture overlay | src/widgets/capture/capturewidget.cpp:55 |  |
| CaptureLauncher | flameshot | Capture Launcher | src/widgets/capturelauncher.cpp:19 | src/widgets/capturelauncher.ui |
| ConfigWindow | flameshot | Configuration | src/config/configwindow.cpp:28 |  |
| ConfigResolver | flameshot | Resolve configuration errors | src/config/configresolver.cpp:10 |  |
| ConfigErrorDetails | flameshot | Configuration errors | src/config/configerrordetails.cpp:10 |  |
| MonitorPreview | flameshot | Monitor selection preview | src/utils/monitorpreview.cpp:13 |  |
| PinWidget | flameshot | flameshot-pin | src/tools/pin/pinwidget.cpp:28 |  |
| AppLauncherWidget | flameshot | Open With | src/tools/launcher/applauncherwidget.cpp:47 |  |
| ImgUploadDialog | flameshot | Upload Confirmation | src/widgets/imguploaddialog.cpp:13 |  |
| ImgUploaderBase | flameshot | Upload image | src/tools/imgupload/storages/imguploaderbase.cpp:34 |  |
| UploadHistory | flameshot | Upload History | src/widgets/uploadhistory.cpp:31 | src/widgets/uploadhistory.ui |
| InfoWindow | flameshot | About | src/widgets/infowindow.cpp:13 | src/widgets/infowindow.ui |

### page

| module | template | title | at |
| --- | --- | --- | --- |
| docs/dev | docs/dev/src/index.md | Overview | docs/dev/mkdocs.yml:40 |
| docs/dev | docs/dev/src/debugging.md | Debugging | docs/dev/mkdocs.yml:41 |
| docs/dev | docs/dev/src/faq.md | FAQ | docs/dev/mkdocs.yml:42 |
| docs/dev | docs/dev/src/docs.md | Maintaining the documentation | docs/dev/mkdocs.yml:43 |

### event

| name | kind | module | handler | at |
| --- | --- | --- | --- | --- |
| TAKE_SCREENSHOT (QHotkey on Windows/macOS) | global_hotkey | flameshot | src/core/flameshot.cpp::Flameshot::gui | src/core/flameshot.cpp:117 |
| SCREENSHOT_HISTORY (QHotkey on macOS with ENABLE_IMGUR) | global_hotkey | flameshot | src/core/flameshot.cpp::Flameshot::history | src/core/flameshot.cpp:125 |
| WM_HOTKEY VK_SNAPSHOT and Shift+VK_SNAPSHOT | win32_hotkey | flameshot | src/core/globalshortcutfilter.cpp::GlobalShortcutFilter::nativeEventFilter | src/core/globalshortcutfilter.cpp:30 |
| SIGINT and SIGTERM socketpair handlers | unix_signal | flameshot | src/core/signaldaemon.cpp::SignalDaemon::handleSigTerm | src/core/signaldaemon.cpp:43 |
| QFileSystemWatcher::fileChanged on flameshot.ini | filesystem_watch | flameshot | src/utils/confighandler.cpp::ConfigHandler::ConfigHandler | src/utils/confighandler.cpp:236 |
| QClipboard::dataChanged idle daemon check | clipboard_change | flameshot | src/core/flameshotdaemon.cpp::FlameshotDaemon::quitIfIdle | src/core/flameshotdaemon.cpp:98 |

### scheduled

| name | module | interval | handler | at |
| --- | --- | --- | --- | --- |
| 24-hour GitHub release update check | flameshot | 86400s | src/core/flameshotdaemon.cpp::FlameshotDaemon::getLatestAvailableVersion | src/core/flameshotdaemon.cpp:249 |

### test

| name | module | at |
| --- | --- | --- |
| Manual CLI and GUI action options test script | flameshot | tests/action_options.sh:1 |
| Manual CLI save path test script | flameshot | tests/path_option.sh:1 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | method | to | url | caller | at | note |
| --- | --- | --- | --- | --- | --- | --- |
| http | POST | Imgur | https://api.imgur.com/3/image | src/tools/imgupload/storages/imgur/imguruploader.cpp::ImgurUploader::upload | src/tools/imgupload/storages/imgur/imguruploader.cpp:98 | Compiled only when ENABLE_IMGUR=ON; authenticates via Authorization: Client-ID header from ConfigHandler::uploadClientSecret(). |
| browser_open |  | Imgur | https://imgur.com/delete/%1 | src/tools/imgupload/storages/imgur/imguruploader.cpp::ImgurUploader::deleteImage | src/tools/imgupload/storages/imgur/imguruploader.cpp:105 |  |
| browser_open |  | Imgur | https://imgur.com/ | src/tools/imgupload/storages/imguploaderbase.cpp::ImgUploaderBase::openURL | src/tools/imgupload/storages/imguploaderbase.cpp:161 |  |
| browser_open |  | Imgur | https://imgur.com/ | src/widgets/uploadlineitem.cpp::UploadLineItem::UploadLineItem | src/widgets/uploadlineitem.cpp:42 |  |
| http | GET | GitHub | https://api.github.com/repos/flameshot-org/flameshot/releases/latest | src/core/flameshotdaemon.cpp::FlameshotDaemon::getLatestAvailableVersion | src/core/flameshotdaemon.cpp:246 | Compiled unless DISABLE_UPDATE_CHECKER=ON; runs on daemon startup and every 24 hours when checkForUpdates is true. |
| browser_open |  | GitHub |  | src/core/flameshotdaemon.cpp::FlameshotDaemon::checkForUpdates | src/core/flameshotdaemon.cpp:262 |  |
| browser_open |  | GitHub |  | src/core/flameshotdaemon.cpp::FlameshotDaemon::handleReplyCheckUpdates | src/core/flameshotdaemon.cpp:432 |  |
| browser_open |  | GitHub |  | src/widgets/updatenotificationwidget.cpp::UpdateNotificationWidget::updateButton | src/widgets/updatenotificationwidget.cpp:97 |  |
| dbus | org.freedesktop.portal.Screenshot.Screenshot | xdg-desktop-portal Screenshot |  | src/utils/screengrabber.cpp::ScreenGrabber::freeDesktopPortal | src/utils/screengrabber.cpp:137 |  |
| dbus | org.freedesktop.Notifications.Notify | FreeDesktop Notifications |  | src/utils/systemnotification.cpp::SystemNotification::sendMessage | src/utils/systemnotification.cpp:100 |  |
| webhook |  | SignPath | https://app.signpath.io/API/v1/042f605f-b378-45d8-ad16-b7695b071036/Integrations/AppVeyor?ProjectSlug=flameshot&SigningPolicySlug=test-signing | appveyor.yml | appveyor.yml:35 |  |

## 12. Stores

| store | kind | declared_in | path_note | writes | reads |
| --- | --- | --- | --- | --- | --- |
| flameshot.ini | filesystem | src/utils/confighandler.cpp:222 | ~/.config/flameshot/flameshot.ini, %APPDATA%/flameshot/flameshot.ini, or <appDir>/flameshot.ini when USE_PORTABLE_CONFIG is set | src/utils/confighandler.cpp:283, src/utils/confighandler.cpp:366, src/config/generalconf.cpp:216, src/config/configresolver.cpp:116, src/utils/screenshotsaver.cpp:405, src/widgets/capture/capturewidget.cpp:1536, src/widgets/capture/capturewidget.cpp:1570, src/widgets/updatenotificationwidget.cpp:82, src/main.cpp:664 | src/utils/confighandler.cpp:222, src/utils/confighandler.cpp:271, src/config/generalconf.cpp:235, src/core/flameshot.cpp:118, src/core/flameshotdaemon.cpp:107, src/tools/imgupload/storages/imgur/imguruploader.cpp:95, src/main.cpp:117 |
| region.txt | filesystem | src/config/cacheutils.cpp:24 | <CacheLocation>/region.txt serialized via QDataStream | src/config/cacheutils.cpp:29, src/widgets/capture/capturewidget.cpp:324 | src/config/cacheutils.cpp:42, src/main.cpp:517, src/core/flameshot.cpp:150, src/widgets/capturelauncher.cpp:186 |
| Upload history cache | filesystem | src/utils/history.cpp:18 | $XDG_CACHE_HOME/flameshot/history/ or ~/AppData/Roaming/flameshot/history/ | src/utils/history.cpp:49, src/utils/history.cpp:70, src/tools/imgupload/storages/imgur/imguruploader.cpp:55, src/widgets/uploadlineitem.cpp:19 | src/utils/history.cpp:58, src/widgets/uploadhistory.cpp:46, src/widgets/uploadhistory.cpp:78 |
| Screenshot output files | filesystem | src/utils/screenshotsaver.cpp:104 | User-selected directory (default PicturesLocation) plus QDir::tempPath() temporary PNGs for Open With | src/utils/screenshotsaver.cpp:111, src/utils/screenshotsaver.cpp:113, src/utils/screenshotsaver.cpp:395, src/utils/screenshotsaver.cpp:397, src/tools/launcher/applauncherwidget.cpp:127, src/tools/launcher/openwithprogram.cpp:27 | src/utils/screengrabber.cpp:96 |
| OS autostart and Windows Registry | os_config | src/utils/confighandler.cpp:321 | ~/.config/autostart/Flameshot.desktop on Linux, macOS System Events Login Items via osascript, and Windows HKCU/HKLM registry keys | src/utils/confighandler.cpp:293, src/utils/confighandler.cpp:327, src/utils/confighandler.cpp:344, src/config/shortcutswidget.cpp:307, src/config/shortcutswidget.cpp:389, src/config/shortcutswidget.cpp:398, src/config/shortcutswidget.cpp:408 | src/utils/confighandler.cpp:34, src/utils/confighandler.cpp:40, src/config/shortcutswidget.cpp:299, src/config/shortcutswidget.cpp:358, src/utils/winlnkfileparse.cpp:146 |
| OS desktop clipboard | os_clipboard | src/utils/screenshotsaver.cpp:227 | QClipboard (with KF6 KSystemClipboard when USE_WAYLAND_CLIPBOARD=1 and GNOME Wayland workaround) | src/utils/screenshotsaver.cpp:227, src/utils/screenshotsaver.cpp:233, src/utils/screenshotsaver.cpp:241, src/utils/screenshotsaver.cpp:277, src/utils/screenshotsaver.cpp:345, src/core/flameshotdaemon.cpp:384 | src/core/flameshotdaemon.cpp:98 |

## 13. Configuration

| name | at | keys | note |
| --- | --- | --- | --- |
| CMake build options | CMakeLists.txt:78 | USE_PORTABLE_CONFIG, FLAMESHOT_DEBUG_CAPTURE, USE_MONOCHROME_ICON, GENERATE_TS, USE_KDSINGLEAPPLICATION, USE_BUNDLED_KDSINGLEAPPLICATION, USE_LAUNCHER_ABSOLUTE_PATH, USE_WAYLAND_CLIPBOARD, DISABLE_UPDATE_CHECKER, ENABLE_IMGUR, ENABLE_OPENSSL |  |
| flameshot.example.ini | flameshot.example.ini:1 |  | Documented template of [General] and [Shortcuts] keys validated by ConfigHandler |
| Desktop environment detection variables | src/utils/desktopinfo.cpp:10 | XDG_CURRENT_DESKTOP, XDG_SESSION_TYPE, WAYLAND_DISPLAY, KDE_FULL_SESSION, GNOME_DESKTOP_SESSION_ID, DESKTOP_SESSION |  |
| History cache directory variable | src/utils/history.cpp:17 | XDG_CACHE_HOME |  |
| Build-time environment variables | src/CMakeLists.txt:275 | FLAMESHOT_PREDEFINED_COLOR_PALETTE_LARGE, GIT_HASH, QTDIR, OPENSSL_ROOT_DIR |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | in_daodan | shell | before | needs | note | targets | from_docs | configured_in | also_in | port | surface | runner | scope | interactive | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | flameshot |  |  | . | sudo, apt-get, -y, --no-install-recommends, install, cmake, extra-cmake-modules, build-essential, qt6-base-dev, qt6-svg-dev, qt6-tools-dev | ci | dichiarato | .github/workflows/build_cmake.yml:52 | sudo apt-get -y --no-install-recommends install | Installs CMake, build-essential, and Qt 6 development packages on Ubuntu CI runners. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | flameshot |  |  | . | cmake, $GITHUB_WORKSPACE, -DCMAKE_BUILD_TYPE=$BUILD_TYPE | ci | dichiarato | .github/workflows/build_cmake.yml:73 | cmake $GITHUB_WORKSPACE -DCMAKE_BUILD_TYPE=$BUILD_TYPE | Configures the out-of-source Linux CMake build directory and fetches FetchContent dependencies. | not measured | yes | `[{"root": ".", "argv": ["cmake", "-E", "make_directory", "${{runner.workspace}}/build"], "declared_in": ".github/workflows/build_cmake.yml:63"}]` | `{"env": [{"name": "BUILD_TYPE", "at": ".github/workflows/build_cmake.yml:22"}], "tools": [{"name": "cmake", "at": ".github/workflows/build_cmake.yml:53"}, {"name": "qt6", "at": ".github/workflows/build_cmake.yml:56"}]}` | CI runs this command with working-directory: ${{runner.workspace}}/build (.github/workflows/build_cmake.yml:69). |  |  |  |  |  |  |  |  |  |  |
| prepares | flameshot |  |  | . | cmake, -DCMAKE_BUILD_TYPE=$env:BUILD_TYPE, ../ | ci | dichiarato | .github/workflows/build_cmake.yml:123 | cmake -DCMAKE_BUILD_TYPE=$env:BUILD_TYPE ../ | Configures the Windows MSVC CMake build tree for flameshot and flameshot-cli. | not measured | yes |  | `{"env": [{"name": "BUILD_TYPE", "at": ".github/workflows/build_cmake.yml:22"}], "tools": [{"name": "Qt 6.9.3", "at": ".github/workflows/build_cmake.yml:99"}, {"name": "MSVC 2022", "at": ".github/workflows/build_cmake.yml:98"}]}` | CI runs this command with working-directory: build (.github/workflows/build_cmake.yml:120). | flameshot, flameshot-cli |  |  |  |  |  |  |  |  |  |
| prepares | flameshot |  |  | . | cmake, -S, ., -B, $BUILD_DIR | project | dichiarato | README.md:538 | cmake -S . -B "$BUILD_DIR" | Configures a local out-of-source CMake build directory. | not measured | yes |  | `{"env": [{"name": "BUILD_DIR", "at": "README.md:528"}], "tools": [{"name": "cmake", "at": "CMakeLists.txt:1"}, {"name": "Qt6", "at": "src/CMakeLists.txt:1"}]}` |  |  | yes | CMakeLists.txt:1 |  |  |  |  |  |  |  |
| prepares | flameshot |  |  | . | cmake, -DFLAMESHOT_DEBUG_CAPTURE=ON, ... | project | dichiarato | docs/dev/src/debugging.md:15 | cmake -DFLAMESHOT_DEBUG_CAPTURE=ON | Configures CMake with FLAMESHOT_DEBUG_CAPTURE enabled so the capture overlay does not bypass the window manager during debugging. | not measured |  |  |  | docs/dev/src/debugging.md:15 writes '...' as a placeholder for source/build directory flags such as -S . -B build. |  | yes | CMakeLists.txt:85 |  |  |  |  |  |  |  |
| prepares | flameshot |  |  | . | nix, develop | project | dichiarato | README.md:499 | nix develop | Enters the Nix flake development shell with Qt 6, CMake, KF6 GuiAddons, and GDB. | not measured |  |  | `{"files": [{"name": "flake.nix", "at": "flake.nix:1"}, {"name": "flake.lock", "at": "flake.lock:1"}], "tools": [{"name": "nix", "at": "README.md:499"}]}` |  |  | yes | flake.nix:118 |  |  |  |  |  |  |  |
| prepares | flameshot |  |  | . | nix-shell | project | dichiarato | README.md:496 | nix-shell | Enters the legacy flake-compat Nix development shell. | not measured |  |  | `{"files": [{"name": "shell.nix", "at": "shell.nix:1"}], "tools": [{"name": "nix", "at": "README.md:496"}]}` |  |  | yes | shell.nix:1 |  |  |  |  |  |  |  |
| builds | flameshot |  |  | . | cmake, --build, ., --config, $BUILD_TYPE | ci | dichiarato | .github/workflows/build_cmake.yml:78 | cmake --build . --config $BUILD_TYPE | Compiles the Linux flameshot executable in CI. | not measured | yes | `[{"root": ".", "argv": ["cmake", "$GITHUB_WORKSPACE", "-DCMAKE_BUILD_TYPE=$BUILD_TYPE"], "declared_in": ".github/workflows/build_cmake.yml:73"}]` | `{"env": [{"name": "BUILD_TYPE", "at": ".github/workflows/build_cmake.yml:22"}]}` | CI runs this command with working-directory: ${{runner.workspace}}/build (.github/workflows/build_cmake.yml:75). |  |  |  |  |  |  |  |  |  |  |
| builds | flameshot |  |  | . | cmake, --build, ., --config, $env:BUILD_TYPE | ci | dichiarato | .github/workflows/build_cmake.yml:129 | cmake --build . --config $env:BUILD_TYPE | Compiles flameshot.exe and flameshot-cli.exe with MSVC in Windows CI. | not measured | yes | `[{"root": ".", "argv": ["cmake", "-DCMAKE_BUILD_TYPE=$env:BUILD_TYPE", "../"], "declared_in": ".github/workflows/build_cmake.yml:123"}]` | `{"env": [{"name": "BUILD_TYPE", "at": ".github/workflows/build_cmake.yml:22"}]}` | CI runs this command with working-directory: build (.github/workflows/build_cmake.yml:126). |  |  |  |  |  |  |  |  |  |  |
| builds | flameshot |  |  | . | cmake, --build, ${DIR_BUILD} | ci | dichiarato | .github/workflows/MacOS-pack.yml:111 | cmake --build "${DIR_BUILD}" | Compiles the macOS Flameshot.app bundle via CMake and Ninja in CI. | not measured | yes | `[{"root": ".", "argv": ["cmake", "-GNinja", "-S", ".", "-B", "${DIR_BUILD}", "-DQt6_DIR=$(brew --prefix qt@6)/lib/cmake/Qt6", "-DCMAKE_OSX_DEPLOYMENT_TARGET=14.0", "-DCMAKE_OSX_SYSROOT=$(xcrun --sdk macosx --show-sdk-path)", "-DUSE_MONOCHROME_ICON=True"], "declared_in": ".github/workflows/MacOS-pack.yml:96"}]` | `{"env": [{"name": "DIR_BUILD", "at": ".github/workflows/MacOS-pack.yml:42"}, {"name": "MACOSX_DEPLOYMENT_TARGET", "at": ".github/workflows/MacOS-pack.yml:23"}, {"name": "GIT_HASH", "at": ".github/workflows/MacOS-pack.yml:76"}], "tools": [{"name": "qt@6 (Homebrew)", "at": ".github/workflows/MacOS-pack.yml:79"}, {"name": "ninja", "at": ".github/workflows/MacOS-pack.yml:97"}]}` |  |  |  |  |  |  |  |  |  |  |  |
| builds | flameshot |  |  | . | cmake, --build, ., --config, Release | ci | dichiarato | .github/workflows/Windows-pack.yml:127 | cmake --build . --config Release | Compiles Windows Release binaries with vcpkg OpenSSL support for MSI/ZIP packaging. | not measured |  | `[{"root": ".", "argv": ["cmake", "..", "${{matrix.config.generator}}", "-DCMAKE_TOOLCHAIN_FILE=${{ github.workspace }}\\vcpkg\\scripts\\buildsystems\\vcpkg.cmake", "-DENABLE_OPENSSL=ON", "-DCMAKE_BUILD_TYPE=Release", "-DUSE_PORTABLE_CONFIG=${{ contains(matrix.type, 'portable') }}"], "declared_in": ".github/workflows/Windows-pack.yml:118"}]` | `{"env": [{"name": "OPENSSL_ROOT_DIR", "at": ".github/workflows/Windows-pack.yml:35"}, {"name": "GIT_HASH", "at": ".github/workflows/Windows-pack.yml:92"}], "tools": [{"name": "vcpkg (openssl-windows)", "at": ".github/workflows/Windows-pack.yml:95"}, {"name": "Qt 6.9.3", "at": ".github/workflows/Windows-pack.yml:104"}]}` | CI runs both configure and build with working-directory: build (.github/workflows/Windows-pack.yml:115, 125). |  |  |  |  |  |  |  |  |  |  |
| builds | flameshot |  |  | . | cmake, --build, C:\projects\source\build, --parallel, 2, --config, Release | ci | dichiarato | appveyor.yml:16 | cmake --build C:\projects\source\build --parallel 2 --config Release | Compiles the Windows Release installer binaries in AppVeyor. | not measured |  | `[{"root": ".", "argv": ["cmake", "-S", "C:\\projects\\source", "-B", "C:\\projects\\source\\build", "-G", "Visual Studio 17 2022", "-DCMAKE_BUILD_TYPE=Release", "-DENABLE_OPENSSL=ON", "-DUSE_PORTABLE_CONFIG=OFF"], "declared_in": "appveyor.yml:15"}]` | `{"env": [{"name": "Qt6_INSTALL_DIR", "at": "appveyor.yml:6"}, {"name": "QTDIR", "at": "appveyor.yml:12"}, {"name": "OPENSSL_ROOT_DIR", "at": "appveyor.yml:14"}]}` |  |  |  |  |  |  |  |  |  |  |  |
| builds | flameshot |  |  | . | cmake, --build, $BUILD_DIR | project | dichiarato | README.md:539 | cmake --build "$BUILD_DIR" | Compiles Flameshot locally after CMake configuration. | not measured | yes | `[{"root": ".", "argv": ["cmake", "-S", ".", "-B", "$BUILD_DIR"], "declared_in": "README.md:538"}]` | `{"env": [{"name": "BUILD_DIR", "at": "README.md:528"}]}` |  |  | yes | CMakeLists.txt:9 |  |  |  |  |  |  |  |
| builds | flameshot |  | PKGBUILD | . | cmake, --build, build | project | dichiarato | PKGBUILD:40 | cmake --build build | Compiles Flameshot inside the Arch Linux PKGBUILD build() function. | not measured |  | `[{"root": ".", "argv": ["cmake", "-GNinja", "-B", "build", "-S", ".", "-DCMAKE_BUILD_TYPE=None", "-DCMAKE_INSTALL_PREFIX=/usr", "-DUSE_WAYLAND_CLIPBOARD=1", "-DDISABLE_UPDATE_CHECKER=1", "-DUSE_BUNDLED_KDSINGLEAPPLICATION=OFF"], "declared_in": "PKGBUILD:33"}]` |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | flameshot |  |  | . | nix, build | project | dichiarato | README.md:504 | nix build | Builds the Flameshot package hermetically with Nix flakes. | not measured |  |  |  |  |  | yes | flake.nix:69 |  |  |  |  |  |  |  |
| starts | flameshot | Tray icon menu |  | . | flameshot | project | dichiarato | data/desktopEntry/package/org.flameshot.Flameshot.desktop:40 | Exec=@LAUNCHER_EXECUTABLE@ | Starts the Flameshot background daemon, tray icon, and D-Bus / KDSingleApplication IPC service. | not measured |  |  |  | Built binary runs from build/src/flameshot when not installed (README.md:547). Does not listen on a TCP port. |  |  |  | snapcraft.yaml:24, packaging/flatpak/org.flameshot.Flameshot.yml:5, data/dbus/org.flameshot.Flameshot.service.in:3 |  | desktop |  |  |  |  |
| starts | flameshot | Capture overlay |  | . | flameshot, gui | project | dichiarato | data/desktopEntry/package/org.flameshot.Flameshot.desktop:84 | Exec=@LAUNCHER_EXECUTABLE@ gui | Opens the full-screen interactive screenshot selection and annotation overlay. | not measured |  |  |  |  |  |  |  | README.md:114 |  | desktop |  |  |  |  |
| starts | flameshot | Capture Launcher |  | . | flameshot, launcher | project | dichiarato | data/desktopEntry/package/org.flameshot.Flameshot.desktop:94 | Exec=@LAUNCHER_EXECUTABLE@ launcher | Opens the Capture Launcher dialog for choosing mode, monitor, region, and delay. | not measured |  |  |  |  |  |  |  |  |  | desktop |  |  |  |  |
| starts | flameshot | Configuration |  | . | flameshot, config | project | dichiarato | data/desktopEntry/package/org.flameshot.Flameshot.desktop:67 | Exec=@LAUNCHER_EXECUTABLE@ config | Opens the graphical Configuration window when called without CLI flags. | not measured |  |  |  |  |  |  |  | README.md:182 |  | desktop |  |  |  |  |
| starts | flameshot | Tray icon menu |  | . | nix, run | project | dichiarato | README.md:507 | nix run | Builds and starts Flameshot directly via Nix flakes. | not measured |  |  |  |  |  | yes | flake.nix:108 |  |  | desktop |  |  |  |  |
| starts | flameshot-cli |  |  | src | flameshot-cli.exe | project | dichiarato | README.md:165 | flameshot-cli.exe | Runs the Windows console wrapper that spawns flameshot.exe and relays console output. | not measured |  |  |  |  |  | yes | src/CMakeLists.txt:85 |  |  |  |  |  |  |  |
| tests | flameshot |  |  | . | ctest, -C, $BUILD_TYPE | ci | dichiarato | .github/workflows/build_cmake.yml:85 | ctest -C $BUILD_TYPE | Runs CTest in Linux CI (executes zero tests because CMakeLists.txt defines no CTest targets). | not measured | yes | `[{"root": ".", "argv": ["cmake", "--build", ".", "--config", "$BUILD_TYPE"], "declared_in": ".github/workflows/build_cmake.yml:78"}]` | `{"env": [{"name": "BUILD_TYPE", "at": ".github/workflows/build_cmake.yml:22"}]}` | CI runs this command with working-directory: ${{runner.workspace}}/build (.github/workflows/build_cmake.yml:81). Neither CMakeLists.txt nor src/CMakeLists.txt calls enable_testing() or add_test(). |  |  |  |  |  |  | ctest | unit |  |  |
| tests | flameshot | Capture overlay |  | . | sh, tests/action_options.sh | project | dichiarato | tests/action_options.sh:1 | #!/usr/bin/env sh | Interactive manual test script exercising full, screen, and gui action options (path, clipboard, pin, raw, geometry, accept-on-select). | not measured |  |  | `{"env": [{"name": "FLAMESHOT_PLATFORM", "at": "tests/action_options.sh:45"}], "tools": [{"name": "display (ImageMagick) or Preview.app", "at": "tests/action_options.sh:8"}]}` | Accepts the path to the flameshot binary as its first argument and pauses for Enter prompts. |  |  |  |  |  | desktop | sh | ui | yes |  |
| tests | flameshot |  |  | . | sh, tests/path_option.sh | project | dichiarato | tests/path_option.sh:1 | #!/usr/bin/env sh | Manual shell script testing relative, absolute, directory, suffix-less, and collision-numbered --path outputs with flameshot screen. | not measured |  |  |  | Requires a running flameshot daemon of matching version (tests/path_option.sh:3). |  |  |  |  |  |  | sh | integration |  |  |
| prepares | docs/dev |  |  | docs/dev | pip, install, mkdocs, mkdocs-material, git+https://github.com/veracioux/mkdoxy@v1.0.0 | ci | dichiarato | .github/workflows/deploy-dev-docs.yml:19 | pip install \ | Installs MkDocs, Material for MkDocs, and the custom MkDoxy plugin in the docs deployment workflow. | not measured |  |  | `{"tools": [{"name": "doxygen", "at": ".github/workflows/deploy-dev-docs.yml:18"}, {"name": "pip", "at": ".github/workflows/deploy-dev-docs.yml:19"}]}` |  |  |  |  |  |  |  |  |  |  |  |
| prepares | docs/dev |  |  | docs/dev | pip, install, mkdocs, mkdocs-material, git+https://github.com/veracioux/mkdoxy@v1.0.0 | project | dichiarato | docs/dev/src/docs.md:40 | pip install \ | Installs MkDocs, Material for MkDocs, and the custom MkDoxy plugin for local developer docs builds. | not measured |  |  | `{"tools": [{"name": "doxygen", "at": "docs/dev/src/docs.md:5"}, {"name": "pip", "at": "docs/dev/src/docs.md:40"}]}` |  |  | yes | docs/dev/mkdocs.yml:16 |  |  |  |  |  |  |  |
| builds | docs/dev |  |  | docs/dev | make, build | ci | dichiarato | .github/workflows/deploy-dev-docs.yml:32 | make build | Builds and post-processes the developer documentation HTML in CI. | not measured |  | `[{"root": "docs/dev", "argv": ["pip", "install", "mkdocs", "mkdocs-material", "git+https://github.com/veracioux/mkdoxy@v1.0.0"], "declared_in": ".github/workflows/deploy-dev-docs.yml:19"}]` | `{"tools": [{"name": "doxygen", "at": ".github/workflows/deploy-dev-docs.yml:18"}]}` |  |  |  |  |  |  |  |  |  |  |  |
| builds | docs/dev |  |  | docs/dev | make, build | project | dichiarato | docs/dev/Makefile:3 | build: | Builds the static MkDocs/Doxygen developer documentation and runs post-process.sh. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | docs/dev |  | docs/dev/Makefile | docs/dev | mkdocs, build | project | dichiarato | docs/dev/Makefile:4 | mkdocs build | Generates the static developer documentation site into docs/dev/output/. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | docs/dev |  | docs/dev/Makefile | docs/dev | bash, post-process.sh | project | dichiarato | docs/dev/Makefile:6 | @bash post-process.sh | Post-processes generated API HTML pages to fix breadcrumbs and remove Qt classes. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | docs/dev | Developer documentation |  | docs/dev | make, serve | project | dichiarato | docs/dev/Makefile:1 | serve: | Starts the live-reloading MkDocs developer documentation preview server on localhost:8080. | not measured |  |  |  |  |  |  |  |  | 8080 | web |  |  |  | docs/dev/Makefile:2 |
| starts | docs/dev | Developer documentation | docs/dev/Makefile | docs/dev | mkdocs, serve, --dev-addr, localhost:8080, --watch, ../../src | project | dichiarato | docs/dev/Makefile:2 | mkdocs serve --dev-addr localhost:8080 --watch ../../src | The command inside make serve that serves developer docs on port 8080 and watches ../../src. | not measured |  |  |  |  |  |  |  |  | 8080 | web |  |  |  | docs/dev/Makefile:2 |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | before | rests_on | in_daodan | whole_system | port | surface | needs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| builds | flameshot-cli |  | . | cmake, --build, build, --target, flameshot-cli | proposal | proposto | Builds only the Windows console wrapper target flameshot-cli. | Windows CI builds all targets together; passing --target flameshot-cli builds only the Win32 console wrapper executable on Windows. | `[{"root": ".", "argv": ["cmake", "-S", ".", "-B", "build"], "declared_in": "README.md:538"}]` | src/CMakeLists.txt:85, README.md:539 | not measured |  |  |  |  |
| starts |  | Tray icon menu | . | ./build/src/flameshot | proposal | proposto | Builds and launches the resident Flameshot desktop daemon from the local CMake build directory. | Flameshot runs as a single resident desktop binary whose tray icon and IPC service expose every GUI window; README.md:547 states it is launched from build/src after cmake --build. | `[{"root": ".", "argv": ["cmake", "-S", ".", "-B", "build"], "declared_in": "README.md:538"}, {"root": ".", "argv": ["cmake", "--build", "build"], "declared_in": "README.md:539"}]` | CMakeLists.txt:9, src/CMakeLists.txt:75, src/main.cpp:229, README.md:547 | not measured | yes |  | desktop |  |
| debug | flameshot | Capture overlay | . | gdb, --args, ./build/src/flameshot, gui | proposal | proposto | Launches the Flameshot GUI capture executable under GDB. | No debug launcher file is committed, but flake.nix includes gdb in devShells.default and docs/dev/src/debugging.md documents building with -DFLAMESHOT_DEBUG_CAPTURE=ON so breakpoints during capture do not freeze the desktop. | `[{"root": ".", "argv": ["cmake", "-DFLAMESHOT_DEBUG_CAPTURE=ON", "-DCMAKE_BUILD_TYPE=Debug", "-S", ".", "-B", "build"], "declared_in": "docs/dev/src/debugging.md:15"}, {"root": ".", "argv": ["cmake", "--build", "build"], "declared_in": "README.md:539"}]` | CMakeLists.txt:85, docs/dev/src/debugging.md:15, flake.nix:124, src/main.cpp:215 | not measured |  |  | desktop | `{"tools": [{"name": "gdb", "at": "flake.nix:124"}]}` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| XDG_CURRENT_DESKTOP | Identifies the Linux desktop environment/compositor for Wayland and GNOME clipboard workarounds. | no | flameshot | starts | src/utils/desktopinfo.cpp:11 | no | desktop environment detection (GNOME, KDE, Sway, River, Hyprland, Qtile, COSMIC) |  | `[{"where": "docs", "at": "docs/UsageHyprlandSwayWlroots.md:52", "how": "literal"}]` |
| XDG_SESSION_TYPE | Indicates whether the Linux graphical session is wayland or x11. | no | flameshot | starts | src/utils/desktopinfo.cpp:12 | no | Wayland vs X11 session detection |  |  |
| WAYLAND_DISPLAY | Secondary indicator checked by DesktopInfo::waylandDetected(). | no | flameshot | starts | src/utils/desktopinfo.cpp:13 | no | Wayland display detection |  |  |
| KDE_FULL_SESSION | Fallback indicator that the current Linux session is KDE Plasma. | no | flameshot | starts | src/utils/desktopinfo.cpp:14 | no | fallback KDE desktop detection |  |  |
| GNOME_DESKTOP_SESSION_ID | Fallback indicator that the current Linux session is GNOME. | no | flameshot | starts | src/utils/desktopinfo.cpp:16 | no | fallback GNOME desktop detection |  |  |
| DESKTOP_SESSION | Read by DesktopInfo from the process environment at initialization. | no | flameshot | starts | src/utils/desktopinfo.cpp:17 | no | desktop session metadata |  |  |
| XDG_CACHE_HOME | Base cache directory for upload history thumbnails on Unix; defaults to ~/.cache. | no | flameshot | starts | src/utils/history.cpp:17 | no | custom Imgur upload history thumbnail directory on Unix | src/utils/history.cpp:17 |  |
| FLAMESHOT_PREDEFINED_COLOR_PALETTE_LARGE | Switches PREDEFINED_COLOR_PALETTE_LARGE default to true during CMake configure. | no | flameshot | builds, prepares | src/CMakeLists.txt:275 | no | large default color palette at compile time | src/CMakeLists.txt:278 |  |
| GIT_HASH | Overrides the short git commit hash compiled into FLAMESHOT_GIT_HASH when building outside a git checkout. | no | flameshot | builds, prepares, release | src/CMakeLists.txt:285 | no | explicit git commit hash embedded in About dialog version string | src/CMakeLists.txt:291 | `[{"where": "ci", "at": ".github/workflows/Linux-pack.yml:128", "how": "variable"}, {"where": "ci", "at": ".github/workflows/MacOS-pack.yml:76", "how": "variable"}, {"where": "ci", "at": ".github/workflows/Windows-pack.yml:92", "how": "variable"}]` |
| QTDIR | Qt installation prefix searched by src/CMakeLists.txt to find windeployqt.exe on Windows. | no | flameshot | builds, release | src/CMakeLists.txt:404 | no | locating windeployqt.exe on Windows |  | `[{"where": "ci", "at": "appveyor.yml:12", "how": "reference"}]` |
| OPENSSL_ROOT_DIR | Directory containing bin/*.dll OpenSSL libraries installed alongside flameshot.exe on Windows. | no | flameshot | builds, release | src/CMakeLists.txt:434 | no | bundling OpenSSL DLLs in Windows builds when ENABLE_OPENSSL=ON |  | `[{"where": "ci", "at": ".github/workflows/Windows-pack.yml:35", "how": "variable"}, {"where": "ci", "at": "appveyor.yml:14", "how": "literal"}]` |
| FLAMESHOT_PLATFORM | When set to MAC, tests/action_options.sh uses osascript and Preview.app instead of notify-send and ImageMagick display. | no | flameshot | tests | tests/action_options.sh:45, tests/action_options.sh:59 | no | macOS notification and Preview.app image display in action_options.sh |  |  |
| BUILD_TYPE | CMake build configuration type (RelWithDebInfo in CI) passed as -DCMAKE_BUILD_TYPE and --config by the CI build workflow. | no | flameshot, flameshot-cli | prepares, builds, tests | .github/workflows/build_cmake.yml:73, .github/workflows/build_cmake.yml:78, .github/workflows/build_cmake.yml:85, .github/workflows/build_cmake.yml:123, .github/workflows/build_cmake.yml:129 | no |  |  | `[{"where": "ci", "at": ".github/workflows/build_cmake.yml:22", "how": "literal"}]` |
| BUILD_DIR | Build directory path exported in README.md and passed to cmake -B and cmake --build. | no | flameshot | prepares, builds | README.md:538, README.md:539 | no | out-of-source CMake build directory path |  | `[{"where": "docs", "at": "README.md:528", "how": "literal"}]` |
| DIR_BUILD | Build directory path used by the macOS packaging workflow for CMake configure, build, and DMG packaging. | no | flameshot | prepares, builds, release | .github/workflows/MacOS-pack.yml:99, .github/workflows/MacOS-pack.yml:111 | no | macOS CI CMake build directory |  | `[{"where": "ci", "at": ".github/workflows/MacOS-pack.yml:42", "how": "literal"}]` |
| MACOSX_DEPLOYMENT_TARGET | Minimum macOS deployment version used when packaging Flameshot.app and DMG in CI. | no | flameshot | builds, release | .github/workflows/MacOS-pack.yml:83 | no |  | CMakeLists.txt:61 | `[{"where": "ci", "at": ".github/workflows/MacOS-pack.yml:23", "how": "literal"}]` |
| Qt6_INSTALL_DIR | Path to Qt 6.9.3 MSVC installation on AppVeyor Windows runners. | no | flameshot | builds, release | appveyor.yml:7, appveyor.yml:12 | no |  |  | `[{"where": "ci", "at": "appveyor.yml:6", "how": "literal"}]` |
| CMAKE_INSTALL_PREFIX | Install prefix read by CMake >= 3.29 from the environment and embedded into APP_PREFIX for loading Qt translations. | no | flameshot | prepares, builds | src/CMakeLists.txt:300 | no | custom installation prefix for locating translations |  | `[{"where": "docs", "at": "README.md:535", "how": "literal"}]` |
| TOKEN_PUSH_TO_WEBSITE_REPO | GitHub Actions secret token used to push generated developer docs to flameshot-org/flameshot-org.github.io. | yes |  | release | .github/workflows/deploy-dev-docs.yml:46, .github/workflows/deploy-dev-docs.yml:47 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/deploy-dev-docs.yml:46", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| scripts/ directory is unowned by any runtime node | scripts/ contains only scripts/.gitkeep (an empty placeholder directory) |
| docs/ outside docs/dev/ is not modeled as a runtime node | docs/ holds release notes, RFC templates, PDF/images, KDE shortcut sample, and usage guides (documentation only) |
| src/utils/waylandutils.cpp and src/utils/waylandutils.h are uncompiled dead code | both files are tracked in src/utils/ with an empty waylandDetected() body and are omitted from src/utils/CMakeLists.txt |
| src/tools/launcher/openwithprogram.cpp (showOpenWithMenu) is compiled dead code | src/tools/CMakeLists.txt:32 compiles openwithprogram.cpp into flameshot, but showOpenWithMenu has no callers anywhere in src/ |
| ENABLE_IMGUR upload feature is disabled by default at compile time | CMakeLists.txt:93 sets option(ENABLE_IMGUR "Enable Imgur Uploader" OFF), so Upload image, Upload History, and Imgur arrows only exist in builds enabling ENABLE_IMGUR |
| no automated unit or UI test suite runs in CI | .github/workflows/build_cmake.yml:85 invokes ctest, but CMakeLists.txt never calls enable_testing() or add_test(); tests/ holds manual interactive shell scripts only |
| embedded default Imgur client secret and SignPath encrypted token values are omitted | src/utils/confighandler.cpp:135 and appveyor.yml:38 hold secret/credential literals that must not be read or copied |

### Of the graph

| what | why |
| --- | --- |
| no HTTP routes exist in the application | Flameshot is a native desktop GUI + CLI application; inter-process entry points are CLI subcommands, Linux D-Bus methods (org.flameshot.Flameshot), and KDSingleApplication messages listed under entry_points.cli and entry_points.ipc |
| ENABLE_IMGUR upload subsystem is off by default | CMakeLists.txt:93 defaults ENABLE_IMGUR to OFF, so ImgurUploader, UploadHistory, and ImgUploadDialog are only compiled when enabled |
| platform-conditional IPC and capture backends | Linux uses QtDBus (FlameshotDBusAdapter, xdg-desktop-portal, org.freedesktop.Notifications), while Windows and macOS use KDSingleApplication IPC, QHotkey, and native screen/tray APIs |
| no automated unit or UI test suite | .github/workflows/build_cmake.yml:85 runs ctest, but CMakeLists.txt defines no CTest targets; tests/action_options.sh and tests/path_option.sh are manual shell scripts |
| uncompiled stub src/utils/waylandutils.cpp | src/utils/waylandutils.cpp is not listed in src/utils/CMakeLists.txt and has an empty function body |
| compiled dead code src/tools/launcher/openwithprogram.cpp (showOpenWithMenu) | src/tools/CMakeLists.txt:32 compiles openwithprogram.cpp into flameshot, but showOpenWithMenu has no callers anywhere in src/ |
| flake.lock locks Nix flake inputs rather than CMake C++ dependencies | flameshot uses CMake FetchContent pinned by Git tags in CMakeLists.txt without a CMake lockfile; flake.lock only pins nixpkgs and flake-compat for flake.nix |
| secret literals omitted from graph | src/utils/confighandler.cpp:135 embeds a default Imgur uploadClientSecret and appveyor.yml:38 embeds an encrypted SignPath authorization token; values were not read or copied |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Flameshot has no user login or authentication flow | All screenshot capture, annotation, saving, and configuration features run locally; optional Imgur uploads send an anonymous Client-ID header rather than signing in a user. | no_login |
| flameshot | flameshot has no automated unit test suite | .github/workflows/build_cmake.yml:85 invokes ctest, but CMakeLists.txt never calls enable_testing() or add_test(), and tests/ holds only manual shell scripts. | no_unit_tests |
| flameshot-cli | flameshot-cli has no tests | No test files or CTest targets exercise src/windows-cli.cpp. | no_tests |
| flameshot | most GUI interfaces lack automated UI tests, and tests/action_options.sh requires manual interaction | tests/action_options.sh pauses for human Enter presses and visual inspection, and Tray icon menu, Capture Launcher, Configuration, Pinned screenshot, Open With, Upload image, Upload History, and About have no automated UI tests. | no_ui_tests |
| flameshot-cli | no debug command for flameshot-cli | No debug configuration is declared, and flameshot-cli.exe immediately spawns flameshot.exe as a child process. | no_debug |
| flameshot | default Imgur uploadClientSecret literal is embedded at src/utils/confighandler.cpp:135 | The default Client-ID string is hardcoded in source instead of coming from an environment variable; its value was not read or copied. | secret_in_source |
| flameshot | encrypted SignPath webhook authorization token is stored at appveyor.yml:38 | An AppVeyor encrypted secret literal appears directly in appveyor.yml; its value was not read or copied. | secret_in_source |
| flameshot | clang-format check (.github/workflows/clang-format.yml:32), cmake --install (README.md:563), cpack WIX/ZIP (.github/workflows/Windows-pack.yml:137, appveyor.yml:17), ninja create_dmg (.github/workflows/MacOS-pack.yml:121), packpack DEB/RPM (.github/workflows/Linux-pack.yml:157, 244), linuxdeploy AppImage (.github/workflows/Linux-pack.yml:396), flatpak-builder (.github/workflows/Linux-pack.yml:478), snapcraft (.github/workflows/Linux-pack.yml:536), dh (packaging/debian/rules:17), and PKGBUILD package() | Formatting, installation, and distribution packaging commands are outside the five command kinds. | other_kind |
| docs/dev | make clean (docs/dev/Makefile:8) and GitHub Pages git push deployment steps (.github/workflows/deploy-dev-docs.yml:41-74) | Artifact cleanup and website publishing are outside the five command kinds. | other_kind |
| flameshot | FetchContent Git dependencies (Qt-Color-Widgets, KDSingleApplication, QHotkey), flameshot-org/packpack tool, quay.io/flameshot-org/ci-building images, linuxdeploy AppImages, and Flathub KDE runtimes | CMakeLists.txt and .github/workflows/Linux-pack.yml pull source dependencies, build tools, and container/Flatpak runtimes from external repositories and registries. | outside_repository |
| docs/dev | website target repository flameshot-org/flameshot-org.github.io and secret TOKEN_PUSH_TO_WEBSITE_REPO | .github/workflows/deploy-dev-docs.yml:37 checks out and pushes generated documentation to a separate GitHub repository. | outside_repository |
