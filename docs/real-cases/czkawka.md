# Czkawka (`czkawka`)

Written by `python tests/references/case_pages.py` from the references in `examples/czkawka/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/qarmin/czkawka |
| commit | 9945e3521593e5c17247062942906aa0cc04b60e |
| licence | MIT AND GPL-3.0-only AND CC-BY-4.0 |
| why | Multi-frontend Rust Cargo workspace combining a shared core scanning engine (czkawka_core), CLI (czkawka_cli), legacy GTK4 desktop GUI (czkawka_gui), Slint desktop GUI (krokiet), and Slint/Android app (cedinia), plus excluded helper/test crates, Gradle Android packaging, build.rs code generation, and zero runtime network services. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 41 |
| flows | 22 |
| flow steps | 101 |
| modules | 14 |
| entry points | 81 |
| routes joined to callers | 0 |
| external calls | 20 |
| stores | 9 |
| declared commands | 60 |
| proposed commands | 2 |
| environment variables | 34 |
| of which secret | 4 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Czkawka | altro |  |  |  | Multi-frontend file cleaning and duplicate-finding suite built around a shared Rust core engine, with Krokiet (Slint desktop GUI), legacy Czkawka (GTK4 desktop GUI), Cedinia (Slint Android app), Czkawka CLI, test harnesses, and release automation. | . | `[{"at": "Cargo.toml:1", "has": "[workspace]"}, {"at": "README.md:3", "has": "Krokiet"}]` |  |  |  |  |  |
| Krokiet GUI | applicazione |  | Czkawka | Desktop computer | Primary cross-platform desktop GUI built with Slint, exposing all 15 scanning, optimization, and disk usage tools with preset settings, image comparison, and cache cleaning. | krokiet, data/io.github.qarmin.krokiet.desktop, data/io.github.qarmin.krokiet.metainfo.xml, data/icons/io.github.qarmin.krokiet.svg | `[{"at": "krokiet/Cargo.toml:2", "has": "name = \"krokiet\""}, {"at": "krokiet/src/main.rs:148", "has": "MainWindow::new()"}]` |  |  |  |  |  |
| Czkawka GTK GUI | applicazione |  | Czkawka | Desktop computer | Legacy GTK4 desktop GUI (deprecated after 12.0 in favour of Krokiet) hosting 11 scanning tabs, image comparison, and configuration persistence. | czkawka_gui, data/com.github.qarmin.czkawka.desktop, data/com.github.qarmin.czkawka.metainfo.xml, data/icons/com.github.qarmin.czkawka.svg, data/icons/com.github.qarmin.czkawka-symbolic.svg, data/icons/com.github.qarmin.czkawka.Devel.svg | `[{"at": "czkawka_gui/Cargo.toml:2", "has": "name = \"czkawka_gui\""}, {"at": "czkawka_gui/src/main.rs:98", "has": "Application::new("}]` |  |  |  |  |  |
| Cedinia Android app | applicazione |  | Czkawka | Android device, Desktop computer | Touch-friendly Slint frontend for Android (compiled as libcedinia.so with embedded Java DEX and Gradle AAB packaging, plus a desktop development binary). | cedinia | `[{"at": "cedinia/Cargo.toml:2", "has": "name = \"cedinia\""}, {"at": "cedinia/src/lib.rs:50", "has": "fn android_main("}]` |  |  |  |  |  |
| CLI | applicazione |  | Czkawka | Desktop computer | Command-line frontend exposing all 15 scanning and optimization tools, automated deletion/fixing flags, text/JSON report output, and shell completions. | czkawka_cli | `[{"at": "czkawka_cli/Cargo.toml:2", "has": "name = \"czkawka_cli\""}, {"at": "czkawka_cli/src/main.rs:60", "has": "Args::parse().command"}]` |  |  |  |  |  |
| Core scanning engine | funzionalità |  | Czkawka |  | Shared Rust library implementing parallel directory traversal, all 15 scanning and media optimization tools, caching, safe file deletion/linking, logging, and report export. | czkawka_core | `[{"at": "czkawka_core/Cargo.toml:2", "has": "name = \"czkawka_core\""}, {"at": "czkawka_core/src/lib.rs:8", "has": "pub mod tools;"}]` |  |  |  |  |  |
| Krokiet E2E tests | altro |  | Czkawka | Desktop computer | Standalone Rust end-to-end test runner that launches Krokiet inside Xvfb and checks window sizing, Slint renderers, and CLI-triggered scans via X11 and ImageMagick screenshots. | e2e | `[{"at": "e2e/Cargo.toml:2", "has": "name = \"e2e\""}, {"at": "e2e/src/krokiet.rs:34", "has": "Command::new(launch.binary)"}]` |  |  |  |  |  |
| CLI regression tester | altro |  | Czkawka | Desktop computer | Standalone Rust integration test harness that unpacks TestFiles.zip and runs czkawka_cli across standard and advanced regression cases. | ci_tester | `[{"at": "ci_tester/Cargo.toml:2", "has": "name = \"ci_tester\""}, {"at": "ci_tester/src/main.rs:51", "has": "load_all_test_entries(\"TestFiles.zip\")"}]` |  |  |  |  |  |
| Repository automation | altro |  | Czkawka |  | CI/CD workflows, Justfile recipes, Docker/Nix definitions, crates.io and packaging scripts, AI translation tools, and performance benchmark helpers. | .github, justfile, .cargo, misc | `[{"at": ".github/workflows/linux.yml:1", "has": "Linux"}, {"at": "justfile:13", "has": "build_all:"}]` |  |  |  |  |  |
| Krokiet main window | schermata |  | Krokiet GUI | Desktop computer | Main Slint desktop window hosting the tool sidebar, directory picker, result tables, preview pane, action confirmation popups, progress bar, and notifications. | krokiet/ui/main_window.slint, krokiet/ui/screens/left_side_panel.slint, krokiet/ui/screens/main_lists.slint, krokiet/ui/screens/action_buttons.slint, krokiet/ui/screens/bottom_panel.slint, krokiet/ui/screens/included_paths.slint, krokiet/ui/screens/progress.slint, krokiet/ui/screens/about.slint, krokiet/ui/components/preview.slint, krokiet/src/main.rs, krokiet/src/connect_scan.rs, krokiet/src/connect_scan, krokiet/src/connect_save.rs, krokiet/src/connect_open.rs, krokiet/src/connect_row_selection, krokiet/src/connect_select, krokiet/src/connect_sort.rs, krokiet/src/connect_stop.rs, krokiet/src/connect_progress_receiver.rs, krokiet/src/connect_show_preview.rs, krokiet/src/connect_directories_changes.rs, krokiet/src/file_actions, krokiet/src/shared_models.rs, krokiet/src/audio_player.rs, krokiet/src/notification_manager.rs, krokiet/src/renderer_selection.rs, krokiet/src/clear_outdated_video_thumbnails.rs | `[{"at": "krokiet/ui/main_window.slint:43", "has": "export component MainWindow inherits Window"}, {"at": "krokiet/src/connect_scan.rs:82", "has": "app.on_scan_starting("}]` |  |  |  |  |  |
| Krokiet disk usage view | schermata |  | Krokiet GUI | Desktop computer | Interactive treemap, sunburst ring chart, and directory tree screen showing folder and file size distribution inside Krokiet. | krokiet/ui/screens/disk_usage.slint, krokiet/ui/components/disk_usage_tree.slint, krokiet/src/disk_usage, krokiet/src/connect_scan/disk_usage.rs | `[{"at": "krokiet/ui/main_window.slint:151", "has": "DiskUsageView"}, {"at": "krokiet/src/connect_scan/disk_usage.rs:14", "has": "pub(crate) fn scan_disk_usage("}]` |  |  |  |  |  |
| Krokiet image comparison overlay | schermata |  | Krokiet GUI | Desktop computer | Overlay screen for comparing pairs of similar images side by side, split, overlaid, or as pixel diffs and toggling selection marks. | krokiet/ui/screens/image_compare.slint, krokiet/src/connect_compare.rs | `[{"at": "krokiet/ui/main_window.slint:38", "has": "ImageCompareOverlay"}, {"at": "krokiet/src/connect_compare.rs:96", "has": "on_compare_open("}]` |  |  |  |  |  |
| Krokiet settings screen | schermata |  | Krokiet GUI | Desktop computer | Settings and preset panel, per-tool options popup, language selector, tool visibility toggles, and cache cleaning dialog. | krokiet/ui/screens/settings_list.slint, krokiet/ui/screens/tool_settings.slint, krokiet/ui/popups/popup_tool_settings.slint, krokiet/ui/popups/popup_clean_cache.slint, krokiet/src/settings, krokiet/src/connect_clean_cache.rs, krokiet/src/connect_translation.rs, krokiet/src/tools_visibility.rs, krokiet/src/save_on_exit.rs | `[{"at": "krokiet/ui/screens/settings_list.slint:803", "has": "Callabler.save_current_preset()"}, {"at": "krokiet/src/connect_clean_cache.rs:18", "has": "on_start_cache_cleaning("}]` |  |  |  |  |  |
| Krokiet config store | filesystem |  | Krokiet GUI | Desktop computer | JSON settings files (config_general.json, config_preset_N.json, and config_custom_select_state.json) stored in the Krokiet configuration folder. | krokiet/src/settings/mod.rs, krokiet/src/connect_select/mod.rs | `[{"at": "krokiet/src/settings/mod.rs:262", "has": "config_general.json"}, {"at": "krokiet/src/settings/mod.rs:267", "has": "config_preset_{number}.json"}]` |  |  |  |  |  |
| Czkawka GTK main window | schermata |  | Czkawka GTK GUI | Desktop computer | Main GTK4 window with upper directory tabs, 11 tool result notebooks, progress window, About dialog, and file action buttons. | czkawka_gui/ui/main_window.ui, czkawka_gui/ui/progress.ui, czkawka_gui/ui/about_dialog.ui, czkawka_gui/ui/popover_right_click.ui, czkawka_gui/ui/popover_select.ui, czkawka_gui/ui/popover_sort.ui, czkawka_gui/src/main.rs, czkawka_gui/src/initialize_gui.rs, czkawka_gui/src/compute_results.rs, czkawka_gui/src/connect_things, czkawka_gui/src/gui_structs, czkawka_gui/src/opening_selecting_records.rs | `[{"at": "czkawka_gui/ui/main_window.ui:11", "has": "id=\"window_main\""}, {"at": "czkawka_gui/src/connect_things/connect_button_search.rs:68", "has": "buttons_search_clone.connect_clicked("}]` |  |  |  |  |  |
| Czkawka GTK image comparison window | schermata |  | Czkawka GTK GUI | Desktop computer | GTK4 comparison dialog showing similar image groups for side-by-side inspection and selection. | czkawka_gui/ui/compare_images.ui, czkawka_gui/src/gui_structs/gui_compare_images.rs, czkawka_gui/src/connect_things/connect_button_compare.rs | `[{"at": "czkawka_gui/src/connect_things/connect_button_compare.rs:24", "has": "pub(crate) fn connect_button_compare("}]` |  |  |  |  |  |
| Czkawka GTK settings window | schermata |  | Czkawka GTK GUI | Desktop computer | GTK4 settings window controlling threads, cache options, config save/load/reset, and per-tool cache clearing. | czkawka_gui/ui/settings.ui, czkawka_gui/src/gui_structs/gui_settings.rs, czkawka_gui/src/connect_things/connect_settings.rs, czkawka_gui/src/saving_loading.rs | `[{"at": "czkawka_gui/src/connect_things/connect_settings.rs:58", "has": "button_settings_save_configuration.connect_clicked("}]` |  |  |  |  |  |
| Czkawka GTK config store | filesystem |  | Czkawka GTK GUI | Desktop computer | JSON settings file (czkawka_gui_config.json) stored in the Czkawka configuration folder. | czkawka_gui/src/saving_loading.rs | `[{"at": "czkawka_gui/src/saving_loading.rs:26", "has": "czkawka_gui_config.json"}]` |  |  |  |  |  |
| Cedinia home and results screens | schermata |  | Cedinia Android app | Android device, Desktop computer | Touch-first Slint screens for tool selection, scan progress, result lists, similar image gallery and comparison, disk usage, file actions, and log export. | cedinia/ui/main_window.slint, cedinia/ui/screens/home_screen.slint, cedinia/ui/screens/results_list.slint, cedinia/ui/screens/similar_images_gallery.slint, cedinia/ui/screens/image_compare.slint, cedinia/ui/screens/disk_usage_screen.slint, cedinia/ui/screens/scan_progress.slint, cedinia/src/lib.rs, cedinia/src/bin/cedinia.rs, cedinia/src/app.rs, cedinia/src/scan_runner.rs, cedinia/src/scanners.rs, cedinia/src/file_actions.rs, cedinia/src/compare.rs, cedinia/src/disk_usage, cedinia/src/callbacks/scan.rs, cedinia/src/callbacks/selection.rs, cedinia/src/callbacks/selection_ops.rs, cedinia/src/callbacks/misc.rs, cedinia/src/thumbnail_loader.rs | `[{"at": "cedinia/ui/main_window.slint:20", "has": "export component MainWindow inherits Window"}, {"at": "cedinia/src/callbacks/scan.rs:38", "has": "on_scan_requested("}]` |  |  |  |  |  |
| Cedinia directories and settings screens | schermata |  | Cedinia Android app | Android device, Desktop computer | Screens for managing included/excluded/referenced storage folders, Android storage permissions, language, theme, diagnostic log export, external links, and per-tool settings. | cedinia/ui/screens/directories_screen.slint, cedinia/ui/screens/settings_screen.slint, cedinia/src/callbacks/directories.rs, cedinia/src/callbacks/misc.rs, cedinia/src/settings, cedinia/src/volumes.rs | `[{"at": "cedinia/ui/main_window.slint:82", "has": "SettingsScreen"}, {"at": "cedinia/ui/main_window.slint:87", "has": "DirectoriesScreen"}]` |  |  |  |  |  |
| Cedinia Android JNI bridge | funzionalità |  | Cedinia Android app | Android device | JNI bridge and embedded DEX Java helpers (CediniaFilePicker, CediniaActivity, CediniaPickerFragment) for Android SAF folder selection, MANAGE_EXTERNAL_STORAGE checks, wake lock, notifications, and Gradle AAB packaging. | cedinia/src/file_picker_android.rs, cedinia/java, cedinia/src/notifications.rs, cedinia/android | `[{"at": "cedinia/src/file_picker_android.rs:3", "has": "android_bridge!"}, {"at": "cedinia/java/CediniaFilePicker.java:25", "has": "public class CediniaFilePicker"}]` |  |  |  |  |  |
| Cedinia config and thumbnail store | filesystem |  | Cedinia Android app | Android device, Desktop computer | App-private JSON settings and directory files (cedinia_settings.json, cedinia_dirs.json) and PNG thumbnail cache (img_thumbnails/). | cedinia/src/settings/mod.rs, cedinia/src/thumbnail_loader.rs | `[{"at": "cedinia/src/settings/mod.rs:243", "has": "cedinia_settings.json"}, {"at": "cedinia/src/settings/mod.rs:175", "has": "cedinia_dirs.json"}, {"at": "cedinia/src/thumbnail_loader.rs:57", "has": "img_thumbnails"}]` |  |  |  |  |  |
| CLI command dispatcher | funzionalità |  | CLI | Desktop computer | Clap subcommand parser, Ctrl+C cancellation handler, progress bar renderer, and dispatcher for all 15 tools plus shell completion generation. | czkawka_cli/src/main.rs, czkawka_cli/src/commands.rs, czkawka_cli/src/parsers.rs, czkawka_cli/src/progress.rs | `[{"at": "czkawka_cli/src/commands.rs:63", "has": "pub enum Commands"}, {"at": "czkawka_cli/src/main.rs:83", "has": "match command"}]` |  |  |  |  |  |
| File scanning tools | funzionalità |  | Core scanning engine |  | Parallel filesystem traversal and scanning tools for duplicates, empty folders/files, big files, temporary files, broken files, symlinks, bad extensions/names, and disk usage trees. | czkawka_core/src/tools/duplicate, czkawka_core/src/tools/empty_folder, czkawka_core/src/tools/big_file, czkawka_core/src/tools/empty_files, czkawka_core/src/tools/temporary, czkawka_core/src/tools/invalid_symlinks, czkawka_core/src/tools/broken_files, czkawka_core/src/tools/bad_extensions, czkawka_core/src/tools/bad_names, czkawka_core/src/tools/disk_usage, czkawka_core/src/common/dir_traversal.rs, czkawka_core/src/common/directories.rs | `[{"at": "czkawka_core/src/tools/duplicate/core.rs:60", "has": "DirTraversalBuilder::new()"}, {"at": "czkawka_core/src/tools/disk_usage/traits.rs:63", "has": "fn search("}]` |  |  |  |  |  |
| Media analysis and optimization tools | funzionalità |  | Core scanning engine |  | Perceptual image hashing, audio fingerprinting and tag matching, video similarity, EXIF metadata removal, and FFmpeg-backed video cropping and transcoding. | czkawka_core/src/tools/similar_images, czkawka_core/src/tools/similar_videos, czkawka_core/src/tools/same_music, czkawka_core/src/tools/exif_remover, czkawka_core/src/tools/video_optimizer, czkawka_core/src/common/image.rs, czkawka_core/src/common/audio_fingerprint.rs, czkawka_core/src/common/video_utils.rs, czkawka_core/src/common/ffmpeg_utils.rs, czkawka_core/src/helpers/ffprobe.rs | `[{"at": "czkawka_core/src/tools/similar_videos/traits.rs:51", "has": "ensure_ffmpeg_programs_available("}, {"at": "czkawka_core/src/tools/video_optimizer/core/video_converter.rs:51", "has": "pub fn process_video("}]` |  |  |  |  |  |
| File operations and result export | funzionalità |  | Core scanning engine |  | File and empty-folder removal, OS trash and XDG trash portal support, hardlinking/symlinking, and text/JSON scan report serialization. | czkawka_core/src/common/deletion.rs, czkawka_core/src/common/fs_ops.rs, czkawka_core/src/common/traits.rs | `[{"at": "czkawka_core/src/common/fs_ops.rs:111", "has": "pub fn remove_single_file"}, {"at": "czkawka_core/src/common/traits.rs:107", "has": "fn save_all_in_one("}]` |  |  |  |  |  |
| Scan cache and log store | filesystem |  | Core scanning engine | Desktop computer, Android device | Persistent bincode/JSON scan caches (cache_*.bin, cache_*.json, cleaning_timestamps.json), generated video thumbnails (video_thumbnails/), and rotating log files (*.log) in the OS cache directory. | czkawka_core/src/common/cache.rs, czkawka_core/src/common/cache/cleaning.rs, czkawka_core/src/common/config_cache_path.rs, czkawka_core/src/common/logger.rs | `[{"at": "czkawka_core/src/common/cache.rs:49", "has": "pub fn save_cache_to_file_generalized"}, {"at": "czkawka_core/src/common/logger.rs:40", "has": "format!(\"{app_name}.log\")"}, {"at": "czkawka_core/src/common/video_utils.rs:18", "has": "video_thumbnails"}]` |  |  |  |  |  |
| CI and release workflows | altro |  | Repository automation | Github Actions | GitHub Actions workflows running formatting, Clippy, workspace tests, Krokiet E2E tests, CLI regression tests, cross-platform builds, and GitHub Releases uploads. | .github/workflows | `[{"at": ".github/workflows/linux.yml:259", "has": "linux-tests:"}, {"at": ".github/workflows/android.yml:11", "has": "build-apk:"}]` |  |  |  |  |  |
| Build, translation, and packaging scripts | altro |  | Repository automation |  | Justfile developer commands, Docker/Nix definitions, crates.io publishing scripts, macOS DMG/Flathub packaging scripts, Ollama-backed translation scripts, and performance benchmarks. | justfile, .cargo, misc | `[{"at": "justfile:333", "has": "test:"}, {"at": "misc/cargo/PublishCore.sh:22", "has": "cargo publish"}]` |  |  |  |  |  |
| User | attore | external |  |  | Person using Krokiet, Czkawka GTK GUI, Cedinia, or Czkawka CLI to inspect and clean local files. |  | `[{"at": "krokiet/ui/screens/action_buttons.slint:98", "has": "root.scan_starting(GuiState.active_tab)"}]` | krokiet/ui/main_window.slint:43, czkawka_gui/ui/main_window.ui:11, cedinia/ui/main_window.slint:20, czkawka_cli/src/main.rs:54 |  |  |  |  |
| Developer | attore | external |  |  | Maintainer who develops, tests, translates, and releases Czkawka crates and binaries. |  | `[{"at": "justfile:13", "has": "build_all:"}]` | justfile:13, .github/workflows/linux.yml:4 |  |  |  |  |
| Desktop computer | dispositivo | external |  |  | Linux, Windows, or macOS desktop machine running Krokiet, Czkawka GTK GUI, or Czkawka CLI. |  | `[{"at": "data/io.github.qarmin.krokiet.desktop:1", "has": "[Desktop Entry]"}, {"at": ".github/workflows/mac.yml:20", "has": "macos-latest"}]` | data/io.github.qarmin.krokiet.desktop:1, data/com.github.qarmin.czkawka.desktop:1, .github/workflows/linux.yml:16, .github/workflows/mac.yml:20, .github/workflows/windows.yml:16 |  |  |  |  |
| Android device | dispositivo | external |  |  | Android phone or tablet running Cedinia with shared and app-private storage. |  | `[{"at": "cedinia/Cargo.toml:85", "has": "io.github.qarmin.cedinia"}, {"at": "cedinia/android/app/src/main/AndroidManifest.xml:18", "has": "android.app.NativeActivity"}]` | cedinia/Cargo.toml:84, cedinia/android/app/src/main/AndroidManifest.xml:4 |  |  |  |  |
| User filesystem | filesystem | external |  |  | User-selected local directories, files, OS trash, and exported scan reports or logs on disk. |  | `[{"at": "czkawka_core/src/common/fs_ops.rs:117", "has": "fs::remove_file(&full_path)"}, {"at": "czkawka_core/src/common/traits.rs:69", "has": "File::create(file_name)"}]` | czkawka_core/src/common/dir_traversal.rs:1, czkawka_core/src/common/fs_ops.rs:111, czkawka_core/src/common/traits.rs:63 |  |  |  |  |
| FFmpeg | servizio o API | external |  |  | Optional local ffmpeg and ffprobe command-line programs invoked for video similarity, broken video checks, thumbnails, and video optimization. |  | `[{"at": "czkawka_core/src/common/ffmpeg_utils.rs:47", "has": "program_starts(\"ffmpeg\")"}, {"at": "czkawka_core/src/tools/video_optimizer/core/video_converter.rs:93", "has": "Command::new(\"ffmpeg\")"}]` | czkawka_core/src/common/ffmpeg_utils.rs:47, czkawka_core/src/helpers/ffprobe.rs:48, czkawka_core/src/tools/video_optimizer/core/video_converter.rs:93, czkawka_core/src/tools/video_optimizer/core/video_cropper.rs:440 | ffmpeg | provider | video decoding, probing, thumbnail extraction, cropping, and transcoding | local child process invocation of ffmpeg and ffprobe from PATH |
| Github Actions | servizio o API | external |  |  | Runs quality checks, Rust unit tests, Krokiet E2E tests, CLI regression tests, and release builds for Linux, macOS, Windows, and Android. |  | `[{"at": ".github/workflows/quality.yml:15", "has": "runs-on: ubuntu-26.04"}]` | .github/workflows/quality.yml, .github/workflows/linux.yml, .github/workflows/mac.yml, .github/workflows/windows.yml, .github/workflows/android.yml | github.actions | provider | CI test and cross-platform release runner | workflow definitions triggered on push, pull request, and manual dispatch |
| GitHub | servizio o API | external |  |  | Hosts the repository, Nightly and versioned binary releases, TestFiles.zip for CLI regression tests, and project/sponsor pages opened in the browser. |  | `[{"at": ".github/workflows/linux.yml:175", "has": "softprops/action-gh-release"}, {"at": ".github/workflows/linux.yml:310", "has": "TestFiles.zip"}]` | .github/workflows/linux.yml:175, .github/workflows/linux.yml:310, krokiet/ui/screens/about.slint:186, czkawka_gui/src/connect_things/connect_about_buttons.rs:8, cedinia/ui/screens/settings_screen.slint:665 | github | provider | repository host, binary release distribution, and regression test archive host | release uploads from workflows, wget archive download in tests, and browser links in Krokiet, GTK, and Cedinia UIs |
| crates.io | servizio o API | external |  |  | Registry where czkawka_core, czkawka_cli, and krokiet crates are published. |  | `[{"at": "misc/cargo/PublishCore.sh:22", "has": "cargo publish"}]` | misc/cargo/PublishCore.sh:22, misc/cargo/PublishOther.sh:37, misc/cargo/PublishOther.sh:42 | crates-io | provider | Rust package registry for publishing workspace crates | cargo publish invoked by release scripts |
| Crowdin | servizio o API | external |  |  | Localization platform linked from Krokiet, Czkawka GTK, and Cedinia UIs and fed with packaged Fluent translation archives. |  | `[{"at": "krokiet/ui/screens/about.slint:229", "has": "https://crowdin.com/project/czkawka"}, {"at": "czkawka_gui/src/connect_things/connect_about_buttons.rs:10", "has": "https://crwd.in/czkawka"}, {"at": "cedinia/ui/screens/settings_screen.slint:674", "has": "https://crowdin.com/project/czkawka"}]` | krokiet/ui/screens/about.slint:229, czkawka_gui/src/connect_things/connect_about_buttons.rs:10, cedinia/ui/screens/settings_screen.slint:674, justfile:632 | crowdin | piattaforma di integrazione | community translation platform | browser links from Krokiet, GTK, and Cedinia UIs and zip import/export of Fluent catalogues |
| Ollama | servizio o API | external |  |  | Local inference server invoked during development to translate missing Fluent i18n keys. |  | `[{"at": "misc/ai_translate/translate.py:155", "has": "ollama.chat("}]` | misc/ai_translate/translate.py:155, justfile:618 | ollama | provider | local LLM translation server at development time | Python ollama client called by misc/ai_translate/translate.py |
| Docker Hub | altro | external |  |  | Default registry providing the ubuntu:26.04 base image for misc/docker/Dockerfile. |  | `[{"at": "misc/docker/Dockerfile:1", "has": "FROM ubuntu:26.04"}]` | misc/docker/Dockerfile:1 | docker-hub | provider | base container image registry | base image pull at Docker build time |

## 4. Flows

### Duplicate and file scan in Krokiet

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Krokiet main window, File scanning tools, User filesystem, Scan cache and log store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Krokiet main window | Search button in the Krokiet action bar (or --scan CLI flag at startup) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Krokiet main window | populated result table and summary for the active tool tab |
| state change | Scan cache and log store | updated cache files for subsequent scans |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Krokiet main window | click on Search for the active tool tab | attiva | krokiet/ui/screens/action_buttons.slint:98 | root.scan_starting(GuiState.active_tab) |
| 2 | Krokiet main window | File scanning tools | configured directories, filters, and tool parameters | chiama | krokiet/src/connect_scan/duplicate.rs:38 | tool.search(&sd.stop_flag |
| 3 | User filesystem | File scanning tools | directory entries, file metadata, and file content | legge | czkawka_core/src/tools/duplicate/core.rs:60 | DirTraversalBuilder::new() |
| 4 | Scan cache and log store | File scanning tools | cached file hashes and metadata | legge | czkawka_core/src/tools/duplicate/core.rs:480 | load_and_split_cache_generalized_by_size( |
| 5 | File scanning tools | Scan cache and log store | updated bincode and optional JSON hash cache entries | scrive | czkawka_core/src/tools/duplicate/core.rs:531 | save_cache_to_file_generalized( |
| 6 | File scanning tools | Krokiet main window | grouped scan findings and summary statistics | trasferisce | krokiet/src/connect_scan/duplicate.rs:120 | app.set_duplicate_files_model( |
| 7 | Krokiet main window | User | grouped results list, summary text, and optional completion alert | trasferisce | krokiet/src/connect_scan/duplicate.rs:146 | app.invoke_scan_ended( |

### Selected file cleanup in Krokiet

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Krokiet main window, File operations and result export, User filesystem |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Krokiet main window | Delete or Trash action buttons and confirmation popups |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User filesystem | selected files removed or moved to trash |
| shown value | Krokiet main window | processed items removed from the result model |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Krokiet main window | Delete or Trash confirmation for selected result rows | attiva | krokiet/src/file_actions/connect_delete.rs:16 | on_delete_selected_items( |
| 2 | Krokiet main window | File operations and result export | selected file or empty-folder paths and trash flag | chiama | krokiet/src/file_actions/connect_delete.rs:79 | czkawka_core::common::remove_single_file( |
| 3 | File operations and result export | User filesystem | permanent file deletion or move to OS trash | scrive | czkawka_core/src/common/fs_ops.rs:117 | fs::remove_file(&full_path) |

### Disk usage analysis in Krokiet

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Krokiet disk usage view, File scanning tools, User filesystem |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Krokiet disk usage view | Disk Usage tab scan trigger |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Krokiet disk usage view | rendered treemap, sunburst chart, and file size tree |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Krokiet disk usage view | start of Disk Usage scan | attiva | krokiet/src/connect_scan.rs:144 | ActiveTab::DiskUsage => scan_disk_usage( |
| 2 | Krokiet disk usage view | File scanning tools | included folders and content-detection settings | chiama | krokiet/src/connect_scan/disk_usage.rs:26 | tool.search(&sd.stop_flag |
| 3 | User filesystem | File scanning tools | recursive directory tree and file sizes | legge | czkawka_core/src/tools/disk_usage/traits.rs:63 | fn search( |
| 4 | File scanning tools | Krokiet disk usage view | aggregated directory size tree and summary info | trasferisce | krokiet/src/connect_scan/disk_usage.rs:45 | state.invoke_results_changed() |
| 5 | Krokiet disk usage view | User | interactive treemap, sunburst rings, and directory tree | trasferisce | krokiet/src/connect_scan/disk_usage.rs:62 | app.invoke_scan_ended( |

### Similar image comparison in Krokiet

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Krokiet image comparison overlay, User filesystem |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Krokiet image comparison overlay | Compare button on Similar Images results |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Krokiet image comparison overlay | interactive comparison images and updated selection checkboxes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Krokiet image comparison overlay | open Compare overlay on a similar-images group | attiva | krokiet/src/connect_compare.rs:96 | on_compare_open( |
| 2 | User filesystem | Krokiet image comparison overlay | full-resolution left and right candidate images | legge | krokiet/src/connect_compare.rs:525 | get_dynamic_image_from_path( |
| 3 | Krokiet image comparison overlay | User | side-by-side, split, overlay, or diff image preview | trasferisce | krokiet/src/connect_compare.rs:437 | gui_state.set_compare_left_image( |

### Similar video scan via FFmpeg

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | User, Krokiet main window, Media analysis and optimization tools, User filesystem, FFmpeg, Scan cache and log store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Krokiet main window | Search button on the Similar Videos tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Krokiet main window | grouped similar video results and preview thumbnails |
| state change | Scan cache and log store | video hash cache and video_thumbnails/ previews written |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Krokiet main window | click on Search on the Similar Videos tab | attiva | krokiet/ui/screens/action_buttons.slint:98 | root.scan_starting(GuiState.active_tab) |
| 2 | Krokiet main window | Media analysis and optimization tools | Similar Videos scan directories, similarity threshold, and thumbnail options | chiama | krokiet/src/connect_scan/similar_videos.rs:48 | tool.search(&sd.stop_flag |
| 3 | User filesystem | Media analysis and optimization tools | video file paths and metadata from directory traversal | legge | czkawka_core/src/tools/similar_videos/core.rs:69 | DirTraversalBuilder::new() |
| 4 | Scan cache and log store | Media analysis and optimization tools | cached video hashes and metadata | legge | czkawka_core/src/tools/similar_videos/core.rs:172 | self.load_cache_at_start() |
| 5 | Media analysis and optimization tools | FFmpeg | ffprobe stream metadata queries and ffmpeg frame extraction for thumbnails | chiama | czkawka_core/src/common/video_utils.rs:32 | ffprobe(path) |
| 6 | Media analysis and optimization tools | Scan cache and log store | updated video hash cache and generated video preview thumbnails | scrive | czkawka_core/src/tools/similar_videos/core.rs:292 | generate_thumbnail( |
| 7 | Media analysis and optimization tools | Krokiet main window | grouped similar video findings and thumbnail paths | trasferisce | krokiet/src/connect_scan/similar_videos.rs:97 | app.set_similar_videos_model( |
| 8 | Krokiet main window | User | similar video groups list and summary message | trasferisce | krokiet/src/connect_scan/similar_videos.rs:108 | app.invoke_scan_ended( |

### Video optimization via FFmpeg

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | User, Krokiet main window, Media analysis and optimization tools, User filesystem, FFmpeg |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Krokiet main window | Optimize Video or Crop Video popup confirmation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User filesystem | re-encoded or cropped video files written to disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Krokiet main window | Video Optimizer transcode or crop confirmation | attiva | krokiet/src/file_actions/connect_optimize_video.rs:49 | on_reencode_video_items( |
| 2 | Krokiet main window | Media analysis and optimization tools | selected video paths and codec, quality, or cropping parameters | chiama | krokiet/src/file_actions/connect_optimize_video.rs:284 | video_optimizer::core::process_video( |
| 3 | User filesystem | FFmpeg | source video file input passed to ffmpeg | legge | czkawka_core/src/tools/video_optimizer/core/video_converter.rs:114 | command.arg("-i").arg(video_path) |
| 4 | Media analysis and optimization tools | FFmpeg | ffmpeg transcode, filter, or crop command arguments | chiama | czkawka_core/src/tools/video_optimizer/core/video_converter.rs:93 | Command::new("ffmpeg") |
| 5 | FFmpeg | User filesystem | encoded temporary output video file | scrive | czkawka_core/src/tools/video_optimizer/core/video_converter.rs:157 | .arg(temp_output) |
| 6 | Media analysis and optimization tools | User filesystem | transcoded or cropped output video replacing original file | scrive | czkawka_core/src/tools/video_optimizer/core/video_converter.rs:83 | fs::rename(&temp_output, video_path) |

### File scan and cleanup in Czkawka GTK GUI

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Czkawka GTK main window, File scanning tools, File operations and result export, User filesystem |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Czkawka GTK main window | Search and Delete buttons in the GTK4 main window |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Czkawka GTK main window | scan results populated in the GTK TreeView |
| state change | User filesystem | selected files removed or moved to trash |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Czkawka GTK main window | click on Search and Delete buttons | attiva | czkawka_gui/src/connect_things/connect_button_search.rs:68 | buttons_search_clone.connect_clicked( |
| 2 | Czkawka GTK main window | File scanning tools | active notebook tab scan settings | chiama | czkawka_gui/src/connect_things/connect_button_search.rs:277 | tool.search(&stop_flag |
| 3 | User filesystem | File scanning tools | directories and files to inspect | legge | czkawka_core/src/tools/duplicate/core.rs:60 | DirTraversalBuilder::new() |
| 4 | File scanning tools | Czkawka GTK main window | tool findings sent over crossbeam channel | trasferisce | czkawka_gui/src/compute_results.rs:130 | compute_duplicate_finder( |
| 5 | Czkawka GTK main window | File operations and result export | selected file paths to remove or trash | chiama | czkawka_gui/src/connect_things/connect_button_delete.rs:265 | remove_single_file(&path, use_trash) |
| 6 | File operations and result export | User filesystem | file or empty-folder deletion | scrive | czkawka_core/src/common/fs_ops.rs:117 | fs::remove_file(&full_path) |

### Similar image comparison in Czkawka GTK GUI

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Czkawka GTK image comparison window, User filesystem |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Czkawka GTK image comparison window | Compare button in GTK Similar Images tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Czkawka GTK image comparison window | side-by-side similar image previews |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Czkawka GTK image comparison window | click Compare button on Similar Images tab | attiva | czkawka_gui/src/connect_things/connect_button_compare.rs:51 | button_compare.connect_clicked( |
| 2 | User filesystem | Czkawka GTK image comparison window | candidate similar image files from disk | legge | czkawka_gui/src/connect_things/connect_button_compare.rs:390 | get_dynamic_image_from_path( |
| 3 | Czkawka GTK image comparison window | User | side-by-side image comparison dialog | trasferisce | czkawka_gui/src/connect_things/connect_button_compare.rs:87 | window_compare.set_visible(true) |

### Directory selection via Android SAF in Cedinia

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Cedinia directories and settings screens, Cedinia Android JNI bridge, Cedinia config and thumbnail store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Cedinia directories and settings screens | Pick directory button on Cedinia Directories screen |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cedinia config and thumbnail store | cedinia_dirs.json updated with picked folder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Cedinia directories and settings screens | tap Add included or excluded directory | attiva | cedinia/src/callbacks/directories.rs:22 | on_pick_include_dir( |
| 2 | Cedinia directories and settings screens | Cedinia Android JNI bridge | Android Storage Access Framework folder picker request | chiama | cedinia/src/callbacks/directories.rs:38 | launch_pick_directory(true |
| 3 | Cedinia Android JNI bridge | Cedinia directories and settings screens | selected folder path returned via JNI callback | trasferisce | cedinia/src/app.rs:38 | pub fn on_directory_picked( |
| 4 | Cedinia directories and settings screens | Cedinia config and thumbnail store | updated included and excluded directory lists | scrive | cedinia/src/app.rs:54 | crate::settings::save_dirs( |

### File scan and cleanup in Cedinia

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Cedinia home and results screens, File scanning tools, User filesystem, Cedinia config and thumbnail store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Cedinia home and results screens | Scan and Delete buttons in Cedinia |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Cedinia home and results screens | grouped results and image thumbnails |
| state change | Cedinia config and thumbnail store | cached PNG thumbnails written to img_thumbnails/ |
| state change | User filesystem | selected files deleted (permanently on Android, trash on desktop) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Cedinia home and results screens | tap Scan FAB for active tool | attiva | cedinia/src/callbacks/scan.rs:38 | on_scan_requested( |
| 2 | Cedinia home and results screens | File scanning tools | scan request and common filters on worker thread | chiama | cedinia/src/scanners.rs:76 | tool.search(stop, Some(&ptx)) |
| 3 | User filesystem | File scanning tools | device storage files and directories | legge | czkawka_core/src/tools/duplicate/core.rs:60 | DirTraversalBuilder::new() |
| 4 | File scanning tools | Cedinia home and results screens | formatted result items and progress events | trasferisce | cedinia/src/app.rs:117 | ScanResult::DuplicateFiles(items) |
| 5 | Cedinia home and results screens | Cedinia config and thumbnail store | cached PNG thumbnails for similar image gallery | scrive | cedinia/src/thumbnail_loader.rs:161 | try_write_png_cache( |
| 6 | Cedinia home and results screens | User filesystem | deletion of user-checked files | scrive | cedinia/src/file_actions.rs:21 | std::fs::remove_file(path) |

### Command-line scan and report output

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, CLI command dispatcher, File scanning tools, File operations and result export, User filesystem |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI command dispatcher | czkawka_cli <subcommand> invocation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User filesystem | optional text/JSON result files created and optional matched files deleted or fixed |
| returned value | CLI command dispatcher | exit code 0 when no items found or 11 when items found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | CLI command dispatcher | czkawka_cli subcommand and arguments | attiva | czkawka_cli/src/main.rs:60 | Args::parse().command |
| 2 | CLI command dispatcher | File scanning tools | parsed tool parameters and directory filters | chiama | czkawka_cli/src/main.rs:161 | tool.search(stop_flag |
| 3 | User filesystem | File scanning tools | scanned directories and files | legge | czkawka_core/src/tools/duplicate/core.rs:60 | DirTraversalBuilder::new() |
| 4 | CLI command dispatcher | File operations and result export | text/JSON export paths and optional delete flags | chiama | czkawka_cli/src/main.rs:653 | component.print_results_to_file(file_name) |
| 5 | File operations and result export | User filesystem | written text/JSON report files and optional file deletions | scrive | czkawka_core/src/common/traits.rs:69 | File::create(file_name) |
| 6 | CLI command dispatcher | User | printed results on stdout and exit status (0 or 11) | trasferisce | czkawka_cli/src/main.rs:118 | println!("{}", cli_output.output) |

### Result export in Krokiet

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Krokiet main window, File operations and result export, User filesystem |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Krokiet main window | Save button in Krokiet action bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User filesystem | results_*.txt, *_pretty.json, and *_compact.json written to chosen directory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Krokiet main window | click Save results and pick destination directory | attiva | krokiet/src/connect_save.rs:12 | on_save_results( |
| 2 | Krokiet main window | File operations and result export | active tool result state and destination folder | chiama | krokiet/src/shared_models.rs:69 | save_all_in_one(cd |
| 3 | File operations and result export | User filesystem | pretty JSON, compact JSON, and plain text report files | scrive | czkawka_core/src/common/traits.rs:107 | fn save_all_in_one( |

### Result export in Czkawka GTK GUI

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Czkawka GTK main window, File operations and result export, User filesystem |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Czkawka GTK main window | Save button in GTK main window |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User filesystem | results_*.txt and JSON files written to working or desktop directory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Czkawka GTK main window | click Save button in GTK bottom bar | attiva | czkawka_gui/src/connect_things/connect_button_save.rs:20 | buttons_save.connect_clicked( |
| 2 | Czkawka GTK main window | File operations and result export | current tab findings and output directory path | chiama | czkawka_gui/src/connect_things/connect_button_save.rs:33 | save_all_in_one(&current_path) |
| 3 | File operations and result export | User filesystem | text, compact JSON, and pretty JSON result files | scrive | czkawka_core/src/common/traits.rs:107 | fn save_all_in_one( |

### Settings preset persistence in Krokiet

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Krokiet settings screen, Krokiet config store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Krokiet settings screen | initial settings load at startup and save on exit |
| controllo dell'interfaccia | Krokiet settings screen | Save/Load/Switch Preset buttons in Krokiet settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Krokiet config store | config_general.json and config_preset_N.json updated on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Krokiet config store | Krokiet settings screen | general settings and selected preset JSON | legge | krokiet/src/settings/mod.rs:122 | load_data_from_file::<BasicSettings> |
| 2 | User | Krokiet settings screen | settings edits, preset switch, or Save preset click | attiva | krokiet/ui/screens/settings_list.slint:803 | Callabler.save_current_preset() |
| 3 | Krokiet settings screen | Krokiet config store | serialized BasicSettings and SettingsCustom JSON | scrive | krokiet/src/settings/mod.rs:247 | std::fs::write(&config_file, serialized) |

### Configuration persistence in Czkawka GTK GUI

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Czkawka GTK settings window, Czkawka GTK config store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Czkawka GTK settings window | load_configuration at startup and save_configuration on exit |
| controllo dell'interfaccia | Czkawka GTK settings window | Save and Load configuration buttons in GTK Settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Czkawka GTK config store | czkawka_gui_config.json written to Czkawka config directory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Czkawka GTK config store | Czkawka GTK settings window | saved GTK configuration JSON | legge | czkawka_gui/src/saving_loading.rs:113 | std::fs::read_to_string(&json_file) |
| 2 | User | Czkawka GTK settings window | click Save configuration or close window | attiva | czkawka_gui/src/connect_things/connect_settings.rs:58 | button_settings_save_configuration.connect_clicked( |
| 3 | Czkawka GTK settings window | Czkawka GTK config store | serialized SettingsJson configuration | scrive | czkawka_gui/src/saving_loading.rs:159 | std::fs::write(&json_file, json_string) |

### Settings and directory persistence in Cedinia

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Cedinia directories and settings screens, Cedinia config and thumbnail store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Cedinia directories and settings screens | settings and directory load on launch and save on exit |
| controllo dell'interfaccia | Cedinia directories and settings screens | settings toggle or directory edits invoking save_settings_now |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cedinia config and thumbnail store | cedinia_settings.json and cedinia_dirs.json updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cedinia config and thumbnail store | Cedinia directories and settings screens | saved cedinia_settings.json and cedinia_dirs.json | legge | cedinia/src/settings/mod.rs:257 | std::fs::read_to_string(&path) |
| 2 | User | Cedinia directories and settings screens | settings or directory list changes | attiva | cedinia/src/callbacks/misc.rs:400 | on_save_settings_now( |
| 3 | Cedinia directories and settings screens | Cedinia config and thumbnail store | serialized CediniaSettings and DirConfig JSON | scrive | cedinia/src/settings/mod.rs:290 | std::fs::write(&path, json) |

### Diagnostic log export in Cedinia

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, tecnico |
| nodes | User, Cedinia directories and settings screens, Scan cache and log store, User filesystem |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Cedinia directories and settings screens | Export Logs button on Cedinia Settings screen |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User filesystem | cedinia.log and cedinia-logcat.txt written to export folder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Cedinia directories and settings screens | tap Export Logs on Settings screen | attiva | cedinia/ui/screens/settings_screen.slint:860 | AppState.export_logs() |
| 2 | Scan cache and log store | Cedinia directories and settings screens | cedinia.log file from app cache folder | legge | cedinia/src/callbacks/misc.rs:294 | std::fs::copy(&f, dest.join(name)) |
| 3 | Cedinia directories and settings screens | User filesystem | exported application log and Android logcat dump | scrive | cedinia/src/callbacks/misc.rs:277 | std::fs::write(dest, &output.stdout) |

### External documentation and translation links

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Krokiet main window, Czkawka GTK main window, Cedinia directories and settings screens, GitHub, Crowdin |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Krokiet main window | About screen and Other Apps popup links |
| controllo dell'interfaccia | Czkawka GTK main window | GTK About dialog links |
| controllo dell'interfaccia | Cedinia directories and settings screens | Settings screen project and translation links |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | GitHub | GitHub project or sponsor page opened in external browser |
| shown value | Crowdin | Crowdin translation page opened in external browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Krokiet main window | click Repository, Instruction, Sponsor, Other Apps, or Translation button in Krokiet About screen | attiva | krokiet/ui/screens/about.slint:186 | Callabler.open_link("https://github.com/qarmin/czkawka") |
| 2 | Krokiet main window | GitHub | repository, instructions, companion app, or sponsor URL opened in browser | chiama | krokiet/src/connect_open.rs:28 | on_open_link(move \|link\| match open::that_detached( |
| 3 | Krokiet main window | Crowdin | Crowdin translation project URL opened in browser | chiama | krokiet/ui/screens/about.slint:229 | Callabler.open_link("https://crowdin.com/project/czkawka") |
| 4 | User | Czkawka GTK main window | click Repository, Sponsor, Instruction, or Translation button in GTK About dialog | attiva | czkawka_gui/src/connect_things/connect_about_buttons.rs:16 | open::that(SPONSOR_SITE) |
| 5 | Czkawka GTK main window | GitHub | repository, instructions, releases, or sponsor URL opened in browser | chiama | czkawka_gui/src/connect_things/connect_about_buttons.rs:37 | open::that(REPOSITORY_SITE) |
| 6 | Czkawka GTK main window | Crowdin | translation project URL opened in browser | chiama | czkawka_gui/src/connect_things/connect_about_buttons.rs:44 | open::that(TRANSLATION_SITE) |
| 7 | User | Cedinia directories and settings screens | tap Repository, Translations, or Donate link in Cedinia Settings screen | attiva | cedinia/ui/screens/settings_screen.slint:665 | AppState.open_url("https://github.com/qarmin/czkawka") |
| 8 | Cedinia directories and settings screens | GitHub | repository or sponsor URL opened via Android Intent or xdg-open | chiama | cedinia/src/callbacks/misc.rs:370 | Command::new("xdg-open") |
| 9 | Cedinia directories and settings screens | Crowdin | Crowdin translation URL opened via Android Intent or xdg-open | chiama | cedinia/ui/screens/settings_screen.slint:674 | AppState.open_url("https://crowdin.com/project/czkawka") |

### Manual cache cleaning in Krokiet

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, funzionale |
| nodes | User, Krokiet settings screen, Scan cache and log store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Krokiet settings screen | Clean cache popup action |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Scan cache and log store | stale cache entries removed and disk footprint reduced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Krokiet settings screen | click Start Cache Cleaning in settings popup | attiva | krokiet/src/connect_clean_cache.rs:18 | on_start_cache_cleaning( |
| 2 | Scan cache and log store | Krokiet settings screen | existing bincode (.bin) cache files and cleaning progress statistics | legge | czkawka_core/src/common/cache/cleaning.rs:311 | fs::File::open(cache_path) |
| 3 | Krokiet settings screen | Scan cache and log store | pruned bincode (.bin) cache files and updated cleaning_timestamps.json | scrive | czkawka_core/src/common/cache/cleaning.rs:373 | fs::rename(&tmp_file_path, cache_path) |

### Startup purge of outdated video thumbnails

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Krokiet main window, Scan cache and log store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Krokiet main window | clear_outdated_video_thumbnails background thread spawned at startup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Scan cache and log store | expired files deleted from video_thumbnails/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scan cache and log store | Krokiet main window | video thumbnail file metadata and age | legge | krokiet/src/clear_outdated_video_thumbnails.rs:27 | fs::read_dir(&thumbnails_dir) |
| 2 | Krokiet main window | Scan cache and log store | deletion of video thumbnails older than 7 days | scrive | krokiet/src/clear_outdated_video_thumbnails.rs:73 | fs::remove_file(&file) |

### Continuous integration testing and release publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI and release workflows, Krokiet E2E tests, Krokiet main window, CLI regression tester, CLI command dispatcher, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release workflows | push/pull_request to master/main or manual workflow_dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | workflow check status updated and Nightly release assets published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | git push, pull request, or workflow_dispatch | attiva | .github/workflows/linux.yml:4 | push: |
| 2 | Github Actions | CI and release workflows | CI job execution on ubuntu-26.04 and macos-latest runners | chiama | .github/workflows/linux.yml:16 | runs-on: ubuntu-26.04 |
| 3 | CI and release workflows | Krokiet E2E tests | invocation against built krokiet binary under Xvfb | chiama | .github/workflows/linux.yml:281 | cd e2e && cargo run --release |
| 4 | Krokiet E2E tests | Krokiet main window | window, renderer, and CLI scan scenarios | chiama | e2e/src/krokiet.rs:34 | Command::new(launch.binary) |
| 5 | GitHub | CI and release workflows | TestFiles.zip regression test archive | legge | .github/workflows/linux.yml:310 | TestFiles.zip |
| 6 | CI and release workflows | CLI regression tester | invocation against built czkawka_cli binary | chiama | .github/workflows/linux.yml:315 | ci_tester/target/release/ci_tester |
| 7 | CLI regression tester | CLI command dispatcher | standard and advanced CLI test invocations | chiama | ci_tester/src/main.rs:205 | Command::new(str_command[0]) |
| 8 | CI and release workflows | GitHub | Nightly Linux, macOS DMG, Windows, and Android APK release assets | scrive | .github/workflows/linux.yml:175 | softprops/action-gh-release |

### Crate publishing and translation tooling

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build, translation, and packaging scripts, crates.io, Ollama, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build, translation, and packaging scripts | developer scripts in misc/ and justfile recipes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | crates.io | crate versions published to crates.io |
| state change | Build, translation, and packaging scripts | updated Fluent translation catalogues in i18n/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build, translation, and packaging scripts | manual publish, translation, or Docker build invocation | attiva | justfile:621 | translate: |
| 2 | Build, translation, and packaging scripts | crates.io | packaged czkawka_core, czkawka_cli, and krokiet crates | scrive | misc/cargo/PublishCore.sh:22 | cargo publish |
| 3 | Build, translation, and packaging scripts | Ollama | untranslated Fluent i18n strings sent to local LLM | chiama | misc/ai_translate/translate.py:155 | ollama.chat( |
| 4 | Build, translation, and packaging scripts | Docker Hub | ubuntu:26.04 base image pull | usa | misc/docker/Dockerfile:1 | FROM ubuntu:26.04 |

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
| cargo-crate | czkawka_core | czkawka_core/Cargo.toml |
| cargo-crate | czkawka_cli | czkawka_cli/Cargo.toml |
| cargo-crate | czkawka_gui | czkawka_gui/Cargo.toml |
| cargo-crate | krokiet | krokiet/Cargo.toml |
| cargo-crate | cedinia | cedinia/Cargo.toml |
| cargo-crate | ci_tester | ci_tester/Cargo.toml |
| cargo-crate | e2e | e2e/Cargo.toml |
| cargo-crate | misc/add_icon_exe | misc/add_icon_exe/Cargo.toml |
| cargo-crate | misc/test_compilation_speed_size | misc/test_compilation_speed_size/Cargo.toml |
| cargo-crate | misc/test_image_perf | misc/test_image_perf/Cargo.toml |
| cargo-crate | misc/test_read_perf | misc/test_read_perf/Cargo.toml |
| gradle-project | cedinia/android | cedinia/android/build.gradle.kts |
| gradle-project | cedinia/android/app | cedinia/android/app/build.gradle.kts |
| python-project | misc | misc/pyproject.toml |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| czkawka_core | library | czkawka_core | cargo | czkawka_core/Cargo.toml | Cargo.lock | rust, fluent | `[{"tool": "rust", "version": "1.94.1", "declared_in": "czkawka_core/Cargo.toml:6"}]` | rust, cargo, rayon, crossbeam-channel, serde, bincode, serde-json, image, image-hasher, fast-image-resize, rawler, jxl-oxide, imgalifier-heif, imgalifier-avif, symphonia, rusty-chromaprint, lofty, blake3, xxhash-rust, similario-core, little-exif, zip, lopdf, sevenz-rust2, usvg, infer, mime-guess, i18n-embed, fluent, trash, ashpd, criterion, ffmpeg, ffprobe | no | Core of Czkawka: the scanning engine for duplicates, similar media and broken or useless files shared by every front end. |
| czkawka_cli | cli | czkawka_cli | cargo | czkawka_cli/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.94.1", "declared_in": "czkawka_cli/Cargo.toml:6"}]` | rust, cargo, clap, clap-complete, indicatif, crossbeam-channel, ctrlc | yes | Command-line front end of Czkawka. |
| czkawka_gui | desktop | czkawka_gui | cargo | czkawka_gui/Cargo.toml | Cargo.lock | rust, xml, fluent | `[{"tool": "rust", "version": "1.94.1", "declared_in": "czkawka_gui/Cargo.toml:6"}]` | rust, cargo, gtk4, gdk4, glib, cambalache, rayon, crossbeam-channel, serde, serde-json, image, resvg, i18n-embed, fluent, open, winapi | yes | GTK 4 desktop front end of Czkawka. |
| krokiet | desktop | krokiet | cargo | krokiet/Cargo.toml | Cargo.lock | rust, slint, fluent | `[{"tool": "rust", "version": "1.94.1", "declared_in": "krokiet/Cargo.toml:6"}]` | rust, cargo, slint, slint-build, winit, femtovg, wgpu, vello, fontique, rfd, rodio, notify-rust, arboard, rayon, crossbeam-channel, serde, serde-json, image, i18n-embed, fluent, open | yes | Slint desktop front end of Czkawka Core. |
| cedinia | android | cedinia | cargo | cedinia/Cargo.toml | Cargo.lock | rust, slint, java, xml, fluent | `[{"tool": "rust", "version": "1.94.1", "declared_in": "cedinia/Cargo.toml:6"}, {"tool": "java", "version": "17", "declared_in": ".github/workflows/android.yml:33"}]` | rust, cargo, cargo-apk, slint, slint-build, winit, femtovg, java, android, android-activity, jni-high, android-build, android-logger, rfd, trash, notify-rust, crossbeam-channel, serde, serde-json, image, xxhash-rust, i18n-embed, fluent | yes | Touch-friendly Android front end of Czkawka Core, written with Slint. |
| ci_tester | cli | ci_tester | cargo | ci_tester/Cargo.toml |  | rust |  | rust, cargo, rayon, zip, handsome-logger | yes | Regression test runner that drives a compiled czkawka_cli binary over a set of test files. |
| e2e | cli | e2e | cargo | e2e/Cargo.toml |  | rust |  | rust, cargo, x11rb, xvfb, imagemagick | yes | End-to-end test runner that drives a compiled Krokiet binary under Xvfb and X11. |
| add_icon_exe |  | misc/add_icon_exe | cargo | misc/add_icon_exe/Cargo.toml |  |  |  | rust, cargo, editpe | no | Manifest of a small helper to embed a PNG icon into a Windows executable with editpe; the checkout holds no source for it. |
| test_compilation_speed_size | cli | misc/test_compilation_speed_size | cargo | misc/test_compilation_speed_size/Cargo.toml |  | rust, python |  | rust, cargo, plotters, serde, serde-json, walkdir, strum, python, pandas, matplotlib | yes | Developer tool that measures the compilation time and binary size of a Rust project under different configurations. |
| test_image_perf | cli | misc/test_image_perf | cargo | misc/test_image_perf/Cargo.toml |  | rust |  | rust, cargo, image-hasher, rayon, walkdir, strum | yes | Developer benchmark of image decoding, resizing and hashing over a folder of images. |
| test_read_perf | cli | misc/test_read_perf | cargo | misc/test_read_perf/Cargo.toml |  | rust |  | rust, cargo, rayon, walkdir, strum | yes | Developer benchmark of file read throughput with different buffer strategies. |
| : |  | cedinia/android | gradle | cedinia/android/build.gradle.kts |  | kotlin, shell | `[{"tool": "java", "version": "17", "declared_in": ".github/workflows/android.yml:33"}]` | gradle, android-gradle-plugin, kotlin | no | Root Gradle build of the Android packaging of Cedinia: it only declares the Android Gradle Plugin and includes :app. |
| :app |  | cedinia/android/app | gradle | cedinia/android/app/build.gradle.kts |  | kotlin, xml | `[{"tool": "java", "version": "17", "declared_in": ".github/workflows/android.yml:33"}]` | gradle, android, android-gradle-plugin, kotlin | no | Gradle packaging module that wraps the prebuilt libcedinia.so into an Android App Bundle. |
| test | cli | misc | uv | misc/pyproject.toml |  | python, shell, batchfile, nix, dockerfile | `[{"tool": "python", "version": "==3.13.*", "declared_in": "misc/pyproject.toml:4"}]` | python, uv, ruff, mypy, ty, fluent, ollama, fonttools, nix, docker, flatpak, bash | yes | Python maintenance scripts of the repository: checks, version bump, licence list, icons and AI-assisted translation. |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| path dependency | czkawka_cli | czkawka_core | czkawka_cli/Cargo.toml:16 |
| path dependency | czkawka_gui | czkawka_core | czkawka_gui/Cargo.toml:33 |
| path dependency | krokiet | czkawka_core | krokiet/Cargo.toml:13 |
| path dependency | cedinia | czkawka_core | cedinia/Cargo.toml:19 |
| path dependency | test_image_perf | czkawka_core | misc/test_image_perf/Cargo.toml:7 |
| path dependency | test_read_perf | czkawka_core | misc/test_read_perf/Cargo.toml:7 |
| subprocess test target | ci_tester | czkawka_cli | ci_tester/src/main.rs:205 |
| subprocess test target | e2e | krokiet | e2e/src/krokiet.rs:34 |
| prebuilt cdylib packaging (libcedinia.so) | :app | cedinia | cedinia/android/app/build.gradle.kts:6 |

