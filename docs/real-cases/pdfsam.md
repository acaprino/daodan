# PDFsam Basic (`pdfsam`)

Written by `python tests/references/case_pages.py` from the references in `examples/pdfsam/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/torakiki/pdfsam |
| commit | a47cd53637eb8e7cfecd4b86a6e755b5fbad4a88 |
| licence | AGPL-3.0-or-later |
| why | Multi-module Java 25 and JavaFX desktop GUI application (21 Maven modules plus a nested C# WiX custom action) using JPMS, ServiceLoader SPI discovery, EventStudio messaging, Sejda/SAMBox PDF processing, Java Preferences persistence, and multi-platform packaging (MSI, MSIX, DEB, DMG). |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 59 |
| flows | 20 |
| flow steps | 124 |
| modules | 22 |
| entry points | 88 |
| routes joined to callers | 0 |
| external calls | 13 |
| stores | 13 |
| declared commands | 38 |
| proposed commands | 3 |
| environment variables | 18 |
| of which secret | 9 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PDFsam Basic | altro |  |  |  | Cross-platform JavaFX desktop application to merge, split, rotate, extract pages, insert pages, and alternate-mix PDF files, together with its local preferences store, installers, test suites, documentation, and CI/release automation. | . | `[{"at": "pom.xml:5", "has": "<artifactId>pdfsam-parent</artifactId>"}, {"at": "README.md:1", "has": "PDFsam (PDF Split And Merge)"}]` |  |  |  |  |  |
| Desktop application | applicazione |  | PDFsam Basic | Desktop computer | The Java 25 and JavaFX desktop GUI application integrating eight SPI-discovered PDF manipulation tools, Sejda/SAMBox PDF processing, workspace serialization, localization, themes, and optional update/news/premium lookups. | pdfsam-basic/src/main, pdfsam-gui/src/main, pdfsam-ui-components/src/main, pdfsam-core/src/main, pdfsam-model/src/main, pdfsam-service/src/main, pdfsam-i18n/src/main, pdfsam-i18n/po, pdfsam-themes/src/main, pdfsam-fonts/src/main, pdfsam-tools/pdfsam-merge/src/main, pdfsam-tools/pdfsam-simple-split/src/main, pdfsam-tools/pdfsam-split-by-size/src/main, pdfsam-tools/pdfsam-split-by-bookmarks/src/main, pdfsam-tools/pdfsam-alternate-mix/src/main, pdfsam-tools/pdfsam-rotate/src/main, pdfsam-tools/pdfsam-extract/src/main, pdfsam-tools/pdfsam-backpages/src/main | `[{"at": "pdfsam-basic/src/main/java/org/pdfsam/basic/App.java:53", "has": "Application.launch(PdfsamApp.class, args)"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:85", "has": "public class PdfsamApp extends Application"}]` |  |  |  |  |  |
| User preferences store | database |  | PDFsam Basic | Desktop computer | Local OS-backed key-value store accessed through java.util.prefs.Preferences (Windows Registry, macOS plist, or Linux userPrefs) holding application settings, window geometry, recent workspaces, read news markers, tool usage counts, sidebar tool order, and per-tool output prefixes. | pdfsam-persistence/src/main, pdfsam-gui/src/main/java/org/pdfsam/gui/configuration/PersistenceConfig.java | `[{"at": "pdfsam-persistence/src/main/java/org/pdfsam/persistence/PreferencesRepository.java:51", "has": "Preferences.userRoot().node(path)"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/configuration/PersistenceConfig.java:55", "has": "/org/pdfsam/stage"}]` |  |  |  |  |  |
| Installers and packaging | altro |  | PDFsam Basic |  | Release packaging descriptors, jlink/jpackage Maven profiles, portable launch scripts, Windows MSI (WiX + C# AddLine custom action) and MSIX manifests, macOS DMG notarization, Debian package control files, and third-party license notices. | pdfsam-basic/src/assembly, pdfsam-basic/src/deb, pdfsam-basic/src/dmg, pdfsam-basic/src/msi, pdfsam-basic/src/msix, pdfsam-basic/src/detached-sign.sh, pdfsam-basic/doc, pdfsam-basic/LICENSE.txt, pdfsam-basic/pom.xml | `[{"at": "pdfsam-basic/pom.xml:75", "has": "<id>jlink</id>"}, {"at": "pdfsam-basic/src/msi/pdfsam.wxs:5", "has": "Name=\"$(var.ProductName)\""}]` |  |  |  |  |  |
| Test suites and test support | altro |  | PDFsam Basic |  | JUnit 5 unit tests, ArchUnit cycle checks, TestFX JavaFX UI tests, and the shared pdfsam-test helper module. | pdfsam-test, pdfsam-basic/src/test, pdfsam-core/src/test, pdfsam-fonts/src/test, pdfsam-gui/src/test, pdfsam-i18n/src/test, pdfsam-model/src/test, pdfsam-persistence/src/test, pdfsam-service/src/test, pdfsam-ui-components/src/test, pdfsam-tools/pdfsam-merge/src/test, pdfsam-tools/pdfsam-simple-split/src/test, pdfsam-tools/pdfsam-split-by-size/src/test, pdfsam-tools/pdfsam-split-by-bookmarks/src/test, pdfsam-tools/pdfsam-alternate-mix/src/test, pdfsam-tools/pdfsam-rotate/src/test, pdfsam-tools/pdfsam-extract/src/test, pdfsam-tools/pdfsam-backpages/src/test | `[{"at": "pdfsam-test/pom.xml:12", "has": "<artifactId>pdfsam-test</artifactId>"}, {"at": "pdfsam-gui/src/test/java/org/pdfsam/gui/components/content/about/AboutPaneTest.java:34", "has": "ApplicationExtension"}]` |  |  |  |  |  |
| Documentation and developer assets | altro |  | PDFsam Basic |  | Project README, contribution guide, AGPL-3.0 license, publiccode.yml catalog metadata, IDE checkstyle/formatter configs, graphic assets, news HTML template, and gettext POT extraction script. | pdfsam-docs, README.md, CONTRIBUTING.md, LICENSE, publiccode.yml, pdfsam-i18n/extract-pot.sh, pdfsam-i18n/autopo.ooo | `[{"at": "pdfsam-docs/pom.xml:12", "has": "<artifactId>pdfsam-docs</artifactId>"}, {"at": "publiccode.yml:2", "has": "name: PDFsam Basic"}]` |  |  |  |  |  |
| Repository automation | altro |  | PDFsam Basic |  | GitHub Actions CI build/test and multi-OS release workflows, Dependabot configuration, and funding metadata. | .github | `[{"at": ".github/workflows/build.yml:1", "has": "name: build"}, {"at": ".github/workflows/release.yml:1", "has": "name: release"}]` |  |  |  |  |  |
| Main window and sidebar | schermata |  | Desktop application | Desktop computer | Primary JavaFX window shell hosting the collapsible vertical sidebar with draggable tool buttons, workspace menu, content switcher, confirmation and Open With dialogs, keyboard accelerators, and toast notification stack. | pdfsam-basic/src/main/java/org/pdfsam/basic/App.java, pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java, pdfsam-gui/src/main/java/org/pdfsam/gui/AppContainer.java, pdfsam-gui/src/main/java/org/pdfsam/gui/AppContentController.java, pdfsam-gui/src/main/java/org/pdfsam/gui/ApplicationTitleController.java, pdfsam-gui/src/main/java/org/pdfsam/gui/WindowStatusController.java, pdfsam-gui/src/main/java/org/pdfsam/gui/RunAcceleratorController.java, pdfsam-gui/src/main/java/org/pdfsam/gui/InputPdfArgumentsConsumer.java, pdfsam-gui/src/main/java/org/pdfsam/gui/UncaughtExceptionLogger.java, pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar, pdfsam-gui/src/main/java/org/pdfsam/gui/components/notification, pdfsam-gui/src/main/java/org/pdfsam/gui/components/dialog, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/workspace | `[{"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/AppContainer.java:32", "has": "public class AppContainer extends BorderPane"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/VerticalSidebar.java:50", "has": "public class VerticalSidebar extends BorderPane"}]` |  |  |  |  |  |
| Home | schermata |  | Desktop application | Desktop computer | Dashboard screen showing categorized tool tiles (clickable or drag-and-drop targets for PDF files) and optional premium feature tiles fetched from pdfsam.org. | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/home | `[{"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/home/HomeContentItem.java:52", "has": "return i18n().tr(\"Home\")"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/home/HomePane.java:45", "has": "public class HomePane extends VBox"}]` |  |  |  |  |  |
| Merge | schermata |  | Desktop application | Desktop computer | Tool screen to combine multiple PDF files or page selections into a single PDF with bookmark, AcroForm, footer, and table-of-contents options. | pdfsam-tools/pdfsam-merge/src/main | `[{"at": "pdfsam-tools/pdfsam-merge/src/main/java/org/pdfsam/tools/merge/MergeTool.java:56", "has": ".name(i18n().tr(\"Merge\"))"}, {"at": "pdfsam-tools/pdfsam-merge/src/main/java/org/pdfsam/tools/merge/MergeToolPanel.java:44", "has": "public class MergeToolPanel extends BaseToolPanel"}]` |  |  |  |  |  |
| Split | schermata |  | Desktop application | Desktop computer | Tool screen to split a PDF after every, even, or odd page, after selected page numbers, or every N pages. | pdfsam-tools/pdfsam-simple-split/src/main | `[{"at": "pdfsam-tools/pdfsam-simple-split/src/main/java/org/pdfsam/tools/split/SplitTool.java:58", "has": ".name(i18n().tr(\"Split\"))"}, {"at": "pdfsam-tools/pdfsam-simple-split/src/main/java/org/pdfsam/tools/split/SplitToolPanel.java:51", "has": "public class SplitToolPanel extends BaseToolPanel"}]` |  |  |  |  |  |
| Split by size | schermata |  | Desktop application | Desktop computer | Tool screen to split a PDF document into multiple smaller files of an approximate target size in KB or MB. | pdfsam-tools/pdfsam-split-by-size/src/main | `[{"at": "pdfsam-tools/pdfsam-split-by-size/src/main/java/org/pdfsam/tools/splitbysize/SplitBySizeTool.java:58", "has": ".name(i18n().tr(\"Split by size\"))"}, {"at": "pdfsam-tools/pdfsam-split-by-size/src/main/java/org/pdfsam/tools/splitbysize/SplitBySizeToolPanel.java:49", "has": "public class SplitBySizeToolPanel extends BaseToolPanel"}]` |  |  |  |  |  |
| Split by bookmarks | schermata |  | Desktop application | Desktop computer | Tool screen to split a PDF at pages referenced by outline bookmarks at a selected level, with optional title matching regex. | pdfsam-tools/pdfsam-split-by-bookmarks/src/main | `[{"at": "pdfsam-tools/pdfsam-split-by-bookmarks/src/main/java/org/pdfsam/tools/splitbybookmarks/SplitByBookmarksTool.java:59", "has": ".name(i18n().tr(\"Split by bookmarks\"))"}, {"at": "pdfsam-tools/pdfsam-split-by-bookmarks/src/main/java/org/pdfsam/tools/splitbybookmarks/SplitByBookmarksToolPanel.java:49", "has": "public class SplitByBookmarksToolPanel extends BaseToolPanel"}]` |  |  |  |  |  |
| Alternate Mix | schermata |  | Desktop application | Desktop computer | Tool screen to merge two or more PDF documents by taking pages alternately in straight or reverse order with configurable step counts. | pdfsam-tools/pdfsam-alternate-mix/src/main | `[{"at": "pdfsam-tools/pdfsam-alternate-mix/src/main/java/org/pdfsam/tools/alternatemix/AlternateMixTool.java:53", "has": ".name(i18n().tr(\"Alternate Mix\"))"}, {"at": "pdfsam-tools/pdfsam-alternate-mix/src/main/java/org/pdfsam/tools/alternatemix/AlternateMixToolPanel.java:44", "has": "public class AlternateMixToolPanel extends BaseToolPanel"}]` |  |  |  |  |  |
| Rotate | schermata |  | Desktop application | Desktop computer | Tool screen to rotate all, even, or odd pages of one or more PDF files by 90, 180, or 270 degrees. | pdfsam-tools/pdfsam-rotate/src/main | `[{"at": "pdfsam-tools/pdfsam-rotate/src/main/java/org/pdfsam/tools/rotate/RotateTool.java:57", "has": ".name(i18n().tr(\"Rotate\"))"}, {"at": "pdfsam-tools/pdfsam-rotate/src/main/java/org/pdfsam/tools/rotate/RotateToolPanel.java:47", "has": "public class RotateToolPanel extends BaseToolPanel"}]` |  |  |  |  |  |
| Extract | schermata |  | Desktop application | Desktop computer | Tool screen to extract specific pages or page ranges from one or more PDF documents into new PDF files. | pdfsam-tools/pdfsam-extract/src/main | `[{"at": "pdfsam-tools/pdfsam-extract/src/main/java/org/pdfsam/tools/extract/ExtractTool.java:58", "has": ".name(i18n().tr(\"Extract\"))"}, {"at": "pdfsam-tools/pdfsam-extract/src/main/java/org/pdfsam/tools/extract/ExtractToolPanel.java:48", "has": "public class ExtractToolPanel extends BaseToolPanel"}]` |  |  |  |  |  |
| Insert pages multiple times | schermata |  | Desktop application | Desktop computer | Tool screen to insert selected pages of one PDF document repeatedly into another PDF every N pages. | pdfsam-tools/pdfsam-backpages/src/main | `[{"at": "pdfsam-tools/pdfsam-backpages/src/main/java/org/pdfsam/tools/backpages/AddBackpagesTool.java:52", "has": ".name(i18n().tr(\"Insert pages multiple times\"))"}, {"at": "pdfsam-tools/pdfsam-backpages/src/main/java/org/pdfsam/tools/backpages/AddBackpagesToolPanel.java:47", "has": "public class AddBackpagesToolPanel extends BaseToolPanel"}]` |  |  |  |  |  |
| Settings | schermata |  | Desktop application | Desktop computer | Application preferences screen with Appearance, Behavior, Workspace, and Output sections, plus the manual Check for updates button. | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference | `[{"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/PreferenceContentItem.java:53", "has": "return i18n().tr(\"Settings\")"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/PreferencePane.java:45", "has": "i18n().tr(\"Appearance\")"}]` |  |  |  |  |  |
| Logs | schermata |  | Desktop application | Desktop computer | Application messages screen displaying live log lines captured by the custom tinylog BroadcastingWriter, with copy, clear, and save-to-file actions. | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log | `[{"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/LogContentItem.java:51", "has": "return i18n().tr(\"Logs\")"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/BroadcastingWriter.java:38", "has": "public class BroadcastingWriter"}]` |  |  |  |  |  |
| What's new | schermata |  | Desktop application | Desktop computer | Slide-in right-hand news panel listing updates and announcements fetched from pdfsam.org with clickable links. | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/news | `[{"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/news/NewsPanel.java:61", "has": "i18n().tr(\"What's new\")"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/news/News.java:62", "has": "NativeOpenUrlRequest"}]` |  |  |  |  |  |
| About | schermata |  | Desktop application | Desktop computer | About screen displaying version, vendor, license, Java/JavaFX/Sejda runtime details, clipboard copy button, and external website/support/social links. | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about | `[{"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutContentItem.java:50", "has": "return i18n().tr(\"About\")"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutPane.java:66", "has": "public class AboutPane extends HBox"}]` |  |  |  |  |  |
| Document details | schermata |  | Desktop application | Desktop computer | Secondary JavaFX window showing parsed PDF metadata summary and keywords for a selected document. | pdfsam-gui/src/main/java/org/pdfsam/gui/components/info | `[{"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/info/InfoStage.java:56", "has": "setTitle(i18n().tr(\"Document details\"))"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/info/InfoStageController.java:36", "has": "public class InfoStageController"}]` |  |  |  |  |  |
| PDF processing engine | funzionalità |  | Desktop application |  | Single-threaded task executor dispatching Sejda/SAMBox PDF tasks (and custom BulkRotateTask with bundled Noto Sans CJK Type0 font provider), relaying progress/completion/failure events, and recording tool usage counts. | pdfsam-service/src/main/java/org/pdfsam/service/task, pdfsam-service/src/main/java/org/pdfsam/service/tool, pdfsam-basic/src/main/resources/sejda.xml, pdfsam-fonts/src/main | `[{"at": "pdfsam-service/src/main/java/org/pdfsam/service/task/TaskExecutionController.java:88", "has": "executionService.execute(event.parameters())"}, {"at": "pdfsam-basic/src/main/resources/sejda.xml:6", "has": "org.sejda.impl.sambox.MergeTask"}]` |  |  |  |  |  |
| PDF document loader | funzionalità |  | Desktop application |  | Loads PDF metadata, page counts, encryption status, and bookmark levels via SAMBox on a background executor, parses TXT/CSV PDF file lists, and handles drag-and-drop file/folder imports. | pdfsam-service/src/main/java/org/pdfsam/service/pdf, pdfsam-gui/src/main/java/org/pdfsam/gui/components/dnd | `[{"at": "pdfsam-service/src/main/java/org/pdfsam/service/pdf/DefaultPdfLoadService.java:80", "has": "PDFParser.parse("}, {"at": "pdfsam-service/src/main/java/org/pdfsam/service/pdf/PdfListParser.java:60", "has": "Files.lines(listFile, charset)"}]` |  |  |  |  |  |
| Workspace service | funzionalità |  | Desktop application |  | Collects and restores tool panel states concurrently using structured concurrency, serializes workspace JSON files (optionally AES-encrypting PDF passwords), tracks recent workspaces, and checks for unsaved changes on exit. | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultWorkspaceService.java, pdfsam-service/src/main/java/org/pdfsam/service/ui/WorkspaceController.java, pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultRecentWorkspacesService.java, pdfsam-service/src/main/java/org/pdfsam/service/ui/RecentWorkspacesService.java, pdfsam-service/src/main/java/org/pdfsam/service/ui/WorkspaceService.java, pdfsam-core/src/main/java/org/pdfsam/core/support/EncryptionUtils.java | `[{"at": "pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultWorkspaceService.java:53", "has": "objectMapper.writeValue(destination, data)"}, {"at": "pdfsam-service/src/main/java/org/pdfsam/service/ui/WorkspaceController.java:93", "has": "service.loadWorkspace(event.workspace())"}]` |  |  |  |  |  |
| Update, news and premium client | funzionalità |  | Desktop application |  | Virtual-thread HTTP JSON clients querying pdfsam.org for the latest release version, news announcements, and premium module descriptions. | pdfsam-service/src/main/java/org/pdfsam/service/update, pdfsam-service/src/main/java/org/pdfsam/service/news, pdfsam-service/src/main/java/org/pdfsam/service/premium | `[{"at": "pdfsam-service/src/main/java/org/pdfsam/service/update/DefaultUpdateService.java:58", "has": "BrandableProperty.CURRENT_VERSION_URL"}, {"at": "pdfsam-service/src/main/java/org/pdfsam/service/news/DefaultNewsService.java:67", "has": "BrandableProperty.NEWS_URL"}, {"at": "pdfsam-service/src/main/java/org/pdfsam/service/premium/DefaultPremiumToolsService.java:57", "has": "BrandableProperty.PREMIUM_TOOLS_URL"}]` |  |  |  |  |  |
| Desktop integration and audio | funzionalità |  | Desktop application |  | Opens generated files and folders via java.awt.Desktop, opens URLs in the system browser via JavaFX HostServices (with OS command fallback), and plays completion/error WAV clips. | pdfsam-gui/src/main/java/org/pdfsam/gui/io, pdfsam-gui/src/main/java/org/pdfsam/gui/sound, pdfsam-gui/src/main/resources/org/pdfsam/gui/sounds | `[{"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/io/NativeOpenFileController.java:54", "has": "Desktop.getDesktop().open(event.file())"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/io/NativeOpenUrlController.java:53", "has": "services.showDocument(event.url())"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/sound/PlaySoundController.java:65", "has": "new AudioClip(soundURI).play(1)"}]` |  |  |  |  |  |
| Window state service | funzionalità |  | Desktop application |  | Reads and persists the primary stage window position, size, and maximized/fullscreen state between launches. | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultStageService.java, pdfsam-service/src/main/java/org/pdfsam/service/ui/StageService.java, pdfsam-service/src/main/java/org/pdfsam/service/ui/StageServiceController.java | `[{"at": "pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultStageService.java:48", "has": "repo.save(STAGE_STATUS_KEY, status)"}, {"at": "pdfsam-service/src/main/java/org/pdfsam/service/ui/StageServiceController.java:51", "has": "service.save(event.status())"}]` |  |  |  |  |  |
| Shared UI components, themes and i18n | funzionalità |  | Desktop application |  | Shared JavaFX controls (BaseToolPanel, selection tables, password popup, destination and prefix panes, footer/Run/Open buttons), ApplicationContext and SPI tool/theme loaders, event/domain models, gettext localization across 54 locales, CSS themes, and PDFsam Basic branding properties. | pdfsam-ui-components/src/main, pdfsam-core/src/main, pdfsam-model/src/main, pdfsam-i18n/src/main, pdfsam-i18n/po, pdfsam-themes/src/main, pdfsam-gui/src/main/java/org/pdfsam/gui/theme, pdfsam-gui/src/main/java/org/pdfsam/gui/configuration/PdfsamConfig.java, pdfsam-gui/src/main/java/org/pdfsam/gui/configuration/ServicesConfig.java, pdfsam-gui/src/main/resources, pdfsam-basic/src/main/java/org/pdfsam/basic/PdfsamBasic.java, pdfsam-basic/src/main/java/org/pdfsam/basic/PdfsamBasicConfig.java, pdfsam-basic/src/main/resources/pdfsam.properties, pdfsam-basic/src/main/resources/tinylog.properties, pdfsam-basic/src/main/resources/tinylog-verbose.properties, pdfsam-basic/src/main/resources/images | `[{"at": "pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/BaseToolPanel.java:71", "has": "new TaskExecutionRequest"}, {"at": "pdfsam-i18n/src/main/java/org/pdfsam/i18n/I18nContext.java:43", "has": "public final class I18nContext"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/theme/Themes.java:41", "has": "ServiceLoader.load(Theme.class)"}]` |  |  |  |  |  |
| Local PDF documents | filesystem |  | Desktop application | Desktop computer | User-selected input PDF files parsed from local storage and output PDF files written to user-selected file or directory paths. | pdfsam-service/src/main/java/org/pdfsam/service/pdf/DefaultPdfLoadService.java::load, pdfsam-service/src/main/java/org/pdfsam/service/task/BulkRotateTask.java::execute | `[{"at": "pdfsam-service/src/main/java/org/pdfsam/service/pdf/DefaultPdfLoadService.java:81", "has": "new FileChannelSeekableSource(current.getFile())"}, {"at": "pdfsam-service/src/main/java/org/pdfsam/service/task/BulkRotateTask.java:102", "has": "parameters.getOutput().accept(outputWriter)"}]` |  |  |  |  |  |
| PDF file list | filesystem |  | Desktop application | Desktop computer | User-supplied TXT or CSV file listing local PDF paths imported into multi-PDF tools. | pdfsam-service/src/main/java/org/pdfsam/service/pdf/PdfListParser.java::apply | `[{"at": "pdfsam-service/src/main/java/org/pdfsam/service/pdf/PdfListParser.java:60", "has": "Files.lines(listFile, charset)"}]` |  |  |  |  |  |
| Workspace file | filesystem |  | Desktop application | Desktop computer | User-chosen JSON file (default PDFsam_workspace.json) storing saved tool selections, options, and optionally encrypted PDF passwords. | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultWorkspaceService.java::saveWorkspace | `[{"at": "pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultWorkspaceService.java:53", "has": "objectMapper.writeValue(destination, data)"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/workspace/WorkspaceMenu.java:79", "has": "PDFsam_workspace.json"}]` |  |  |  |  |  |
| Saved log file | filesystem |  | Desktop application | Desktop computer | Local log file (default PDFsam.log) exported from the Logs screen on user request. | pdfsam-core/src/main/java/org/pdfsam/core/support/io/ObjectCollectionWriter.java::to | `[{"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/LogPane.java:95", "has": "writeContent(logView.getItems()).to(saveTo)"}, {"at": "pdfsam-core/src/main/java/org/pdfsam/core/support/io/ObjectCollectionWriter.java:60", "has": "Files.newBufferedWriter(file)"}]` |  |  |  |  |  |
| Application settings | entità |  | User preferences store | User preferences store | Persisted user configuration under /org/pdfsam/user/conf (and per-tool output prefixes under /org/pdfsam/user/conf/<toolId>), with defaults overridable via org.pdfsam.default.* JVM system properties. | pdfsam-core/src/main/java/org/pdfsam/core/context/ApplicationPersistentSettings.java, pdfsam-core/src/main/java/org/pdfsam/core/context/BooleanPersistentProperty.java, pdfsam-core/src/main/java/org/pdfsam/core/context/StringPersistentProperty.java, pdfsam-core/src/main/java/org/pdfsam/core/context/IntegerPersistentProperty.java, store:preferences//org/pdfsam/user/conf | `[{"at": "pdfsam-core/src/main/java/org/pdfsam/core/context/ApplicationContext.java:56", "has": "/org/pdfsam/user/conf"}, {"at": "pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/prefix/PrefixPane.java:86", "has": "repository.saveString(\"DEFAULT_PREFIX\""}]` |  |  |  |  |  |
| Window status | entità |  | User preferences store | User preferences store | Serialized primary window position, dimensions, and display mode (NORMAL, MAXIMIZED, FULLSCREEN) stored under /org/pdfsam/stage. | pdfsam-model/src/main/java/org/pdfsam/model/ui/StageStatus.java, store:preferences//org/pdfsam/stage/stage.status | `[{"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/configuration/PersistenceConfig.java:55", "has": "/org/pdfsam/stage"}, {"at": "pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultStageService.java:37", "has": "STAGE_STATUS_KEY = \"stage.status\""}]` |  |  |  |  |  |
| Recent workspaces | entità |  | User preferences store | User preferences store | Up to 20 most recently loaded workspace file paths stored by timestamp under /org/pdfsam/user/workspaces. | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultRecentWorkspacesService.java, store:preferences//org/pdfsam/user/workspaces | `[{"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/configuration/PersistenceConfig.java:61", "has": "/org/pdfsam/user/workspaces"}, {"at": "pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultRecentWorkspacesService.java:52", "has": "MAX_CAPACITY = 20"}]` |  |  |  |  |  |
| News read state | entità |  | User preferences store | User preferences store | Identifiers of the latest seen news item and latest seen important news notification under /org/pdfsam/user/news. | pdfsam-service/src/main/java/org/pdfsam/service/news/DefaultNewsService.java, store:preferences//org/pdfsam/user/news/latest.news.id, store:preferences//org/pdfsam/user/news/latest.important.news.id | `[{"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/configuration/PersistenceConfig.java:67", "has": "/org/pdfsam/user/news"}, {"at": "pdfsam-service/src/main/java/org/pdfsam/service/news/DefaultNewsService.java:49", "has": "LATEST_NEWS_ID = \"latest.news.id\""}]` |  |  |  |  |  |
| Tool usage statistics | entità |  | User preferences store | User preferences store | Local counters of executed PDF tasks stored under /org/pdfsam/modules/usage and checked after task completion to trigger periodic donation/share prompts. | pdfsam-service/src/main/java/org/pdfsam/service/tool/ToolUsage.java, store:preferences//org/pdfsam/modules/usage/module.usage, store:preferences//org/pdfsam/modules/usage/tasks.executed | `[{"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/configuration/PersistenceConfig.java:73", "has": "/org/pdfsam/modules/usage"}, {"at": "pdfsam-service/src/main/java/org/pdfsam/service/tool/DefaultUsageService.java:35", "has": "TASKS_EXECUTED_KEY = \"tasks.executed\""}]` |  |  |  |  |  |
| Sidebar tool order | entità |  | User preferences store | User preferences store | User-customized display order of tool buttons in the vertical sidebar saved under /org/pdfsam/tools/order on shutdown. | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/ToolsButtons.java, store:preferences//org/pdfsam/tools/order | `[{"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/configuration/PersistenceConfig.java:79", "has": "/org/pdfsam/tools/order"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/ToolsButtons.java:129", "has": "repo.saveInt(TOOL_ORDER"}]` |  |  |  |  |  |
| Portable launchers | altro |  | Installers and packaging |  | Unix shell (pdfsam.sh) and Windows batch (pdfsam.bat) startup scripts plus Maven assembly descriptors for portable ZIP and tar.gz archives. | pdfsam-basic/src/assembly | `[{"at": "pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:105", "has": "org.pdfsam.basic/org.pdfsam.basic.App"}, {"at": "pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:82", "has": "org.pdfsam.basic/org.pdfsam.basic.App"}]` |  |  |  |  |  |
| Windows MSI and MSIX installers | altro |  | Installers and packaging |  | WiX MSI installer sources, C# .NET 3.5 AddLine custom action (appending default JVM options to app/pdfsam.cfg at install time), MSIX AppxManifest, and Windows code-signing scripts. | pdfsam-basic/src/msi, pdfsam-basic/src/msix | `[{"at": "pdfsam-basic/src/msi/Build.cmd:20", "has": "candle.exe pdfsam.wxs"}, {"at": "pdfsam-basic/src/msi/CA/AddLine/AddLine/CustomAction.cs:13", "has": "app/pdfsam.cfg"}, {"at": "pdfsam-basic/src/msix/BuildMsix.cmd:19", "has": "MakeAppx.exe"}]` |  |  |  |  |  |
| Installer configuration file | filesystem |  | Installers and packaging | Desktop computer | The jpackage launcher configuration file app/pdfsam.cfg appended with -Dorg.pdfsam.default.* or -Dorg.pdfsam.disable.updates JVM options during MSI installation or MSIX packaging. | pdfsam-basic/src/msi/CA/AddLine/AddLine/CustomAction.cs::AddLine | `[{"at": "pdfsam-basic/src/msi/CA/AddLine/AddLine/CustomAction.cs:16", "has": "org.pdfsam.default.checkforupdate="}, {"at": "pdfsam-basic/src/msix/BuildMsix.cmd:15", "has": "org.pdfsam.disable.updates=true"}]` |  |  |  |  |  |
| macOS DMG and Linux DEB packages | altro |  | Installers and packaging |  | macOS DMG layout resources and notarization script, Debian control/desktop/postinst packaging files, and GPG detached signature script. | pdfsam-basic/src/dmg, pdfsam-basic/src/deb, pdfsam-basic/src/detached-sign.sh | `[{"at": "pdfsam-basic/src/dmg/notarize_dmg.sh:26", "has": "xcrun notarytool submit"}, {"at": "pdfsam-basic/src/deb/pdfsam-basic.desktop:7", "has": "Exec=/opt/pdfsam-basic/bin/pdfsam-basic %F"}]` |  |  |  |  |  |
| CI build workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow compiling all Maven modules and running JUnit/ArchUnit/TestFX tests across macOS, Ubuntu (with Xvfb and Monocle), and Windows on every push. | .github/workflows/build.yml | `[{"at": ".github/workflows/build.yml:13", "has": "macos-latest, ubuntu-latest, macos-15-intel, windows-latest"}, {"at": ".github/workflows/build.yml:35", "has": "xvfb-run mvn"}]` |  |  |  |  |  |
| Release workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow triggered on tag pushes to build signed/notarized installers across four OS runners and upload release files and GPG signatures to a draft GitHub Release. | .github/workflows/release.yml | `[{"at": ".github/workflows/release.yml:93", "has": "mvn clean install -DskipTests -Drelease --batch-mode"}, {"at": ".github/workflows/release.yml:95", "has": "softprops/action-gh-release"}]` |  |  |  |  |  |
| Dependabot configuration | altro |  | Repository automation |  | Weekly Dependabot schedule checking Maven dependencies and GitHub Actions versions. | .github/dependabot.yml | `[{"at": ".github/dependabot.yml:3", "has": "package-ecosystem: \"maven\""}]` |  |  |  |  |  |
| User | attore | external |  |  | The person who runs PDFsam Basic on their desktop to manipulate PDF files, manage workspaces, inspect logs, and configure preferences. |  | `[{"at": "pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/RunButton.java:46", "has": "setText(i18n().tr(\"Run\"))"}]` | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/home/HomePane.java:41, pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/RunButton.java:46 |  |  |  |  |
| Developer | attore | external |  |  | The maintainer or contributor who pushes code changes, updates translations, and tags releases. |  | `[{"at": ".github/workflows/release.yml:5", "has": "tags:"}]` | CONTRIBUTING.md:1, .github/workflows/build.yml:3, .github/workflows/release.yml:4 |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | The Windows, macOS, or Linux desktop machine hosting the JavaFX GUI, local filesystem, OS preferences store, system clipboard, audio output, and default browser/PDF viewer. |  | `[{"at": "publiccode.yml:16", "has": "softwareType: standalone/desktop"}, {"at": "pdfsam-gui/src/main/java/org/pdfsam/gui/io/NativeOpenFileController.java:54", "has": "Desktop.getDesktop().open"}]` | publiccode.yml:9, pdfsam-basic/pom.xml:186, pdfsam-basic/pom.xml:400, pdfsam-basic/pom.xml:504 |  |  |  |  |
| PDFsam website | servizio o API | external |  |  | pdfsam.org endpoints serving current version JSON, news feed JSON, premium tools catalog JSON, downloads, documentation, donation, and support pages. |  | `[{"at": "pdfsam-basic/src/main/resources/pdfsam.properties:26", "has": "pdfsam.current.version.url=http://www.pdfsam.org/current-version?c=%s"}, {"at": "pdfsam-basic/src/main/resources/pdfsam.properties:22", "has": "pdfsam.news.url=http://www.pdfsam.org/whats-new"}]` | pdfsam-basic/src/main/resources/pdfsam.properties:22, pdfsam-basic/src/main/resources/pdfsam.properties:25, pdfsam-basic/src/main/resources/pdfsam.properties:26, pdfsam-service/src/main/java/org/pdfsam/service/update/DefaultUpdateService.java:58, pdfsam-service/src/main/java/org/pdfsam/service/news/DefaultNewsService.java:67, pdfsam-service/src/main/java/org/pdfsam/service/premium/DefaultPremiumToolsService.java:57 | provider | update check, news feed, premium module catalog, and project web pages | HTTP GET JSON requests and browser links |  |
| Bluesky | servizio o API | external |  |  | Social platform opened in the user's browser from the share notification or About screen. |  | `[{"at": "pdfsam-basic/src/main/resources/pdfsam.properties:23", "has": "https://bsky.app/intent/compose"}]` | pdfsam-basic/src/main/resources/pdfsam.properties:23, pdfsam-gui/src/main/java/org/pdfsam/gui/components/notification/NotificationsController.java:145, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutPane.java:119 | piattaforma di integrazione | social sharing and follow link | external URL opened in the user's browser | bluesky |
| Facebook | servizio o API | external |  |  | Social platform opened in the user's browser from the share notification or About screen. |  | `[{"at": "pdfsam-basic/src/main/resources/pdfsam.properties:24", "has": "https://www.facebook.com/sharer/sharer.php"}]` | pdfsam-basic/src/main/resources/pdfsam.properties:24, pdfsam-gui/src/main/java/org/pdfsam/gui/components/notification/NotificationsController.java:154, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutPane.java:120 | piattaforma di integrazione | social sharing and follow link | external URL opened in the user's browser | facebook |
| Github Actions | servizio o API | external |  |  | Managed CI/CD runners executing the build/test matrix and release packaging workflows. |  | `[{"at": ".github/workflows/build.yml:10", "has": "runs-on: ${{ matrix.os }}"}]` | .github/workflows/build.yml:10, .github/workflows/release.yml:16 | provider | CI build, test, and multi-OS release runner | workflow files triggered on pushes and git tags | github.actions |
| GitHub | servizio o API | external |  |  | Hosts the torakiki/pdfsam repository, issue tracker, and drafted release installers (.msi, .msix, .dmg, .deb, .zip, .tar.gz, .asc). |  | `[{"at": ".github/workflows/release.yml:95", "has": "softprops/action-gh-release"}]` | .github/workflows/release.yml:95, pdfsam-basic/pom.xml:19 | provider | source repository, issue tracker, and draft release host | GitHub Releases upload via action-gh-release and browser links | github |
| Dependabot | servizio o API | external |  |  | Automated bot proposing weekly updates for Maven dependencies and GitHub Actions. |  | `[{"at": ".github/dependabot.yml:6", "has": "interval: \"weekly\""}]` | .github/dependabot.yml:1 | provider | automated dependency update pull requests | weekly repository configuration scan | dependabot |
| Sonatype Central | servizio o API | external |  |  | Maven Central Portal receiving signed Maven artifacts when the basic-release profile runs. |  | `[{"at": "pom.xml:152", "has": "<artifactId>central-publishing-maven-plugin</artifactId>"}]` | pom.xml:151 | provider | Maven Central artifact publishing repository | central-publishing-maven-plugin during release builds | sonatype |
| Azure Trusted Signing | servizio o API | external |  |  | Microsoft Azure Trusted Signing service signing Windows executables, DLLs, and MSI packages during Windows release builds. |  | `[{"at": "pdfsam-basic/src/msi/SignExe.cmd:15", "has": "http://timestamp.acs.microsoft.com"}]` | .github/workflows/release.yml:67, pdfsam-basic/src/msi/SignExe.cmd:15, pdfsam-basic/src/msi/Build.cmd:38 | provider | Windows PE and MSI code signing and timestamping | signtool with Azure.CodeSigning.Dlib.dll and timestamp.acs.microsoft.com | azure |
| Apple notarization service | servizio o API | external |  |  | Apple notary service verifying and notarizing the signed macOS DMG disk image. |  | `[{"at": "pdfsam-basic/src/dmg/notarize_dmg.sh:26", "has": "xcrun notarytool submit"}]` | pdfsam-basic/src/dmg/notarize_dmg.sh:26, .github/workflows/release.yml:86 | provider | macOS DMG notarization | xcrun notarytool submit CLI call during macOS release builds | apple |
| NuGet | servizio o API | external |  |  | NuGet package feed from which the Windows release job downloads Microsoft.Trusted.Signing.Client 1.0.60. |  | `[{"at": ".github/workflows/release.yml:72", "has": "nuget install $pkg -Version $version"}]` | .github/workflows/release.yml:72 | provider | package registry supplying Microsoft.Trusted.Signing.Client | nuget install command in the Windows release workflow | nuget |

## 4. Flows

### Application startup and window restoration

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale, tecnico |
| nodes | User, Main window and sidebar, Application settings, Window state service, Window status, Sidebar tool order, Shared UI components, themes and i18n, Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main window and sidebar | org.pdfsam.basic.App.main launches JavaFX PdfsamApp |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Main window and sidebar | Primary JavaFX window displayed with restored geometry, theme, locale, and sidebar |
| shown value | Home | Home dashboard or configured startup tool shown as active content |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window and sidebar | application launch (optionally with --verbose, --clean, workspace or PDF arguments) | attiva | pdfsam-basic/src/main/java/org/pdfsam/basic/App.java:43 | public static void main |
| 2 | Application settings | Main window and sidebar | saved locale, theme, and startup tool preference | legge | pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:106 | app().persistentSettings().get(StringPersistentProperty.LOCALE) |
| 3 | Main window and sidebar | Shared UI components, themes and i18n | locale activation, SPI theme resolution, and SPI Tool discovery | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:184 | Themes.getOrDefault(theme) |
| 4 | Window status | Window state service | saved primary window coordinates, size, and display mode | legge | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultStageService.java:58 | this.repo.get(STAGE_STATUS_KEY |
| 5 | Window state service | Main window and sidebar | restored stage geometry if screen is available | trasferisce | pdfsam-gui/src/main/java/org/pdfsam/gui/WindowStatusController.java:58 | service.getLatestStatus() |
| 6 | Sidebar tool order | Main window and sidebar | saved sidebar tool positions | legge | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/ToolsButtons.java:64 | repo.getInt(TOOL_ORDER |
| 7 | Main window and sidebar | Home | activation of default Home dashboard (or configured startup tool) | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:219 | new SetActiveContentItemRequest(contentItemId) |

### PDF document loading and metadata inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Merge, Shared UI components, themes and i18n, PDF document loader, Local PDF documents, PDF file list, Document details |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merge | Add button, Add from list menu item, or file/folder drop in any PDF tool |
| controllo dell'interfaccia | Shared UI components, themes and i18n | Unlock password popup or Document details context menu action |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Shared UI components, themes and i18n | Loaded document rows showing page count, size, PDF version, and lock/error indicators |
| shown value | Document details | Document details window displaying PDF metadata |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Merge | Add PDF files, Add from list, or drag-and-drop selection | attiva | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/selection/multiple/SelectionTableToolbar.java:89 | setOnAction(this::loadDocuments) |
| 2 | Merge | Shared UI components, themes and i18n | selected PDF file paths or TXT/CSV list path | chiama | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/selection/multiple/SelectionTableToolbar.java:101 | new PdfLoadRequest(toolBinding()) |
| 3 | Shared UI components, themes and i18n | PDF document loader | PdfLoadRequest or PdfFilesListLoadRequest event | chiama | pdfsam-service/src/main/java/org/pdfsam/service/pdf/PdfLoadController.java:76 | public void request(PdfLoadRequest event) |
| 4 | PDF file list | PDF document loader | line-delimited or CSV paths to local PDF files | legge | pdfsam-service/src/main/java/org/pdfsam/service/pdf/PdfListParser.java:60 | Files.lines(listFile, charset) |
| 5 | Local PDF documents | PDF document loader | PDF header, page count, encryption status, metadata, and bookmark levels | legge | pdfsam-service/src/main/java/org/pdfsam/service/pdf/DefaultPdfLoadService.java:80 | PDFParser.parse( |
| 6 | PDF document loader | Shared UI components, themes and i18n | populated PdfDocumentDescriptor status (LOADED, ENCRYPTED, or WITH_ERRORS) | trasferisce | pdfsam-service/src/main/java/org/pdfsam/service/pdf/DefaultPdfLoadService.java:100 | descriptor.moveStatusTo(status) |
| 7 | User | Shared UI components, themes and i18n | Document details context menu click or password entry in unlock popup | attiva | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/selection/single/SingleSelectionPane.java:291 | ShowStageRequest.INSTANCE |
| 8 | Shared UI components, themes and i18n | Document details | ShowStageRequest and ShowPdfDescriptorRequest | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/components/info/SummaryTab.java:94 | void requestShow(ShowPdfDescriptorRequest event) |
| 9 | Document details | User | PDF metadata summary and keywords tabs | trasferisce | pdfsam-gui/src/main/java/org/pdfsam/gui/components/info/InfoStage.java:56 | setTitle(i18n().tr("Document details")) |

### PDF merging

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Merge, Shared UI components, themes and i18n, Main window and sidebar, PDF processing engine, Local PDF documents, Tool usage statistics, Desktop integration and audio |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Merge | Run button or keyboard run shortcut in the Merge tool |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Local PDF documents | Merged PDF written to selected destination path |
| state change | Tool usage statistics | Merge and total task execution counts incremented |
| shown value | Desktop integration and audio | Completion or error sound played if enabled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Merge | input PDF rows, page ranges, bookmark/AcroForm/TOC options, output file, and Run click | attiva | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/BaseToolPanel.java:65 | footer.runButton().setOnAction |
| 2 | Merge | Shared UI components, themes and i18n | validated MergeParameters built by MergeParametersBuilder | chiama | pdfsam-tools/pdfsam-merge/src/main/java/org/pdfsam/tools/merge/MergeToolPanel.java:76 | MergeParametersBuilder getBuilder |
| 3 | Shared UI components, themes and i18n | Main window and sidebar | TaskExecutionRequest checked for existing output file overwrite confirmation | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/components/dialog/OverwriteDialogController.java:61 | public void request(TaskExecutionRequest event) |
| 4 | Shared UI components, themes and i18n | PDF processing engine | TaskExecutionRequest carrying MergeParameters | chiama | pdfsam-service/src/main/java/org/pdfsam/service/task/TaskExecutionController.java:84 | public void request(TaskExecutionRequest event) |
| 5 | PDF processing engine | Tool usage statistics | incremented tool and total execution counters | scrive | pdfsam-service/src/main/java/org/pdfsam/service/task/TaskExecutionController.java:86 | usageService.incrementUsageFor(event.toolId()) |
| 6 | Local PDF documents | PDF processing engine | input PDF files read by Sejda MergeTask | legge | pdfsam-basic/src/main/resources/sejda.xml:6 | org.sejda.impl.sambox.MergeTask |
| 7 | PDF processing engine | Local PDF documents | merged output PDF document | scrive | pdfsam-service/src/main/java/org/pdfsam/service/task/TaskExecutionController.java:88 | executionService.execute(event.parameters()) |
| 8 | PDF processing engine | Desktop integration and audio | TaskExecutionCompletedEvent or TaskExecutionFailedEvent triggering audio clip | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/sound/PlaySoundController.java:59 | public void playCompleted(TaskExecutionCompletedEvent event) |
| 9 | PDF processing engine | Shared UI components, themes and i18n | progress percentage and Open button activation | trasferisce | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/OpenButton.java:122 | public void onTaskCompleted(TaskExecutionCompletedEvent event) |

### PDF splitting by pages, size, or bookmarks

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Split, Split by size, Split by bookmarks, Shared UI components, themes and i18n, Application settings, PDF processing engine, Local PDF documents |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Split | Run button in Split tool |
| controllo dell'interfaccia | Split by size | Run button in Split by size tool |
| controllo dell'interfaccia | Split by bookmarks | Run button in Split by bookmarks tool |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Local PDF documents | Multiple split PDF files written to the chosen output directory |
| state change | Application settings | Tool output prefix persisted under /org/pdfsam/user/conf/<toolId> |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Split | page split mode, output directory, prefix, and Run click | attiva | pdfsam-tools/pdfsam-simple-split/src/main/java/org/pdfsam/tools/split/SplitToolPanel.java:92 | getBuilder(Consumer<String> onError) |
| 2 | User | Split by size | target file size, output directory, prefix, and Run click | attiva | pdfsam-tools/pdfsam-split-by-size/src/main/java/org/pdfsam/tools/splitbysize/SplitBySizeToolPanel.java:90 | SplitBySizeParametersBuilder |
| 3 | User | Split by bookmarks | bookmark level, regex filter, output directory, prefix, and Run click | attiva | pdfsam-tools/pdfsam-split-by-bookmarks/src/main/java/org/pdfsam/tools/splitbybookmarks/SplitByBookmarksToolPanel.java:90 | SplitByOutlineLevelParameters |
| 4 | Split | Shared UI components, themes and i18n | SimpleSplit, SplitByPages, or SplitByEveryXPages parameters | chiama | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/BaseToolPanel.java:71 | new TaskExecutionRequest |
| 5 | Split by size | Shared UI components, themes and i18n | SplitBySizeParameters | chiama | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/BaseToolPanel.java:71 | new TaskExecutionRequest |
| 6 | Split by bookmarks | Shared UI components, themes and i18n | SplitByOutlineLevelParameters | chiama | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/BaseToolPanel.java:71 | new TaskExecutionRequest |
| 7 | Shared UI components, themes and i18n | Application settings | remembered per-tool output filename prefix | scrive | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/prefix/PrefixPane.java:86 | repository.saveString("DEFAULT_PREFIX" |
| 8 | Shared UI components, themes and i18n | PDF processing engine | TaskExecutionRequest for split execution | chiama | pdfsam-service/src/main/java/org/pdfsam/service/task/TaskExecutionController.java:88 | executionService.execute(event.parameters()) |
| 9 | Local PDF documents | PDF processing engine | source PDF read by Sejda split task | legge | pdfsam-basic/src/main/resources/sejda.xml:8 | SplitByPageNumbersTask |
| 10 | PDF processing engine | Local PDF documents | split output PDF files written to destination directory | scrive | pdfsam-basic/src/main/resources/sejda.xml:14 | SplitBySizeTask |

### PDF page rotation, extraction, alternate mixing, and page insertion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Rotate, Extract, Alternate Mix, Insert pages multiple times, Shared UI components, themes and i18n, PDF processing engine, Local PDF documents |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Rotate | Run button in Rotate tool |
| controllo dell'interfaccia | Extract | Run button in Extract tool |
| controllo dell'interfaccia | Alternate Mix | Run button in Alternate Mix tool |
| controllo dell'interfaccia | Insert pages multiple times | Run button in Insert pages multiple times tool |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Local PDF documents | Transformed PDF documents written to the destination file or directory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Rotate | PDF list, rotation angle, page filter, destination, and Run click | attiva | pdfsam-tools/pdfsam-rotate/src/main/java/org/pdfsam/tools/rotate/RotateToolPanel.java:66 | RotateParametersBuilder getBuilder |
| 2 | User | Extract | PDF list, page ranges, destination, and Run click | attiva | pdfsam-tools/pdfsam-extract/src/main/java/org/pdfsam/tools/extract/ExtractToolPanel.java:68 | ExtractParametersBuilder getBuilder |
| 3 | User | Alternate Mix | input PDFs, step/reverse settings, output file, and Run click | attiva | pdfsam-tools/pdfsam-alternate-mix/src/main/java/org/pdfsam/tools/alternatemix/AlternateMixToolPanel.java:89 | AlternateMixParametersBuilder getBuilder |
| 4 | User | Insert pages multiple times | base and insert PDFs, repeat step, output file, and Run click | attiva | pdfsam-tools/pdfsam-backpages/src/main/java/org/pdfsam/tools/backpages/AddBackpagesToolPanel.java:83 | AddBackpagesParametersBuilder getBuilder |
| 5 | Rotate | Shared UI components, themes and i18n | BulkRotateParameters | chiama | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/BaseToolPanel.java:71 | new TaskExecutionRequest |
| 6 | Extract | Shared UI components, themes and i18n | ExtractPagesParameters | chiama | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/BaseToolPanel.java:71 | new TaskExecutionRequest |
| 7 | Alternate Mix | Shared UI components, themes and i18n | AlternateMixMultipleInputParameters | chiama | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/BaseToolPanel.java:71 | new TaskExecutionRequest |
| 8 | Insert pages multiple times | Shared UI components, themes and i18n | AddBackPagesParameters | chiama | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/BaseToolPanel.java:71 | new TaskExecutionRequest |
| 9 | Shared UI components, themes and i18n | PDF processing engine | TaskExecutionRequest for Sejda or BulkRotateTask | chiama | pdfsam-service/src/main/java/org/pdfsam/service/task/TaskExecutionController.java:88 | executionService.execute(event.parameters()) |
| 10 | Local PDF documents | PDF processing engine | input PDFs opened via SAMBox | legge | pdfsam-service/src/main/java/org/pdfsam/service/task/BulkRotateTask.java:76 | input.source.open(documentLoader) |
| 11 | PDF processing engine | Local PDF documents | rotated, extracted, mixed, or page-inserted output PDFs | scrive | pdfsam-service/src/main/java/org/pdfsam/service/task/BulkRotateTask.java:102 | parameters.getOutput().accept(outputWriter) |

### Output opening and tool chaining

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Shared UI components, themes and i18n, Desktop integration and audio, Desktop computer, Main window and sidebar, PDF document loader |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shared UI components, themes and i18n | Footer Open split menu button after task completion |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Desktop computer | Generated PDF or output folder opened in OS default viewer or file manager |
| shown value | Main window and sidebar | Selected target tool activated with output PDFs queued for loading |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Shared UI components, themes and i18n | click on Open or Open-with-tool item in footer OpenButton | attiva | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/OpenButton.java:82 | setOnAction(e -> |
| 2 | Shared UI components, themes and i18n | Desktop integration and audio | NativeOpenFileRequest for output PDF file or folder | chiama | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/OpenButton.java:110 | new NativeOpenFileRequest(file) |
| 3 | Desktop integration and audio | Desktop computer | OS default application open request via java.awt.Desktop | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/io/NativeOpenFileController.java:54 | Desktop.getDesktop().open(event.file()) |
| 4 | Shared UI components, themes and i18n | Main window and sidebar | SetActiveContentItemRequest switching to another compatible PDFsam tool | chiama | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/OpenButton.java:102 | new OpenWithMenuItem(m) |
| 5 | Shared UI components, themes and i18n | PDF document loader | PdfLoadRequest loading the previous output PDF into the chosen tool | chiama | pdfsam-service/src/main/java/org/pdfsam/service/pdf/PdfLoadController.java:76 | public void request(PdfLoadRequest event) |

### Opening PDF files passed on the command line

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Main window and sidebar, PDF document loader, Local PDF documents |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main window and sidebar | Launch of PDFsam Basic with one or more .pdf file arguments |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Main window and sidebar | Chosen tool activated and CLI PDFs queued for loading |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window and sidebar | PDF file path arguments passed via OS Open With or CLI launch | attiva | pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:137 | new InputPdfArgumentsConsumer().accept(rawParameters) |
| 2 | Local PDF documents | Main window and sidebar | readability check of passed PDF paths | legge | pdfsam-gui/src/main/java/org/pdfsam/gui/InputPdfArgumentsConsumer.java:44 | Files::isReadable |
| 3 | User | Main window and sidebar | target tool selection in OpenWithDialog | attiva | pdfsam-gui/src/main/java/org/pdfsam/gui/components/dialog/OpenWithDialog.java:126 | current.setOnAction((e) -> |
| 4 | Main window and sidebar | PDF document loader | PdfLoadRequest carrying the CLI PDF files for the chosen tool | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/components/dialog/OpenWithDialog.java:133 | eventStudio().broadcast(loadEvent, m.id()) |

### Workspace saving and loading

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Main window and sidebar, Workspace service, Shared UI components, themes and i18n, Workspace file, Recent workspaces |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main window and sidebar | Workspace sidebar button menu (Load, Save, Recents, Clear recents) |
| avvio di un processo | Main window and sidebar | Startup workspace auto-load from --workspace argument, .json argument, or WORKSPACE_PATH setting |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Workspace file | JSON workspace file written on disk |
| state change | Recent workspaces | Recent workspace list updated in Java Preferences |
| shown value | Shared UI components, themes and i18n | All tool panels restored to saved workspace state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window and sidebar | Save or Load selection in WorkspaceMenu (or recent workspace item) | attiva | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/workspace/WorkspaceMenu.java:61 | save.setOnAction(e -> saveWorkspace()) |
| 2 | Main window and sidebar | Workspace service | SaveWorkspaceRequest or LoadWorkspaceRequest with chosen JSON file | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/workspace/WorkspaceMenu.java:83 | new SaveWorkspaceRequest(p.toFile()) |
| 3 | Workspace service | Shared UI components, themes and i18n | per-tool SaveWorkspaceRequest / LoadWorkspaceResponse broadcast | chiama | pdfsam-service/src/main/java/org/pdfsam/service/ui/WorkspaceController.java:75 | eventStudio().broadcast(event, m.id()) |
| 4 | Shared UI components, themes and i18n | Workspace service | collected tool state map (optionally with AES-encrypted PDF passwords) | trasferisce | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/selection/single/SingleSelectionPane.java:262 | encrypt(descriptor.getPassword()) |
| 5 | Workspace service | Workspace file | serialized workspace JSON | scrive | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultWorkspaceService.java:53 | objectMapper.writeValue(destination, data) |
| 6 | Workspace file | Workspace service | deserialized workspace JSON map | legge | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultWorkspaceService.java:66 | objectMapper.readValue(workspace, Map.class) |
| 7 | Workspace service | Recent workspaces | updated LRU list of recently loaded workspace paths (flushed on shutdown) | scrive | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultRecentWorkspacesService.java:104 | this.repo.saveString(v, k) |

### User preferences configuration

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Settings, Application settings, Shared UI components, themes and i18n |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Checkboxes, dropdowns, file/directory choosers, and text fields on the Settings screen |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application settings | Updated preference persisted under /org/pdfsam/user/conf |
| shown value | Shared UI components, themes and i18n | Theme, font, or locale updated in the running application |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application settings | Settings | current saved preference values | legge | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/PreferenceConfig.java:93 | app().persistentSettings().get(STARTUP_MODULE) |
| 2 | User | Settings | changes to theme, locale, font, behavior, workspace, or output defaults | attiva | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/PreferenceAppearencePane.java:57 | new SetLocaleRequest(newValue.key()) |
| 3 | Settings | Application settings | persisted boolean, string, or integer preference value | scrive | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/PreferenceCheckBox.java:48 | context.persistentSettings().set(property, newVal) |
| 4 | Settings | Shared UI components, themes and i18n | live theme, font, and locale updates | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/PreferenceConfig.java:111 | app().runtimeState().theme(theme) |

### Application log capture and export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, tecnico |
| nodes | PDF processing engine, Logs, User, Saved log file, Desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Logs | Save log, Copy, or Clear buttons/menu items in Logs screen |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Saved log file | Application log lines written to user-selected .log file |
| state change | Desktop computer | Selected log lines placed on the system clipboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PDF processing engine | Logs | tinylog log entries broadcast via BroadcastingWriter into LogMessagesController buffer | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/BroadcastingWriter.java:63 | new LogMessage( |
| 2 | Logs | User | formatted application log lines in LogListView | trasferisce | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/LogMessagesController.java:55 | eventStudio().add(LogMessage.class |
| 3 | User | Logs | Save log or Copy action in Logs toolbar or context menu | attiva | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/LogPaneToolbar.java:69 | new SaveLogRequest() |
| 4 | Logs | Saved log file | all buffered log messages written to PDFsam.log | scrive | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/LogPane.java:95 | writeContent(logView.getItems()).to(saveTo) |
| 5 | Logs | Desktop computer | selected log lines copied to system clipboard | scrive | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/LogPane.java:108 | Clipboard.getSystemClipboard().setContent(content) |

### Application shutdown and state persistence

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | User, Main window and sidebar, Window state service, Window status, Sidebar tool order, Workspace service, Workspace file, Recent workspaces |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main window and sidebar | Exit sidebar button, window close button, or Quit accelerator |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Window status | Latest stage geometry saved in Preferences |
| state change | Sidebar tool order | Sidebar drag order saved if modified |
| state change | Recent workspaces | Recent workspace list flushed to Preferences |
| state change | Workspace file | Default workspace saved if SAVE_WORKSPACE_ON_EXIT is enabled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main window and sidebar | window close, Exit button, or Ctrl/Cmd+Q shortcut | attiva | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/ExitButton.java:39 | Platform.exit() |
| 2 | Main window and sidebar | Window state service | SetLatestStageStatusRequest with final window geometry | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:243 | new SetLatestStageStatusRequest(status) |
| 3 | Window state service | Window status | persisted StageStatus JSON | scrive | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultStageService.java:48 | repo.save(STAGE_STATUS_KEY, status) |
| 4 | Main window and sidebar | Sidebar tool order | reordered tool indices if changed during session | scrive | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/ToolsButtons.java:129 | repo.saveInt(TOOL_ORDER |
| 5 | Main window and sidebar | Workspace service | auto-save SaveWorkspaceRequest (if enabled) or WorkspaceCloseEvent | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:254 | new SaveWorkspaceRequest(workspacePath.toFile()) |
| 6 | Workspace service | Workspace file | updated workspace JSON | scrive | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultWorkspaceService.java:53 | objectMapper.writeValue(destination, data) |
| 7 | Workspace service | Recent workspaces | flushed LRU cache of recent workspace paths on ShutdownEvent | scrive | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultRecentWorkspacesService.java:104 | this.repo.saveString(v, k) |

### Update availability check

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, funzionale |
| nodes | Main window and sidebar, Settings, User, Update, news and premium client, PDFsam website |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main window and sidebar | Automatic update check on startup unless disabled by setting or -Dorg.pdfsam.disable.updates=true |
| controllo dell'interfaccia | Settings | Check for updates button in Settings > Behavior |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Main window and sidebar | Sticky download notification if a newer version exists, or No update notification on manual check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main window and sidebar | Update, news and premium client | startup UpdateCheckRequest when CHECK_UPDATES is enabled | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:189 | new UpdateCheckRequest(false) |
| 2 | User | Settings | manual click on Check for updates button | attiva | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/CheckForUpdatesButton.java:41 | new UpdateCheckRequest(true) |
| 3 | Settings | Update, news and premium client | UpdateCheckRequest(notifyIfNoUpdates=true) | chiama | pdfsam-service/src/main/java/org/pdfsam/service/update/UpdatesController.java:57 | public void checkForUpdates(UpdateCheckRequest event) |
| 4 | Update, news and premium client | PDFsam website | HTTP GET /current-version?c=<version> requesting latest release JSON | chiama | pdfsam-service/src/main/java/org/pdfsam/service/update/DefaultUpdateService.java:58 | BrandableProperty.CURRENT_VERSION_URL |
| 5 | Update, news and premium client | Main window and sidebar | UpdateAvailableEvent or NoUpdateAvailable toast notification | trasferisce | pdfsam-gui/src/main/java/org/pdfsam/gui/components/notification/NotificationsController.java:167 | public void onUpdateAvailable(UpdateAvailableEvent event) |

### News feed retrieval and display

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, funzionale |
| nodes | Main window and sidebar, Update, news and premium client, PDFsam website, News read state, What's new, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main window and sidebar | Automatic news fetch at application startup when CHECK_FOR_NEWS is enabled |
| controllo dell'interfaccia | Main window and sidebar | News sidebar button toggling the What's new panel |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | What's new | News panel populated with announcements from pdfsam.org |
| state change | News read state | Latest seen news IDs persisted under /org/pdfsam/user/news |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main window and sidebar | Update, news and premium client | startup FetchLatestNewsRequest when CHECK_FOR_NEWS is enabled | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:195 | FetchLatestNewsRequest.INSTANCE |
| 2 | Update, news and premium client | PDFsam website | HTTP GET /whats-new requesting NewsData JSON array | chiama | pdfsam-service/src/main/java/org/pdfsam/service/news/DefaultNewsService.java:67 | BrandableProperty.NEWS_URL |
| 3 | News read state | Update, news and premium client | last seen news and important-news IDs | legge | pdfsam-service/src/main/java/org/pdfsam/service/news/NewsController.java:63 | service.getLatestNewsSeen() |
| 4 | Update, news and premium client | What's new | LatestNewsResponse populating news items | trasferisce | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/news/NewsPanel.java:78 | public void onLatestNews(LatestNewsResponse e) |
| 5 | Update, news and premium client | Main window and sidebar | unread news badge and sticky NewImportantNewsEvent notification | trasferisce | pdfsam-gui/src/main/java/org/pdfsam/gui/components/notification/NotificationsController.java:187 | public void onNewImportantNews(NewImportantNewsEvent event) |
| 6 | User | Main window and sidebar | click on News sidebar button | attiva | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/NewsButton.java:47 | ToggleNewsPanelRequest.INSTANCE |
| 7 | Main window and sidebar | Update, news and premium client | ToggleNewsPanelRequest marking latest news as seen | chiama | pdfsam-service/src/main/java/org/pdfsam/service/news/NewsController.java:77 | public void onShowNewsPanel(ToggleNewsPanelRequest req) |
| 8 | Update, news and premium client | News read state | updated latest.news.id and latest.important.news.id | scrive | pdfsam-service/src/main/java/org/pdfsam/service/news/DefaultNewsService.java:82 | this.repo.saveInt(LATEST_NEWS_ID, id) |

### Premium modules catalog fetch

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Main window and sidebar, Update, news and premium client, PDFsam website, Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main window and sidebar | Automatic premium modules fetch on startup when PREMIUM_MODULES is enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Home | Premium features section appended to the Home dashboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main window and sidebar | Update, news and premium client | startup FetchPremiumModulesRequest when PREMIUM_MODULES is enabled | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:224 | FetchPremiumModulesRequest.INSTANCE |
| 2 | Update, news and premium client | PDFsam website | HTTP GET /premium-modules requesting PremiumTool JSON array | chiama | pdfsam-service/src/main/java/org/pdfsam/service/premium/DefaultPremiumToolsService.java:57 | BrandableProperty.PREMIUM_TOOLS_URL |
| 3 | Update, news and premium client | Home | PremiumToolsResponse rendering Premium features tiles | trasferisce | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/home/HomePane.java:70 | public void onPremiumModules(PremiumToolsResponse e) |

### External link opening and post-task donation or share prompt

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, operativo |
| nodes | Tool usage statistics, Main window and sidebar, About, Home, What's new, User, Desktop integration and audio, Desktop computer, PDFsam website, Bluesky, Facebook |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | About | Hyperlink buttons in About screen |
| controllo dell'interfaccia | Home | Premium tool tile button |
| controllo dell'interfaccia | What's new | Clickable news headline |
| cambio di un dato | Main window and sidebar | Every 5th completed task triggers a donation or social-share notification |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Desktop computer | External web page opened in the user's default browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tool usage statistics | Main window and sidebar | total executed task count checked every 5 completions | legge | pdfsam-gui/src/main/java/org/pdfsam/gui/components/notification/NotificationsController.java:120 | service.getTotalUsages() |
| 2 | Main window and sidebar | User | sticky donation or social share notification | trasferisce | pdfsam-gui/src/main/java/org/pdfsam/gui/components/notification/NotificationsController.java:138 | PDFsam worked hard! |
| 3 | User | About | click on documentation, tracker, support, donate, or social hyperlink | attiva | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutPane.java:109 | addHyperlink(UniconsLine.BUG |
| 4 | User | Home | click on a PremiumToolTile | attiva | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/home/PremiumToolTile.java:35 | new NativeOpenUrlRequest(tool.url()) |
| 5 | User | What's new | click on a news item title | attiva | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/news/News.java:62 | new NativeOpenUrlRequest(data.link()) |
| 6 | About | Desktop integration and audio | NativeOpenUrlRequest | chiama | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/commons/UrlButton.java:70 | new NativeOpenUrlRequest(url) |
| 7 | Home | Desktop integration and audio | NativeOpenUrlRequest for premium tool URL | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/home/PremiumToolTile.java:35 | new NativeOpenUrlRequest(tool.url()) |
| 8 | What's new | Desktop integration and audio | NativeOpenUrlRequest for news article URL | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/news/News.java:62 | new NativeOpenUrlRequest(data.link()) |
| 9 | Main window and sidebar | Desktop integration and audio | NativeOpenUrlRequest from donation, share, update, or important-news notification | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/components/notification/NotificationsController.java:144 | UrlButton.styledUrlButton |
| 10 | Desktop integration and audio | Desktop computer | browser launch via HostServices.showDocument or OS open/explorer/xdg-open fallback | chiama | pdfsam-gui/src/main/java/org/pdfsam/gui/io/NativeOpenUrlController.java:53 | services.showDocument(event.url()) |
| 11 | Desktop computer | PDFsam website | browser navigation to pdfsam.org pages | chiama | pdfsam-basic/src/main/resources/pdfsam.properties:6 | pdfsam.home.url=https://pdfsam.org |
| 12 | Desktop computer | Bluesky | browser navigation to Bluesky compose or profile URL | chiama | pdfsam-basic/src/main/resources/pdfsam.properties:23 | https://bsky.app/intent/compose |
| 13 | Desktop computer | Facebook | browser navigation to Facebook sharer or page URL | chiama | pdfsam-basic/src/main/resources/pdfsam.properties:24 | https://www.facebook.com/sharer/sharer.php |

### Windows MSI default configuration injection

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | User, Windows MSI and MSIX installers, Installer configuration file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Windows MSI and MSIX installers | Deferred WiX CustomActions.AddLine execution during MSI installation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Installer configuration file | Installed app/pdfsam.cfg updated with default JVM system properties |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Windows MSI and MSIX installers | installer wizard choices (language, update/news/sounds/premium/compression/overwrite defaults) | attiva | pdfsam-basic/src/msi/pdfsam.wxs:30 | DllEntry="AddLine" |
| 2 | Windows MSI and MSIX installers | Installer configuration file | java-options=-Dorg.pdfsam.default.* lines appended to app/pdfsam.cfg | scrive | pdfsam-basic/src/msi/CA/AddLine/AddLine/CustomAction.cs:16 | org.pdfsam.default.checkforupdate= |

### Continuous integration build and headless UI verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CI build workflow, Github Actions, Shared UI components, themes and i18n, Test suites and test support |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI build workflow | Push to any branch triggers build.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Test suites and test support | Build and test verification status reported per OS matrix job |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CI build workflow | git push triggering build.yml on macOS, Ubuntu, and Windows runners | attiva | .github/workflows/build.yml:3 | on: [push] |
| 2 | CI build workflow | Github Actions | Liberica JDK 25+FX setup and gettext installation | chiama | .github/workflows/build.yml:24 | distribution: 'liberica' |
| 3 | CI build workflow | Shared UI components, themes and i18n | Maven build compiling 54 gettext .po catalogs into Java resource bundles | chiama | pdfsam-i18n/pom.xml:41 | <id>gettext-dist</id> |
| 4 | CI build workflow | Test suites and test support | mvn verify executing JUnit 5, ArchUnit, and headless TestFX/Monocle tests under xvfb-run on Ubuntu | chiama | .github/workflows/build.yml:35 | xvfb-run mvn |

### Multi-platform release packaging, signing, and publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Release workflow, Github Actions, NuGet, Installers and packaging, Azure Trusted Signing, Apple notarization service, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Release workflow | Push of any git tag triggers release.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | Draft GitHub Release populated with signed multi-platform installers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Release workflow | git tag push triggering release.yml across four OS runners | attiva | .github/workflows/release.yml:5 | tags: |
| 2 | Release workflow | Github Actions | GPG key, Apple code-signing certificate, and Liberica JDK 25+FX setup | chiama | .github/workflows/release.yml:25 | crazy-max/ghaction-import-gpg |
| 3 | Release workflow | NuGet | download of Microsoft.Trusted.Signing.Client 1.0.60 on Windows | chiama | .github/workflows/release.yml:72 | nuget install $pkg -Version $version |
| 4 | Release workflow | Installers and packaging | mvn clean install -DskipTests -Drelease invoking jlink, jpackage, WiX, MakeAppx, jdeb, GPG signing, and portable assemblies | chiama | .github/workflows/release.yml:93 | mvn clean install -DskipTests -Drelease --batch-mode |
| 5 | Installers and packaging | Azure Trusted Signing | signing and timestamping of Windows EXEs, DLLs, and MSI installer | chiama | pdfsam-basic/src/msi/Build.cmd:38 | http://timestamp.acs.microsoft.com |
| 6 | Installers and packaging | Apple notarization service | submission of signed macOS DMG to Apple notary service | chiama | pdfsam-basic/src/dmg/notarize_dmg.sh:26 | xcrun notarytool submit |
| 7 | Release workflow | GitHub | upload of .deb, .dmg, .msi, .msix, .zip, .tar.gz and .asc signatures to a draft GitHub Release | scrive | .github/workflows/release.yml:95 | softprops/action-gh-release |

### Maven Central artifact publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, PDFsam Basic, Sonatype Central |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | PDFsam Basic | Maven deploy with basic-release profile (-Drelease) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Sonatype Central | Signed Maven modules published to Maven Central |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | PDFsam Basic | Maven deploy with -Drelease activating the basic-release profile | attiva | pom.xml:95 | <id>basic-release</id> |
| 2 | PDFsam Basic | Sonatype Central | auto-publishing of GPG-signed Maven artifacts via central-publishing-maven-plugin | scrive | pom.xml:152 | <artifactId>central-publishing-maven-plugin</artifactId> |

### Automated dependency update checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Dependabot, Dependabot configuration, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | Weekly Dependabot scan configured in .github/dependabot.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | Up to 20 open dependency update pull requests per ecosystem |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependabot configuration | Dependabot | weekly schedule for maven and github-actions ecosystems | legge | .github/dependabot.yml:3 | package-ecosystem: "maven" |
| 2 | Dependabot | GitHub | automated dependency update pull requests | scrive | .github/dependabot.yml:7 | open-pull-requests-limit: 20 |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| maven-module | . | pom.xml |
| maven-module | pdfsam-basic | pdfsam-basic/pom.xml |
| maven-module | pdfsam-core | pdfsam-core/pom.xml |
| maven-module | pdfsam-docs | pdfsam-docs/pom.xml |
| maven-module | pdfsam-fonts | pdfsam-fonts/pom.xml |
| maven-module | pdfsam-gui | pdfsam-gui/pom.xml |
| maven-module | pdfsam-i18n | pdfsam-i18n/pom.xml |
| maven-module | pdfsam-model | pdfsam-model/pom.xml |
| maven-module | pdfsam-persistence | pdfsam-persistence/pom.xml |
| maven-module | pdfsam-service | pdfsam-service/pom.xml |
| maven-module | pdfsam-test | pdfsam-test/pom.xml |
| maven-module | pdfsam-themes | pdfsam-themes/pom.xml |
| maven-module | pdfsam-ui-components | pdfsam-ui-components/pom.xml |
| maven-module | pdfsam-tools/pdfsam-merge | pdfsam-tools/pdfsam-merge/pom.xml |
| maven-module | pdfsam-tools/pdfsam-simple-split | pdfsam-tools/pdfsam-simple-split/pom.xml |
| maven-module | pdfsam-tools/pdfsam-split-by-size | pdfsam-tools/pdfsam-split-by-size/pom.xml |
| maven-module | pdfsam-tools/pdfsam-split-by-bookmarks | pdfsam-tools/pdfsam-split-by-bookmarks/pom.xml |
| maven-module | pdfsam-tools/pdfsam-alternate-mix | pdfsam-tools/pdfsam-alternate-mix/pom.xml |
| maven-module | pdfsam-tools/pdfsam-rotate | pdfsam-tools/pdfsam-rotate/pom.xml |
| maven-module | pdfsam-tools/pdfsam-extract | pdfsam-tools/pdfsam-extract/pom.xml |
| maven-module | pdfsam-tools/pdfsam-backpages | pdfsam-tools/pdfsam-backpages/pom.xml |
| dotnet-project | pdfsam-basic/src/msi/CA/AddLine/AddLine | pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | test | runnable | description | start |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| org.pdfsam:pdfsam-parent |  | . | maven | pom.xml |  | xml, yaml, markdown | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}, {"tool": "java", "version": "25", "declared_in": ".github/workflows/build.yml:23"}, {"tool": "java", "version": "25", "declared_in": ".github/workflows/release.yml:39"}]` | maven, java, javafx, sejda, junit5, mockito, assertj, hamcrest, junit-pioneer, archunit, tinylog, slf4j, awaitility, testfx, javafx-monocle, ikonli, hibernate-validator, jakarta-validation, jakarta-el, jakarta-inject, github-actions, dependabot, gpg, sonatype-central | `{"command": "mvn --batch-mode --update-snapshots verify", "declared_in": ".github/workflows/build.yml:51", "runner": "maven-surefire (junit5)", "source": "ci"}` | no | Maven aggregator and parent POM of PDFsam Basic: lists the 20 modules and holds the shared build, dependency and release configuration. |  |
| org.pdfsam:pdfsam-basic | desktop | pdfsam-basic | maven | pdfsam-basic/pom.xml |  | java, xml, shell, batchfile, applescript, properties, csharp | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx, commons-lang3, eventstudio, pdfsam-injector, jakarta-inject, tinylog, slf4j, sejda, sambox, jlink, jpackage, jdeb, wix, msix, junit5 | `{"command": "mvn -pl pdfsam-basic test", "declared_in": "pdfsam-basic/pom.xml:13", "runner": "junit5", "source": "convention"}` | yes | The PDFsam Basic JavaFX desktop application: its main class, and the assembly and packaging of the installers (MSI, MSIX, DEB, DMG). | `{"command": "pdfsam-basic/src/assembly/resources/bin/pdfsam.sh", "declared_in": "pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:105", "port": null}` |
| org.pdfsam:pdfsam-core | library | pdfsam-core | maven | pdfsam-core/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx, sejda-commons, pdfsam-injector, java-preferences, javax-crypto-aes, serviceloader, junit5, archunit, mockito, assertj | `{"command": "mvn -pl pdfsam-core test", "declared_in": "pdfsam-core/pom.xml:12", "runner": "junit5", "source": "convention"}` | no | Core PDFsam library: application context, preferences, conversion and validation support shared by the other modules. |  |
| org.pdfsam:pdfsam-docs | docs | pdfsam-docs | maven | pdfsam-docs/pom.xml |  | xml, html, css |  | maven, checkstyle, eclipse, intellij-idea |  | no | Documentation module: licence, IDE code style and Checkstyle settings, graphics and the HTML news template. |  |
| org.pdfsam:pdfsam-fonts | library | pdfsam-fonts | maven | pdfsam-fonts/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, sejda-model, serviceloader, junit5 | `{"command": "mvn -pl pdfsam-fonts test", "declared_in": "pdfsam-fonts/pom.xml:13", "runner": "junit5", "source": "convention"}` | no | Bundled Unicode fonts, given to Sejda through its Type0FontsProvider service. |  |
| org.pdfsam:pdfsam-gui | library | pdfsam-gui | maven | pdfsam-gui/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx, javafx-controls, javafx-media, ikonli, eventstudio, pdfsam-injector, jakarta-inject, sejda-model, commons-lang3, commons-io, tinylog, slf4j, serviceloader, junit5, testfx, archunit, mockito, assertj | `{"command": "mvn -pl pdfsam-gui test", "declared_in": "pdfsam-gui/pom.xml:12", "runner": "junit5", "source": "convention"}` | no | The JavaFX interface of PDFsam Basic: main window, dashboard, dialogs, log and news panels, started by the application module. |  |
| org.pdfsam:pdfsam-i18n | library | pdfsam-i18n | maven | pdfsam-i18n/pom.xml |  | java, xml, gettext, shell, properties | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx-base, eventstudio, gettext, gettext-maven-plugin, junit5, archunit | `{"command": "mvn -pl pdfsam-i18n test", "declared_in": "pdfsam-i18n/pom.xml:12", "runner": "junit5", "source": "convention"}` | no | Internationalization for PDFsam: the gettext catalogues and the context that serves translated strings. |  |
| org.pdfsam:pdfsam-model | library | pdfsam-model | maven | pdfsam-model/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx-controls, sejda-model, sejda-conversion, eventstudio, ikonli, junit5, archunit | `{"command": "mvn -pl pdfsam-model test", "declared_in": "pdfsam-model/pom.xml:12", "runner": "junit5", "source": "convention"}` | no | The model of PDFsam Basic: events, tool SPI, PDF document descriptors and task parameters. |  |
| org.pdfsam:pdfsam-persistence | library | pdfsam-persistence | maven | pdfsam-persistence/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, java-preferences, jackson, junit5, archunit | `{"command": "mvn -pl pdfsam-persistence test", "declared_in": "pdfsam-persistence/pom.xml:12", "runner": "junit5", "source": "convention"}` | no | Persistence layer for PDFsam: stores entities as JSON in the Java Preferences. |  |
| org.pdfsam:pdfsam-service | library | pdfsam-service | maven | pdfsam-service/pom.xml |  | java, xml, json | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx, sejda-core, sejda-sambox, sejda-model, bouncy-castle, brotli, hibernate-validator, jackson, eventstudio, pdfsam-injector, jakarta-inject, commons-lang3, slf4j, junit5, archunit, mockito | `{"command": "mvn -pl pdfsam-service test", "declared_in": "pdfsam-service/pom.xml:12", "runner": "junit5", "source": "convention"}` | no | Service layer for PDFsam: PDF loading, task execution through Sejda, news, updates and workspace persistence. |  |
| org.pdfsam:pdfsam-test | library | pdfsam-test | maven | pdfsam-test/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, junit5, javafx-swing, eventstudio, commons-lang3 |  | no | Test utilities of PDFsam Basic: JUnit 5 extensions for the JavaFX thread and EventStudio, and test tools. |  |
| org.pdfsam:pdfsam-themes | library | pdfsam-themes | maven | pdfsam-themes/pom.xml |  | java, css, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx-css, serviceloader |  | no | The themes of PDFsam Basic (light and dark variants) with their style sheets, given through the Theme service. |  |
| org.pdfsam:pdfsam-ui-components | library | pdfsam-ui-components | maven | pdfsam-ui-components/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx-controls, ikonli, eventstudio, pdfsam-injector, jakarta-inject, sejda-model, commons-lang3, commons-io, junit5, testfx, archunit | `{"command": "mvn -pl pdfsam-ui-components test", "declared_in": "pdfsam-ui-components/pom.xml:12", "runner": "junit5", "source": "convention"}` | no | Reusable JavaFX components used in PDFsam Basic. |  |
| org.pdfsam:pdfsam-merge | plugin | pdfsam-tools/pdfsam-merge | maven | pdfsam-tools/pdfsam-merge/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx-controls, ikonli, sejda-model, pdfsam-injector, jakarta-inject, commons-lang3, serviceloader, junit5, testfx, archunit | `{"command": "mvn -pl pdfsam-tools/pdfsam-merge test", "declared_in": "pdfsam-tools/pdfsam-merge/pom.xml:13", "runner": "junit5", "source": "convention"}` | no | The merge tool of PDFsam, a Tool service the application loads. |  |
| org.pdfsam:pdfsam-simple-split | plugin | pdfsam-tools/pdfsam-simple-split | maven | pdfsam-tools/pdfsam-simple-split/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx-controls, ikonli, sejda-model, pdfsam-injector, jakarta-inject, commons-lang3, serviceloader, junit5, testfx, archunit | `{"command": "mvn -pl pdfsam-tools/pdfsam-simple-split test", "declared_in": "pdfsam-tools/pdfsam-simple-split/pom.xml:13", "runner": "junit5", "source": "convention"}` | no | The simple split tool of PDFsam, a Tool service the application loads. |  |
| org.pdfsam:pdfsam-split-by-size | plugin | pdfsam-tools/pdfsam-split-by-size | maven | pdfsam-tools/pdfsam-split-by-size/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx-controls, ikonli, sejda-model, pdfsam-injector, jakarta-inject, commons-lang3, serviceloader, junit5, testfx, archunit | `{"command": "mvn -pl pdfsam-tools/pdfsam-split-by-size test", "declared_in": "pdfsam-tools/pdfsam-split-by-size/pom.xml:13", "runner": "junit5", "source": "convention"}` | no | The split by size tool of PDFsam, a Tool service the application loads. |  |
| org.pdfsam:pdfsam-split-by-bookmarks | plugin | pdfsam-tools/pdfsam-split-by-bookmarks | maven | pdfsam-tools/pdfsam-split-by-bookmarks/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx-controls, ikonli, sejda-model, pdfsam-injector, jakarta-inject, commons-lang3, serviceloader, junit5, testfx, archunit | `{"command": "mvn -pl pdfsam-tools/pdfsam-split-by-bookmarks test", "declared_in": "pdfsam-tools/pdfsam-split-by-bookmarks/pom.xml:13", "runner": "junit5", "source": "convention"}` | no | The split by bookmarks tool of PDFsam, a Tool service the application loads. |  |
| org.pdfsam:pdfsam-alternate-mix | plugin | pdfsam-tools/pdfsam-alternate-mix | maven | pdfsam-tools/pdfsam-alternate-mix/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx-controls, ikonli, sejda-model, pdfsam-injector, jakarta-inject, commons-lang3, serviceloader, junit5, archunit | `{"command": "mvn -pl pdfsam-tools/pdfsam-alternate-mix test", "declared_in": "pdfsam-tools/pdfsam-alternate-mix/pom.xml:12", "runner": "junit5", "source": "convention"}` | no | The alternate mix tool of PDFsam, a Tool service the application loads. |  |
| org.pdfsam:pdfsam-rotate | plugin | pdfsam-tools/pdfsam-rotate | maven | pdfsam-tools/pdfsam-rotate/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx-controls, ikonli, sejda-model, pdfsam-injector, jakarta-inject, commons-lang3, serviceloader, junit5, testfx, archunit | `{"command": "mvn -pl pdfsam-tools/pdfsam-rotate test", "declared_in": "pdfsam-tools/pdfsam-rotate/pom.xml:13", "runner": "junit5", "source": "convention"}` | no | The rotate tool of PDFsam, a Tool service the application loads. |  |
| org.pdfsam:pdfsam-extract | plugin | pdfsam-tools/pdfsam-extract | maven | pdfsam-tools/pdfsam-extract/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx-controls, ikonli, sejda-model, pdfsam-injector, jakarta-inject, commons-lang3, serviceloader, junit5, testfx, archunit | `{"command": "mvn -pl pdfsam-tools/pdfsam-extract test", "declared_in": "pdfsam-tools/pdfsam-extract/pom.xml:13", "runner": "junit5", "source": "convention"}` | no | The extract pages tool of PDFsam, a Tool service the application loads. |  |
| org.pdfsam:pdfsam-backpages | plugin | pdfsam-tools/pdfsam-backpages | maven | pdfsam-tools/pdfsam-backpages/pom.xml |  | java, xml | `[{"tool": "java", "version": "25", "declared_in": "pom.xml:239"}]` | maven, java, jpms, javafx-controls, ikonli, sejda-model, pdfsam-injector, jakarta-inject, commons-lang3, serviceloader, junit5, testfx, archunit | `{"command": "mvn -pl pdfsam-tools/pdfsam-backpages test", "declared_in": "pdfsam-tools/pdfsam-backpages/pom.xml:13", "runner": "junit5", "source": "convention"}` | no | The add backpages tool of PDFsam, a Tool service the application loads. |  |
| AddLine | plugin | pdfsam-basic/src/msi/CA/AddLine/AddLine | msbuild | pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "v3.5", "declared_in": "pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj:13"}]` | dotnet-framework, csharp, msbuild, wix |  | no | C# custom action of the WiX MSI installer of PDFsam Basic, built as a library the installer loads. |  |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| parent | org.pdfsam:pdfsam-basic | org.pdfsam:pdfsam-parent | pdfsam-basic/pom.xml:8 |
| compile | org.pdfsam:pdfsam-basic | org.pdfsam:pdfsam-gui | pdfsam-basic/pom.xml:709 |
| compile | org.pdfsam:pdfsam-basic | org.pdfsam:pdfsam-fonts | pdfsam-basic/pom.xml:720 |
| parent | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-parent | pdfsam-gui/pom.xml:7 |
| compile | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-i18n | pdfsam-gui/pom.xml:51 |
| compile | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-model | pdfsam-gui/pom.xml:56 |
| compile | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-core | pdfsam-gui/pom.xml:61 |
| compile | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-ui-components | pdfsam-gui/pom.xml:66 |
| compile | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-service | pdfsam-gui/pom.xml:71 |
| compile | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-themes | pdfsam-gui/pom.xml:76 |
| compile | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-merge | pdfsam-gui/pom.xml:89 |
| compile | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-simple-split | pdfsam-gui/pom.xml:94 |
| compile | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-split-by-size | pdfsam-gui/pom.xml:99 |
| compile | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-split-by-bookmarks | pdfsam-gui/pom.xml:104 |
| compile | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-alternate-mix | pdfsam-gui/pom.xml:109 |
| compile | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-rotate | pdfsam-gui/pom.xml:114 |
| compile | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-extract | pdfsam-gui/pom.xml:119 |
| compile | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-backpages | pdfsam-gui/pom.xml:124 |
| test | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-test | pdfsam-gui/pom.xml:179 |
| parent | org.pdfsam:pdfsam-ui-components | org.pdfsam:pdfsam-parent | pdfsam-ui-components/pom.xml:7 |
| compile | org.pdfsam:pdfsam-ui-components | org.pdfsam:pdfsam-core | pdfsam-ui-components/pom.xml:35 |
| compile | org.pdfsam:pdfsam-ui-components | org.pdfsam:pdfsam-persistence | pdfsam-ui-components/pom.xml:40 |
| compile | org.pdfsam:pdfsam-ui-components | org.pdfsam:pdfsam-model | pdfsam-ui-components/pom.xml:45 |
| compile | org.pdfsam:pdfsam-ui-components | org.pdfsam:pdfsam-i18n | pdfsam-ui-components/pom.xml:66 |
| test | org.pdfsam:pdfsam-ui-components | org.pdfsam:pdfsam-test | pdfsam-ui-components/pom.xml:102 |
| parent | org.pdfsam:pdfsam-service | org.pdfsam:pdfsam-parent | pdfsam-service/pom.xml:7 |
| compile | org.pdfsam:pdfsam-service | org.pdfsam:pdfsam-core | pdfsam-service/pom.xml:40 |
| test | org.pdfsam:pdfsam-service | org.pdfsam:pdfsam-test | pdfsam-service/pom.xml:94 |
| parent | org.pdfsam:pdfsam-core | org.pdfsam:pdfsam-parent | pdfsam-core/pom.xml:7 |
| compile | org.pdfsam:pdfsam-core | org.pdfsam:pdfsam-i18n | pdfsam-core/pom.xml:35 |
| compile | org.pdfsam:pdfsam-core | org.pdfsam:pdfsam-model | pdfsam-core/pom.xml:40 |
| compile | org.pdfsam:pdfsam-core | org.pdfsam:pdfsam-persistence | pdfsam-core/pom.xml:45 |
| compile | org.pdfsam:pdfsam-core | org.pdfsam:pdfsam-themes | pdfsam-core/pom.xml:50 |
| test | org.pdfsam:pdfsam-core | org.pdfsam:pdfsam-test | pdfsam-core/pom.xml:60 |
| parent | org.pdfsam:pdfsam-model | org.pdfsam:pdfsam-parent | pdfsam-model/pom.xml:7 |
| compile | org.pdfsam:pdfsam-model | org.pdfsam:pdfsam-i18n | pdfsam-model/pom.xml:35 |
| parent | org.pdfsam:pdfsam-themes | org.pdfsam:pdfsam-parent | pdfsam-themes/pom.xml:7 |
| compile | org.pdfsam:pdfsam-themes | org.pdfsam:pdfsam-i18n | pdfsam-themes/pom.xml:35 |
| parent | org.pdfsam:pdfsam-test | org.pdfsam:pdfsam-parent | pdfsam-test/pom.xml:7 |
| compile | org.pdfsam:pdfsam-test | org.pdfsam:pdfsam-model | pdfsam-test/pom.xml:35 |
| parent | org.pdfsam:pdfsam-i18n | org.pdfsam:pdfsam-parent | pdfsam-i18n/pom.xml:7 |
| parent | org.pdfsam:pdfsam-persistence | org.pdfsam:pdfsam-parent | pdfsam-persistence/pom.xml:7 |
| parent | org.pdfsam:pdfsam-fonts | org.pdfsam:pdfsam-parent | pdfsam-fonts/pom.xml:8 |
| parent | org.pdfsam:pdfsam-docs | org.pdfsam:pdfsam-parent | pdfsam-docs/pom.xml:7 |
| parent | org.pdfsam:pdfsam-merge | org.pdfsam:pdfsam-parent | pdfsam-tools/pdfsam-merge/pom.xml:8 |
| compile | org.pdfsam:pdfsam-merge | org.pdfsam:pdfsam-ui-components | pdfsam-tools/pdfsam-merge/pom.xml:44 |
| compile | org.pdfsam:pdfsam-merge | org.pdfsam:pdfsam-model | pdfsam-tools/pdfsam-merge/pom.xml:49 |
| compile | org.pdfsam:pdfsam-merge | org.pdfsam:pdfsam-core | pdfsam-tools/pdfsam-merge/pom.xml:54 |
| test | org.pdfsam:pdfsam-merge | org.pdfsam:pdfsam-test | pdfsam-tools/pdfsam-merge/pom.xml:90 |
| parent | org.pdfsam:pdfsam-simple-split | org.pdfsam:pdfsam-parent | pdfsam-tools/pdfsam-simple-split/pom.xml:8 |
| compile | org.pdfsam:pdfsam-simple-split | org.pdfsam:pdfsam-ui-components | pdfsam-tools/pdfsam-simple-split/pom.xml:44 |
| compile | org.pdfsam:pdfsam-simple-split | org.pdfsam:pdfsam-model | pdfsam-tools/pdfsam-simple-split/pom.xml:49 |
| compile | org.pdfsam:pdfsam-simple-split | org.pdfsam:pdfsam-core | pdfsam-tools/pdfsam-simple-split/pom.xml:54 |
| test | org.pdfsam:pdfsam-simple-split | org.pdfsam:pdfsam-test | pdfsam-tools/pdfsam-simple-split/pom.xml:90 |
| parent | org.pdfsam:pdfsam-split-by-size | org.pdfsam:pdfsam-parent | pdfsam-tools/pdfsam-split-by-size/pom.xml:8 |
| compile | org.pdfsam:pdfsam-split-by-size | org.pdfsam:pdfsam-ui-components | pdfsam-tools/pdfsam-split-by-size/pom.xml:44 |
| compile | org.pdfsam:pdfsam-split-by-size | org.pdfsam:pdfsam-model | pdfsam-tools/pdfsam-split-by-size/pom.xml:49 |
| compile | org.pdfsam:pdfsam-split-by-size | org.pdfsam:pdfsam-core | pdfsam-tools/pdfsam-split-by-size/pom.xml:54 |
| test | org.pdfsam:pdfsam-split-by-size | org.pdfsam:pdfsam-test | pdfsam-tools/pdfsam-split-by-size/pom.xml:90 |
| parent | org.pdfsam:pdfsam-split-by-bookmarks | org.pdfsam:pdfsam-parent | pdfsam-tools/pdfsam-split-by-bookmarks/pom.xml:8 |
| compile | org.pdfsam:pdfsam-split-by-bookmarks | org.pdfsam:pdfsam-ui-components | pdfsam-tools/pdfsam-split-by-bookmarks/pom.xml:44 |
| compile | org.pdfsam:pdfsam-split-by-bookmarks | org.pdfsam:pdfsam-model | pdfsam-tools/pdfsam-split-by-bookmarks/pom.xml:49 |
| compile | org.pdfsam:pdfsam-split-by-bookmarks | org.pdfsam:pdfsam-core | pdfsam-tools/pdfsam-split-by-bookmarks/pom.xml:54 |
| test | org.pdfsam:pdfsam-split-by-bookmarks | org.pdfsam:pdfsam-test | pdfsam-tools/pdfsam-split-by-bookmarks/pom.xml:90 |
| parent | org.pdfsam:pdfsam-alternate-mix | org.pdfsam:pdfsam-parent | pdfsam-tools/pdfsam-alternate-mix/pom.xml:7 |
| compile | org.pdfsam:pdfsam-alternate-mix | org.pdfsam:pdfsam-ui-components | pdfsam-tools/pdfsam-alternate-mix/pom.xml:43 |
| compile | org.pdfsam:pdfsam-alternate-mix | org.pdfsam:pdfsam-model | pdfsam-tools/pdfsam-alternate-mix/pom.xml:48 |
| compile | org.pdfsam:pdfsam-alternate-mix | org.pdfsam:pdfsam-core | pdfsam-tools/pdfsam-alternate-mix/pom.xml:53 |
| test | org.pdfsam:pdfsam-alternate-mix | org.pdfsam:pdfsam-test | pdfsam-tools/pdfsam-alternate-mix/pom.xml:79 |
| parent | org.pdfsam:pdfsam-rotate | org.pdfsam:pdfsam-parent | pdfsam-tools/pdfsam-rotate/pom.xml:8 |
| compile | org.pdfsam:pdfsam-rotate | org.pdfsam:pdfsam-ui-components | pdfsam-tools/pdfsam-rotate/pom.xml:44 |
| compile | org.pdfsam:pdfsam-rotate | org.pdfsam:pdfsam-model | pdfsam-tools/pdfsam-rotate/pom.xml:49 |
| compile | org.pdfsam:pdfsam-rotate | org.pdfsam:pdfsam-core | pdfsam-tools/pdfsam-rotate/pom.xml:54 |
| test | org.pdfsam:pdfsam-rotate | org.pdfsam:pdfsam-test | pdfsam-tools/pdfsam-rotate/pom.xml:90 |
| parent | org.pdfsam:pdfsam-extract | org.pdfsam:pdfsam-parent | pdfsam-tools/pdfsam-extract/pom.xml:8 |
| compile | org.pdfsam:pdfsam-extract | org.pdfsam:pdfsam-ui-components | pdfsam-tools/pdfsam-extract/pom.xml:44 |
| compile | org.pdfsam:pdfsam-extract | org.pdfsam:pdfsam-model | pdfsam-tools/pdfsam-extract/pom.xml:49 |
| compile | org.pdfsam:pdfsam-extract | org.pdfsam:pdfsam-core | pdfsam-tools/pdfsam-extract/pom.xml:54 |
| test | org.pdfsam:pdfsam-extract | org.pdfsam:pdfsam-test | pdfsam-tools/pdfsam-extract/pom.xml:90 |
| parent | org.pdfsam:pdfsam-backpages | org.pdfsam:pdfsam-parent | pdfsam-tools/pdfsam-backpages/pom.xml:8 |
| compile | org.pdfsam:pdfsam-backpages | org.pdfsam:pdfsam-ui-components | pdfsam-tools/pdfsam-backpages/pom.xml:44 |
| compile | org.pdfsam:pdfsam-backpages | org.pdfsam:pdfsam-model | pdfsam-tools/pdfsam-backpages/pom.xml:49 |
| compile | org.pdfsam:pdfsam-backpages | org.pdfsam:pdfsam-core | pdfsam-tools/pdfsam-backpages/pom.xml:54 |
| test | org.pdfsam:pdfsam-backpages | org.pdfsam:pdfsam-test | pdfsam-tools/pdfsam-backpages/pom.xml:90 |
| spi | org.pdfsam:pdfsam-core | org.pdfsam:pdfsam-merge | pdfsam-core/src/main/java/org/pdfsam/core/context/ApplicationRuntimeState.java:66 |
| spi | org.pdfsam:pdfsam-core | org.pdfsam:pdfsam-simple-split | pdfsam-core/src/main/java/org/pdfsam/core/context/ApplicationRuntimeState.java:66 |
| spi | org.pdfsam:pdfsam-core | org.pdfsam:pdfsam-split-by-size | pdfsam-core/src/main/java/org/pdfsam/core/context/ApplicationRuntimeState.java:66 |
| spi | org.pdfsam:pdfsam-core | org.pdfsam:pdfsam-split-by-bookmarks | pdfsam-core/src/main/java/org/pdfsam/core/context/ApplicationRuntimeState.java:66 |
| spi | org.pdfsam:pdfsam-core | org.pdfsam:pdfsam-alternate-mix | pdfsam-core/src/main/java/org/pdfsam/core/context/ApplicationRuntimeState.java:66 |
| spi | org.pdfsam:pdfsam-core | org.pdfsam:pdfsam-rotate | pdfsam-core/src/main/java/org/pdfsam/core/context/ApplicationRuntimeState.java:66 |
| spi | org.pdfsam:pdfsam-core | org.pdfsam:pdfsam-extract | pdfsam-core/src/main/java/org/pdfsam/core/context/ApplicationRuntimeState.java:66 |
| spi | org.pdfsam:pdfsam-core | org.pdfsam:pdfsam-backpages | pdfsam-core/src/main/java/org/pdfsam/core/context/ApplicationRuntimeState.java:66 |
| spi | org.pdfsam:pdfsam-gui | org.pdfsam:pdfsam-themes | pdfsam-gui/src/main/java/org/pdfsam/gui/theme/Themes.java:41 |
| spi | org.pdfsam:pdfsam-service | org.pdfsam:pdfsam-fonts | pdfsam-fonts/src/main/java/module-info.java:27 |
| spi | org.pdfsam:pdfsam-basic | org.pdfsam:pdfsam-gui | pdfsam-gui/src/main/java/module-info.java:82 |

## 8. External services and projects

| name | type | declared_in | url | used_by | registry |
| --- | --- | --- | --- | --- | --- |
| PDFsam website | servizio o API | pdfsam-basic/src/main/resources/pdfsam.properties:6, pdfsam-basic/src/main/resources/pdfsam.properties:22, pdfsam-basic/src/main/resources/pdfsam.properties:25, pdfsam-basic/src/main/resources/pdfsam.properties:26 | https://pdfsam.org | pdfsam-service/src/main/java/org/pdfsam/service/update/DefaultUpdateService.java::getLatestVersion, pdfsam-service/src/main/java/org/pdfsam/service/news/DefaultNewsService.java::getLatestNews, pdfsam-service/src/main/java/org/pdfsam/service/premium/DefaultPremiumToolsService.java::getPremiumTools, pdfsam-gui/src/main/java/org/pdfsam/gui/io/NativeOpenUrlController.java::openUrl |  |
|  | servizio o API | pdfsam-basic/src/main/resources/pdfsam.properties:23 | https://bsky.app | pdfsam-gui/src/main/java/org/pdfsam/gui/components/notification/NotificationsController.java::addShareNotification, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutPane.java:119 | bluesky |
|  | servizio o API | pdfsam-basic/src/main/resources/pdfsam.properties:24 | https://www.facebook.com | pdfsam-gui/src/main/java/org/pdfsam/gui/components/notification/NotificationsController.java::addShareNotification, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutPane.java:120 | facebook |
|  | servizio o API | .github/workflows/build.yml:1, .github/workflows/release.yml:1 |  | .github/workflows/build.yml, .github/workflows/release.yml | github.actions |
|  | servizio o API | .github/workflows/release.yml:95, pdfsam-basic/pom.xml:19 |  | .github/workflows/release.yml:95 | github |
|  | servizio o API | .github/dependabot.yml:1 |  | .github/dependabot.yml | dependabot |
|  | servizio o API | pom.xml:152 |  | pom.xml:152 | sonatype |
|  | servizio o API | .github/workflows/release.yml:67, pdfsam-basic/src/msi/SignExe.cmd:15, pdfsam-basic/src/msi/Build.cmd:38, pdfsam-basic/src/msi/SignDll.cmd:5 | http://timestamp.acs.microsoft.com | pdfsam-basic/src/msi/SignExe.cmd:15, pdfsam-basic/src/msi/Build.cmd:38, pdfsam-basic/src/msi/SignDll.cmd:5 | azure |
|  | servizio o API | pdfsam-basic/src/dmg/notarize_dmg.sh:26, .github/workflows/release.yml:86 |  | pdfsam-basic/src/dmg/notarize_dmg.sh:26 | apple |
|  | servizio o API | .github/workflows/release.yml:72 |  | .github/workflows/release.yml:72 | nuget |

## 9. Entry points

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| org.pdfsam:pdfsam-basic | Desktop CLI/GUI entry point parsing --verbose and launching JavaFX PdfsamApp | pdfsam-basic/src/main/java/org/pdfsam/basic/App.java::main | pdfsam-basic/src/main/java/org/pdfsam/basic/App.java:43 |
| org.pdfsam:pdfsam-gui | JavaFX Application lifecycle (init, start, stop) creating primary window and services | pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java::start | pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:111 |
| org.pdfsam:pdfsam-basic | Unix portable shell launcher invoking org.pdfsam.basic/org.pdfsam.basic.App |  | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:105 |
| org.pdfsam:pdfsam-basic | Windows portable batch launcher invoking org.pdfsam.basic/org.pdfsam.basic.App |  | pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:82 |
| AddLine | Windows MSI deferred custom action writing default JVM options to app/pdfsam.cfg | pdfsam-basic/src/msi/CA/AddLine/AddLine/CustomAction.cs::AddLine | pdfsam-basic/src/msi/CA/AddLine/AddLine/CustomAction.cs:10 |

### screen

| module | title | symbol | at | id |
| --- | --- | --- | --- | --- |
| org.pdfsam:pdfsam-gui | PDFsam Basic main window | pdfsam-gui/src/main/java/org/pdfsam/gui/AppContainer.java::AppContainer | pdfsam-gui/src/main/java/org/pdfsam/gui/AppContainer.java:32 |  |
| org.pdfsam:pdfsam-gui | Home | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/home/HomePane.java::HomePane | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/home/HomePane.java:45 | TOOLS |
| org.pdfsam:pdfsam-merge | Merge | pdfsam-tools/pdfsam-merge/src/main/java/org/pdfsam/tools/merge/MergeToolPanel.java::MergeToolPanel | pdfsam-tools/pdfsam-merge/src/main/java/org/pdfsam/tools/merge/MergeToolPanel.java:44 | merge |
| org.pdfsam:pdfsam-simple-split | Split | pdfsam-tools/pdfsam-simple-split/src/main/java/org/pdfsam/tools/split/SplitToolPanel.java::SplitToolPanel | pdfsam-tools/pdfsam-simple-split/src/main/java/org/pdfsam/tools/split/SplitToolPanel.java:51 | split.simple |
| org.pdfsam:pdfsam-split-by-size | Split by size | pdfsam-tools/pdfsam-split-by-size/src/main/java/org/pdfsam/tools/splitbysize/SplitBySizeToolPanel.java::SplitBySizeToolPanel | pdfsam-tools/pdfsam-split-by-size/src/main/java/org/pdfsam/tools/splitbysize/SplitBySizeToolPanel.java:49 | split.bysize |
| org.pdfsam:pdfsam-split-by-bookmarks | Split by bookmarks | pdfsam-tools/pdfsam-split-by-bookmarks/src/main/java/org/pdfsam/tools/splitbybookmarks/SplitByBookmarksToolPanel.java::SplitByBookmarksToolPanel | pdfsam-tools/pdfsam-split-by-bookmarks/src/main/java/org/pdfsam/tools/splitbybookmarks/SplitByBookmarksToolPanel.java:49 | split.bybookmarks |
| org.pdfsam:pdfsam-alternate-mix | Alternate Mix | pdfsam-tools/pdfsam-alternate-mix/src/main/java/org/pdfsam/tools/alternatemix/AlternateMixToolPanel.java::AlternateMixToolPanel | pdfsam-tools/pdfsam-alternate-mix/src/main/java/org/pdfsam/tools/alternatemix/AlternateMixToolPanel.java:44 | alternatemix |
| org.pdfsam:pdfsam-rotate | Rotate | pdfsam-tools/pdfsam-rotate/src/main/java/org/pdfsam/tools/rotate/RotateToolPanel.java::RotateToolPanel | pdfsam-tools/pdfsam-rotate/src/main/java/org/pdfsam/tools/rotate/RotateToolPanel.java:47 | rotate |
| org.pdfsam:pdfsam-extract | Extract | pdfsam-tools/pdfsam-extract/src/main/java/org/pdfsam/tools/extract/ExtractToolPanel.java::ExtractToolPanel | pdfsam-tools/pdfsam-extract/src/main/java/org/pdfsam/tools/extract/ExtractToolPanel.java:48 | extract |
| org.pdfsam:pdfsam-backpages | Insert pages multiple times | pdfsam-tools/pdfsam-backpages/src/main/java/org/pdfsam/tools/backpages/AddBackpagesToolPanel.java::AddBackpagesToolPanel | pdfsam-tools/pdfsam-backpages/src/main/java/org/pdfsam/tools/backpages/AddBackpagesToolPanel.java:47 | addbackpages |
| org.pdfsam:pdfsam-gui | Settings | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/PreferencePane.java::PreferencePane | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/PreferencePane.java:37 | SETTINGS |
| org.pdfsam:pdfsam-gui | Logs | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/LogPane.java::LogPane | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/LogPane.java:50 | LOGS |
| org.pdfsam:pdfsam-gui | What's new | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/news/NewsPanel.java::NewsPanel | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/news/NewsPanel.java:45 |  |
| org.pdfsam:pdfsam-gui | About | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutPane.java::AboutPane | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutPane.java:66 | ABOUT |
| org.pdfsam:pdfsam-gui | Document details | pdfsam-gui/src/main/java/org/pdfsam/gui/components/info/InfoStage.java::InfoStage | pdfsam-gui/src/main/java/org/pdfsam/gui/components/info/InfoStage.java:43 |  |

### spi

| module | service | symbol | at |
| --- | --- | --- | --- |
| org.pdfsam:pdfsam-merge | org.pdfsam.model.tool.Tool | pdfsam-tools/pdfsam-merge/src/main/java/org/pdfsam/tools/merge/MergeTool.java::MergeTool | pdfsam-tools/pdfsam-merge/src/main/java/module-info.java:38 |
| org.pdfsam:pdfsam-simple-split | org.pdfsam.model.tool.Tool | pdfsam-tools/pdfsam-simple-split/src/main/java/org/pdfsam/tools/split/SplitTool.java::SplitTool | pdfsam-tools/pdfsam-simple-split/src/main/java/module-info.java:37 |
| org.pdfsam:pdfsam-split-by-size | org.pdfsam.model.tool.Tool | pdfsam-tools/pdfsam-split-by-size/src/main/java/org/pdfsam/tools/splitbysize/SplitBySizeTool.java::SplitBySizeTool | pdfsam-tools/pdfsam-split-by-size/src/main/java/module-info.java:35 |
| org.pdfsam:pdfsam-split-by-bookmarks | org.pdfsam.model.tool.Tool | pdfsam-tools/pdfsam-split-by-bookmarks/src/main/java/org/pdfsam/tools/splitbybookmarks/SplitByBookmarksTool.java::SplitByBookmarksTool | pdfsam-tools/pdfsam-split-by-bookmarks/src/main/java/module-info.java:36 |
| org.pdfsam:pdfsam-alternate-mix | org.pdfsam.model.tool.Tool | pdfsam-tools/pdfsam-alternate-mix/src/main/java/org/pdfsam/tools/alternatemix/AlternateMixTool.java::AlternateMixTool | pdfsam-tools/pdfsam-alternate-mix/src/main/java/module-info.java:37 |
| org.pdfsam:pdfsam-rotate | org.pdfsam.model.tool.Tool | pdfsam-tools/pdfsam-rotate/src/main/java/org/pdfsam/tools/rotate/RotateTool.java::RotateTool | pdfsam-tools/pdfsam-rotate/src/main/java/module-info.java:38 |
| org.pdfsam:pdfsam-extract | org.pdfsam.model.tool.Tool | pdfsam-tools/pdfsam-extract/src/main/java/org/pdfsam/tools/extract/ExtractTool.java::ExtractTool | pdfsam-tools/pdfsam-extract/src/main/java/module-info.java:38 |
| org.pdfsam:pdfsam-backpages | org.pdfsam.model.tool.Tool | pdfsam-tools/pdfsam-backpages/src/main/java/org/pdfsam/tools/backpages/AddBackpagesTool.java::AddBackpagesTool | pdfsam-tools/pdfsam-backpages/src/main/java/module-info.java:38 |
| org.pdfsam:pdfsam-themes | org.pdfsam.theme.Theme | pdfsam-themes/src/main/java/org/pdfsam/theme/Theme.java::Theme | pdfsam-themes/src/main/java/module-info.java:23 |
| org.pdfsam:pdfsam-fonts | org.sejda.model.pdf.font.Type0FontsProvider | pdfsam-fonts/src/main/java/org/pdfsam/fonts/UnicodeType0FontsProvider.java::UnicodeType0FontsProvider | pdfsam-fonts/src/main/java/module-info.java:27 |
| org.pdfsam:pdfsam-gui | org.tinylog.writers.Writer | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/BroadcastingWriter.java::BroadcastingWriter | pdfsam-gui/src/main/java/module-info.java:82 |

### action

| module | label | in | at | does |
| --- | --- | --- | --- | --- |
| org.pdfsam:pdfsam-gui | Sidebar navigation item | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/SelectableSidebarButton.java | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/SelectableSidebarButton.java:104 | broadcasts SetActiveContentItemRequest |
| org.pdfsam:pdfsam-gui | Home tool tile | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/home/ToolsHomeTile.java | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/home/ToolsHomeTile.java:54 | activates tool screen (or activates and drops PDFs on drag-drop at line 85) |
| org.pdfsam:pdfsam-gui | Premium tool tile | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/home/PremiumToolTile.java | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/home/PremiumToolTile.java:35 | broadcasts NativeOpenUrlRequest to open pdfsam.org product page |
| org.pdfsam:pdfsam-gui | Workspace Save / Load / Recents | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/workspace/WorkspaceMenu.java | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/workspace/WorkspaceMenu.java:61 | broadcasts SaveWorkspaceRequest or LoadWorkspaceRequest |
| org.pdfsam:pdfsam-gui | Logs sidebar button | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/LogButton.java | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/LogButton.java:40 | broadcasts ShowLogMessagesRequest |
| org.pdfsam:pdfsam-gui | News sidebar button | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/NewsButton.java | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/NewsButton.java:47 | broadcasts ToggleNewsPanelRequest |
| org.pdfsam:pdfsam-gui | Exit sidebar button / Quit shortcut | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/ExitButton.java | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/ExitButton.java:39 | calls Platform.exit() triggering PdfsamApp.stop |
| org.pdfsam:pdfsam-gui | Check for updates | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/CheckForUpdatesButton.java | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/CheckForUpdatesButton.java:41 | broadcasts UpdateCheckRequest(true) |
| org.pdfsam:pdfsam-gui | Save log / Clear log | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/LogPaneToolbar.java | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/LogPaneToolbar.java:69 | broadcasts SaveLogRequest or ClearLogRequest |
| org.pdfsam:pdfsam-gui | Copy environment details | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutPane.java | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutPane.java:97 | copies Java/JavaFX/PDFsam runtime info to system clipboard |
| org.pdfsam:pdfsam-ui-components | Add PDF / Add from list | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/selection/multiple/SelectionTableToolbar.java | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/selection/multiple/SelectionTableToolbar.java:89 | broadcasts PdfLoadRequest or PdfFilesListLoadRequest |
| org.pdfsam:pdfsam-ui-components | Unlock encrypted PDF popup | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/selection/PasswordFieldPopup.java | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/selection/PasswordFieldPopup.java:101 | sets PDF password on descriptor and broadcasts PdfLoadRequest |
| org.pdfsam:pdfsam-ui-components | Document details context menu | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/selection/single/SingleSelectionPane.java | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/selection/single/SingleSelectionPane.java:290 | broadcasts ShowStageRequest (InfoStage) and ShowPdfDescriptorRequest |
| org.pdfsam:pdfsam-ui-components | Run task button / accelerator | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/BaseToolPanel.java | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/BaseToolPanel.java:65 | validates parameters and broadcasts TaskExecutionRequest |
| org.pdfsam:pdfsam-ui-components | Open output / Open with tool | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/OpenButton.java | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/tool/OpenButton.java:82 | broadcasts NativeOpenFileRequest or chains output PDF into another tool |
| org.pdfsam:pdfsam-ui-components | UrlButton external hyperlink | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/commons/UrlButton.java | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/commons/UrlButton.java:70 | broadcasts NativeOpenUrlRequest |

### event

| module | event | handler | at |
| --- | --- | --- | --- |
| org.pdfsam:pdfsam-service | TaskExecutionRequest | pdfsam-service/src/main/java/org/pdfsam/service/task/TaskExecutionController.java::request | pdfsam-service/src/main/java/org/pdfsam/service/task/TaskExecutionController.java:84 |
| org.pdfsam:pdfsam-service | PdfLoadRequest | pdfsam-service/src/main/java/org/pdfsam/service/pdf/PdfLoadController.java::request | pdfsam-service/src/main/java/org/pdfsam/service/pdf/PdfLoadController.java:76 |
| org.pdfsam:pdfsam-service | PdfFilesListLoadRequest | pdfsam-service/src/main/java/org/pdfsam/service/pdf/PdfLoadController.java::request | pdfsam-service/src/main/java/org/pdfsam/service/pdf/PdfLoadController.java:88 |
| org.pdfsam:pdfsam-gui | FilesDroppedEvent | pdfsam-gui/src/main/java/org/pdfsam/gui/components/dnd/FilesDropController.java::request | pdfsam-gui/src/main/java/org/pdfsam/gui/components/dnd/FilesDropController.java:67 |
| org.pdfsam:pdfsam-service | SaveWorkspaceRequest | pdfsam-service/src/main/java/org/pdfsam/service/ui/WorkspaceController.java::saveWorkspace | pdfsam-service/src/main/java/org/pdfsam/service/ui/WorkspaceController.java:70 |
| org.pdfsam:pdfsam-service | LoadWorkspaceRequest | pdfsam-service/src/main/java/org/pdfsam/service/ui/WorkspaceController.java::loadWorkspace | pdfsam-service/src/main/java/org/pdfsam/service/ui/WorkspaceController.java:89 |
| org.pdfsam:pdfsam-service | WorkspaceCloseEvent | pdfsam-service/src/main/java/org/pdfsam/service/ui/WorkspaceController.java::onClose | pdfsam-service/src/main/java/org/pdfsam/service/ui/WorkspaceController.java:113 |
| org.pdfsam:pdfsam-service | UpdateCheckRequest | pdfsam-service/src/main/java/org/pdfsam/service/update/UpdatesController.java::checkForUpdates | pdfsam-service/src/main/java/org/pdfsam/service/update/UpdatesController.java:57 |
| org.pdfsam:pdfsam-service | FetchLatestNewsRequest | pdfsam-service/src/main/java/org/pdfsam/service/news/NewsController.java::fetchLatestNews | pdfsam-service/src/main/java/org/pdfsam/service/news/NewsController.java:57 |
| org.pdfsam:pdfsam-service | FetchPremiumModulesRequest | pdfsam-service/src/main/java/org/pdfsam/service/premium/PremiumToolsController.java::fetchPremium | pdfsam-service/src/main/java/org/pdfsam/service/premium/PremiumToolsController.java:50 |
| org.pdfsam:pdfsam-service | SetLatestStageStatusRequest | pdfsam-service/src/main/java/org/pdfsam/service/ui/StageServiceController.java::requestStageStatus | pdfsam-service/src/main/java/org/pdfsam/service/ui/StageServiceController.java:49 |
| org.pdfsam:pdfsam-gui | NativeOpenFileRequest | pdfsam-gui/src/main/java/org/pdfsam/gui/io/NativeOpenFileController.java::openPath | pdfsam-gui/src/main/java/org/pdfsam/gui/io/NativeOpenFileController.java:47 |
| org.pdfsam:pdfsam-gui | NativeOpenUrlRequest | pdfsam-gui/src/main/java/org/pdfsam/gui/io/NativeOpenUrlController.java::openUrl | pdfsam-gui/src/main/java/org/pdfsam/gui/io/NativeOpenUrlController.java:50 |
| org.pdfsam:pdfsam-gui | TaskExecutionCompletedEvent | pdfsam-gui/src/main/java/org/pdfsam/gui/sound/PlaySoundController.java::playCompleted | pdfsam-gui/src/main/java/org/pdfsam/gui/sound/PlaySoundController.java:59 |
| org.pdfsam:pdfsam-gui | InputPdfArgumentsLoadRequest | pdfsam-gui/src/main/java/org/pdfsam/gui/components/dialog/OpenWithDialogController.java::on | pdfsam-gui/src/main/java/org/pdfsam/gui/components/dialog/OpenWithDialogController.java:46 |
| org.pdfsam:pdfsam-gui | NonExistingOutputDirectoryEvent | pdfsam-gui/src/main/java/org/pdfsam/gui/components/dialog/CreateOutputDirectoryDialogController.java::request | pdfsam-gui/src/main/java/org/pdfsam/gui/components/dialog/CreateOutputDirectoryDialogController.java:54 |
| org.pdfsam:pdfsam-gui | TaskExecutionRequest (overwrite check) | pdfsam-gui/src/main/java/org/pdfsam/gui/components/dialog/OverwriteDialogController.java::request | pdfsam-gui/src/main/java/org/pdfsam/gui/components/dialog/OverwriteDialogController.java:61 |
| org.pdfsam:pdfsam-gui | TaskExecutionFailedEvent (lenient retry) | pdfsam-gui/src/main/java/org/pdfsam/gui/components/dialog/LenientTaskExecutionDialogController.java::failed | pdfsam-gui/src/main/java/org/pdfsam/gui/components/dialog/LenientTaskExecutionDialogController.java:59 |
| org.pdfsam:pdfsam-gui | SetActiveContentItemRequest | pdfsam-gui/src/main/java/org/pdfsam/gui/AppContentController.java::onSetActiveContentItem | pdfsam-gui/src/main/java/org/pdfsam/gui/AppContentController.java:85 |
| org.pdfsam:pdfsam-gui | ShowStageRequest (InfoStage) | pdfsam-gui/src/main/java/org/pdfsam/gui/components/info/InfoStageController.java::requestShow | pdfsam-gui/src/main/java/org/pdfsam/gui/components/info/InfoStageController.java:52 |
| org.pdfsam:pdfsam-i18n | SetLocaleRequest | pdfsam-i18n/src/main/java/org/pdfsam/i18n/I18nContext.java::I18nContext | pdfsam-i18n/src/main/java/org/pdfsam/i18n/I18nContext.java:43 |

### workflow

| module | what | trigger | at |
| --- | --- | --- | --- |
| org.pdfsam:pdfsam-parent | Multi-OS Maven build and JUnit/ArchUnit/TestFX verification | push | .github/workflows/build.yml:3 |
| org.pdfsam:pdfsam-parent | Multi-OS signed/notarized installer release and draft GitHub Release upload | push tag * | .github/workflows/release.yml:5 |
| org.pdfsam:pdfsam-parent | Automated Maven and GitHub Actions dependency updates | weekly schedule | .github/dependabot.yml:6 |

### test

| module | at | runner | count |
| --- | --- | --- | --- |
| org.pdfsam:pdfsam-basic | pdfsam-basic/src/test/java/org/pdfsam/basic/PdfsamBasicTest.java | junit5 | 1 |
| org.pdfsam:pdfsam-core | pdfsam-core/src/test/java/org/pdfsam/core/context/ApplicationContextTest.java | junit5+archunit | 23 |
| org.pdfsam:pdfsam-fonts | pdfsam-fonts/src/test/java/org/pdfsam/fonts/UnicodeType0FontTest.java | junit5 | 1 |
| org.pdfsam:pdfsam-gui | pdfsam-gui/src/test/java/org/pdfsam/gui/components/content/about/AboutPaneTest.java | junit5+testfx+archunit | 56 |
| org.pdfsam:pdfsam-i18n | pdfsam-i18n/src/test/java/org/pdfsam/i18n/I18NContextTest.java | junit5+archunit | 3 |
| org.pdfsam:pdfsam-model | pdfsam-model/src/test/java/org/pdfsam/model/io/NativeOpenFileRequestTest.java | junit5+archunit | 33 |
| org.pdfsam:pdfsam-persistence | pdfsam-persistence/src/test/java/org/pdfsam/persistence/PreferencesRepositoryTest.java | junit5+archunit | 3 |
| org.pdfsam:pdfsam-service | pdfsam-service/src/test/java/org/pdfsam/service/news/DefaultNewsServiceTest.java | junit5+archunit | 21 |
| org.pdfsam:pdfsam-ui-components | pdfsam-ui-components/src/test/java/org/pdfsam/ui/components/tool/RunButtonTest.java | junit5+testfx+archunit | 56 |
| org.pdfsam:pdfsam-merge | pdfsam-tools/pdfsam-merge/src/test/java/org/pdfsam/tools/merge/MergeOptionsPaneTest.java | junit5+testfx+archunit | 4 |
| org.pdfsam:pdfsam-simple-split | pdfsam-tools/pdfsam-simple-split/src/test/java/org/pdfsam/tools/split/SplitAfterRadioButtonTest.java | junit5+testfx+archunit | 4 |
| org.pdfsam:pdfsam-split-by-size | pdfsam-tools/pdfsam-split-by-size/src/test/java/org/pdfsam/tools/splitbysize/SplitOptionsPaneTest.java | junit5+testfx+archunit | 5 |
| org.pdfsam:pdfsam-split-by-bookmarks | pdfsam-tools/pdfsam-split-by-bookmarks/src/test/java/org/pdfsam/tools/splitbybookmarks/SplitOptionsPaneTest.java | junit5+testfx+archunit | 4 |
| org.pdfsam:pdfsam-alternate-mix | pdfsam-tools/pdfsam-alternate-mix/src/test/java/org/pdfsam/tools/alternatemix/AlternateMixParametersBuilderTest.java | junit5+archunit | 3 |
| org.pdfsam:pdfsam-rotate | pdfsam-tools/pdfsam-rotate/src/test/java/org/pdfsam/tools/rotate/RotateOptionsPaneTest.java | junit5+testfx+archunit | 4 |
| org.pdfsam:pdfsam-extract | pdfsam-tools/pdfsam-extract/src/test/java/org/pdfsam/tools/extract/ExtractOptionsPaneTest.java | junit5+testfx+archunit | 4 |
| org.pdfsam:pdfsam-backpages | pdfsam-tools/pdfsam-backpages/src/test/java/org/pdfsam/tools/backpages/AddBackpagesPaneTest.java | junit5+testfx+archunit | 3 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller | used_by |
| --- | --- | --- | --- |
| PDFsam website | HTTP GET http://www.pdfsam.org/current-version?c=<version> deserializing latest version JSON | pdfsam-service/src/main/java/org/pdfsam/service/update/DefaultUpdateService.java:58 | pdfsam-service/src/main/java/org/pdfsam/service/update/UpdatesController.java::checkForUpdates |
| PDFsam website | HTTP GET http://www.pdfsam.org/whats-new deserializing NewsData[] JSON array | pdfsam-service/src/main/java/org/pdfsam/service/news/DefaultNewsService.java:67 | pdfsam-service/src/main/java/org/pdfsam/service/news/NewsController.java::fetchLatestNews |
| PDFsam website | HTTP GET http://www.pdfsam.org/premium-modules deserializing PremiumTool[] JSON array | pdfsam-service/src/main/java/org/pdfsam/service/premium/DefaultPremiumToolsService.java:57 | pdfsam-service/src/main/java/org/pdfsam/service/premium/PremiumToolsController.java::fetchPremium |
| PDFsam website | opens pdfsam.org documentation, support, download, donate, news, and premium module URLs in the system browser (fallback at line 64) | pdfsam-gui/src/main/java/org/pdfsam/gui/io/NativeOpenUrlController.java:53 | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/commons/UrlButton.java:70, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/home/PremiumToolTile.java:35, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/news/News.java:62 |
| bluesky | opens Bluesky compose share URL or follow URL in the user's browser | pdfsam-gui/src/main/java/org/pdfsam/gui/io/NativeOpenUrlController.java:53 | pdfsam-gui/src/main/java/org/pdfsam/gui/components/notification/NotificationsController.java:144, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutPane.java:119 |
| facebook | opens Facebook sharer URL or follow URL in the user's browser | pdfsam-gui/src/main/java/org/pdfsam/gui/io/NativeOpenUrlController.java:53 | pdfsam-gui/src/main/java/org/pdfsam/gui/components/notification/NotificationsController.java:154, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutPane.java:120 |
| azure | signs Windows EXE and DLL binaries in jpackage image via signtool and Azure.CodeSigning.Dlib.dll | pdfsam-basic/src/msi/SignExe.cmd:15 | pdfsam-basic/pom.xml:325 |
| azure | signs generated Windows MSI installer via signtool and Azure Trusted Signing | pdfsam-basic/src/msi/Build.cmd:38 | pdfsam-basic/pom.xml:337 |
| azure | signs pre-compiled AddLine.CA.dll via signtool and Azure Trusted Signing | pdfsam-basic/src/msi/SignDll.cmd:5 | pdfsam-basic/src/msi/SignDll.cmd:5 |
| apple | submits signed macOS DMG image to Apple notarization service via xcrun notarytool submit | pdfsam-basic/src/dmg/notarize_dmg.sh:26 | pdfsam-basic/pom.xml:621 |
| nuget | downloads Microsoft.Trusted.Signing.Client 1.0.60 NuGet package on Windows runner | .github/workflows/release.yml:72 | .github/workflows/release.yml:72 |
| github | uploads multi-OS installers and .asc signatures to a draft GitHub Release | .github/workflows/release.yml:95 | .github/workflows/release.yml:95 |
| sonatype | auto-publishes signed Maven artifacts to Maven Central via central-publishing-maven-plugin in basic-release profile when Maven deploy is run | pom.xml:152 | pom.xml:152 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| preferences//org/pdfsam/user/conf | java.util.prefs.Preferences node (application settings) | pdfsam-core/src/main/java/org/pdfsam/core/context/ApplicationContext.java:56 | entità | pdfsam-core/src/main/java/org/pdfsam/core/context/ApplicationPersistentSettings.java::set, pdfsam-core/src/main/java/org/pdfsam/core/context/ApplicationPersistentSettings.java::clean, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/PreferenceCheckBox.java:48, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/PreferenceComboBox.java:47, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/PreferencePrefixField.java:47 | pdfsam-core/src/main/java/org/pdfsam/core/context/ApplicationPersistentSettings.java::get, pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:106, pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:183, pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:188, pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:194, pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:216, pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:223, pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:233, pdfsam-gui/src/main/java/org/pdfsam/gui/PdfsamApp.java:250, pdfsam-gui/src/main/java/org/pdfsam/gui/sound/PlaySoundController.java:64, pdfsam-gui/src/main/java/org/pdfsam/gui/components/notification/NotificationsController.java:121 |
| preferences//org/pdfsam/user/conf/<toolId> | java.util.prefs.Preferences per-tool output prefix node (split.simple, split.bysize, split.bybookmarks, rotate, extract) | pdfsam-tools/pdfsam-simple-split/src/main/java/org/pdfsam/tools/split/SplitTool.java:116, pdfsam-tools/pdfsam-split-by-size/src/main/java/org/pdfsam/tools/splitbysize/SplitBySizeTool.java:118, pdfsam-tools/pdfsam-split-by-bookmarks/src/main/java/org/pdfsam/tools/splitbybookmarks/SplitByBookmarksTool.java:122, pdfsam-tools/pdfsam-rotate/src/main/java/org/pdfsam/tools/rotate/RotateTool.java:113, pdfsam-tools/pdfsam-extract/src/main/java/org/pdfsam/tools/extract/ExtractTool.java:114 | entità | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/prefix/PrefixPane.java:86 | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/prefix/PrefixPane.java:105 |
| preferences//org/pdfsam/stage | java.util.prefs.Preferences JSON entity store (key stage.status) | pdfsam-gui/src/main/java/org/pdfsam/gui/configuration/PersistenceConfig.java:55, pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultStageService.java:37 | entità | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultStageService.java::save, pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultStageService.java::clear | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultStageService.java::getLatestStatus, pdfsam-gui/src/main/java/org/pdfsam/gui/WindowStatusController.java:58 |
| preferences//org/pdfsam/user/workspaces | java.util.prefs.Preferences LRU recent workspaces store (max 20 entries) | pdfsam-gui/src/main/java/org/pdfsam/gui/configuration/PersistenceConfig.java:61 | entità | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultRecentWorkspacesService.java::onShutdown, pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultRecentWorkspacesService.java::clear | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultRecentWorkspacesService.java::populateCache, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/workspace/WorkspaceMenu.java:65 |
| preferences//org/pdfsam/user/news | java.util.prefs.Preferences node (latest.news.id, latest.important.news.id) | pdfsam-gui/src/main/java/org/pdfsam/gui/configuration/PersistenceConfig.java:67, pdfsam-service/src/main/java/org/pdfsam/service/news/DefaultNewsService.java:49 | entità | pdfsam-service/src/main/java/org/pdfsam/service/news/DefaultNewsService.java::setLatestNewsSeen, pdfsam-service/src/main/java/org/pdfsam/service/news/DefaultNewsService.java::setLatestImportantNewsSeen, pdfsam-service/src/main/java/org/pdfsam/service/news/DefaultNewsService.java::clear | pdfsam-service/src/main/java/org/pdfsam/service/news/DefaultNewsService.java::getLatestNewsSeen, pdfsam-service/src/main/java/org/pdfsam/service/news/DefaultNewsService.java::getLatestImportantNewsSeen |
| preferences//org/pdfsam/modules/usage | java.util.prefs.Preferences JSON entity + counter store (module.usage, tasks.executed) | pdfsam-gui/src/main/java/org/pdfsam/gui/configuration/PersistenceConfig.java:73, pdfsam-service/src/main/java/org/pdfsam/service/tool/DefaultUsageService.java:34 | entità | pdfsam-service/src/main/java/org/pdfsam/service/tool/DefaultUsageService.java::incrementUsageFor, pdfsam-service/src/main/java/org/pdfsam/service/tool/DefaultUsageService.java::clear | pdfsam-service/src/main/java/org/pdfsam/service/tool/DefaultUsageService.java::getTotalUsages, pdfsam-gui/src/main/java/org/pdfsam/gui/components/notification/NotificationsController.java:120 |
| preferences//org/pdfsam/tools/order | java.util.prefs.Preferences node storing user-reordered sidebar tool indices | pdfsam-gui/src/main/java/org/pdfsam/gui/configuration/PersistenceConfig.java:79 | entità | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/ToolsButtons.java::onShutdown, pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/ToolsButtons.java::onCleanupRequest | pdfsam-gui/src/main/java/org/pdfsam/gui/components/sidebar/ToolsButtons.java:64 |
| files/pdf-documents | Local input and output PDF files on disk | pdfsam-service/src/main/java/org/pdfsam/service/pdf/DefaultPdfLoadService.java:81, pdfsam-service/src/main/java/org/pdfsam/service/task/BulkRotateTask.java:102 | filesystem | pdfsam-service/src/main/java/org/pdfsam/service/task/TaskExecutionController.java::request, pdfsam-service/src/main/java/org/pdfsam/service/task/BulkRotateTask.java::execute, pdfsam-gui/src/main/java/org/pdfsam/gui/components/dialog/CreateOutputDirectoryDialogController.java:57 | pdfsam-service/src/main/java/org/pdfsam/service/pdf/DefaultPdfLoadService.java::load, pdfsam-service/src/main/java/org/pdfsam/service/task/BulkRotateTask.java::execute, pdfsam-gui/src/main/java/org/pdfsam/gui/InputPdfArgumentsConsumer.java::accept, pdfsam-gui/src/main/java/org/pdfsam/gui/components/dnd/FilesDropController.java::request |
| files/pdf-list | Local TXT or CSV file listing PDF paths | pdfsam-service/src/main/java/org/pdfsam/service/pdf/PdfListParser.java:60 | filesystem |  | pdfsam-service/src/main/java/org/pdfsam/service/pdf/PdfListParser.java::apply |
| files/workspace-json | Local JSON workspace file (default PDFsam_workspace.json) | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultWorkspaceService.java:53 | filesystem | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultWorkspaceService.java::saveWorkspace | pdfsam-service/src/main/java/org/pdfsam/service/ui/DefaultWorkspaceService.java::loadWorkspace |
| files/saved-log | Exported application log file (default PDFsam.log) | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/LogPane.java:92 | filesystem | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/LogPane.java::saveLog, pdfsam-core/src/main/java/org/pdfsam/core/support/io/ObjectCollectionWriter.java::to |  |
| files/pdfsam-cfg | jpackage launcher config file app/pdfsam.cfg modified during MSI installation or MSIX packaging | pdfsam-basic/src/msi/CA/AddLine/AddLine/CustomAction.cs:13, pdfsam-basic/src/msix/BuildMsix.cmd:15 | filesystem | pdfsam-basic/src/msi/CA/AddLine/AddLine/CustomAction.cs::AddLine, pdfsam-basic/src/msix/BuildMsix.cmd:15 |  |
| os/clipboard | System clipboard accessed via JavaFX Clipboard.getSystemClipboard() | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutPane.java:103 | filesystem | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/about/AboutPane.java:103, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/log/LogPane.java:108, pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/selection/multiple/SelectionTable.java:645 | pdfsam-ui-components/src/main/java/org/pdfsam/ui/components/io/BrowsableField.java:57 |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
| filtered Maven resource bundle holding app version, URLs, and branding | pdfsam-basic/src/main/resources/pdfsam.properties:1 | pdfsam.properties | pdfsam-basic/src/main/java/org/pdfsam/basic/PdfsamBasic.java:38 |
| Sejda task-to-parameters mapping XML | pdfsam-basic/src/main/resources/sejda.xml:2 | sejda.xml |  |
| tinylog console and BroadcastingWriter configuration (tinylog-verbose.properties when --verbose) | pdfsam-basic/src/main/resources/tinylog.properties:1, pdfsam-basic/src/main/resources/tinylog-verbose.properties:1 | tinylog.properties | pdfsam-basic/src/main/java/org/pdfsam/basic/App.java:46 |
| resource bundle basename for gettext Messages | pdfsam-i18n/src/main/resources/i18n.properties:1 | i18n.properties | pdfsam-i18n/src/main/java/org/pdfsam/i18n/I18nContext.java:43 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:26 | org.pdfsam.default.checkforupdate | pdfsam-core/src/main/java/org/pdfsam/core/context/BooleanPersistentProperty.java:43 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:27 | org.pdfsam.default.compression | pdfsam-core/src/main/java/org/pdfsam/core/context/BooleanPersistentProperty.java:48 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:28 | org.pdfsam.default.output.overwrite | pdfsam-core/src/main/java/org/pdfsam/core/context/BooleanPersistentProperty.java:45 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:29 | org.pdfsam.default.checkfornews | pdfsam-core/src/main/java/org/pdfsam/core/context/BooleanPersistentProperty.java:44 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:30 | org.pdfsam.default.donate.notification | pdfsam-core/src/main/java/org/pdfsam/core/context/BooleanPersistentProperty.java:39 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:31 | org.pdfsam.default.play.sounds | pdfsam-core/src/main/java/org/pdfsam/core/context/BooleanPersistentProperty.java:37 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:32 | org.pdfsam.default.smart.output | pdfsam-core/src/main/java/org/pdfsam/core/context/BooleanPersistentProperty.java:42 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:33 | org.pdfsam.default.fetch.premium.modules | pdfsam-core/src/main/java/org/pdfsam/core/context/BooleanPersistentProperty.java:41 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:34 | org.pdfsam.default.locale | pdfsam-core/src/main/java/org/pdfsam/core/context/StringPersistentProperty.java:40 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:35 | org.pdfsam.default.theme | pdfsam-core/src/main/java/org/pdfsam/core/context/StringPersistentProperty.java:41 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:36 | org.pdfsam.disable.split.optimization | pdfsam-core/src/main/java/org/pdfsam/core/support/params/SplitParametersBuilder.java:42, pdfsam-tools/pdfsam-extract/src/main/java/org/pdfsam/tools/extract/ExtractParametersBuilder.java:48 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:37 | org.pdfsam.disable.ui.restore | pdfsam-gui/src/main/java/org/pdfsam/gui/WindowStatusController.java:59 |
| JVM system property (and deprecated org.pdfsam.settings.panel) | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:39 | org.pdfsam.disable.settings.panel | pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/PreferenceContentItem.java:75 |
| JVM system property (forced true in MSIX builds) | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:40, pdfsam-basic/src/msix/BuildMsix.cmd:15 | org.pdfsam.disable.updates | pdfsam-service/src/main/java/org/pdfsam/service/update/UpdatesController.java:58, pdfsam-gui/src/main/java/org/pdfsam/gui/components/content/preference/PreferenceBehaviorPane.java:63 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:41 | org.pdfsam.default.discard.bookmarks | pdfsam-core/src/main/java/org/pdfsam/core/context/BooleanPersistentProperty.java:53 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:42 | org.pdfsam.default.prefix | pdfsam-core/src/main/java/org/pdfsam/core/context/StringPersistentProperty.java:54 |
| JVM system property | pdfsam-core/src/main/java/org/pdfsam/core/ConfigurableSystemProperty.java:43 | org.pdfsam.default.pdf.version | pdfsam-core/src/main/java/org/pdfsam/core/context/StringPersistentProperty.java:45 |
| environment variable activating Maven profiles no-headless-failing-tests and ci-javafx-provided when true | pom.xml:42, pom.xml:166 | CI | pom.xml:42, pom.xml:166 |
| launcher script environment variable overriding bundled JDK path | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:37, pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:69 | PDFSAM_JAVA_PATH | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:37, pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:69 |
| launcher script fallback JDK home directory | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:58 | JAVA_HOME | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:58, pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:81 |
| launcher script optional macOS JDK version selector | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:53 | JAVA_VERSION | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:53 |
| launcher script explicit java executable override | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:80, pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:77 | JAVACMD | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:80, pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:77 |
| launcher script environment variable passing extra JVM arguments | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:105, pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:82 | JAVA_OPTS | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:105, pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:82 |
| Windows batch launcher flag exiting immediately on non-zero return code | pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:106 | FORCE_EXIT_ON_ERROR | pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:106 |
| release environment variable used by maven-gpg-plugin | pom.xml:145, .github/workflows/release.yml:89 | PDFSAM_GPG_FINGERPRINT | pom.xml:145 |
| release environment variable for Apple DMG notarization | pdfsam-basic/src/dmg/notarize_dmg.sh:26, .github/workflows/release.yml:86 | APPLEID | pdfsam-basic/src/dmg/notarize_dmg.sh:26 |
| release secret environment variable for Apple DMG notarization | pdfsam-basic/src/dmg/notarize_dmg.sh:26, .github/workflows/release.yml:87 | APPLEIDPASS | pdfsam-basic/src/dmg/notarize_dmg.sh:26 |
| release environment variable for Apple DMG notarization | pdfsam-basic/src/dmg/notarize_dmg.sh:26, .github/workflows/release.yml:88 | TEAMID | pdfsam-basic/src/dmg/notarize_dmg.sh:26 |
| Windows release environment variable for Azure Trusted Signing service principal | .github/workflows/release.yml:90 | AZURE_CLIENT_ID | .github/workflows/release.yml:90 |
| Windows release environment variable for Azure Trusted Signing tenant | .github/workflows/release.yml:91 | AZURE_TENANT_ID | .github/workflows/release.yml:91 |
| Windows release secret environment variable for Azure Trusted Signing | .github/workflows/release.yml:92 | AZURE_CLIENT_SECRET | .github/workflows/release.yml:92 |
| Windows release environment variable pointing to Azure.CodeSigning.Dlib.dll | .github/workflows/release.yml:75, pdfsam-basic/src/msi/SignExe.cmd:15 | AZURE_CODESIGNING_DLIB | pdfsam-basic/src/msi/SignExe.cmd:15, pdfsam-basic/src/msi/Build.cmd:38, pdfsam-basic/src/msi/SignDll.cmd:5 |
| Windows release environment variable pointing to signing-metadata.json | .github/workflows/release.yml:82, pdfsam-basic/src/msi/SignExe.cmd:15 | AZURE_SIGNING_METADATA | pdfsam-basic/src/msi/SignExe.cmd:15, pdfsam-basic/src/msi/Build.cmd:38, pdfsam-basic/src/msi/SignDll.cmd:5 |
| WiX Toolset 3.x installation path used by AddLine.csproj PostBuildEvent | pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj:73 | WIX | pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj:73 |
| Windows PostBuildEvent code signing certificate fingerprint in AddLine.csproj | pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj:72 | SIGN_CERT_FINGERPRINT | pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj:72, pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj:74 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | targets | shell | also_in | in_daodan | needs | note | whole_system | runner | scope | surface | before | evidence | port |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | org.pdfsam:pdfsam-parent |  |  | . | sudo, apt-get, update, &&, sudo, apt-get, install, -y, gettext | ci | dichiarato | .github/workflows/build.yml:31 | sudo apt-get update && sudo apt-get install -y gettext | Installs GNU gettext (msgfmt) on Ubuntu so pdfsam-i18n can compile .po translation catalogs. | org.pdfsam:pdfsam-i18n | yes | .github/workflows/release.yml:47 | not measured |  |  |  |  |  |  |  |  |  |
| prepares | org.pdfsam:pdfsam-parent |  |  | . | scoop, install, gettext | ci | dichiarato | .github/workflows/build.yml:47 | scoop install gettext | Installs GNU gettext on Windows via Scoop before compiling pdfsam-i18n translations. | org.pdfsam:pdfsam-i18n |  | .github/workflows/release.yml:55 | not measured | `{"tools": [{"name": "scoop", "at": ".github/workflows/build.yml:43"}]}` |  |  |  |  |  |  |  |  |
| prepares | org.pdfsam:pdfsam-i18n |  |  | . | mvn, -pl, pdfsam-i18n, generate-resources | project | dichiarato | pdfsam-i18n/pom.xml:42 | <phase>generate-resources</phase> | Compiles the 54 gettext .po translation files into Java properties bundles via gettext-maven-plugin. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-i18n/pom.xml:1"}, {"name": "gettext", "at": ".github/workflows/build.yml:31"}]}` | During process-resources, maven-antrun-plugin also renames Messages_iw.properties to Messages_he.properties (pdfsam-i18n/pom.xml:61). |  |  |  |  |  |  |  |
| prepares | org.pdfsam:pdfsam-parent |  |  | . | nuget, install, $pkg, -Version, $version, -OutputDirectory, $env:RUNNER_TEMP\nuget, -NonInteractive | ci | dichiarato | .github/workflows/release.yml:72 | nuget install $pkg -Version $version | Downloads Microsoft.Trusted.Signing.Client 1.0.60 on Windows runners to provide Azure.CodeSigning.Dlib.dll for release signing. | org.pdfsam:pdfsam-basic | yes |  | not measured | `{"tools": [{"name": "nuget", "at": ".github/workflows/release.yml:72"}]}` |  |  |  |  |  |  |  |  |
| tests |  | Desktop application |  | . | xvfb-run, mvn, -Djava.awt.headless=true, -Dtestfx.robot=glass, -Dtestfx.headless=true, -Dprism.order=sw, --batch-mode, --update-snapshots, verify | ci | dichiarato | .github/workflows/build.yml:35 | xvfb-run mvn -Djava.awt.headless=true | Builds and verifies all Maven modules on Ubuntu headless using Xvfb, Monocle software rendering, and excluding @Tag("NoHeadless") tests when CI=true. |  |  |  | not measured | `{"env": [{"name": "CI", "at": "pom.xml:42"}], "tools": [{"name": "liberica jdk 25+fx", "at": ".github/workflows/build.yml:24"}, {"name": "maven", "at": ".github/workflows/build.yml:35"}, {"name": "gettext", "at": ".github/workflows/build.yml:31"}, {"name": "xvfb", "at": ".github/workflows/build.yml:35"}]}` |  | yes | maven-surefire (junit5+testfx+archunit) | ui | desktop | `[{"root": ".", "argv": ["sudo", "apt-get", "update", "&&", "sudo", "apt-get", "install", "-y", "gettext"], "declared_in": ".github/workflows/build.yml:31"}]` |  |  |
| tests |  | Desktop application |  | . | mvn, --batch-mode, --update-snapshots, verify | ci | dichiarato | .github/workflows/build.yml:51 | mvn --batch-mode --update-snapshots verify | Builds and runs all unit, ArchUnit, and TestFX UI tests across all Maven modules on macOS (arm64) and Windows CI runners. |  |  |  | not measured | `{"env": [{"name": "CI", "at": "pom.xml:42"}], "tools": [{"name": "liberica jdk 25+fx", "at": ".github/workflows/build.yml:24"}, {"name": "maven", "at": ".github/workflows/build.yml:51"}, {"name": "gettext", "at": ".github/workflows/build.yml:47"}]}` |  | yes | maven-surefire (junit5+testfx+archunit) | ui | desktop | `[{"root": ".", "argv": ["scoop", "install", "gettext"], "declared_in": ".github/workflows/build.yml:47"}]` |  |  |
| tests | org.pdfsam:pdfsam-basic |  |  | . | mvn, -pl, pdfsam-basic, test | convention | dichiarato | pdfsam-basic/pom.xml:13 | <artifactId>pdfsam-basic</artifactId> | Runs the JUnit 5 test of pdfsam-basic (PdfsamBasicTest). |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-basic/pom.xml:1"}]}` |  |  | junit5 | unit |  |  | pdfsam-basic/src/test/java/org/pdfsam/basic/PdfsamBasicTest.java |  |
| tests | org.pdfsam:pdfsam-core |  |  | . | mvn, -pl, pdfsam-core, test | convention | dichiarato | pdfsam-core/pom.xml:12 | <artifactId>pdfsam-core</artifactId> | Runs the 23 JUnit 5 and ArchUnit tests of pdfsam-core. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-core/pom.xml:1"}]}` |  |  | junit5 | unit |  |  | pdfsam-core/src/test/java/org/pdfsam/core/context/ApplicationContextTest.java, pdfsam-core/src/test/java/org/pdfsam/TestCycles.java |  |
| tests | org.pdfsam:pdfsam-fonts |  |  | . | mvn, -pl, pdfsam-fonts, test | convention | dichiarato | pdfsam-fonts/pom.xml:13 | <artifactId>pdfsam-fonts</artifactId> | Runs the JUnit 5 font resource test of pdfsam-fonts. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-fonts/pom.xml:1"}]}` |  |  | junit5 | unit |  |  | pdfsam-fonts/src/test/java/org/pdfsam/fonts/UnicodeType0FontTest.java |  |
| tests | org.pdfsam:pdfsam-gui | Desktop application |  | . | mvn, -pl, pdfsam-gui, test | convention | dichiarato | pdfsam-gui/pom.xml:12 | <artifactId>pdfsam-gui</artifactId> | Runs the 56 JUnit 5, ArchUnit, and TestFX JavaFX UI tests of pdfsam-gui (34 TestFX tests, 20 files tagged NoHeadless). |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-gui/pom.xml:1"}]}` |  |  | junit5+testfx | ui | desktop |  | pdfsam-gui/src/test/java/org/pdfsam/gui/components/content/about/AboutPaneTest.java, pdfsam-gui/src/test/java/org/pdfsam/gui/TestCycles.java |  |
| tests | org.pdfsam:pdfsam-i18n |  |  | . | mvn, -pl, pdfsam-i18n, test | convention | dichiarato | pdfsam-i18n/pom.xml:12 | <artifactId>pdfsam-i18n</artifactId> | Runs the 3 JUnit 5 and ArchUnit tests of pdfsam-i18n after compiling gettext bundles. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-i18n/pom.xml:1"}, {"name": "gettext", "at": ".github/workflows/build.yml:31"}]}` |  |  | junit5 | unit |  |  | pdfsam-i18n/src/test/java/org/pdfsam/i18n/I18NContextTest.java |  |
| tests | org.pdfsam:pdfsam-model |  |  | . | mvn, -pl, pdfsam-model, test | convention | dichiarato | pdfsam-model/pom.xml:12 | <artifactId>pdfsam-model</artifactId> | Runs the 33 JUnit 5 and ArchUnit tests of pdfsam-model. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-model/pom.xml:1"}]}` |  |  | junit5 | unit |  |  | pdfsam-model/src/test/java/org/pdfsam/model/io/NativeOpenFileRequestTest.java |  |
| tests | org.pdfsam:pdfsam-persistence |  |  | . | mvn, -pl, pdfsam-persistence, test | convention | dichiarato | pdfsam-persistence/pom.xml:12 | <artifactId>pdfsam-persistence</artifactId> | Runs the 3 JUnit 5 and ArchUnit tests of pdfsam-persistence. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-persistence/pom.xml:1"}]}` |  |  | junit5 | unit |  |  | pdfsam-persistence/src/test/java/org/pdfsam/persistence/PreferencesRepositoryTest.java |  |
| tests | org.pdfsam:pdfsam-service |  |  | . | mvn, -pl, pdfsam-service, test | convention | dichiarato | pdfsam-service/pom.xml:12 | <artifactId>pdfsam-service</artifactId> | Runs the 21 JUnit 5 and ArchUnit tests of pdfsam-service. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-service/pom.xml:1"}]}` |  |  | junit5 | unit |  |  | pdfsam-service/src/test/java/org/pdfsam/service/news/DefaultNewsServiceTest.java |  |
| tests | org.pdfsam:pdfsam-ui-components | Desktop application |  | . | mvn, -pl, pdfsam-ui-components, test | convention | dichiarato | pdfsam-ui-components/pom.xml:12 | <artifactId>pdfsam-ui-components</artifactId> | Runs the 56 JUnit 5, ArchUnit, and TestFX JavaFX UI component tests of pdfsam-ui-components (24 TestFX tests). |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-ui-components/pom.xml:1"}]}` |  |  | junit5+testfx | ui | desktop |  | pdfsam-ui-components/src/test/java/org/pdfsam/ui/components/tool/RunButtonTest.java, pdfsam-ui-components/src/test/java/org/pdfsam/ui/components/commons/UrlButtonTest.java |  |
| tests | org.pdfsam:pdfsam-merge | Merge |  | . | mvn, -pl, pdfsam-tools/pdfsam-merge, test | convention | dichiarato | pdfsam-tools/pdfsam-merge/pom.xml:13 | <artifactId>pdfsam-merge</artifactId> | Runs the 4 JUnit 5, ArchUnit, and TestFX tests of pdfsam-merge. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-tools/pdfsam-merge/pom.xml:1"}]}` |  |  | junit5+testfx | ui | desktop |  | pdfsam-tools/pdfsam-merge/src/test/java/org/pdfsam/tools/merge/MergeOptionsPaneTest.java |  |
| tests | org.pdfsam:pdfsam-simple-split | Split |  | . | mvn, -pl, pdfsam-tools/pdfsam-simple-split, test | convention | dichiarato | pdfsam-tools/pdfsam-simple-split/pom.xml:13 | <artifactId>pdfsam-simple-split</artifactId> | Runs the 4 JUnit 5, ArchUnit, and TestFX tests of pdfsam-simple-split. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-tools/pdfsam-simple-split/pom.xml:1"}]}` |  |  | junit5+testfx | ui | desktop |  | pdfsam-tools/pdfsam-simple-split/src/test/java/org/pdfsam/tools/split/SplitAfterRadioButtonTest.java |  |
| tests | org.pdfsam:pdfsam-split-by-size | Split by size |  | . | mvn, -pl, pdfsam-tools/pdfsam-split-by-size, test | convention | dichiarato | pdfsam-tools/pdfsam-split-by-size/pom.xml:13 | <artifactId>pdfsam-split-by-size</artifactId> | Runs the 5 JUnit 5, ArchUnit, and TestFX tests of pdfsam-split-by-size. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-tools/pdfsam-split-by-size/pom.xml:1"}]}` |  |  | junit5+testfx | ui | desktop |  | pdfsam-tools/pdfsam-split-by-size/src/test/java/org/pdfsam/tools/splitbysize/SplitOptionsPaneTest.java |  |
| tests | org.pdfsam:pdfsam-split-by-bookmarks | Split by bookmarks |  | . | mvn, -pl, pdfsam-tools/pdfsam-split-by-bookmarks, test | convention | dichiarato | pdfsam-tools/pdfsam-split-by-bookmarks/pom.xml:13 | <artifactId>pdfsam-split-by-bookmarks</artifactId> | Runs the 4 JUnit 5, ArchUnit, and TestFX tests of pdfsam-split-by-bookmarks. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-tools/pdfsam-split-by-bookmarks/pom.xml:1"}]}` |  |  | junit5+testfx | ui | desktop |  | pdfsam-tools/pdfsam-split-by-bookmarks/src/test/java/org/pdfsam/tools/splitbybookmarks/SplitOptionsPaneTest.java |  |
| tests | org.pdfsam:pdfsam-alternate-mix |  |  | . | mvn, -pl, pdfsam-tools/pdfsam-alternate-mix, test | convention | dichiarato | pdfsam-tools/pdfsam-alternate-mix/pom.xml:12 | <artifactId>pdfsam-alternate-mix</artifactId> | Runs the 3 JUnit 5 and ArchUnit tests of pdfsam-alternate-mix. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-tools/pdfsam-alternate-mix/pom.xml:1"}]}` |  |  | junit5 | unit |  |  | pdfsam-tools/pdfsam-alternate-mix/src/test/java/org/pdfsam/tools/alternatemix/AlternateMixParametersBuilderTest.java |  |
| tests | org.pdfsam:pdfsam-rotate | Rotate |  | . | mvn, -pl, pdfsam-tools/pdfsam-rotate, test | convention | dichiarato | pdfsam-tools/pdfsam-rotate/pom.xml:13 | <artifactId>pdfsam-rotate</artifactId> | Runs the 4 JUnit 5, ArchUnit, and TestFX tests of pdfsam-rotate. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-tools/pdfsam-rotate/pom.xml:1"}]}` |  |  | junit5+testfx | ui | desktop |  | pdfsam-tools/pdfsam-rotate/src/test/java/org/pdfsam/tools/rotate/RotateOptionsPaneTest.java |  |
| tests | org.pdfsam:pdfsam-extract | Extract |  | . | mvn, -pl, pdfsam-tools/pdfsam-extract, test | convention | dichiarato | pdfsam-tools/pdfsam-extract/pom.xml:13 | <artifactId>pdfsam-extract</artifactId> | Runs the 4 JUnit 5, ArchUnit, and TestFX tests of pdfsam-extract. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-tools/pdfsam-extract/pom.xml:1"}]}` |  |  | junit5+testfx | ui | desktop |  | pdfsam-tools/pdfsam-extract/src/test/java/org/pdfsam/tools/extract/ExtractOptionsPaneTest.java |  |
| tests | org.pdfsam:pdfsam-backpages | Insert pages multiple times |  | . | mvn, -pl, pdfsam-tools/pdfsam-backpages, test | convention | dichiarato | pdfsam-tools/pdfsam-backpages/pom.xml:13 | <artifactId>pdfsam-backpages</artifactId> | Runs the 3 JUnit 5, ArchUnit, and TestFX tests of pdfsam-backpages. |  |  |  | not measured | `{"tools": [{"name": "java", "at": "pom.xml:239"}, {"name": "maven", "at": "pdfsam-tools/pdfsam-backpages/pom.xml:1"}]}` |  |  | junit5+testfx | ui | desktop |  | pdfsam-tools/pdfsam-backpages/src/test/java/org/pdfsam/tools/backpages/AddBackpagesPaneTest.java |  |
| builds |  |  |  | . | mvn, --batch-mode, --update-snapshots, -DskipTests, verify | ci | dichiarato | .github/workflows/build.yml:39 | mvn --batch-mode --update-snapshots -DskipTests verify | Compiles and packages all 21 Maven modules without running tests on macOS Intel CI runners. |  |  |  | not measured | `{"tools": [{"name": "liberica jdk 25+fx", "at": ".github/workflows/build.yml:24"}, {"name": "maven", "at": ".github/workflows/build.yml:39"}]}` |  | yes |  |  |  |  |  |  |
| builds |  |  |  | . | mvn, clean, install, -DskipTests, -Drelease, --batch-mode | ci | dichiarato | .github/workflows/release.yml:93 | mvn clean install -DskipTests -Drelease --batch-mode | Builds signed and notarized OS-specific release packages (jlinked runtime, MSI, MSIX, DMG, DEB, portable ZIP/tar.gz) and GPG-signed local Maven artifacts. |  |  |  | not measured | `{"env": [{"name": "PDFSAM_GPG_FINGERPRINT", "at": ".github/workflows/release.yml:89"}, {"name": "APPLEID", "at": ".github/workflows/release.yml:86"}, {"name": "APPLEIDPASS", "at": ".github/workflows/release.yml:87"}, {"name": "TEAMID", "at": ".github/workflows/release.yml:88"}, {"name": "AZURE_CLIENT_ID", "at": ".github/workflows/release.yml:90"}, {"name": "AZURE_TENANT_ID", "at": ".github/workflows/release.yml:91"}, {"name": "AZURE_CLIENT_SECRET", "at": ".github/workflows/release.yml:92"}, {"name": "AZURE_CODESIGNING_DLIB", "at": ".github/workflows/release.yml:75"}, {"name": "AZURE_SIGNING_METADATA", "at": ".github/workflows/release.yml:82"}], "tools": [{"name": "liberica jdk 25+fx", "at": ".github/workflows/release.yml:40"}, {"name": "maven", "at": ".github/workflows/release.yml:93"}, {"name": "gettext", "at": ".github/workflows/release.yml:47"}, {"name": "gpg", "at": ".github/workflows/release.yml:25"}]}` |  | yes |  |  |  |  |  |  |
| builds | org.pdfsam:pdfsam-parent |  |  | . | mvn, install, -DskipTests | convention | dichiarato | pom.xml:5 | <artifactId>pdfsam-parent</artifactId> | Compiles and installs all 21 Maven modules locally without triggering release signing or installers. |  |  |  | not measured | `{"tools": [{"name": "java 25", "at": "pom.xml:239"}, {"name": "maven", "at": "pom.xml:1"}, {"name": "gettext", "at": "pdfsam-i18n/pom.xml:31"}]}` |  |  |  |  |  |  |  |  |
| builds | org.pdfsam:pdfsam-basic |  | pdfsam-basic/pom.xml | pdfsam-basic | jlink, --add-modules, java.base,java.logging,java.naming,java.sql,java.desktop,java.xml,java.management,jdk.unsupported,java.prefs,jdk.localedata,javafx.controls,javafx.base,javafx.graphics,javafx.media, --include-locales=en-*,af,ar,bg,bs,ca,co,cs,da,de,el,es,eu,fi,fr,he,hi,hu,hr,ko,jp,it,lo,lt,lv,ms,nl,nb,oc,pt-*,pl,pt,ro,ru,sk,sl,sr,sv,tr,th,zh-*,uk, --output, ${project.build.directory}/assembled/runtime, --compress, zip-6, --no-header-files, --no-man-pages, --strip-debug, --vm=server | project | dichiarato | pdfsam-basic/pom.xml:81 | <executable>jlink</executable> | Builds the trimmed custom JRE with bundled JavaFX modules for self-contained PDFsam Basic distributions. |  |  |  | not measured | `{"tools": [{"name": "liberica jdk 25+fx", "at": ".github/workflows/release.yml:40"}]}` |  |  |  |  |  |  |  |  |
| builds | org.pdfsam:pdfsam-basic |  | pdfsam-basic/pom.xml | pdfsam-basic | jpackage, -t, app-image, -d, "./image", --runtime-image, "./assembled/runtime", -m, org.pdfsam.basic/org.pdfsam.basic.App, --app-version, ${parsedVersion.majorVersion}.${parsedVersion.minorVersion}.${parsedVersion.incrementalVersion}, -n, pdfsam, --description, "Open source desktop application to split, merge, rotate, extract pages and mix PDF files", --copyright, "Copyright 2026, Sober Lemur S.r.l.", --vendor, "Sober Lemur S.r.l.", --icon, "${basedir}/src/assembly/resources/pdfsam.ico", --app-content, "./assembled/doc,./assembled/bin/pdfsam.bat,./assembled/LICENSE.txt,./assembled/splash.png", --java-options, "--enable-preview -Dprism.lcdtext=false -splash:$APPDIR\..\splash.png -Djava.library.path=$APPDIR\..\runtime\bin", --module-path, "./assembled/lib" | project | dichiarato | pdfsam-basic/pom.xml:282 | <executable>jpackage</executable> | Packages the Windows native app-image using jpackage during the win release profile (workingDirectory ${project.build.directory}). |  |  |  | not measured | `{"tools": [{"name": "jpackage", "at": "pdfsam-basic/pom.xml:282"}]}` |  |  |  |  |  |  |  |  |
| builds | org.pdfsam:pdfsam-basic |  | pdfsam-basic/pom.xml | pdfsam-basic | jpackage, -d, ., --runtime-image, ./assembled/runtime, -m, org.pdfsam.basic/org.pdfsam.basic.App, --app-version, ${parsedVersion.majorVersion}.${parsedVersion.minorVersion}.${parsedVersion.incrementalVersion}, -n, PDFsam Basic, --description, Open source desktop application to split, merge, rotate, extract pages and mix PDF files, --copyright, Copyright 2026, Sober Lemur S.r.l., --vendor, Sober Lemur S.r.l., --icon, ./dmg/Icon.icns, --mac-signing-key-user-name, Andrea Vacondio, --mac-package-identifier, org.pdfsam.basic, --java-options, --enable-preview -Dprism.lcdtext=false, --module-path, ./assembled/lib, --mac-sign, --mac-package-name, PDFsam Basic, --license-file, ./assembled/LICENSE.txt, --resource-dir, ./dmg/resources | project | dichiarato | pdfsam-basic/pom.xml:572 | <executable>jpackage</executable> | Packages and signs the macOS DMG installer using jpackage during the mac release profile (workingDirectory ${project.build.directory}). |  |  |  | not measured | `{"tools": [{"name": "jpackage", "at": "pdfsam-basic/pom.xml:572"}]}` |  |  |  |  |  |  |  |  |
| builds | org.pdfsam:pdfsam-basic |  |  | pdfsam-basic | ${project.build.directory}/msi/Build.cmd | project | dichiarato | pdfsam-basic/pom.xml:337 | ${project.build.directory}/msi/Build.cmd | Harvests jpackage image files, compiles WiX sources into the Windows MSI installer, and signs it via Azure Trusted Signing. |  |  |  | not measured | `{"env": [{"name": "AZURE_CODESIGNING_DLIB", "at": "pdfsam-basic/src/msi/Build.cmd:38"}, {"name": "AZURE_SIGNING_METADATA", "at": "pdfsam-basic/src/msi/Build.cmd:38"}], "tools": [{"name": "wix toolset (heat, candle, light)", "at": "pdfsam-basic/src/msi/Build.cmd:15"}, {"name": "signtool", "at": "pdfsam-basic/src/msi/Build.cmd:38"}]}` |  |  |  |  |  |  |  |  |
| builds | org.pdfsam:pdfsam-basic |  |  | pdfsam-basic | ${project.build.directory}/msix/BuildMsix.cmd | project | dichiarato | pdfsam-basic/pom.xml:349 | ${project.build.directory}/msix/BuildMsix.cmd | Copies AppxManifest.xml and Store assets, appends -Dorg.pdfsam.disable.updates=true to app/pdfsam.cfg, and packs the Windows MSIX package. |  |  |  | not measured | `{"tools": [{"name": "MakeAppx.exe", "at": "pdfsam-basic/src/msix/BuildMsix.cmd:19"}]}` |  |  |  |  |  |  |  |  |
| builds | AddLine |  |  | pdfsam-basic/src/msi/CA/AddLine/AddLine | msbuild, AddLine.csproj, /p:Configuration=Release, /p:Platform=x86 | convention | dichiarato | pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj:2 | DefaultTargets="Build" | Builds the .NET Framework 3.5 C# WiX custom action DLL (AddLine.CA.dll) for the Windows MSI installer. |  |  |  | not measured | `{"env": [{"name": "WIX", "at": "pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj:73"}, {"name": "SIGN_CERT_FINGERPRINT", "at": "pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj:72"}], "tools": [{"name": "msbuild", "at": "pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj:2"}, {"name": "wix 3.6 sdk", "at": "pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj:55"}]}` | PostBuildEvent hardcodes C:\repos\pdfsam\... paths and invokes signtool.exe and MakeSfxCA.exe (AddLine.csproj:71-75). |  |  |  |  |  |  |  |
| starts | org.pdfsam:pdfsam-basic | Desktop application | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh | pdfsam-basic/src/assembly/resources/bin | exec, "$JAVACMD", --enable-preview, --module-path, "$MODULEPATH", --module, org.pdfsam.basic/org.pdfsam.basic.App, $JAVA_OPTS, -Xmx512M, -splash:$BASEDIR/splash.png, -Dapp.name="pdfsam-basic", -Dapp.pid="$$", -Dapp.home="$BASEDIR", -Dbasedir="$BASEDIR", -Dprism.lcdtext=false, "$@" | project | dichiarato | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:105 | org.pdfsam.basic/org.pdfsam.basic.App | Starts the packaged PDFsam Basic JavaFX desktop GUI on Linux and macOS from the assembled distribution. |  | yes |  | not measured | `{"env": [{"name": "PDFSAM_JAVA_PATH", "at": "pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:37"}, {"name": "JAVA_HOME", "at": "pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:58"}, {"name": "JAVA_VERSION", "at": "pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:53"}, {"name": "JAVACMD", "at": "pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:80"}, {"name": "JAVA_OPTS", "at": "pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:105"}], "tools": [{"name": "java 25+fx", "at": "pom.xml:239"}]}` |  |  |  |  | desktop |  |  |  |
| starts | org.pdfsam:pdfsam-basic | Desktop application | pdfsam-basic/src/assembly/resources/bin/pdfsam.bat | pdfsam-basic/src/assembly/resources/bin | "%JAVACMD%", --enable-preview, --module-path, "%MODULEPATH%", --module, org.pdfsam.basic/org.pdfsam.basic.App, %JAVA_OPTS%, -Xmx512M, -splash:%BASEDIR%\pdfsam\splash.png, -Dapp.name="pdfsam-basic", -Dprism.lcdtext=false, -Dapp.home="%BASEDIR%", -Dbasedir="%BASEDIR%", %CMD_LINE_ARGS% | project | dichiarato | pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:82 | org.pdfsam.basic/org.pdfsam.basic.App | Starts the packaged PDFsam Basic JavaFX desktop GUI on Windows from the assembled distribution. |  | yes |  | not measured | `{"env": [{"name": "PDFSAM_JAVA_PATH", "at": "pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:69"}, {"name": "JAVACMD", "at": "pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:77"}, {"name": "JAVA_OPTS", "at": "pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:82"}, {"name": "FORCE_EXIT_ON_ERROR", "at": "pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:106"}], "tools": [{"name": "java 25+fx", "at": "pom.xml:239"}]}` |  |  |  |  | desktop |  |  |  |
| starts | org.pdfsam:pdfsam-basic | Desktop application |  | . | /opt/pdfsam-basic/bin/pdfsam-basic, %F | project | dichiarato | pdfsam-basic/src/deb/pdfsam-basic.desktop:7 | Exec=/opt/pdfsam-basic/bin/pdfsam-basic %F | Linux desktop entry command launching the Debian-installed PDFsam Basic GUI with optional PDF file arguments. |  |  |  | not measured |  |  |  |  |  | desktop |  |  |  |
| builds | org.pdfsam:pdfsam-docs |  |  | . | mvn, -pl, pdfsam-docs, package | convention | dichiarato | pom.xml:221 | <module>pdfsam-docs</module> | Packages the documentation module (packaging pom); it has no tests and no start. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | org.pdfsam:pdfsam-test |  |  | . | mvn, -pl, pdfsam-test, package | convention | dichiarato | pom.xml:220 | <module>pdfsam-test</module> | Compiles and packages the test utilities jar; it has no tests of its own. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | org.pdfsam:pdfsam-themes |  |  | . | mvn, -pl, pdfsam-themes, package | convention | dichiarato | pom.xml:211 | <module>pdfsam-themes</module> | Compiles and packages the themes jar; it has no test classes. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | surface | before | needs | rests_on | note | in_daodan | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | org.pdfsam:pdfsam-basic | Desktop application | pdfsam-basic | java, --enable-preview, --module-path, target/assembled/lib:target/pdfsam-basic-6.0.12-SNAPSHOT.jar, --module, org.pdfsam.basic/org.pdfsam.basic.App, -Dprism.lcdtext=false | proposal | proposto | Starts PDFsam Basic locally from a compiled Maven checkout using the JPMS module path. | No Maven dev run plugin (such as javafx:run or exec:java) is configured in pom.xml; launching org.pdfsam.basic/org.pdfsam.basic.App with --enable-preview and copied runtime modules mirrors pdfsam.sh locally without invoking release signing. |  | desktop | `[{"root": ".", "argv": ["mvn", "install", "-DskipTests"], "declared_in": "pom.xml:5"}, {"root": "pdfsam-basic", "argv": ["mvn", "dependency:copy-dependencies", "-DincludeScope=runtime", "-DoutputDirectory=target/assembled/lib"], "declared_in": "pdfsam-basic/pom.xml:109"}]` | `{"tools": [{"name": "liberica jdk 25+fx", "at": ".github/workflows/build.yml:24"}, {"name": "maven", "at": "pom.xml:1"}]}` | pdfsam-basic/src/main/java/org/pdfsam/basic/App.java:43, pdfsam-basic/src/main/java/module-info.java:19, pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:105, pdfsam-basic/pom.xml:109, pom.xml:240 | On Windows use ';' instead of ':' as the --module-path separator. | not measured |  |
| starts |  | Desktop application | pdfsam-basic | java, --enable-preview, --module-path, target/assembled/lib:target/pdfsam-basic-6.0.12-SNAPSHOT.jar, --module, org.pdfsam.basic/org.pdfsam.basic.App, -Dprism.lcdtext=false | proposal | proposto | Starts the entire PDFsam Basic desktop application from a local build. | PDFsam Basic runs as a single desktop JVM process loading all runtime Maven modules and SPI tools onto one JPMS module path, with no separate backend services. |  | desktop | `[{"root": ".", "argv": ["mvn", "install", "-DskipTests"], "declared_in": "pom.xml:5"}, {"root": "pdfsam-basic", "argv": ["mvn", "dependency:copy-dependencies", "-DincludeScope=runtime", "-DoutputDirectory=target/assembled/lib"], "declared_in": "pdfsam-basic/pom.xml:109"}]` | `{"tools": [{"name": "liberica jdk 25+fx", "at": ".github/workflows/build.yml:24"}, {"name": "maven", "at": "pom.xml:1"}]}` | pdfsam-basic/src/main/java/org/pdfsam/basic/App.java:43, pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:105, pom.xml:203 |  | not measured | yes |
| debug | org.pdfsam:pdfsam-basic | Desktop application | pdfsam-basic | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, --enable-preview, --module-path, target/assembled/lib:target/pdfsam-basic-6.0.12-SNAPSHOT.jar, --module, org.pdfsam.basic/org.pdfsam.basic.App, -Dprism.lcdtext=false | proposal | proposto | Starts PDFsam Basic with a JDWP debug agent listening on port 5005. | No debug launcher is declared in the repository; JDWP (-agentlib:jdwp) is the standard JVM remote debugging convention added to the local start command. | 5005 | desktop | `[{"root": ".", "argv": ["mvn", "install", "-DskipTests"], "declared_in": "pom.xml:5"}, {"root": "pdfsam-basic", "argv": ["mvn", "dependency:copy-dependencies", "-DincludeScope=runtime", "-DoutputDirectory=target/assembled/lib"], "declared_in": "pdfsam-basic/pom.xml:109"}]` | `{"tools": [{"name": "liberica jdk 25+fx", "at": ".github/workflows/build.yml:24"}]}` | pdfsam-basic/src/main/java/org/pdfsam/basic/App.java:43, pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:105, pom.xml:239 |  | not measured |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CI | When set to true, activates Maven profiles no-headless-failing-tests (adding javafx-monocle and excluding @Tag("NoHeadless")) and ci-javafx-provided. | no | org.pdfsam:pdfsam-parent | tests, builds | pom.xml:42, pom.xml:166 | no | headless CI TestFX Monocle profile and provided JavaFX dependencies |  |  |
| PDFSAM_JAVA_PATH | Optional path to a Java installation overriding the bundled jlinked runtime directory. | no | org.pdfsam:pdfsam-basic | starts | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:37, pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:69 | no | custom JDK/JRE override in portable launcher scripts | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:40 |  |
| JAVA_HOME | Fallback Java home directory used by pdfsam.sh if neither PDFSAM_JAVA_PATH nor the bundled runtime directory exists. | no | org.pdfsam:pdfsam-basic | starts | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:58, pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:81 | no | fallback JDK home when bundled runtime is absent | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:40 |  |
| JAVA_VERSION | Optional Java version label read on Darwin in pdfsam.sh when locating JAVA_HOME. | no | org.pdfsam:pdfsam-basic | starts | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:53 | no | macOS legacy JDK version selector | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:54 |  |
| JAVACMD | Optional path to the java binary executed by pdfsam.sh and pdfsam.bat. | no | org.pdfsam:pdfsam-basic | starts | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:80, pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:77 | no | explicit java executable override | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:86 |  |
| JAVA_OPTS | Extra JVM options forwarded to the java process by pdfsam.sh and pdfsam.bat. | no | org.pdfsam:pdfsam-basic | starts | pdfsam-basic/src/assembly/resources/bin/pdfsam.sh:105, pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:82 | no | extra JVM flags (including -Dorg.pdfsam.* properties) |  |  |
| FORCE_EXIT_ON_ERROR | When set to 'on', causes pdfsam.bat to exit immediately with ERROR_CODE instead of pausing. | no | org.pdfsam:pdfsam-basic | starts | pdfsam-basic/src/assembly/resources/bin/pdfsam.bat:106 | no | immediate process exit on non-zero return code in Windows batch launcher |  |  |
| PDFSAM_GPG_FINGERPRINT | GPG key fingerprint passed to maven-gpg-plugin during -Drelease builds. | yes | org.pdfsam:pdfsam-parent | release | pom.xml:145 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:89", "how": "secret"}]` |
| APPLEID | Apple Developer account email submitted to xcrun notarytool during macOS DMG release builds. | yes | org.pdfsam:pdfsam-basic | release | pdfsam-basic/src/dmg/notarize_dmg.sh:26 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:86", "how": "secret"}]` |
| APPLEIDPASS | Apple app-specific notarization password submitted to xcrun notarytool during macOS DMG release builds. | yes | org.pdfsam:pdfsam-basic | release | pdfsam-basic/src/dmg/notarize_dmg.sh:26 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:87", "how": "secret"}]` |
| TEAMID | Apple Developer Team ID submitted to xcrun notarytool during macOS DMG release builds. | yes | org.pdfsam:pdfsam-basic | release | pdfsam-basic/src/dmg/notarize_dmg.sh:26 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:88", "how": "secret"}]` |
| AZURE_CLIENT_ID | Azure service principal client ID consumed by Azure.CodeSigning.Dlib.dll during Windows release signing. | yes | org.pdfsam:pdfsam-basic | release | .github/workflows/release.yml:90 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:90", "how": "secret"}]` |
| AZURE_TENANT_ID | Azure tenant ID consumed by Azure.CodeSigning.Dlib.dll during Windows release signing. | yes | org.pdfsam:pdfsam-basic | release | .github/workflows/release.yml:91 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:91", "how": "secret"}]` |
| AZURE_CLIENT_SECRET | Azure service principal client secret consumed by Azure.CodeSigning.Dlib.dll during Windows release signing. | yes | org.pdfsam:pdfsam-basic | release | .github/workflows/release.yml:92 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:92", "how": "secret"}]` |
| AZURE_CODESIGNING_DLIB | Path to Azure.CodeSigning.Dlib.dll passed to signtool.exe /dlib. | no | org.pdfsam:pdfsam-basic | release | pdfsam-basic/src/msi/SignExe.cmd:15, pdfsam-basic/src/msi/Build.cmd:38, pdfsam-basic/src/msi/SignDll.cmd:5 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:75", "how": "reference"}]` |
| AZURE_SIGNING_METADATA | Path to signing-metadata.json generated from secrets.AZURE_SIGNING_METADATA_JSON and passed to signtool.exe /dmdf. | yes | org.pdfsam:pdfsam-basic | release | pdfsam-basic/src/msi/SignExe.cmd:15, pdfsam-basic/src/msi/Build.cmd:38, pdfsam-basic/src/msi/SignDll.cmd:5 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:82", "how": "secret"}]` |
| WIX | Installation directory of WiX Toolset 3.x used by AddLine.csproj PostBuildEvent to invoke MakeSfxCA.exe. | no | AddLine | builds | pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj:73 | yes |  |  |  |
| SIGN_CERT_FINGERPRINT | SHA-1 code signing certificate fingerprint unconditionally invoked by AddLine.csproj PostBuildEvent via signtool.exe. | yes | AddLine | builds, release | pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj:72, pdfsam-basic/src/msi/CA/AddLine/AddLine/AddLine.csproj:74 | yes |  |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Runtime PDF execution internals for nine of the ten task types (MergeTask, SplitByPageNumbersTask, SplitBySizeTask, SplitByOutlineLevelTask, AlternateMixTask, ExtractPagesTask, AddBackPagesTask) | Mapped in pdfsam-basic/src/main/resources/sejda.xml to external Sejda/SAMBox library classes outside the repository; only BulkRotateTask is implemented in this checkout. |
| Parent POM managed dependency and plugin versions | Root pom.xml inherits from external parent com.soberlemur:soberlemur-parent:1.0.26, which is not in the repository. |
| Server-side behavior and exact schemas of pdfsam.org JSON endpoints (/current-version, /whats-new, /premium-modules) | Hosted externally at www.pdfsam.org; only client deserialization types (Map, NewsData[], PremiumTool[]) and test JSON fixtures exist in this checkout. |
| Pre-compiled Windows custom action binary pdfsam-basic/src/msi/AddLine.CA.dll | Checked in as a compiled DLL referenced by pdfsam-basic/src/msi/pdfsam.wxs; the corresponding C# source in pdfsam-basic/src/msi/CA/AddLine/ is not built during Maven release workflows. |
| PDFsam Basic runtime does not require user accounts, authentication, or payment checkout | PDF passwords are per-document decryption inputs rather than application authentication, and premium tools / donations are external web links only. |

### Of the graph

| what | class |
| --- | --- |
| No HTTP server routes exist because PDFsam Basic is a standalone JavaFX desktop GUI application | note |
| UI actions and backend services communicate through EventStudio pub/sub (StaticStudio.eventStudio().broadcast and reflective @EventListener with optional @EventStation channel IDs), so call graphs between screens and controllers are indirect | dynamic_dispatch |
| Tools (8 implementations of org.pdfsam.model.tool.Tool), themes (org.pdfsam.theme.Theme), CJK fonts (Type0FontsProvider), and the tinylog BroadcastingWriter are discovered at runtime via Java ServiceLoader and JPMS provides/uses | dynamic_dispatch |
| pdfsam-themes/src/main/java/module-info.java:23 provides 6 Theme classes (including LightBlue and DarkPurple) while pdfsam-themes/src/main/resources/META-INF/services/org.pdfsam.theme.Theme lists only 4 (Light, Dark, LightMaroon, DarkTeal) | note |
| pdfsam-fonts/pom.xml:25 declares Automatic-Module-Name org.pdfsam.themes while pdfsam-fonts/src/main/java/module-info.java declares module org.pdfsam.fonts | note |
| Nine of the ten Sejda PDF task implementations listed in pdfsam-basic/src/main/resources/sejda.xml live in external library org.sejda:sejda-sambox; only BulkRotateTask is implemented in this repository | outside_repository |
| Managed dependency and plugin versions not declared in root pom.xml are inherited from external parent com.soberlemur:soberlemur-parent:1.0.26 | outside_repository |
| Individual test files across the 17 tested Maven modules (228 runnable test classes across 231 test source files: 68 ApplicationExtension TestFX UI tests plus 5 using TestFX WaitForAsyncUtils/FxAssert, 15 ArchUnit cycle tests, 49 files tagged @Tag("NoHeadless")) are summarized per module rather than enumerated individually | not_enumerated |
| pdfsam-core/src/main/java/org/pdfsam/core/support/EncryptionUtils.java:41 defines a hardcoded AES key constant T_KEY for optional workspace PDF password encryption; its value was not read | secret_in_source |
| pdfsam-basic/src/msi/AddLine.CA.dll is committed as a pre-compiled Windows binary while its C# source in pdfsam-basic/src/msi/CA/AddLine/ is not rebuilt by the Maven build or GitHub Actions workflows | binary_artifact |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | PDFsam Basic has no application login, user accounts, or authentication flow | It is an offline-capable local desktop PDF tool; user passwords entered in PasswordFieldPopup decrypt individual encrypted PDF files rather than authenticating to the application. | no_login |
| org.pdfsam:pdfsam-parent | Aggregator root POM has no test files of its own | pom.xml has packaging pom and delegates test execution to its 20 child modules. | no_tests |
| org.pdfsam:pdfsam-docs | pdfsam-docs has no tests | Documentation, IDE style configs, graphics, and HTML news template module with no Java code. | no_tests |
| org.pdfsam:pdfsam-test | pdfsam-test has no tests of its own | Shared JUnit 5/JavaFX test helper library consumed as a test dependency by other modules. | no_tests |
| org.pdfsam:pdfsam-themes | pdfsam-themes has no tests | pdfsam-themes/src/test contains only resources/tinylog-test.properties and no Java test classes. | no_tests |
| AddLine | AddLine C# WiX custom action has no tests | No test project or test files exist under pdfsam-basic/src/msi/CA/AddLine/. | no_tests |
| org.pdfsam:pdfsam-alternate-mix | Alternate Mix tool module has no TestFX UI tests | Unlike the other seven tool modules, pdfsam-tools/pdfsam-alternate-mix/pom.xml declares no TestFX dependencies and its 3 tests are non-TestFX JUnit/ArchUnit tests. | no_ui_tests |
| org.pdfsam:pdfsam-parent | All 21 modules other than org.pdfsam:pdfsam-basic are not started directly | org.pdfsam:pdfsam-parent and pdfsam-docs are POM modules, AddLine is an MSI custom-action DLL, and the remaining 18 Maven JAR modules are libraries/SPI plugins loaded into the org.pdfsam:pdfsam-basic desktop process. | not_started |
| org.pdfsam:pdfsam-parent | No standalone debug command for the 21 non-started library, aggregator, and installer modules | Library and tool modules execute inside the org.pdfsam:pdfsam-basic JVM (debugged via its proposed JDWP start) or under Maven Surefire tests. | no_debug |
| org.pdfsam:pdfsam-core | Hardcoded AES key constant T_KEY at pdfsam-core/src/main/java/org/pdfsam/core/support/EncryptionUtils.java:41 | Used to encrypt optional PDF passwords stored in workspace JSON files; its literal value was masked and not read. | secret_in_source |
| org.pdfsam:pdfsam-i18n | pdfsam-i18n/extract-pot.sh runs xgettext to regenerate po/pdfsam.pot from Java sources | Translation catalog maintenance command, outside the five command kinds. | other_kind |
| org.pdfsam:pdfsam-basic | Release signing and notarization scripts: pdfsam-basic/src/detached-sign.sh (gpg), pdfsam-basic/src/msi/SignExe.cmd, pdfsam-basic/src/msi/SignDll.cmd (signtool), and pdfsam-basic/src/dmg/notarize_dmg.sh (xcrun notarytool) | Release signing and notarization commands, outside the five command kinds. | other_kind |
| org.pdfsam:pdfsam-parent | Maven release and Central publishing plugins (maven-release-plugin, maven-gpg-plugin, central-publishing-maven-plugin in pom.xml:124-158) and GitHub Release upload (softprops/action-gh-release in .github/workflows/release.yml:95) | Release publication actions, outside the five command kinds. | other_kind |
| org.pdfsam:pdfsam-parent | Release builds (-Drelease and .github/workflows/release.yml) require external signing and publishing accounts | GitHub Actions release.yml requires GPG subkey/passphrase secrets, Apple Developer codesign certificate (.p12) and notarization credentials, and Azure Trusted Signing service principal and metadata JSON; running mvn deploy -Drelease (pom.xml:151-158) additionally requires Sonatype Central credentials. | external_account_required |
| org.pdfsam:pdfsam-parent | Build guide, JVM property reference, external parent POM, and WiX 3.6 SDK live outside the checkout | README.md:28 and README.md:40 point to external GitHub Wiki pages, pom.xml:33 inherits from external com.soberlemur:soberlemur-parent:1.0.26, and AddLine.csproj:55 references an external Programmi/Windows Installer XML v3.6 SDK DLL. | outside_repository |
| org.pdfsam:pdfsam-basic | No Maven dev-run command (e.g. javafx:run or exec:java) is declared in the repository, and AddLine.csproj PostBuildEvent hardcodes C:\repos\pdfsam\... paths | Only assembled launcher scripts (pdfsam.sh, pdfsam.bat) and jpackage release profiles are declared, so the local checkout start and JDWP debug commands are proposed. | not_established |
