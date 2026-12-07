# Notepad Next (`notepad-next`)

Written by `python tests/references/case_pages.py` from the references in `examples/notepad-next/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/dail8859/NotepadNext |
| commit | 594670bc397a7319cded5e95114105576b095af3 |
| licence | GPL-3.0-or-later (LICENSE and src/; deploy/linux/com.github.dail8859.NotepadNext.metainfo.xml metadata_license is CC0-1.0); vendored thirdparty/lua is MIT, thirdparty/scintilla and thirdparty/lexilla are HPND (with BSL-1.0 in test/unit/), thirdparty/uchardet is MPL-1.1 OR GPL-2.0-or-later OR LGPL-2.1-or-later, cmake/CPM.cmake is MIT, installer/NsisMultiUser/Include/StdUtils.nsh is LGPL-2.1-or-later |
| why | Native Qt 6 / C++20 desktop text editor (one CMake executable target plus four vendored static-library targets: Scintilla, Lexilla, Lua, uchardet; four git dependencies fetched by CPM), with embedded Lua language definitions, single-instance IPC, a Windows-only update checker and per-platform packaging (NSIS installer, zip, DMG, AppImage) driven only by CMake custom targets and a GitHub Actions matrix of Qt versions |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 45 |
| flows | 20 |
| flow steps | 101 |
| modules | 5 |
| entry points | 9 |
| routes joined to callers | 0 |
| external calls | 9 |
| stores | 5 |
| declared commands | 18 |
| proposed commands | 2 |
| environment variables | 11 |
| of which secret | 2 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Notepad Next | altro |  |  |  | Cross-platform Qt 6 / C++20 text editor built on Scintilla and Lexilla, with Lua language definitions, sessions, macros, a Windows-only update checker and per-platform packaging (NSIS installer, zip, DMG, AppImage) built by GitHub Actions. | src, thirdparty, cmake, deploy, installer, i18n, icon, scripts, .github, CMakeLists.txt, updates.json, crowdin.yml | `[{"at": "CMakeLists.txt:3", "has": "project(NotepadNext"}, {"at": "src/CMakeLists.txt:1", "has": "qt_add_executable(NotepadNext"}]` |  |  |  |  |  |
| User | attore | external |  |  | Person who edits text files in the editor window. |  | `[{"at": "src/dialogs/MainWindow.cpp:127", "has": "actionOpen"}]` | src/dialogs/MainWindow.cpp:127 |  |  |  |  |
| Maintainer | attore | external |  |  | Project maintainer who starts the Create Release workflow by hand and publishes the drafted GitHub release. |  | `[{"at": ".github/workflows/create_release.yml:5", "has": "workflow_dispatch"}]` | .github/workflows/create_release.yml:5 |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | The user's Windows, macOS or Linux desktop: application activation and macOS file-open events, the default browser, printers and the clipboard. |  | `[{"at": "src/NotepadNextApplication.cpp:438", "has": "QEvent::FileOpen"}, {"at": "src/decorators/URLFinder.cpp:152", "has": "QDesktopServices::openUrl(url)"}]` | src/NotepadNextApplication.cpp:175, src/NotepadNextApplication.cpp:438, src/decorators/URLFinder.cpp:152, src/EditorPrintPreviewRenderer.cpp:64 |  |  |  |  |
| Desktop editor | applicazione |  | Notepad Next | Desktop computer | The NotepadNext executable (one CMake target) with its windows, docks, editor decorators, Lua language definitions and translations. | src | `[{"at": "src/CMakeLists.txt:1", "has": "qt_add_executable(NotepadNext"}, {"at": "src/main.cpp:46", "has": "NotepadNextApplication app(argc, argv);"}]` |  |  |  |  |  |
| Application core | funzionalità |  | Desktop editor |  | Single-instance Qt application: parses the command line, creates settings, managers, the Lua state and the main window, restores the session and autosaves it every 60 seconds. | src/main.cpp, src/NotepadNextApplication.cpp, src/NotepadNextApplication.h | `[{"at": "src/NotepadNextApplication.cpp:134", "has": "sessionManager = new SessionManager(this);"}, {"at": "src/NotepadNextApplication.cpp:501", "has": "autoSaveTimer.start(60 * 1000);"}]` |  |  |  |  |  |
| Single-instance messaging | funzionalità |  | Application core |  | A second launch sends its arguments, with file paths made absolute, to the running instance through SingleApplication and exits; the primary instance opens those files. | src/NotepadNextApplication.cpp::sendInfoToPrimaryInstance, src/NotepadNextApplication.cpp::receiveInfoFromSecondaryInstance | `[{"at": "src/NotepadNextApplication.cpp:386", "has": "sendMessage(buffer)"}, {"at": "src/NotepadNextApplication.cpp:173", "has": "SingleApplication::receivedMessage"}]` |  |  |  |  |  |
| Main window | schermata |  | Desktop editor |  | Notepad Next window with menus, toolbar, tabbed editors and docks; it wires every user action (open, save, export, print, macros, find, preferences). | src/dialogs/MainWindow.cpp, src/dialogs/MainWindow.h, src/dialogs/MainWindow.ui, src/DockedEditor.cpp, src/DockedEditor.h | `[{"at": "src/dialogs/MainWindow.ui:17", "has": "Notepad Next[*]"}, {"at": "src/dialogs/MainWindow.cpp:161", "has": "actionSave"}]` |  |  |  |  |  |
| Find | schermata |  | Main window |  | Find and replace dialog: find next, find all in the current or all documents, replace, replace all. | src/dialogs/FindReplaceDialog.cpp, src/dialogs/FindReplaceDialog.h, src/dialogs/FindReplaceDialog.ui | `[{"at": "src/dialogs/FindReplaceDialog.ui:20", "has": "Find"}, {"at": "src/dialogs/FindReplaceDialog.cpp:361", "has": "finder->replaceAll(replaceText)"}]` |  |  |  |  |  |
| Search Results | schermata |  | Main window |  | Dock listing find-all matches per file; activating a row jumps to the match in its editor. | src/docks/SearchResultsDock.cpp, src/docks/SearchResultsDock.h, src/docks/SearchResultsDock.ui, src/SearchResultHighlighterDelegate.cpp, src/SearchResultHighlighterDelegate.h | `[{"at": "src/docks/SearchResultsDock.ui:14", "has": "Search Results"}, {"at": "src/docks/SearchResultsDock.cpp:207", "has": "emit searchResultActivated"}]` |  |  |  |  |  |
| Preferences | schermata |  | Main window |  | Preferences dialog bound to the application settings (session restore, translation, default directory and others). | src/dialogs/PreferencesDialog.cpp, src/dialogs/PreferencesDialog.h, src/dialogs/PreferencesDialog.ui | `[{"at": "src/dialogs/PreferencesDialog.ui:14", "has": "Preferences"}, {"at": "src/dialogs/PreferencesDialog.cpp:67", "has": "settings->setTranslation"}]` |  |  |  |  |  |
| Save Macro | schermata |  | Main window |  | Dialog asking the name (and an unused shortcut) of the macro just recorded. | src/dialogs/MacroSaveDialog.cpp, src/dialogs/MacroSaveDialog.h, src/dialogs/MacroSaveDialog.ui | `[{"at": "src/dialogs/MacroSaveDialog.ui:14", "has": "Save Macro"}]` |  |  |  |  |  |
| Run a Macro Multiple Times | schermata |  | Main window |  | Dialog choosing a macro and how many times to replay it, or until the end of the file. | src/dialogs/MacroRunDialog.cpp, src/dialogs/MacroRunDialog.h, src/dialogs/MacroRunDialog.ui | `[{"at": "src/dialogs/MacroRunDialog.ui:14", "has": "Run a Macro Multiple Times"}]` |  |  |  |  |  |
| Macro Editor | schermata |  | Main window |  | Dialog listing saved macros and their recorded steps for renaming, editing and deleting. | src/dialogs/MacroEditorDialog.cpp, src/dialogs/MacroEditorDialog.h, src/dialogs/MacroEditorDialog.ui, src/MacroListModel.cpp, src/MacroListModel.h, src/MacroStepTableModel.cpp, src/MacroStepTableModel.h | `[{"at": "src/dialogs/MacroEditorDialog.ui:14", "has": "Macro Editor"}]` |  |  |  |  |  |
| Column Mode | schermata |  | Main window |  | Dialog inserting text or a number sequence in a column across the selected lines. | src/dialogs/ColumnEditorDialog.cpp, src/dialogs/ColumnEditorDialog.h, src/dialogs/ColumnEditorDialog.ui | `[{"at": "src/dialogs/ColumnEditorDialog.ui:20", "has": "Column Mode"}]` |  |  |  |  |  |
| Lua Console | schermata |  | Main window |  | Dock where the user types Lua statements run against the current editor; print output is written back into it. | src/docks/LuaConsoleDock.cpp, src/docks/LuaConsoleDock.h, src/docks/LuaConsoleDock.ui | `[{"at": "src/docks/LuaConsoleDock.ui:17", "has": "Lua Console"}, {"at": "src/docks/LuaConsoleDock.cpp:338", "has": "LuaExtension::Instance().OnExecute"}]` |  |  |  |  |  |
| Folder as Workspace | schermata |  | Main window |  | Dock showing a folder tree from the disk; double-clicking a file opens it, the root folder is remembered in the settings. | src/docks/FolderAsWorkspaceDock.cpp, src/docks/FolderAsWorkspaceDock.h, src/docks/FolderAsWorkspaceDock.ui | `[{"at": "src/docks/FolderAsWorkspaceDock.ui:14", "has": "Folder as Workspace"}, {"at": "src/docks/FolderAsWorkspaceDock.cpp:27", "has": "FolderAsWorkspace/RootPath"}]` |  |  |  |  |  |
| File List | schermata |  | Main window |  | Dock listing the open documents. | src/docks/FileListDock.cpp, src/docks/FileListDock.h, src/docks/FileListDock.ui | `[{"at": "src/docks/FileListDock.ui:14", "has": "File List"}]` |  |  |  |  |  |
| Debug Log | schermata |  | Main window |  | Dock that receives the application's Qt log messages through a DebugManager handler. | src/docks/DebugLogDock.cpp, src/docks/DebugLogDock.h, src/docks/DebugLogDock.ui, src/DebugManager.cpp, src/DebugManager.h | `[{"at": "src/docks/DebugLogDock.cpp:41", "has": "DebugManager::addMessageHandler"}]` |  |  |  |  |  |
| Print preview | schermata |  | Main window |  | Qt print preview dialog whose pages are rendered from the current editor by Scintilla's formatRange. | src/EditorPrintPreviewRenderer.cpp, src/EditorPrintPreviewRenderer.h | `[{"at": "src/EditorPrintPreviewRenderer.cpp:64", "has": "editor->formatRange"}, {"at": "src/dialogs/MainWindow.cpp:1619", "has": "QPrintPreviewDialog printDialog"}]` |  |  |  |  |  |
| Document manager | funzionalità |  | Desktop editor |  | Creates and tracks the Scintilla editors; reads files from disk (BOM and encoding handling), saves, saves as, reloads, renames, moves to trash and detects changes made on disk. | src/EditorManager.cpp, src/EditorManager.h, src/ScintillaNext.cpp, src/ScintillaNext.h | `[{"at": "src/EditorManager.cpp:155", "has": "ScintillaNext::fromFile(filePath, tryToCreate)"}, {"at": "src/ScintillaNext.cpp:531", "has": "checkFileForStateChange"}]` |  |  |  |  |  |
| Lua scripting engine | funzionalità |  | Desktop editor |  | Embedded Lua 5.3 state loaded with init.lua and one definition file per language (extensions, lexer, keywords, styles); it detects a document's language, configures the Lexilla lexer and runs console commands against the editor through the Scintilla interface table. | src/LuaState.cpp, src/LuaState.h, src/LuaExtension.cpp, src/LuaExtension.h, src/IFaceTable.cpp, src/IFaceTable.h, src/IFaceTableMixer.cpp, src/IFaceTableMixer.h, src/SciIFaceTable.cpp, src/SciIFaceTable.h, src/scripts, src/languages | `[{"at": "src/NotepadNextApplication.cpp:157", "has": "luaState->executeFile(\":/scripts/init.lua\");"}, {"at": "src/NotepadNextApplication.cpp:287", "has": "CreateLexer"}]` |  |  |  |  |  |
| Session manager | funzionalità |  | Desktop editor |  | Saves the open documents (saved, unsaved and temporary) to the CurrentSession group of the settings and copies of unsaved buffers to the session folder; restores them at start. | src/SessionManager.cpp, src/SessionManager.h | `[{"at": "src/SessionManager.cpp:141", "has": "CurrentSession"}, {"at": "src/SessionManager.cpp:79", "has": "saveCopyAs(sessionDirectory()"}]` |  |  |  |  |  |
| Macro recorder | funzionalità |  | Desktop editor |  | Records the Scintilla messages of the current editor as macro steps, replays them, and keeps saved macros in the Macros array of the settings. | src/MacroManager.cpp, src/MacroManager.h, src/MacroRecorder.cpp, src/MacroRecorder.h, src/Macro.cpp, src/Macro.h, src/MacroStep.cpp, src/MacroStep.h | `[{"at": "src/MacroRecorder.cpp:35", "has": "ScintillaNext::macroRecord"}, {"at": "src/MacroManager.cpp:111", "has": "beginWriteArray(\"Macros\")"}]` |  |  |  |  |  |
| Translation manager | funzionalità |  | Desktop editor |  | Loads the Qt translation chosen on the command line, in the settings or from the system locale from the compiled :/i18n/ resources. | src/TranslationManager.cpp, src/TranslationManager.h | `[{"at": "src/TranslationManager.cpp:83", "has": "translator->load(locale, filename"}, {"at": "src/NotepadNextApplication.cpp:114", "has": ":/i18n/"}]` |  |  |  |  |  |
| EditorConfig support | funzionalità |  | Desktop editor |  | On every new editor of a file, reads the matching .editorconfig settings through editorconfig-core-qt and applies indent style, indent size and similar options. | src/decorators/EditorConfigAppDecorator.cpp, src/decorators/EditorConfigAppDecorator.h | `[{"at": "src/decorators/EditorConfigAppDecorator.cpp:57", "has": "EditorConfig::getFileSettings"}]` |  |  |  |  |  |
| Text search | funzionalità |  | Desktop editor |  | Search engine over a Scintilla document (plain, extended, Qt regular expressions) that iterates matches and replaces them. | src/Finder.cpp, src/Finder.h, src/QRegexSearch.cpp, src/QRegexSearch.h, src/SearchResultsCollector.cpp, src/SearchResultsCollector.h, src/ISearchResultsHandler.h | `[{"at": "src/Finder.cpp:161", "has": "int Finder::replaceAll"}, {"at": "src/Finder.cpp:150", "has": "replaceTarget"}]` |  |  |  |  |  |
| Export converters | funzionalità |  | Desktop editor |  | Turn the styled text of an editor (whole document or selection) into HTML or RTF, for export to a file or copy to the clipboard. | src/Converter.cpp, src/Converter.h, src/HtmlConverter.cpp, src/HtmlConverter.h, src/RtfConverter.cpp, src/RtfConverter.h | `[{"at": "src/HtmlConverter.cpp:72", "has": "HtmlConverter::convertRange"}, {"at": "src/RtfConverter.cpp:54", "has": "RtfConverter::convertRange"}]` |  |  |  |  |  |
| Link detection | funzionalità |  | Desktop editor |  | Editor decorator that marks URLs with an indicator and opens a URL in the default browser on Ctrl+click. | src/decorators/URLFinder.cpp, src/decorators/URLFinder.h | `[{"at": "src/decorators/URLFinder.cpp:140", "has": "IndicatorClick"}]` |  |  |  |  |  |
| Update checker | funzionalità |  | Desktop editor |  | Windows-only QSimpleUpdater check of updates.json on GitHub, enabled by the installer's AutoUpdate registry value, run on demand or 15 seconds after start when the last check is older than 7 days. | src/dialogs/MainWindow.cpp::checkForUpdates, src/dialogs/MainWindow.cpp::checkForUpdatesFinished, src/dialogs/MainWindow.cpp::initUpdateCheck, updates.json | `[{"at": "src/dialogs/MainWindow.cpp:2198", "has": "raw/master/updates.json"}, {"at": "src/dialogs/MainWindow.cpp:2240", "has": "registry.value(\"AutoUpdate\", 0)"}]` |  |  |  |  |  |
| Settings file | filesystem |  | Desktop editor | Desktop computer | NotepadNext INI file in the user's configuration location (QSettings with IniFormat as default): preferences, recent files, the current session, saved macros, workspace root and last update check. | src/ApplicationSettings.cpp, src/ApplicationSettings.h | `[{"at": "src/main.cpp:44", "has": "QSettings::setDefaultFormat(QSettings::IniFormat);"}, {"at": "src/ApplicationSettings.cpp:61", "has": "CREATE_SETTING(App, Translation"}]` |  |  |  |  |  |
| Session folder | filesystem |  | Desktop editor | Desktop computer | session folder under the application data location holding copies of unsaved and temporary buffers under random names. | src/SessionManager.cpp::sessionDirectory | `[{"at": "src/SessionManager.cpp:69", "has": "QStandardPaths::AppDataLocation"}]` |  |  |  |  |  |
| User text files | filesystem | external |  |  | Files and folders on the user's disk that are opened, saved, reloaded, browsed as a workspace or written by HTML/RTF export. |  | `[{"at": "src/ScintillaNext.cpp:682", "has": "file.open(QIODevice::ReadOnly)"}, {"at": "src/ScintillaNext.cpp:74", "has": "file.open(QIODevice::WriteOnly)"}]` | src/ScintillaNext.cpp:682, src/ScintillaNext.cpp:74, src/dialogs/MainWindow.cpp:1532 |  |  |  |  |
| EditorConfig files | filesystem | external |  |  | .editorconfig files in the folders above an opened file, read by editorconfig-core-qt. |  | `[{"at": "src/decorators/EditorConfigAppDecorator.cpp:57", "has": "EditorConfig::getFileSettings(editor->getFilePath())"}]` | src/decorators/EditorConfigAppDecorator.cpp:57 |  |  |  |  |
| Windows registry | filesystem | external |  |  | Windows registry key Software\NotepadNext\NotepadNext whose AutoUpdate value the NSIS installer writes (1 with the auto updater, 0 without) and the editor reads. |  | `[{"at": "installer/installer.nsi:251", "has": "\"AutoUpdate\" 1"}, {"at": "src/dialogs/MainWindow.cpp:2239", "has": "QSettings::NativeFormat"}]` | installer/installer.nsi:251, src/dialogs/MainWindow.cpp:2239 |  |  |  |  |
| CMake build and packaging | altro |  | Notepad Next |  | CMake project: fetches four git dependencies with CPM, builds the vendored Lua, Scintilla, Lexilla and uchardet libraries and the executable, generates translations, and defines the packaging targets (package, zip, installer, dmg, appimage). | CMakeLists.txt, src/CMakeLists.txt, thirdparty/CMakeLists.txt, cmake, deploy | `[{"at": "thirdparty/CMakeLists.txt:3", "has": "CPMAddPackage("}, {"at": "cmake/Packaging.cmake:2", "has": "PackagingWindows.cmake"}]` |  |  |  |  |  |
| Windows installer | altro |  | Notepad Next |  | NSIS script built by makensis into NotepadNext-<version>-Installer.exe; installs the program and writes the AutoUpdate registry value. | installer/installer.nsi, installer/utils.nsh | `[{"at": "installer/installer.nsi:174", "has": "Section \"Notepad Next\""}, {"at": "cmake/PackagingWindows.cmake:88", "has": "makensis"}]` |  |  |  |  |  |
| Build workflow | altro |  | Notepad Next |  | GitHub Actions matrix (Windows x64 and arm64, Linux, macOS Intel and Apple Silicon, Qt 6.5, 6.8, 6.10) that configures, builds and packages, uploads artifacts and, on a v* tag, drafts the GitHub release. | .github/workflows/build.yml | `[{"at": ".github/workflows/build.yml:1", "has": "Build Notepad Next"}, {"at": ".github/workflows/build.yml:230", "has": "gh release create"}]` |  |  |  |  |  |
| Release workflows | altro |  | Notepad Next |  | Create Release (manual: bumps the version, commits, tags and pushes) and Post Release (on a published release: opens reminder issues and publishes to WinGet). | .github/workflows/create_release.yml, .github/workflows/post_release.yml | `[{"at": ".github/workflows/create_release.yml:39", "has": "git tag v"}, {"at": ".github/workflows/post_release.yml:28", "has": "winget-releaser"}]` |  |  |  |  |  |
| Translation update job | lavoro a orario |  | Notepad Next |  | Weekly workflow (Sunday 01:35 UTC, or by hand) that runs lupdate through the update_translations target and commits i18n/NotepadNext_en.ts. | .github/workflows/lupdate.yml | `[{"at": ".github/workflows/lupdate.yml:6", "has": "cron: '35 1 * * 0'"}, {"at": ".github/workflows/lupdate.yml:29", "has": "update_translations"}]` |  |  |  |  |  |
| Translation sources | altro |  | Notepad Next |  | Qt Linguist .ts files (English source and translations) compiled into the executable, and the Crowdin mapping of the source file to the translated files. | i18n, crowdin.yml | `[{"at": "crowdin.yml:2", "has": "/i18n/NotepadNext_en.ts"}, {"at": "src/CMakeLists.txt:200", "has": "qt_add_translations(NotepadNext"}]` |  |  |  |  |  |
| GitHub | servizio o API | external |  |  | Hosts dail8859/NotepadNext with its releases and the updates.json manifest, and the git repositories of the CPM dependencies. |  | `[{"at": "src/dialogs/MainWindow.cpp:2198", "has": "https://github.com/dail8859/NotepadNext/raw/master/updates.json"}, {"at": "thirdparty/CMakeLists.txt:6", "has": "GITHUB_REPOSITORY"}]` | src/dialogs/MainWindow.cpp:2198, thirdparty/CMakeLists.txt:6, cmake/PackagingLinux.cmake:83, .github/workflows/build.yml:230 | github | provider | hosts the repository, updates.json, the releases, the CPM git dependencies and the linuxdeploy tools | HTTPS GET of raw updates.json by QSimpleUpdater; git fetch by CPM at configure time; wget of linuxdeploy; gh CLI in the workflows |
| Github Actions | servizio o API | external |  |  | Runs the six workflows of .github/workflows. |  | `[{"at": ".github/workflows/build.yml:103", "has": "runs-on: ${{ matrix.os }}"}]` | .github/workflows/build.yml:3, .github/workflows/lupdate.yml:5 | github.actions | provider | CI runners for the build matrix, translation updates and release automation | workflow files triggered by push, tag, pull request, schedule, release and manual dispatch |
| WinGet | servizio o API | external |  |  | Windows Package Manager community repository. |  | `[{"at": ".github/workflows/post_release.yml:30", "has": "identifier: dail8859.NotepadNext"}]` | .github/workflows/post_release.yml:28 |  | piattaforma di integrazione | Windows package manager catalog where the release is published as dail8859.NotepadNext | vedantmgoyal2009/winget-releaser action in the Post Release workflow |
| Crowdin | servizio o API | external |  |  | Localization service configured by crowdin.yml. |  | `[{"at": "crowdin.yml:3", "has": "NotepadNext_%two_letters_code%.ts"}]` | crowdin.yml:2 | crowdin | piattaforma di integrazione | translation platform for the interface strings | reads the source file and writes the translated .ts files named in crowdin.yml; no code of the project calls it |

## 4. Flows

### File opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, Main window, Document manager, User text files, Lua scripting engine, EditorConfig support, EditorConfig files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | File > Open and a choice in the file dialog |

**Effects**

| node | what |
| --- | --- |
| Document manager | a new editor holds the file with its language lexer and EditorConfig options |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window | Open action and selected file paths | attiva | src/dialogs/MainWindow.cpp:127 | &MainWindow::openFileDialog |
| 2 | Main window | Document manager | file path to open | chiama | src/dialogs/MainWindow.cpp:1220 | createEditorFromFile(filePath) |
| 3 | User text files | Document manager | file bytes, BOM and encoding | legge | src/ScintillaNext.cpp:682 | file.open(QIODevice::ReadOnly) |
| 4 | Document manager | Main window | editorCreated signal with the new editor | attiva | src/EditorManager.cpp:186 | emit editorCreated(editor); |
| 5 | Main window | Lua scripting engine | editor to classify by extension or first 64 characters, then the language name to apply | chiama | src/dialogs/MainWindow.cpp:1857 | app->detectLanguage(editor) |
| 6 | Lua scripting engine | Document manager | Lexilla lexer, keywords and styles of the language | scrive | src/NotepadNextApplication.cpp:288 | editor->setILexer |
| 7 | Document manager | EditorConfig support | editorCreated signal with the file path | attiva | src/decorators/EditorConfigAppDecorator.cpp:49 | EditorManager::editorCreated |
| 8 | EditorConfig files | EditorConfig support | indent_style, indent_size and other properties for the file | legge | src/decorators/EditorConfigAppDecorator.cpp:57 | EditorConfig::getFileSettings |
| 9 | EditorConfig support | Document manager | use tabs and indent width | scrive | src/decorators/EditorConfigAppDecorator.cpp:65 | editor->setUseTabs(true) |

### File saving

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Main window, Document manager, User text files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | File > Save or Save As |

**Effects**

| node | what |
| --- | --- |
| User text files | the document text, with its BOM, written to the file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window | Save or Save As action | attiva | src/dialogs/MainWindow.cpp:161 | &MainWindow::saveCurrentFile |
| 2 | Main window | Document manager | save of the current editor, or save as with the chosen path | chiama | src/dialogs/MainWindow.cpp:1423 | editor->save() |
| 3 | Document manager | User text files | document bytes with the BOM | scrive | src/ScintillaNext.cpp:74 | file.open(QIODevice::WriteOnly) |

### Session saving

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Main window, Application core, Session manager, Settings file, Session folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Application core | autosave timer every 60 seconds |
| controllo dell'interfaccia | Main window | the main window is about to close |

**Effects**

| node | what |
| --- | --- |
| Settings file | CurrentSession/OpenedFiles array and the recent files list |
| Session folder | copies of unsaved and temporary buffers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main window | Application core | aboutToClose signal | attiva | src/NotepadNextApplication.cpp:497 | MainWindow::aboutToClose |
| 2 | Application core | Settings file | App/RecentFilesList | scrive | src/NotepadNextApplication.cpp:467 | App/RecentFilesList |
| 3 | Application core | Session manager | the window whose editors are saved, with the file types enabled in the settings | chiama | src/NotepadNextApplication.cpp:480 | getSessionManager()->saveSession(window) |
| 4 | Session manager | Settings file | per editor: type, file path, session file name, language and view state | scrive | src/SessionManager.cpp:143 | beginWriteArray("OpenedFiles") |
| 5 | Session manager | Session folder | copy of an unsaved or temporary buffer | scrive | src/SessionManager.cpp:79 | saveCopyAs(sessionDirectory() |

### Session restore

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Application core, Session manager, Settings file, Session folder, User text files, Document manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application core | application start with the restore previous session preference on |

**Effects**

| node | what |
| --- | --- |
| Document manager | editors of the previous session open again with their view state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings file | Application core | App/RestorePreviousSession | legge | src/NotepadNextApplication.cpp:191 | settings->restorePreviousSession() |
| 2 | Application core | Session manager | the main window to fill | chiama | src/NotepadNextApplication.cpp:194 | sessionManager->loadSession(window) |
| 3 | Settings file | Session manager | CurrentSession/OpenedFiles entries | legge | src/SessionManager.cpp:190 | beginReadArray("OpenedFiles") |
| 4 | Session folder | Session manager | saved copy of an unsaved or temporary buffer | legge | src/SessionManager.cpp:306 | sessionDirectory().filePath(sessionFileName) |
| 5 | User text files | Session manager | content of a saved file still on disk | legge | src/SessionManager.cpp:267 | ScintillaNext::fromFile(filePath) |
| 6 | Session manager | Document manager | restored editor | chiama | src/SessionManager.cpp:275 | manageEditor(editor) |

### File opening from another launch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | User, Desktop computer, Application core, Single-instance messaging, Main window, Document manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | User | starts NotepadNext with file arguments while an instance is running |
| evento del sistema operativo | Desktop computer | macOS file-open event (Finder, Dock) |

**Effects**

| node | what |
| --- | --- |
| Document manager | the files open in the running instance's window |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Application core | process start with file paths; the second instance is not primary | attiva | src/main.cpp:56 | app.isPrimary() |
| 2 | Application core | Single-instance messaging | command-line arguments with absolute file paths | chiama | src/main.cpp:64 | app.sendInfoToPrimaryInstance() |
| 3 | Single-instance messaging | Main window | file paths parsed from the received message | chiama | src/NotepadNextApplication.cpp:406 | openFiles(parser.positionalArguments()) |
| 4 | Desktop computer | Application core | QFileOpenEvent with a file path | attiva | src/NotepadNextApplication.cpp:439 | QFileOpenEvent |
| 5 | Application core | Main window | file path to open | chiama | src/NotepadNextApplication.cpp:456 | window->openFile |
| 6 | Main window | Document manager | file path to open | chiama | src/dialogs/MainWindow.cpp:1220 | createEditorFromFile(filePath) |

### Text search and replace

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Main window, Find, Text search, Document manager, Search Results |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Search > Find, then Find All or Replace All |

**Effects**

| node | what |
| --- | --- |
| Document manager | matches replaced in the document |
| Search Results | matches listed per file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window | Find action | attiva | src/dialogs/MainWindow.cpp:406 | actionFind |
| 2 | Main window | Find | search results handler and the current editor | chiama | src/dialogs/MainWindow.cpp:1657 | new FindReplaceDialog |
| 3 | Find | Text search | search text, options and replacement text | chiama | src/dialogs/FindReplaceDialog.cpp:361 | finder->replaceAll(replaceText) |
| 4 | Text search | Document manager | replacement of each matched target | scrive | src/Finder.cpp:150 | replaceTarget |
| 5 | Find | Search Results | file entry and matched line, line number and match range | chiama | src/dialogs/FindReplaceDialog.cpp:300 | searchResultsHandler->newResultsEntry |
| 6 | Search Results | Main window | activated match: editor, line and range to select | attiva | src/dialogs/MainWindow.cpp:396 | SearchResultsDock::searchResultActivated |

### Macro recording

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Main window, Macro recorder, Document manager, Save Macro, Settings file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Macro > Start Recording, edits, Stop Recording, Save Current Recorded Macro |

**Effects**

| node | what |
| --- | --- |
| Settings file | Macros array with the named macro, written when the macro manager is destroyed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window | start or stop recording | attiva | src/dialogs/MainWindow.cpp:809 | actionMacroRecording |
| 2 | Main window | Macro recorder | current editor to record | chiama | src/dialogs/MainWindow.cpp:811 | macroManager.startRecording(currentEditor()) |
| 3 | Document manager | Macro recorder | recorded Scintilla message with its parameters | trasferisce | src/MacroRecorder.cpp:35 | ScintillaNext::macroRecord |
| 4 | Main window | Save Macro | request for the macro name | chiama | src/dialogs/MainWindow.cpp:843 | MacroSaveDialog macroSaveDialog |
| 5 | Save Macro | Macro recorder | macro name | trasferisce | src/dialogs/MainWindow.cpp:858 | saveCurrentMacro(macroSaveDialog.getName()) |
| 6 | Macro recorder | Settings file | saved macros | scrive | src/MacroManager.cpp:111 | beginWriteArray("Macros") |

### Macro playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Main window, Run a Macro Multiple Times, Macro recorder, Settings file, Document manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Macro > Run a Macro Multiple Times and Run |

**Effects**

| node | what |
| --- | --- |
| Document manager | the macro steps applied to the current editor in one undo action |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window | Run a Macro Multiple Times action | attiva | src/dialogs/MainWindow.cpp:867 | actionRunMacroMultipleTimes |
| 2 | Main window | Run a Macro Multiple Times | the macro manager with the available macros | chiama | src/dialogs/MainWindow.cpp:871 | new MacroRunDialog(this, &macroManager) |
| 3 | Settings file | Macro recorder | saved macros | legge | src/MacroManager.cpp:87 | beginReadArray("Macros") |
| 4 | Run a Macro Multiple Times | Macro recorder | chosen macro and repeat count | attiva | src/dialogs/MainWindow.cpp:875 | macro->replay(currentEditor(), times) |
| 5 | Macro recorder | Document manager | each recorded Scintilla message | scrive | src/Macro.cpp:72 | step.replay(editor) |

### Lua console command

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | User, Lua Console, Lua scripting engine, Document manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | types a Lua statement and presses Return |

**Effects**

| node | what |
| --- | --- |
| Document manager | the current editor changed by the statement's Scintilla calls |
| Lua Console | print output and errors shown in the console |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Lua Console | Lua statement | attiva | src/docks/LuaConsoleDock.cpp:345 | Qt::Key_Return |
| 2 | Lua Console | Lua scripting engine | statement text | chiama | src/docks/LuaConsoleDock.cpp:338 | LuaExtension::Instance().OnExecute |
| 3 | Lua scripting engine | Document manager | Scintilla message with its parameters | scrive | src/LuaExtension.cpp:386 | editor->send(func.value, params[0], params[1]) |
| 4 | Lua scripting engine | Lua Console | print output | trasferisce | src/docks/LuaConsoleDock.cpp:94 | cf_global_print |

### Workspace folder browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, Main window, Folder as Workspace, Settings file, User text files, Document manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | File > Open Folder as Workspace, then a double-click on a file |

**Effects**

| node | what |
| --- | --- |
| Settings file | FolderAsWorkspace/RootPath |
| Document manager | the double-clicked file opens in an editor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window | Open Folder as Workspace action and chosen folder | attiva | src/dialogs/MainWindow.cpp:155 | actionOpenFolderasWorkspace |
| 2 | Main window | Folder as Workspace | root folder | chiama | src/dialogs/MainWindow.cpp:1294 | fawDock->setRootPath(dir) |
| 3 | Folder as Workspace | Settings file | root folder | scrive | src/docks/FolderAsWorkspaceDock.cpp:122 | settings.set(rootPathSetting, dir) |
| 4 | User text files | Folder as Workspace | folder tree | legge | src/docks/FolderAsWorkspaceDock.cpp:124 | model->setRootPath(dir) |
| 5 | Folder as Workspace | Main window | absolute path of the double-clicked file | attiva | src/docks/FolderAsWorkspaceDock.cpp:99 | emit fileDoubleClicked |
| 6 | Main window | Document manager | file path to open | chiama | src/dialogs/MainWindow.cpp:1220 | createEditorFromFile(filePath) |

### HTML or RTF export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Main window, Export converters, User text files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | File > Export > HTML or RTF and a file name |

**Effects**

| node | what |
| --- | --- |
| User text files | an .html or .rtf file with the styled document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window | Export as HTML or RTF action | attiva | src/dialogs/MainWindow.cpp:167 | actionExportHtml |
| 2 | Main window | Export converters | text stream of the chosen file and the current editor | chiama | src/dialogs/MainWindow.cpp:1535 | converter->convert(s) |
| 3 | Export converters | User text files | HTML with per-style CSS, or RTF | scrive | src/HtmlConverter.cpp:37 | stream << ".s" << style |

### Document printing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Main window, Print preview, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | File > Print |

**Effects**

| node | what |
| --- | --- |
| Desktop computer | pages sent to the chosen printer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window | Print action | attiva | src/dialogs/MainWindow.cpp:177 | actionPrint |
| 2 | Main window | Print preview | current editor and half-inch margins | chiama | src/dialogs/MainWindow.cpp:1620 | EditorPrintPreviewRenderer renderer(currentEditor()) |
| 3 | Print preview | Desktop computer | formatted pages | trasferisce | src/EditorPrintPreviewRenderer.cpp:64 | editor->formatRange |

### Interface language selection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Main window, Preferences, Settings file, Translation manager, Translation sources |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Settings > Preferences and a language in the translation list |

**Effects**

| node | what |
| --- | --- |
| Main window | interface strings in the chosen language after the restart the dialog asks for |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window | Preferences action | attiva | src/dialogs/MainWindow.cpp:793 | actionPreferences |
| 2 | Main window | Preferences | application settings | chiama | src/dialogs/MainWindow.cpp:797 | new PreferencesDialog(app->getSettings(), this) |
| 3 | Preferences | Settings file | App/Translation | scrive | src/dialogs/PreferencesDialog.cpp:67 | settings->setTranslation |
| 4 | Settings file | Translation manager | App/Translation at the next start | legge | src/NotepadNextApplication.cpp:121 | translationManager->loadTranslation(settings->translation()) |
| 5 | Translation sources | Translation manager | compiled translation of the chosen locale from :/i18n/ | legge | src/TranslationManager.cpp:83 | translator->load(locale, filename |
| 6 | Translation manager | Main window | installed translator | attiva | src/TranslationManager.cpp:84 | QCoreApplication::installTranslator |

### Link opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Link detection, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | Ctrl+click on a highlighted URL in the text |

**Effects**

| node | what |
| --- | --- |
| Desktop computer | the URL opens in the default browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Link detection | indicator click with Ctrl | attiva | src/decorators/URLFinder.cpp:140 | Scintilla::Notification::IndicatorClick |
| 2 | Link detection | Desktop computer | URL text under the indicator | chiama | src/decorators/URLFinder.cpp:152 | QDesktopServices::openUrl(url) |

### Reload of a file changed on disk

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Desktop computer, Application core, Main window, Document manager, User text files, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Desktop computer | the application becomes active again |
| controllo dell'interfaccia | User | answers Yes to Reload File |

**Effects**

| node | what |
| --- | --- |
| Document manager | the editor reloaded from disk, or the change ignored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop computer | Application core | application state Active | attiva | src/NotepadNextApplication.cpp:175 | applicationStateChanged |
| 2 | Application core | Main window | focus regained | chiama | src/NotepadNextApplication.cpp:182 | window->focusIn() |
| 3 | Main window | Document manager | check of the current editor's file | chiama | src/dialogs/MainWindow.cpp:1956 | editor->checkFileForStateChange() |
| 4 | User text files | Document manager | existence and last-modified time, then the new content | legge | src/ScintillaNext.cpp:788 | fileInfo.lastModified() |
| 5 | User | Main window | answer to the reload question | attiva | src/dialogs/MainWindow.cpp:1964 | QMessageBox::question |
| 6 | Main window | Document manager | reload request | chiama | src/dialogs/MainWindow.cpp:1967 | editor->reload() |

### Update check

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | User, Update checker, Windows registry, Settings file, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Update checker | 15 seconds after start on Windows, when the last check is older than 7 days |
| controllo dell'interfaccia | User | Help > Check for Updates |

**Effects**

| node | what |
| --- | --- |
| Settings file | App/LastUpdateCheck set to now |
| Update checker | QSimpleUpdater offers the new installer, or a no-update message on a manual check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Windows registry | Update checker | AutoUpdate value; 0 disables the check | legge | src/dialogs/MainWindow.cpp:2240 | registry.value("AutoUpdate", 0) |
| 2 | User | Update checker | Check for Updates action | attiva | src/dialogs/MainWindow.cpp:2245 | actionCheckForUpdates |
| 3 | Settings file | Update checker | App/LastUpdateCheck | legge | src/dialogs/MainWindow.cpp:2250 | App/LastUpdateCheck |
| 4 | Update checker | GitHub | HTTPS GET of updates.json (windows or windows-arm64 key) | chiama | src/dialogs/MainWindow.cpp:2208 | QSimpleUpdater::getInstance()->checkForUpdates(url) |
| 5 | GitHub | Update checker | latest-version and download-url of the installer | trasferisce | src/dialogs/MainWindow.cpp:2227 | getUpdateAvailable(url) |
| 6 | Update checker | Settings file | App/LastUpdateCheck | scrive | src/dialogs/MainWindow.cpp:2218 | App/LastUpdateCheck |

### Windows installation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | User, Windows installer, Desktop computer, Windows registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | User | runs NotepadNext-<version>-Installer.exe |

**Effects**

| node | what |
| --- | --- |
| Desktop computer | program files in the install folder |
| Windows registry | AutoUpdate 1 with the auto updater section, 0 without |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Windows installer | chosen sections and install scope | attiva | installer/installer.nsi:174 | Section "Notepad Next" |
| 2 | Windows installer | Desktop computer | program files | scrive | installer/installer.nsi:176 | SetOutPath $INSTDIR |
| 3 | Windows installer | Windows registry | AutoUpdate value | scrive | installer/installer.nsi:251 | "AutoUpdate" 1 |

### Build and release draft

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Build workflow, CMake build and packaging, GitHub, Windows installer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to master, a tag, a pull request or a manual run |

**Effects**

| node | what |
| --- | --- |
| Build workflow | zip, installer, DMG and AppImage artifacts per platform and Qt version |
| GitHub | on a v* tag of dail8859/NotepadNext, a draft release with the Qt 6.5 (and arm64 Qt 6.8) packages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build workflow | matrix job on each runner | attiva | .github/workflows/build.yml:103 | runs-on: ${{ matrix.os }} |
| 2 | Build workflow | CMake build and packaging | configure with APP_DISTRIBUTION, build, then the package, zip, installer, dmg or appimage targets | chiama | .github/workflows/build.yml:170 | cmake --build build --parallel |
| 3 | GitHub | CMake build and packaging | sources of the CPM git dependencies at their tags | legge | thirdparty/CMakeLists.txt:6 | GITHUB_REPOSITORY githubuser0xFFFF/Qt-Advanced-Docking-System |
| 4 | CMake build and packaging | Windows installer | makensis run on installer.nsi | chiama | cmake/PackagingWindows.cmake:88 | makensis |
| 5 | Windows installer | Build workflow | NotepadNext installer executable as an artifact | trasferisce | .github/workflows/build.yml:197 | installer/NotepadNext*.exe |
| 6 | Build workflow | GitHub | draft release and uploaded packages | scrive | .github/workflows/build.yml:230 | gh release create |

### Release publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Release workflows, CMake build and packaging, GitHub, WinGet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | runs Create Release with the new version |
| evento del repository | GitHub | a release is published |

**Effects**

| node | what |
| --- | --- |
| GitHub | version commit and v<version> tag pushed; reminder issues for the Windows updates.json, Flathub and Homebrew |
| WinGet | manifest update for dail8859.NotepadNext |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Release workflows | new version number | attiva | .github/workflows/create_release.yml:7 | version: |
| 2 | Release workflows | CMake build and packaging | VERSION in CMakeLists.txt | scrive | .github/workflows/create_release.yml:24 | CMakeLists.txt |
| 3 | Release workflows | GitHub | release commit and v<version> tag | scrive | .github/workflows/create_release.yml:43 | git push origin master --tags |
| 4 | GitHub | Release workflows | released event with the tag name | attiva | .github/workflows/post_release.yml:5 | types: [released] |
| 5 | Release workflows | GitHub | reminder issues for Windows updates.json, Flathub and Homebrew | scrive | .github/workflows/post_release.yml:16 | gh issue create |
| 6 | Release workflows | WinGet | release of dail8859.NotepadNext | scrive | .github/workflows/post_release.yml:28 | winget-releaser |

### Translation file update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Translation update job, CMake build and packaging, Translation sources, GitHub, Crowdin |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Translation update job | weekly cron or manual run |

**Effects**

| node | what |
| --- | --- |
| GitHub | commit of i18n/NotepadNext_en.ts |
| Crowdin | new source strings to translate |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Translation update job | CMake build and packaging | update_translations target | chiama | .github/workflows/lupdate.yml:29 | cmake --build build --target update_translations |
| 2 | CMake build and packaging | Translation sources | strings extracted by lupdate into the .ts files | scrive | src/CMakeLists.txt:200 | qt_add_translations(NotepadNext |
| 3 | Translation update job | GitHub | commit of the English source file | scrive | .github/workflows/lupdate.yml:35 | i18n/NotepadNext_en.ts |
| 4 | Translation sources | Crowdin | English source strings; translations come back as NotepadNext_<code>.ts | legge | crowdin.yml:2 | /i18n/NotepadNext_en.ts |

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
| cmake-target | src | src/CMakeLists.txt |
| cmake-target | thirdparty/lua | thirdparty/lua/CMakeLists.txt |
| cmake-target | thirdparty/scintilla | thirdparty/scintilla/CMakeLists.txt |
| cmake-target | thirdparty/lexilla | thirdparty/lexilla/CMakeLists.txt |
| cmake-target | thirdparty/uchardet | thirdparty/uchardet/CMakeLists.txt |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NotepadNext | desktop | src | cmake | src/CMakeLists.txt |  | c++, cmake, lua, xml, css | `[{"tool": "cmake", "version": "3.21", "declared_in": "CMakeLists.txt:1"}, {"tool": "c++", "version": "20", "declared_in": "CMakeLists.txt:13"}, {"tool": "qt", "version": "6", "declared_in": "CMakeLists.txt:31"}, {"tool": "qt", "version": "6.5", "declared_in": ".github/workflows/build.yml:13"}, {"tool": "qt", "version": "6.5, 6.8, 6.10 (build matrix)", "declared_in": ".github/workflows/build.yml:24"}, {"tool": "qt", "version": "6.8 (Windows arm64 release)", "declared_in": ".github/workflows/build.yml:222"}, {"tool": "qt", "version": "6.5", "declared_in": ".github/workflows/lupdate.yml:21"}, {"tool": "nsis", "version": "3.11", "declared_in": ".github/workflows/build.yml:141"}, {"tool": "macos-deployment-target", "version": "11.0 to 14.0 by runner and Qt version", "declared_in": ".github/workflows/build.yml:64"}]` | c++20, cmake, cpm, ninja, qt6, qt-core, qt-gui, qt-widgets, qt-network, qt-printsupport, qt-core5compat, qt-linguist, lua, scintilla, lexilla, uchardet, qt-advanced-docking-system, qsimpleupdater, singleapplication, editorconfig-core-qt, windeployqt, nsis, 7-zip, macdeployqt, linuxdeploy, appimage, github-actions, crowdin | `{"command": "NotepadNext", "declared_in": "deploy/linux/NotepadNext.desktop:3", "port": null}` |  | yes | Notepad Next, a cross-platform Qt 6 / C++ desktop text editor: the one executable target, with its dialogs, docks, Lua language definitions and translations. |
| lua | library | thirdparty/lua | cmake | thirdparty/lua/CMakeLists.txt |  | c, cmake |  | c, cmake, lua |  |  | no | Vendored Lua interpreter, built as a static library linked into the editor. |
| scintilla | library | thirdparty/scintilla | cmake | thirdparty/scintilla/CMakeLists.txt |  | c++, cmake | `[{"tool": "qt", "version": "6", "declared_in": "thirdparty/scintilla/CMakeLists.txt:76"}]` | c++, cmake, qt6, qt-widgets, qt-core5compat, scintilla |  |  | no | Vendored Scintilla editing component with its Qt bindings, built as a static library. |
| lexilla | library | thirdparty/lexilla | cmake | thirdparty/lexilla/CMakeLists.txt |  | c++, cmake |  | c++, cmake, lexilla |  |  | no | Vendored Lexilla lexers for Scintilla, built as a static library. |
| uchardet | library | thirdparty/uchardet | cmake | thirdparty/uchardet/CMakeLists.txt |  | c++, cmake |  | c++, cmake, uchardet |  |  | no | Vendored uchardet character encoding detector, built as a static library. |

## 7. Edges between modules

| kind | from | to | at | note |
| --- | --- | --- | --- | --- |
| link | NotepadNext | lua | src/CMakeLists.txt:240 |  |
| link | NotepadNext | lexilla | src/CMakeLists.txt:241 |  |
| link | NotepadNext | scintilla | src/CMakeLists.txt:242 |  |
| link | NotepadNext | uchardet | src/CMakeLists.txt:243 | linked and its header included (src/ScintillaNext.cpp:25), but no uchardet function is called |
| link | lexilla | scintilla | thirdparty/CMakeLists.txt:42 |  |

## 8. External services and projects

| name | type | declared_in | registry | url | used_by |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | src/dialogs/MainWindow.cpp:2198, thirdparty/CMakeLists.txt:6, thirdparty/CMakeLists.txt:16, thirdparty/CMakeLists.txt:26, thirdparty/CMakeLists.txt:33, cmake/PackagingLinux.cmake:83, cmake/PackagingLinux.cmake:85, cmake/PackagingLinux.cmake:9 | github | https://github.com/dail8859/NotepadNext/raw/master/updates.json | src/dialogs/MainWindow.cpp::MainWindow::checkForUpdates, thirdparty/CMakeLists.txt, cmake/PackagingLinux.cmake, .github/workflows/build.yml, .github/workflows/post_release.yml, .github/workflows/create_release.yml, .github/workflows/lupdate.yml |
|  | servizio o API | .github/workflows/build.yml, .github/workflows/lupdate.yml, .github/workflows/create_release.yml, .github/workflows/post_release.yml, .github/workflows/codespell.yml, .github/workflows/label.yml | github.actions |  |  |
|  | servizio o API | crowdin.yml:2 | crowdin |  | crowdin.yml |
| WinGet | servizio o API | .github/workflows/post_release.yml:28, .github/workflows/post_release.yml:30 |  |  | .github/workflows/post_release.yml |

## 9. Entry points

### route

None.

### main

| module | symbol | at |
| --- | --- | --- |
| NotepadNext | src/main.cpp::main | src/main.cpp:28 |

### cli

| module | command | role | handler | at |
| --- | --- | --- | --- | --- |
| NotepadNext | NotepadNext [files...] | open the given files; --translation overrides the language, --reset-settings backs up and clears the settings, -n places the cursor on a line, --workspace opens a folder as workspace | src/NotepadNextApplication.cpp::parseCommandLine | src/NotepadNextApplication.cpp:61 |

### ipc

| module | method | transport | handler | at |
| --- | --- | --- | --- | --- |
| NotepadNext | receivedMessage (arguments of a second launch) | SingleApplication local socket | src/NotepadNextApplication.cpp::NotepadNextApplication::receiveInfoFromSecondaryInstance | src/NotepadNextApplication.cpp:173 |

### event

| name | kind | module | handler | at |
| --- | --- | --- | --- | --- |
| QFileOpenEvent (macOS Finder and Dock) | os_file_open | NotepadNext | src/NotepadNextApplication.cpp::NotepadNextApplication::event | src/NotepadNextApplication.cpp:438 |
| applicationStateChanged to Active: check open files for changes on disk | application_activated | NotepadNext | src/dialogs/MainWindow.cpp::MainWindow::focusIn | src/NotepadNextApplication.cpp:175 |
| files or text dropped on the main window | drop | NotepadNext | src/dialogs/MainWindow.cpp::MainWindow::dropEvent | src/dialogs/MainWindow.cpp:2319 |

### scheduled

| name | module | interval | handler | at |
| --- | --- | --- | --- | --- |
| session autosave | NotepadNext | 60s | src/NotepadNextApplication.cpp::NotepadNextApplication::saveSession | src/NotepadNextApplication.cpp:501 |
| update check 15 seconds after start when the last one is older than 7 days (Windows builds: gated by AutoUpdate=1 in release, always enabled in QT_DEBUG) | NotepadNext | once, 15s after start | src/dialogs/MainWindow.cpp::MainWindow::checkForUpdates | src/dialogs/MainWindow.cpp:2248 |
| Update translation files workflow |  | weekly, Sunday 01:35 UTC | .github/workflows/lupdate.yml | .github/workflows/lupdate.yml:6 |

### test

None.

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | method | external | url | caller | at | note |
| --- | --- | --- | --- | --- | --- | --- |
| http | GET | GitHub | https://github.com/dail8859/NotepadNext/raw/master/updates.json | src/dialogs/MainWindow.cpp::MainWindow::checkForUpdates | src/dialogs/MainWindow.cpp:2208 | QSimpleUpdater; Windows builds only (#ifdef Q_OS_WIN at line 2195, gated by AutoUpdate=1 in release and always enabled in QT_DEBUG at line 2236); platform key windows-arm64 on ARM64 |
| git |  | GitHub | githubuser0xFFFF/Qt-Advanced-Docking-System, alex-spataru/QSimpleUpdater, itay-grudev/SingleApplication, editorconfig/editorconfig-core-qt | thirdparty/CMakeLists.txt | thirdparty/CMakeLists.txt:3 | CPMAddPackage fetches the four repositories at configure time, cached in CPM_SOURCE_CACHE |
| download |  | GitHub | https://github.com/linuxdeploy/linuxdeploy/releases/download/continuous/linuxdeploy-x86_64.AppImage | cmake/PackagingLinux.cmake | cmake/PackagingLinux.cmake:82 | download_linuxdeploy target, wget of linuxdeploy and linuxdeploy-plugin-qt |
| cli | gh release create / gh release upload | GitHub |  | .github/workflows/build.yml | .github/workflows/build.yml:230 |  |
| cli | gh issue create | GitHub |  | .github/workflows/post_release.yml | .github/workflows/post_release.yml:16 |  |
| github_action | vedantmgoyal2009/winget-releaser@v2 | WinGet |  | .github/workflows/post_release.yml | .github/workflows/post_release.yml:28 |  |
| browser_open |  | Desktop computer |  | src/decorators/URLFinder.cpp::URLFinder::notify | src/decorators/URLFinder.cpp:152 | Ctrl+click on a detected URL |
| process_spawn | explorer /select,<file> | Desktop computer |  | src/dialogs/MainWindow.cpp::MainWindow::MainWindow | src/dialogs/MainWindow.cpp:959 | Windows only |
| process_spawn | cmd /c start /d <folder> <App/TerminalCommand> | Desktop computer |  | src/dialogs/MainWindow.cpp::MainWindow::MainWindow | src/dialogs/MainWindow.cpp:969 | Windows only; the command comes from the App/TerminalCommand setting, default cmd |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| files/settings-ini | NotepadNext INI file in the user configuration location (QSettings default format IniFormat, organization and application NotepadNext): preferences, App/RecentFilesList, App/LastUpdateCheck, App/TerminalName, App/TerminalCommand, CurrentSession, Macros, FolderAsWorkspace/RootPath | src/main.cpp:44, src/ApplicationSettings.cpp:38, src/NotepadNextApplication.cpp:98 | filesystem | src/ApplicationSettings.cpp, src/NotepadNextApplication.cpp::NotepadNextApplication::saveSettings, src/SessionManager.cpp::SessionManager::saveSession, src/MacroManager.cpp::MacroManager::saveSettings, src/docks/FolderAsWorkspaceDock.cpp::FolderAsWorkspaceDock::setRootPath, src/dialogs/MainWindow.cpp::MainWindow::checkForUpdates, src/dialogs/PreferencesDialog.cpp | src/ApplicationSettings.cpp, src/NotepadNextApplication.cpp::NotepadNextApplication::loadSettings, src/SessionManager.cpp::SessionManager::loadSession, src/MacroManager.cpp::MacroManager::loadSettings, src/dialogs/MainWindow.cpp::MainWindow::initUpdateCheck |
| files/session | session folder under QStandardPaths::AppDataLocation with copies of unsaved and temporary buffers named at random | src/SessionManager.cpp:69 | filesystem | src/SessionManager.cpp::SessionManager::saveIntoSessionDirectory, src/SessionManager.cpp::SessionManager::clearDirectory | src/SessionManager.cpp::SessionManager::loadUnsavedFileDetails, src/SessionManager.cpp::SessionManager::loadTempFile |
| files/user-documents | the user's text files: opened, saved, saved as, copied, renamed, moved to trash, reloaded; HTML and RTF exports | src/ScintillaNext.cpp:74, src/ScintillaNext.cpp:682, src/dialogs/MainWindow.cpp:1532 | filesystem | src/ScintillaNext.cpp::ScintillaNext::save, src/ScintillaNext.cpp::ScintillaNext::saveAs, src/ScintillaNext.cpp::ScintillaNext::saveCopyAs, src/ScintillaNext.cpp::ScintillaNext::rename, src/ScintillaNext.cpp::ScintillaNext::moveToTrash, src/dialogs/MainWindow.cpp::MainWindow::exportAsFormat | src/ScintillaNext.cpp::ScintillaNext::readFromDisk, src/ScintillaNext.cpp::ScintillaNext::checkFileForStateChange, src/docks/FolderAsWorkspaceDock.cpp::FolderAsWorkspaceDock::setRootPath |
| registry/autoupdate | Windows registry value Software\NotepadNext\NotepadNext\AutoUpdate (DWORD) written by the NSIS installer and read with QSettings NativeFormat | installer/installer.nsi:251, installer/installer.nsi:258, src/dialogs/MainWindow.cpp:2239 | filesystem | installer/installer.nsi:251, installer/installer.nsi:258 | src/dialogs/MainWindow.cpp::MainWindow::initUpdateCheck |
| files/editorconfig | .editorconfig files above an opened file, read by editorconfig-core-qt | src/decorators/EditorConfigAppDecorator.cpp:57 | filesystem |  | src/decorators/EditorConfigAppDecorator.cpp::EditorConfigAppDecorator::doEditorConfig |

## 13. Configuration

| name | at | keys | note |
| --- | --- | --- | --- |
| CMake cache variables | CMakeLists.txt:9 | APP_DISTRIBUTION, CPM_SOURCE_CACHE, APPIMAGE_UPDATE_INFORMATION | APP_DISTRIBUTION is shown in the about box and debug info; CPM_SOURCE_CACHE defaults to .cpm-cache (CMakeLists.txt:45); APPIMAGE_UPDATE_INFORMATION (cmake/PackagingLinux.cmake:9) is embedded in the AppImage |
| QMAKE environment variable for AppImage packaging | cmake/PackagingLinux.cmake:21 | QMAKE |  |
| EXTRA_DLL_DIR (never set) | cmake/PackagingWindows.cmake:25 | EXTRA_DLL_DIR |  |
| Command-line options | src/NotepadNextApplication.cpp:61 | translation, reset-settings, n, workspace |  |
| Lua language definitions | src/scripts.qrc |  | one Lua file per language in src/languages, loaded by src/scripts/init.lua and compiled into the executable as Qt resources |
| Crowdin file mapping | crowdin.yml:1 |  |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | needs | note | in_daodan | shell | targets | before | configured_in | from_docs | also_in | port | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | NotepadNext |  | . | sudo, apt-get, install, -y, libxkbcommon-dev, libxkbcommon-x11-0, fuse, libxcb-cursor-dev, libcups2-dev | ci | dichiarato | .github/workflows/build.yml:152 | sudo apt-get install -y libxkbcommon-dev libxkbcommon-x11-0 fuse libxcb-cursor-dev libcups2-dev | Installs the X11 keyboard, xcb-cursor, CUPS and FUSE packages the Linux build and AppImage need on the Ubuntu runner. | `{"tools": [{"name": "Qt (jurplel/install-qt-action, matrix qt_version, qt5compat)", "at": ".github/workflows/build.yml:112"}]}` | Linux matrix entries only (if: matrix.platform == 'linux', .github/workflows/build.yml:144); the same step writes DISTRIBUTION and EXTRA_PLATFORM_PLUGINS to GITHUB_ENV. | not measured |  |  |  |  |  |  |  |  |
| prepares | NotepadNext |  | . | cmake, -S, ., -B, build, -G, Ninja, -DCMAKE_BUILD_TYPE=Release, -DAPP_DISTRIBUTION=${DISTRIBUTION} | ci | dichiarato | .github/workflows/build.yml:162 | CMAKE_OPTS=(-S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DAPP_DISTRIBUTION="${DISTRIBUTION}") | Configures the Release build tree with Ninja, fetching the four CPM git dependencies and setting APP_DISTRIBUTION (AppImage on Linux, dmg on macOS, empty on Windows). | `{"env": [{"name": "DISTRIBUTION", "at": ".github/workflows/build.yml:146"}], "tools": [{"name": "cmake 3.21", "at": "CMakeLists.txt:1"}, {"name": "Qt 6 (Core, Gui, Widgets, Network, PrintSupport, Core5Compat, LinguistTools)", "at": "CMakeLists.txt:31"}, {"name": "Ninja", "at": ".github/workflows/build.yml:162"}, {"name": "git and network access for the CPM packages", "at": "thirdparty/CMakeLists.txt:3"}, {"name": "Visual Studio developer shell (Windows)", "at": ".github/workflows/build.yml:133"}]}` | Run by cmake "${CMAKE_OPTS[@]}" at .github/workflows/build.yml:166; on macOS line 164 adds -DCMAKE_OSX_ARCHITECTURES and -DCMAKE_OSX_DEPLOYMENT_TARGET from the matrix. | not measured | yes |  |  |  |  |  |  |  |
| builds | NotepadNext |  | . | cmake, --build, build, --parallel | ci | dichiarato | .github/workflows/build.yml:170 | cmake --build build --parallel | Compiles the NotepadNext executable with the vendored static libraries it links. |  |  | not measured |  | NotepadNext, lua, scintilla, lexilla, uchardet | `[{"root": ".", "argv": ["cmake", "-S", ".", "-B", "build", "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release", "-DAPP_DISTRIBUTION=${DISTRIBUTION}"], "declared_in": ".github/workflows/build.yml:162"}]` |  |  |  |  |  |
| builds | NotepadNext |  | . | cmake, --build, build, --target, package, zip, installer, --parallel | ci | dichiarato | .github/workflows/build.yml:174 | cmake --build build --target package zip installer --parallel | Windows packaging: copies the executable, LICENSE and (x64) OpenSSL DLLs to build/package and runs windeployqt, zips it to NotepadNext-v<version>.zip, and builds the NSIS installer from installer/installer.nsi. | `{"tools": [{"name": "windeployqt", "at": "cmake/PackagingWindows.cmake:68"}, {"name": "7z", "at": "cmake/PackagingWindows.cmake:76"}, {"name": "makensis (NSIS 3.11 in CI)", "at": "cmake/PackagingWindows.cmake:88"}]}` | Windows matrix entries only (.github/workflows/build.yml:173). | not measured |  | package, zip, installer | `[{"root": ".", "argv": ["cmake", "--build", "build", "--parallel"], "declared_in": ".github/workflows/build.yml:170"}]` | cmake/PackagingWindows.cmake:50 |  |  |  |  |
| builds | NotepadNext |  | . | cmake, --build, build, --target, dmg, --parallel | ci | dichiarato | .github/workflows/build.yml:179 | cmake --build build --target dmg --parallel | macOS packaging: installs the app bundle to build/install (install_local) and makes NotepadNext-v<version>.dmg with macdeployqt -dmg. | `{"tools": [{"name": "macdeployqt", "at": "cmake/PackagingMac.cmake:38"}]}` | macOS matrix entries only (.github/workflows/build.yml:177). | not measured |  | dmg | `[{"root": ".", "argv": ["cmake", "--build", "build", "--parallel"], "declared_in": ".github/workflows/build.yml:170"}]` | cmake/PackagingMac.cmake:40 |  |  |  |  |
| builds | NotepadNext |  | . | cmake, --build, build, --target, appimage, --parallel | ci | dichiarato | .github/workflows/build.yml:183 | cmake --build build --target appimage --parallel | Linux packaging: installs into build/AppDir (appdir), downloads linuxdeploy and its Qt plugin (download_linuxdeploy) and builds NotepadNext-v<version>-x86_64.AppImage with zsync update information. | `{"env": [{"name": "QMAKE", "at": "cmake/PackagingLinux.cmake:21"}], "tools": [{"name": "wget and network access to download linuxdeploy", "at": "cmake/PackagingLinux.cmake:82"}, {"name": "Qt 6 qmake", "at": "cmake/PackagingLinux.cmake:24"}]}` | Linux matrix entries only (.github/workflows/build.yml:182). | not measured |  | appimage | `[{"root": ".", "argv": ["cmake", "--build", "build", "--parallel"], "declared_in": ".github/workflows/build.yml:170"}]` | cmake/PackagingLinux.cmake:89 |  |  |  |  |
| prepares | NotepadNext |  | . | cmake, -S, ., -B, build, -DCMAKE_BUILD_TYPE=Release | ci | dichiarato | .github/workflows/lupdate.yml:26 | cmake -S . -B build -DCMAKE_BUILD_TYPE=Release | Configures the build tree of the weekly translation update job, before its update_translations target. | `{"tools": [{"name": "Qt 6.5 with qt5compat", "at": ".github/workflows/lupdate.yml:21"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| builds | NotepadNext |  | . | cmake, --build, build, --target, appdir | project | dichiarato | cmake/PackagingLinux.cmake:73 | add_custom_target(appdir | Installs the executable, desktop file and icon into build/AppDir/usr; the appimage target depends on it. |  | The target is declared; the build folder build is the one of .github/workflows/build.yml:162 and doc/Building.md:72. | not measured |  | appdir |  |  |  |  |  |  |
| prepares | NotepadNext |  | . | cmake, --build, build, --target, download_linuxdeploy | project | dichiarato | cmake/PackagingLinux.cmake:81 | add_custom_target(download_linuxdeploy | Downloads the continuous linuxdeploy and linuxdeploy-plugin-qt AppImages into the build folder and makes them executable. |  | Runs wget against GitHub releases (cmake/PackagingLinux.cmake:82-85); the appimage target depends on it. | not measured |  | download_linuxdeploy |  |  |  |  |  |  |
| builds | NotepadNext |  | . | cmake, --build, build, --target, install_local | project | dichiarato | cmake/PackagingMac.cmake:31 | add_custom_target(install_local | Installs the NotepadNext.app bundle with its icon into build/install; the dmg target depends on it. |  |  | not measured |  | install_local |  |  |  |  |  |  |
| builds | NotepadNext |  | . | cmake, --build, build, --target, dmg | project | dichiarato | cmake/PackagingMac.cmake:40 | add_custom_target(dmg | macOS packaging custom target: installs the app bundle via install_local and creates NotepadNext-v<version>.dmg with macdeployqt -dmg. | `{"tools": [{"name": "macdeployqt", "at": "cmake/PackagingMac.cmake:38"}]}` |  | not measured |  | dmg |  |  |  |  |  |  |
| builds | NotepadNext |  | . | cmake, --build, build, --target, package | project | dichiarato | cmake/PackagingWindows.cmake:50 | add_custom_target(package | Windows packaging custom target: copies NotepadNext.exe, LICENSE and (x64) OpenSSL DLLs into build/package and runs windeployqt. | `{"tools": [{"name": "windeployqt", "at": "cmake/PackagingWindows.cmake:68"}]}` |  | not measured |  | package |  |  |  |  |  |  |
| builds | NotepadNext |  | . | cmake, --build, build, --target, zip | project | dichiarato | cmake/PackagingWindows.cmake:72 | add_custom_target(zip | Windows zip custom target: packages build/package into NotepadNext-v<version>.zip (excluding OpenSSL DLLs) with 7z; depends on package. | `{"tools": [{"name": "7z", "at": "cmake/PackagingWindows.cmake:76"}]}` |  | not measured |  | zip |  |  |  |  |  |  |
| builds | NotepadNext |  | . | cmake, --build, build, --target, installer | project | dichiarato | cmake/PackagingWindows.cmake:84 | add_custom_target(installer | Windows installer custom target: builds the NSIS installer from installer/installer.nsi with makensis; depends on package. | `{"tools": [{"name": "makensis", "at": "cmake/PackagingWindows.cmake:88"}]}` |  | not measured |  | installer |  |  |  |  |  |  |
| prepares | NotepadNext |  | . | sudo, apt, install, -y, cmake, ninja-build, file, libxkbcommon-dev, libxkbcommon-x11-0, fuse, libxcb-cursor-dev, libcups2-dev, libglib2.0-0, libglib2.0-dev, libproxy1v5, libproxy-dev, qt6-base-dev, qt6-base-dev-tools, qt6-tools-dev, qt6-tools-dev-tools, qt6-wayland, qt6-wayland-dev, libqt6waylandclient6, qml6-module-qtwayland-compositor, libqt6core5compat6, libqt6core5compat6-dev, qt6-base-private-dev | project | dichiarato | doc/Building.md:47 | sudo apt install -y | Installs CMake, Ninja and the Qt 6 and X11/Wayland development packages for a local Ubuntu or Debian build. |  |  | not measured |  |  | `[{"root": ".", "argv": ["sudo", "apt", "update"], "declared_in": "doc/Building.md:46"}]` |  | yes |  |  |  |
| prepares | NotepadNext |  | . | cmake, -S, ., -B, build, -G, Ninja, -DCMAKE_BUILD_TYPE=Release, -DAPP_DISTRIBUTION=$DISTRIBUTION | project | dichiarato | doc/Building.md:72 | cmake -S . -B build | Configures a local Linux Release build with Ninja for AppImage packaging. | `{"env": [{"name": "DISTRIBUTION", "at": "doc/Building.md:43"}]}` | The command spans doc/Building.md:72-75. | not measured | yes |  |  |  | yes |  |  |  |
| builds | NotepadNext |  | . | cmake, --build, build, --target, appimage, --parallel | project | dichiarato | doc/Building.md:76 | cmake --build build --target appimage --parallel | Builds the executable and the AppImage locally on Linux. |  |  | not measured |  | appimage | `[{"root": ".", "argv": ["cmake", "-S", ".", "-B", "build", "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release", "-DAPP_DISTRIBUTION=$DISTRIBUTION"], "declared_in": "doc/Building.md:72"}]` | cmake/PackagingLinux.cmake:89 | yes |  |  |  |
| starts | NotepadNext | Main window | . | NotepadNext | project | dichiarato | deploy/linux/NotepadNext.desktop:3 | Exec=NotepadNext %f | Starts the installed editor; file arguments open in the running instance if there is one. |  | No TCP port. A second launch forwards its arguments to the primary instance and exits (src/main.cpp:64). | not measured |  |  |  |  |  | deploy/macos/info.plist:6 |  | desktop |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | env | shell | needs | rests_on | in_daodan | whole_system | port | surface | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | NotepadNext |  | . | cmake, -S, ., -B, build, -DAPP_DISTRIBUTION=AppImage | proposal | proposto | Configures the Linux build with QMAKE pointing to a Qt 6 qmake when the default qmake on PATH is absent or not Qt 6. | cmake/PackagingLinux.cmake:31 and :50 show this command only as an example string inside FATAL_ERROR messages when no Qt 6 qmake is found on PATH; it is not an executable build step or script, so it is proposed rather than declared. | `{"QMAKE": "$(which qmake6)"}` | yes | `{"env": [{"name": "QMAKE", "at": "cmake/PackagingLinux.cmake:21"}]}` | cmake/PackagingLinux.cmake:21, cmake/PackagingLinux.cmake:31, cmake/PackagingLinux.cmake:50 | not measured |  |  |  |  |
| starts |  | Main window | . | ./build/src/NotepadNext | proposal | proposto | Runs the freshly built editor from the build tree on Linux; on macOS the target is the app bundle build/src/NotepadNext.app, on Windows build/src/NotepadNext.exe. | The whole system is the one desktop executable; qt_add_executable in src/ puts it in build/src with a single-config generator, and doc/Building.md only names a Qt Creator run (Ctrl+R, doc/Building.md:36) for a local start. |  |  |  | src/CMakeLists.txt:1, CMakeLists.txt:48, doc/Building.md:72, deploy/linux/NotepadNext.desktop:3 | not measured | yes |  | desktop | `[{"root": ".", "argv": ["cmake", "-S", ".", "-B", "build", "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release", "-DAPP_DISTRIBUTION=$DISTRIBUTION"], "declared_in": "doc/Building.md:72"}, {"root": ".", "argv": ["cmake", "--build", "build", "--parallel"], "declared_in": ".github/workflows/build.yml:170"}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DISTRIBUTION | Shell variable passed to CMake as APP_DISTRIBUTION (AppImage on Linux, dmg on macOS, unset on Windows); shown in the about box and the debug info. | no | NotepadNext | prepares, builds | .github/workflows/build.yml:162, doc/Building.md:75 | no |  | `[{"where": "ci", "at": ".github/workflows/build.yml:146", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build.yml:157", "how": "literal"}, {"where": "docs", "at": "doc/Building.md:43", "how": "literal"}]` |
| EXTRA_PLATFORM_PLUGINS | Qt Wayland platform plugin name exported for the Linux build; no file of the repository reads it, so it can only reach the linuxdeploy Qt plugin through the environment. | no | NotepadNext | builds | .github/workflows/build.yml:148 | no |  | `[{"where": "ci", "at": ".github/workflows/build.yml:148", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build.yml:150", "how": "literal"}, {"where": "docs", "at": "doc/Building.md:44", "how": "literal"}]` |
| QMAKE | Path of a Qt 6 qmake for AppImage packaging; without it CMake looks for qmake on the PATH and stops if it is not Qt 6. It is also passed on to linuxdeploy. | no | NotepadNext | prepares, builds | cmake/PackagingLinux.cmake:21 | no | cmake/PackagingLinux.cmake:24 | `[{"where": "script", "at": "cmake/PackagingLinux.cmake:55", "how": "variable"}]` |
| LDAI_OUTPUT | AppImage file name NotepadNext-v<version>-x86_64.AppImage, passed to linuxdeploy by the appimage target. | no | NotepadNext | builds | cmake/PackagingLinux.cmake:13 | no |  | `[{"where": "script", "at": "cmake/PackagingLinux.cmake:13", "how": "literal"}]` |
| LDAI_UPDATE_INFORMATION | zsync update information (gh-releases-zsync of dail8859/NotepadNext) embedded by linuxdeploy in the AppImage, from the APPIMAGE_UPDATE_INFORMATION cache variable. | no | NotepadNext | builds | cmake/PackagingLinux.cmake:18 | no | cmake/PackagingLinux.cmake:9 | `[{"where": "script", "at": "cmake/PackagingLinux.cmake:18", "how": "variable"}]` |
| CPM_SOURCE_CACHE | Folder where CPM keeps the downloaded git dependencies; the root CMakeLists sets the cache variable to .cpm-cache before CPM.cmake is included, so the environment value is never used; only -DCPM_SOURCE_CACHE on the configure line changes it. | no | NotepadNext | prepares | cmake/CPM.cmake:158 | no | CMakeLists.txt:45 |  |
| QT_RELEASE_VER | Qt version (6.5) whose Windows, Linux and macOS artifacts are uploaded to the draft release. | no | NotepadNext | release | .github/workflows/build.yml:237 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:13", "how": "literal"}]` |
| QT_ARM64_RELEASE_VER | Qt version (6.8) of the Windows arm64 installer and zip uploaded to the draft release. | no | NotepadNext | release | .github/workflows/build.yml:248 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:222", "how": "literal"}]` |
| GITHUB_TOKEN | GitHub token of the workflow run, used by the gh CLI to create and upload the draft release and to open the post-release issues, and by the labeler. | yes | NotepadNext | release | .github/workflows/build.yml:230, .github/workflows/post_release.yml:16, .github/workflows/label.yml:22 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:221", "how": "secret"}, {"where": "ci", "at": ".github/workflows/post_release.yml:21", "how": "secret"}, {"where": "ci", "at": ".github/workflows/label.yml:22", "how": "secret"}]` |
| RELEASE_TAG | Tag of the published release, written in the titles of the reminder issues. | no | NotepadNext | release | .github/workflows/post_release.yml:16 | yes |  | `[{"where": "ci", "at": ".github/workflows/post_release.yml:22", "how": "variable"}]` |
| WINGET_TOKEN | Repository secret given as the token input of the winget-releaser action to open the WinGet manifest pull request. | yes | NotepadNext | release | .github/workflows/post_release.yml:31 | yes |  | `[{"where": "ci", "at": ".github/workflows/post_release.yml:31", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| the update checker is compiled only on Windows | src/dialogs/MainWindow.cpp:2195 and :2235 wrap checkForUpdates and initUpdateCheck in #ifdef Q_OS_WIN; QSimpleUpdater is linked by src/CMakeLists.txt:237; in release builds without the installer's AutoUpdate=1 registry value (zip package, other platforms) the action is disabled, while #ifdef QT_DEBUG at line 2236 always enables it |
| src/NppImporter.cpp is compiled but never used | src/CMakeLists.txt:81 compiles it and src/dialogs/MainWindow.h:31 includes its header, but no code creates or calls NppImporter |
| uchardet is linked and included but never called | src/CMakeLists.txt:243 links uchardet and src/ScintillaNext.cpp:25 includes uchardet.h; no uchardet_ function is called in src/ |
| Crowdin's side of the translation loop is outside the repository | only crowdin.yml:2-3 names the source and translation files; no workflow or code calls Crowdin, so how translated .ts files return is not seen |
| Flathub and Homebrew publication is manual | .github/workflows/post_release.yml:17-18 only opens reminder issues pointing to repositories outside this one |
| copy as HTML or RTF to the clipboard, column mode, inspectors and other editor decorators are not modelled as flows | they stay inside one editor (src/dialogs/MainWindow.cpp:1555, src/decorators/) and touch no store or external system |
| Codespell and Labeler workflows are not modelled | .github/workflows/codespell.yml:16 checks spelling of src and .github/workflows/label.yml:20 labels pull requests; neither touches the program |
| no automated test of the application | no add_test or enable_testing outside thirdparty; the only add_test is in thirdparty/uchardet, whose test folder is never added |

### Of the graph

| what | why |
| --- | --- |
| no HTTP routes and no automated test of the application | a native desktop editor; no add_test or enable_testing in the build files of the program, and the only add_test (thirdparty/uchardet/test/CMakeLists.txt:44) is in a folder no CMakeLists adds |
| the update checker is compiled only on Windows | src/dialogs/MainWindow.cpp:2195 and :2235 wrap it in #ifdef Q_OS_WIN; it runs only when the installer wrote AutoUpdate=1 |
| uchardet is linked but unused, NppImporter is compiled but unused | src/CMakeLists.txt:243 and :81; no call of uchardet_ functions nor of NppImporter in src/ |
| the CPM dependencies are not in the repository | thirdparty/CMakeLists.txt:3-35 fetches them from GitHub at configure time; their code and their own dependencies are not seen |
| PACKAGE_DIR is used before it is set | cmake/PackagingWindows.cmake:1 makes the directory ${PACKAGE_DIR} before line 2 sets it |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Notepad Next has no login | a local desktop editor; the only network call is the anonymous GET of updates.json (src/dialogs/MainWindow.cpp:2208) | no_login |
| NotepadNext | the editor has no tests | no add_test, enable_testing or test folder in the repository outside thirdparty, and no workflow runs tests | no_tests |
| NotepadNext | no UI test of the windows and dialogs | no UI test framework or test file in the repository | no_ui_tests |
| lua | the vendored Lua library has no tests in the build | thirdparty/lua holds only CMakeLists.txt, README and src/ | no_tests |
| scintilla | the vendored Scintilla tests are not built | thirdparty/scintilla/test is upstream's test folder; neither thirdparty/CMakeLists.txt nor thirdparty/scintilla/CMakeLists.txt adds it | no_tests |
| lexilla | the vendored Lexilla tests are not built | thirdparty/lexilla/test is upstream's test folder (built with its own makefiles); thirdparty/lexilla/CMakeLists.txt does not add it | no_tests |
| uchardet | the vendored uchardet tests are not built | thirdparty/uchardet/test/CMakeLists.txt:44 has add_test, but thirdparty/uchardet/CMakeLists.txt only builds the library and never adds the test folder | no_tests |
| lua | the vendored Lua library is not started | static library target (add_library(lua STATIC ...) in thirdparty/lua/CMakeLists.txt:67) linked into NotepadNext | not_started |
| scintilla | the vendored Scintilla library is not started | static library target (add_library(scintilla STATIC ...) in thirdparty/scintilla/CMakeLists.txt:51) linked into NotepadNext and lexilla | not_started |
| lexilla | the vendored Lexilla library is not started | static library target (add_library(lexilla STATIC ...) in thirdparty/lexilla/CMakeLists.txt:19) linked into NotepadNext | not_started |
| uchardet | the vendored uchardet library is not started | static library target (add_library(uchardet STATIC ...) in thirdparty/uchardet/CMakeLists.txt:6) linked into NotepadNext | not_started |
| NotepadNext | no debug command | doc/Building.md:24-25 lists the CDB debugger tools to install and doc/Building.md:36 runs the project from Qt Creator, but no debug command or launch configuration is declared | no_debug |
| NotepadNext | the update_translations target regenerates the .ts files | .github/workflows/lupdate.yml:29 runs cmake --build build --target update_translations, the lupdate target made by qt_add_translations (src/CMakeLists.txt:200), then commits i18n/NotepadNext_en.ts: it updates sources, it does not build, start or test | other_kind |
|  | release automation | .github/workflows/build.yml:230-269 drafts the release and uploads packages with gh; .github/workflows/create_release.yml:24-43 bumps the version, commits, tags and pushes; .github/workflows/post_release.yml:16-30 opens issues and publishes to WinGet | other_kind |
|  | spelling check and pull request labelling | .github/workflows/codespell.yml:16 runs codespell on src; .github/workflows/label.yml:20 runs actions/labeler | other_kind |
| NotepadNext | helper scripts with stale paths | scripts/GenerateEnums.py, scripts/RemoveShortcutTranslations.py and icon/svg_to_ico.bat are maintenance scripts no build or workflow runs; GenerateEnums.py points to src/scintilla and src/NotepadNext, and svg_to_ico.bat copies to ..\src\NotepadNext\icons\NotepadNext.png | other_kind |
| NotepadNext | no macOS local build instructions | doc/Building.md:81 says TODO; only the CI configure (.github/workflows/build.yml:164) shows the macOS options | not_established |