## 8. External services and projects

| type | declared_in | registry | used_by |
| --- | --- | --- | --- |
| servizio o API | czkawka_core/src/common/ffmpeg_utils.rs:47, czkawka_core/src/helpers/ffprobe.rs:48 | ffmpeg | czkawka_core/src/common/ffmpeg_utils.rs::check_ffmpeg_availability, czkawka_core/src/common/video_utils.rs::VideoMetadata, czkawka_core/src/common/video_utils.rs::generate_thumbnail, czkawka_core/src/tools/broken_files/core.rs:319, czkawka_core/src/tools/video_optimizer/core/video_converter.rs::process_video, czkawka_core/src/tools/video_optimizer/core/video_cropper.rs::fix_video_crop |
| servizio o API | .github/workflows/quality.yml:1, .github/workflows/linux.yml:1, .github/workflows/mac.yml:1, .github/workflows/windows.yml:1, .github/workflows/android.yml:1 | github.actions |  |
| servizio o API | .github/workflows/linux.yml:175, .github/workflows/linux.yml:310, krokiet/ui/screens/about.slint:186, czkawka_gui/src/connect_things/connect_about_buttons.rs:8, cedinia/ui/screens/settings_screen.slint:665 | github | czkawka_gui/src/connect_things/connect_about_buttons.rs::connect_about_buttons, czkawka_gui/src/connect_things/connect_other_apps_dialog.rs:96, krokiet/src/connect_open.rs::connect_open_items, cedinia/src/callbacks/misc.rs::wire_open_url |
| servizio o API | misc/cargo/PublishCore.sh:22, misc/cargo/PublishOther.sh:37 | crates-io | misc/cargo/PublishCore.sh, misc/cargo/PublishOther.sh |
| servizio o API | krokiet/ui/screens/about.slint:229, czkawka_gui/src/connect_things/connect_about_buttons.rs:10, cedinia/ui/screens/settings_screen.slint:674, justfile:632 | crowdin | krokiet/src/connect_open.rs::connect_open_items, czkawka_gui/src/connect_things/connect_about_buttons.rs::connect_about_buttons, cedinia/src/callbacks/misc.rs::wire_open_url |
| servizio o API | misc/pyproject.toml:11, misc/ai_translate/translate.py:150 | ollama | misc/ai_translate/translate.py:155 |
| altro | misc/docker/Dockerfile:1 | docker-hub | misc/docker/Dockerfile |

