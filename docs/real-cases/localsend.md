# LocalSend (`stack-localsend`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-stack-localsend/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/localsend/localsend |
| commit | d1e6198f401939a9b76854f406f7dbb27d67a808 |
| licence | Apache-2.0 |
| why | Flutter app in a pub workspace with a Rust core in a Cargo workspace, bridged by flutter_rust_bridge, plus Android Gradle builds, a Rust CLI and an Axum signaling server |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 105 |
| flows | 54 |
| flow steps | 335 |
| modules | 18 |
| entry points | 215 |
| routes joined to callers | 18 |
| external calls | 9 |
| stores | 26 |
| declared commands | 81 |
| proposed commands | 1 |
| environment variables | 60 |
| of which secret | 6 |
| logins | 5 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LocalSend | altro |  |  |  | The whole system: an app and a terminal client that send files between devices of the same local network, the shared protocol library and the WebRTC signaling server. | . | `[{"at": "app/pubspec.yaml:2", "has": "open source cross-platform alternative to AirDrop"}]` |  |  |  |  |  |  |
| User | attore | external |  |  | The person who sends or receives files with the app. |  | `[{"at": "app/lib/pages/home_page.dart:146", "has": "ReceiveTab()"}]` | app/lib/pages/home_page.dart |  |  |  |  |  |
| Terminal user | attore | external |  |  | The person who sends or receives files from a terminal. |  | `[{"at": "cli/src/main.rs:17", "has": "Send one or more files or directories"}]` | cli/src/main.rs:16 |  |  |  |  |  |
| Browser visitor | attore | external |  |  | The person without the app who opens a shared link in a browser to download or upload files. |  | `[{"at": "app/lib/pages/web_share_page.dart:185", "has": "t.webSharePage.openLink"}]` | packages/core/assets/web/download.html, packages/core/assets/web/upload.html |  |  |  |  |  |
| Maintainer | attore | external |  |  | The person who builds, signs and releases the packages. |  | `[{"at": ".github/workflows/release.yml:4", "has": "workflow_dispatch"}]` | .github/workflows/release.yml:4 |  |  |  |  |  |
| Android phone or tablet | dispositivo | external |  |  | An Android device that runs the app. |  | `[{"at": "app/android/app/build.gradle:44", "has": "org.localsend.localsend_app"}]` | app/android/app/build.gradle:44 |  |  |  |  |  |
| Android TV | dispositivo | external |  |  | A television with Android that runs the same Android package from its leanback launcher. |  | `[{"at": "app/android/app/src/main/AndroidManifest.xml:60", "has": "LEANBACK_LAUNCHER"}]` | app/android/app/src/main/AndroidManifest.xml:60 |  |  |  |  |  |
| iPhone or iPad | dispositivo | external |  |  | An iOS device that runs the app. |  | `[{"at": "app/ios/Podfile:2", "has": "platform :ios"}]` | app/ios/Podfile:2 |  |  |  |  |  |
| Windows PC | dispositivo | external |  |  | A computer with Windows that runs the app or the terminal client. |  | `[{"at": "app/windows/CMakeLists.txt:7", "has": "localsend_app"}]` | app/windows/CMakeLists.txt:7, .github/workflows/build_windows_cli_exe.yml:48 |  |  |  |  |  |
| Linux PC | dispositivo | external |  |  | A computer with Linux that runs the app or the terminal client. |  | `[{"at": "app/linux/my_application.cc:41", "has": "gtk_application_window_new"}]` | app/linux/my_application.cc:41, .github/workflows/build_linux_cli.yml:41 |  |  |  |  |  |
| Mac | dispositivo | external |  |  | A computer with macOS that runs the app or the terminal client. |  | `[{"at": "app/macos/Podfile:1", "has": "platform :osx"}]` | app/macos/Podfile:1, support/scripts/compile_mac_cli.sh:10 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser of a device without the app, which opens the pages served by a LocalSend device. |  | `[{"at": "packages/core/src/http/server/web.rs:68", "has": "download.html"}]` | packages/core/src/http/server/web.rs:68 |  |  |  |  |  |
| Local network | dispositivo | external |  |  | The local network that carries the UDP multicast announcements between the devices. |  | `[{"at": "packages/core/src/multicast/mod.rs:28", "has": "224, 0, 0, 167"}]` | packages/core/src/multicast/mod.rs:28 |  |  |  |  |  |
| App Store · in-app purchases | servizio o API | external |  |  | The purchases of Apple's store, used for donations. |  | `[{"at": "app/pubspec.yaml:35", "has": "in_app_purchase"}]` | app/pubspec.yaml:35, app/lib/provider/purchase_provider.dart | app-store | provider | store that sells the donations on iOS and macOS | in_app_purchase plugin of the store builds |  |
| Google Play Billing | servizio o API | external |  |  | The purchases of Google Play, used for donations. |  | `[{"at": "app/lib/util/native/platform_check.dart:65", "has": "TargetPlatform.android, TargetPlatform.iOS, TargetPlatform.macOS"}]` | app/pubspec.yaml:35, app/lib/util/native/platform_check.dart:65 |  | provider | store that sells the donations on Android | in_app_purchase plugin of the store builds |  |
| STUN server | servizio o API | external |  |  | The public STUN server the app is configured with; WebRTC is switched off in this version, so nothing reaches it. |  | `[{"at": "app/lib/provider/network/webrtc/signaling_provider.dart:54", "has": "stun:stun.localsend.org:3478"}]` | app/lib/provider/network/webrtc/signaling_provider.dart:54 |  | provider | public address of a peer for WebRTC connections | STUN protocol, only with WebRTC enabled |  |
| Github Actions | servizio o API | external |  |  | The service that runs the workflows of the repository. |  | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}]` | .github/workflows | github.actions | provider | runner of the checks, the package builds and the release | workflow files of the repository |  |
| GitHub · releases | servizio o API | external |  |  | The releases of the repository, where the packages are published. |  | `[{"at": ".github/workflows/release.yml:90", "has": "release-drafter/release-drafter"}]` | .github/workflows/release.yml:90 | github | provider | draft release that holds the packages | release actions of a workflow |  |
| Azure · Trusted Signing | servizio o API | external |  |  | The Azure service that signs the Windows executables, libraries and installer. |  | `[{"at": ".github/workflows/build_windows_exe.yml:62", "has": "azure/trusted-signing-action"}]` | .github/workflows/build_windows_exe.yml:62, .github/workflows/build_windows_cli_exe.yml:61 | azure | provider | signature of the Windows binaries | signing action with an OpenID Connect login |  |
| Apple · notary service | servizio o API | external |  |  | The Apple service that notarizes the disk image and the terminal client of macOS. |  | `[{"at": "support/scripts/compile_mac_dmg.sh:46", "has": "Sending to apple for notarization"}]` | support/scripts/compile_mac_dmg.sh:46, support/scripts/compile_mac_cli.sh:33 | apple | provider | notarization of the macOS packages | command line tool of a maintainer's script |  |
| WinGet | servizio o API | external |  |  | The community repository of Windows packages that lists the app and the terminal client. |  | `[{"at": ".github/workflows/winget.yml:17", "has": "winget-releaser"}]` | .github/workflows/winget.yml |  | piattaforma di integrazione | Windows package manager where the installers are published | publishing action started by a release |  |
| store.rg-adguard.net | servizio o API | external |  |  | A third party site that gives the download links of a Microsoft Store package. |  | `[{"at": "support/scripts/msix/msix_downloader.ps1:52", "has": "store.rg-adguard.net"}]` | support/scripts/msix/msix_downloader.ps1:52 |  | provider | download links of the package signed by the Microsoft Store | form post of a maintainer's script |  |
| App | applicazione |  | LocalSend | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The Flutter app: screens, state, persistence and the native shells of every platform. | app | `[{"at": "app/lib/main.dart:25", "has": "Future<void> main"}, {"at": "app/pubspec.yaml:1", "has": "localsend_app"}]` |  |  |  |  |  |  |
| Network isolates | funzionalità |  | LocalSend |  | The Dart layer between the app and Rust: three isolates (discovery, upload, HTTP server) the app talks to with actions. | packages/localsend_isolates/lib, packages/typed_isolates, packages/localsend_isolates/test | `[{"at": "packages/localsend_isolates/lib/src/isolate/parent/parent_isolate_provider.dart:61", "has": "class IsolateSetupAction"}]` |  |  |  |  |  |  |
| Rust bridge | funzionalità |  | LocalSend |  | The plugin crate that exposes the core library to Dart through flutter_rust_bridge, and the plugin that builds it for each platform with Cargokit. | packages/localsend_isolates/rust, packages/localsend_isolates/rust_builder, packages/localsend_isolates/lib/rust | `[{"at": "packages/localsend_isolates/rust/src/api/server.rs:202", "has": "pub async fn start_server"}]` |  |  |  |  |  |  |
| Core library | funzionalità |  | LocalSend |  | The Rust implementation of the protocol: HTTP server and client, discovery, cryptography and WebRTC. | packages/core | `[{"at": "packages/core/src/http/server/mod.rs:217", "has": "pub async fn start_with_port"}]` |  |  |  |  |  |  |
| Command line client | applicazione |  | LocalSend | Windows PC, Linux PC, Mac | The interactive terminal client on top of the core library. | cli | `[{"at": "cli/src/main.rs:67", "has": "fn main()"}]` |  |  |  |  |  |  |
| Signaling server | servizio o API |  | LocalSend |  | The Axum WebSocket server that lets peers behind the same address find each other and exchange WebRTC offers. | server | `[{"at": "server/src/main.rs:32", "has": "/v1/ws"}]` |  |  |  |  |  | GET /v1/ws |
| Release tooling | altro |  | LocalSend |  | The workflows, the maintainer's scripts, the packaging recipes and the store listing. | .github, support/scripts, support/build, fastlane, app/linux/packaging | `[{"at": ".github/workflows/release.yml:1", "has": "Release Draft"}]` |  |  |  |  |  |  |
| Receive | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The tab that shows the name and the state of this device, the link button and the history button. | app/lib/pages/tabs/receive_tab.dart | `[{"at": "app/lib/pages/tabs/receive_tab.dart:24", "has": "class ReceiveTab"}]` |  |  |  |  |  |  |
| Send | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The tab with the selected files, the nearby devices and the send modes. | app/lib/pages/tabs/send_tab.dart, app/lib/pages/tabs/send_tab_vm.dart, app/lib/widget/dialogs/add_file_dialog.dart | `[{"at": "app/lib/pages/tabs/send_tab.dart:41", "has": "class SendTab"}]` |  |  |  |  |  |  |
| Settings | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The tab with the general, receive, send and network settings and the server buttons. | app/lib/pages/tabs/settings_tab.dart, app/lib/pages/tabs/settings_tab_controller.dart, app/lib/pages/tabs/settings_tab_vm.dart | `[{"at": "app/lib/pages/tabs/settings_tab.dart:37", "has": "class SettingsTab"}]` |  |  |  |  |  |  |
| Incoming request | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The screen that shows who wants to send what, with accept and decline, and the text of a received message. | app/lib/pages/receive_page.dart | `[{"at": "app/lib/pages/receive_page.dart:54", "has": "class ReceivePage"}]` |  |  |  |  |  |  |
| Options | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The options of one incoming request: destination, gallery, files and names. | app/lib/pages/receive_options_page.dart | `[{"at": "app/lib/pages/receive_options_page.dart:35", "has": "receiveOptionsPage.title"}]` |  |  |  |  |  |  |
| Waiting for response | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The screen of the sender while the receiver decides. | app/lib/pages/send_page.dart | `[{"at": "app/lib/pages/send_page.dart:191", "has": "sendPage.waiting"}]` |  |  |  |  |  |  |
| Transfer progress | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The progress of every file of a transfer, sent or received, with cancel and retry. | app/lib/pages/progress_page.dart | `[{"at": "app/lib/pages/progress_page.dart:38", "has": "class ProgressPage"}]` |  |  |  |  |  |  |
| Share via link | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The screen that serves files, or an upload page, to browsers and shows the links; its title is Receive via link when it receives. | app/lib/pages/web_share_page.dart, app/lib/widget/dialogs/qr_dialog.dart | `[{"at": "app/lib/pages/web_share_page.dart:138", "has": "t.webSharePage.title"}]` |  |  |  |  |  |  |
| History | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The received files and messages. | app/lib/pages/receive_history_page.dart | `[{"at": "app/lib/pages/receive_history_page.dart:69", "has": "receiveHistoryPage.title"}]` |  |  |  |  |  |  |
| Selection | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The files selected for sending, to remove or edit. | app/lib/pages/selected_files_page.dart | `[{"at": "app/lib/pages/selected_files_page.dart:16", "has": "class SelectedFilesPage"}]` |  |  |  |  |  |  |
| Apps (APK) | schermata |  | App | Android phone or tablet, Android TV | The installed Android apps, to send as packages. | app/lib/pages/apk_picker_page.dart | `[{"at": "app/lib/pages/apk_picker_page.dart:85", "has": "apkPickerPage.title"}]` |  |  |  |  |  |  |
| Favorites | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The dialogs that list, add, edit and remove the favorite devices. | app/lib/widget/dialogs/favorite_dialog.dart, app/lib/widget/dialogs/favorite_edit_dialog.dart, app/lib/widget/dialogs/favorite_delete_dialog.dart | `[{"at": "app/lib/widget/dialogs/favorite_dialog.dart:17", "has": "class FavoritesDialog"}]` |  |  |  |  |  |  |
| Enter address | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The dialog that finds a device from its hash tag or its IP address. | app/lib/widget/dialogs/address_input_dialog.dart | `[{"at": "app/lib/widget/dialogs/address_input_dialog.dart:35", "has": "class AddressInputDialog"}]` |  |  |  |  |  |  |
| Device Details | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The addresses, the favorite state and the discovery log of one device. | app/lib/pages/device_details_page.dart | `[{"at": "app/lib/pages/device_details_page.dart:70", "has": "deviceDetailsPage.title"}]` |  |  |  |  |  |  |
| Verify | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The fingerprints of both devices, to compare by eye. | app/lib/pages/verify_page.dart | `[{"at": "app/lib/pages/verify_page.dart:52", "has": "verifyPage.title"}]` |  |  |  |  |  |  |
| Troubleshoot | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The known network problems with their solutions. | app/lib/pages/troubleshoot_page.dart | `[{"at": "app/lib/pages/troubleshoot_page.dart:23", "has": "troubleshootPage.title"}]` |  |  |  |  |  |  |
| Network Interfaces | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The network interfaces to use or to leave out. | app/lib/pages/settings/network_interfaces_page.dart | `[{"at": "app/lib/pages/settings/network_interfaces_page.dart:47", "has": "networkInterfacesPage.title"}]` |  |  |  |  |  |  |
| Language | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The choice of the language. | app/lib/pages/language_page.dart | `[{"at": "app/lib/pages/language_page.dart:17", "has": "settingsTab.general.language"}]` |  |  |  |  |  |  |
| About LocalSend | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The authors, the links, the licences, the changelog and the news of a version. | app/lib/pages/about, app/lib/pages/changelog_page.dart, app/lib/pages/whats_new_page.dart | `[{"at": "app/lib/pages/about/about_page.dart:28", "has": "aboutPage.title"}]` |  |  |  |  |  |  |
| Donate | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The donations: store purchases on the store builds, links elsewhere. | app/lib/pages/donation | `[{"at": "app/lib/pages/donation/donation_page.dart:25", "has": "donationPage.title"}]` |  |  |  |  |  |  |
| Debugging | schermata |  | App | Android phone or tablet, Android TV, iPhone or iPad, Windows PC, Linux PC, Mac | The debug pages: certificate, discovery log, HTTP log, stored settings. | app/lib/pages/debug | `[{"at": "app/lib/pages/debug/debug_page.dart:16", "has": "class DebugPage"}]` |  |  |  |  |  |  |
| Startup | funzionalità |  | App |  | The start of the app: persistence, isolates, handover to a running instance, server, discovery and share intents. | app/lib/main.dart, app/lib/config | `[{"at": "app/lib/config/init.dart:61", "has": "preInit"}]` |  |  |  |  |  |  |
| Server control | funzionalità |  | App |  | Starts, stops and restarts the HTTP server and gives its events to the controllers. | app/lib/provider/network/server/server_provider.dart, app/lib/provider/network/server/server_utils.dart | `[{"at": "app/lib/provider/network/server/server_provider.dart:338", "has": "void _handleEvent"}]` |  |  |  |  |  |  |
| File receiving | funzionalità |  | App |  | The receive session: the request, the decision, the progress and the history. | app/lib/provider/network/server/controller/receive_controller.dart, app/lib/provider/selection/selected_receiving_files_provider.dart | `[{"at": "app/lib/provider/network/server/controller/receive_controller.dart:70", "has": "onPrepareUpload"}]` |  |  |  |  |  |  |
| Link sharing | funzionalità |  | App |  | The browser sessions of the shared files: request, decision and content. | app/lib/provider/network/server/controller/send_controller.dart | `[{"at": "app/lib/provider/network/server/controller/send_controller.dart:88", "has": "onPrepareDownload"}]` |  |  |  |  |  |  |
| File sending | funzionalità |  | App |  | The send sessions: checksums, request, PIN, upload, retry and cancel. | app/lib/provider/network/send_provider.dart | `[{"at": "app/lib/provider/network/send_provider.dart:49", "has": "class SendNotifier"}]` |  |  |  |  |  |  |
| Nearby devices | funzionalità |  | App |  | The devices found in the network and the scans that look for them. | app/lib/provider/network/nearby_devices_provider.dart, app/lib/provider/network/scan_facade.dart | `[{"at": "app/lib/provider/network/nearby_devices_provider.dart:25", "has": "class NearbyDevicesService"}]` |  |  |  |  |  |  |
| File selection | funzionalità |  | App |  | The files, folders, texts and apps selected for sending. | app/lib/provider/selection/selected_sending_files_provider.dart, app/lib/util/native/file_picker.dart, app/lib/util/native/cross_file_converters.dart | `[{"at": "app/lib/provider/selection/selected_sending_files_provider.dart:29", "has": "class SelectedSendingFilesNotifier"}]` |  |  |  |  |  |  |
| Purchases | funzionalità |  | App |  | Prices, purchases and restore through the store of the platform; removed from the FOSS build. | app/lib/provider/purchase_provider.dart | `[{"at": "app/lib/provider/purchase_provider.dart:13", "has": "class PurchaseService"}]` |  |  |  |  |  |  |
| Signaling connection | funzionalità |  | App |  | The connection to the signaling server and the reception over WebRTC; switched off by a constant in this version. | app/lib/provider/network/webrtc | `[{"at": "app/lib/provider/network/webrtc/signaling_provider.dart:22", "has": "webRTCEnabled = false"}]` |  |  |  |  |  |  |
| Desktop integration | funzionalità |  | App |  | Tray, start at login and the Send to entry of Windows. | app/lib/util/native/autostart_helper.dart, app/lib/util/native/context_menu_helper.dart, app/lib/util/native/tray_helper.dart, app/lib/widget/watcher | `[{"at": "app/lib/util/native/autostart_helper.dart:13", "has": "enableAutoStart"}]` |  |  |  |  |  |  |
| Android shell | altro |  | App | Android phone or tablet, Android TV | The Android host of the Flutter app: activity, share intents, storage access, quick settings tile. | app/android | `[{"at": "app/android/app/src/main/kotlin/org/localsend/localsend_app/MainActivity.kt:38", "has": "class MainActivity"}]` |  |  |  |  |  |  |
| iOS shell | altro |  | App | iPhone or iPad | The iOS host of the Flutter app and its share extension. | app/ios | `[{"at": "app/ios/ShareExtension/ShareViewController.swift:3", "has": "class ShareViewController"}]` |  |  |  |  |  |  |
| macOS shell | altro |  | App | Mac | The macOS host of the Flutter app: menu bar, dropped files, login item and share extension. | app/macos | `[{"at": "app/macos/Runner/AppDelegate.swift:32", "has": "main-delegate-channel"}]` |  |  |  |  |  |  |
| Windows shell | altro |  | App | Windows PC | The Windows host of the Flutter app and the sparse package that adds the share target. | app/windows | `[{"at": "app/windows/CMakeLists.txt:79", "has": "localsend_msix_helper.msix"}]` |  |  |  |  |  |  |
| Linux shell | altro |  | App | Linux PC | The GTK host of the Flutter app. | app/linux | `[{"at": "app/linux/my_application.cc:106", "has": "my_application_local_command_line"}]` |  |  |  |  |  |  |
| App settings store | filesystem |  | App |  | The stored preferences of the app: the platform's preferences, a settings.json in the profile on Windows, or a settings.json next to the program in portable mode. | app/lib/provider/persistence_provider.dart, app/lib/provider/persistence_provider_migrations.dart, app/lib/util/shared_preferences | `[{"at": "app/lib/provider/persistence_provider.dart:37", "has": "settings.json"}]` |  |  |  |  |  |  |
| Setting | entità |  | App | App settings store | A choice of the user: alias, port, encryption, PIN, destination, theme and the others. | app/lib/model/state/settings_state.dart, app/lib/provider/settings_provider.dart | `[{"at": "app/lib/provider/settings_provider.dart:44", "has": "class SettingsService"}]` |  |  |  |  |  |  |
| Favorite device | entità |  | App | App settings store | A device the user keeps, with its fingerprint, address and name. | app/lib/model/persistence/favorite_device.dart, app/lib/provider/favorites_provider.dart, store:app-settings/ls_favorites | `[{"at": "app/lib/provider/persistence_provider.dart:59", "has": "ls_favorites"}]` |  |  |  |  |  |  |
| History entry | entità |  | App | App settings store | A received file or message. | app/lib/model/persistence/receive_history_entry.dart, app/lib/provider/receive_history_provider.dart, store:app-settings/ls_receive_history | `[{"at": "app/lib/provider/persistence_provider.dart:56", "has": "ls_receive_history"}]` |  |  |  |  |  |  |
| Device certificate | entità |  | App | App settings store | The key pair and the self-signed certificate whose fingerprint is the identity of the device. | packages/localsend_isolates/lib/model/stored_security_context.dart, app/lib/provider/security_provider.dart, app/lib/util/security_helper.dart, store:app-settings/ls_security_context | `[{"at": "app/lib/provider/persistence_provider.dart:49", "has": "ls_security_context"}]` |  |  |  |  |  |  |
| Received files | filesystem |  | App |  | The destination folder, or the gallery, where the received files are saved. | app/lib/util/native/directories.dart, packages/localsend_isolates/lib/src/task/server/file_saver.dart | `[{"at": "packages/localsend_isolates/lib/src/task/server/file_saver.dart:43", "has": "prepareFileSaveTarget"}]` |  |  |  |  |  |  |
| App cache | filesystem |  | App |  | The temporary folder: files on their way to the gallery, texts shared via link, files of the pickers. | app/lib/util/native/cache_helper.dart | `[{"at": "app/lib/util/native/cache_helper.dart:19", "has": "class ClearCacheAction"}]` |  |  |  |  |  |  |
| Custom web pages | filesystem |  | App |  | The optional web folder next to the program whose pages replace the built-in browser pages. | app/lib/util/native/web_pages_loader.dart | `[{"at": "app/lib/util/native/web_pages_loader.dart:20", "has": "'web'"}]` |  |  |  |  |  |  |
| Start at login entry | filesystem |  | App |  | The autostart entry of Linux, the Run key of the Windows registry or the login item of macOS. | app/lib/util/native/autostart_helper.dart | `[{"at": "app/lib/util/native/autostart_helper.dart:129", "has": "autostart"}]` |  |  |  |  |  |  |
| Send to shortcut | filesystem |  | App |  | The shortcut of the Windows Send to menu. | app/lib/util/native/context_menu_helper.dart | `[{"at": "app/lib/util/native/context_menu_helper.dart:64", "has": "SendTo"}]` |  |  |  |  |  |  |
| Protocol routes | servizio o API |  | Core library |  | The version 2 protocol of every device: info, register, prepare-upload, upload and cancel. | packages/core/src/http/server/mod.rs, packages/core/src/http/server/v2.rs, packages/core/src/http/server/common | `[{"at": "packages/core/src/http/server/mod.rs:654", "has": "/api/localsend/v2/prepare-upload"}]` |  |  |  |  |  | POST /api/localsend/v2/register, GET /api/localsend/v1/info, GET /api/localsend/v2/info, POST /api/localsend/v2/prepare-upload, POST /api/localsend/v2/upload, POST /api/localsend/v2/cancel |
| Web share routes | servizio o API |  | Core library |  | What a browser asks: the page, its translations, the list of shared files and their content. | packages/core/src/http/server/web.rs | `[{"at": "packages/core/src/http/server/mod.rs:631", "has": "/api/localsend/v2/prepare-download"}]` |  |  |  |  |  | GET /, GET /i18n.json, POST /api/localsend/v2/prepare-download, GET /api/localsend/v2/download |
| Show route | servizio o API |  | Core library |  | The internal route that asks the running instance to show itself, guarded by a token. | packages/core/src/http/server/internal.rs | `[{"at": "packages/core/src/http/server/mod.rs:676", "has": "/api/localsend/v2/show"}]` |  |  |  |  |  | POST /api/localsend/v2/show |
| Version 3 routes | servizio o API |  | Core library |  | The two routes of the next protocol version: nonce exchange and register. | packages/core/src/http/server/v3.rs | `[{"at": "packages/core/src/http/server/mod.rs:677", "has": "/api/localsend/v3/nonce"}]` |  |  |  |  |  | POST /api/localsend/v3/nonce, POST /api/localsend/v3/register |
| Download page | schermata |  | Core library | Browser | The page where a browser lists and downloads the shared files. | packages/core/assets/web/download.html | `[{"at": "packages/core/assets/web/download.html:118", "has": "/prepare-download"}]` |  |  |  |  |  |  |
| Upload page | schermata |  | Core library | Browser | The page where a browser uploads files to the device. | packages/core/assets/web/upload.html | `[{"at": "packages/core/assets/web/upload.html:242", "has": "/prepare-upload"}]` |  |  |  |  |  |  |
| Error 403 page | schermata |  | Core library | Browser | The page a browser gets while no link is shared. | packages/core/assets/web/error-403.html | `[{"at": "packages/core/src/http/server/web.rs:70", "has": "error-403.html"}]` |  |  |  |  |  |  |
| HTTP client | funzionalità |  | Core library |  | The client of the protocol, which pins the certificate of the peer. | packages/core/src/http/client | `[{"at": "packages/core/src/http/client/v2.rs:14", "has": "pub struct LsHttpClientV2"}]` |  |  |  |  |  |  |
| Discovery engine | funzionalità |  | Core library |  | Finds devices in stages: announcement, probes of known addresses, scan of the subnet; answers the announcements of others. | packages/core/src/discovery | `[{"at": "packages/core/src/discovery/mod.rs:308", "has": "discover_staged"}]` |  |  |  |  |  |  |
| Multicast sockets | funzionalità |  | Core library |  | The UDP multicast sockets, one per network interface, that send and hear the announcements. | packages/core/src/multicast | `[{"at": "packages/core/src/multicast/mod.rs:253", "has": "pub async fn start"}]` |  |  |  |  |  |  |
| Discovered device | entità |  | Core library |  | A device confirmed over HTTP, with its addresses and its log, kept in memory. | packages/core/src/discovery/store.rs, packages/localsend_isolates/lib/model/device.dart | `[{"at": "packages/core/src/discovery/store.rs:17", "has": "pub struct DiscoveredDevice"}]` |  |  |  |  |  |  |
| Upload session | entità |  | Core library |  | The only upload session a device receives at a time, with one token per accepted file, kept in memory. | packages/core/src/http/server/common/session.rs | `[{"at": "packages/core/src/http/server/common/session.rs:30", "has": "struct UploadSessionV2"}]` |  |  |  |  |  |  |
| Cryptography | funzionalità |  | Core library |  | Certificates, fingerprints, checksums and signed tokens. | packages/core/src/crypto | `[{"at": "packages/core/src/crypto/cert.rs:32", "has": "generate_self_signed"}]` |  |  |  |  |  |  |
| Signaling client | funzionalità |  | Core library |  | The WebSocket client of the signaling server. | packages/core/src/webrtc/signaling.rs | `[{"at": "packages/core/src/webrtc/signaling.rs:199", "has": "connect_async"}]` |  |  |  |  |  |  |
| WebRTC transfer | funzionalità |  | Core library |  | Sending and receiving files over a WebRTC data channel; no caller starts it in this version. | packages/core/src/webrtc/webrtc.rs | `[{"at": "packages/core/src/webrtc/webrtc.rs:181", "has": "pub async fn send_offer"}]` |  |  |  |  |  |  |
| Event log | schermata |  | Command line client | Windows PC, Linux PC, Mac | The running log of the interactive mode, with the hotkeys and the Y/N/P question. | cli/src/ui.rs, cli/src/banner.rs, cli/src/app/keys.rs, cli/src/app/status.rs, cli/src/app/mod.rs | `[{"at": "cli/src/app/mod.rs:289", "has": "async fn run_interactive"}]` |  |  |  |  |  |  |
| Device list | schermata |  | Command line client | Windows PC, Linux PC, Mac | The overlay with the paired and the discovered devices: send, pair, unpair. | cli/src/device_list.rs, cli/src/app/devices.rs | `[{"at": "cli/src/app/devices.rs:14", "has": "open_device_list"}]` |  |  |  |  |  |  |
| File picker | schermata |  | Command line client | Windows PC, Linux PC, Mac | The overlay that picks the files to send or to share. | cli/src/picker.rs | `[{"at": "cli/src/picker.rs:77", "has": "pub fn open"}]` |  |  |  |  |  |  |
| Terminal sending | funzionalità |  | Command line client |  | The send task of the terminal client, interactive or headless. | cli/src/send_task.rs, cli/src/app/sending.rs, cli/src/app/headless.rs, cli/src/app/target.rs | `[{"at": "cli/src/send_task.rs:56", "has": "pub async fn run_send"}]` |  |  |  |  |  |  |
| Terminal receiving | funzionalità |  | Command line client |  | The incoming requests of the terminal client and their decision. | cli/src/app/receive.rs | `[{"at": "cli/src/app/receive.rs:117", "has": "handle_server_event"}]` |  |  |  |  |  |  |
| Terminal link sharing | funzionalità |  | Command line client |  | Serves files, or the upload page, to browsers from the terminal. | cli/src/app/web_link.rs | `[{"at": "cli/src/app/web_link.rs:37", "has": "toggle_web_share"}]` |  |  |  |  |  |  |
| Terminal discovery | funzionalità |  | Command line client |  | Starts the discovery and gives a hotkey to each device found. | cli/src/app/discovery.rs, cli/src/slots.rs | `[{"at": "cli/src/app/discovery.rs:18", "has": "handle_discovery"}]` |  |  |  |  |  |  |
| Terminal configuration file | filesystem |  | Command line client |  | config.toml: name, port and destination of the terminal client. | cli/src/storage/config.rs | `[{"at": "cli/src/storage/config.rs:65", "has": "config.toml"}]` |  |  |  |  |  |  |
| Terminal identity file | filesystem |  | Command line client |  | identity.pem: the certificate and the private key of the terminal client. | cli/src/storage/identity.rs | `[{"at": "cli/src/storage/identity.rs:29", "has": "identity.pem"}]` |  |  |  |  |  |  |
| Paired devices file | filesystem |  | Command line client |  | paired-v2.json: the devices whose requests are accepted without asking. | cli/src/storage/paired.rs | `[{"at": "cli/src/storage/paired.rs:83", "has": "paired-v2.json"}]` |  |  |  |  |  |  |
| Paired device | entità |  | Command line client | Paired devices file | A device the terminal user trusts, with its certificate fingerprint and addresses. | cli/src/storage/paired.rs::PairedDevice | `[{"at": "cli/src/storage/paired.rs:21", "has": "pub struct PairedDevice"}]` |  |  |  |  |  |  |
| Terminal destination folder | filesystem |  | Command line client |  | The folder where the terminal client saves the received files. | cli/src/util.rs::unique_path, cli/src/storage/config.rs | `[{"at": "cli/src/storage/config.rs:58", "has": "download_dir"}]` |  |  |  |  |  |  |
| Signaling peer | entità |  | Signaling server |  | A client connected to the signaling server, grouped by its address, kept in memory. | server/src/config/state.rs | `[{"at": "server/src/config/state.rs:10", "has": "pub struct ClientState"}]` |  |  |  |  |  |  |
| Peer relay | servizio o API |  | Signaling server |  | The WebSocket handler: joins, updates, offers, answers and departures. | server/src/controller | `[{"at": "server/src/controller/ws_controller.rs:53", "has": "pub async fn ws_handler"}]` |  |  |  |  |  | GET /v1/ws |
| Request count reset | lavoro a orario |  | Signaling server |  | Every hour clears the number of requests counted per address. | server/src/config/scheduler.rs | `[{"at": "server/src/config/scheduler.rs:11", "has": "0 0 * * * *"}]` |  |  |  |  |  |  |

## 4. Flows

### Device search in the local network

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Send, Nearby devices, Network isolates, Rust bridge, Discovery engine, Multicast sockets, Local network, HTTP client, Protocol routes, Discovered device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Send | opening the tab with no device found, or the scan button |

**Effects**

| node | what |
| --- | --- |
| Nearby devices | the devices shown in the Send tab |
| Local network | the announcement every other device hears |
| Protocol routes | this device registered on each device that answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Send | scan button | attiva | app/lib/pages/tabs/send_tab.dart:341 | StartSmartScan() |
| 2 | Send | Nearby devices | smart scan | chiama | app/lib/pages/tabs/send_tab_vm.dart:232 | StartSmartScan() |
| 3 | Nearby devices | Network isolates | favorites, interfaces and port | chiama | app/lib/provider/network/nearby_devices_provider.dart:219 | IsolateDiscoveryStagedScanAction |
| 4 | Network isolates | Rust bridge | staged discovery | chiama | packages/localsend_isolates/lib/src/task/discovery/discovery.dart:187 | discovery.discoverStaged |
| 5 | Rust bridge | Discovery engine | known addresses and interface addresses | chiama | packages/localsend_isolates/rust/src/api/discovery.rs:358 | .discover_staged( |
| 6 | Discovery engine | Multicast sockets | announcement | chiama | packages/core/src/discovery/mod.rs:234 | multicast.announce() |
| 7 | Multicast sockets | Local network | UDP announcement | trasferisce | packages/core/src/multicast/mod.rs:200 | socket.send_to |
| 8 | Discovery engine | HTTP client | register of this device | chiama | packages/core/src/discovery/mod.rs:165 | .register(protocol, host, port |
| 9 | HTTP client | Protocol routes | POST register to the peer | chiama | packages/core/src/http/client/v2.rs:93 | .post(&url) |
| 10 | Discovery engine | Discovered device | confirmed device | scrive | packages/core/src/discovery/mod.rs:191 | self.store.upsert |
| 11 | Discovered device | Network isolates | confirmed device | trasferisce | packages/localsend_isolates/lib/src/task/discovery/discovery.dart:102 | discovery.listen() |
| 12 | Network isolates | Nearby devices | device | trasferisce | app/lib/provider/network/nearby_devices_provider.dart:54 | IsolateDiscoveryListenAction |

### Answer to the announcement of a device

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, hardware |
| nodes | Local network, Multicast sockets, Discovery engine, HTTP client, Protocol routes, Discovered device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Local network | a multicast announcement |

**Effects**

| node | what |
| --- | --- |
| Discovered device | the peer stored with its address |
| Protocol routes | this device registered on the peer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Local network | Multicast sockets | UDP announcement of a peer | trasferisce | packages/core/src/multicast/mod.rs:342 | recv_from |
| 2 | Multicast sockets | Discovery engine | address and announcement | trasferisce | packages/core/src/discovery/mod.rs:477 | MulticastEvent::Discovered |
| 3 | Discovery engine | HTTP client | register of this device | chiama | packages/core/src/discovery/mod.rs:540 | .register(message.protocol |
| 4 | HTTP client | Protocol routes | POST register to the announcing peer | chiama | packages/core/src/http/client/v2.rs:93 | .post(&url) |
| 5 | Discovery engine | Discovered device | confirmed peer | scrive | packages/core/src/discovery/mod.rs:554 | state.found(device) |

### Registration of a device on the server

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Protocol routes, Rust bridge, Network isolates, Server control, File receiving, Discovery engine, Discovered device, Nearby devices |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Protocol routes | POST /api/localsend/v2/register |

**Effects**

| node | what |
| --- | --- |
| Discovered device | the peer stored |
| Nearby devices | the peer shown in the Send tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Protocol routes | Rust bridge | register event with the peer's information | trasferisce | packages/core/src/http/server/v2.rs:180 | ServerEventV2::Register |
| 2 | Rust bridge | Network isolates | register event | trasferisce | packages/localsend_isolates/lib/src/isolate/child/server_isolate.dart:457 | RsServerEvent_Register |
| 3 | Network isolates | Server control | server event | trasferisce | app/lib/provider/network/server/server_provider.dart:186 | events.listen |
| 4 | Server control | File receiving | register event | chiama | app/lib/provider/network/server/server_provider.dart:344 | onRegister |
| 5 | File receiving | Network isolates | device to add | chiama | app/lib/provider/network/server/controller/receive_controller.dart:63 | IsolateDiscoveryAddDeviceAction |
| 6 | Network isolates | Rust bridge | device to add | chiama | packages/localsend_isolates/lib/src/task/discovery/discovery.dart:224 | discovery.addDevice |
| 7 | Rust bridge | Discovery engine | device to add | chiama | packages/localsend_isolates/rust/src/api/discovery.rs:399 | .add_device( |
| 8 | Discovery engine | Discovered device | confirmed device | scrive | packages/core/src/discovery/mod.rs:396 | self.state.found(device) |
| 9 | Discovered device | Network isolates | confirmed device | trasferisce | packages/localsend_isolates/lib/src/task/discovery/discovery.dart:102 | discovery.listen() |
| 10 | Network isolates | Nearby devices | device | trasferisce | app/lib/provider/network/nearby_devices_provider.dart:56 | RegisterDeviceAction(device) |

### Manual search by address

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Send, Enter address, HTTP client, Rust bridge, Protocol routes, File sending |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Send | the address button |

**Effects**

| node | what |
| --- | --- |
| File sending | a send session to the device found |
| Protocol routes | the device at the address answers with its information |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Send | address button | attiva | app/lib/pages/tabs/send_tab.dart:186 | vm.onTapAddress |
| 2 | Send | Enter address | dialog | attiva | app/lib/pages/tabs/send_tab_vm.dart:80 | AddressInputDialog |
| 3 | Enter address | Rust bridge | register to each candidate address | chiama | app/lib/widget/dialogs/address_input_dialog.dart:79 | .register( |
| 4 | Rust bridge | HTTP client | register | chiama | packages/localsend_isolates/rust/src/api/http.rs:53 | .register(protocol, ip, port, payload) |
| 5 | HTTP client | Protocol routes | POST register to the address | chiama | packages/core/src/http/client/v2.rs:93 | .post(&url) |
| 6 | Send | File sending | device found and selected files | chiama | app/lib/pages/tabs/send_tab_vm.dart:85 | .startSession( |

### File choice for sending

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Send, File selection, Apps (APK), Selection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Send | a picker button |

**Effects**

| node | what |
| --- | --- |
| File selection | the files selected for sending |
| Selection | the selected files shown |
| Apps (APK) | the installed apps shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Send | picker button | attiva | app/lib/pages/tabs/send_tab.dart:75 | ref.global.dispatchAsync |
| 2 | Send | File selection | files, folder, text or media | chiama | app/lib/pages/tabs/send_tab.dart:76 | PickFileAction |
| 3 | File selection | Apps (APK) | app picker | attiva | app/lib/util/native/file_picker.dart:373 | ApkPickerPage |
| 4 | Send | Selection | selected files | attiva | app/lib/pages/tabs/send_tab.dart:133 | SelectedFilesPage |

### File sending to a device

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Send, File sending, Waiting for response, Transfer progress, Network isolates, Rust bridge, HTTP client, Protocol routes, Upload session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Send | a device in the list |

**Effects**

| node | what |
| --- | --- |
| Protocol routes | the files received by the other device |
| Transfer progress | the result of each file |
| Waiting for response | the wait, a refusal or an error |
| Upload session | the session on the receiver |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Send | chosen device | attiva | app/lib/pages/tabs/send_tab.dart:228 | vm.onTapDevice |
| 2 | Send | File sending | device and selected files | chiama | app/lib/pages/tabs/send_tab_vm.dart:162 | .startSession( |
| 3 | File sending | Waiting for response | send session | attiva | app/lib/provider/network/send_provider.dart:159 | SendPage |
| 4 | File sending | Rust bridge | offer of files | chiama | app/lib/provider/network/send_provider.dart:261 | client.prepareUpload |
| 5 | Rust bridge | HTTP client | offer of files and PIN | chiama | packages/localsend_isolates/rust/src/api/http.rs:75 | .prepare_upload( |
| 6 | HTTP client | Protocol routes | POST prepare-upload to the receiver | chiama | packages/core/src/http/client/v2.rs:175 | .post(&url) |
| 7 | Protocol routes | Upload session | session with one token per accepted file | scrive | packages/core/src/http/server/v2.rs:349 | SessionStateV2::Active |
| 8 | File sending | Transfer progress | accepted session | attiva | app/lib/provider/network/send_provider.dart:425 | ProgressPage |
| 9 | File sending | Network isolates | files with their tokens | chiama | app/lib/provider/network/send_provider.dart:621 | IsolateHttpUploadFilesAction |
| 10 | Network isolates | Rust bridge | content of one file | chiama | packages/localsend_isolates/lib/src/task/upload/http_upload.dart:35 | .upload( |
| 11 | Rust bridge | HTTP client | content of one file | chiama | packages/localsend_isolates/rust/src/api/http.rs:136 | .upload( |
| 12 | HTTP client | Protocol routes | POST upload to the receiver | trasferisce | packages/core/src/http/client/v2.rs:260 | self.client.post(&url).body(body) |
| 13 | Network isolates | File sending | progress and result of each file | trasferisce | app/lib/provider/network/send_provider.dart:641 | taskResult.events |

### File reception with confirmation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Protocol routes, Rust bridge, Network isolates, Server control, File receiving, Incoming request, Options, Transfer progress, Upload session, Received files, History entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Protocol routes | POST /api/localsend/v2/prepare-upload, then POST /api/localsend/v2/upload |
| controllo dell'interfaccia | Incoming request | the Accept button |

**Effects**

| node | what |
| --- | --- |
| Received files | the files saved |
| History entry | one entry per file |
| Transfer progress | the progress and the result |
| Upload session | the active session |
| Options | destination and names of the request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Protocol routes | Rust bridge | request with the offered files | trasferisce | packages/core/src/http/server/v2.rs:289 | v2.event_tx.send(event) |
| 2 | Rust bridge | Network isolates | request | trasferisce | packages/localsend_isolates/lib/src/isolate/child/server_isolate.dart:459 | RsServerEvent_PrepareUpload |
| 3 | Network isolates | Server control | server event | trasferisce | app/lib/provider/network/server/server_provider.dart:186 | events.listen |
| 4 | Server control | File receiving | request | chiama | app/lib/provider/network/server/server_provider.dart:347 | onPrepareUpload |
| 5 | File receiving | Incoming request | sender and files | attiva | app/lib/provider/network/server/controller/receive_controller.dart:234 | ReceivePage(receiveProvider) |
| 6 | User | Incoming request | acceptance | attiva | app/lib/pages/receive_page.dart:379 | onAccept |
| 7 | Incoming request | Options | options of the request | attiva | app/lib/pages/receive_page.dart:184 | ReceiveOptionsPage |
| 8 | Incoming request | File receiving | accepted files with their names | chiama | app/lib/provider/network/server/controller/receive_controller.dart:220 | acceptFileRequest(selectedFiles) |
| 9 | File receiving | Transfer progress | accepted session | attiva | app/lib/provider/network/server/controller/receive_controller.dart:212 | ProgressPage |
| 10 | File receiving | Network isolates | decision with destination and names | chiama | app/lib/provider/network/server/controller/receive_controller.dart:604 | IsolateHttpServerPrepareUploadDecisionAction |
| 11 | Network isolates | Rust bridge | accepted file ids, then the target of each file | chiama | packages/localsend_isolates/lib/src/isolate/child/server_isolate.dart:575 | respondPrepareUpload |
| 12 | Rust bridge | Protocol routes | decision | trasferisce | packages/localsend_isolates/rust/src/api/server.rs:500 | decision_tx |
| 13 | Protocol routes | Upload session | session with one token per accepted file | scrive | packages/core/src/http/server/v2.rs:349 | SessionStateV2::Active |
| 14 | Protocol routes | Received files | content of one file | scrive | packages/core/src/http/server/common/save.rs:131 | tokio::fs::File::create |
| 15 | File receiving | History entry | received file | scrive | app/lib/provider/network/server/controller/receive_controller.dart:357 | AddHistoryEntryAction |

### File reception without confirmation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Protocol routes, Rust bridge, Network isolates, Server control, File receiving, Setting, Favorite device, Transfer progress, Received files, History entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Protocol routes | POST /api/localsend/v2/prepare-upload with quick save on, or from a favorite device |

**Effects**

| node | what |
| --- | --- |
| Received files | the files saved |
| History entry | one entry per file |
| Transfer progress | the progress and the result |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Protocol routes | Rust bridge | request with the offered files | trasferisce | packages/core/src/http/server/v2.rs:289 | v2.event_tx.send(event) |
| 2 | Rust bridge | Network isolates | request | trasferisce | packages/localsend_isolates/lib/src/isolate/child/server_isolate.dart:459 | RsServerEvent_PrepareUpload |
| 3 | Network isolates | Server control | server event | trasferisce | app/lib/provider/network/server/server_provider.dart:186 | events.listen |
| 4 | Server control | File receiving | request | chiama | app/lib/provider/network/server/server_provider.dart:347 | onPrepareUpload |
| 5 | Setting | File receiving | quick save choice | legge | app/lib/provider/network/server/controller/receive_controller.dart:129 | settings.quickSave |
| 6 | Favorite device | File receiving | fingerprints of the favorites | legge | app/lib/provider/network/server/controller/receive_controller.dart:132 | favoritesProvider |
| 7 | File receiving | Transfer progress | accepted session | attiva | app/lib/provider/network/server/controller/receive_controller.dart:146 | ProgressPage |
| 8 | File receiving | Network isolates | acceptance of every file | chiama | app/lib/provider/network/server/controller/receive_controller.dart:604 | IsolateHttpServerPrepareUploadDecisionAction |
| 9 | Network isolates | Rust bridge | accepted file ids | chiama | packages/localsend_isolates/lib/src/isolate/child/server_isolate.dart:575 | respondPrepareUpload |
| 10 | Rust bridge | Protocol routes | decision | trasferisce | packages/localsend_isolates/rust/src/api/server.rs:500 | decision_tx |
| 11 | Protocol routes | Received files | content of one file | scrive | packages/core/src/http/server/common/save.rs:131 | tokio::fs::File::create |
| 12 | File receiving | History entry | received file | scrive | app/lib/provider/network/server/controller/receive_controller.dart:357 | AddHistoryEntryAction |

### Text message reception

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Protocol routes, Rust bridge, Network isolates, Server control, File receiving, Incoming request, History entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Protocol routes | POST /api/localsend/v2/prepare-upload with one text file and its preview |

**Effects**

| node | what |
| --- | --- |
| Incoming request | the message shown, to copy or open |
| History entry | the message in the history |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Protocol routes | Rust bridge | request whose only file carries the text | trasferisce | packages/core/src/http/server/v2.rs:289 | v2.event_tx.send(event) |
| 2 | Rust bridge | Network isolates | request | trasferisce | packages/localsend_isolates/lib/src/isolate/child/server_isolate.dart:459 | RsServerEvent_PrepareUpload |
| 3 | Network isolates | Server control | server event | trasferisce | app/lib/provider/network/server/server_provider.dart:186 | events.listen |
| 4 | Server control | File receiving | request | chiama | app/lib/provider/network/server/server_provider.dart:347 | onPrepareUpload |
| 5 | File receiving | History entry | message | scrive | app/lib/provider/network/server/controller/receive_controller.dart:170 | AddHistoryEntryAction |
| 6 | File receiving | Incoming request | text of the message | attiva | app/lib/provider/network/server/controller/receive_controller.dart:234 | ReceivePage(receiveProvider) |
| 7 | Incoming request | File receiving | acceptance of no file | chiama | app/lib/provider/network/server/controller/receive_controller.dart:197 | acceptFileRequest({}) |

### Cancellation of a transfer by the sender

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Transfer progress, File sending, Network isolates, Rust bridge, HTTP client, Protocol routes, Upload session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Transfer progress | the cancel button of a transfer being sent |

**Effects**

| node | what |
| --- | --- |
| Upload session | the session removed on the receiver |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Transfer progress | cancel button | attiva | app/lib/pages/progress_page.dart:538 | _exit(closeSession: true) |
| 2 | Transfer progress | File sending | session to cancel | chiama | app/lib/pages/progress_page.dart:172 | ref.notifier(sendProvider).cancelSession |
| 3 | File sending | Network isolates | cancel of the running uploads | chiama | app/lib/provider/network/send_provider.dart:770 | IsolateHttpUploadCancelAction |
| 4 | File sending | Rust bridge | session to cancel | chiama | app/lib/provider/network/send_provider.dart:731 | .cancel( |
| 5 | Network isolates | Rust bridge | cancellation token | chiama | packages/localsend_isolates/lib/src/isolate/child/upload_isolate.dart:133 | cancelToken?.cancel() |
| 6 | Rust bridge | HTTP client | session to cancel | chiama | packages/localsend_isolates/rust/src/api/http.rs:168 | .cancel(protocol, ip, port, session_id) |
| 7 | HTTP client | Protocol routes | POST cancel to the receiver | chiama | packages/core/src/http/client/v2.rs:301 | self.client.post(&url).send() |
| 8 | Protocol routes | Upload session | end of the session | scrive | packages/core/src/http/server/v2.rs:505 | *slot = None |

### Cancellation of a transfer by the receiver

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Transfer progress, Server control, File receiving, Network isolates, Rust bridge, HTTP client, Protocol routes, Upload session, File sending |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Transfer progress | the cancel button of a transfer being received |

**Effects**

| node | what |
| --- | --- |
| Upload session | the session removed on the receiver |
| File sending | the sender's session marked as cancelled by the receiver |
| Protocol routes | the cancel received by the sender |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Transfer progress | cancel button | attiva | app/lib/pages/progress_page.dart:538 | _exit(closeSession: true) |
| 2 | Transfer progress | Server control | session to cancel | chiama | app/lib/pages/progress_page.dart:166 | ref.notifier(serverProvider).cancelSession() |
| 3 | Server control | File receiving | session to cancel | chiama | app/lib/provider/network/server/server_provider.dart:273 | _receiveController.cancelSession() |
| 4 | File receiving | Network isolates | session to cancel | chiama | app/lib/provider/network/server/controller/receive_controller.dart:661 | IsolateHttpServerCancelSessionAction |
| 5 | Network isolates | Rust bridge | session to cancel | chiama | packages/localsend_isolates/lib/src/isolate/child/server_isolate.dart:582 | cancelSession(sessionId: cancelTask.sessionId) |
| 6 | Rust bridge | Upload session | end of the session | scrive | packages/localsend_isolates/rust/src/api/server.rs:669 | cancel_v2_session |
| 7 | File receiving | Rust bridge | notice to the sender | chiama | app/lib/provider/network/server/controller/receive_controller.dart:670 | .cancel( |
| 8 | Rust bridge | HTTP client | session to cancel | chiama | packages/localsend_isolates/rust/src/api/http.rs:168 | .cancel(protocol, ip, port, session_id) |
| 9 | HTTP client | Protocol routes | POST cancel to the sender | chiama | packages/core/src/http/client/v2.rs:301 | self.client.post(&url).send() |
| 10 | Protocol routes | Rust bridge | cancel event on the sender | trasferisce | packages/core/src/http/server/v2.rs:526 | ServerEventV2::CancelReceived |
| 11 | Rust bridge | Network isolates | cancel event | trasferisce | packages/localsend_isolates/lib/src/isolate/child/server_isolate.dart:522 | RsServerEvent_CancelReceived |
| 12 | Network isolates | Server control | server event | trasferisce | app/lib/provider/network/server/server_provider.dart:186 | events.listen |
| 13 | Server control | File receiving | cancel event | chiama | app/lib/provider/network/server/server_provider.dart:360 | onCancelReceived |
| 14 | File receiving | File sending | on the sender, the session cancelled by the receiver | chiama | app/lib/provider/network/server/controller/receive_controller.dart:494 | cancelSessionByReceiver |

### Retry of a failed file

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Transfer progress, File sending, Network isolates, Rust bridge, HTTP client, Protocol routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Transfer progress | the retry button of a failed file |

**Effects**

| node | what |
| --- | --- |
| Protocol routes | the file received again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Transfer progress | retry button | attiva | app/lib/pages/progress_page.dart:446 | onPressed |
| 2 | Transfer progress | File sending | file to send again | chiama | app/lib/pages/progress_page.dart:449 | .sendFile( |
| 3 | File sending | Network isolates | file with its token | chiama | app/lib/provider/network/send_provider.dart:621 | IsolateHttpUploadFilesAction |
| 4 | Network isolates | Rust bridge | content of the file | chiama | packages/localsend_isolates/lib/src/task/upload/http_upload.dart:35 | .upload( |
| 5 | Rust bridge | HTTP client | content of the file | chiama | packages/localsend_isolates/rust/src/api/http.rs:136 | .upload( |
| 6 | HTTP client | Protocol routes | POST upload to the receiver | trasferisce | packages/core/src/http/client/v2.rs:260 | self.client.post(&url).body(body) |

### Link sharing to a browser

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Send, Share via link, Server control, Custom web pages, Network isolates, Rust bridge, Web share routes, Download page, Browser visitor, Link sharing |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Send | the link send mode |
| controllo dell'interfaccia | Download page | the link opened in a browser |

**Effects**

| node | what |
| --- | --- |
| Download page | the files downloaded by the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Send | link send mode | attiva | app/lib/pages/tabs/send_tab.dart:422 | SendMode.link |
| 2 | Send | Share via link | selected files | attiva | app/lib/pages/tabs/send_tab_vm.dart:136 | WebSharePage(files: files) |
| 3 | Share via link | Server control | files, PIN and encryption choice | chiama | app/lib/pages/web_share_page.dart:76 | restartServerWithWebDownload |
| 4 | Server control | Link sharing | files to share | chiama | app/lib/provider/network/server/server_provider.dart:290 | buildWebDownloadState |
| 5 | Custom web pages | Server control | replacement pages | legge | app/lib/provider/network/server/server_provider.dart:145 | loadCustomWebPages |
| 6 | Server control | Network isolates | server start with the download mode | chiama | app/lib/provider/network/server/server_provider.dart:149 | IsolateHttpServerStartAction |
| 7 | Network isolates | Rust bridge | server start | chiama | packages/localsend_isolates/lib/src/task/server/http_server.dart:33 | startServer |
| 8 | Rust bridge | Web share routes | shared files and pages | attiva | packages/localsend_isolates/rust/src/api/server.rs:256 | start_with_port |
| 9 | Browser visitor | Download page | opened link | attiva | app/lib/pages/web_share_page.dart:195 | serverState.port |
| 10 | Download page | Web share routes | POST prepare-download and GET download | chiama | packages/core/assets/web/download.html:129 | makeRequest(initialUrl, 'POST' |
| 11 | Web share routes | Rust bridge | request of the browser | trasferisce | packages/core/src/http/server/web.rs:366 | web.event_tx.send(event) |
| 12 | Rust bridge | Network isolates | request of the browser | trasferisce | packages/localsend_isolates/lib/src/isolate/child/server_isolate.dart:529 | RsServerEvent_WebPrepareDownload |
| 13 | Network isolates | Server control | server event | trasferisce | app/lib/provider/network/server/server_provider.dart:186 | events.listen |
| 14 | Share via link | Server control | acceptance of the browser | chiama | app/lib/pages/web_share_page.dart:308 | acceptWebDownloadRequest |
| 15 | Link sharing | Network isolates | decision and file paths | chiama | app/lib/provider/network/server/controller/send_controller.dart:171 | IsolateHttpServerPrepareDownloadDecisionAction |
| 16 | Web share routes | Download page | list of files and their content | trasferisce | packages/core/src/http/server/web.rs:392 | file_list_response |

### Link reception from a browser

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Receive, Share via link, Server control, Network isolates, Rust bridge, Web share routes, Upload page, Browser visitor, Protocol routes, File receiving, Incoming request, Received files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Receive | the link button |
| controllo dell'interfaccia | Upload page | files chosen or dropped in the browser |

**Effects**

| node | what |
| --- | --- |
| Received files | the files uploaded by the browser, after the acceptance |
| Incoming request | the request of the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Receive | link button | attiva | app/lib/pages/tabs/receive_tab.dart:109 | onPressed |
| 2 | Receive | Share via link | receive mode | attiva | app/lib/pages/tabs/receive_tab.dart:110 | WebSharePage() |
| 3 | Share via link | Server control | upload mode and PIN | chiama | app/lib/pages/web_share_page.dart:90 | WebShareUpload(pin: webPin) |
| 4 | Server control | Network isolates | server start with the upload mode | chiama | app/lib/provider/network/server/server_provider.dart:149 | IsolateHttpServerStartAction |
| 5 | Network isolates | Rust bridge | server start | chiama | packages/localsend_isolates/lib/src/task/server/http_server.dart:33 | startServer |
| 6 | Rust bridge | Web share routes | upload page | attiva | packages/localsend_isolates/rust/src/api/server.rs:256 | start_with_port |
| 7 | Web share routes | Upload page | page | trasferisce | packages/core/src/http/server/web.rs:293 | UPLOAD_HTML |
| 8 | Browser visitor | Upload page | files | attiva | packages/core/assets/web/upload.html:205 | function startUpload |
| 9 | Upload page | Protocol routes | POST prepare-upload and POST upload | chiama | packages/core/assets/web/upload.html:247 | makeRequest(url, 'POST', body |
| 10 | Protocol routes | Rust bridge | request with the offered files | trasferisce | packages/core/src/http/server/v2.rs:289 | v2.event_tx.send(event) |
| 11 | Rust bridge | Network isolates | request | trasferisce | packages/localsend_isolates/lib/src/isolate/child/server_isolate.dart:459 | RsServerEvent_PrepareUpload |
| 12 | Network isolates | Server control | server event | trasferisce | app/lib/provider/network/server/server_provider.dart:186 | events.listen |
| 13 | Server control | File receiving | request | chiama | app/lib/provider/network/server/server_provider.dart:347 | onPrepareUpload |
| 14 | File receiving | Incoming request | sender and files | attiva | app/lib/provider/network/server/controller/receive_controller.dart:234 | ReceivePage(receiveProvider) |
| 15 | Protocol routes | Received files | content of one file | scrive | packages/core/src/http/server/common/save.rs:131 | tokio::fs::File::create |

### Favorite device registration

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Send, Favorites, Rust bridge, HTTP client, Protocol routes, Favorite device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Send | the favorites button, then add |

**Effects**

| node | what |
| --- | --- |
| Favorite device | the device stored |
| Protocol routes | the device answers with its fingerprint |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Send | favorites button | attiva | app/lib/pages/tabs/send_tab.dart:193 | vm.onTapFavorite |
| 2 | Send | Favorites | dialog | attiva | app/lib/pages/tabs/send_tab_vm.dart:95 | FavoritesDialog |
| 3 | Favorites | Rust bridge | register to the typed address | chiama | app/lib/widget/dialogs/favorite_edit_dialog.dart:202 | .register( |
| 4 | Rust bridge | HTTP client | register | chiama | packages/localsend_isolates/rust/src/api/http.rs:53 | .register(protocol, ip, port, payload) |
| 5 | HTTP client | Protocol routes | POST register to the device | chiama | packages/core/src/http/client/v2.rs:93 | .post(&url) |
| 6 | Favorites | Favorite device | device with its fingerprint | scrive | app/lib/widget/dialogs/favorite_edit_dialog.dart:214 | AddFavoriteAction |

### Device details with favorite choice

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Send, Device Details, Network isolates, Verify, Favorite device, Discovered device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Send | the details button of a device |

**Effects**

| node | what |
| --- | --- |
| Device Details | the addresses and the log of the device |
| Verify | the fingerprints to compare |
| Favorite device | the favorite changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Send | details of a device | attiva | app/lib/pages/tabs/send_tab.dart:227 | onDetailsTap |
| 2 | Send | Device Details | device | attiva | app/lib/pages/tabs/send_tab.dart:227 | DeviceDetailsPage(device: device) |
| 3 | Device Details | Network isolates | request of the discovery log | chiama | app/lib/pages/device_details_page.dart:40 | IsolateDiscoveryDeviceLogsAction |
| 4 | Discovered device | Network isolates | confirmations of the device | legge | packages/localsend_isolates/lib/src/task/discovery/discovery.dart:207 | discovery.deviceLogs |
| 5 | Network isolates | Device Details | discovery log | trasferisce | packages/localsend_isolates/lib/src/isolate/child/discovery_isolate.dart:152 | DiscoveryDeviceLogsTask |
| 6 | Device Details | Verify | fingerprint of the device | attiva | app/lib/pages/device_details_page.dart:91 | onTap: () async => await context.push( |
| 7 | Device Details | Favorite device | favorite removed | scrive | app/lib/pages/device_details_page.dart:54 | RemoveFavoriteAction |

### Reception history consultation

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Receive, History, History entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Receive | the history button |

**Effects**

| node | what |
| --- | --- |
| History | the list of what was received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Receive | history button | attiva | app/lib/pages/tabs/receive_tab.dart:163 | onPressed |
| 2 | Receive | History | page | attiva | app/lib/pages/tabs/receive_tab.dart:164 | ReceiveHistoryPage() |
| 3 | History entry | History | received files and messages | legge | app/lib/pages/receive_history_page.dart:65 | receiveHistoryProvider |

### Reception history removal

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, History, History entry, App settings store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | History | delete one entry, or the whole history |

**Effects**

| node | what |
| --- | --- |
| App settings store | the entries removed; the files stay |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | History | delete button | attiva | app/lib/pages/receive_history_page.dart:113 | receiveHistoryPage.deleteHistory |
| 2 | History | History entry | one entry or all of them | scrive | app/lib/pages/receive_history_page.dart:109 | RemoveAllHistoryEntriesAction |
| 3 | History entry | App settings store | remaining entries | scrive | app/lib/provider/receive_history_provider.dart:94 | setReceiveHistory([]) |

### Settings change with server restart

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | User, Settings, Network Interfaces, Language, Setting, Server control, Network isolates, Rust bridge, Protocol routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | a setting, then the restart button |

**Effects**

| node | what |
| --- | --- |
| Setting | the stored choice |
| Protocol routes | the server on the new port |
| Network Interfaces | the interfaces to use |
| Language | the languages to choose |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings | new value | attiva | app/lib/pages/tabs/settings_tab.dart:481 | settingsTab.network.encryption |
| 2 | Settings | Setting | new value | scrive | app/lib/pages/tabs/settings_tab.dart:208 | setReceivePin(newPin) |
| 3 | Settings | Network Interfaces | page | attiva | app/lib/pages/tabs/settings_tab.dart:462 | NetworkInterfacesPage() |
| 4 | Settings | Language | page | attiva | app/lib/pages/tabs/settings_tab_controller.dart:102 | LanguagePage() |
| 5 | Settings | Server control | restart with the new name, port and encryption | chiama | app/lib/pages/tabs/settings_tab_controller.dart:137 | _serverService.restartServer |
| 6 | Server control | Network isolates | stop, then start | chiama | app/lib/provider/network/server/server_provider.dart:233 | IsolateHttpServerStopAction |
| 7 | Network isolates | Rust bridge | server start | chiama | packages/localsend_isolates/lib/src/task/server/http_server.dart:33 | startServer |
| 8 | Rust bridge | Protocol routes | port, certificate and PIN | attiva | packages/localsend_isolates/rust/src/api/server.rs:256 | start_with_port |

### App start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | User, Startup, App settings store, Network isolates, Server control, Rust bridge, Protocol routes, Nearby devices |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Startup | the app opened |

**Effects**

| node | what |
| --- | --- |
| Protocol routes | the device ready to receive |
| Nearby devices | the discovery running |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Startup | opened app | attiva | app/lib/main.dart:28 | preInit(args) |
| 2 | App settings store | Startup | stored settings | legge | app/lib/config/init.dart:88 | PersistenceService.initialize |
| 3 | Startup | Network isolates | start of the isolates | attiva | app/lib/config/init.dart:190 | IsolateSetupAction |
| 4 | Startup | Server control | server from the settings | chiama | app/lib/config/init.dart:224 | startServerFromSettings |
| 5 | Server control | Network isolates | server start | chiama | app/lib/provider/network/server/server_provider.dart:149 | IsolateHttpServerStartAction |
| 6 | Network isolates | Rust bridge | server start and discovery start | chiama | packages/localsend_isolates/lib/src/task/server/http_server.dart:33 | startServer |
| 7 | Rust bridge | Protocol routes | port, certificate and PIN | attiva | packages/localsend_isolates/rust/src/api/server.rs:256 | start_with_port |
| 8 | Startup | Nearby devices | discovery listener | chiama | app/lib/config/init.dart:232 | StartDiscoveryListener |

### Handover to the running instance

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Startup, Network isolates, Show route, Rust bridge, Server control, File receiving, Desktop integration, File selection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Startup | a second start of the app on a computer |

**Effects**

| node | what |
| --- | --- |
| Desktop integration | the running window shown |
| File selection | the files of the arguments selected |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Startup | Network isolates | arguments and show token | chiama | app/lib/config/init.dart:105 | notifyRunningInstance |
| 2 | Network isolates | Show route | POST show on the loopback address | chiama | packages/localsend_isolates/lib/util/show_instance.dart:48 | client.postUrl(uri) |
| 3 | Show route | Rust bridge | arguments of the second instance | trasferisce | packages/core/src/http/server/internal.rs:78 | InternalEvent::Show |
| 4 | Rust bridge | Network isolates | show event | trasferisce | packages/localsend_isolates/lib/src/isolate/child/server_isolate.dart:545 | RsServerEvent_Show |
| 5 | Network isolates | Server control | server event | trasferisce | app/lib/provider/network/server/server_provider.dart:186 | events.listen |
| 6 | Server control | File receiving | show event | chiama | app/lib/provider/network/server/server_provider.dart:362 | onShow |
| 7 | File receiving | Desktop integration | window to show | chiama | app/lib/provider/network/server/controller/receive_controller.dart:507 | showFromTray() |
| 8 | File receiving | File selection | files of the arguments | chiama | app/lib/provider/network/server/controller/receive_controller.dart:518 | LoadSelectionFromArgsAction |

### Content shared from another app

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Android shell, iOS shell, macOS shell, Windows shell, Linux shell, Startup, File selection, Send |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Android shell | SEND or SEND_MULTIPLE intent |
| evento del sistema operativo | iOS shell | the share extension |
| evento del sistema operativo | macOS shell | files opened with the app, dropped on it or shared |
| avvio di un processo | Windows shell | the app started with paths (Send to, share target) |
| avvio di un processo | Linux shell | the app started with paths |

**Effects**

| node | what |
| --- | --- |
| File selection | the content selected for sending |
| Send | the Send tab shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android shell | Startup | share intent | trasferisce | app/lib/config/init.dart:291 | sharedMediaStream |
| 2 | iOS shell | Startup | media of the share extension | trasferisce | app/lib/config/init.dart:278 | getInitialSharedMedia |
| 3 | macOS shell | Startup | dropped or shared files and texts | trasferisce | app/lib/config/init.dart:245 | pendingFilesStream |
| 4 | Windows shell | Startup | paths in the command line | trasferisce | app/lib/config/init.dart:265 | _HandleAppStartArgumentsAction |
| 5 | Linux shell | Startup | paths in the command line | trasferisce | app/linux/my_application.cc:109 | dart_entrypoint_arguments |
| 6 | Startup | File selection | files and texts | chiama | app/lib/config/init.dart:343 | AddMessageAction(message: message) |
| 7 | Startup | Send | tab to show | attiva | app/lib/config/init.dart:354 | ChangeTabAction(HomeTab.send) |

### App opened from the quick settings tile

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, hardware |
| nodes | Android phone or tablet, Android shell, Startup |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Android phone or tablet | the tile tapped |

**Effects**

| node | what |
| --- | --- |
| Startup | the app in the foreground |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android phone or tablet | Android shell | tapped tile | attiva | app/android/app/src/main/AndroidManifest.xml:87 | QS_TILE |
| 2 | Android shell | Startup | launch of the app | attiva | app/android/app/src/main/kotlin/org/localsend/localsend_app/QuickTileService.kt:79 | getLaunchIntentForPackage |

### Start at login choice

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Settings, Desktop integration, Start at login entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | the start at login switch |

**Effects**

| node | what |
| --- | --- |
| Start at login entry | the entry written or removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings | start at login switch | attiva | app/lib/pages/tabs/settings_tab.dart:126 | vm.onToggleAutoStart |
| 2 | Settings | Desktop integration | new choice | chiama | app/lib/pages/tabs/settings_tab_controller.dart:109 | enableAutoStart |
| 3 | Desktop integration | Start at login entry | entry with the program path | scrive | app/lib/util/native/autostart_helper.dart:33 | writeAsStringSync |

### Send to menu entry

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Settings, Desktop integration, Send to shortcut |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | the context menu switch, on Windows |

**Effects**

| node | what |
| --- | --- |
| Send to shortcut | the shortcut written or removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings | context menu switch | attiva | app/lib/pages/tabs/settings_tab.dart:147 | vm.onToggleShowInContextMenu |
| 2 | Settings | Desktop integration | new choice | chiama | app/lib/pages/tabs/settings_tab_controller.dart:129 | enableContextMenu |
| 3 | Desktop integration | Send to shortcut | shortcut to the program | scrive | app/lib/util/native/context_menu_helper.dart:23 | Process.run('powershell' |

### Donation through the store

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | User, Settings, Donate, Purchases, App Store · in-app purchases, Google Play Billing |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Donate | a donation button |

**Effects**

| node | what |
| --- | --- |
| Purchases | the donation marked as bought |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings | donate button | attiva | app/lib/pages/tabs/settings_tab.dart:543 | settingsTab.other.donate |
| 2 | Settings | Donate | page | attiva | app/lib/pages/tabs/settings_tab.dart:545 | DonationPage() |
| 3 | Donate | Purchases | chosen amount | chiama | app/lib/pages/donation/donation_page_vm.dart:34 | PurchaseAction(item) |
| 4 | Purchases | App Store · in-app purchases | purchase on iOS and macOS | chiama | app/lib/provider/purchase_provider.dart:185 | buyNonConsumable |
| 5 | Purchases | Google Play Billing | purchase on Android | chiama | app/lib/provider/purchase_provider.dart:185 | buyNonConsumable |
| 6 | App Store · in-app purchases | Purchases | state of the purchase | trasferisce | app/lib/provider/purchase_provider.dart:28 | purchaseStream |
| 7 | Google Play Billing | Purchases | state of the purchase | trasferisce | app/lib/provider/purchase_provider.dart:28 | purchaseStream |

### Server recovery after suspension

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | iPhone or iPad, Android phone or tablet, Startup, Server control, Network isolates, Rust bridge, Protocol routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | iPhone or iPad | the app back in the foreground |
| evento del sistema operativo | Android phone or tablet | the app back in the foreground |

**Effects**

| node | what |
| --- | --- |
| Protocol routes | the server listening again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | iPhone or iPad | Startup | app resumed | attiva | app/lib/main.dart:66 | TargetPlatform.iOS, TargetPlatform.android |
| 2 | Android phone or tablet | Startup | app resumed | attiva | app/lib/main.dart:66 | TargetPlatform.iOS, TargetPlatform.android |
| 3 | Startup | Server control | check of the server | chiama | app/lib/main.dart:69 | ensureRunning |
| 4 | Server control | Network isolates | stop, then start, when the probe fails | chiama | app/lib/provider/network/server/server_provider.dart:401 | _restartDeadServer |
| 5 | Network isolates | Rust bridge | server start | chiama | packages/localsend_isolates/lib/src/task/server/http_server.dart:33 | startServer |
| 6 | Rust bridge | Protocol routes | port, certificate and PIN | attiva | packages/localsend_isolates/rust/src/api/server.rs:256 | start_with_port |

### Creation of the device identity

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Startup, Rust bridge, Cryptography, Device certificate, App settings store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Startup | the first start of the app |

**Effects**

| node | what |
| --- | --- |
| Cryptography | the certificate generated |
| Device certificate | the identity created |
| App settings store | the identity persisted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Startup | Rust bridge | request of a certificate | chiama | app/lib/util/security_helper.dart:6 | rust.generateSecurityContext |
| 2 | Rust bridge | Cryptography | request of a certificate | chiama | packages/localsend_isolates/rust/src/api/crypto.rs:26 | generate_security_context |
| 3 | Startup | Device certificate | new key pair and certificate | scrive | app/lib/provider/persistence_provider.dart:177 | generateSecurityContext |
| 4 | Device certificate | App settings store | stored security context | scrive | app/lib/provider/persistence_provider.dart:177 | prefs.setString(_securityContext |

### Reset of the device identity

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, About LocalSend, Debugging, Device certificate, Rust bridge, Cryptography, App settings store, Network isolates |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | About LocalSend | the debug button, then the certificate page |

**Effects**

| node | what |
| --- | --- |
| App settings store | the new identity stored |
| Network isolates | the running isolates updated with the new certificate |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | About LocalSend | debug button | attiva | app/lib/pages/about/about_page.dart:170 | DebugPage() |
| 2 | About LocalSend | Debugging | page | attiva | app/lib/pages/about/about_page.dart:170 | DebugPage() |
| 3 | Debugging | Device certificate | reset | chiama | app/lib/pages/debug/security_debug_page.dart:24 | ResetSecurityContextAction |
| 4 | Device certificate | Rust bridge | request of a certificate | chiama | app/lib/provider/security_provider.dart:33 | generateSecurityContext() |
| 5 | Rust bridge | Cryptography | request of a certificate | chiama | packages/localsend_isolates/rust/src/api/crypto.rs:26 | generate_security_context |
| 6 | Device certificate | App settings store | new key pair and certificate | scrive | app/lib/provider/security_provider.dart:34 | setSecurityContext |
| 7 | Device certificate | Network isolates | updated certificate | trasferisce | app/lib/provider/security_provider.dart:14 | IsolateSyncSecurityContextAction |

### Identity comparison between two devices

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Incoming request, Waiting for response, Verify |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Incoming request | the verify button |
| controllo dell'interfaccia | Waiting for response | the verify button |

**Effects**

| node | what |
| --- | --- |
| Verify | the two fingerprints, as icons or text |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Incoming request | verify button | attiva | app/lib/pages/receive_page.dart:177 | verifyPage.title |
| 2 | Incoming request | Verify | fingerprint of the sender | attiva | app/lib/pages/receive_page.dart:168 | context.push( |
| 3 | User | Waiting for response | verify button | attiva | app/lib/pages/send_page.dart:159 | verifyPage.title |
| 4 | Waiting for response | Verify | fingerprint of the receiver | attiva | app/lib/pages/send_page.dart:150 | context.push( |

### Transfer notification on Android

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico, hardware |
| nodes | File sending, File receiving, Network isolates, Android phone or tablet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | File sending | a session accepted by the receiver |
| cambio di un dato | File receiving | a request accepted |

**Effects**

| node | what |
| --- | --- |
| Android phone or tablet | the process kept alive and the progress in the notification |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | File sending | Network isolates | start of a transfer, then its progress | chiama | app/lib/provider/network/send_provider.dart:451 | TransferNotification.start |
| 2 | File receiving | Network isolates | start of a transfer, then its progress | chiama | app/lib/provider/network/server/controller/receive_controller.dart:594 | TransferNotification.start |
| 3 | Network isolates | Android phone or tablet | foreground service with its notification | attiva | packages/localsend_isolates/lib/util/foreground_service.dart:71 | FlutterForegroundTask.startService |

### Cache clearing

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Startup, App cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Startup | a start without shared content, on a mobile device |

**Effects**

| node | what |
| --- | --- |
| App cache | the temporary files deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Startup | App cache | temporary files to delete | scrive | app/lib/config/init.dart:309 | ClearCacheAction |

### Closing to the tray

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | User, Desktop integration, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop integration | the close button of the window |

**Effects**

| node | what |
| --- | --- |
| Desktop integration | the window hidden, or the app closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Desktop integration | closed window | attiva | app/lib/widget/watcher/window_watcher.dart:91 | onWindowClose |
| 2 | Setting | Desktop integration | minimize to tray choice | legge | app/lib/widget/watcher/window_watcher.dart:101 | minimizeToTray |

### Terminal start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Terminal user, Event log, Terminal configuration file, Terminal identity file, Paired devices file, Protocol routes, Discovery engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Event log | localsend-cli |

**Effects**

| node | what |
| --- | --- |
| Protocol routes | the terminal client ready to receive |
| Discovery engine | the discovery running |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Event log | command | attiva | cli/src/main.rs:69 | app::run(args) |
| 2 | Terminal configuration file | Event log | name, port and destination | legge | cli/src/storage/mod.rs:48 | config::load_with_fallback |
| 3 | Terminal identity file | Event log | certificate and private key | legge | cli/src/storage/mod.rs:50 | Identity::load_or_generate |
| 4 | Paired devices file | Event log | paired devices | legge | cli/src/storage/mod.rs:49 | PairedDevices::load |
| 5 | Event log | Protocol routes | start of the HTTP server | attiva | cli/src/app/mod.rs:130 | start_with_port |
| 6 | Event log | Discovery engine | start of the discovery | attiva | cli/src/app/mod.rs:151 | localsend::discovery::start |

### Device search from the terminal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Event log, Discovery engine, Multicast sockets, Local network, HTTP client, Protocol routes, Discovered device, Terminal discovery, Device list |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Event log | the start of the terminal client |
| controllo dell'interfaccia | Device list | D, the device list |

**Effects**

| node | what |
| --- | --- |
| Event log | the devices found, with their hotkeys |
| Device list | the devices to choose from |
| Local network | the announcement |
| Protocol routes | this device registered on the peers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event log | Discovery engine | paired addresses and interfaces | chiama | cli/src/app/mod.rs:197 | .discover_staged( |
| 2 | Discovery engine | Multicast sockets | announcement | chiama | packages/core/src/discovery/mod.rs:234 | multicast.announce() |
| 3 | Multicast sockets | Local network | UDP announcement | trasferisce | packages/core/src/multicast/mod.rs:200 | socket.send_to |
| 4 | Discovery engine | HTTP client | register of this device | chiama | packages/core/src/discovery/mod.rs:165 | .register(protocol, host, port |
| 5 | HTTP client | Protocol routes | POST register to the peer | chiama | packages/core/src/http/client/v2.rs:93 | .post(&url) |
| 6 | Discovery engine | Discovered device | confirmed device | scrive | packages/core/src/discovery/mod.rs:191 | self.store.upsert |
| 7 | Discovered device | Terminal discovery | discovery event | trasferisce | cli/src/app/mod.rs:399 | self.handle_discovery(event) |
| 8 | Terminal discovery | Event log | hotkey, name and address | trasferisce | cli/src/app/discovery.rs:51 | self.ui.log( |
| 9 | Discovered device | Device list | devices | legge | cli/src/app/devices.rs:54 | self.discovery.devices() |

### Interactive sending from the terminal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Event log, Device list, File picker, Terminal sending, HTTP client, Protocol routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Event log | a hotkey 1-9, or D for the device list |

**Effects**

| node | what |
| --- | --- |
| Protocol routes | the files received by the other device |
| Event log | the result |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Event log | hotkey of a device | attiva | cli/src/app/keys.rs:70 | Intent::PickDevice |
| 2 | Event log | Device list | overlay | attiva | cli/src/app/mod.rs:457 | Intent::OpenDeviceList |
| 3 | Device list | File picker | chosen device | attiva | cli/src/app/devices.rs:92 | self.open_picker |
| 4 | Event log | File picker | chosen device | attiva | cli/src/app/sending.rs:354 | self.open_picker |
| 5 | File picker | Terminal sending | picked files | chiama | cli/src/app/sending.rs:413 | self.start_send(&fingerprint, files) |
| 6 | Terminal sending | HTTP client | offer of files, then their content | chiama | cli/src/send_task.rs:123 | .prepare_upload( |
| 7 | HTTP client | Protocol routes | POST prepare-upload and POST upload to the receiver | trasferisce | packages/core/src/http/client/v2.rs:175 | .post(&url) |
| 8 | Terminal sending | Event log | progress and result | trasferisce | cli/src/send_task.rs:66 | AppEvent::SendEnded |

### Sending by command

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Terminal sending, Discovery engine, HTTP client, Protocol routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal sending | localsend-cli send --to |

**Effects**

| node | what |
| --- | --- |
| Protocol routes | the files or the message received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Terminal sending | target, files or text | attiva | cli/src/app/mod.rs:102 | headless::run |
| 2 | Terminal sending | Discovery engine | search of the target | chiama | cli/src/app/headless.rs:46 | spawn_staged_discovery |
| 3 | Discovery engine | Terminal sending | devices found | trasferisce | cli/src/app/headless.rs:115 | discovery.devices() |
| 4 | Terminal sending | HTTP client | offer of files or message, then the content | chiama | cli/src/send_task.rs:123 | .prepare_upload( |
| 5 | HTTP client | Protocol routes | POST prepare-upload and POST upload to the receiver | trasferisce | packages/core/src/http/client/v2.rs:175 | .post(&url) |

### File reception on the terminal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Protocol routes, Event log, Terminal receiving, Terminal user, Paired device, Terminal destination folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Protocol routes | POST /api/localsend/v2/prepare-upload, then POST /api/localsend/v2/upload |
| controllo dell'interfaccia | Event log | Y, N or P |

**Effects**

| node | what |
| --- | --- |
| Terminal destination folder | the files saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Protocol routes | Terminal receiving | request with the offered files | trasferisce | cli/src/app/mod.rs:397 | self.handle_server_event(event) |
| 2 | Paired device | Terminal receiving | fingerprints accepted without asking | legge | cli/src/app/receive.rs:155 | self.storage.paired.contains |
| 3 | Terminal receiving | Event log | question | trasferisce | cli/src/app/receive.rs:190 | Accept? Y/N/P |
| 4 | Terminal user | Event log | answer | attiva | cli/src/app/mod.rs:456 | Intent::Answer |
| 5 | Event log | Terminal receiving | answer | chiama | cli/src/app/mod.rs:456 | self.answer_pending(answer) |
| 6 | Terminal receiving | Protocol routes | decision, then the path of each file | trasferisce | cli/src/app/receive.rs:487 | PrepareUploadDecisionV2::Accept(ids) |
| 7 | Protocol routes | Terminal destination folder | content of one file | scrive | packages/core/src/http/server/common/save.rs:131 | tokio::fs::File::create |

### Device pairing

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Terminal user, Event log, Device list, Terminal receiving, Paired device, Paired devices file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Event log | P on a request, or D for the device list |

**Effects**

| node | what |
| --- | --- |
| Paired devices file | the trusted devices stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Event log | answer P | attiva | cli/src/app/mod.rs:456 | Intent::Answer |
| 2 | Event log | Terminal receiving | acceptance with pairing | chiama | cli/src/app/mod.rs:456 | self.answer_pending(answer) |
| 3 | Terminal receiving | Paired device | fingerprint, name and addresses of the sender | scrive | cli/src/app/receive.rs:463 | self.storage.paired.insert |
| 4 | Event log | Device list | overlay | attiva | cli/src/app/mod.rs:457 | Intent::OpenDeviceList |
| 5 | Device list | Paired device | device paired or unpaired | scrive | cli/src/app/devices.rs:117 | self.storage.paired.insert |
| 6 | Paired device | Paired devices file | paired devices | scrive | cli/src/storage/paired.rs:183 | std::fs::write |

### Link sharing from the terminal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Event log, File picker, Terminal link sharing, Web share routes, Download page, Browser visitor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Event log | W+S |
| controllo dell'interfaccia | Download page | the link opened in a browser |

**Effects**

| node | what |
| --- | --- |
| Download page | the files downloaded by the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Event log | W+S | attiva | cli/src/app/keys.rs:60 | Intent::ToggleWebShare |
| 2 | Event log | Terminal link sharing | toggle | chiama | cli/src/app/mod.rs:454 | self.toggle_web_share() |
| 3 | Terminal link sharing | File picker | overlay | attiva | cli/src/app/web_link.rs:60 | PickerTarget::WebShare |
| 4 | File picker | Terminal link sharing | picked files | chiama | cli/src/app/sending.rs:415 | self.enable_web_share(files) |
| 5 | Terminal link sharing | Web share routes | server restart without TLS, with the files | attiva | cli/src/app/web_link.rs:205 | start_with_port |
| 6 | Browser visitor | Download page | opened link | attiva | cli/src/app/web_link.rs:132 | Open in a browser |
| 7 | Download page | Web share routes | POST prepare-download and GET download | chiama | packages/core/assets/web/download.html:129 | makeRequest(initialUrl, 'POST' |
| 8 | Web share routes | Terminal link sharing | request of the browser | trasferisce | cli/src/app/mod.rs:398 | self.handle_web_event(event) |
| 9 | Web share routes | Download page | list of files and their content | trasferisce | packages/core/src/http/server/web.rs:392 | file_list_response |

### Link reception from the terminal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Event log, Terminal link sharing, Web share routes, Upload page, Browser visitor, Protocol routes, Terminal receiving, Terminal destination folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Event log | W+R |
| controllo dell'interfaccia | Upload page | files chosen or dropped in the browser |

**Effects**

| node | what |
| --- | --- |
| Terminal destination folder | the files uploaded by the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Event log | W+R | attiva | cli/src/app/keys.rs:61 | Intent::ToggleWebReceive |
| 2 | Event log | Terminal link sharing | toggle | chiama | cli/src/app/mod.rs:455 | self.toggle_web_receive() |
| 3 | Terminal link sharing | Web share routes | server restart without TLS, with the upload page | attiva | cli/src/app/web_link.rs:88 | CoreWebMode::Upload |
| 4 | Web share routes | Upload page | page | trasferisce | packages/core/src/http/server/web.rs:293 | UPLOAD_HTML |
| 5 | Browser visitor | Upload page | files | attiva | packages/core/assets/web/upload.html:205 | function startUpload |
| 6 | Upload page | Protocol routes | POST prepare-upload and POST upload | chiama | packages/core/assets/web/upload.html:247 | makeRequest(url, 'POST', body |
| 7 | Protocol routes | Terminal receiving | request with the offered files | trasferisce | cli/src/app/mod.rs:397 | self.handle_server_event(event) |
| 8 | Terminal receiving | Protocol routes | decision, then the path of each file | trasferisce | cli/src/app/receive.rs:487 | PrepareUploadDecisionV2::Accept(ids) |
| 9 | Protocol routes | Terminal destination folder | content of one file | scrive | packages/core/src/http/server/common/save.rs:131 | tokio::fs::File::create |

### Presence of peers on the signaling server

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| note | The server runs it for every client that connects. The app of this version does not: its constant webRTCEnabled is false. |
| nodes | Signaling client, Peer relay, Signaling peer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Peer relay | GET /v1/ws |

**Effects**

| node | what |
| --- | --- |
| Signaling client | the peers behind the same address |
| Signaling peer | the peer kept while it is connected |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signaling client | Peer relay | client information in the WebSocket address | chiama | packages/core/src/webrtc/signaling.rs:199 | connect_async |
| 2 | Peer relay | Signaling peer | connected peer | scrive | server/src/controller/ws_controller.rs:141 | tx_local_map.insert |
| 3 | Signaling peer | Peer relay | peers of the same address | legge | server/src/controller/ws_controller.rs:136 | peers = tx_local_map |
| 4 | Peer relay | Signaling client | hello with the peers; join to the others | trasferisce | server/src/controller/ws_controller.rs:166 | WsServerMessage::Hello |

### Relay of a connection offer

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| note | The server runs it for every offer or answer it gets. The app of this version sends none: its constant webRTCEnabled is false. |
| nodes | Signaling client, Peer relay, Signaling peer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Peer relay | an OFFER or ANSWER message of a connected peer |

**Effects**

| node | what |
| --- | --- |
| Signaling client | the session description delivered to the target |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signaling client | Peer relay | offer or answer for a peer | trasferisce | packages/core/src/webrtc/signaling.rs:387 | WsClientMessage::Offer |
| 2 | Signaling peer | Peer relay | channel of the target peer | legge | server/src/controller/ws_controller.rs:333 | tx_local_map.get(&target) |
| 3 | Peer relay | Signaling client | offer or answer to the target peer | trasferisce | server/src/controller/ws_controller.rs:359 | tx.try_send(server_message) |

### Hourly reset of the request counters

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Request count reset, Peer relay |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Request count reset | every hour, at minute 0 |

**Effects**

| node | what |
| --- | --- |
| Peer relay | the limit of requests per address starts again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Request count reset | Peer relay | empty counters per address | scrive | server/src/config/scheduler.rs:15 | clear() |

### Default port in three places

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Network isolates, Multicast sockets, Command line client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Network isolates | a new default port |

**Effects**

| node | what |
| --- | --- |
| Command line client | the same port in the app, the library and the terminal client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network isolates | Multicast sockets | 53317 | stessa informazione | packages/localsend_isolates/lib/constants.dart:14 | defaultPort = 53317 |
| 2 | Multicast sockets | Command line client | 53317 | stessa informazione | cli/src/storage/config.rs:34 | DEFAULT_PORT: u16 = 53317 |

### Version number in several files

| field | value |
| --- | --- |
| area | esercizio |
| types | dati, devops |
| nodes | App, Command line client, Release tooling |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | App | a new version in the app manifest |

**Effects**

| node | what |
| --- | --- |
| Command line client | the same version |
| Release tooling | the same version in the installer, the sparse package and the AppImage recipes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App | Command line client | 1.18.2 | stessa informazione | cli/Cargo.toml:3 | 1.18.2 |
| 2 | App | Release tooling | 1.18.2 | stessa informazione | support/scripts/compile_windows_exe-inno.iss:15 | 1.18.2 |

### Checks of a change

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Release tooling, App, Network isolates, Core library, Signaling server, Command line client, Rust bridge |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a push or a pull request on main |

**Effects**

| node | what |
| --- | --- |
| App | the result of the checks |
| Network isolates | the result of the tests |
| Core library | the result of the tests |
| Signaling server | the result of the tests |
| Rust bridge | the result of the check |
| Command line client | the result of the check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | push or pull request on main | attiva | .github/workflows/ci.yml:4 | push: |
| 2 | Github Actions | Release tooling | workflow | attiva | .github/workflows/ci.yml:1 | name: CI |
| 3 | Release tooling | App | format, analysis and tests | chiama | .github/workflows/ci.yml:59 | flutter test |
| 4 | Release tooling | Network isolates | tests | chiama | .github/workflows/ci.yml:65 | flutter test |
| 5 | Release tooling | Core library | lint and tests | chiama | .github/workflows/ci.yml:88 | cargo test --features full |
| 6 | Release tooling | Signaling server | tests | chiama | .github/workflows/ci.yml:90 | cargo test --package server |
| 7 | Release tooling | Rust bridge | check | chiama | .github/workflows/ci.yml:92 | --package rust_lib_localsend_app |
| 8 | Release tooling | Command line client | check | chiama | .github/workflows/ci.yml:92 | --package localsend-cli |

### Draft of a release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Release tooling, App, Command line client, Azure · Trusted Signing, GitHub · releases |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | the Release Draft workflow started by hand |

**Effects**

| node | what |
| --- | --- |
| GitHub · releases | the draft release with the packages |
| Azure · Trusted Signing | the signed Windows binaries |
| App | the packages of the app |
| Command line client | the packages of the terminal client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | started workflow | attiva | .github/workflows/release.yml:4 | workflow_dispatch |
| 2 | Github Actions | Release tooling | build workflows of each platform | attiva | .github/workflows/release.yml:11 | build_android_apk.yml |
| 3 | Release tooling | App | build of each package | chiama | .github/workflows/build_android_apk.yml:80 | flutter build apk --split-per-abi |
| 4 | Release tooling | Command line client | release build | chiama | .github/workflows/build_linux_cli.yml:41 | cargo build --release --package localsend-cli |
| 5 | Release tooling | Azure · Trusted Signing | Windows binaries to sign | chiama | .github/workflows/build_windows_exe.yml:88 | azure/trusted-signing-action |
| 6 | Release tooling | GitHub · releases | draft with the packages | scrive | .github/workflows/release.yml:90 | release-drafter/release-drafter |

### Publication on WinGet

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub · releases, Github Actions, WinGet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub · releases | a release published |

**Effects**

| node | what |
| --- | --- |
| WinGet | the new version in the package manager |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub · releases | Github Actions | released version | attiva | .github/workflows/winget.yml:4 | released |
| 2 | Github Actions | WinGet | installers of the app and of the terminal client | trasferisce | .github/workflows/winget.yml:17 | winget-releaser |

### Notarized packages for macOS

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Release tooling, App, Command line client, Apple · notary service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Release tooling | compile_mac_dmg.sh and compile_mac_cli.sh |

**Effects**

| node | what |
| --- | --- |
| Apple · notary service | the notarized packages |
| App | the macOS app |
| Command line client | the macOS binaries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Release tooling | script | attiva | support/scripts/compile_mac_dmg.sh:10 | fvm flutter build macos |
| 2 | Release tooling | App | macOS build | chiama | support/scripts/compile_mac_dmg.sh:10 | fvm flutter build macos |
| 3 | Release tooling | Command line client | macOS builds | chiama | support/scripts/compile_mac_cli.sh:10 | cargo build --release --package localsend-cli |
| 4 | Release tooling | Apple · notary service | signed disk image and archives | trasferisce | support/scripts/compile_mac_dmg.sh:46 | Sending to apple for notarization |

### Build without proprietary parts

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Release tooling, Purchases, App |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | the Android build |

**Effects**

| node | what |
| --- | --- |
| App | the Android packages without the store library |
| Purchases | the purchase code left out of the build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Release tooling | Android build workflow | attiva | .github/workflows/build_android_apk.yml:35 | remove_proprietary_dependencies.sh |
| 2 | Release tooling | Purchases | removal of the store purchases | scrive | support/scripts/remove_proprietary_dependencies.sh:24 | rm lib/provider/purchase_provider.dart |
| 3 | Release tooling | App | Android packages | chiama | .github/workflows/build_android_apk.yml:80 | flutter build apk --split-per-abi |

### Image of the signaling server

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Signaling server, Core library |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Signaling server | docker build |

**Effects**

| node | what |
| --- | --- |
| Signaling server | the image that runs the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Signaling server | docker build | attiva | server/Dockerfile:2 | docker build -f server/Dockerfile . |
| 2 | Signaling server | Core library | source of the library | usa | server/Dockerfile:8 | COPY packages/core |

### Download of the package signed by the store

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Release tooling, store.rg-adguard.net |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Release tooling | download_windows_msix.ps1 |

**Effects**

| node | what |
| --- | --- |
| Release tooling | the signed package on the maintainer's disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Release tooling | script | attiva | support/scripts/download_windows_msix.ps1:4 | msix_downloader.ps1 |
| 2 | Release tooling | store.rg-adguard.net | address of the store page | chiama | support/scripts/msix/msix_downloader.ps1:57 | UploadString |
| 3 | store.rg-adguard.net | Release tooling | download links | trasferisce | support/scripts/msix/msix_downloader.ps1:59 | The links were successfully received |

### Removal of old workflow runs

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | the Clear workflows workflow started by hand |

**Effects**

| node | what |
| --- | --- |
| Github Actions | the old runs deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | days and runs to keep | attiva | .github/workflows/clear_workflows.yml:48 | delete-workflow-runs |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| pub-workspace | . | pubspec.yaml |
| cargo-workspace | . | Cargo.toml |
| pub-package | app | app/pubspec.yaml |
| pub-package | packages/localsend_isolates | packages/localsend_isolates/pubspec.yaml |
| pub-package | packages/typed_isolates | packages/typed_isolates/pubspec.yaml |
| pub-package | packages/localsend_isolates/rust_builder | packages/localsend_isolates/rust_builder/pubspec.yaml |
| pub-package | packages/localsend_isolates/rust_builder/cargokit/build_tool | packages/localsend_isolates/rust_builder/cargokit/build_tool/pubspec.yaml |
| cargo-crate | packages/core | packages/core/Cargo.toml |
| cargo-crate | packages/localsend_isolates/rust | packages/localsend_isolates/rust/Cargo.toml |
| cargo-crate | server | server/Cargo.toml |
| cargo-crate | cli | cli/Cargo.toml |
| gradle-build | app/android | app/android/settings.gradle |
| gradle-project | app/android/app | app/android/app/build.gradle |
| gradle-build | packages/localsend_isolates/rust_builder/android | packages/localsend_isolates/rust_builder/android/build.gradle |
| xcode-project | app/ios | app/ios/Runner.xcodeproj/project.pbxproj |
| xcode-project | app/macos | app/macos/Runner.xcodeproj/project.pbxproj |
| cmake-project | app/linux | app/linux/CMakeLists.txt |
| cmake-project | app/windows | app/windows/CMakeLists.txt |
| cocoapods-pod | packages/localsend_isolates/rust_builder/ios | packages/localsend_isolates/rust_builder/ios/rust_lib_localsend_app.podspec |
| cocoapods-pod | packages/localsend_isolates/rust_builder/macos | packages/localsend_isolates/rust_builder/macos/rust_lib_localsend_app.podspec |
| cmake-project | packages/localsend_isolates/rust_builder/linux | packages/localsend_isolates/rust_builder/linux/CMakeLists.txt |
| cmake-project | packages/localsend_isolates/rust_builder/windows | packages/localsend_isolates/rust_builder/windows/CMakeLists.txt |

## 6. Modules

| name | root | tool | manifest | lockfile | workspace_members | languages | toolchains | technologies | start | test | lint | declared_name | vendored | aggregates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| _localsend_workspace | . | pub | pubspec.yaml | pubspec.lock | app, packages/localsend_isolates, packages/typed_isolates |  | `[{"tool": "dart", "version": "^3.11.0", "declared_in": "pubspec.yaml"}, {"tool": "flutter", "version": "3.41.9", "declared_in": ".fvmrc"}]` | pub, fvm |  |  |  |  |  |  |
|  | . | cargo | Cargo.toml | Cargo.lock | cli, packages/core, packages/localsend_isolates/rust, server |  | `[{"tool": "rust", "version": "1.97.1", "declared_in": "rust-toolchain.toml"}]` | cargo, rust |  |  |  |  |  |  |
| localsend_app | app | pub | app/pubspec.yaml | pubspec.lock |  | dart | `[{"tool": "flutter", "version": "^3.41.0", "declared_in": "app/pubspec.yaml"}, {"tool": "dart", "version": "^3.11.0", "declared_in": "app/pubspec.yaml"}, {"tool": "flutter", "version": "3.41.9", "declared_in": ".fvmrc"}, {"tool": "flutter", "version": "3.41.9", "declared_in": ".github/workflows/ci.yml"}]` | dart, pub, fvm, flutter, flutter-test, dart-test, refena, dart-mappable, routerino, slang, freezed, mockito, flutter_gen, build_runner, shared_preferences, in_app_purchase, flutter_lints, window_manager, tray_manager, win32_registry, yaru | `{"command": "flutter run", "declared_in": "README.md", "port": 53317}` | `{"command": "flutter test", "declared_in": ".github/workflows/ci.yml"}` | `{"command": "flutter analyze", "declared_in": ".github/workflows/ci.yml"}` |  |  |  |
| localsend_isolates | packages/localsend_isolates | pub | packages/localsend_isolates/pubspec.yaml | pubspec.lock |  | dart | `[{"tool": "flutter", "version": "^3.41.0", "declared_in": "packages/localsend_isolates/pubspec.yaml"}, {"tool": "dart", "version": "^3.11.0", "declared_in": "packages/localsend_isolates/pubspec.yaml"}]` | dart, pub, flutter, flutter-test, refena, dart-mappable, flutter-rust-bridge, freezed, build_runner, flutter_lints, flutter_foreground_task, gal |  | `{"command": "flutter test", "declared_in": ".github/workflows/ci.yml"}` |  |  |  |  |
| typed_isolates | packages/typed_isolates | pub | packages/typed_isolates/pubspec.yaml | pubspec.lock |  | dart | `[{"tool": "dart", "version": "^3.5.0", "declared_in": "packages/typed_isolates/pubspec.yaml"}]` | dart, pub, lints |  |  |  |  |  |  |
|  | packages/localsend_isolates/rust_builder | pub | packages/localsend_isolates/rust_builder/pubspec.yaml |  |  | ruby, cmake, c | `[{"tool": "dart", "version": ">=3.3.0 <4.0.0", "declared_in": "packages/localsend_isolates/rust_builder/pubspec.yaml"}, {"tool": "flutter", "version": ">=3.3.0", "declared_in": "packages/localsend_isolates/rust_builder/pubspec.yaml"}]` | dart, pub, flutter, flutter-test, cargokit, ffi, ffigen, cocoapods, cmake, flutter_lints |  |  |  | rust_lib_localsend_app |  |  |
| build_tool | packages/localsend_isolates/rust_builder/cargokit/build_tool | pub | packages/localsend_isolates/rust_builder/cargokit/build_tool/pubspec.yaml | packages/localsend_isolates/rust_builder/cargokit/build_tool/pubspec.lock |  | dart | `[{"tool": "dart", "version": ">=3.0.0 <4.0.0", "declared_in": "packages/localsend_isolates/rust_builder/cargokit/build_tool/pubspec.yaml"}]` | dart, pub, cargokit, dart-test, lints |  |  |  |  | copy of Cargokit |  |
| localsend | packages/core | cargo | packages/core/Cargo.toml | Cargo.lock |  | rust, html, javascript, css | `[{"tool": "rust", "version": "1.97.1", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, tokio, hyper, serde, reqwest, rustls, rcgen, x509-parser, ed25519-dalek, rsa, sha2, socket2, webrtc, tokio-tungstenite, tracing |  | `{"command": "cargo test --features full", "declared_in": ".github/workflows/ci.yml"}` | `{"command": "cargo clippy --features full --all-targets", "declared_in": ".github/workflows/ci.yml"}` |  |  |  |
|  | packages/localsend_isolates/rust | cargo | packages/localsend_isolates/rust/Cargo.toml | Cargo.lock |  | rust | `[{"tool": "rust", "version": "1.97.1", "declared_in": "rust-toolchain.toml"}, {"tool": "rust", "version": "1.97.1", "declared_in": "packages/localsend_isolates/rust-toolchain.toml"}]` | rust, cargo, flutter-rust-bridge, tokio, tracing |  |  |  | rust_lib_localsend_app |  |  |
| server | server | cargo | server/Cargo.toml | Cargo.lock |  | rust | `[{"tool": "rust", "version": "1.97.1", "declared_in": "rust-toolchain.toml"}, {"tool": "rust", "version": "1.97", "declared_in": "server/Dockerfile"}]` | rust, cargo, axum, tokio, serde, tokio-cron-scheduler, tracing, docker | `{"command": "/server", "declared_in": "server/Dockerfile", "port": 3000}` | `{"command": "cargo test --package server", "declared_in": ".github/workflows/ci.yml"}` |  |  |  |  |
| localsend-cli | cli | cargo | cli/Cargo.toml | Cargo.lock |  | rust | `[{"tool": "rust", "version": "1.97.1", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, tokio, clap, ratatui, serde, crossterm, rcgen, toml | `{"command": "cargo run --package localsend-cli", "declared_in": "cli/Cargo.toml", "port": 53317}` | `{"command": "cargo test --package localsend-cli", "declared_in": "cli/Cargo.toml"}` |  |  |  |  |
|  | app/android | gradle | app/android/settings.gradle |  |  | groovy | `[{"tool": "gradle", "version": "8.13", "declared_in": "app/android/gradle/wrapper/gradle-wrapper.properties"}]` | gradle, flutter |  |  |  |  |  | :app |
| :app | app/android/app | gradle | app/android/app/build.gradle |  |  | kotlin | `[{"tool": "gradle", "version": "8.13", "declared_in": "app/android/gradle/wrapper/gradle-wrapper.properties"}, {"tool": "android-gradle-plugin", "version": "8.12.1", "declared_in": "app/android/settings.gradle"}, {"tool": "kotlin", "version": "2.2.0", "declared_in": "app/android/settings.gradle"}, {"tool": "java", "version": "17", "declared_in": "app/android/app/build.gradle"}]` | android, gradle, flutter, kotlin |  |  |  |  |  |  |
|  | packages/localsend_isolates/rust_builder/android | gradle | packages/localsend_isolates/rust_builder/android/build.gradle |  |  | groovy | `[{"tool": "android-gradle-plugin", "version": "7.3.0", "declared_in": "packages/localsend_isolates/rust_builder/android/build.gradle"}, {"tool": "java", "version": "1.8", "declared_in": "packages/localsend_isolates/rust_builder/android/build.gradle"}]` | android, gradle, cargokit |  |  |  | rust_lib_localsend_app |  |  |
|  | app/ios | xcode | app/ios/Runner.xcodeproj/project.pbxproj | app/ios/Podfile.lock |  | swift | `[{"tool": "ios", "version": "13.0", "declared_in": "app/ios/Podfile"}, {"tool": "swift", "version": "5.0", "declared_in": "app/ios/Runner.xcodeproj/project.pbxproj"}]` | swift, xcode, flutter, cocoapods |  |  |  |  |  |  |
|  | app/macos | xcode | app/macos/Runner.xcodeproj/project.pbxproj | app/macos/Podfile.lock |  | swift | `[{"tool": "macos", "version": "11.0", "declared_in": "app/macos/Podfile"}]` | swift, xcode, flutter, cocoapods, swiftpm |  |  |  |  |  |  |
|  | app/linux | cmake | app/linux/CMakeLists.txt |  |  | cpp | `[{"tool": "cmake", "version": "3.10", "declared_in": "app/linux/CMakeLists.txt"}]` | flutter, gtk, cmake |  |  |  | runner |  |  |
|  | app/windows | cmake | app/windows/CMakeLists.txt |  |  | cpp | `[{"tool": "cmake", "version": "3.14", "declared_in": "app/windows/CMakeLists.txt"}]` | flutter, cmake, win32, winrt, msix |  |  |  | localsend_app |  |  |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| pub path dependency | localsend_app | localsend_isolates |  | app/pubspec.yaml:38 |  |
| pub path dependency | localsend_isolates | packages/localsend_isolates/rust_builder |  | packages/localsend_isolates/pubspec.yaml:26 |  |
| pub path dependency | localsend_isolates | typed_isolates |  | packages/localsend_isolates/pubspec.yaml:28 |  |
| generated binding (flutter_rust_bridge) | localsend_isolates | packages/localsend_isolates/rust | packages/localsend_isolates/flutter_rust_bridge.yaml:2 | packages/localsend_isolates/lib/util/rust_init.dart:19 |  |
| cargo path dependency | packages/localsend_isolates/rust | localsend |  | packages/localsend_isolates/rust/Cargo.toml:16 |  |
| cargo path dependency | server | localsend |  | server/Cargo.toml:11 |  |
| cargo path dependency | localsend-cli | localsend |  | cli/Cargo.toml:11 |  |
| native build (Cargokit) | packages/localsend_isolates/rust_builder | packages/localsend_isolates/rust |  | packages/localsend_isolates/rust_builder/linux/CMakeLists.txt:11 |  |
| native build (Cargokit) | packages/localsend_isolates/rust_builder/android | packages/localsend_isolates/rust |  | packages/localsend_isolates/rust_builder/android/build.gradle:54 |  |
| build script | packages/localsend_isolates/rust_builder | build_tool |  | packages/localsend_isolates/rust_builder/cargokit/run_build_tool.sh:15 |  |
| build script | packages/localsend_isolates/rust_builder/android | build_tool |  | packages/localsend_isolates/rust_builder/android/build.gradle:52 |  |
| Flutter plugin platform | packages/localsend_isolates/rust_builder | packages/localsend_isolates/rust_builder/android |  | packages/localsend_isolates/rust_builder/pubspec.yaml:25 |  |
| gradle include | app/android | :app |  | app/android/settings.gradle:25 |  |
| flutter source | :app | localsend_app |  | app/android/app/build.gradle:87 |  |
| websocket | localsend_app | server | app/lib/provider/network/webrtc/signaling_provider.dart:22 | app/lib/provider/network/webrtc/signaling_provider.dart:90 | wss://public.localsend.org/v1/ws, a deployment of this crate; not reached in this version (webRTCEnabled is false) |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url | reached |
| --- | --- | --- | --- | --- | --- | --- |
|  | servizio o API | app/pubspec.yaml:35 | app-store | app/lib/provider/purchase_provider.dart::PurchaseAction, app/lib/provider/purchase_provider.dart::FetchPricesAction, app/lib/provider/purchase_provider.dart::PurchaseRestoreAction |  |  |
| Google Play Billing | servizio o API | app/pubspec.yaml:35 |  | app/lib/provider/purchase_provider.dart::PurchaseAction, app/lib/provider/purchase_provider.dart::FetchPricesAction, app/lib/provider/purchase_provider.dart::PurchaseRestoreAction |  |  |
| STUN | servizio o API | app/lib/provider/network/webrtc/signaling_provider.dart:54 |  | packages/core/src/webrtc/webrtc.rs::create_peer_connection | stun:stun.localsend.org:3478 | no |
|  | servizio o API | .github/workflows | github.actions |  |  |  |
|  | servizio o API | .github/workflows/release.yml:90, .github/workflows/winget.yml:4 | github |  |  |  |
| Azure Trusted Signing | servizio o API | .github/workflows/build_windows_exe.yml:62, .github/workflows/build_windows_exe.yml:88, .github/workflows/build_windows_cli_exe.yml:61, .github/workflows/build_windows_zip_x64.yml:69, .github/workflows/build_windows_zip_arm64.yml:89 | azure |  |  |  |
| Apple notary service | servizio o API | support/scripts/compile_mac_dmg.sh:54, support/scripts/compile_mac_cli.sh:33 | apple |  |  |  |
| WinGet | servizio o API | .github/workflows/winget.yml:17, .github/workflows/winget.yml:24 |  |  |  |  |
| store.rg-adguard.net | servizio o API | support/scripts/msix/msix_downloader.ps1:52 |  | support/scripts/msix/msix_downloader.ps1:57 | https://store.rg-adguard.net/api/GetFiles |  |

## 9. Entry points

### route

| module | method | path | handler | at | upgrade |
| --- | --- | --- | --- | --- | --- |
| localsend | GET | / | packages/core/src/http/server/web.rs::index | packages/core/src/http/server/mod.rs:629 |  |
| localsend | GET | /i18n.json | packages/core/src/http/server/web.rs::i18n | packages/core/src/http/server/mod.rs:630 |  |
| localsend | POST | /api/localsend/v2/prepare-download | packages/core/src/http/server/web.rs::prepare_download | packages/core/src/http/server/mod.rs:631 |  |
| localsend | GET | /api/localsend/v2/download | packages/core/src/http/server/web.rs::download | packages/core/src/http/server/mod.rs:634 |  |
| localsend | POST | /api/localsend/v2/register | packages/core/src/http/server/v2.rs::register | packages/core/src/http/server/mod.rs:637 |  |
| localsend | GET | /api/localsend/v1/info | packages/core/src/http/server/v2.rs::info | packages/core/src/http/server/mod.rs:647 |  |
| localsend | GET | /api/localsend/v2/info | packages/core/src/http/server/v2.rs::info | packages/core/src/http/server/mod.rs:647 |  |
| localsend | POST | /api/localsend/v2/prepare-upload | packages/core/src/http/server/v2.rs::prepare_upload | packages/core/src/http/server/mod.rs:654 |  |
| localsend | POST | /api/localsend/v2/upload | packages/core/src/http/server/v2.rs::upload | packages/core/src/http/server/mod.rs:661 |  |
| localsend | POST | /api/localsend/v2/cancel | packages/core/src/http/server/v2.rs::cancel | packages/core/src/http/server/mod.rs:668 |  |
| localsend | POST | /api/localsend/v2/show | packages/core/src/http/server/internal.rs::show | packages/core/src/http/server/mod.rs:676 |  |
| localsend | POST | /api/localsend/v3/nonce | packages/core/src/http/server/v3.rs::nonce_exchange | packages/core/src/http/server/mod.rs:677 |  |
| localsend | POST | /api/localsend/v3/register | packages/core/src/http/server/v3.rs::register | packages/core/src/http/server/mod.rs:682 |  |
| server | GET | /v1/ws | server/src/controller/ws_controller.rs::ws_handler | server/src/main.rs:32 | websocket |

### page

| module | template | title | rendered_by | at | holds | also | route | when |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| localsend_app | app/lib/pages/home_page.dart |  | app/lib/main.dart:98 | app/lib/pages/home_page.dart:39 | Receive, Send, Settings |  |  |  |
| localsend_app | app/lib/pages/tabs/receive_tab.dart | Receive | app/lib/pages/home_page.dart:146 | app/lib/pages/tabs/receive_tab.dart:24 |  |  |  |  |
| localsend_app | app/lib/pages/tabs/send_tab.dart | Send | app/lib/pages/home_page.dart:147 | app/lib/pages/tabs/send_tab.dart:41 |  |  |  |  |
| localsend_app | app/lib/pages/tabs/settings_tab.dart | Settings | app/lib/pages/home_page.dart:148 | app/lib/pages/tabs/settings_tab.dart:37 |  |  |  |  |
| localsend_app | app/lib/pages/receive_page.dart |  | app/lib/provider/network/server/controller/receive_controller.dart:234 | app/lib/pages/receive_page.dart:54 |  | a message of the history (receive_history_page.dart:162); the WebRTC receiver, not reached |  |  |
| localsend_app | app/lib/pages/receive_options_page.dart | Options | app/lib/pages/receive_page.dart:184 | app/lib/pages/receive_options_page.dart:17 |  |  |  |  |
| localsend_app | app/lib/pages/send_page.dart |  | app/lib/provider/network/send_provider.dart:159 | app/lib/pages/send_page.dart:25 |  | the Send tab in the multiple mode (send_tab_vm.dart:174) |  |  |
| localsend_app | app/lib/pages/progress_page.dart |  | app/lib/provider/network/send_provider.dart:425 | app/lib/pages/progress_page.dart:38 |  | the acceptance of a request (receive_controller.dart:146 and 212) and the Send tab (send_tab_vm.dart:186) |  |  |
| localsend_app | app/lib/pages/web_share_page.dart | Share via link / Receive via link | app/lib/pages/tabs/send_tab_vm.dart:136 | app/lib/pages/web_share_page.dart:30 |  | the Receive tab (receive_tab.dart:110) |  |  |
| localsend_app | app/lib/pages/receive_history_page.dart | History | app/lib/pages/tabs/receive_tab.dart:164 | app/lib/pages/receive_history_page.dart:45 |  |  |  |  |
| localsend_app | app/lib/pages/selected_files_page.dart | Selection | app/lib/pages/tabs/send_tab.dart:133 | app/lib/pages/selected_files_page.dart:16 |  |  |  |  |
| localsend_app | app/lib/pages/apk_picker_page.dart | Apps (APK) | app/lib/util/native/file_picker.dart:373 | app/lib/pages/apk_picker_page.dart:16 |  |  |  |  |
| localsend_app | app/lib/pages/device_details_page.dart | Device Details | app/lib/pages/tabs/send_tab.dart:227 | app/lib/pages/device_details_page.dart:21 |  |  |  |  |
| localsend_app | app/lib/pages/verify_page.dart | Verify | app/lib/pages/receive_page.dart:168 | app/lib/pages/verify_page.dart:36 |  | send_page.dart:150 and device_details_page.dart:91 |  |  |
| localsend_app | app/lib/pages/troubleshoot_page.dart | Troubleshoot | app/lib/pages/tabs/send_tab.dart:237 | app/lib/pages/troubleshoot_page.dart:15 |  |  |  |  |
| localsend_app | app/lib/pages/settings/network_interfaces_page.dart | Network Interfaces | app/lib/pages/tabs/settings_tab.dart:462 | app/lib/pages/settings/network_interfaces_page.dart:14 |  |  |  |  |
| localsend_app | app/lib/pages/language_page.dart | Language | app/lib/pages/tabs/settings_tab_controller.dart:102 | app/lib/pages/language_page.dart:8 |  |  |  |  |
| localsend_app | app/lib/pages/about/about_page.dart | About LocalSend | app/lib/pages/tabs/settings_tab.dart:538 | app/lib/pages/about/about_page.dart:20 |  |  |  |  |
| localsend_app | app/lib/pages/donation/donation_page.dart | Donate | app/lib/pages/tabs/settings_tab.dart:545 | app/lib/pages/donation/donation_page.dart:12 |  |  |  |  |
| localsend_app | app/lib/pages/changelog_page.dart | Changelog | app/lib/pages/tabs/settings_tab.dart:608 | app/lib/pages/changelog_page.dart:8 |  |  |  |  |
| localsend_app | app/lib/pages/whats_new_page.dart | What's new in {version} | app/lib/config/init.dart:316 | app/lib/pages/whats_new_page.dart:7 |  |  |  |  |
| localsend_app | app/lib/pages/debug/debug_page.dart | Debugging | app/lib/pages/about/about_page.dart:170 | app/lib/pages/debug/debug_page.dart:16 |  |  |  |  |
| localsend_app | app/lib/pages/debug/security_debug_page.dart | Security Debugging | app/lib/pages/debug/debug_page.dart:69 | app/lib/pages/debug/security_debug_page.dart:7 |  |  |  |  |
| localsend_app | app/lib/pages/debug/discovery_debug_page.dart | Discovery Debugging | app/lib/pages/debug/debug_page.dart:73 | app/lib/pages/debug/discovery_debug_page.dart:13 |  |  |  |  |
| localsend_app | app/lib/pages/debug/http_logs_page.dart | HTTP Logs | app/lib/pages/debug/debug_page.dart:77 | app/lib/pages/debug/http_logs_page.dart:12 |  |  |  |  |
| localsend | packages/core/assets/web/download.html | download page | packages/core/src/http/server/web.rs:288 | packages/core/src/http/server/web.rs:68 |  |  | / | files are shared via link |
| localsend | packages/core/assets/web/upload.html | upload page | packages/core/src/http/server/web.rs:293 | packages/core/src/http/server/web.rs:69 |  |  | / | receiving via link |
| localsend | packages/core/assets/web/error-403.html | error page | packages/core/src/http/server/web.rs::error_403_page | packages/core/src/http/server/web.rs:70 |  |  | / | no link is active |

### action

| module | label | in | at | does | also | handler |
| --- | --- | --- | --- | --- | --- | --- |
| localsend_app | Navigation (Receive, Send, Settings) | app/lib/pages/home_page.dart | app/lib/pages/home_page.dart:114 | changes the tab | the bottom bar, home_page.dart:175 |  |
| localsend_app | Dropped files and folders | app/lib/pages/home_page.dart | app/lib/pages/home_page.dart:85 | adds them to the selection and shows the Send tab |  |  |
| localsend_app | Receive via link | app/lib/pages/tabs/receive_tab.dart | app/lib/pages/tabs/receive_tab.dart:109 | opens the link page in receive mode |  |  |
| localsend_app | History | app/lib/pages/tabs/receive_tab.dart | app/lib/pages/tabs/receive_tab.dart:163 | opens the history |  |  |
| localsend_app | Picker button (file, folder, text, clipboard, media, app) | app/lib/pages/tabs/send_tab.dart | app/lib/pages/tabs/send_tab.dart:75 | PickFileAction |  |  |
| localsend_app | Clear selection | app/lib/pages/tabs/send_tab.dart | app/lib/pages/tabs/send_tab.dart:100 | ClearSelectionAction |  |  |
| localsend_app | Edit selection | app/lib/pages/tabs/send_tab.dart | app/lib/pages/tabs/send_tab.dart:132 | opens the selection |  |  |
| localsend_app | Scan | app/lib/pages/tabs/send_tab.dart | app/lib/pages/tabs/send_tab.dart:339 | StartSmartScan |  | app/lib/provider/network/scan_facade.dart::StartSmartScan |
| localsend_app | Scan of one subnet | app/lib/pages/tabs/send_tab.dart | app/lib/pages/tabs/send_tab.dart:351 | StartLegacySubnetScan |  | app/lib/provider/network/scan_facade.dart::StartLegacySubnetScan |
| localsend_app | Enter address | app/lib/pages/tabs/send_tab.dart | app/lib/pages/tabs/send_tab.dart:186 | dialog of the address, then a send session |  |  |
| localsend_app | Favorites | app/lib/pages/tabs/send_tab.dart | app/lib/pages/tabs/send_tab.dart:193 | dialog of the favorites, then a send session |  |  |
| localsend_app | Send mode (single, multiple, link) | app/lib/pages/tabs/send_tab.dart | app/lib/pages/tabs/send_tab.dart:198 | stores the mode, or opens the link page |  |  |
| localsend_app | Device | app/lib/pages/tabs/send_tab.dart | app/lib/pages/tabs/send_tab.dart:228 | starts a send session |  | app/lib/provider/network/send_provider.dart::SendNotifier.startSession |
| localsend_app | Device (multiple mode) | app/lib/pages/tabs/send_tab.dart | app/lib/pages/tabs/send_tab.dart:558 | starts a background send session, or opens the running one |  |  |
| localsend_app | Device details | app/lib/pages/tabs/send_tab.dart | app/lib/pages/tabs/send_tab.dart:227 | opens the device details |  |  |
| localsend_app | Troubleshoot | app/lib/pages/tabs/send_tab.dart | app/lib/pages/tabs/send_tab.dart:236 | opens the troubleshooting page |  |  |
| localsend_app | Submit address | app/lib/widget/dialogs/address_input_dialog.dart | app/lib/widget/dialogs/address_input_dialog.dart:247 | registers with each candidate address |  |  |
| localsend_app | Favorite in the list | app/lib/widget/dialogs/favorite_dialog.dart | app/lib/widget/dialogs/favorite_dialog.dart:103 | registers with the stored address of the favorite |  |  |
| localsend_app | Add or edit a favorite | app/lib/widget/dialogs/favorite_dialog.dart | app/lib/widget/dialogs/favorite_dialog.dart:152 | opens the favorite form |  |  |
| localsend_app | Confirm favorite | app/lib/widget/dialogs/favorite_edit_dialog.dart | app/lib/widget/dialogs/favorite_edit_dialog.dart:152 | registers with the typed address and stores the favorite, or updates it |  |  |
| localsend_app | Delete favorite | app/lib/widget/dialogs/favorite_edit_dialog.dart | app/lib/widget/dialogs/favorite_edit_dialog.dart:102 | RemoveFavoriteAction |  |  |
| localsend_app | Favorite of the device | app/lib/pages/device_details_page.dart | app/lib/pages/device_details_page.dart:83 | removes the favorite or opens the favorite form |  |  |
| localsend_app | Accept | app/lib/pages/receive_page.dart | app/lib/pages/receive_page.dart:379 | accepts the selected files |  | app/lib/provider/network/server/controller/receive_controller.dart::ReceiveController.acceptFileRequest |
| localsend_app | Decline | app/lib/pages/receive_page.dart | app/lib/pages/receive_page.dart:369 | declines the request |  | app/lib/provider/network/server/controller/receive_controller.dart::ReceiveController.declineFileRequest |
| localsend_app | Options | app/lib/pages/receive_page.dart | app/lib/pages/receive_page.dart:183 | opens the options of the request |  |  |
| localsend_app | Copy message | app/lib/pages/receive_page.dart | app/lib/pages/receive_page.dart:229 | copies the text and closes the request |  |  |
| localsend_app | Open message | app/lib/pages/receive_page.dart | app/lib/pages/receive_page.dart:248 | opens the link of the message |  |  |
| localsend_app | Destination of the request | app/lib/pages/receive_options_page.dart | app/lib/pages/receive_options_page.dart:53 | changes the destination of the session |  |  |
| localsend_app | Cancel or close | app/lib/pages/send_page.dart | app/lib/pages/send_page.dart:242 | cancels the waiting session |  |  |
| localsend_app | Cancel or done | app/lib/pages/progress_page.dart | app/lib/pages/progress_page.dart:538 | cancels the running transfer or closes the page |  |  |
| localsend_app | Retry | app/lib/pages/progress_page.dart | app/lib/pages/progress_page.dart:446 | sends the failed file again |  | app/lib/provider/network/send_provider.dart::SendNotifier.sendFile |
| localsend_app | Accept browser | app/lib/pages/web_share_page.dart | app/lib/pages/web_share_page.dart:307 | accepts the download request |  | app/lib/provider/network/server/controller/send_controller.dart::SendController.acceptRequest |
| localsend_app | Decline browser | app/lib/pages/web_share_page.dart | app/lib/pages/web_share_page.dart:297 | declines the download request |  | app/lib/provider/network/server/controller/send_controller.dart::SendController.declineRequest |
| localsend_app | PIN of the link | app/lib/pages/web_share_page.dart | app/lib/pages/web_share_page.dart:388 | restarts the server with the PIN |  | app/lib/provider/network/server/server_provider.dart::ServerService.setWebPin |
| localsend_app | Delete history | app/lib/pages/receive_history_page.dart | app/lib/pages/receive_history_page.dart:109 | RemoveAllHistoryEntriesAction |  |  |
| localsend_app | Delete history entry | app/lib/pages/receive_history_page.dart | app/lib/pages/receive_history_page.dart:223 | RemoveHistoryEntryAction |  |  |
| localsend_app | Start server | app/lib/pages/tabs/settings_tab.dart | app/lib/pages/tabs/settings_tab.dart:341 | starts the server from the settings |  | app/lib/provider/network/server/server_provider.dart::ServerService.startServerFromSettings |
| localsend_app | Restart server | app/lib/pages/tabs/settings_tab.dart | app/lib/pages/tabs/settings_tab.dart:350 | restarts the server and the discovery |  | app/lib/provider/network/server/server_provider.dart::ServerService.restartServer |
| localsend_app | Stop server | app/lib/pages/tabs/settings_tab.dart | app/lib/pages/tabs/settings_tab.dart:358 | stops the server |  | app/lib/provider/network/server/server_provider.dart::ServerService.stopServer |
| localsend_app | Start at login | app/lib/pages/tabs/settings_tab.dart | app/lib/pages/tabs/settings_tab.dart:126 | writes or removes the start at login entry |  | app/lib/util/native/autostart_helper.dart::enableAutoStart |
| localsend_app | Show in context menu | app/lib/pages/tabs/settings_tab.dart | app/lib/pages/tabs/settings_tab.dart:147 | writes or removes the Send to shortcut |  | app/lib/util/native/context_menu_helper.dart::enableContextMenu |
| localsend_app | Require PIN | app/lib/pages/tabs/settings_tab.dart | app/lib/pages/tabs/settings_tab.dart:194 | stores or removes the receive PIN |  |  |
| localsend_app | Encryption | app/lib/pages/tabs/settings_tab.dart | app/lib/pages/tabs/settings_tab.dart:483 | stores the encryption choice |  |  |
| localsend_app | Donate | app/lib/pages/donation/donation_page.dart | app/lib/pages/donation/donation_page.dart:82 | PurchaseAction |  | app/lib/provider/purchase_provider.dart::PurchaseAction |
| localsend_app | Restore purchases | app/lib/pages/donation/donation_page.dart | app/lib/pages/donation/donation_page.dart:90 | PurchaseRestoreAction |  | app/lib/provider/purchase_provider.dart::PurchaseRestoreAction |
| localsend_app | Reset certificate | app/lib/pages/debug/security_debug_page.dart | app/lib/pages/debug/security_debug_page.dart:24 | ResetSecurityContextAction |  | app/lib/provider/security_provider.dart::ResetSecurityContextAction |
| localsend_app | Clear settings | app/lib/pages/debug/debug_page.dart | app/lib/pages/debug/debug_page.dart:86 | clears the stored settings |  |  |
| localsend_app | Control+V or Command+V | app/lib/widget/watcher/shortcut_watcher.dart | app/lib/widget/watcher/shortcut_watcher.dart:43 | adds the clipboard to the selection |  |  |
| localsend_app | Control+Q (Linux) | app/lib/widget/watcher/shortcut_watcher.dart | app/lib/widget/watcher/shortcut_watcher.dart:40 | quits the app |  |  |
| localsend_app | Command+comma (macOS) | app/lib/widget/watcher/shortcut_watcher.dart | app/lib/widget/watcher/shortcut_watcher.dart:52 | shows the Settings tab |  |  |
| localsend_app | Tray menu (open, close) | app/lib/widget/watcher/tray_watcher.dart | app/lib/widget/watcher/tray_watcher.dart:51 | shows the window or quits the app |  |  |
| localsend | File of the download page | packages/core/assets/web/download.html | packages/core/assets/web/download.html:234 | GET /api/localsend/v2/download |  |  |
| localsend | Files chosen or dropped in the upload page | packages/core/assets/web/upload.html | packages/core/assets/web/upload.html:205 | POST /api/localsend/v2/prepare-upload, then POST /api/localsend/v2/upload per file |  |  |

### command

| module | command | does | handler | at |
| --- | --- | --- | --- | --- |
| localsend-cli | localsend-cli | interactive mode | cli/src/app/mod.rs::run_interactive | cli/src/app/mod.rs:289 |
| localsend-cli | localsend-cli send [--to TARGET] [--text TEXT] PATH... | sends files or a text; with --to it runs without a keyboard | cli/src/app/headless.rs::run | cli/src/main.rs:18 |
| localsend-cli | hotkey W+S | toggles sharing via link | cli/src/app/web_link.rs::toggle_web_share | cli/src/app/keys.rs:60 |
| localsend-cli | hotkey W+R | toggles receiving via link | cli/src/app/web_link.rs::toggle_web_receive | cli/src/app/keys.rs:61 |
| localsend-cli | hotkey D | opens the device list | cli/src/app/devices.rs::open_device_list | cli/src/app/keys.rs:69 |
| localsend-cli | hotkeys 1-9 | picks files for the device with that number | cli/src/app/sending.rs::start_picking | cli/src/app/keys.rs:70 |
| localsend-cli | hotkeys Y, N, P | answers the pending request | cli/src/app/receive.rs::answer_pending | cli/src/app/mod.rs:456 |
| localsend-cli | Ctrl+C | cancels the running activity or quits | cli/src/app/mod.rs::handle_ctrl_c | cli/src/app/mod.rs:443 |
| localsend | cargo run --release --example stress_send --features full -- [host] [port] [pin] | stress test that sends many files | packages/core/examples/stress_send.rs::main | packages/core/examples/stress_send.rs:21 |

### main

| module | symbol | how |
| --- | --- | --- |
| localsend_app | app/lib/main.dart::main | flutter run; arguments: --hidden, -v, --verbose, paths of files to send |
| :app | app/android/app/src/main/kotlin/org/localsend/localsend_app/MainActivity.kt::MainActivity | launcher activity of Android and Android TV |
| app/ios | app/ios/Runner/AppDelegate.swift::AppDelegate | iOS application delegate |
| app/macos | app/macos/Runner/AppDelegate.swift::AppDelegate | macOS application delegate |
| app/linux | app/linux/main.cc::main | GTK application |
| app/windows | app/windows/runner/main.cpp::wWinMain | Win32 application |
| localsend_isolates | packages/localsend_isolates/lib/src/isolate/child/discovery_isolate.dart::setupDiscoveryIsolate | isolate started by IsolateSetupAction |
| localsend_isolates | packages/localsend_isolates/lib/src/isolate/child/upload_isolate.dart::setupHttpUploadIsolate | isolate started by IsolateSetupAction |
| localsend_isolates | packages/localsend_isolates/lib/src/isolate/child/server_isolate.dart::setupHttpServerIsolate | isolate started by IsolateSetupAction |
| localsend-cli | cli/src/main.rs::main | cargo run --package localsend-cli |
| server | server/src/main.rs::main | /server of the image; cargo run --package server |
| localsend | packages/core/examples/stress_send.rs::main | cargo example |
| build_tool | packages/localsend_isolates/rust_builder/cargokit/build_tool/bin/build_tool.dart::main | started by run_build_tool.sh through a generated package that calls the same library |

### scheduled

| module | what | symbol | at | every | started_at |
| --- | --- | --- | --- | --- | --- |
| server | clears the request counters per address | server/src/config/scheduler.rs::configure_scheduling | server/src/config/scheduler.rs:11 | hour, at minute 0 (0 0 * * * *) | server/src/config/init.rs:15 |
| localsend-cli | redraw of the status line and of the overlay | cli/src/app/mod.rs::tick | cli/src/app/mod.rs:359 | 250 milliseconds |  |

### event

| module | what | at | handler | runs_in |
| --- | --- | --- | --- | --- |
| localsend | UDP multicast announcement of a device | packages/core/src/multicast/mod.rs:342 | packages/core/src/discovery/mod.rs::answer_announcement |  |
| localsend_app | events of the HTTP server (register, prepare upload, file upload, progress, result, session end, abort, cancel, show, prepare download, file download, listener failed) | app/lib/provider/network/server/server_provider.dart:338 | app/lib/provider/network/server/server_provider.dart::ServerService._handleEvent |  |
| localsend-cli | events of the HTTP server in the interactive mode | cli/src/app/receive.rs:117 | cli/src/app/receive.rs::handle_server_event |  |
| localsend-cli | events of the HTTP server in the headless mode | cli/src/app/headless.rs:137 | cli/src/app/headless.rs::handle_server_event |  |
| localsend-cli | events of the browser pages | cli/src/app/web_link.rs:227 | cli/src/app/web_link.rs::handle_web_event |  |
| localsend_app | app resumed or detached | app/lib/main.dart:62 | app/lib/widget/watcher/life_cycle_watcher.dart::LifeCycleWatcher |  |
| localsend_app | media shared by another app (Android, iOS) | app/lib/config/init.dart:291 | app/lib/config/init.dart::_HandleShareIntentAction |  |
| :app | SEND and SEND_MULTIPLE intents | app/android/app/src/main/AndroidManifest.xml:65 | app/android/app/src/main/kotlin/org/localsend/localsend_app/MainActivity.kt::onNewIntent |  |
| :app | quick settings tile | app/android/app/src/main/AndroidManifest.xml:87 | app/android/app/src/main/kotlin/org/localsend/localsend_app/QuickTileService.kt::onClick |  |
| :app | method channel org.localsend.localsend_app/localsend, 14 methods | app/android/app/src/main/kotlin/org/localsend/localsend_app/MainActivity.kt:81 | app/android/app/src/main/kotlin/org/localsend/localsend_app/MainActivity.kt::configureFlutterEngine |  |
| app/macos | method channel main-delegate-channel | app/macos/Runner/AppDelegate.swift:32 | app/macos/Runner/AppDelegate.swift::handleFlutterCall |  |
| app/macos | files opened with the app or dropped on its icon | app/macos/Runner/AppDelegate.swift:285 | app/macos/Runner/AppDelegate.swift::application |  |
| app/macos | share extension | app/macos/ShareExtension/ShareController.swift:5 | app/macos/ShareExtension/ShareController.swift::ShareController |  |
| app/ios | method channel ios-delegate-channel | app/ios/Runner/AppDelegate.swift:14 | app/ios/Runner/AppDelegate.swift::didInitializeImplicitFlutterEngine |  |
| app/ios | share extension | app/ios/ShareExtension/ShareViewController.swift:3 | app/ios/ShareExtension/ShareViewController.swift::ShareViewController |  |
| localsend_app | window closed | app/lib/widget/watcher/window_watcher.dart:91 | app/lib/widget/watcher/window_watcher.dart::onWindowClose |  |
| server | messages of a connected peer (UPDATE, OFFER, ANSWER) | server/src/controller/ws_controller.rs:204 | server/src/controller/ws_controller.rs::handle_socket |  |
|  | CI, on a push or a pull request on main | .github/workflows/ci.yml:4 |  | Github Actions |
|  | Release Draft, started by hand | .github/workflows/release.yml:4 |  | Github Actions |
|  | Build Android APK, started by hand or by Release Draft | .github/workflows/build_android_apk.yml:4 |  | Github Actions |
|  | Build linux arm64 AppImage, started by hand | .github/workflows/build_linux_appimage_arm64.yml:4 |  | Github Actions |
|  | Build linux x64 AppImage, started by hand or by Release Draft | .github/workflows/build_linux_appimage_x64.yml:4 |  | Github Actions |
|  | Build linux CLI, started by hand or by Release Draft | .github/workflows/build_linux_cli.yml:4 |  | Github Actions |
|  | Build linux arm64 deb, started by hand or by Release Draft | .github/workflows/build_linux_deb_arm64.yml:4 |  | Github Actions |
|  | Build linux x64 deb, started by hand or by Release Draft | .github/workflows/build_linux_deb_x64.yml:4 |  | Github Actions |
|  | Build linux x64 rpm, started by hand or by Release Draft | .github/workflows/build_linux_rpm_x64.yml:4 |  | Github Actions |
|  | Build linux arm64 tar, started by hand or by Release Draft | .github/workflows/build_linux_tar_arm64.yml:4 |  | Github Actions |
|  | Build linux x64 tar, started by hand or by Release Draft | .github/workflows/build_linux_tar_x64.yml:4 |  | Github Actions |
|  | Build windows CLI exe, started by hand or by Release Draft | .github/workflows/build_windows_cli_exe.yml:4 |  | Github Actions |
|  | Build windows exe, started by hand or by Release Draft | .github/workflows/build_windows_exe.yml:4 |  | Github Actions |
|  | Build windows exe (unsigned), started by hand | .github/workflows/build_windows_exe_unsigned.yml:4 |  | Github Actions |
|  | Build windows arm64 zip, started by hand or by Release Draft | .github/workflows/build_windows_zip_arm64.yml:4 |  | Github Actions |
|  | Build windows zip, started by hand or by Release Draft | .github/workflows/build_windows_zip_x64.yml:4 |  | Github Actions |
|  | Publish to WinGet, on a published release or by hand | .github/workflows/winget.yml:3 |  | Github Actions |
|  | Clear workflows, started by hand | .github/workflows/clear_workflows.yml:3 |  | Github Actions |

### test

| kind | module | at | runner |
| --- | --- | --- | --- |
|  | localsend_app | app/test/unit/i18n_test.dart:6 | flutter_test |
|  | localsend_app | app/test/unit/model/device_test.dart:5 | flutter_test |
|  | localsend_app | app/test/unit/provider/favorites_provider_test.dart:16 | flutter_test |
|  | localsend_app | app/test/unit/provider/last_devices_provider_test.dart:7 | flutter_test |
|  | localsend_app | app/test/unit/provider/network_info_provider_test.dart:5 | flutter_test |
|  | localsend_app | app/test/unit/provider/receive_history_provider_test.dart:23 | flutter_test |
|  | localsend_app | app/test/unit/provider/selected_receiving_files_provider_test.dart:6 | flutter_test |
|  | localsend_app | app/test/unit/provider/window_dimensions_provider_test.dart:74 | flutter_test |
|  | localsend_app | app/test/unit/util/api_route_builder_test.dart:6 | flutter_test |
|  | localsend_app | app/test/unit/util/file_path_helper_test.dart:5 | flutter_test |
|  | localsend_app | app/test/unit/util/file_speed_helper_he_test.dart:25 | flutter_test |
|  | localsend_app | app/test/unit/util/file_speed_helper_test.dart:6 | flutter_test |
|  | localsend_app | app/test/unit/util/fingerprint_alphabet_test.dart:7 | flutter_test |
|  | localsend_app | app/test/unit/util/native/cache_helper_test.dart:8 | flutter_test |
|  | localsend_app | app/test/unit/util/native/content_uri_helper_test.dart:5 | flutter_test |
|  | localsend_app | app/test/unit/util/network_interfaces_test.dart:5 | flutter_test |
|  | localsend_app | app/test/unit/util/shared_preferences/shared_preferences_portable_test.dart:6 | flutter_test |
|  | localsend_app | app/test/unit/util/system_date_time_formatter_test.dart:15 | flutter_test |
| widget | localsend_app | app/test/widget/favorite_dialog_test.dart:49 | flutter_test |
| widget | localsend_app | app/test/widget/favorite_edit_dialog_test.dart:53 | flutter_test |
|  | localsend_isolates | packages/localsend_isolates/test/task/server/cancel_session_repro_test.dart:36 | flutter_test |
|  | localsend_isolates | packages/localsend_isolates/test/task/server/file_saver_test.dart:34 | flutter_test |
|  | localsend_isolates | packages/localsend_isolates/test/task/server/file_saver_traversal_test.dart:56 | flutter_test |
|  | localsend_isolates | packages/localsend_isolates/test/util/show_instance_test.dart:109 | flutter_test |
| integration | localsend | packages/core/tests/accept_resilience.rs:60 | cargo test |
| integration | localsend | packages/core/tests/connections.rs:57 | cargo test |
| integration | localsend | packages/core/tests/discovery.rs:180 | cargo test |
| integration | localsend | packages/core/tests/event_backpressure.rs:80 | cargo test |
| integration | localsend | packages/core/tests/hash.rs:10 | cargo test |
| integration | localsend | packages/core/tests/internal_server.rs:64 | cargo test |
| integration | localsend | packages/core/tests/multicast.rs:115 | cargo test |
| integration | localsend | packages/core/tests/v2_server.rs:250 | cargo test |
| integration | localsend | packages/core/tests/v2_tls_pinning.rs:234 | cargo test |
| integration | localsend | packages/core/tests/v2_web_download.rs:237 | cargo test |
|  | localsend | packages/core/src/crypto/cert.rs:157 | cargo test |
|  | localsend | packages/core/src/crypto/token.rs:230 | cargo test |
|  | localsend | packages/core/src/discovery/store.rs:291 | cargo test |
|  | localsend | packages/core/src/http/client/scoped_host.rs:57 | cargo test |
|  | localsend | packages/core/src/http/client/server_cert_verifier.rs:186 | cargo test |
|  | localsend | packages/core/src/http/client/url.rs:56 | cargo test |
|  | localsend | packages/core/src/http/dto_v2.rs:172 | cargo test |
|  | localsend | packages/core/src/http/server/common/query.rs:18 | cargo test |
|  | localsend | packages/core/src/http/server/connection_limit.rs:109 | cargo test |
|  | localsend | packages/core/src/http/server/peer_ip.rs:46 | cargo test |
|  | localsend | packages/core/src/model/discovery.rs:147 | cargo test |
|  | localsend | packages/core/src/model/transfer.rs:225 | cargo test |
|  | localsend | packages/core/src/multicast/mod.rs:400 | cargo test |
|  | localsend | packages/core/src/util/error.rs:43 | cargo test |
|  | localsend | packages/core/src/util/filename.rs:240 | cargo test |
|  | localsend | packages/core/src/util/interface.rs:194 | cargo test |
|  | localsend | packages/core/src/webrtc/signaling.rs:421 | cargo test |
|  | localsend | packages/core/src/webrtc/webrtc.rs:1376 | cargo test |
|  | server | server/src/util/ip.rs:25 | cargo test |
|  | localsend-cli | cli/src/main.rs:78 | cargo test |
|  | localsend-cli | cli/src/app/keys.rs:86 | cargo test |
|  | localsend-cli | cli/src/app/sending.rs:483 | cargo test |
|  | localsend-cli | cli/src/app/target.rs:104 | cargo test |
|  | localsend-cli | cli/src/banner.rs:91 | cargo test |
|  | localsend-cli | cli/src/device_list.rs:273 | cargo test |
|  | localsend-cli | cli/src/sanitize.rs:38 | cargo test |
|  | localsend-cli | cli/src/storage/paired.rs:214 | cargo test |

## 10. Routes and their callers

| module | method | path | from | why | caller | handler | address | built_at | reached_from |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| localsend | POST | /api/localsend/v2/register | localsend |  | packages/core/src/http/client/v2.rs:93 | packages/core/src/http/server/v2.rs::register | {protocol}://{ip}:{port}/api/localsend/v2/register | packages/core/src/http/client/url.rs:22 | packages/core/src/discovery/mod.rs:165, packages/core/src/discovery/mod.rs:540, packages/core/src/http/client/mod.rs:93, packages/localsend_isolates/rust/src/api/http.rs:53, app/lib/widget/dialogs/address_input_dialog.dart:79, app/lib/widget/dialogs/favorite_dialog.dart:48, app/lib/widget/dialogs/favorite_edit_dialog.dart:202 |
| localsend | GET | /api/localsend/v2/info | localsend |  | packages/core/src/http/client/v2.rs:335 | packages/core/src/http/server/v2.rs::info | {protocol}://{ip}:{port}/api/localsend/v2/info | packages/core/src/http/client/url.rs:22 |  |
| localsend | POST | /api/localsend/v2/prepare-upload | localsend |  | packages/core/src/http/client/v2.rs:175 | packages/core/src/http/server/v2.rs::prepare_upload | {protocol}://{ip}:{port}/api/localsend/v2/prepare-upload?pin= | packages/core/src/http/client/url.rs:22 | packages/core/src/http/client/mod.rs:117, packages/localsend_isolates/rust/src/api/http.rs:75, app/lib/provider/network/send_provider.dart:261, cli/src/send_task.rs:123 |
| localsend | POST | /api/localsend/v2/upload | localsend |  | packages/core/src/http/client/v2.rs:260 | packages/core/src/http/server/v2.rs::upload | {protocol}://{ip}:{port}/api/localsend/v2/upload?sessionId=&fileId=&token= | packages/core/src/http/client/url.rs:22 | packages/core/src/http/client/mod.rs:146, packages/localsend_isolates/rust/src/api/http.rs:136, packages/localsend_isolates/lib/src/task/upload/http_upload.dart:35, cli/src/send_task.rs:230 |
| localsend | POST | /api/localsend/v2/cancel | localsend |  | packages/core/src/http/client/v2.rs:301 | packages/core/src/http/server/v2.rs::cancel | {protocol}://{ip}:{port}/api/localsend/v2/cancel?sessionId= | packages/core/src/http/client/url.rs:22 | packages/core/src/http/client/mod.rs:169, packages/localsend_isolates/rust/src/api/http.rs:168, app/lib/provider/network/send_provider.dart:731, app/lib/provider/network/server/controller/receive_controller.dart:670, cli/src/send_task.rs:257, cli/src/send_task.rs:275, cli/src/app/receive.rs:421 |
| localsend | POST | /api/localsend/v2/prepare-download | localsend |  | packages/core/src/http/client/v2.rs:393 | packages/core/src/http/server/web.rs::prepare_download | {protocol}://{ip}:{port}/api/localsend/v2/prepare-download | packages/core/src/http/client/url.rs:22 |  |
| localsend | GET | /api/localsend/v2/download | localsend |  | packages/core/src/http/client/v2.rs:437 | packages/core/src/http/server/web.rs::download | {protocol}://{ip}:{port}/api/localsend/v2/download?sessionId=&fileId= | packages/core/src/http/client/url.rs:22 | packages/core/src/http/client/v2.rs:468 |
| localsend | GET | /i18n.json | localsend |  | packages/core/assets/web/download.html:198 | packages/core/src/http/server/web.rs::i18n |  |  |  |
| localsend | GET | /i18n.json | localsend |  | packages/core/assets/web/upload.html:111 | packages/core/src/http/server/web.rs::i18n |  |  |  |
| localsend | POST | /api/localsend/v2/prepare-download | localsend |  | packages/core/assets/web/download.html:129 | packages/core/src/http/server/web.rs::prepare_download |  |  |  |
| localsend | POST | /api/localsend/v2/prepare-download | localsend | after a PIN was asked | packages/core/assets/web/download.html:161 | packages/core/src/http/server/web.rs::prepare_download |  |  |  |
| localsend | GET | /api/localsend/v2/download | localsend | link of a file | packages/core/assets/web/download.html:234 | packages/core/src/http/server/web.rs::download |  |  |  |
| localsend | POST | /api/localsend/v2/prepare-upload | localsend |  | packages/core/assets/web/upload.html:247 | packages/core/src/http/server/v2.rs::prepare_upload |  |  |  |
| localsend | POST | /api/localsend/v2/upload | localsend |  | packages/core/assets/web/upload.html:309 | packages/core/src/http/server/v2.rs::upload |  |  |  |
| localsend | POST | /api/localsend/v2/show | localsend_isolates |  | packages/localsend_isolates/lib/util/show_instance.dart:48 | packages/core/src/http/server/internal.rs::show | {http\|https}://127.0.0.1:{port}/api/localsend/v2/show?token= | packages/localsend_isolates/lib/util/show_instance.dart:38 | app/lib/config/init.dart:105 |
| localsend | POST | /api/localsend/v3/nonce | localsend |  | packages/core/src/http/client/v3.rs:57 | packages/core/src/http/server/v3.rs::nonce_exchange | {protocol}://{ip}:{port}/api/localsend/v3/nonce | packages/core/src/http/client/url.rs:22 |  |
| localsend | POST | /api/localsend/v3/register | localsend |  | packages/core/src/http/client/v3.rs:111 | packages/core/src/http/server/v3.rs::register | {protocol}://{ip}:{port}/api/localsend/v3/register | packages/core/src/http/client/url.rs:22 | packages/core/src/http/client/mod.rs:100 |
| server | GET | /v1/ws | localsend | not reached in this version: webRTCEnabled is false | packages/core/src/webrtc/signaling.rs:199 | server/src/controller/ws_controller.rs::ws_handler | {uri}?d={client information} | packages/core/src/webrtc/signaling.rs:195 | packages/localsend_isolates/rust/src/api/webrtc.rs:55, app/lib/provider/network/webrtc/signaling_provider.dart:89 |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
|  |  | App Store, Google Play Billing | stream of the purchase states | app/lib/provider/purchase_provider.dart:28 |
|  |  | App Store, Google Play Billing | prices of the products | app/lib/provider/purchase_provider.dart:66 |
|  |  | App Store, Google Play Billing | completion of a purchase | app/lib/provider/purchase_provider.dart:111 |
|  |  | App Store, Google Play Billing | restore of the purchases | app/lib/provider/purchase_provider.dart:153 |
|  |  | App Store, Google Play Billing | details of one product | app/lib/provider/purchase_provider.dart:178 |
|  |  | App Store, Google Play Billing | purchase of a donation | app/lib/provider/purchase_provider.dart:185 |
|  |  | STUN | address of the peer for a WebRTC connection; not reached in this version | packages/core/src/webrtc/webrtc.rs:1080 |
|  |  | multicast group of the local network | UDP announcement to 224.0.0.167 and to the IPv6 group, port 53317 | packages/core/src/multicast/mod.rs:200 |
| POST | /api/GetFiles | store.rg-adguard.net | download links of a Microsoft Store package | support/scripts/msix/msix_downloader.ps1:57 |

## 12. Stores

| store | kind | declared_in | node_type | holds | writes | reads | through | deletes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| app-settings/ls_security_context | preference, JSON in a string | app/lib/provider/persistence_provider.dart:49 | entità | private key, public key, certificate and certificate hash of the device | app/lib/provider/persistence_provider.dart:177, app/lib/provider/persistence_provider.dart::PersistenceService.setSecurityContext | app/lib/provider/persistence_provider.dart::PersistenceService.getSecurityContext | `{"writes": ["app/lib/provider/security_provider.dart::ResetSecurityContextAction"], "reads": ["app/lib/provider/security_provider.dart::SecurityService", "app/lib/config/init.dart:106", "app/lib/config/init.dart:173"]}` |  |
| app-settings/ls_receive_history | preference, list of JSON strings | app/lib/provider/persistence_provider.dart:56, app/lib/model/persistence/receive_history_entry.dart | entità |  | app/lib/provider/persistence_provider.dart::PersistenceService.setReceiveHistory | app/lib/provider/persistence_provider.dart::PersistenceService.getReceiveHistory | `{"writes": ["app/lib/provider/receive_history_provider.dart::AddHistoryEntryAction", "app/lib/provider/receive_history_provider.dart::RemoveHistoryEntryAction", "app/lib/provider/receive_history_provider.dart::RemoveAllHistoryEntriesAction"], "reads": ["app/lib/provider/receive_history_provider.dart::ReceiveHistoryService"]}` |  |
| app-settings/ls_favorites | preference, list of JSON strings | app/lib/provider/persistence_provider.dart:59, app/lib/model/persistence/favorite_device.dart | entità |  | app/lib/provider/persistence_provider.dart::PersistenceService.setFavorites | app/lib/provider/persistence_provider.dart::PersistenceService.getFavorites | `{"writes": ["app/lib/provider/favorites_provider.dart::AddFavoriteAction", "app/lib/provider/favorites_provider.dart::UpdateFavoriteAction", "app/lib/provider/favorites_provider.dart::RemoveFavoriteAction"], "reads": ["app/lib/provider/favorites_provider.dart::FavoritesService"]}` |  |
| app-settings/ls_show_token | preference, random token created at the first start | app/lib/provider/persistence_provider.dart:70 | entità |  | app/lib/provider/persistence_provider.dart:169 | app/lib/provider/persistence_provider.dart::PersistenceService.getShowToken | `{"reads": ["app/lib/config/init.dart:109", "app/lib/provider/network/server/server_provider.dart:181"]}` |  |
| app-settings/ls_signaling_servers | preference, JSON list | app/lib/provider/persistence_provider.dart:52 | entità |  | app/lib/provider/persistence_provider.dart::PersistenceService.setSignalingServers | app/lib/provider/persistence_provider.dart::PersistenceService.getSignalingServers | `{"reads": ["app/lib/provider/network/webrtc/signaling_provider.dart:53"]}` |  |
| app-settings/ls_stun_servers | preference, JSON list | app/lib/provider/persistence_provider.dart:53 | entità |  | app/lib/provider/persistence_provider.dart::PersistenceService.setStunServers | app/lib/provider/persistence_provider.dart::PersistenceService.getStunServers | `{"reads": ["app/lib/provider/network/webrtc/signaling_provider.dart:54"]}` |  |
| app-settings/settings | preferences, one key per choice (ls_alias, ls_port, ls_https, ls_receive_pin, ls_destination, ls_quick_save and the others) | app/lib/provider/persistence_provider.dart:71, app/lib/model/state/settings_state.dart | entità |  | app/lib/provider/settings_provider.dart::SettingsService | app/lib/provider/settings_provider.dart::SettingsService |  |  |
| app-settings/window | preferences with position and size of the window | app/lib/provider/persistence_provider.dart:62 | entità |  | app/lib/provider/window_dimensions_provider.dart::WindowDimensionsController | app/lib/provider/window_dimensions_provider.dart::WindowDimensionsController |  |  |
| files/app-settings | settings.json in APPDATA (Windows) or next to the program (portable mode); the platform's preferences elsewhere | app/lib/provider/persistence_provider.dart:37, app/lib/util/shared_preferences/shared_preferences_portable.dart:49 | filesystem |  | app/lib/util/shared_preferences/shared_preferences_file.dart::SharedPreferencesFile | app/lib/util/shared_preferences/shared_preferences_file.dart::SharedPreferencesFile |  |  |
| files/received | destination folder, or a document of the Android storage framework | app/lib/util/native/directories.dart:7, packages/localsend_isolates/lib/src/task/server/file_saver.dart:43 | filesystem |  | packages/core/src/http/server/common/save.rs:131, packages/core/src/http/server/common/save.rs:154 |  |  |  |
| files/gallery | gallery of the phone | packages/localsend_isolates/lib/src/task/server/file_saver.dart:134 | filesystem |  | packages/localsend_isolates/lib/src/task/server/file_saver.dart::saveCachedFileToGallery |  |  |  |
| files/app-cache | temporary folder | app/lib/util/native/directories.dart::getCacheDirectory | filesystem |  | app/lib/provider/network/server/controller/send_controller.dart:50, packages/core/src/http/server/common/save.rs:131 |  |  | app/lib/util/native/cache_helper.dart::ClearCacheAction |
| files/custom-web-pages | optional folder web next to the program | app/lib/util/native/web_pages_loader.dart:20 | filesystem |  |  | app/lib/util/native/web_pages_loader.dart::loadCustomWebPages |  |  |
| files/autostart | desktop entry (Linux), Run key of the registry (Windows), login item (macOS) | app/lib/util/native/autostart_helper.dart:129, app/lib/util/native/autostart_helper.dart:119 | filesystem |  | app/lib/util/native/autostart_helper.dart::enableAutoStart, app/lib/util/native/autostart_helper.dart::disableAutoStart | app/lib/util/native/autostart_helper.dart::isAutoStartEnabled, app/lib/util/native/autostart_helper.dart::isAutoStartHidden |  |  |
| files/send-to | shortcut of the Windows Send to menu | app/lib/util/native/context_menu_helper.dart:64 | filesystem |  | app/lib/util/native/context_menu_helper.dart::enableContextMenu, app/lib/util/native/context_menu_helper.dart::disableContextMenu | app/lib/util/native/context_menu_helper.dart::isContextMenuEnabled |  |  |
| files/cli-config | config.toml | cli/src/storage/config.rs:65 | filesystem |  | cli/src/storage/config.rs:71 | cli/src/storage/config.rs:66 |  |  |
| files/cli-identity | identity.pem, certificate and private key | cli/src/storage/identity.rs:29 | filesystem |  | cli/src/storage/identity.rs::save | cli/src/storage/identity.rs:30 |  |  |
| files/cli-paired | paired-v2.json | cli/src/storage/paired.rs:83 | filesystem |  | cli/src/storage/paired.rs::save | cli/src/storage/paired.rs:84 | `{"writes": ["cli/src/app/receive.rs:463", "cli/src/app/devices.rs:117", "cli/src/app/devices.rs:142", "cli/src/app/discovery.rs:85"], "reads": ["cli/src/app/receive.rs:155", "cli/src/app/devices.rs:33"]}` |  |
| files/cli-received | destination folder of the terminal client | cli/src/storage/config.rs:58 | filesystem |  | packages/core/src/http/server/common/save.rs:131 | cli/src/util.rs::unique_path |  |  |
| browser/sessionId | session storage of the browser | packages/core/assets/web/download.html:103 | entità |  | packages/core/assets/web/download.html:221 | packages/core/assets/web/download.html:103 |  |  |
| browser/fingerprint | session storage of the browser | packages/core/assets/web/upload.html:324 | entità |  | packages/core/assets/web/upload.html:330 | packages/core/assets/web/upload.html:324 |  |  |
| memory/upload-session | in memory, one per server | packages/core/src/http/server/common/session.rs:30 | entità |  | packages/core/src/http/server/v2.rs::prepare_upload, packages/core/src/http/server/v2.rs::upload, packages/core/src/http/server/v2.rs::cancel, packages/core/src/http/server/mod.rs::cancel_v2_session | packages/core/src/http/server/v2.rs::upload, packages/core/src/http/server/v2.rs::cancel |  |  |
| memory/web-download-sessions | in memory, one per browser address | packages/core/src/http/server/web.rs:199 | entità |  | packages/core/src/http/server/web.rs::prepare_download | packages/core/src/http/server/web.rs::prepare_download, packages/core/src/http/server/web.rs::download |  |  |
| memory/discovered-devices | in memory | packages/core/src/discovery/store.rs:177 | entità |  | packages/core/src/discovery/mod.rs:191 | packages/core/src/discovery/mod.rs::devices, packages/core/src/discovery/mod.rs::device_by_fingerprint |  |  |
| memory/signaling-peers | in memory, by address group and peer | server/src/config/state.rs:8 | entità |  | server/src/controller/ws_controller.rs:141, server/src/controller/ws_controller.rs:262, server/src/controller/ws_controller.rs:295 | server/src/controller/ws_controller.rs:136, server/src/controller/ws_controller.rs:333 |  |  |
| memory/request-counts | in memory, by address group | server/src/config/state.rs:15 | entità |  | server/src/controller/ws_controller.rs::protect_ddos_request_count, server/src/config/scheduler.rs:15 | server/src/controller/ws_controller.rs::protect_ddos_request_count |  |  |

## 13. Configuration

| kind | declared_in | key | reads | default |
| --- | --- | --- | --- | --- |
|  | server/src/main.rs:18 | SERVER_IP | server/src/main.rs:18 | 0.0.0.0 |
|  | server/src/main.rs:19 | SERVER_PORT | server/src/main.rs:19 | 3000 |
|  | server/src/controller/ws_controller.rs:26 | MAX_CONNECTIONS_PER_IP | server/src/controller/ws_controller.rs:26 | 10 |
|  | server/src/controller/ws_controller.rs:33 | MAX_REQUESTS_PER_IP_PER_HOUR | server/src/controller/ws_controller.rs:33 | 1000 |
|  | cli/src/main.rs:38 | LOCALSEND_ALIAS | cli/src/storage/config.rs:50 |  |
|  | cli/src/main.rs:42 | LOCALSEND_PORT | cli/src/storage/config.rs:55 | 53317 |
|  | cli/src/main.rs:46 | LOCALSEND_DESTINATION | cli/src/storage/config.rs:56 |  |
|  | cli/src/storage/mod.rs:67 | XDG_CONFIG_HOME | cli/src/storage/mod.rs:67, app/lib/util/native/autostart_helper.dart:127 |  |
| key of a configuration file | cli/src/storage/config.rs:14 | alias, port, destination (config.toml) | cli/src/storage/config.rs:48 |  |
|  | app/lib/provider/persistence_provider.dart:36 | APPDATA | app/lib/provider/persistence_provider.dart:36, app/lib/provider/persistence_provider.dart:41, app/lib/util/native/context_menu_helper.dart:63 |  |
|  | app/lib/util/native/directories.dart:25 | HOME | app/lib/util/native/directories.dart:25, app/lib/util/native/directories.dart:27, app/lib/util/native/autostart_helper.dart:128, packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/rustup.dart:122 |  |
|  | app/lib/util/native/directories.dart:20 | HOMEPATH | app/lib/util/native/directories.dart:20, app/lib/util/native/directories.dart:22 |  |
|  | app/lib/util/native/platform_check.dart:6 | XDG_SESSION_TYPE | app/lib/util/native/platform_check.dart:6 |  |
|  | app/lib/util/native/tray_helper.dart:36 | SNAP | app/lib/util/native/tray_helper.dart:36 |  |
|  | app/linux/my_application.cc:56 | GTK_CSD | app/linux/my_application.cc:56 |  |
| literal constant, not an environment key | app/lib/provider/network/webrtc/signaling_provider.dart:22 | webRTCEnabled | app/lib/config/init.dart:238 |  |
| literal constant, not an environment key | packages/localsend_isolates/lib/constants.dart:14, packages/core/src/multicast/mod.rs:39, cli/src/storage/config.rs:34 | defaultPort | app/lib/provider/network/server/server_provider.dart:132, cli/src/app/mod.rs:155, cli/src/app/target.rs:28 |  |
| property of local.properties (not tracked) | app/android/settings.gradle:5 | flutter.sdk | app/android/settings.gradle:5 |  |
| file of secrets, not tracked | app/android/app/build.gradle:56 | keystore properties file | app/android/app/build.gradle:56 |  |
| configuration of the binding generator | packages/localsend_isolates/flutter_rust_bridge.yaml:1 | rust_input, rust_root, dart_output | packages/localsend_isolates/flutter_rust_bridge.yaml |  |
| configuration of the Dart code generators | app/build.yaml:19, packages/localsend_isolates/build.yaml:6 | renameMethods | app/build.yaml, packages/localsend_isolates/build.yaml |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | needs | before | note | in_daodan | evidence | from_docs | also_in | configured_in | port | port_in | surface | interactive | targets | shell | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | localsend_app |  |  | app | flutter, test | ci | dichiarato | .github/workflows/ci.yml:59 | flutter test | Runs the unit tests and the two widget tests of the app. | flutter_test | unit | `{"tools": [{"name": "Flutter 3.41.9", "at": ".github/workflows/ci.yml:43"}]}` | `[{"root": "app", "argv": ["flutter", "pub", "get"], "declared_in": ".github/workflows/ci.yml:50"}, {"root": "packages/localsend_isolates/rust_builder/cargokit/build_tool", "argv": ["flutter", "pub", "get"], "declared_in": ".github/workflows/ci.yml:53"}, {"root": "app", "argv": ["flutter", "analyze"], "declared_in": ".github/workflows/ci.yml:56"}]` | The widget tests run in the same command without a device. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | localsend_isolates |  |  | packages/localsend_isolates | flutter, test | ci | dichiarato | .github/workflows/ci.yml:65 | flutter test | Runs the tests of the isolate layer. | flutter_test | unit | `{"tools": [{"name": "Flutter 3.41.9", "at": ".github/workflows/ci.yml:43"}]}` | `[{"root": "packages/localsend_isolates", "argv": ["flutter", "pub", "get"], "declared_in": ".github/workflows/ci.yml:62"}]` | Two of the four test files skip their tests when the library of the bridge crate was not built; CI does not build it. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | localsend |  |  | packages/core | cargo, test, --features, full | ci | dichiarato | .github/workflows/ci.yml:88 | cargo test --features full | Runs the unit tests and the ten integration test files of the core library. | cargo test | unit | `{"tools": [{"name": "Rust of rust-toolchain.toml", "at": ".github/workflows/ci.yml:73"}]}` | `[{"root": ".", "argv": ["rustup", "toolchain", "install", "--profile", "minimal"], "declared_in": ".github/workflows/ci.yml:73"}, {"root": "packages/core", "argv": ["cargo", "clippy", "--features", "full", "--all-targets"], "declared_in": ".github/workflows/ci.yml:85"}]` | The feature flag is needed: without it the crate does not compile. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | server |  |  | . | cargo, test, --package, server | ci | dichiarato | .github/workflows/ci.yml:90 | cargo test --package server | Runs the unit test of the signaling server. | cargo test | unit | `{"tools": [{"name": "Rust of rust-toolchain.toml", "at": ".github/workflows/ci.yml:73"}]}` | `[{"root": ".", "argv": ["rustup", "toolchain", "install", "--profile", "minimal"], "declared_in": ".github/workflows/ci.yml:73"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | localsend-cli |  |  | . | cargo, test, --package, localsend-cli | convention | dichiarato | cli/Cargo.toml:2 | localsend-cli | Runs the unit tests of the terminal client. | cargo test | unit |  |  | CI only checks this crate. | not measured | cli/src/main.rs:78, cli/src/storage/paired.rs:214 |  |  |  |  |  |  |  |  |  |  |
| starts | localsend_app | App |  | app | flutter, run | project | dichiarato | README.md:161 | flutter run | Runs the app on a connected Android device, phone, tablet or TV. |  |  | `{"tools": [{"name": "Flutter of .fvmrc", "at": ".fvmrc:2"}, {"name": "Rust", "at": "README.md:157"}, {"name": "JDK 17", "at": "app/android/app/build.gradle:31"}]}` | `[{"root": "app", "argv": ["flutter", "pub", "get"], "declared_in": "README.md:160"}]` | The words do not name the target: Flutter takes the connected device, or the one of its own -d option. | not measured |  | yes | CONTRIBUTING.md:23, CONTRIBUTING.md:39 | app/android/app/build.gradle:44 | 53317 | packages/localsend_isolates/lib/constants.dart:14 | android |  |  |  |  |
| starts | localsend_app | App |  | app | flutter, run | project | dichiarato | README.md:161 | flutter run | Runs the app on Windows. |  |  | `{"tools": [{"name": "Flutter of .fvmrc", "at": ".fvmrc:2"}, {"name": "Rust", "at": "README.md:157"}], "files": [{"name": "app/windows/localsend_msix_helper.msix, built by makeappx", "at": "app/windows/CMakeLists.txt:79"}], "env": [{"name": "APPDATA", "at": "app/lib/provider/persistence_provider.dart:36"}]}` | `[{"root": "app", "argv": ["flutter", "pub", "get"], "declared_in": "README.md:160"}]` | The words do not name the target: Flutter takes the host, or the one of its own -d option. The CMake install step wants the sparse package, which is not tracked. | not measured |  | yes | CONTRIBUTING.md:23, CONTRIBUTING.md:39 | app/windows/CMakeLists.txt:7 | 53317 | packages/localsend_isolates/lib/constants.dart:14 | windows |  |  |  |  |
| starts | localsend_app | App |  | app | flutter, run | project | dichiarato | README.md:161 | flutter run | Runs the app on Linux. |  |  | `{"tools": [{"name": "Flutter of .fvmrc", "at": ".fvmrc:2"}, {"name": "Rust", "at": "README.md:157"}, {"name": "clang, cmake, GTK 3, ninja and the app indicator library", "at": ".github/workflows/build_linux_tar_x64.yml:35"}]}` | `[{"root": "app", "argv": ["flutter", "pub", "get"], "declared_in": "README.md:160"}]` | Target: Linux. The words do not name it: Flutter takes the host, or the one of its own -d option. | not measured |  | yes | CONTRIBUTING.md:23, CONTRIBUTING.md:39 | app/linux/CMakeLists.txt:8 | 53317 | packages/localsend_isolates/lib/constants.dart:14 | desktop |  |  |  |  |
| starts | localsend_app | App |  | app | flutter, run | project | dichiarato | README.md:161 | flutter run | Runs the app on macOS. |  |  | `{"tools": [{"name": "Flutter of .fvmrc", "at": ".fvmrc:2"}, {"name": "Rust", "at": "README.md:157"}, {"name": "CocoaPods", "at": "app/macos/Podfile:1"}]}` | `[{"root": "app", "argv": ["flutter", "pub", "get"], "declared_in": "README.md:160"}]` | Target: macOS. The words do not name it: Flutter takes the host, or the one of its own -d option. | not measured |  | yes | CONTRIBUTING.md:23, CONTRIBUTING.md:39 | app/macos/Podfile:1 | 53317 | packages/localsend_isolates/lib/constants.dart:14 | desktop |  |  |  |  |
| starts | localsend_app | App |  | app | flutter, run | project | dichiarato | README.md:161 | flutter run | Runs the app on an iPhone, an iPad or a simulator. |  |  | `{"tools": [{"name": "Flutter of .fvmrc", "at": ".fvmrc:2"}, {"name": "Rust", "at": "README.md:157"}, {"name": "CocoaPods", "at": "app/ios/Podfile:2"}]}` | `[{"root": "app", "argv": ["flutter", "pub", "get"], "declared_in": "README.md:160"}]` | Target: iOS, for which the list of surfaces has no word. Flutter takes the connected device, or the one of its own -d option. | not measured |  | yes | CONTRIBUTING.md:23, CONTRIBUTING.md:39 | app/ios/Podfile:2 | 53317 | packages/localsend_isolates/lib/constants.dart:14 |  |  |  |  |  |
| starts | localsend_app | App |  | app | fvm, flutter, run | project | dichiarato | AGENTS.md:49 | fvm flutter run | Runs the app with the pinned Flutter version. |  |  | `{"tools": [{"name": "fvm", "at": "AGENTS.md:34"}]}` | `[{"root": "app", "argv": ["fvm", "flutter", "pub", "get"], "declared_in": "AGENTS.md:46"}]` | Every target, as the other starts of the app. | not measured |  | yes |  | .fvmrc:2 | 53317 | packages/localsend_isolates/lib/constants.dart:14 |  |  |  |  |  |
| starts | server |  |  | / | /server | project | dichiarato | server/Dockerfile:22 | ENTRYPOINT ["/server"] | Starts the signaling server in its image. |  |  | `{"commands": [{"name": "docker build -f server/Dockerfile .", "at": "server/Dockerfile:2"}]}` |  | The root is the one of the image. | not measured |  |  |  |  | 3000 | server/Dockerfile:21 |  |  |  |  |  |
| starts | server |  |  | . | cargo, run, --package, server | convention | dichiarato | server/Cargo.toml:2 | server | Starts the signaling server from the source. |  |  |  |  |  | not measured | server/src/main.rs:11 |  |  |  | 3000 | server/src/main.rs:19 |  |  |  |  |  |
| starts | localsend-cli | Event log |  | . | cargo, run, --package, localsend-cli | convention | dichiarato | cli/Cargo.toml:7 | localsend-cli | Starts the terminal client in the interactive mode. |  |  |  |  | It writes its configuration, its identity and its pairings in the configuration folder of the user. | not measured | cli/src/main.rs:67 |  |  |  | 53317 | cli/src/storage/config.rs:34 |  | yes |  |  |  |
| starts | localsend-cli | Device list |  | . | localsend-cli, send, report.pdf, photo.jpg, ./project-backup | project | dichiarato | README.md:192 | localsend-cli send report.pdf | Opens the device list and sends the files of the command to the chosen device. |  |  |  |  |  | not measured |  | yes |  | cli/src/main.rs:18 | 53317 | cli/src/storage/config.rs:34 |  | yes |  |  |  |
| starts | localsend-cli |  |  | . | localsend-cli, send, --to, 192.168.27.26, report.pdf | project | dichiarato | README.md:203 | localsend-cli send --to 192.168.27.26 | Sends a file to a device without a keyboard, then ends. |  |  |  |  | README.md:202 and 213 write the same with an alias and with a text. | not measured |  | yes |  | cli/src/main.rs:21 | 53317 | cli/src/storage/config.rs:34 |  |  |  |  |  |
| starts | localsend-cli | Download page |  | . | cargo, run, --package, localsend-cli | convention | dichiarato | cli/Cargo.toml:7 | localsend-cli | Serves the download page from the terminal client. |  |  |  |  | The page is served after W+S and a choice of files, over plain HTTP. | not measured | cli/src/app/web_link.rs:37 |  |  |  | 53317 | cli/src/storage/config.rs:34 | web | yes |  |  |  |
| starts | localsend-cli | Upload page |  | . | cargo, run, --package, localsend-cli | convention | dichiarato | cli/Cargo.toml:7 | localsend-cli | Serves the upload page from the terminal client. |  |  |  |  | The page is served after W+R, over plain HTTP. | not measured | cli/src/app/web_link.rs:65 |  |  |  | 53317 | cli/src/storage/config.rs:34 | web | yes |  |  |  |
| starts | localsend_app | Download page |  | app | flutter, run | project | dichiarato | README.md:161 | flutter run | Serves the download page from the app. |  |  |  |  | The page is served while the app shows Share via link, over plain HTTP unless encryption is chosen there. | not measured |  | yes |  | app/lib/pages/web_share_page.dart:76 | 53317 | packages/localsend_isolates/lib/constants.dart:14 | web |  |  |  |  |
| starts | localsend_app | Upload page |  | app | flutter, run | project | dichiarato | README.md:161 | flutter run | Serves the upload page from the app. |  |  |  |  | The page is served while the app shows Receive via link, over plain HTTP unless encryption is chosen there. | not measured |  | yes |  | app/lib/pages/web_share_page.dart:90 | 53317 | packages/localsend_isolates/lib/constants.dart:14 | web |  |  |  |  |
| prepares | localsend_app |  |  | app | flutter, pub, get | ci | dichiarato | .github/workflows/ci.yml:26 | flutter pub get | Installs the Dart dependencies of the workspace. |  |  |  |  |  | not measured |  |  | .github/workflows/ci.yml:50, .github/workflows/build_android_apk.yml:76, .github/workflows/build_linux_appimage_arm64.yml:58, .github/workflows/build_linux_appimage_x64.yml:57, .github/workflows/build_linux_tar_arm64.yml:55, .github/workflows/build_linux_tar_x64.yml:53, .github/workflows/build_windows_exe.yml:81, .github/workflows/build_windows_exe_unsigned.yml:49, .github/workflows/build_windows_zip_arm64.yml:74, .github/workflows/build_windows_zip_x64.yml:54 |  |  |  |  |  | localsend_app, localsend_isolates, typed_isolates |  |  |
| prepares | localsend_app |  |  | app | flutter, pub, get | project | dichiarato | README.md:160 | flutter pub get | Installs the Dart dependencies of the workspace. |  |  |  |  |  | not measured |  | yes | CONTRIBUTING.md:21 |  |  |  |  |  | localsend_app, localsend_isolates, typed_isolates |  |  |
| prepares | localsend_app |  | support/scripts/compile_android_apk.sh | . | flutter, pub, get | project | dichiarato | support/scripts/compile_android_apk.sh:26 | flutter pub get | Installs the Dart dependencies before a local APK or AppImage build. |  |  |  |  | The scripts run in a temporary copy of the repository root and do not enter the app folder. | not measured |  |  | support/scripts/compile_linux_appimage.sh:22 |  |  |  |  |  | localsend_app, localsend_isolates, typed_isolates |  |  |
| prepares | localsend_app |  | support/scripts/compile_mac_dmg.sh | app | fvm, flutter, pub, get | project | dichiarato | support/scripts/compile_mac_dmg.sh:9 | fvm flutter pub get | Installs the Dart dependencies of the workspace with the pinned Flutter. |  |  |  |  |  | not measured |  |  | support/scripts/compile_mac_appstore.sh:7, support/scripts/compile_ios.sh:7, support/scripts/compile_android_appbundle.ps1:7, support/scripts/compile_windows_exe.ps1:8, support/scripts/compile_windows_zip.ps1:8, support/scripts/compile_windows_msix_signed.ps1:12, support/scripts/compile_windows_msix_store.ps1:6, AGENTS.md:46 |  |  |  |  |  | localsend_app, localsend_isolates, typed_isolates |  |  |
| prepares | build_tool |  |  | packages/localsend_isolates/rust_builder/cargokit/build_tool | flutter, pub, get | ci | dichiarato | .github/workflows/ci.yml:29 | flutter pub get | Installs the dependencies of the Cargokit build tool. |  |  |  |  |  | not measured |  |  | .github/workflows/ci.yml:53 |  |  |  |  |  |  |  |  |
| prepares | localsend_isolates |  |  | packages/localsend_isolates | flutter, pub, get | ci | dichiarato | .github/workflows/ci.yml:62 | flutter pub get | Installs the dependencies of the isolate layer. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | packages/localsend_isolates/rust |  |  | . | cargo, build, -p, rust_lib_localsend_app | project | dichiarato | packages/localsend_isolates/test/task/server/cancel_session_repro_test.dart:39 | cargo build -p rust_lib_localsend_app | Builds the library that two test files of the isolate layer load. |  |  |  |  | Written in the message of the skipped tests; one of them loads only a macOS library. | not measured |  |  | packages/localsend_isolates/test/util/show_instance_test.dart:111 |  |  |  |  |  | localsend_isolates |  |  |
| prepares | . |  |  | . | rustup, toolchain, install, --profile, minimal | ci | dichiarato | .github/workflows/ci.yml:73 | rustup toolchain install --profile minimal | Installs the Rust toolchain of rust-toolchain.toml. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | localsend, server, localsend-cli, packages/localsend_isolates/rust |  |  |
| prepares | . |  |  | . | rustup, toolchain, install | ci | dichiarato | .github/workflows/build_linux_cli.yml:38 | rustup toolchain install | Installs the Rust toolchain of rust-toolchain.toml. |  |  |  |  |  | not measured |  |  | .github/workflows/build_windows_cli_exe.yml:45 |  |  |  |  |  | localsend-cli |  |  |
| prepares | packages/localsend_isolates/rust |  |  | packages/localsend_isolates | rustup, show | ci | dichiarato | .github/workflows/build_linux_tar_x64.yml:49 | rustup show | Makes rustup read, and install, the toolchain of the plugin. |  |  |  |  |  | not measured |  |  | .github/workflows/build_android_apk.yml:72, .github/workflows/build_linux_appimage_arm64.yml:54, .github/workflows/build_linux_appimage_x64.yml:53, .github/workflows/build_linux_deb_arm64.yml:51, .github/workflows/build_linux_deb_x64.yml:49, .github/workflows/build_linux_rpm_x64.yml:50, .github/workflows/build_linux_tar_arm64.yml:51 |  |  |  |  |  |  |  |  |
| prepares | localsend-cli |  | support/scripts/compile_mac_cli.sh | . | rustup, target, add, aarch64-apple-darwin, x86_64-apple-darwin | project | dichiarato | support/scripts/compile_mac_cli.sh:5 | rustup target add aarch64-apple-darwin | Adds the two macOS targets. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | app/linux |  |  | . | sudo, apt-get, install, -y, clang, cmake, libgtk-3-dev, ninja-build, libayatana-appindicator3-dev | ci | dichiarato | .github/workflows/build_linux_tar_x64.yml:35 | libayatana-appindicator3-dev | Installs the system libraries of the Linux build. |  |  |  | `[{"root": ".", "argv": ["sudo", "apt-get", "update"], "declared_in": ".github/workflows/build_linux_tar_x64.yml:34"}]` |  | not measured |  |  | .github/workflows/build_linux_tar_arm64.yml:35, .github/workflows/build_linux_deb_x64.yml:35, .github/workflows/build_linux_deb_arm64.yml:35 |  |  |  |  |  | localsend_app |  |  |
| prepares | app/linux |  |  | . | sudo, apt-get, install, -y, clang, cmake, libgtk-3-dev, ninja-build, libayatana-appindicator3-dev, libfuse2 | ci | dichiarato | .github/workflows/build_linux_appimage_x64.yml:39 | libfuse2 | Installs the system libraries of the AppImage build. |  |  |  | `[{"root": ".", "argv": ["sudo", "apt-get", "update"], "declared_in": ".github/workflows/build_linux_appimage_x64.yml:38"}]` |  | not measured |  |  | .github/workflows/build_linux_appimage_arm64.yml:38 |  |  |  |  |  | localsend_app |  |  |
| prepares | app/linux |  |  | . | dnf, install, -y, clang, cmake, gtk3-devel, ninja-build, libappindicator-gtk3-devel, jq, findutils, which, git, patchelf, rpm-build | ci | dichiarato | .github/workflows/build_linux_rpm_x64.yml:33 | dnf install -y clang | Installs the system libraries of the rpm build, in a Fedora container. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | localsend_app |  |  |
| prepares | localsend_app |  |  | . | dart, pub, global, activate, flutter_distributor | ci | dichiarato | .github/workflows/build_linux_deb_x64.yml:52 | dart pub global activate flutter_distributor | Installs the packaging tool of the deb and rpm packages. |  |  |  |  |  | not measured |  |  | .github/workflows/build_linux_deb_arm64.yml:54, .github/workflows/build_linux_rpm_x64.yml:53, .github/workflows/build_linux_rpm_x64.yml:65 |  |  |  |  |  |  |  |  |
| prepares | localsend_app |  |  | . | sh, support/scripts/remove_proprietary_dependencies.sh | ci | dichiarato | .github/workflows/build_android_apk.yml:35 | remove_proprietary_dependencies.sh | Removes the store purchases before the Android build. |  |  |  |  | It changes tracked files. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | localsend_app |  | support/scripts/remove_proprietary_dependencies.sh | app | sed, -i, /# \[FOSS_REMOVE\]/d, pubspec.yaml | project | dichiarato | support/scripts/remove_proprietary_dependencies.sh:11 | FOSS_REMOVE | Removes the purchase plugin from the manifest. |  |  |  |  | Lines 14 to 21 comment out the marked blocks of three Dart files with the same tool. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | localsend_app |  | support/scripts/remove_proprietary_dependencies.sh | app | rm, lib/provider/purchase_provider.dart | project | dichiarato | support/scripts/remove_proprietary_dependencies.sh:24 | rm lib/provider/purchase_provider.dart | Removes the purchase provider. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | localsend_app |  | support/scripts/remove_proprietary_dependencies.sh | app | sed, -i, s/donationPageVmProvider/donationPageNoopVmProvider/g, lib/pages/donation/donation_page.dart | project | dichiarato | support/scripts/remove_proprietary_dependencies.sh:27 | donationPageNoopVmProvider | Points the donation page to its empty view model. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | localsend_app |  |  | app | dart, run, build_runner, build, -d | project | dichiarato | CONTRIBUTING.md:22 | dart run build_runner build -d | Generates the mappers, the unions, the assets and the mocks of the app. |  |  |  |  | The generated files are tracked. | not measured |  | yes |  | app/build.yaml:1 |  |  |  |  |  |  |  |
| prepares | localsend_app |  | support/scripts/compile_android_apk.sh | . | dart, run, build_runner, build, -d | project | dichiarato | support/scripts/compile_android_apk.sh:27 | dart run build_runner build -d | Generates the code before the local APK build. |  |  |  |  | The script runs in a temporary copy of the repository root and does not enter the app folder. | not measured |  |  |  | app/build.yaml:1 |  |  |  |  |  |  |  |
| prepares | localsend_app |  |  | app | fvm, dart, run, build_runner, build | project | dichiarato | AGENTS.md:47 | fvm dart run build_runner build | Generates the mappers, the unions, the assets and the mocks with the pinned Flutter. |  |  |  |  |  | not measured |  | yes |  | app/build.yaml:1 |  |  |  |  |  |  |  |
| prepares | localsend_app |  | support/scripts/compile_windows_msix_store.ps1 | . | fvm, dart, run, build_runner, build, -d | project | dichiarato | support/scripts/compile_windows_msix_store.ps1:7 | fvm dart run build_runner build -d | Generates the code before the store package. |  |  |  |  | The script does not enter the app folder. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | localsend_app |  | support/scripts/compile_linux_appimage.sh | . | flutter, pub, run, build_runner, build, -d | project | dichiarato | support/scripts/compile_linux_appimage.sh:23 | flutter pub run build_runner build -d | Generates the code before the AppImage. |  |  |  |  | The script runs in a copy of the repository in a temporary folder and does not enter the app folder. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | localsend_app |  |  | app | fvm, dart, run, slang | project | dichiarato | AGENTS.md:48 | fvm dart run slang | Generates the translations. |  |  |  |  |  | not measured |  | yes |  | app/build.yaml:4 |  |  |  |  |  |  |  |
| prepares | localsend_app |  |  | app | flutter, pub, run, slang | project | dichiarato | CONTRIBUTING.md:38 | flutter pub run slang | Generates the translations. |  |  |  |  |  | not measured |  | yes |  | app/build.yaml:4 |  |  |  |  |  |  |  |
| prepares | localsend_isolates |  |  | packages/localsend_isolates | flutter_rust_bridge_codegen, generate | project | dichiarato | AGENTS.md:75 | flutter_rust_bridge_codegen generate | Generates the bindings between Dart and Rust. |  |  |  |  | The generated files are tracked. | not measured |  | yes |  | packages/localsend_isolates/flutter_rust_bridge.yaml:1 |  |  |  |  | localsend_isolates, packages/localsend_isolates/rust |  |  |
| prepares | app/ios |  | support/scripts/compile_ios.sh | app/ios | pod, update | project | dichiarato | support/scripts/compile_ios.sh:11 | pod update | Updates the CocoaPods dependencies of iOS. |  |  |  | `[{"root": "app", "argv": ["fvm", "flutter", "precache", "--ios"], "declared_in": "support/scripts/compile_ios.sh:8"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | localsend_app |  | support/scripts/compile_android_apk.sh | . | git, submodule, update, --init | project | dichiarato | support/scripts/compile_android_apk.sh:23 | git submodule update --init | Fetches the Flutter SDK of the submodule. |  |  |  |  | The script then names submodules/flutter, while the submodule is in support/submodules/flutter. | not measured |  |  | support/scripts/compile_linux_appimage.sh:18, CONTRIBUTING.md:169 |  |  |  |  |  |  |  |  |
| builds | localsend_app |  |  | app | flutter, build, apk, --split-per-abi | ci | dichiarato | .github/workflows/build_android_apk.yml:80 | flutter build apk --split-per-abi | Builds the Android packages, one per processor. |  |  | `{"tools": [{"name": "JDK 17", "at": ".github/workflows/build_android_apk.yml:58"}, {"name": "Flutter 3.41.9", "at": ".github/workflows/build_android_apk.yml:61"}, {"name": "Rust", "at": ".github/workflows/build_android_apk.yml:66"}], "files": [{"name": "properties and keystore of the signature, written from secrets", "at": ".github/workflows/build_android_apk.yml:43"}], "env": [{"name": "APK_BUILD_DIR", "at": ".github/workflows/build_android_apk.yml:79"}, {"name": "ENCODED_STRING", "at": ".github/workflows/build_android_apk.yml:44"}, {"name": "ANDROID_KEY_PROPERTIES", "at": ".github/workflows/build_android_apk.yml:45"}, {"name": "ANDROID_KEY_STORE", "at": ".github/workflows/build_android_apk.yml:51"}, {"name": "FLUTTER_VERSION", "at": ".github/workflows/build_android_apk.yml:63"}]}` | `[{"root": ".", "argv": ["sh", "support/scripts/remove_proprietary_dependencies.sh"], "declared_in": ".github/workflows/build_android_apk.yml:35"}, {"root": "packages/localsend_isolates", "argv": ["rustup", "show"], "declared_in": ".github/workflows/build_android_apk.yml:72"}, {"root": "app", "argv": ["flutter", "pub", "get"], "declared_in": ".github/workflows/build_android_apk.yml:76"}]` | It runs in a copy of the repository in the folder of APK_BUILD_DIR. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | localsend_app |  |  | app | flutter, build, linux | ci | dichiarato | .github/workflows/build_linux_tar_x64.yml:57 | flutter build linux | Builds the Linux app. |  |  | `{"tools": [{"name": "Flutter 3.41.9", "at": ".github/workflows/build_linux_tar_x64.yml:37"}, {"name": "Rust", "at": ".github/workflows/build_linux_tar_x64.yml:43"}, {"name": "system libraries", "at": ".github/workflows/build_linux_tar_x64.yml:35"}]}` | `[{"root": ".", "argv": ["sudo", "apt-get", "install", "-y", "clang", "cmake", "libgtk-3-dev", "ninja-build", "libayatana-appindicator3-dev"], "declared_in": ".github/workflows/build_linux_tar_x64.yml:35"}, {"root": "packages/localsend_isolates", "argv": ["rustup", "show"], "declared_in": ".github/workflows/build_linux_tar_x64.yml:49"}, {"root": "app", "argv": ["flutter", "pub", "get"], "declared_in": ".github/workflows/build_linux_tar_x64.yml:53"}]` |  | not measured |  |  | .github/workflows/build_linux_tar_arm64.yml:59, .github/workflows/build_linux_appimage_x64.yml:61, .github/workflows/build_linux_appimage_arm64.yml:62 |  |  |  |  |  |  |  |  |
| builds | localsend_app |  |  | app | flutter, build, windows | ci | dichiarato | .github/workflows/build_windows_exe.yml:85 | flutter build windows | Builds the Windows app. |  |  | `{"tools": [{"name": "Flutter 3.41.9 (3.47.4 on arm64)", "at": ".github/workflows/build_windows_exe.yml:40"}], "files": [{"name": "app/windows/localsend_msix_helper.msix", "at": "app/windows/CMakeLists.txt:79"}]}` | `[{"root": "app", "argv": ["flutter", "pub", "get"], "declared_in": ".github/workflows/build_windows_exe.yml:81"}]` |  | not measured |  |  | .github/workflows/build_windows_exe_unsigned.yml:53, .github/workflows/build_windows_zip_x64.yml:58, .github/workflows/build_windows_zip_arm64.yml:78 |  |  |  |  |  |  |  |  |
| builds | localsend_app |  |  | app | flutter_distributor, package, --platform, linux, --targets, deb | ci | dichiarato | .github/workflows/build_linux_deb_x64.yml:59 | flutter_distributor package --platform linux --targets deb | Builds the deb package on x64. |  |  |  | `[{"root": ".", "argv": ["dart", "pub", "global", "activate", "flutter_distributor"], "declared_in": ".github/workflows/build_linux_deb_x64.yml:52"}]` |  | not measured |  |  |  | app/linux/packaging/deb/make_config.yaml:1 |  |  |  |  |  |  |  |
| builds | localsend_app |  |  | app | flutter_distributor, package, --platform, linux, --targets, deb | ci | dichiarato | .github/workflows/build_linux_deb_arm64.yml:58 | flutter_distributor package --platform linux --targets deb | Builds the deb package on arm64. |  |  | `{"env": [{"name": "PATH", "at": ".github/workflows/build_linux_deb_arm64.yml:58"}, {"name": "HOME", "at": ".github/workflows/build_linux_deb_arm64.yml:58"}]}` | `[{"root": ".", "argv": ["dart", "pub", "global", "activate", "flutter_distributor"], "declared_in": ".github/workflows/build_linux_deb_arm64.yml:54"}]` |  | not measured |  |  |  | app/linux/packaging/deb/make_config.yaml:1 |  |  |  |  |  | yes | `{"PATH": "$PATH:$HOME/.pub-cache/bin"}` |
| builds | localsend_app |  |  | app | flutter_distributor, package, --platform, linux, --targets, rpm | ci | dichiarato | .github/workflows/build_linux_rpm_x64.yml:69 | flutter_distributor package --platform linux --targets rpm | Builds the rpm package. |  |  |  | `[{"root": ".", "argv": ["dart", "pub", "global", "activate", "flutter_distributor"], "declared_in": ".github/workflows/build_linux_rpm_x64.yml:53"}]` | A step patches the packaging tool before it. | not measured |  |  |  | app/linux/packaging/rpm/make_config.yaml:1 |  |  |  |  |  |  |  |
| builds | localsend_app |  | support/scripts/compile_linux_appimage.sh | . | appimage-builder | project | dichiarato | support/scripts/compile_linux_appimage.sh:38 | appimage-builder | Builds the AppImage on a maintainer's computer. |  |  | `{"env": [{"name": "APP_VERSION", "at": "support/build/appimage/AppImageBuilder_x86_64.yml:69"}]}` | `[{"root": ".", "argv": ["flutter", "build", "linux"], "declared_in": "support/scripts/compile_linux_appimage.sh:24"}]` | CI does the same with an action (build_linux_appimage_x64.yml:81), which has no words. | not measured |  |  |  | support/build/appimage/AppImageBuilder_x86_64.yml:69 |  |  |  |  |  |  |  |
| builds | localsend_app |  |  | . | appimage-builder, --recipe, AppImageBuilder.yml | project | dichiarato | README.md:322 | appimage-builder --recipe AppImageBuilder.yml | Builds the AppImage from its recipe. |  |  | `{"env": [{"name": "APP_VERSION", "at": "support/build/appimage/AppImageBuilder_x86_64.yml:69"}]}` |  |  | not measured |  | yes |  | support/build/appimage/AppImageBuilder_x86_64.yml:69 |  |  |  |  |  |  |  |
| builds | localsend_app |  | support/scripts/compile_linux_appimage.sh | . | flutter, build, linux | project | dichiarato | support/scripts/compile_linux_appimage.sh:24 | flutter build linux | Builds the Linux app in the AppImage script. |  |  |  |  | The script does not enter the app folder. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | localsend_app |  | support/scripts/compile_android_apk.sh | . | flutter, build, apk | project | dichiarato | support/scripts/compile_android_apk.sh:28 | flutter build apk | Builds the Android package for F-Droid's reproducible builds. |  |  |  |  | The script does not enter the app folder; README.md:270 writes the same words for the app folder. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | localsend_app |  | support/scripts/compile_android_appbundle.ps1 | app | fvm, flutter, build, appbundle | project | dichiarato | support/scripts/compile_android_appbundle.ps1:8 | fvm flutter build appbundle | Builds the Android bundle for the store. |  |  |  | `[{"root": "app", "argv": ["fvm", "flutter", "clean"], "declared_in": "support/scripts/compile_android_appbundle.ps1:6"}, {"root": "app", "argv": ["fvm", "flutter", "pub", "get"], "declared_in": "support/scripts/compile_android_appbundle.ps1:7"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | localsend_app |  | support/scripts/compile_ios.sh | app | fvm, flutter, build, ipa | project | dichiarato | support/scripts/compile_ios.sh:13 | fvm flutter build ipa | Builds the iOS archive. |  |  |  | `[{"root": "app", "argv": ["fvm", "flutter", "clean"], "declared_in": "support/scripts/compile_ios.sh:6"}, {"root": "app", "argv": ["fvm", "flutter", "pub", "get"], "declared_in": "support/scripts/compile_ios.sh:7"}, {"root": "app/ios", "argv": ["pod", "update"], "declared_in": "support/scripts/compile_ios.sh:11"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | localsend_app |  | support/scripts/compile_mac_dmg.sh | app | fvm, flutter, build, macos | project | dichiarato | support/scripts/compile_mac_dmg.sh:10 | fvm flutter build macos | Builds the macOS app. |  |  |  | `[{"root": "app", "argv": ["fvm", "flutter", "clean"], "declared_in": "support/scripts/compile_mac_dmg.sh:8"}, {"root": "app", "argv": ["fvm", "flutter", "pub", "get"], "declared_in": "support/scripts/compile_mac_dmg.sh:9"}]` |  | not measured |  |  | support/scripts/compile_mac_appstore.sh:8 |  |  |  |  |  |  |  |  |
| builds | localsend_app |  | support/scripts/compile_mac_dmg.sh | app | create-dmg, --volname, LocalSend, --window-size, 500, 300, --background, ../support/build/dmg/background.png, --icon, LocalSend.app, 130, 110, --app-drop-link, 360, 110, $DMG, build/macos/Build/Products/Release/LocalSend.app | project | dichiarato | support/scripts/compile_mac_dmg.sh:25 | create-dmg | Builds the disk image of macOS. |  |  | `{"tools": [{"name": "create-dmg", "at": "support/scripts/compile_mac_dmg.sh:2"}]}` |  | $DMG is a variable of the script. | not measured |  |  |  |  |  |  |  |  |  | yes |  |
| builds | localsend_app |  | support/scripts/compile_windows_exe.ps1 | app | fvm, flutter, build, windows | project | dichiarato | support/scripts/compile_windows_exe.ps1:9 | fvm flutter build windows | Builds the Windows app with the pinned Flutter. |  |  |  | `[{"root": "app", "argv": ["fvm", "flutter", "clean"], "declared_in": "support/scripts/compile_windows_exe.ps1:7"}, {"root": "app", "argv": ["fvm", "flutter", "pub", "get"], "declared_in": "support/scripts/compile_windows_exe.ps1:8"}]` |  | not measured |  |  | support/scripts/compile_windows_zip.ps1:9 |  |  |  |  |  |  |  |  |
| builds | localsend_app |  |  | . | iscc, /SMySignTool=${{ runner.temp }}\trusted-signing\sign.cmd `$f, /DPayloadDir=${{ runner.temp }}\inno, /DResultDir=${{ runner.temp }}\inno-result, support\scripts\compile_windows_exe-inno.iss | ci | dichiarato | .github/workflows/build_windows_exe.yml:130 | compile_windows_exe-inno.iss | Builds the signed Windows installer. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes |  |
| builds | localsend_app |  |  | . | iscc, /DSkipSignTool, /DSkipMsixHelper, /DPayloadDir=${{ runner.temp }}\inno, /DResultDir=${{ runner.temp }}\inno-result, support\scripts\compile_windows_exe-inno.iss | ci | dichiarato | .github/workflows/build_windows_exe_unsigned.yml:65 | iscc /DSkipSignTool | Builds the unsigned Windows installer. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes |  |
| builds | localsend_app |  | support/scripts/compile_windows_exe.ps1 | . | iscc, .\support\scripts\compile_windows_exe-inno.iss | project | dichiarato | support/scripts/compile_windows_exe.ps1:21 | iscc .\support\scripts\compile_windows_exe-inno.iss | Builds the Windows installer on a maintainer's computer. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | localsend_app |  | support/scripts/compile_windows_msix_store.ps1 | . | fvm, flutter, pub, run, msix:create, --store | project | dichiarato | support/scripts/compile_windows_msix_store.ps1:8 | fvm flutter pub run msix:create --store | Builds the package of the Microsoft Store. |  |  |  |  | The msix package is no dependency of any manifest, and the script does not enter the app folder; README.md:308 writes it without fvm. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | localsend_app |  |  | app | flutter, pub, run, msix:create | project | dichiarato | README.md:302 | flutter pub run msix:create | Builds a local Windows package. |  |  |  |  | The msix package is no dependency of any manifest. | not measured |  | yes |  |  |  |  |  |  |  |  |  |
| builds | app/windows |  |  | . | & $makepri.FullName, new, /pr, support\build\msix\content, /cf, support\build\msix\priconfig.xml, /mn, support\build\msix\content\AppxManifest.xml, /of, support\build\msix\content\resources.pri, /o | ci | dichiarato | .github/workflows/build_windows_exe.yml:55 | $makepri.FullName new | Builds the resources of the sparse package. |  |  |  |  |  | not measured |  |  | .github/workflows/build_windows_exe_unsigned.yml:44, .github/workflows/build_windows_zip_x64.yml:49, .github/workflows/build_windows_zip_arm64.yml:69 |  |  |  |  |  |  | yes |  |
| builds | app/windows |  |  | . | & 'C:\Program Files (x86)\Windows Kits\10\App Certification Kit\makeappx.exe', pack, /o, /d, support\build\msix\content, /nv, /p, app\windows\localsend_msix_helper.msix | ci | dichiarato | .github/workflows/build_windows_exe.yml:56 | makeappx.exe' pack | Builds the sparse package that the Windows app installs. |  |  |  |  |  | not measured |  |  | .github/workflows/build_windows_exe_unsigned.yml:45, .github/workflows/build_windows_zip_x64.yml:50, .github/workflows/build_windows_zip_arm64.yml:70 |  |  |  |  |  |  | yes |  |
| builds | app/windows |  | support/scripts/compile_windows_msix_helper.ps1 | . | MakePri.exe, new, /pr, .\support\build\msix\content, /cf, .\support\build\msix\priconfig.xml, /mn, .\support\build\msix\content\AppxManifest.xml, /of, .\support\build\msix\content\resources.pri, /o | project | dichiarato | support/scripts/compile_windows_msix_helper.ps1:6 | MakePri.exe new | Builds the resources of the sparse package on a maintainer's computer. |  |  |  |  | compile_windows_exe.ps1:2 does the same with the path of the tool. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | app/windows |  | support/scripts/compile_windows_msix_helper.ps1 | . | MakeAppx.exe, pack, /o, /d, .\support\build\msix\content, /nv, /p, .\app\windows\localsend_msix_helper.msix | project | dichiarato | support/scripts/compile_windows_msix_helper.ps1:8 | MakeAppx.exe pack | Builds the sparse package on a maintainer's computer. |  |  |  |  | compile_windows_exe.ps1:3 does the same with the path of the tool. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | localsend-cli |  |  | . | cargo, build, --release, --package, localsend-cli | ci | dichiarato | .github/workflows/build_linux_cli.yml:41 | cargo build --release --package localsend-cli | Builds the terminal client. |  |  |  | `[{"root": ".", "argv": ["rustup", "toolchain", "install"], "declared_in": ".github/workflows/build_linux_cli.yml:38"}]` |  | not measured |  |  | .github/workflows/build_windows_cli_exe.yml:48 |  |  |  |  |  |  |  |  |
| builds | localsend-cli |  | support/scripts/compile_mac_cli.sh | . | cargo, build, --release, --package, localsend-cli, --target, aarch64-apple-darwin | project | dichiarato | support/scripts/compile_mac_cli.sh:10 | --target aarch64-apple-darwin | Builds the terminal client for Apple processors. |  |  |  | `[{"root": ".", "argv": ["rustup", "target", "add", "aarch64-apple-darwin", "x86_64-apple-darwin"], "declared_in": "support/scripts/compile_mac_cli.sh:5"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | localsend-cli |  | support/scripts/compile_mac_cli.sh | . | cargo, build, --release, --package, localsend-cli, --target, x86_64-apple-darwin | project | dichiarato | support/scripts/compile_mac_cli.sh:11 | --target x86_64-apple-darwin | Builds the terminal client for Intel Macs. |  |  |  | `[{"root": ".", "argv": ["rustup", "target", "add", "aarch64-apple-darwin", "x86_64-apple-darwin"], "declared_in": "support/scripts/compile_mac_cli.sh:5"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | server |  |  | . | cargo, build, --release, -p, server, &&, cp, target/release/server, /server-bin | project | dichiarato | server/Dockerfile:15 | cargo build --release -p server | Builds the signaling server inside its image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes |  |
| builds | server |  |  | . | docker, build, -f, server/Dockerfile, . | project | dichiarato | server/Dockerfile:2 | docker build -f server/Dockerfile . | Builds the image of the signaling server. |  |  |  |  | Written in a comment of the Dockerfile. | not measured |  | yes |  | server/Dockerfile:3 |  |  |  |  |  |  |  |
| builds | packages/localsend_isolates/rust_builder |  |  | packages/localsend_isolates/rust_builder/cargokit | run_build_tool.sh, build-gradle | project | dichiarato | packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:70 | build-gradle | Builds the Rust library during an Android build. |  |  | `{"env": [{"name": "CARGOKIT_ROOT_PROJECT_DIR", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:71"}, {"name": "CARGOKIT_TOOL_TEMP_DIR", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:72"}, {"name": "CARGOKIT_MANIFEST_DIR", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:73"}, {"name": "CARGOKIT_CONFIGURATION", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:74"}, {"name": "CARGOKIT_TARGET_TEMP_DIR", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:75"}, {"name": "CARGOKIT_OUTPUT_DIR", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:76"}, {"name": "CARGOKIT_NDK_VERSION", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:77"}, {"name": "CARGOKIT_SDK_DIR", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:78"}, {"name": "CARGOKIT_MIN_SDK_VERSION", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:80"}, {"name": "CARGOKIT_TARGET_PLATFORMS", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:81"}, {"name": "CARGOKIT_JAVA_HOME", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:82"}]}` |  | Started by the Gradle build of the plugin, never by a person; on Windows the script is run_build_tool.cmd. | not measured |  |  |  |  |  |  |  |  | packages/localsend_isolates/rust |  |  |
| builds | packages/localsend_isolates/rust_builder |  |  | packages/localsend_isolates/rust_builder/cargokit | ${cargokit_cmake_root}/run_build_tool${SCRIPT_EXTENSION}, build-cmake | project | dichiarato | packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:74 | build-cmake | Builds the Rust library during a Linux or Windows build. |  |  | `{"env": [{"name": "CARGOKIT_CONFIGURATION", "at": "packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:38"}, {"name": "CARGOKIT_MANIFEST_DIR", "at": "packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:39"}, {"name": "CARGOKIT_TARGET_TEMP_DIR", "at": "packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:40"}, {"name": "CARGOKIT_OUTPUT_DIR", "at": "packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:41"}, {"name": "CARGOKIT_TARGET_PLATFORM", "at": "packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:42"}, {"name": "CARGOKIT_TOOL_TEMP_DIR", "at": "packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:43"}, {"name": "CARGOKIT_ROOT_PROJECT_DIR", "at": "packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:44"}]}` |  | Started by the CMake build of the plugin, never by a person. | not measured |  |  | packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:64 |  |  |  |  |  | packages/localsend_isolates/rust | yes |  |
| builds | packages/localsend_isolates/rust_builder |  |  | packages/localsend_isolates/rust_builder | sh, $PODS_TARGET_SRCROOT/../cargokit/build_pod.sh, ../../rust, rust_lib_localsend_app | project | dichiarato | packages/localsend_isolates/rust_builder/ios/rust_lib_localsend_app.podspec:32 | cargokit/build_pod.sh | Builds the Rust library during an iOS or macOS build. |  |  | `{"env": [{"name": "PLATFORM_NAME", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:17"}, {"name": "ARCHS", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:20"}, {"name": "CONFIGURATION", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:23"}, {"name": "PODS_TARGET_SRCROOT", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:26"}, {"name": "TARGET_TEMP_DIR", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:29"}, {"name": "PODS_CONFIGURATION_BUILD_DIR", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:32"}, {"name": "PRODUCT_NAME", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:32"}, {"name": "SRCROOT", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:38"}, {"name": "PODS_ROOT", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:41"}, {"name": "OBJROOT", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:57"}, {"name": "BUILT_PRODUCTS_DIR", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:57"}, {"name": "EXECUTABLE_PATH", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:58"}]}` |  | Started by the pod of the plugin, never by a person. | not measured |  |  | packages/localsend_isolates/rust_builder/macos/rust_lib_localsend_app.podspec:32 |  |  |  |  |  | packages/localsend_isolates/rust | yes |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | whole_system | ports | before | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | app | flutter, run | proposal | proposto | Starts the signaling server, the terminal client and the app. | No file starts the parts together and none of them needs another: the server, the terminal client and the app are started one by one, on separate devices or with LOCALSEND_PORT changed, because the app and the terminal client share their default port. | yes | `[{"service": "server", "port": 3000, "port_in": "server/src/main.rs:19"}, {"service": "localsend_app", "port": 53317, "port_in": "packages/localsend_isolates/lib/constants.dart:14"}, {"service": "localsend-cli", "port": 53317, "port_in": "cli/src/storage/config.rs:34"}]` | `[{"root": ".", "argv": ["cargo", "run", "--package", "server"], "declared_in": "server/Cargo.toml:2"}, {"root": ".", "argv": ["cargo", "run", "--package", "localsend-cli"], "declared_in": "cli/Cargo.toml:7"}, {"root": "app", "argv": ["flutter", "pub", "get"], "declared_in": "README.md:160"}]` | README.md:161, server/src/main.rs:32, cli/src/main.rs:67, app/lib/provider/network/webrtc/signaling_provider.dart:22 | The app of this version does not connect to the signaling server, so the app and the terminal client are already a working system. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SERVER_IP | Address the signaling server listens on. | no | server | starts | server/src/main.rs:18 | no | server/src/main.rs:18 |  |  |
| SERVER_PORT | Port the signaling server listens on. | no | server | starts | server/src/main.rs:19 | no | server/src/main.rs:19 |  |  |
| MAX_CONNECTIONS_PER_IP | Connections allowed per address. | no | server | starts | server/src/controller/ws_controller.rs:26 | no | server/src/controller/ws_controller.rs:27 |  |  |
| MAX_REQUESTS_PER_IP_PER_HOUR | Requests allowed per address and hour. | no | server | starts | server/src/controller/ws_controller.rs:33 | no | server/src/controller/ws_controller.rs:34 |  |  |
| LOCALSEND_ALIAS | Name of the device in the terminal client; the host name without it. | no | localsend-cli | starts | cli/src/main.rs:38 | no | cli/src/storage/config.rs:54 |  |  |
| LOCALSEND_PORT | Port of the HTTP server of the terminal client. | no | localsend-cli | starts | cli/src/main.rs:42 | no | cli/src/storage/config.rs:34 |  |  |
| LOCALSEND_DESTINATION | Folder where the terminal client saves files; the downloads folder without it. | no | localsend-cli | starts | cli/src/main.rs:46 | no | cli/src/storage/config.rs:58 |  |  |
| XDG_CONFIG_HOME | Configuration folder of the user: files of the terminal client and autostart entry of the app on Linux. | no | localsend-cli, localsend_app | starts | cli/src/storage/mod.rs:67, app/lib/util/native/autostart_helper.dart:127 | no | cli/src/storage/mod.rs:71 |  |  |
| APPDATA | Profile folder of Windows, where the settings and the Send to shortcut are; Windows sets it. | no | localsend_app | starts | app/lib/provider/persistence_provider.dart:36, app/lib/provider/persistence_provider.dart:41, app/lib/util/native/context_menu_helper.dart:63 | yes |  |  |  |
| HOME | Home folder of the user; the system sets it. | no | localsend_app, build_tool | starts, builds | app/lib/util/native/directories.dart:25, app/lib/util/native/directories.dart:27, app/lib/util/native/autostart_helper.dart:128, packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/rustup.dart:122, .github/workflows/build_linux_tar_arm64.yml:40, .github/workflows/build_linux_deb_arm64.yml:40, .github/workflows/build_linux_deb_arm64.yml:58, .github/workflows/build_linux_appimage_arm64.yml:43, .github/workflows/build_linux_rpm_x64.yml:60 | no |  |  | downloads folder when the system gives none |
| HOMEPATH | Home folder of the user on Windows; the system sets it. | no | localsend_app | starts | app/lib/util/native/directories.dart:20, app/lib/util/native/directories.dart:22 | no |  |  | downloads folder when Windows gives none |
| XDG_SESSION_TYPE | Kind of the desktop session on Linux; the system sets it. | no | localsend_app | starts | app/lib/util/native/platform_check.dart:6 | no |  |  | first guess of a Wayland session |
| SNAP | Says that the app runs inside a snap; the snap sets it. | no | localsend_app | starts | app/lib/util/native/tray_helper.dart:36 | no |  |  | tray icon inside a snap |
| GTK_CSD | Asks for client side window decorations on Linux. | no | app/linux | starts | app/linux/my_application.cc:56 | no |  |  | header bar drawn by the app |
| FLUTTER_VERSION | Flutter version the workflows install; every workflow that builds the app sets it. | no |  | tests, builds | .github/workflows/ci.yml:21, .github/workflows/ci.yml:45, .github/workflows/build_android_apk.yml:63, .github/workflows/build_linux_appimage_arm64.yml:43, .github/workflows/build_linux_appimage_x64.yml:43, .github/workflows/build_linux_deb_arm64.yml:40, .github/workflows/build_linux_deb_x64.yml:39, .github/workflows/build_linux_rpm_x64.yml:37, .github/workflows/build_linux_tar_arm64.yml:40, .github/workflows/build_linux_tar_x64.yml:39, .github/workflows/build_windows_exe.yml:42, .github/workflows/build_windows_exe_unsigned.yml:37, .github/workflows/build_windows_zip_arm64.yml:44, .github/workflows/build_windows_zip_x64.yml:42 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:10", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_android_apk.yml:8", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_linux_appimage_arm64.yml:7", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_linux_appimage_x64.yml:8", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_linux_deb_arm64.yml:8", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_linux_deb_x64.yml:8", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_linux_rpm_x64.yml:8", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_linux_tar_arm64.yml:8", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_linux_tar_x64.yml:8", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_windows_exe.yml:8", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_windows_exe_unsigned.yml:7", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_windows_zip_arm64.yml:9", "how": "literal"}, {"where": "ci", "at": ".github/workflows/build_windows_zip_x64.yml:8", "how": "literal"}]` |  |
| APK_BUILD_DIR | Folder where the workflow copies the repository for the Android build. | no |  | builds | .github/workflows/build_android_apk.yml:39, .github/workflows/build_android_apk.yml:43, .github/workflows/build_android_apk.yml:79 | yes |  | `[{"where": "ci", "at": ".github/workflows/build_android_apk.yml:9", "how": "literal"}]` |  |
| APP_VERSION | Version in the name of the AppImage. | no |  | builds | support/build/appimage/AppImageBuilder_x86_64.yml:69, support/build/appimage/AppImageBuilder_arm_64.yml:69, support/scripts/compile_linux_appimage.sh:39 | yes |  | `[{"where": "ci", "at": ".github/workflows/build_linux_appimage_x64.yml:83", "how": "reference"}, {"where": "ci", "at": ".github/workflows/build_linux_appimage_arm64.yml:84", "how": "reference"}, {"where": "script", "at": "support/scripts/compile_linux_appimage.sh:32", "how": "reference"}]` |  |
| ENCODED_STRING | Encoded signing files of Android, in two steps: the properties and the keystore. | yes |  | builds, release | .github/workflows/build_android_apk.yml:46, .github/workflows/build_android_apk.yml:52 | yes |  | `[{"where": "ci", "at": ".github/workflows/build_android_apk.yml:45", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_android_apk.yml:51", "how": "secret"}]` |  |
| ANDROID_KEY_PROPERTIES | Secret of the repository with the signing properties of Android. | yes |  | builds, release | .github/workflows/build_android_apk.yml:45 | yes |  | `[{"where": "ci", "at": ".github/workflows/build_android_apk.yml:45", "how": "secret"}]` |  |
| ANDROID_KEY_STORE | Secret of the repository with the keystore of Android. | yes |  | builds, release | .github/workflows/build_android_apk.yml:51 | yes |  | `[{"where": "ci", "at": ".github/workflows/build_android_apk.yml:51", "how": "secret"}]` |  |
| AZURE_CLIENT_ID | Identifier of the Azure application that signs the binaries; kept as a secret, it is no credential. | no |  | release | .github/workflows/build_windows_exe.yml:48, .github/workflows/build_windows_cli_exe.yml:56, .github/workflows/build_windows_zip_arm64.yml:83, .github/workflows/build_windows_zip_x64.yml:63 | yes |  | `[{"where": "ci", "at": ".github/workflows/build_windows_exe.yml:48", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_windows_cli_exe.yml:56", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_windows_zip_arm64.yml:83", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_windows_zip_x64.yml:63", "how": "secret"}]` |  |
| AZURE_TENANT_ID | Identifier of the Azure tenant; kept as a secret, it is no credential. | no |  | release | .github/workflows/build_windows_exe.yml:49, .github/workflows/build_windows_cli_exe.yml:57, .github/workflows/build_windows_zip_arm64.yml:84, .github/workflows/build_windows_zip_x64.yml:64 | yes |  | `[{"where": "ci", "at": ".github/workflows/build_windows_exe.yml:49", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_windows_cli_exe.yml:57", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_windows_zip_arm64.yml:84", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_windows_zip_x64.yml:64", "how": "secret"}]` |  |
| AZURE_SUBSCRIPTION_ID | Identifier of the Azure subscription; kept as a secret, it is no credential. | no |  | release | .github/workflows/build_windows_exe.yml:50, .github/workflows/build_windows_cli_exe.yml:58, .github/workflows/build_windows_zip_arm64.yml:85, .github/workflows/build_windows_zip_x64.yml:65 | yes |  | `[{"where": "ci", "at": ".github/workflows/build_windows_exe.yml:50", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_windows_cli_exe.yml:58", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_windows_zip_arm64.yml:85", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_windows_zip_x64.yml:65", "how": "secret"}]` |  |
| GITHUB_TOKEN | Token of the workflow run for the draft release and its files; Cargokit reads the same name to publish precompiled binaries, which nothing here asks for. | yes | build_tool | release | .github/workflows/release.yml:92, packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/build_tool.dart:161 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:92", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:110", "how": "secret"}]` |  |
| WINGET_TOKEN | Token that publishes on WinGet. | yes |  | release | .github/workflows/winget.yml:22, .github/workflows/winget.yml:29 | yes |  | `[{"where": "ci", "at": ".github/workflows/winget.yml:22", "how": "secret"}, {"where": "ci", "at": ".github/workflows/winget.yml:29", "how": "secret"}]` |  |
| PRIVATE_KEY | Signing key of the precompiled binaries of Cargokit; nothing in the project uses them. | yes | build_tool | release | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/build_tool.dart:157 | no |  |  | publication of precompiled binaries by Cargokit |
| FLUTTER_ROOT | Flutter SDK whose Dart runs the Cargokit build tool; the Flutter build sets it. | no | packages/localsend_isolates/rust_builder | builds | packages/localsend_isolates/rust_builder/cargokit/run_build_tool.sh:17, packages/localsend_isolates/rust_builder/cargokit/run_build_tool.cmd:14, .github/workflows/build_linux_rpm_x64.yml:41 | no | packages/localsend_isolates/rust_builder/cargokit/run_build_tool.sh:18 |  |  |
| PATH | Search path, where the build tool looks for rustup. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/util.dart:154, packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/rustup.dart:118, packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:10 | no | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/util.dart:154 | `[{"where": "ci", "at": ".github/workflows/build_linux_deb_arm64.yml:58", "how": "reference"}]` |  |
| USERPROFILE | Home folder on Windows; the system sets it. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/rustup.dart:121, .github/workflows/build_windows_zip_arm64.yml:44 | no |  |  | search of rustup in the home folder on Windows |
| CARGOKIT_VERBOSE | Turns on the verbose log of Cargokit. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/build_tool.dart:33 | no |  |  | verbose log of the native build |
| CARGOKIT_CONFIGURATION | Debug or release, given by the native build. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/environment.dart:13 | yes |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:74", "how": "reference"}, {"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:38", "how": "reference"}, {"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:23", "how": "reference"}]` |  |
| CARGOKIT_TARGET_TEMP_DIR | Folder of the Rust build, given by the native build. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/environment.dart:19 | yes |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:75", "how": "reference"}, {"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:40", "how": "reference"}, {"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:29", "how": "reference"}]` |  |
| CARGOKIT_OUTPUT_DIR | Folder of the built library, given by the native build. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/environment.dart:22 | yes |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:76", "how": "reference"}, {"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:41", "how": "reference"}, {"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:32", "how": "reference"}]` |  |
| CARGOKIT_MANIFEST_DIR | Folder of the crate, given by the native build. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/environment.dart:25 | yes |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:73", "how": "reference"}, {"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:39", "how": "reference"}, {"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:26", "how": "reference"}]` |  |
| CARGOKIT_ROOT_PROJECT_DIR | Folder of the native project, given by the native build. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/environment.dart:29 | yes |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:71", "how": "reference"}, {"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:44", "how": "reference"}, {"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:38", "how": "reference"}]` |  |
| CARGOKIT_DARWIN_PLATFORM_NAME | Apple platform of the build, on iOS and macOS only. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/environment.dart:35 | yes |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:17", "how": "reference"}]` |  |
| CARGOKIT_DARWIN_ARCHS | Processors of the build, on iOS and macOS only. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/environment.dart:39 | yes |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:20", "how": "reference"}]` |  |
| CARGOKIT_MIN_SDK_VERSION | Lowest Android version, on Android only. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/environment.dart:42 | yes |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:80", "how": "reference"}]` |  |
| CARGOKIT_NDK_VERSION | Version of the Android native tools, on Android only. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/environment.dart:43 | yes |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:77", "how": "reference"}]` |  |
| CARGOKIT_SDK_DIR | Folder of the Android SDK, on Android only. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/environment.dart:44 | yes |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:78", "how": "reference"}]` |  |
| CARGOKIT_JAVA_HOME | Folder of the JDK, on Android only. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/environment.dart:45 | yes |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:82", "how": "reference"}]` |  |
| CARGOKIT_TARGET_PLATFORMS | Android processors of the build, on Android only. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/environment.dart:47 | yes |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:81", "how": "reference"}]` |  |
| CARGOKIT_TARGET_PLATFORM | Platform of the build, on Linux and Windows only. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/environment.dart:50 | yes |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:42", "how": "reference"}]` |  |
| CARGOKIT_TOOL_TEMP_DIR | Folder of the build tool itself, given by the native build. | no | packages/localsend_isolates/rust_builder, build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/run_build_tool.sh:7, packages/localsend_isolates/rust_builder/cargokit/run_build_tool.cmd:8, packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/android_environment.dart:151 | yes |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/gradle/plugin.gradle:72", "how": "reference"}, {"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/cmake/cargokit.cmake:43", "how": "reference"}, {"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:35", "how": "reference"}]` |  |
| _CARGOKIT_NDK_LINK_TARGET | Target the build tool gives to itself when it links for Android. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/android_environment.dart:30, packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/build_tool.dart:239 | no |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/android_environment.dart:163", "how": "reference"}]` | linker step of an Android build |
| _CARGOKIT_NDK_LINK_CLANG | Compiler the build tool gives to itself when it links for Android. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/android_environment.dart:25 | no |  | `[{"where": "script", "at": "packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/android_environment.dart:164", "how": "reference"}]` | linker step of an Android build |
| CARGO_ENCODED_RUSTFLAGS | Extra flags of the Rust compiler, kept by the Android build. | no | build_tool | builds | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/android_environment.dart:188 | no | packages/localsend_isolates/rust_builder/cargokit/build_tool/lib/src/android_environment.dart:188 |  |  |
| PLATFORM_NAME | Apple platform of the pod build; Xcode sets it. | no | packages/localsend_isolates/rust_builder | builds | packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:17 | yes |  |  |  |
| ARCHS | Processors of the pod build; Xcode sets it. | no | packages/localsend_isolates/rust_builder | builds | packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:20 | yes |  |  |  |
| CONFIGURATION | Debug or release of the pod build; Xcode sets it. | no | packages/localsend_isolates/rust_builder | builds | packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:23 | yes |  |  |  |
| PODS_TARGET_SRCROOT | Source folder of the pod; Xcode sets it. | no | packages/localsend_isolates/rust_builder | builds | packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:26 | yes |  |  |  |
| TARGET_TEMP_DIR | Temporary folder of the pod build; Xcode sets it. | no | packages/localsend_isolates/rust_builder | builds | packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:29 | yes |  |  |  |
| PODS_CONFIGURATION_BUILD_DIR | Output folder of the pods; Xcode sets it. | no | packages/localsend_isolates/rust_builder | builds | packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:32 | yes |  |  |  |
| PRODUCT_NAME | Name of the pod product; Xcode sets it. | no | packages/localsend_isolates/rust_builder | builds | packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:32 | yes |  |  |  |
| SRCROOT | Folder of the Xcode project; Xcode sets it. | no | packages/localsend_isolates/rust_builder | builds | packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:38 | yes |  |  |  |
| PODS_ROOT | Folder of the pods; Xcode sets it. | no | packages/localsend_isolates/rust_builder | builds | packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:41 | yes |  |  |  |
| OBJROOT | Folder of the intermediate files; Xcode sets it. | no | packages/localsend_isolates/rust_builder | builds | packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:57 | yes |  |  |  |
| BUILT_PRODUCTS_DIR | Folder of the built products; Xcode sets it. | no | packages/localsend_isolates/rust_builder | builds | packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:57 | yes |  |  |  |
| EXECUTABLE_PATH | Path of the built library; Xcode sets it. | no | packages/localsend_isolates/rust_builder | builds | packages/localsend_isolates/rust_builder/cargokit/build_pod.sh:58 | yes |  |  |  |
| CARGO_CFG_WINDOWS | Says that the build is for Windows; Cargo sets it. | no | localsend-cli | builds | cli/build.rs:4 | no |  |  | icon and version of the Windows program |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| localsend |  | certificate | with_client_cert_verifier | Every device presents its own self-signed certificate to another one while encryption is on. | packages/core/src/http/server/mod.rs:565 | packages/core/src/http/server/common/client_cert_verifier.rs:54 | `{"from": "seed", "env": [], "at": "app/lib/provider/persistence_provider.dart:177"}` | File sending to a device, File reception with confirmation, Device search in the local network | The app creates the certificate at its first start, the terminal client too (cli/src/storage/identity.rs:39). It is optional while a browser page is served. |
| localsend | Upload page | form | prompt(i18n.enterPin | The page asks for the PIN when the person who receives set one. | packages/core/assets/web/upload.html:249 | packages/core/src/http/server/v2.rs:235 | `{"from": "none", "env": []}` |  | No PIN is asked by default; the terminal client never sets one. |
| localsend | Download page | form | prompt(i18n.enterPin | The page asks for the PIN when the person who shares set one. | packages/core/assets/web/download.html:155 | packages/core/src/http/server/web.rs:328 | `{"from": "none", "env": []}` |  | No PIN is asked by default; the terminal client never sets one. |
| localsend | Waiting for response | form | PinDialog | The app asks for the PIN of the receiver when the receiver set one. | app/lib/provider/network/send_provider.dart:282 | packages/core/src/http/server/v2.rs:235 | `{"from": "none", "env": []}` |  | The terminal client does not support a PIN of the receiver. |
| localsend |  | token | showToken | A second start of the app proves with a stored random token that it runs on the same profile. | packages/localsend_isolates/lib/util/show_instance.dart:44 | packages/core/src/http/server/internal.rs:59 | `{"from": "seed", "env": [], "at": "app/lib/provider/persistence_provider.dart:169"}` | Handover to the running instance | The app creates the token at its first start. |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The git submodule support/submodules/flutter (the Flutter SDK) is not in the checkout. | The submodule is not initialised: only its commit is recorded. The app is built with a Flutter SDK of the same version installed elsewhere. |
| The flows from the app to the signaling server and to the STUN server (device presence, WebRTC reception) are not drawn. | app/lib/provider/network/webrtc/signaling_provider.dart:22 sets webRTCEnabled to false and app/lib/config/init.dart:238 is the only caller, so the code is not reached in this version; the nodes stay because the code and the server are there. |
| Where the public signaling server (wss://public.localsend.org/v1/ws) is deployed and with which values. | The repository has only the Dockerfile of the server: no workflow builds or deploys the image and no file sets its variables. |
| The receiving side of a transfer is drawn inside the same system: an arrow from the HTTP client to the Protocol routes goes to another device. | Each device runs both sides; another implementation of the protocol could answer instead. |
| The version 3 routes have no flow. | No caller of this version selects the version 3 client; the client also calls version 3 paths (prepare-upload, upload, cancel) that the server does not serve. |
| Where the received files end for a device that saves to the gallery. | The gallery plugin (gal) writes them after they went through the cache; its code is a dependency. |
| The sites opened in a browser from the app (localsend.org, GitHub, Codeberg, GitHub Sponsors, Ko-fi, Apple's terms) are not nodes. | The app only opens the address; it exchanges no data with them. |
| The distribution channels named in CONTRIBUTING.md (Scoop, Chocolatey, Homebrew, Flathub, AUR, Nixpkgs, F-Droid, Snap, Microsoft Store, Amazon) and Weblate are not nodes. | Only documentation names them: their configuration lives in other repositories or services. |
| app/web (a page and a manifest) belongs to the App node and starts nothing. | It is the scaffold of Flutter's web target; no workflow, script or document builds it, and the app uses native libraries a browser does not have. |
| support/docs, support/readme, the root documents (README, CONTRIBUTING, CHANGELOG, CODE_SIGNING, AGENTS, CLAUDE) and the root manifests are owned by no other node than the whole system. | They are documentation and workspace configuration. |
| The lines that call the Apple notary tool in the two macOS scripts were not read. | They hold the name of a password variable and stay masked; the step is cited by the text printed before it. |

### Of the graph

| what | class |
| --- | --- |
| the name rust_lib_localsend_app is declared by three modules (the pub package in rust_builder, the crate in rust, the Gradle build in rust_builder/android) and localsend_app by two (the pub package and the CMake project of Windows): here the colliding ones have name null, declared_name, and are named by their root | same_name_several_modules |
| two workspaces share the root: the pub workspace _localsend_workspace and the Cargo workspace, which declares no name and is named by its root | two_workspaces_one_root |
| the calls of the app cross a generated bridge: Dart (app and localsend_isolates) calls packages/localsend_isolates/lib/rust, generated by flutter_rust_bridge, which reaches the functions of packages/localsend_isolates/rust/src/api (58 public functions in 10 files) through 8,235 lines of generated Rust; the route is joined at the Rust HTTP client and reached_from lists the way up by hand | generated_bridge |
| the host of every protocol call is a peer found at run time: caller and route are joined by method and path alone, and both ends are the same crate on two devices | address_at_run_time |
| the routes are the arms of one match on method and path in packages/core/src/http/server/mod.rs, no router declares them; /api/localsend/v1/info and /api/localsend/v2/info share one arm | hand_written_router |
| GET /api/localsend/v1/info has no caller: it answers clients of other versions | route_without_caller |
| GET / has no caller in code: a person opens the address shown by app/lib/pages/web_share_page.dart or by the terminal client | route_without_caller |
| the version 3 client calls POST /api/localsend/v3/prepare-upload, /v3/upload and /v3/cancel (packages/core/src/http/client/v3.rs, lines 157, 221 and 263), which no server of this repository serves | caller_without_route |
| the version 3 client is built by no caller of the app or of the terminal client: both ask for version 2 | unreached_code |
| the signaling connection, the WebRTC reception and the STUN server are behind webRTCEnabled, a constant that is false | unreached_code |
| the 10 integration tests of packages/core, the tests of localsend_isolates and the stress_send example (packages/core/examples/stress_send.rs:6) call the routes too; their calls are not listed as callers | test_callers_not_listed |
| 215 callbacks of widgets (onPressed, onTap, onChanged, onSelected) in app/lib/pages and app/lib/widget: the ones that start something of the product are listed, the others change one setting, close a dialog or move inside a page | actions_not_enumerated |
| the dialogs of app/lib/widget/dialogs are not pages: none has a route and each is opened by a page of the list | dialogs_not_pages |
| the pages are pushed by code (Routerino and the navigator key): no line declares a path for them | navigation_without_paths |
| about 30 preferences of the settings are grouped in one store, app-settings/settings; PersistenceService has one getter and one setter for each | stores_grouped |
| the platform preferences on Android, iOS, macOS and Linux are written by the shared_preferences plugin, a dependency | store_in_dependency |
| app/lib/gen (61 files), the .mapper.dart files, packages/localsend_isolates/lib/rust and rust/src/frb_generated.rs are generated and tracked | generated_code |
| support/submodules/flutter is a git submodule that is not in the checkout | submodule_absent |
| packages/localsend_isolates/rust_builder/cargokit is a vendored copy of Cargokit: its build_tool is a module, whose 19 Dart files were not read beyond the variables they read | vendored_code |
| the plugin rust_builder has one native build per platform (CMake on Linux and Windows, a podspec on iOS and macOS, Gradle on Android): only the Gradle one is a module | native_builds_of_a_plugin |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| _localsend_workspace | The root of the pub workspace starts, tests and builds nothing. | It is a virtual root with three members. | not_started |
| _localsend_workspace | No tests of its own. | It is a virtual root. | no_tests |
| _localsend_workspace | Nothing to debug. | It is a virtual root. | no_debug |
| . | The root of the Cargo workspace starts nothing. | It is a virtual root with four members. | not_started |
| . | No tests of its own. | It is a virtual root; CI tests two members and checks two others. | no_tests |
| . | Nothing to debug. | It is a virtual root. | no_debug |
| localsend_app | No debug configuration is tracked. | No launch file is in the repository; flutter run itself starts in debug mode. | no_debug |
| localsend_app | The screens of the app have no test that drives them on a device or in a window. | No integration_test folder and no driver; the two widget tests mount single dialogs without a device. | no_ui_tests |
| localsend_isolates | It is not started by itself. | It is a library: the app starts its isolates. | not_started |
| localsend_isolates | No debug command. | It is a library. | no_debug |
| typed_isolates | It is not started. | It is a library. | not_started |
| typed_isolates | It has no tests. | No test folder and no test dependency. | no_tests |
| typed_isolates | No debug command. | It is a library. | no_debug |
| packages/localsend_isolates/rust_builder | It is not started. | It is the Flutter plugin that builds the Rust library during the build of the app. | not_started |
| packages/localsend_isolates/rust_builder | It declares flutter_test and has no tests. | No test folder. | no_tests |
| packages/localsend_isolates/rust_builder | No debug command. | It is build machinery. | no_debug |
| build_tool | It is not started by a person. | It is the vendored Cargokit tool the native builds call. | not_started |
| build_tool | It declares the test package and has no tests in this copy. | The vendored copy has no test folder. | no_tests |
| build_tool | No debug command. | It is vendored build machinery. | no_debug |
| localsend | It is not started. | It is a library. | not_started |
| localsend | No debug command. | It is a library. | no_debug |
| packages/localsend_isolates/rust | It is not started. | It is a library loaded by the app. | not_started |
| packages/localsend_isolates/rust | It has no tests. | No test in its source; CI only checks it. | no_tests |
| packages/localsend_isolates/rust | No debug command. | It is a library. | no_debug |
| server | No debug command. | None is declared and no attach convention of the runtime is documented for a Rust program. | no_debug |
| localsend-cli | No debug command. | None is declared and no attach convention of the runtime is documented for a Rust program. | no_debug |
| localsend-cli | The terminal screens (event log, device list, file picker) have no test that drives a terminal. | The unit tests call functions only. | no_ui_tests |
| localsend | The download, upload and error pages have no browser test. | The integration tests call the routes over HTTP and open no page. | no_ui_tests |
| app/android | The Gradle build is not started by itself. | Flutter starts it. | not_started |
| app/android | It has no tests. | It only includes the app project. | no_tests |
| app/android | No debug command. | None is declared. | no_debug |
| :app | The Android project is not started by itself. | Flutter starts it with the app. | not_started |
| :app | It has no tests. | No test source set in app/android/app/src. | no_tests |
| :app | No debug command. | None is declared. | no_debug |
| :app | The Gradle build commands are not listed. | The wrapper script and its jar are not tracked, only their properties: Flutter runs Gradle by itself. | not_established |
| packages/localsend_isolates/rust_builder/android | It is not started. | It is the Android library of the plugin. | not_started |
| packages/localsend_isolates/rust_builder/android | It has no tests. | It only builds the Rust library. | no_tests |
| packages/localsend_isolates/rust_builder/android | No debug command. | It is build machinery. | no_debug |
| app/ios | The Xcode project is not started by itself. | Flutter starts it with the app. | not_started |
| app/ios | It has no tests. | No test target files are tracked. | no_tests |
| app/ios | No debug command. | None is declared beyond the Xcode schemes Flutter uses. | no_debug |
| app/macos | The Xcode project is not started by itself. | Flutter starts it with the app. | not_started |
| app/macos | It has no tests. | No test target files are tracked. | no_tests |
| app/macos | No debug command. | None is declared beyond the Xcode schemes Flutter uses. | no_debug |
| app/linux | The CMake project is not started by itself. | Flutter starts it with the app. | not_started |
| app/linux | It has no tests. | It is the native host of the app. | no_tests |
| app/linux | No debug command. | None is declared. | no_debug |
| app/windows | The CMake project is not started by itself. | Flutter starts it with the app. | not_started |
| app/windows | It has no tests. | It is the native host of the app. | no_tests |
| app/windows | No debug command. | None is declared. | no_debug |
| localsend_app | dart format and flutter analyze (CI), flutter clean, the removal of the generated folder, the copies and archives of the packages, codesign, the notarization and stapler steps, signtool and the signing actions, the release and WinGet actions. | They lint, format, clean, package or release. | other_kind |
| localsend | cargo clippy --features full --all-targets (CI) and the stress test example stress_send (packages/core/examples/stress_send.rs:6). | The first lints; the second loads a running receiver with many files. | other_kind |
| packages/localsend_isolates/rust | cargo check --package rust_lib_localsend_app --package localsend-cli (.github/workflows/ci.yml:92). | It checks that the two crates compile and builds nothing to run. | other_kind |
| localsend-cli | The same cargo check, the archive of the binary, codesign, notarization and the signing actions. | They check, package or release. | other_kind |
|  | support/scripts/release.dart, contributions_digester.dart, verify_exe_signature.ps1, download_windows_msix.ps1 and the d2 command of support/docs/README.md. | They are release and documentation tools; the two Dart scripts were not read beyond their names. | other_kind |
| localsend_app | The words of the signed MSIX build (support/scripts/compile_windows_msix_signed.ps1:13). | The line holds a certificate password parameter and was left masked. | not_established |
| localsend_app | Whether APP_PASSWORD, assigned in support/scripts/compile_mac_dmg.sh:42 and support/scripts/compile_mac_cli.sh:29, holds a real value or a placeholder. | The lines were left masked; the address beside them is an example address. | not_established |
| localsend_app | Two starts of the app have no surface: the one on iOS and the one with fvm. | The list has web, webview, desktop, android and windows only, no word for iOS; the fvm command is one documented line for every target. | not_established |
| localsend_app | Whether the app runs in a browser (app/web). | It is the scaffold of Flutter's web target: no file builds it, and the app loads native libraries; no start is written for it. | not_established |
| localsend_app | The names that a workflow step hands to the next one (pubspec_version, inno_version and the others of .github/workflows/ci.yml) are not in the environment. | The workflow writes and reads them in the same job: nobody sets them. | not_established |
| localsend_app | The Flutter SDK of the submodule support/submodules/flutter is not in the checkout. | The submodule is not initialised; two scripts take their flutter command from it. | outside_repository |
| localsend_app | The signing properties and the keystore of Android, and local.properties with the path of the Flutter SDK. | They are not tracked: CI writes the first two from secrets and Flutter writes the third. | outside_repository |
| localsend_app | The packages of Snap, Flathub, Homebrew, Scoop, Chocolatey, AUR, Nixpkgs and F-Droid. | CONTRIBUTING.md names their repositories. | outside_repository |
| server | The deployment of the public signaling server and its values. | The repository has only the Dockerfile. | outside_repository |
| localsend_app | A purchase in the Donate screen needs an account of the App Store or of Google Play. | The purchases go through the store of the platform. | external_account_required |