## 9. Entry points

### route

None.

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| krokiet | krokiet/src/main.rs::main | krokiet/src/main.rs:110 | Slint desktop GUI executable |
| czkawka_gui | czkawka_gui/src/main.rs::main | czkawka_gui/src/main.rs:75 | GTK4 desktop GUI executable |
| czkawka_cli | czkawka_cli/src/main.rs::main | czkawka_cli/src/main.rs:54 | Clap CLI executable |
| cedinia | cedinia/src/lib.rs::android_main | cedinia/src/lib.rs:50 | Android NativeActivity cdylib entry point |
| cedinia | cedinia/src/bin/cedinia.rs::main | cedinia/src/bin/cedinia.rs:1 | Desktop development binary wrapper calling cedinia::run_app |
| e2e | e2e/src/main.rs::main | e2e/src/main.rs:17 | Krokiet Xvfb E2E test harness |
| ci_tester | ci_tester/src/main.rs::main | ci_tester/src/main.rs:41 | czkawka_cli regression test harness |
| test_compilation_speed_size | misc/test_compilation_speed_size/src/main.rs::main | misc/test_compilation_speed_size/src/main.rs:18 | Compilation speed and binary size benchmark runner |
| test_image_perf | misc/test_image_perf/src/main.rs::main | misc/test_image_perf/src/main.rs:79 | Image hashing performance benchmark |
| test_read_perf | misc/test_read_perf/src/main.rs::main | misc/test_read_perf/src/main.rs:33 | File reading performance benchmark |
| czkawka_core | czkawka_core/build.rs::main | czkawka_core/build.rs:1 | Cargo build script emitting rustc/git/libc env variables |
| czkawka_cli | czkawka_cli/build.rs::main | czkawka_cli/build.rs:1 | Cargo build script emitting git commit/date env variables |
| krokiet | krokiet/build.rs::main | krokiet/build.rs:3 | Cargo build script compiling krokiet/ui/main_window.slint via slint-build |
| cedinia | cedinia/build.rs::main | cedinia/build.rs:4 | Cargo build script compiling cedinia/ui/main_window.slint and Android Java DEX |

### command

| module | what | handler | at |
| --- | --- | --- | --- |
| czkawka_cli | czkawka_cli dup | czkawka_cli/src/main.rs::duplicates | czkawka_cli/src/commands.rs:65 |
| czkawka_cli | czkawka_cli empty-folders | czkawka_cli/src/main.rs::empty_folders | czkawka_cli/src/commands.rs:71 |
| czkawka_cli | czkawka_cli big | czkawka_cli/src/main.rs::biggest_files | czkawka_cli/src/commands.rs:77 |
| czkawka_cli | czkawka_cli disk-usage | czkawka_cli/src/main.rs::disk_usage | czkawka_cli/src/commands.rs:83 |
| czkawka_cli | czkawka_cli empty-files | czkawka_cli/src/main.rs::empty_files | czkawka_cli/src/commands.rs:89 |
| czkawka_cli | czkawka_cli temp | czkawka_cli/src/main.rs::temporary | czkawka_cli/src/commands.rs:95 |
| czkawka_cli | czkawka_cli image | czkawka_cli/src/main.rs::similar_images | czkawka_cli/src/commands.rs:101 |
| czkawka_cli | czkawka_cli music | czkawka_cli/src/main.rs::same_music | czkawka_cli/src/commands.rs:106 |
| czkawka_cli | czkawka_cli symlinks | czkawka_cli/src/main.rs::invalid_symlinks | czkawka_cli/src/commands.rs:109 |
| czkawka_cli | czkawka_cli broken | czkawka_cli/src/main.rs::broken_files | czkawka_cli/src/commands.rs:115 |
| czkawka_cli | czkawka_cli video | czkawka_cli/src/main.rs::similar_videos | czkawka_cli/src/commands.rs:120 |
| czkawka_cli | czkawka_cli ext | czkawka_cli/src/main.rs::bad_extensions | czkawka_cli/src/commands.rs:123 |
| czkawka_cli | czkawka_cli bad-names | czkawka_cli/src/main.rs::bad_names | czkawka_cli/src/commands.rs:129 |
| czkawka_cli | czkawka_cli video-optimizer | czkawka_cli/src/main.rs::video_optimizer | czkawka_cli/src/commands.rs:135 |
| czkawka_cli | czkawka_cli exif-remover | czkawka_cli/src/main.rs::exif_remover | czkawka_cli/src/commands.rs:141 |
| czkawka_cli | czkawka_cli completions | czkawka_cli/src/main.rs::main | czkawka_cli/src/commands.rs:146 |
| czkawka_core | GUI startup CLI flags (-e, -r, -t, -p, -s, -x, --cache, --config) | czkawka_core/src/common/basic_gui_cli.rs::process_cli_args | czkawka_core/src/common/basic_gui_cli.rs:53 |

### screen

| module | title | template | at |
| --- | --- | --- | --- |
| krokiet | Krokiet main window | krokiet/ui/main_window.slint | krokiet/ui/main_window.slint:43 |
| krokiet | Krokiet disk usage view | krokiet/ui/screens/disk_usage.slint | krokiet/ui/main_window.slint:151 |
| krokiet | Krokiet image comparison overlay | krokiet/ui/screens/image_compare.slint | krokiet/ui/main_window.slint:38 |
| krokiet | Krokiet settings screen | krokiet/ui/screens/settings_list.slint | krokiet/ui/screens/settings_list.slint:1 |
| czkawka_gui | Czkawka GTK main window | czkawka_gui/ui/main_window.ui | czkawka_gui/ui/main_window.ui:11 |
| czkawka_gui | Czkawka GTK image comparison window | czkawka_gui/ui/compare_images.ui | czkawka_gui/ui/compare_images.ui:1 |
| czkawka_gui | Czkawka GTK settings window | czkawka_gui/ui/settings.ui | czkawka_gui/ui/settings.ui:1 |
| cedinia | Cedinia main window and screens | cedinia/ui/main_window.slint | cedinia/ui/main_window.slint:20 |
| cedinia | Cedinia directories screen | cedinia/ui/screens/directories_screen.slint | cedinia/ui/main_window.slint:87 |
| cedinia | Cedinia settings screen | cedinia/ui/screens/settings_screen.slint | cedinia/ui/main_window.slint:82 |

### action

| module | label | in | at | handler |
| --- | --- | --- | --- | --- |
| krokiet | Start scan | krokiet/ui/screens/action_buttons.slint | krokiet/ui/screens/action_buttons.slint:98 | krokiet/src/connect_scan.rs::connect_scan_button |
| krokiet | Stop scan | krokiet/ui/main_window.slint | krokiet/ui/main_window.slint:46 | krokiet/src/connect_stop.rs::connect_stop_button |
| krokiet | Delete / Trash selected | krokiet/ui/screens/action_buttons.slint | krokiet/ui/screens/action_buttons.slint:150 | krokiet/src/file_actions/connect_delete.rs::connect_delete_button |
| krokiet | Move selected | krokiet/ui/screens/action_buttons.slint | krokiet/ui/screens/action_buttons.slint:138 | krokiet/src/file_actions/connect_move.rs::connect_move |
| krokiet | Rename bad extensions / names | krokiet/ui/screens/action_buttons.slint | krokiet/ui/screens/action_buttons.slint:197 | krokiet/src/file_actions/connect_rename.rs::connect_rename |
| krokiet | Hardlink / Symlink selected | krokiet/ui/screens/action_buttons.slint | krokiet/ui/screens/action_buttons.slint:252 | krokiet/src/file_actions/connect_hardlink.rs::connect_hardlink |
| krokiet | Optimize / Crop videos | krokiet/ui/screens/action_buttons.slint | krokiet/ui/screens/action_buttons.slint:219 | krokiet/src/file_actions/connect_optimize_video.rs::connect_optimize_video |
| krokiet | Clean EXIF metadata | krokiet/ui/screens/action_buttons.slint | krokiet/ui/screens/action_buttons.slint:230 | krokiet/src/file_actions/connect_clean_exif.rs::connect_clean |
| krokiet | Save results | krokiet/ui/screens/action_buttons.slint | krokiet/ui/screens/action_buttons.slint:174 | krokiet/src/connect_save.rs::connect_save |
| krokiet | Compare similar images | krokiet/src/connect_compare.rs | krokiet/src/connect_compare.rs:96 | krokiet/src/connect_compare.rs::connect_compare |
| krokiet | Save / Load / Switch settings preset | krokiet/ui/screens/settings_list.slint | krokiet/ui/screens/settings_list.slint:803 | krokiet/src/settings/mod.rs::connect_changing_settings_preset |
| krokiet | Clean scan cache | krokiet/ui/screens/settings_list.slint | krokiet/ui/screens/settings_list.slint:777 | krokiet/src/connect_clean_cache.rs::connect_clean_cache |
| czkawka_gui | Search | czkawka_gui/src/connect_things/connect_button_search.rs | czkawka_gui/src/connect_things/connect_button_search.rs:68 | czkawka_gui/src/connect_things/connect_button_search.rs::connect_button_search |
| czkawka_gui | Delete / Trash | czkawka_gui/src/connect_things/connect_button_delete.rs | czkawka_gui/src/connect_things/connect_button_delete.rs:22 | czkawka_gui/src/connect_things/connect_button_delete.rs::connect_button_delete |
| czkawka_gui | Move | czkawka_gui/src/connect_things/connect_button_move.rs | czkawka_gui/src/connect_things/connect_button_move.rs:16 | czkawka_gui/src/connect_things/connect_button_move.rs::connect_button_move |
| czkawka_gui | Hardlink / Symlink | czkawka_gui/src/connect_things/connect_button_hardlink.rs | czkawka_gui/src/connect_things/connect_button_hardlink.rs:25 | czkawka_gui/src/connect_things/connect_button_hardlink.rs::connect_button_hardlink_symlink |
| czkawka_gui | Save results | czkawka_gui/src/connect_things/connect_button_save.rs | czkawka_gui/src/connect_things/connect_button_save.rs:20 | czkawka_gui/src/connect_things/connect_button_save.rs::connect_button_save |
| czkawka_gui | Compare images | czkawka_gui/src/connect_things/connect_button_compare.rs | czkawka_gui/src/connect_things/connect_button_compare.rs:51 | czkawka_gui/src/connect_things/connect_button_compare.rs::connect_button_compare |
| czkawka_gui | Save / Load / Reset configuration | czkawka_gui/src/connect_things/connect_settings.rs | czkawka_gui/src/connect_things/connect_settings.rs:58 | czkawka_gui/src/connect_things/connect_settings.rs::connect_settings |
| cedinia | Scan requested | cedinia/src/callbacks/scan.rs | cedinia/src/callbacks/scan.rs:38 | cedinia/src/callbacks/scan.rs::wire_scan |
| cedinia | Delete selected | cedinia/src/callbacks/selection.rs | cedinia/src/callbacks/selection.rs:51 | cedinia/src/callbacks/selection.rs::wire_selection |
| cedinia | Pick include/exclude directory | cedinia/src/callbacks/directories.rs | cedinia/src/callbacks/directories.rs:22 | cedinia/src/callbacks/directories.rs::wire_directories |
| cedinia | Export logs | cedinia/src/callbacks/misc.rs | cedinia/src/callbacks/misc.rs:314 | cedinia/src/callbacks/misc.rs::wire_export_logs |

### jni_bridge

| module | what | symbol | at |
| --- | --- | --- | --- |
| cedinia | Android SAF picker, permissions, wake lock, and system bar JNI bridge | cedinia/src/file_picker_android.rs::init | cedinia/src/file_picker_android.rs:3 |
| cedinia | Java SAF helper class compiled to embedded DEX | cedinia/java/CediniaFilePicker.java::CediniaFilePicker | cedinia/java/CediniaFilePicker.java:25 |
| cedinia | Java NativeActivity subclass forwarding onActivityResult | cedinia/java/CediniaActivity.java::CediniaActivity | cedinia/java/CediniaActivity.java:16 |
| cedinia | Java headless Fragment receiving SAF onActivityResult | cedinia/java/CediniaPickerFragment.java::CediniaPickerFragment | cedinia/java/CediniaPickerFragment.java:18 |

### bench

| module | what | at |
| --- | --- | --- |
| czkawka_core | BK-tree Criterion benchmark | czkawka_core/benches/bk_tree_benchmark.rs:85 |
| czkawka_core | Disk usage Criterion benchmark | czkawka_core/benches/disk_usage_benchmark.rs:103 |
| czkawka_core | Hash calculation Criterion benchmark | czkawka_core/benches/hash_calculation_benchmark.rs:73 |
| krokiet | Disk usage treemap/sunburst render benchmark | krokiet/benches/disk_usage_render.rs:208 |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| czkawka_core | czkawka_core/src/tools/duplicate/tests.rs:13 | czkawka_core/src/tools/duplicate/tests.rs::test_find_duplicates_by_hash | cargo test |
| czkawka_core | czkawka_core/src/common/cache.rs:460 | czkawka_core/src/common/cache.rs::test_extract_loaded_cache | cargo test |
| czkawka_cli | czkawka_cli/src/parsers.rs:353 | czkawka_cli/src/parsers.rs::test_parse_geometric_invariance | cargo test |
| czkawka_cli | czkawka_cli/src/parsers.rs:360 | czkawka_cli/src/parsers.rs::test_parse_finite_float_rejects_nan_and_inf | cargo test |
| czkawka_gui | czkawka_gui/src/help_functions.rs:176 | czkawka_gui/src/help_functions.rs::test_file_name_shortener | cargo test |
| krokiet | krokiet/src/connect_select/custom_select.rs:500 | krokiet/src/connect_select/custom_select.rs::parse_op_and_val | cargo test |
| krokiet | krokiet/src/disk_usage/render.rs:510 | krokiet/src/disk_usage/render.rs::group_outline_without_headers_gets_lighter_on_deeper_levels | cargo test |
| cedinia | cedinia/src/model.rs:162 | cedinia/src/model.rs::count_checked_empty_model | cargo test |
| cedinia | cedinia/src/settings/gui_settings_values.rs:316 | cedinia/src/settings/gui_settings_values.rs::idx_from_config_name_found | cargo test |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| ffmpeg | probes ffmpeg and ffprobe availability with -version | czkawka_core/src/common/ffmpeg_utils.rs:40 |
| ffmpeg | probes working hardware video encoders via 1-frame encode | czkawka_core/src/common/ffmpeg_utils.rs:94 |
| ffmpeg | runs ffprobe to inspect video stream codec, dimensions, fps, bitrate, and duration | czkawka_core/src/helpers/ffprobe.rs:48 |
| ffmpeg | extracts single frame or tiled thumbnail grid image for video preview | czkawka_core/src/common/video_utils.rs:108 |
| ffmpeg | runs ffprobe and ffmpeg to validate video files for corruption | czkawka_core/src/tools/broken_files/core.rs:319 |
| ffmpeg | transcodes video files to target codec, quality, resolution, and fps | czkawka_core/src/tools/video_optimizer/core/video_converter.rs:93 |
| ffmpeg | crops black bars or static borders from video files | czkawka_core/src/tools/video_optimizer/core/video_cropper.rs:440 |
| github | opens sponsor, repository, instructions, and Krokiet GitHub URLs in system browser | czkawka_gui/src/connect_things/connect_about_buttons.rs:16 |
| crowdin | opens https://crwd.in/czkawka translation project in system browser | czkawka_gui/src/connect_things/connect_about_buttons.rs:44 |
| github | opens companion qarmin project GitHub links in system browser | czkawka_gui/src/connect_things/connect_other_apps_dialog.rs:96 |
| github | opens Krokiet About screen and Other Apps GitHub URLs in system browser | krokiet/src/connect_open.rs:28 |
| crowdin | opens https://crowdin.com/project/czkawka via Callabler.open_link | krokiet/ui/screens/about.slint:229 |
| github | opens Cedinia Settings GitHub repository and sponsor URLs via xdg-open or Android Intent | cedinia/src/callbacks/misc.rs:370 |
| crowdin | opens https://crowdin.com/project/czkawka via AppState.open_url | cedinia/ui/screens/settings_screen.slint:674 |
| github | downloads TestFiles.zip from GitHub release 6.0.0 for CLI regression testing | .github/workflows/linux.yml:310 |
| github | uploads Linux, macOS, Windows, and Android release artifacts via action-gh-release | .github/workflows/linux.yml:175 |
| crates-io | publishes czkawka_core crate | misc/cargo/PublishCore.sh:22 |
| crates-io | publishes czkawka_cli and krokiet crates | misc/cargo/PublishOther.sh:37 |
| ollama | calls local Ollama chat API to translate missing Fluent keys | misc/ai_translate/translate.py:155 |
| docker-hub | pulls ubuntu:26.04 base image at Docker build time | misc/docker/Dockerfile:1 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| files/scan_cache | bincode (.bin) and optional JSON (.json) scan caches plus cleaning_timestamps.json in OS cache folder or CZKAWKA_CACHE_PATH | czkawka_core/src/common/config_cache_path.rs:171, czkawka_core/src/common/cache.rs:36 | filesystem | czkawka_core/src/common/cache.rs::save_cache_to_file_generalized, czkawka_core/src/common/cache/cleaning.rs::clean_all_cache_files, czkawka_core/src/common/cache/cleaning.rs::update_cleaning_timestamp | czkawka_core/src/common/cache.rs::load_cache_from_file_generalized_by_path, czkawka_core/src/common/cache.rs::load_cache_from_file_generalized_by_size, czkawka_core/src/common/cache/cleaning.rs::should_clean_cache, czkawka_core/src/common/cache/cleaning.rs::clean_all_cache_files |
| files/video_thumbnails | generated JPEG/PNG preview thumbnails in <cache_folder>/video_thumbnails/ | czkawka_core/src/common/video_utils.rs:18 | filesystem | czkawka_core/src/common/video_utils.rs::generate_thumbnail, krokiet/src/clear_outdated_video_thumbnails.rs::clear_outdated_video_thumbnails | krokiet/src/clear_outdated_video_thumbnails.rs::clear_outdated_video_thumbnails, krokiet/src/connect_show_preview.rs |
| files/logs | rotating application logs (czkawka_cli.log, czkawka_gui.log, krokiet.log, cedinia.log) in cache folder | czkawka_core/src/common/logger.rs:40, cedinia/src/app.rs:417 | filesystem | czkawka_core/src/common/logger.rs::setup_logger, cedinia/src/app.rs::setup_android_logger | cedinia/src/callbacks/misc.rs::wire_export_logs |
| files/krokiet_config | JSON settings files (config_general.json, config_preset_N.json, config_custom_select_state.json) in Krokiet config folder | krokiet/src/settings/mod.rs:262, krokiet/src/settings/mod.rs:267, krokiet/src/settings/mod.rs:272 | filesystem | krokiet/src/settings/mod.rs::save_data_to_file, krokiet/src/settings/mod.rs::create_default_settings_files, krokiet/src/connect_select/mod.rs::connect_select | krokiet/src/settings/mod.rs::load_data_from_file, krokiet/src/connect_select/mod.rs::connect_select |
| files/czkawka_gui_config | JSON configuration file (czkawka_gui_config.json) plus krokiet_info_dialog_seen2.txt marker | czkawka_gui/src/saving_loading.rs:26, czkawka_gui/src/main.rs:82 | filesystem | czkawka_gui/src/saving_loading.rs::save_configuration, czkawka_gui/src/main.rs::main | czkawka_gui/src/saving_loading.rs::load_configuration, czkawka_gui/src/main.rs::main |
| files/cedinia_config | JSON settings and directory lists (cedinia_settings.json, cedinia_dirs.json) in Cedinia config folder | cedinia/src/settings/mod.rs:243, cedinia/src/settings/mod.rs:175 | filesystem | cedinia/src/settings/mod.rs::save_settings, cedinia/src/settings/mod.rs::save_dirs | cedinia/src/settings/mod.rs::load_settings, cedinia/src/settings/mod.rs::load_dirs |
| files/cedinia_img_thumbnails | xxh3-keyed PNG image thumbnails in <cache>/img_thumbnails/ | cedinia/src/thumbnail_loader.rs:53 | filesystem | cedinia/src/thumbnail_loader.rs::try_write_png_cache | cedinia/src/thumbnail_loader.rs::try_read_png_cache |
| files/user_target_files | user-selected directories and files scanned, deleted, trashed, hardlinked, symlinked, moved, renamed, EXIF-cleaned, or video-optimized | czkawka_core/src/common/dir_traversal.rs:1, czkawka_core/src/common/fs_ops.rs:111 | filesystem | czkawka_core/src/common/fs_ops.rs::remove_single_file, czkawka_core/src/common/fs_ops.rs::remove_folder_if_contains_only_empty_folders, czkawka_core/src/common/fs_ops.rs::make_hard_link, czkawka_core/src/common/fs_ops.rs::make_file_symlink, czkawka_core/src/tools/exif_remover/core.rs::clean_exif_tags, czkawka_core/src/tools/video_optimizer/core/video_converter.rs::process_video, czkawka_core/src/tools/video_optimizer/core/video_cropper.rs::fix_video_crop, cedinia/src/file_actions.rs::delete_path | czkawka_core/src/tools/duplicate/core.rs:60, czkawka_core/src/tools/disk_usage/traits.rs:63, krokiet/src/connect_compare.rs:525, czkawka_gui/src/connect_things/connect_button_compare.rs:390 |
| files/exported_results | exported plain-text and compact/pretty JSON scan reports plus Cedinia exported logs | czkawka_core/src/common/traits.rs:63, czkawka_core/src/common/traits.rs:107 | filesystem | czkawka_core/src/common/traits.rs::PrintResults, czkawka_cli/src/main.rs::save_and_write_results_to_writer, krokiet/src/shared_models.rs::SharedModels, czkawka_gui/src/connect_things/connect_button_save.rs::connect_button_save, cedinia/src/callbacks/misc.rs::wire_export_logs |  |

## 13. Configuration

| declared_in | key | reads | note |
| --- | --- | --- | --- |
| czkawka_core/src/common/config_cache_path.rs:120 | CZKAWKA_CONFIG_PATH | czkawka_core/src/common/config_cache_path.rs:120 |  |
| czkawka_core/src/common/config_cache_path.rs:121 | CZKAWKA_CACHE_PATH | czkawka_core/src/common/config_cache_path.rs:121 |  |
| cedinia/src/lib.rs:41 | DATA_DIR | czkawka_core/src/common/config_cache_path.rs:37 | Android app-private base dir set from JNI before core path init |
| czkawka_core/src/common/logger.rs:16 | ENABLE_TERMINAL_LOGS_IN_CLI | czkawka_core/src/common/logger.rs:16 |  |
| czkawka_core/src/common/logger.rs:50 | DISABLE_FILE_LOGGING | czkawka_core/src/common/logger.rs:50 |  |
| czkawka_core/src/common/cache.rs:39 | CZKAWKA_CACHE_CLEANING_INTERVAL_SECONDS | czkawka_core/src/common/cache.rs:39 | compile-time option_env! override; default 7 days |
| .github/workflows/linux.yml:12, czkawka_core/build.rs:43 | CZKAWKA_OFFICIAL_BUILD | czkawka_core/build.rs:43, czkawka_core/src/common/logger.rs:155 |  |
| justfile:72, czkawka_core/build.rs:50 | CARGO_PROFILE_DEV_CODEGEN_BACKEND | czkawka_core/build.rs:50 |  |
| czkawka_core/build.rs:50 | CARGO_PROFILE_RELEASE_CODEGEN_BACKEND | czkawka_core/build.rs:50 |  |
| czkawka_gui/src/main.rs:96 | CZKAWKA_DONT_ANNOY_ME | czkawka_gui/src/main.rs:96 | compile-time option_env! flag suppressing the Krokiet deprecation popup |
| krokiet/build.rs:4 | SLINT_STYLE | krokiet/build.rs:4 | compile-time Slint style override; default fluent-dark |
| krokiet/src/renderer_selection.rs:5, misc/pack_all_backends.sh:24 | SLINT_BACKEND | krokiet/src/renderer_selection.rs:28 |  |
| krokiet/src/renderer_selection.rs:6 | KROKIET_RENDERER_ATTEMPT | krokiet/src/renderer_selection.rs:21 |  |
| krokiet/src/main.rs:125 | SLINT_SCALE_FACTOR |  | set by Krokiet before MainWindow::new when manual scale is enabled; read by Slint |
| krokiet/src/audio_player.rs:32 | KROKIET_AUDIO_STOP_FILE | krokiet/src/audio_player.rs:32 | optional custom audio file path when audio feature is enabled |
| krokiet/README.md:91 | SLINT_DEBUG_PERFORMANCE | krokiet/README.md:91 | Slint diagnostics variable documented for verifying active renderer backend |
| cedinia/src/thumbnail_loader.rs:61, e2e/src/krokiet.rs:40 | XDG_CACHE_HOME | cedinia/src/thumbnail_loader.rs:61 | overrides base cache directory for Cedinia desktop thumbnails and e2e Krokiet runs |
| justfile:509 | CEDINIA_ASAN_SMOKETEST | cedinia/src/lib.rs:78 | triggers intentional heap-buffer-overflow on Android ASan smoke test |
| e2e/src/main.rs:34 | E2E_ARTIFACTS | e2e/src/main.rs:34 |  |
| e2e/src/report.rs:125 | NO_COLOR | e2e/src/report.rs:125 |  |
| czkawka_core/benches/disk_usage_benchmark.rs:13 | DISK_USAGE_BENCH_PATH | czkawka_core/benches/disk_usage_benchmark.rs:17 |  |
| krokiet/benches/disk_usage_render.rs:211 | BENCH_PATH | krokiet/benches/disk_usage_render.rs:211 |  |
| krokiet/benches/disk_usage_render.rs:209 | BENCH_RUNS | krokiet/benches/disk_usage_render.rs:209 |  |
| krokiet/benches/disk_usage_render.rs:210 | BENCH_WIDTH | krokiet/benches/disk_usage_render.rs:210 |  |
| krokiet/benches/disk_usage_render.rs:210 | BENCH_HEIGHT | krokiet/benches/disk_usage_render.rs:210 |  |
| krokiet/benches/disk_usage_render.rs:213 | BENCH_FILES | krokiet/benches/disk_usage_render.rs:213 |  |
| justfile:5, .github/workflows/android.yml:47 | ANDROID_HOME | justfile:182, .github/workflows/android.yml:47 |  |
| justfile:6 | ANDROID_NDK_HOME | justfile:474 |  |
| .github/workflows/android.yml:47 | ANDROID_NDK_ROOT |  |  |
| cedinia/android/app/build.gradle.kts:34, .github/workflows/android.yml:51 | KEYSTORE_PASSWORD | cedinia/android/app/build.gradle.kts:34, .github/workflows/android.yml:57 |  |
| cedinia/android/app/build.gradle.kts:36 | KEY_PASSWORD | cedinia/android/app/build.gradle.kts:36 |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | targets | shell | in_daodan | whole_system | needs | also_in | before | runner | scope | note | evidence | env | surface | from_docs | port |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | czkawka_gui |  | . | sudo, apt, update, \|\|, true;, sudo, apt, install, -y, libgtk-4-dev, libasound2-dev, -y | ci | dichiarato | .github/workflows/quality.yml:20 | libgtk-4-dev libasound2-dev | Installs GTK4 and ALSA development libraries on Ubuntu for compiling czkawka_gui and Krokiet audio support. | czkawka_gui, krokiet, czkawka_core | yes | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | sudo, apt, update, \|\|, true;, sudo, apt, install, libasound2-dev, xvfb, imagemagick, libgl1-mesa-dri, mesa-vulkan-drivers, libxkbcommon-x11-0, -y | ci | dichiarato | .github/workflows/linux.yml:265 | libasound2-dev xvfb imagemagick | Installs virtual X11 display, software OpenGL/Vulkan drivers, ImageMagick, and ALSA headers for workspace and Krokiet E2E tests. |  | yes | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |
| prepares | czkawka_core |  | . | sudo, apt, update, \|\|, true;, sudo, apt, install, ffmpeg, -y | ci | dichiarato | .github/workflows/linux.yml:297 | apt install ffmpeg -y | Installs ffmpeg and ffprobe required for video similarity, broken video checks, and video optimizer tools. | czkawka_core, czkawka_cli, krokiet, czkawka_gui | yes | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | ci_tester |  | . | wget, -q, https://github.com/qarmin/czkawka/releases/download/6.0.0/TestFiles.zip | ci | dichiarato | .github/workflows/linux.yml:310 | TestFiles.zip | Downloads the regression test archive TestFiles.zip required by ci_tester. | ci_tester, czkawka_cli |  | not measured |  | `{"tools": [{"name": "wget", "at": ".github/workflows/linux.yml:310"}]}` |  |  |  |  |  |  |  |  |  |  |
| prepares | ci_tester |  | . | wget, https://github.com/qarmin/czkawka/releases/download/6.0.0/TestFiles.zip | project | dichiarato | justfile:33 | TestFiles.zip | Downloads TestFiles.zip for local CLI regression testing via just itests. | ci_tester, czkawka_cli |  | not measured |  | `{"tools": [{"name": "wget", "at": "justfile:33"}]}` |  |  |  |  |  |  |  |  |  |  |
| prepares | cedinia |  | . | rustup, target, add, aarch64-linux-android | ci | dichiarato | .github/workflows/android.yml:40 | rustup target add aarch64-linux-android | Installs the Android ARM64 Rust compilation target in CI. |  |  | not measured |  |  | .github/workflows/linux.yml:326 |  |  |  |  |  |  |  |  |  |
| prepares | cedinia |  | . | rustup, target, add, aarch64-linux-android | project | dichiarato | justfile:238 | rustup target add aarch64-linux-android | Installs the Android ARM64 Rust compilation target locally via just setup_android. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | cedinia |  | . | cargo, install, cargo-apk | ci | dichiarato | .github/workflows/android.yml:41 | cargo install cargo-apk | Installs cargo-apk in CI to compile and package Cedinia Android APKs. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | cedinia |  | . | cargo, install, cargo-apk, --locked | project | dichiarato | justfile:237 | cargo install cargo-apk --locked | Installs cargo-apk locally via just setup_android. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | cedinia |  | . | just, gen_keystores | project | dichiarato | justfile:373 | gen_keystores: | Generates local debug, rdebug, and release Android signing keystores under cedinia/android/keystore. |  |  | not measured |  | `{"tools": [{"name": "keytool", "at": "justfile:378"}]}` |  |  |  |  |  |  |  |  |  |  |
| prepares | cedinia |  | . | cargo, metadata, --format-version, 1, \|, python3, misc/gen_cedinia_licenses.py, >, cedinia/THIRD_PARTY_LICENSES.txt | project | dichiarato | justfile:364 | cargo metadata --format-version 1 | Regenerates cedinia/THIRD_PARTY_LICENSES.txt from Cargo workspace dependency metadata. |  | yes | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | cedinia |  | . | adb, install, -r, target/debug/apk/cedinia.apk | project | dichiarato | justfile:419 | install -r target/debug/apk/cedinia.apk | Installs the compiled Cedinia debug APK onto a connected Android device or emulator. |  |  | not measured |  | `{"tools": [{"name": "adb", "at": "justfile:8"}]}` |  |  |  |  |  |  |  |  |  |  |
| prepares | test |  | . | uv, sync | project | dichiarato | justfile:307 | uv sync | Installs Python tooling dependencies (ruff, mypy, ty, fluent.syntax, ollama, fonttools) declared in misc/pyproject.toml. |  |  | not measured |  | `{"tools": [{"name": "uv", "at": "justfile:307"}]}` |  | `[{"root": ".", "argv": ["cp", "misc/pyproject.toml", "."], "declared_in": "justfile:306"}]` |  |  |  |  |  |  |  |  |
| tests |  |  | . | xvfb-run, cargo, test, --all-features, --workspace, --exclude, czkawka_gui | ci | dichiarato | .github/workflows/linux.yml:274 | xvfb-run cargo test --all-features --workspace --exclude czkawka_gui | Runs unit tests for czkawka_core, czkawka_cli, krokiet, and cedinia with all features under Xvfb. |  |  | not measured | yes | `{"tools": [{"name": "xvfb-run", "at": ".github/workflows/linux.yml:265"}]}` |  | `[{"root": ".", "argv": ["rustup", "default", "1.94.1"], "declared_in": ".github/workflows/linux.yml:268"}]` | cargo test | unit | CI excludes czkawka_gui so GTK4 headers are not required in the linux-tests job. |  |  |  |  |  |
| tests |  |  | . | cargo, test, --workspace | project | dichiarato | justfile:334 | cargo test --workspace | Runs all non-ignored Rust unit tests across all five workspace crates including czkawka_gui. |  |  | not measured | yes |  |  |  | cargo test | unit |  |  |  |  |  |  |
| tests |  |  | . | cargo, test, --workspace, --, --ignored | project | dichiarato | justfile:339 | cargo test --workspace -- --ignored | Runs ignored stress and slow tests across the Cargo workspace. |  |  | not measured | yes |  |  |  | cargo test | unit |  |  |  |  |  |  |
| tests | czkawka_core |  | czkawka_core | cargo, test | convention | dichiarato | czkawka_core/Cargo.toml:1 | [package] | Runs the 322 Rust unit tests in czkawka_core. |  |  | not measured |  |  |  |  | cargo test | unit |  | czkawka_core/src/tools/duplicate/tests.rs:12 |  |  |  |  |
| tests | czkawka_cli |  | czkawka_cli | cargo, test | convention | dichiarato | czkawka_cli/Cargo.toml:1 | [package] | Runs the 2 CLI parser unit tests in czkawka_cli. |  |  | not measured |  |  |  |  | cargo test | unit |  | czkawka_cli/src/parsers.rs:352 |  |  |  |  |
| tests | czkawka_cli |  | . | ci_tester/target/release/ci_tester, target/debug/czkawka_cli | ci | dichiarato | .github/workflows/linux.yml:315 | ci_tester/target/release/ci_tester target/debug/czkawka_cli | Runs the CI CLI regression suite against the test-profile czkawka_cli binary. |  |  | not measured |  | `{"files": [{"name": "TestFiles.zip", "at": "ci_tester/src/main.rs:51"}], "tools": [{"name": "ffmpeg", "at": ".github/workflows/linux.yml:297"}]}` |  | `[{"root": ".", "argv": ["cargo", "build", "--profile", "test", "--bin", "czkawka_cli"], "declared_in": ".github/workflows/linux.yml:306"}, {"root": ".", "argv": ["wget", "-q", "https://github.com/qarmin/czkawka/releases/download/6.0.0/TestFiles.zip"], "declared_in": ".github/workflows/linux.yml:310"}, {"root": "ci_tester", "argv": ["cargo", "build", "--release"], "declared_in": ".github/workflows/linux.yml:312"}]` | ci_tester | integration |  |  |  |  |  |  |
| tests | czkawka_cli |  | . | ci_tester/target/release/ci_tester, target/release/czkawka_cli | project | dichiarato | justfile:37 | ci_tester/target/release/ci_tester target/release/czkawka_cli | Runs the local CLI regression test suite against the release czkawka_cli binary via just itests. |  |  | not measured |  | `{"files": [{"name": "TestFiles.zip", "at": "justfile:33"}]}` |  | `[{"root": ".", "argv": ["wget", "https://github.com/qarmin/czkawka/releases/download/6.0.0/TestFiles.zip"], "declared_in": "justfile:33"}, {"root": "ci_tester", "argv": ["cargo", "build", "--release"], "declared_in": "justfile:34"}, {"root": ".", "argv": ["cargo", "build", "--release", "--bin", "czkawka_cli"], "declared_in": "justfile:35"}]` | ci_tester | integration |  |  | `{"RUST_BACKTRACE": "1"}` |  |  |  |
| tests | czkawka_gui |  | czkawka_gui | cargo, test | convention | dichiarato | czkawka_gui/Cargo.toml:1 | [package] | Runs the 9 Rust unit tests in czkawka_gui. |  |  | not measured |  | `{"tools": [{"name": "libgtk-4-dev", "at": ".github/workflows/quality.yml:20"}]}` |  |  | cargo test | unit |  | czkawka_gui/src/help_functions.rs:175 |  |  |  |  |
| tests | krokiet |  | krokiet | cargo, test | convention | dichiarato | krokiet/Cargo.toml:1 | [package] | Runs the 124 Rust unit tests in krokiet. |  |  | not measured |  |  |  |  | cargo test | unit |  | krokiet/src/common.rs:750 |  |  |  |  |
| tests | krokiet | Krokiet GUI | e2e | cargo, run, --release, --, ../target/debug/krokiet | ci | dichiarato | .github/workflows/linux.yml:281 | cd e2e && cargo run --release -- ../target/debug/krokiet | Runs the Xvfb GUI end-to-end test suite (window sizing, renderers, CLI scan) against Krokiet in CI. |  |  | not measured |  | `{"tools": [{"name": "Xvfb", "at": "e2e/src/main.rs:15"}, {"name": "import", "at": "e2e/src/main.rs:15"}, {"name": "identify", "at": "e2e/src/main.rs:15"}]}` |  | `[{"root": ".", "argv": ["cargo", "build", "--all-features", "--bin", "krokiet"], "declared_in": ".github/workflows/linux.yml:278"}]` | e2e | ui |  |  |  | desktop |  |  |
| tests | krokiet | Krokiet GUI | e2e | cargo, run, --release, --, ../target/fast_release/krokiet | project | dichiarato | justfile:23 | cd e2e && cargo run --release -- ../target/fast_release/krokiet | Runs the local Krokiet GUI E2E test suite against the all-backends fast_release build via just e2e. |  |  | not measured |  | `{"tools": [{"name": "Xvfb", "at": "e2e/src/main.rs:15"}, {"name": "import", "at": "e2e/src/main.rs:15"}, {"name": "identify", "at": "e2e/src/main.rs:15"}]}` |  | `[{"root": ".", "argv": ["cargo", "build", "--profile", "fast_release", "--bin", "krokiet", "--no-default-features", "--features", "winit_femtovg,winit_software,femtovg_wgpu,vello"], "declared_in": "justfile:22"}]` | e2e | ui |  |  |  | desktop |  |  |
| tests | cedinia |  | cedinia | cargo, test | convention | dichiarato | cedinia/Cargo.toml:1 | [package] | Runs the 32 Rust unit tests in cedinia on the host. |  |  | not measured |  |  |  |  | cargo test | unit |  | cedinia/src/settings/gui_settings_values.rs:315 |  |  |  |  |
| builds |  |  | . | cargo, build | project | dichiarato | justfile:15 | cargo build | Builds debug binaries and libraries for all five Cargo workspace members. |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | cargo, build, --release | project | dichiarato | justfile:14 | cargo build --release | Builds optimized release binaries and libraries for all five Cargo workspace members. |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |
| builds | czkawka_core |  | czkawka_core | cargo, check, --target, aarch64-linux-android, --features, blake_pure | ci | dichiarato | .github/workflows/linux.yml:331 | cargo check --target aarch64-linux-android --features "blake_pure" | Checks czkawka_core compilation for Android ARM64 with the pure-Rust blake3 backend. |  |  | not measured |  |  |  | `[{"root": ".", "argv": ["rustup", "target", "add", "aarch64-linux-android"], "declared_in": ".github/workflows/linux.yml:326"}]` |  |  |  |  |  |  |  |  |
| builds | czkawka_cli |  | . | cargo, build, --release, --bin, czkawka_cli, --target, ${{ matrix.target }} | ci | dichiarato | .github/workflows/linux.yml:154 | cargo build --release --bin czkawka_cli --target | Builds the static musl release binary of czkawka_cli for Linux x86_64 or arm64 in CI. |  | yes | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | czkawka_cli |  | . | cargo, build, --profile, test, --bin, czkawka_cli | ci | dichiarato | .github/workflows/linux.yml:306 | cargo build --profile test --bin czkawka_cli | Builds czkawka_cli with the test profile for the CI regression suite. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | czkawka_cli |  | . | cargo, build, --release, --bin, czkawka_cli | project | dichiarato | justfile:35 | cargo build --release --bin czkawka_cli | Builds the release czkawka_cli binary. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | krokiet |  | . | cargo, build, --all-features, --bin, krokiet | ci | dichiarato | .github/workflows/linux.yml:278 | cargo build --all-features --bin krokiet | Builds Krokiet with all renderers and audio support enabled for Linux E2E testing. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | krokiet |  | . | cargo, zigbuild, --target, ${{ matrix.target }}, --release, --bin, krokiet, --no-default-features, --features, winit_femtovg,winit_software,femtovg_wgpu,vello | ci | dichiarato | .github/workflows/linux.yml:60 | winit_femtovg,winit_software,femtovg_wgpu,vello | Cross-compiles the Linux all-backends Krokiet release binary targeting glibc 2.17 via cargo-zigbuild. |  | yes | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | krokiet |  | . | cargo, build, --profile, fast_release, --bin, krokiet, --no-default-features, --features, winit_femtovg,winit_software,femtovg_wgpu,vello | project | dichiarato | justfile:22 | cargo build --profile fast_release --bin krokiet | Builds Krokiet locally with all four Slint renderer backends using the fast_release profile. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | krokiet |  | . | cargo, build, -p, krokiet | project | dichiarato | justfile:28 | cargo build -p krokiet | Builds the debug Krokiet binary. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | cedinia |  | . | cargo, apk, build, -p, cedinia, --lib, --release, --target, aarch64-linux-android | ci | dichiarato | .github/workflows/android.yml:89 | cargo apk build -p cedinia --lib --release --target aarch64-linux-android | Builds the signed ARM64 release Android APK of Cedinia in CI. |  |  | not measured |  | `{"env": [{"name": "ANDROID_HOME", "at": ".github/workflows/android.yml:47"}], "tools": [{"name": "cargo-apk", "at": ".github/workflows/android.yml:41"}]}` |  |  |  |  |  |  |  |  |  |  |
| builds | cedinia |  | . | cargo, apk, build, -p, cedinia, --lib | project | dichiarato | justfile:405 | cargo apk build -p cedinia --lib | Builds the local debug Android APK of Cedinia via cargo-apk. |  |  | not measured |  | `{"env": [{"name": "ANDROID_HOME", "at": "justfile:182"}, {"name": "ANDROID_NDK_HOME", "at": "justfile:183"}], "tools": [{"name": "cargo-apk", "at": "justfile:178"}]}` |  |  |  |  |  |  |  |  |  |  |
| builds | cedinia |  | . | cargo, apk, build, -p, cedinia, --lib, --release | project | dichiarato | justfile:415 | cargo apk build -p cedinia --lib --release | Builds the local release Android APK of Cedinia via cargo-apk. |  |  | not measured |  | `{"env": [{"name": "ANDROID_HOME", "at": "justfile:182"}, {"name": "ANDROID_NDK_HOME", "at": "justfile:183"}], "tools": [{"name": "cargo-apk", "at": "justfile:178"}]}` |  |  |  |  |  |  |  |  |  |  |
| builds | cedinia |  | . | cargo, build, -p, cedinia | project | dichiarato | cedinia/TMP_INSTALL.md:39 | cargo build -p cedinia | Builds the Cedinia desktop development binary using the winit Slint backend. |  |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |
| builds | :app |  | cedinia/android | gradle, bundleRelease | project | dichiarato | justfile:569 | gradle bundleRelease | Packages the prebuilt libcedinia.so into a signed Android App Bundle (app-release.aab). | : |  | not measured |  | `{"env": [{"name": "KEYSTORE_PASSWORD", "at": "cedinia/android/app/build.gradle.kts:34"}, {"name": "KEY_PASSWORD", "at": "cedinia/android/app/build.gradle.kts:36"}], "tools": [{"name": "gradle", "at": "justfile:569"}]}` |  | `[{"root": ".", "argv": ["cargo", "apk", "build", "-p", "cedinia", "--lib", "--release"], "declared_in": "justfile:566"}]` |  |  |  |  |  |  |  |  |
| builds | ci_tester |  | ci_tester | cargo, build, --release | ci | dichiarato | .github/workflows/linux.yml:312 | cargo build --release | Builds the ci_tester CLI regression test harness binary in CI. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | ci_tester |  | ci_tester | cargo, build, --release | project | dichiarato | justfile:34 | cd ci_tester && cargo build --release | Builds the ci_tester CLI regression test harness binary locally via just itests. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | test_image_perf |  | misc/test_image_perf | cargo, build, --release | project | dichiarato | justfile:329 | cd misc/test_image_perf; cargo build --release | Builds the standalone image resize/hash performance benchmark binary. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | test_compilation_speed_size |  | misc/test_compilation_speed_size | cargo, install, --path, . | project | dichiarato | misc/test_compilation_speed_size/README.md:5 | cargo install --path . | Builds and installs the standalone compilation speed and binary size benchmark tool. |  |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |
| starts | krokiet | Krokiet GUI | . | cargo, run, --bin, krokiet, --no-default-features, --features, winit_femtovg | project | dichiarato | justfile:59 | cargo run --bin krokiet --no-default-features --features winit_femtovg | Starts Krokiet desktop GUI with the FemtoVG OpenGL Slint renderer. |  |  | not measured |  |  |  |  |  |  |  |  |  | desktop |  |  |
| starts | krokiet | Krokiet GUI | . | cargo, run, --bin, krokiet, --no-default-features, --features, winit_software | project | dichiarato | justfile:55 | cargo run --bin krokiet --no-default-features --features winit_software | Starts Krokiet desktop GUI with the CPU software Slint renderer. |  |  | not measured |  |  |  |  |  |  |  |  |  | desktop |  |  |
| starts | krokiet | Krokiet GUI | . | cargo, run, --bin, krokiet, --no-default-features, --features, femtovg_wgpu | project | dichiarato | justfile:63 | cargo run --bin krokiet --no-default-features --features femtovg_wgpu | Starts Krokiet desktop GUI with the FemtoVG WGPU Slint renderer. |  |  | not measured |  |  |  |  |  |  |  |  |  | desktop |  |  |
| starts | krokiet | Krokiet GUI | . | cargo, run, --bin, krokiet, --no-default-features, --features, vello | project | dichiarato | justfile:51 | cargo run --bin krokiet --no-default-features --features vello | Starts Krokiet desktop GUI with the Vello GPU Slint renderer. |  |  | not measured |  |  |  |  |  |  |  |  |  | desktop |  |  |
| starts | krokiet | Krokiet GUI | . | slint-viewer, --style, fluent-dark, --auto-reload, krokiet/ui/main_window.slint | project | dichiarato | justfile:68 | slint-viewer --style fluent-dark --auto-reload krokiet/ui/main_window.slint | Previews the Krokiet Slint UI live without compiling Rust code. |  |  | not measured |  | `{"tools": [{"name": "slint-viewer", "at": "justfile:68"}]}` |  |  |  |  |  |  |  | desktop |  |  |
| starts | czkawka_gui | Czkawka GTK GUI | . | cargo, run, --release, --bin, czkawka_gui | project | dichiarato | czkawka_gui/README.md:104 | cargo run --release --bin czkawka_gui | Compiles and launches the legacy GTK4 Czkawka desktop GUI. |  |  | not measured |  | `{"tools": [{"name": "libgtk-4-dev", "at": "czkawka_gui/README.md:102"}]}` | czkawka_gui/README.md:115 |  |  |  |  |  |  | desktop | yes |  |
| starts | czkawka_cli | CLI | . | cargo, run, --release, --bin, czkawka_cli | project | dichiarato | czkawka_cli/README.md:23 | cargo run --release --bin czkawka_cli | Compiles and invokes the Czkawka CLI binary (append subcommand and flags after `--`). |  |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |
| starts | cedinia | Cedinia Android app | . | adb, shell, am, start, -n, io.github.qarmin.cedinia/android.app.NativeActivity | project | dichiarato | justfile:427 | shell am start -n | Launches the Cedinia Android NativeActivity on a connected Android device or emulator. |  |  | not measured |  | `{"tools": [{"name": "adb", "at": "justfile:8"}]}` |  | `[{"root": ".", "argv": ["cargo", "apk", "build", "-p", "cedinia", "--lib"], "declared_in": "justfile:405"}, {"root": ".", "argv": ["adb", "install", "-r", "target/debug/apk/cedinia.apk"], "declared_in": "justfile:419"}]` |  |  |  |  |  | android |  |  |
| starts | cedinia | Cedinia Android app | . | cargo, run, -p, cedinia | project | dichiarato | cedinia/TMP_INSTALL.md:40 | cargo run -p cedinia | Starts the Cedinia touch UI in a desktop window for local development. |  |  | not measured |  |  |  |  |  |  |  |  |  | desktop | yes |  |
| debug | cedinia | Cedinia Android app | . | just, android_asan | project | dichiarato | justfile:471 | android_asan | Builds an AddressSanitizer-instrumented debug APK of Cedinia, launches it via adb, and streams symbolized ndk-stack logcat output. |  |  | not measured |  | `{"env": [{"name": "ANDROID_NDK_HOME", "at": "justfile:474"}], "tools": [{"name": "gradle", "at": "justfile:516"}, {"name": "adb", "at": "justfile:517"}]}` |  |  |  |  |  |  |  | android |  |  |
| starts | ci_tester |  | . | ci_tester/target/release/ci_tester, target/release/czkawka_cli | project | dichiarato | justfile:37 | ci_tester/target/release/ci_tester target/release/czkawka_cli | Runs the built regression runner against the release czkawka_cli binary (the itests recipe). |  |  | not measured |  |  |  |  |  |  | The recipe builds both binaries first and sets RUST_BACKTRACE=1. |  |  |  |  |  |
| starts | e2e |  | e2e | cargo, run, --release, --, ../target/fast_release/krokiet | project | dichiarato | justfile:23 | cd e2e && cargo run --release -- ../target/fast_release/krokiet | Runs the end-to-end runner from source against the built Krokiet binary (the e2e recipe). |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | test_image_perf |  | misc/test_image_perf | sudo, ./target/release/test_image_perf, {{arg}} | project | dichiarato | justfile:329 | sudo ./target/release/test_image_perf | Runs the built image benchmark on the folder given as argument (the test_resize recipe). |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | test_compilation_speed_size |  | . | test_compilation_speed_size, misc/test_compilation_speed_size/krokiet.json | project | dichiarato | justfile:595 | test_compilation_speed_size misc/test_compilation_speed_size/krokiet.json | Runs the installed tool on the Krokiet configuration (the check_compilations recipe). |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | test_read_perf |  | misc/test_read_perf | cargo, run | convention | dichiarato | misc/test_read_perf/Cargo.toml:2 | name = "test_read_perf" | Runs the binary crate from source. |  |  | not measured |  |  |  |  |  |  | main asks to be run as root (misc/test_read_perf/src/main.rs:34). |  |  |  |  |  |
| starts | test |  | . | uv, run, misc/ai_translate/validate_translations.py, czkawka_core/i18n | project | dichiarato | justfile:628 | uv run misc/ai_translate/validate_translations.py czkawka_core/i18n | Runs the translation validation script on the core's translations (the validate_translations recipe). |  |  | not measured |  |  |  |  |  |  | The other scripts are run the same way: uv run misc/change_version.py (justfile:357), uv run misc/ai_translate/translate.py (justfile:622). |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | port | rests_on | in_daodan | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | krokiet | Krokiet GUI | . | cargo, run, --bin, krokiet | proposal | proposto | Starts Krokiet desktop GUI with its default Slint renderer features. | justfile:43 defines the generic recipe `cargo run --bin {{args}}` and krokiet enables default renderers (winit_femtovg, winit_software) in krokiet/Cargo.toml:65. | desktop |  | krokiet/Cargo.toml:2, krokiet/Cargo.toml:65, krokiet/src/main.rs:110, justfile:43 | not measured |  |
| starts |  | Krokiet GUI | . | cargo, run, --bin, krokiet | proposal | proposto | Starts the primary Krokiet desktop application with the embedded czkawka_core engine. | The four frontends (Krokiet, Czkawka GTK GUI, Cedinia, and CLI) are standalone single-process applications linking czkawka_core in-process with no companion server; starting Krokiet launches the primary product. | desktop |  | Cargo.toml:2, krokiet/Cargo.toml:2, krokiet/src/main.rs:110 | not measured | yes |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CZKAWKA_CONFIG_PATH | Overrides the default OS project config directory used for settings files. | no | czkawka_core, czkawka_cli, czkawka_gui, krokiet, cedinia | starts, tests | czkawka_core/src/common/config_cache_path.rs:120 | no | custom configuration directory override | czkawka_core/src/common/config_cache_path.rs:127 |  |
| CZKAWKA_CACHE_PATH | Overrides the default OS project cache directory used for scan caches, thumbnails, and log files. | no | czkawka_core, czkawka_cli, czkawka_gui, krokiet, cedinia | starts, tests | czkawka_core/src/common/config_cache_path.rs:121 | no | custom cache and log directory override | czkawka_core/src/common/config_cache_path.rs:124 |  |
| DATA_DIR | Base app-private storage directory on Android (populated at startup by cedinia/src/lib.rs:41). | no | czkawka_core, cedinia | starts | czkawka_core/src/common/config_cache_path.rs:37 | no | Android app-private storage root |  |  |
| ENABLE_TERMINAL_LOGS_IN_CLI | When set to 1 or true, enables Info-level log output on the terminal for czkawka_cli (also enabled by ci_tester/src/main.rs:207). | no | czkawka_core, czkawka_cli | starts, tests | czkawka_core/src/common/logger.rs:16 | no | terminal info logging in czkawka_cli |  | `[{"where": "script", "at": "ci_tester/src/main.rs:207", "how": "literal"}]` |
| DISABLE_FILE_LOGGING | When set to 1 or true, disables writing rotating log files to the cache directory. | no | czkawka_core, czkawka_cli, czkawka_gui, krokiet, cedinia | starts | czkawka_core/src/common/logger.rs:50 | no | disabling rotating log files |  |  |
| CZKAWKA_CACHE_CLEANING_INTERVAL_SECONDS | Compile-time override for the interval between automatic cache cleanups (defaults to 7 days). | no | czkawka_core | builds | czkawka_core/src/common/cache.rs:39 | no | custom automatic cache cleaning cadence | czkawka_core/src/common/cache.rs:41 |  |
| CZKAWKA_OFFICIAL_BUILD | Marks compiled binaries as official CI builds (1) versus local unofficial builds (0). | no | czkawka_core | builds, release | czkawka_core/build.rs:43 | no | official release build marker in version banner | czkawka_core/build.rs:46 | `[{"where": "ci", "at": ".github/workflows/linux.yml:12", "how": "variable"}, {"where": "ci", "at": ".github/workflows/mac.yml:12", "how": "variable"}, {"where": "ci", "at": ".github/workflows/windows.yml:12", "how": "variable"}]` |
| CARGO_PROFILE_DEV_CODEGEN_BACKEND | Selects an alternate Cargo dev codegen backend such as cranelift and sets USING_CRANELIFT. | no | czkawka_core | builds, starts | czkawka_core/build.rs:50 | no | Cranelift fast dev compilation warning |  | `[{"where": "script", "at": "justfile:72", "how": "literal"}]` |
| CARGO_PROFILE_RELEASE_CODEGEN_BACKEND | Selects an alternate Cargo release codegen backend such as cranelift and sets USING_CRANELIFT. | no | czkawka_core | builds | czkawka_core/build.rs:50 | no | Cranelift release compilation warning |  |  |
| CZKAWKA_DONT_ANNOY_ME | Compile-time flag suppressing the Krokiet deprecation popup dialog in czkawka_gui. | no | czkawka_gui | builds | czkawka_gui/src/main.rs:96 | no | suppressing first-run Krokiet migration notice in GTK GUI |  |  |
| SLINT_STYLE | Overrides Krokiet's default fluent-dark Slint compile-time style. | no | krokiet | builds | krokiet/build.rs:4 | no | custom Slint UI theme style at build time | krokiet/build.rs:5 |  |
| SLINT_BACKEND | Selects the Slint winit renderer backend (winit-femtovg, femtovg-wgpu, vello, winit-software). | no | krokiet | starts, tests | krokiet/src/renderer_selection.rs:28, krokiet/src/gpu_info.rs:21 | no | explicit Slint rendering backend selection | krokiet/src/renderer_selection.rs:9 | `[{"where": "script", "at": "misc/screens.sh:67", "how": "literal"}, {"where": "script", "at": "misc/pack_all_backends.sh:24", "how": "literal"}, {"where": "script", "at": "misc/pack_all_backends.sh:30", "how": "literal"}, {"where": "script", "at": "e2e/src/krokiet.rs:41", "how": "reference"}, {"where": "docs", "at": "krokiet/README.md:76", "how": "literal"}]` |
| KROKIET_RENDERER_ATTEMPT | Internal retry counter passed when Krokiet re-executes itself to try the next Slint renderer. | no | krokiet | starts | krokiet/src/renderer_selection.rs:21 | no | renderer fallback retry index on startup failure | krokiet/src/renderer_selection.rs:29 |  |
| KROKIET_AUDIO_STOP_FILE | Path to a custom audio file played on scan completion when the audio feature is enabled. | no | krokiet | starts | krokiet/src/audio_player.rs:32 | no | custom scan-finished notification audio file | krokiet/src/audio_player.rs:53 |  |
| SLINT_DEBUG_PERFORMANCE | Enables Slint performance and active renderer diagnostics output. | no | krokiet | starts, debug | krokiet/README.md:91 | no | Slint backend and frame-rate overlay diagnostics |  | `[{"where": "docs", "at": "krokiet/README.md:91", "how": "literal"}]` |
| CEDINIA_ASAN_SMOKETEST | Triggers a deliberate heap buffer overflow at Android startup to verify AddressSanitizer instrumentation. | no | cedinia | debug | cedinia/src/lib.rs:78 | no | deliberate startup heap overflow check for Android ASan |  | `[{"where": "script", "at": "justfile:509", "how": "literal"}]` |
| E2E_ARTIFACTS | Output directory where e2e saves screenshots of failing Krokiet checks. | no | e2e | tests | e2e/src/main.rs:34 | no | custom E2E failure screenshot directory | e2e/src/main.rs:34 |  |
| NO_COLOR | Disables colored terminal summary output in the e2e test runner. | no | e2e | tests | e2e/src/report.rs:125 | no | disabling ANSI colors in e2e output |  |  |
| XDG_CACHE_HOME | Overrides the default ~/.cache base directory for Cedinia desktop image thumbnails and isolated e2e Krokiet runs. | no | cedinia | starts, tests | cedinia/src/thumbnail_loader.rs:61 | no | custom cache root for Cedinia desktop thumbnails and e2e runs | cedinia/src/thumbnail_loader.rs:61 | `[{"where": "script", "at": "e2e/src/krokiet.rs:40", "how": "reference"}]` |
| DISK_USAGE_BENCH_PATH | Optional filesystem directory measured by czkawka_core's disk_usage_benchmark instead of a generated temporary tree. | no | czkawka_core | tests | czkawka_core/benches/disk_usage_benchmark.rs:17 | no | real directory tree input for disk_usage Criterion benchmark | czkawka_core/benches/disk_usage_benchmark.rs:20 |  |
| BENCH_PATH | Optional filesystem directory scanned by the disk_usage_render benchmark instead of a synthetic tree. | no | krokiet | tests | krokiet/benches/disk_usage_render.rs:211 | no | real directory tree input for disk_usage_render benchmark |  | `[{"where": "script", "at": "misc/bench_disk_usage_matrix.sh:82", "how": "reference"}]` |
| BENCH_RUNS | Overrides the number of measurement iterations in krokiet's disk_usage_render benchmark. | no | krokiet | tests | krokiet/benches/disk_usage_render.rs:209 | no | iteration count override for disk_usage_render benchmark | krokiet/benches/disk_usage_render.rs:209 |  |
| BENCH_WIDTH | Overrides the rendered chart width in krokiet's disk_usage_render benchmark. | no | krokiet | tests | krokiet/benches/disk_usage_render.rs:210 | no | viewport width override for disk_usage_render benchmark | krokiet/benches/disk_usage_render.rs:210 |  |
| BENCH_HEIGHT | Overrides the rendered chart height in krokiet's disk_usage_render benchmark. | no | krokiet | tests | krokiet/benches/disk_usage_render.rs:210 | no | viewport height override for disk_usage_render benchmark | krokiet/benches/disk_usage_render.rs:210 |  |
| BENCH_FILES | Overrides the synthetic tree file count in krokiet's disk_usage_render benchmark when BENCH_PATH is unset. | no | krokiet | tests | krokiet/benches/disk_usage_render.rs:213 | no | synthetic file count override for disk_usage_render benchmark | krokiet/benches/disk_usage_render.rs:213 |  |
| ANDROID_HOME | Path to the Android SDK installation required for building Cedinia APKs and AABs (just setup_android defaults install target to $HOME/android-sdk at justfile:233). | no | cedinia, :app | builds, prepares, debug | justfile:182, .github/workflows/android.yml:47 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/android.yml:36", "how": "variable"}, {"where": "docs", "at": "cedinia/TMP_INSTALL.md:6", "how": "reference"}]` |
| ANDROID_NDK_HOME | Path to the Android NDK directory required for cross-compiling libcedinia.so and ASan symbolization. | no | cedinia | builds, debug | justfile:183, justfile:474 | yes |  |  | `[{"where": "docs", "at": "cedinia/TMP_INSTALL.md:7", "how": "reference"}]` |
| ANDROID_NDK_ROOT | NDK root path exported to GITHUB_ENV from ANDROID_HOME and NDK_VERSION in the Android CI workflow. | no | cedinia | builds | .github/workflows/android.yml:47 | no | Android NDK path exported for cargo-apk in CI |  | `[{"where": "ci", "at": ".github/workflows/android.yml:47", "how": "reference"}]` |
| KEYSTORE_PASSWORD | Password for the Android release keystore used by Gradle and the Android CI workflow. | yes | :app, cedinia | builds, release | cedinia/android/app/build.gradle.kts:34, .github/workflows/android.yml:57 | no | official release APK and AAB signing | cedinia/android/app/build.gradle.kts:34 | `[{"where": "ci", "at": ".github/workflows/android.yml:51", "how": "secret"}, {"where": "script", "at": "justfile:556", "how": "reference"}]` |
| KEY_PASSWORD | Key password for the Android release signing configuration in Gradle. | yes | :app | builds, release | cedinia/android/app/build.gradle.kts:36 | no | official release AAB signing key password | cedinia/android/app/build.gradle.kts:36 | `[{"where": "script", "at": "justfile:557", "how": "reference"}]` |
| KEYSTORE_B64 | Base64-encoded Android signing keystore restored in CI; falls back to a throwaway local keystore if unset. | yes | cedinia | release | .github/workflows/android.yml:57 | no | official Android release APK signing in CI |  | `[{"where": "ci", "at": ".github/workflows/android.yml:52", "how": "secret"}]` |
| PAT_REPOSITORY | GitHub personal access token used by softprops/action-gh-release to publish Nightly builds. | yes |  | release | .github/workflows/linux.yml:121, .github/workflows/linux.yml:181, .github/workflows/mac.yml:109, .github/workflows/windows.yml:105, .github/workflows/android.yml:127 | no | uploading Nightly release assets to GitHub Releases |  | `[{"where": "ci", "at": ".github/workflows/linux.yml:121", "how": "secret"}]` |
| HAVE_PAT_REPOSITORY_TOKEN | Repository Actions variable gating whether release upload steps run on master pushes. | no |  | release | .github/workflows/linux.yml:110, .github/workflows/linux.yml:176, .github/workflows/mac.yml:97, .github/workflows/windows.yml:95, .github/workflows/android.yml:122 | no | enabling GitHub Nightly release upload steps |  | `[{"where": "ci", "at": ".github/workflows/linux.yml:110", "how": "variable"}]` |
| CARGO_TERM_COLOR | Forces colored Cargo diagnostics output in GitHub Actions logs. | no |  | tests, builds | .github/workflows/quality.yml:11, .github/workflows/linux.yml:11 | no |  |  | `[{"where": "ci", "at": ".github/workflows/quality.yml:11", "how": "literal"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| instructions/, README.md, Changelog.md, AGENTS.md, CLAUDE.md, and root LICENSE_* files | documentation: prose guides, agent instructions, changelog, and license texts not executed at runtime |
| misc/add_icon_exe | tooling: Cargo.toml manifest with no src/ files in the checkout |
| Runtime Slint UI bindings in krokiet/src/main.rs and cedinia/src/lib.rs | generated at compile time by slint-build in build.rs via slint::include_modules!(); exact generated Rust glue is not committed in the repository |
| Android Java DEX helper classes in cedinia/java/ | compiled to classes.dex by cedinia/build.rs only on Android targets and loaded dynamically at runtime via jni-high |

### Of the graph

| what | class |
| --- | --- |
| 489 Rust #[test] functions exist across 66 files (322 in czkawka_core, 124 in krokiet, 32 in cedinia, 9 in czkawka_gui, 2 in czkawka_cli); entry_points.test lists 9 representative tests across the 5 crates rather than all 489 | truncated_enumeration |
| Dozens of secondary Slint popups, UI callbacks, and GTK4 widget signals exist across krokiet/ui/popups/, cedinia/ui/components/, and czkawka_gui/src/connect_things/; entry_points.action enumerates the 23 primary scan, file-action, settings, and export entry actions | truncated_enumeration |
| Slint Rust glue modules in krokiet/src/main.rs:106 and cedinia/src/lib.rs:22 are generated at build time by slint-build via slint::include_modules!() | generated_code |
| cedinia/java/*.java classes are compiled to classes.dex by cedinia/build.rs only on Android targets and loaded dynamically at runtime via jni-high::android_bridge! | dynamic_dispatch |
| ffmpeg, ffprobe, xdg-open, notify-send, Xvfb, import, and identify are external local binaries invoked as child processes from PATH rather than linked libraries | external_process |
| ci_tester and e2e are standalone excluded Cargo crates that invoke compiled czkawka_cli and krokiet binaries passed via CLI arguments rather than declaring Cargo dependencies | indirect_call |
| misc/add_icon_exe/Cargo.toml has no src/ files in the repository, and Cargo.toml exclude lists a nonexistent 'test' directory | note |
| The application has zero HTTP routes and makes zero network calls at runtime; external URLs are only opened in the user's browser or used by CI/dev scripts | note |
| Fallback keystore password literals appear at cedinia/android/app/build.gradle.kts:34 and :36, and throwaway keystore password creation appears at .github/workflows/android.yml:67 and justfile:260; values were not copied | secret_in_source |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | the system has no user accounts, login screen, or authentication | Krokiet, Czkawka GTK GUI, Cedinia, and Czkawka CLI are strictly local offline filesystem tools with no authentication | no_login |
| czkawka_core | czkawka_core is not started on its own | library crate linked into czkawka_cli, czkawka_gui, krokiet, and cedinia | not_started |
| add_icon_exe | misc/add_icon_exe is not started | helper crate manifest with no Rust source files in the checkout | not_started |
| : | cedinia/android root Gradle project is not started | Gradle wrapper build root configuring the Android Gradle Plugin for :app | not_started |
| :app | cedinia/android/app is not started directly | Gradle packaging module that wraps prebuilt libcedinia.so into an AAB/APK; app launch is declared on cedinia | not_started |
| ci_tester | ci_tester has no unit tests of its own | no #[test] functions in ci_tester/src; it serves as the regression test runner for czkawka_cli | no_tests |
| e2e | e2e has no unit tests of its own | no #[test] functions in e2e/src; it serves as the E2E test runner for krokiet | no_tests |
| add_icon_exe | misc/add_icon_exe has no tests | no src/ or test files exist in misc/add_icon_exe | no_tests |
| test_compilation_speed_size | misc/test_compilation_speed_size has no tests | no #[test] functions in misc/test_compilation_speed_size/src | no_tests |
| test_image_perf | misc/test_image_perf has no tests | no #[test] functions in misc/test_image_perf/src | no_tests |
| test_read_perf | misc/test_read_perf has no tests | no #[test] functions in misc/test_read_perf/src | no_tests |
| : | cedinia/android has no Gradle tests | only declares the Android Gradle Plugin for packaging | no_tests |
| :app | cedinia/android/app has no Android instrumentation or unit tests | no src/test or src/androidTest directories under cedinia/android/app | no_tests |
| test | misc Python tooling project has no test suite | no pytest or unittest files exist under misc/ | no_tests |
| czkawka_gui | Czkawka GTK GUI has no automated UI tests | czkawka_gui contains only 9 unit tests and is excluded from CI tests | no_ui_tests |
| cedinia | Cedinia Android app has no automated Android or desktop UI tests | cedinia contains only 32 host unit tests and no UI automation harness | no_ui_tests |
| krokiet | no interactive debugger launcher is declared for krokiet | no .vscode/launch.json or gdb/lldb attach config exists; krokiet/README.md:91 documents SLINT_DEBUG_PERFORMANCE for renderer diagnostics and justfile offers parameterized runs/val/valr sanitizer and Valgrind recipes | no_debug |
| czkawka_gui | no interactive debugger launcher is declared for czkawka_gui | no .vscode/launch.json or gdb/lldb attach config exists for the legacy GTK4 binary | no_debug |
| czkawka_cli | no interactive debugger launcher is declared for czkawka_cli | no .vscode/launch.json or gdb/lldb attach config exists; native Rust binaries have no single runtime attach flag | no_debug |
| :app | fallback keystore and key passwords written in cedinia/android/app/build.gradle.kts:34 and cedinia/android/app/build.gradle.kts:36 | literal fallback strings are used when KEYSTORE_PASSWORD or KEY_PASSWORD is unset; their values were not copied | secret_in_source |
| cedinia | throwaway local keystore password written in .github/workflows/android.yml:67 and justfile:260 | fallback value written to keystore_pass when Android signing secrets are unset; its value was not copied | secret_in_source |
|  | formatting, linting, benchmarking, profiling, screenshot capture, and release scripts (cargo fmt, cargo clippy, just fix, just clip, just bench, just samply, just heaptrack, just val, just runs, just screens, just translate, just validate_translations, just pack_translations, just change-version, misc/run_checks.sh, misc/cargo/PublishCore.sh, misc/cargo/PublishOther.sh, misc/flathub.sh, misc/pack_all_backends.sh, misc/pack_macos_dmg.sh) | code quality, profiling, localization, and release automation commands outside the five command kinds | other_kind |
| add_icon_exe | how misc/add_icon_exe is built or invoked | misc/add_icon_exe/Cargo.toml exists without any src/ files or references in CI workflows (Windows CI downloads electron/rcedit instead) | not_established |
