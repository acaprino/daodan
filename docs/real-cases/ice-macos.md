# Ice (`ice-macos`)

Written by `python tests/references/case_pages.py` from the references in `examples/ice-macos/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/jordanbaird/Ice |
| commit | 11edd39115f3f43a83ae114b5348df6a0e1741cf |
| licence | GPL-3.0-or-later |
| why | Native macOS Swift/SwiftUI/AppKit Xcode desktop app (SwiftPM dependencies pinned in Ice.xcodeproj, no Package.swift) with menu bar control items, floating panels, Sparkle auto-updates, UserDefaults/defaults CLI stores, Accessibility and Screen Recording permissions, and no HTTP server. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 42 |
| flows | 15 |
| flow steps | 107 |
| modules | 1 |
| entry points | 71 |
| routes joined to callers | 0 |
| external calls | 8 |
| stores | 11 |
| declared commands | 3 |
| proposed commands | 2 |
| environment variables | 1 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ice | altro |  |  |  | Native macOS menu bar management utility written in Swift, SwiftUI, and AppKit, with Xcode project configuration and SwiftLint CI automation. | . | `[{"at": "README.md:6", "has": "Ice is a powerful menu bar management tool"}, {"at": "Ice.xcodeproj/project.pbxproj:87", "has": "name = Ice;"}]` |  |  |  |  |  |
| Desktop app | applicazione |  | Ice | macOS computer | Unsandboxed macOS 14+ menu bar agent application (com.jordanbaird.Ice) providing section hiding/showing, the floating Ice Bar, item search, drag-and-drop layout, appearance overlays, item spacing, global hotkeys, and Sparkle updates. | Ice, Ice.xcodeproj | `[{"at": "Ice/Main/IceApp.swift:9", "has": "struct IceApp: App"}, {"at": "Ice.xcodeproj/project.pbxproj:328", "has": "PRODUCT_BUNDLE_IDENTIFIER = com.jordanbaird.Ice;"}]` |  |  |  |  |  |
| Repository automation | altro |  | Ice |  | GitHub Actions SwiftLint workflow, SwiftLint ruleset, funding metadata, and issue templates. | .github, .swiftlint.yml | `[{"at": ".github/workflows/lint.yml:1", "has": "name: Lint Swift Files"}, {"at": ".swiftlint.yml:1", "has": "included:"}]` |  |  |  |  |  |
| SwiftLint workflow | altro |  | Repository automation | Github Actions | CI job that runs SwiftLint in strict mode on pushes to main and pull requests modifying Swift files or lint configuration. | .github/workflows/lint.yml, .swiftlint.yml | `[{"at": ".github/workflows/lint.yml:21", "has": "norio-nomura/action-swiftlint@3.2.1"}, {"at": ".github/workflows/lint.yml:23", "has": "args: --strict"}]` |  |  |  |  |  |
| Permissions window | schermata |  | Desktop app | macOS computer | Onboarding window shown on launch when Accessibility permission is missing, allowing the user to grant Accessibility and optional Screen Recording permissions. | Ice/Permissions/PermissionsWindow.swift, Ice/Permissions/PermissionsView.swift | `[{"at": "Ice/Permissions/PermissionsWindow.swift:12", "has": "Window(Constants.permissionsWindowTitle, id: Constants.permissionsWindowID)"}, {"at": "Ice/Permissions/PermissionsView.swift:8", "has": "struct PermissionsView: View"}]` |  |  |  |  |  |
| Settings window | schermata |  | Desktop app | macOS computer | Navigation split-view window hosting the six configuration panes (General, Menu Bar Layout, Menu Bar Appearance, Hotkeys, Advanced, and About). | Ice/Settings/SettingsWindow.swift, Ice/Settings/SettingsView.swift, Ice/Main/Navigation, Ice/Swizzling | `[{"at": "Ice/Settings/SettingsWindow.swift:12", "has": "Window(Constants.settingsWindowTitle, id: Constants.settingsWindowID)"}, {"at": "Ice/Settings/SettingsView.swift:40", "has": "NavigationSplitView"}]` |  |  |  |  |  |
| General | schermata |  | Settings window | macOS computer | Settings pane for Launch at Login, Ice icon selection and custom image import, Ice Bar mode and location, click/hover/scroll triggers, auto-rehide strategy, and menu bar item spacing. | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift, Ice/UI/IceUI, Ice/UI/Views, Ice/UI/ViewModifiers | `[{"at": "Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:9", "has": "struct GeneralSettingsPane: View"}, {"at": "Ice/Main/Navigation/NavigationIdentifiers/SettingsNavigationIdentifier.swift:8", "has": "case general = \"General\""}]` |  |  |  |  |  |
| Menu Bar Layout | schermata |  | Settings window | macOS computer | Settings pane displaying captured menu bar items grouped by section with drag-and-drop bars to rearrange items. | Ice/Settings/SettingsPanes/MenuBarLayoutSettingsPane.swift, Ice/UI/LayoutBar | `[{"at": "Ice/Settings/SettingsPanes/MenuBarLayoutSettingsPane.swift:8", "has": "struct MenuBarLayoutSettingsPane: View"}, {"at": "Ice/UI/LayoutBar/LayoutBar.swift:8", "has": "struct LayoutBar: View"}]` |  |  |  |  |  |
| Menu Bar Appearance | schermata |  | Settings window | macOS computer | Settings pane embedding the menu bar appearance editor for tint, gradient, shadow, border, dynamic light/dark mode, and full/split shapes. | Ice/Settings/SettingsPanes/MenuBarAppearanceSettingsPane.swift, Ice/MenuBar/Appearance/MenuBarAppearanceEditor/MenuBarAppearanceEditor.swift, Ice/MenuBar/Appearance/MenuBarAppearanceEditor/MenuBarShapePicker.swift, Ice/UI/Pickers | `[{"at": "Ice/Settings/SettingsPanes/MenuBarAppearanceSettingsPane.swift:12", "has": "MenuBarAppearanceEditor(location: .settings)"}, {"at": "Ice/MenuBar/Appearance/MenuBarAppearanceEditor/MenuBarAppearanceEditor.swift:8", "has": "struct MenuBarAppearanceEditor: View"}]` |  |  |  |  |  |
| Hotkeys | schermata |  | Settings window | macOS computer | Settings pane with custom hotkey recorders for toggling sections, searching items, toggling the Ice Bar, section dividers, and application menus. | Ice/Settings/SettingsPanes/HotkeysSettingsPane.swift, Ice/UI/HotkeyRecorder | `[{"at": "Ice/Settings/SettingsPanes/HotkeysSettingsPane.swift:8", "has": "struct HotkeysSettingsPane: View"}, {"at": "Ice/UI/HotkeyRecorder/HotkeyRecorder.swift:8", "has": "struct HotkeyRecorder"}]` |  |  |  |  |  |
| Advanced | schermata |  | Settings window | macOS computer | Settings pane for application-menu hiding, section dividers, always-hidden section controls, hover and temporary-show delays, drag reveal, context menu toggle, and permission status. | Ice/Settings/SettingsPanes/AdvancedSettingsPane.swift | `[{"at": "Ice/Settings/SettingsPanes/AdvancedSettingsPane.swift:8", "has": "struct AdvancedSettingsPane: View"}, {"at": "Ice/Main/Navigation/NavigationIdentifiers/SettingsNavigationIdentifier.swift:12", "has": "case advanced = \"Advanced\""}]` |  |  |  |  |  |
| About | schermata |  | Settings window | macOS computer | Settings pane displaying app version, Sparkle update preferences and manual update trigger, Quit Ice button, Acknowledgements PDF button, and external repository/donation links. | Ice/Settings/SettingsPanes/AboutSettingsPane.swift, Ice/Resources/Acknowledgements.pdf | `[{"at": "Ice/Settings/SettingsPanes/AboutSettingsPane.swift:8", "has": "struct AboutSettingsPane: View"}, {"at": "Ice/Settings/SettingsPanes/AboutSettingsPane.swift:128", "has": "Button(\"Check for Updates\")"}]` |  |  |  |  |  |
| Menu bar status items | schermata |  | Desktop app | macOS computer | System NSStatusBar control items (Ice icon SItem, hidden divider HItem, always-hidden divider AHItem) that expand to hide items and expose the Ice context menu. | Ice/MenuBar/ControlItem, Ice/Assets.xcassets | `[{"at": "Ice/MenuBar/ControlItem/ControlItem.swift:101", "has": "NSStatusBar.system.statusItem(withLength: 0)"}, {"at": "Ice/MenuBar/ControlItem/ControlItem.swift:390", "has": "@objc private func performAction()"}]` |  |  |  |  |  |
| Ice Bar | schermata |  | Desktop app | macOS computer | Borderless floating NSPanel below the menu bar displaying cached images of hidden or always-hidden menu bar items for left- or right-click activation. | Ice/UI/IceBar, Ice/UI/Shapes | `[{"at": "Ice/UI/IceBar/IceBar.swift:11", "has": "final class IceBarPanel: NSPanel"}, {"at": "Ice/UI/IceBar/IceBar.swift:28", "has": "self.title = \"Ice Bar\""}]` |  |  |  |  |  |
| Menu Bar Search | schermata |  | Desktop app | macOS computer | Floating HUD panel that fuzzy-searches managed menu bar items via Ifrit and temporarily shows and clicks the chosen item. | Ice/MenuBar/Search | `[{"at": "Ice/MenuBar/Search/MenuBarSearchPanel.swift:11", "has": "final class MenuBarSearchPanel: NSPanel"}, {"at": "Ice/MenuBar/Search/MenuBarSearchPanel.swift:194", "has": "Search menu bar items"}]` |  |  |  |  |  |
| Menu Bar Overlay | schermata |  | Desktop app | macOS computer | Click-through per-display NSPanel positioned over the menu bar to draw custom tint, shadow, border, and full or split shapes. | Ice/MenuBar/Appearance/MenuBarOverlayPanel.swift | `[{"at": "Ice/MenuBar/Appearance/MenuBarOverlayPanel.swift:12", "has": "final class MenuBarOverlayPanel: NSPanel"}, {"at": "Ice/MenuBar/Appearance/MenuBarOverlayPanel.swift:92", "has": "self.title = \"Menu Bar Overlay\""}]` |  |  |  |  |  |
| Appearance Editor Popover | schermata |  | Desktop app | macOS computer | Floating popover anchored under the menu bar when the user chooses Edit Menu Bar Appearance from an empty menu bar right-click menu. | Ice/MenuBar/Appearance/MenuBarAppearanceEditor/MenuBarAppearanceEditorPanel.swift | `[{"at": "Ice/MenuBar/Appearance/MenuBarAppearanceEditor/MenuBarAppearanceEditorPanel.swift:12", "has": "final class MenuBarAppearanceEditorPanel: NSPanel"}, {"at": "Ice/MenuBar/Appearance/MenuBarAppearanceEditor/MenuBarAppearanceEditorPanel.swift:48", "has": "func showAppearanceEditorPopover()"}]` |  |  |  |  |  |
| App lifecycle and state | funzionalità |  | Desktop app |  | Application entry point, AppDelegate launch and activation policy handling, shared AppState coordinator, and UserDefaults schema migrations. | Ice/Main/IceApp.swift, Ice/Main/AppDelegate.swift, Ice/Main/AppState.swift, Ice/Info.plist, Ice/Ice.entitlements, Ice/Utilities/Constants.swift, Ice/Utilities/MigrationManager.swift, Ice/Utilities/Logging.swift, Ice/Utilities/BindingExposable.swift, Ice/Utilities/Extensions.swift, Ice/Utilities/IconResource.swift, Ice/Utilities/Injection.swift, Ice/Utilities/LocalizedErrorWrapper.swift, Ice/Utilities/Notifications.swift, Ice/Utilities/ObjectStorage.swift, Ice/Utilities/Predicates.swift, Ice/Utilities/RehideStrategy.swift, Ice/Utilities/SystemAppearance.swift, Ice/Utilities/TaskTimeout.swift | `[{"at": "Ice/Main/AppDelegate.swift:27", "has": "func applicationDidFinishLaunching"}, {"at": "Ice/Main/AppState.swift:181", "has": "func performSetup()"}, {"at": "Ice/Utilities/MigrationManager.swift:19", "has": "static func migrateAll(appState: AppState)"}]` |  |  |  |  |  |
| Permissions checker | funzionalità |  | Desktop app |  | Polls macOS Accessibility (AXSwift) and Screen Recording (CoreGraphics/ScreenCaptureKit) permissions every second and triggers OS permission prompts. | Ice/Permissions/Permission.swift, Ice/Permissions/PermissionsManager.swift | `[{"at": "Ice/Permissions/PermissionsManager.swift:11", "has": "final class PermissionsManager: ObservableObject"}, {"at": "Ice/Permissions/Permission.swift:68", "has": "Timer.publish(every: 1"}]` |  |  |  |  |  |
| Menu bar section controller | funzionalità |  | Desktop app |  | Coordinates Visible, Hidden, and Always-Hidden sections, auto-rehide strategies, application-menu hiding, empty-area right-click menu, and menu bar color sampling. | Ice/MenuBar/MenuBarManager.swift, Ice/MenuBar/MenuBarSection.swift | `[{"at": "Ice/MenuBar/MenuBarManager.swift:12", "has": "final class MenuBarManager: ObservableObject"}, {"at": "Ice/MenuBar/MenuBarSection.swift:10", "has": "final class MenuBarSection"}]` |  |  |  |  |  |
| Menu bar item engine | funzionalità |  | Desktop app |  | Queries menu bar item windows via private CGS and CGWindowList shims, caches section membership, enforces divider order, synthesizes CGEvent moves/clicks, and rehides temporarily shown items. | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift, Ice/MenuBar/MenuBarItems/MenuBarItem.swift, Ice/MenuBar/MenuBarItems/MenuBarItemInfo.swift, Ice/Bridging, Ice/Utilities/WindowInfo.swift, Ice/Utilities/MouseCursor.swift | `[{"at": "Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift:11", "has": "final class MenuBarItemManager: ObservableObject"}, {"at": "Ice/Bridging/Bridging.swift:129", "has": "CGSGetProcessMenuBarWindowList"}]` |  |  |  |  |  |
| Item image capture and cache | funzionalità |  | Desktop app |  | Captures composite and individual menu bar item window bitmaps via CoreGraphics screen capture and maintains the in-memory image cache. | Ice/MenuBar/MenuBarItems/MenuBarItemImageCache.swift, Ice/Utilities/ScreenCapture.swift | `[{"at": "Ice/MenuBar/MenuBarItems/MenuBarItemImageCache.swift:10", "has": "final class MenuBarItemImageCache: ObservableObject"}, {"at": "Ice/Utilities/ScreenCapture.swift:63", "has": "static func captureWindows("}]` |  |  |  |  |  |
| Menu bar appearance controller | funzionalità |  | Desktop app |  | Persists MenuBarAppearanceConfigurationV2 to UserDefaults and manages per-screen MenuBarOverlayPanel lifecycles across display changes. | Ice/MenuBar/Appearance/MenuBarAppearanceManager.swift, Ice/MenuBar/Appearance/Configurations, Ice/MenuBar/Appearance/MenuBarShape.swift, Ice/MenuBar/Appearance/MenuBarTintKind.swift, Ice/Utilities/CodableColor.swift | `[{"at": "Ice/MenuBar/Appearance/MenuBarAppearanceManager.swift:11", "has": "final class MenuBarAppearanceManager: ObservableObject"}, {"at": "Ice/MenuBar/Appearance/MenuBarAppearanceManager.swift:140", "has": "MenuBarOverlayPanel(appState: appState, owningScreen: screen)"}]` |  |  |  |  |  |
| Menu bar spacing controller | funzionalità |  | Desktop app |  | Updates host-global NSStatusItemSpacing and NSStatusItemSelectionPadding via /usr/bin/env defaults and relaunches running menu bar applications. | Ice/MenuBar/Spacing | `[{"at": "Ice/MenuBar/Spacing/MenuBarItemSpacingManager.swift:11", "has": "final class MenuBarItemSpacingManager"}, {"at": "Ice/MenuBar/Spacing/MenuBarItemSpacingManager.swift:68", "has": "runCommand(\"defaults\""}]` |  |  |  |  |  |
| Input event monitor | funzionalità |  | Desktop app |  | Global and local NSEvent monitors and CoreGraphics EventTap wrapper handling menu bar clicks, hover, scroll, Command-drag reveal, right-click menu, and smart auto-rehide. | Ice/Events | `[{"at": "Ice/Events/EventManager.swift:11", "has": "final class EventManager"}, {"at": "Ice/Events/EventTap.swift:11", "has": "final class EventTap"}]` |  |  |  |  |  |
| Global hotkey registry | funzionalità |  | Desktop app |  | Registers system-wide keyboard shortcuts with Carbon HIToolbox and dispatches the six HotkeyAction commands. | Ice/Hotkeys | `[{"at": "Ice/Hotkeys/HotkeyRegistry.swift:11", "has": "final class HotkeyRegistry"}, {"at": "Ice/Hotkeys/HotkeyRegistry.swift:152", "has": "RegisterEventHotKey("}]` |  |  |  |  |  |
| Settings store manager | funzionalità |  | Desktop app |  | Loads initial General, Advanced, and Hotkey preferences from UserDefaults and reactively writes updates through Combine publishers. | Ice/Settings/SettingsManagers | `[{"at": "Ice/Settings/SettingsManagers/SettingsManager.swift:9", "has": "final class SettingsManager: ObservableObject"}, {"at": "Ice/Settings/SettingsManagers/GeneralSettingsManager.swift:10", "has": "final class GeneralSettingsManager: ObservableObject"}]` |  |  |  |  |  |
| Updater and notifications | funzionalità |  | Desktop app |  | Wraps Sparkle SPUStandardUpdaterController for appcast update checks and delivers local macOS Notification Center reminders for scheduled updates. | Ice/Updates, Ice/UserNotifications | `[{"at": "Ice/Updates/UpdatesManager.swift:22", "has": "SPUStandardUpdaterController("}, {"at": "Ice/UserNotifications/UserNotificationManager.swift:10", "has": "final class UserNotificationManager: NSObject"}]` |  |  |  |  |  |
| App preferences | filesystem |  | Desktop app | macOS computer | Per-application macOS UserDefaults preference store (com.jordanbaird.Ice) holding general, advanced, hotkey, appearance, migration, and status-item position keys. | Ice/Utilities/Defaults.swift, Ice/Utilities/StatusItemDefaults.swift | `[{"at": "Ice/Utilities/Defaults.swift:110", "has": "UserDefaults.standard.set(value, forKey: key.rawValue)"}, {"at": "Ice/Utilities/StatusItemDefaults.swift:16", "has": "UserDefaults.standard.object(forKey: stringKey)"}]` |  |  |  |  |  |
| General and advanced settings | entità |  | App preferences | App preferences | User-configurable general and advanced behavior keys stored in UserDefaults.standard. | Ice/Utilities/Defaults.swift::Defaults.Key, store:UserDefaults/ShowIceIcon, store:UserDefaults/IceIcon, store:UserDefaults/UseIceBar, store:UserDefaults/AutoRehide, store:UserDefaults/ItemSpacingOffset, store:UserDefaults/HideApplicationMenus, store:UserDefaults/EnableAlwaysHiddenSection | `[{"at": "Ice/Utilities/Defaults.swift:143", "has": "case showIceIcon = \"ShowIceIcon\""}, {"at": "Ice/Utilities/Defaults.swift:161", "has": "case hideApplicationMenus = \"HideApplicationMenus\""}]` |  |  |  |  |  |
| Appearance configuration | entità |  | App preferences | App preferences | JSON-encoded MenuBarAppearanceConfigurationV2 storing light, dark, and static tint, shadow, border, and shape settings. | Ice/MenuBar/Appearance/Configurations/MenuBarAppearanceConfigurationV2.swift, store:UserDefaults/MenuBarAppearanceConfigurationV2 | `[{"at": "Ice/MenuBar/Appearance/Configurations/MenuBarAppearanceConfigurationV2.swift:9", "has": "struct MenuBarAppearanceConfigurationV2"}, {"at": "Ice/Utilities/Defaults.swift:172", "has": "case menuBarAppearanceConfigurationV2 = \"MenuBarAppearanceConfigurationV2\""}]` |  |  |  |  |  |
| Hotkey bindings | entità |  | App preferences | App preferences | Dictionary mapping HotkeyAction raw values to JSON-encoded KeyCombination data stored under the Hotkeys key. | Ice/Hotkeys/Hotkey.swift, store:UserDefaults/Hotkeys | `[{"at": "Ice/Utilities/Defaults.swift:157", "has": "case hotkeys = \"Hotkeys\""}, {"at": "Ice/Settings/SettingsManagers/HotkeySettingsManager.swift:72", "has": "Defaults.set(dict, forKey: .hotkeys)"}]` |  |  |  |  |  |
| Control item positions | entità |  | App preferences | App preferences | AppKit NSStatusItem preferred position keys cached and restored for the SItem, HItem, and AHItem control items. | Ice/Utilities/StatusItemDefaults.swift, store:UserDefaults/NSStatusItem Preferred Position SItem, store:UserDefaults/NSStatusItem Preferred Position HItem, store:UserDefaults/NSStatusItem Preferred Position AHItem | `[{"at": "Ice/Utilities/StatusItemDefaults.swift:52", "has": "static let preferredPosition = Self(rawValue: \"Preferred Position\")"}, {"at": "Ice/MenuBar/ControlItem/ControlItem.swift:90", "has": "StatusItemDefaults[.preferredPosition, autosaveName]"}]` |  |  |  |  |  |
| Global macOS defaults | filesystem | external |  |  | macOS global and per-host preferences domain (NSGlobalDomain) read for _HIHideMenuBar and modified via defaults -currentHost for NSStatusItemSpacing and NSStatusItemSelectionPadding. |  | `[{"at": "Ice/Utilities/Defaults.swift:12", "has": "persistentDomain(forName: UserDefaults.globalDomain)"}, {"at": "Ice/MenuBar/Spacing/MenuBarItemSpacingManager.swift:68", "has": "\"-currentHost\", \"write\", \"-globalDomain\""}]` | Ice/Utilities/Defaults.swift:12, Ice/MenuBar/Spacing/MenuBarItemSpacingManager.swift:63, Ice/MenuBar/Spacing/MenuBarItemSpacingManager.swift:68 |  |  |  |  |
| Custom icon image file | filesystem | external |  |  | User-selected image file on local disk imported read-only via SwiftUI fileImporter to replace the Ice menu bar icon. |  | `[{"at": "Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:152", "has": ".fileImporter("}, {"at": "Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:160", "has": "let data = try Data(contentsOf: url)"}]` | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:152, Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:160, Ice/Ice.entitlements:7 |  |  |  |  |
| User | attore | external |  |  | The macOS desktop user managing menu bar sections, items, appearance, spacing, hotkeys, and updates. |  | `[{"at": "Ice/MenuBar/ControlItem/ControlItem.swift:390", "has": "@objc private func performAction()"}, {"at": "Ice/Permissions/PermissionsView.swift:171", "has": "Text(\"Grant Permission\")"}]` | Ice/MenuBar/ControlItem/ControlItem.swift:390, Ice/Settings/SettingsView.swift:40, Ice/Permissions/PermissionsView.swift:156 |  |  |  |  |
| Developer | attore | external |  |  | The developer building Ice locally in Xcode or pushing commits and pull requests to GitHub. |  | `[{"at": ".github/workflows/lint.yml:3", "has": "push:"}, {"at": "Ice.xcodeproj/project.pbxproj:167", "has": "if which swiftlint > /dev/null"}]` | .github/workflows/lint.yml:3, Ice.xcodeproj/project.pbxproj:167 |  |  |  |  |
| macOS computer | dispositivo | external |  |  | Apple Mac running macOS 14.0+ hosting the desktop app, WindowServer/CGS APIs, TCC Accessibility and Screen Recording services, Carbon hotkey dispatcher, Notification Center, Launch at Login service, and running menu bar apps. |  | `[{"at": "Ice.xcodeproj/project.pbxproj:236", "has": "MACOSX_DEPLOYMENT_TARGET = 14.0;"}, {"at": "Ice.xcodeproj/project.pbxproj:240", "has": "SDKROOT = macosx;"}]` | Ice.xcodeproj/project.pbxproj:236, Ice.xcodeproj/project.pbxproj:240 |  |  |  |  |
| Github Pages | servizio o API | external |  |  | jordanbaird.github.io/ice-releases/appcast.xml, polled by Sparkle to check for and download signed Ice updates. |  | `[{"at": "Ice/Info.plist:6", "has": "https://jordanbaird.github.io/ice-releases/appcast.xml"}, {"at": "Ice/Updates/UpdatesManager.swift:22", "has": "SPUStandardUpdaterController("}]` | Ice/Info.plist:6, Ice/Updates/UpdatesManager.swift:22 | github.pages | provider | host of the Sparkle appcast update feed | HTTPS polling by Sparkle updater |
| GitHub | servizio o API | external |  |  | Hosts jordanbaird/Ice source and issue tracker opened from the About pane as well as the five SwiftPM dependency repositories. |  | `[{"at": "Ice/Settings/SettingsPanes/AboutSettingsPane.swift:23", "has": "https://github.com/jordanbaird/Ice"}, {"at": "Ice.xcodeproj/project.pbxproj:393", "has": "https://github.com/sparkle-project/Sparkle"}]` | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:23, Ice.xcodeproj/project.pbxproj:393, Ice.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:7 | github | provider | source repository, issue tracker, and SwiftPM package host | external browser links from About pane and SwiftPM package resolution |
| Ice website | servizio o API | external |  |  | icemenubar.app/Donate, opened in the user's browser when clicking Support Ice in About settings. |  | `[{"at": "Ice/Settings/SettingsPanes/AboutSettingsPane.swift:32", "has": "https://icemenubar.app/Donate"}, {"at": "Ice/Settings/SettingsPanes/AboutSettingsPane.swift:154", "has": "openURL(donateURL)"}]` | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:32, Ice/Settings/SettingsPanes/AboutSettingsPane.swift:154 |  | provider | donation page | URL opened in the default browser from the About pane |
| Github Actions | servizio o API | external |  |  | Runs the Lint Swift Files workflow on ubuntu-latest runners. |  | `[{"at": ".github/workflows/lint.yml:17", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/lint.yml:17 | github.actions | provider | runner of the SwiftLint CI workflow | workflow file executed on push and pull request events |

## 4. Flows

### Startup, migration, and permission gate

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | macOS computer, App lifecycle and state, App preferences, Permissions checker, Permissions window, Menu bar section controller, Menu bar appearance controller, Input event monitor, Settings store manager, Menu bar item engine, Item image capture and cache, Updater and notifications |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App lifecycle and state | IceApp launch and applicationDidFinishLaunching |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App preferences | legacy 0.8.0 to 0.11.10 preferences migrated |
| shown value | Permissions window | Permissions window opened if Accessibility is not granted |
| state change | Menu bar section controller | all managers initialized when required permissions are present |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | macOS computer | App lifecycle and state | application launch lifecycle event | attiva | Ice/Main/IceApp.swift:9 | struct IceApp: App |
| 2 | App preferences | App lifecycle and state | migration flags and legacy preference values | legge | Ice/Utilities/MigrationManager.swift:59 | Defaults.bool(forKey: .hasMigrated0_8_0) |
| 3 | App lifecycle and state | App preferences | migrated keys and completed migration flags | scrive | Ice/Utilities/MigrationManager.swift:298 | Defaults.set(newData, forKey: .menuBarAppearanceConfigurationV2) |
| 4 | macOS computer | Permissions checker | Accessibility and Screen Recording grant status | legge | Ice/Permissions/Permission.swift:129 | checkIsProcessTrusted() |
| 5 | App lifecycle and state | Permissions checker | permissionsState check on launch | chiama | Ice/Main/AppDelegate.swift:52 | appState.permissionsManager.permissionsState |
| 6 | App lifecycle and state | Permissions window | open onboarding window when Accessibility is missing | attiva | Ice/Main/AppDelegate.swift:57 | appState.openPermissionsWindow() |
| 7 | App lifecycle and state | Menu bar section controller | section and Ice Bar initialization | attiva | Ice/Main/AppState.swift:184 | menuBarManager.performSetup() |
| 8 | App lifecycle and state | Menu bar appearance controller | load appearance configuration and overlays | attiva | Ice/Main/AppState.swift:185 | appearanceManager.performSetup() |
| 9 | App lifecycle and state | Input event monitor | start mouse and scroll monitors | attiva | Ice/Main/AppState.swift:186 | eventManager.performSetup() |
| 10 | App lifecycle and state | Settings store manager | load General, Advanced, and Hotkey settings | attiva | Ice/Main/AppState.swift:187 | settingsManager.performSetup() |
| 11 | App lifecycle and state | Menu bar item engine | start item caching observers | attiva | Ice/Main/AppState.swift:188 | itemManager.performSetup() |
| 12 | App lifecycle and state | Item image capture and cache | start item image capture observers | attiva | Ice/Main/AppState.swift:189 | imageCache.performSetup() |
| 13 | App lifecycle and state | Updater and notifications | start Sparkle updater and notification delegate | attiva | Ice/Main/AppState.swift:190 | updatesManager.performSetup() |

### Permission grant onboarding

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Permissions window, Permissions checker, macOS computer, App lifecycle and state, Settings window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Permissions window | Grant Permission and Continue buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Settings window | Settings window opens after permissions are granted and setup completes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Permissions window | click on Grant Permission or Continue | attiva | Ice/Permissions/PermissionsView.swift:160 | permission.performRequest() |
| 2 | Permissions window | Permissions checker | permission request and async wait | chiama | Ice/Permissions/PermissionsView.swift:162 | await permission.waitForPermission() |
| 3 | Permissions checker | macOS computer | Accessibility trust prompt or Screen Recording System Settings URL | chiama | Ice/Permissions/Permission.swift:83 | NSWorkspace.shared.open(settingsURL) |
| 4 | macOS computer | Permissions checker | polled Accessibility and Screen Recording permission state | legge | Ice/Permissions/Permission.swift:75 | hasPermission = check() |
| 5 | Permissions window | App lifecycle and state | Continue triggers app setup and settings open | chiama | Ice/Permissions/PermissionsView.swift:122 | appState.performSetup() |
| 6 | App lifecycle and state | Settings window | open main settings window | attiva | Ice/Main/AppDelegate.swift:92 | appState.openSettingsWindow() |

### Menu bar section reveal and hide

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Menu bar status items, Input event monitor, Menu bar section controller, Ice Bar, macOS computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Menu bar status items | click on Ice status bar icon or context menu toggle |
| evento hardware | Input event monitor | mouse click, hover, scroll, or Command-drag in menu bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Menu bar status items | hidden or always-hidden menu bar items revealed or collapsed |
| shown value | Ice Bar | Ice Bar panel displayed below menu bar when enabled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Menu bar status items | left-click or Option-click on Ice control item | attiva | Ice/MenuBar/ControlItem/ControlItem.swift:390 | @objc private func performAction() |
| 2 | User | Input event monitor | click, hover, scroll, or Command-drag in menu bar | attiva | Ice/Events/EventManager.swift:21 | mouseDownMonitor = UniversalEventMonitor |
| 3 | Menu bar status items | Menu bar section controller | toggle hidden or always-hidden section | chiama | Ice/MenuBar/ControlItem/ControlItem.swift:409 | section?.toggle() |
| 4 | Input event monitor | Menu bar section controller | show, hide, or toggle section on click, hover, scroll, or smart rehide | chiama | Ice/Events/EventManager.swift:172 | hiddenSection.toggle() |
| 5 | Menu bar section controller | Menu bar status items | switch control item state between hideItems (10000 pt) and showItems | scrive | Ice/MenuBar/MenuBarSection.swift:167 | controlItem.state = .showItems |
| 6 | Menu bar section controller | Ice Bar | show or close floating Ice Bar when Use Ice Bar is enabled | attiva | Ice/MenuBar/MenuBarSection.swift:147 | await iceBarPanel?.show(section: .hidden |
| 7 | Menu bar section controller | macOS computer | activate or yield app to hide overlapping application menus | chiama | Ice/MenuBar/MenuBarManager.swift:359 | appState.activate(withPolicy: .regular) |

### Ice Bar item activation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Ice Bar, Menu bar item engine, Item image capture and cache, macOS computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Ice Bar | left-click or right-click on an item in the Ice Bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | macOS computer | hidden menu bar item temporarily moved on-screen, clicked, and later returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Menu bar item engine | Ice Bar | cached menu bar items for the shown section | legge | Ice/UI/IceBar/IceBar.swift:248 | itemManager.itemCache.managedItems(for: section) |
| 2 | Item image capture and cache | Ice Bar | cached item bitmap images | legge | Ice/UI/IceBar/IceBar.swift:387 | let image = imageCache.images[item.info] |
| 3 | User | Ice Bar | left-click or right-click on a hidden item thumbnail | attiva | Ice/UI/IceBar/IceBar.swift:465 | leftClickAction() |
| 4 | Ice Bar | Menu bar item engine | temporarily show item on-screen and click it | chiama | Ice/UI/IceBar/IceBar.swift:367 | itemManager.tempShowItem(item, clickWhenFinished: true, mouseButton: .left) |
| 5 | Menu bar item engine | macOS computer | synthetic Command-drag move and mouse click CGEvents | chiama | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift:685 | event.post(tap: .cgSessionEventTap) |

### Menu bar item search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Menu bar status items, Menu Bar Search, Menu bar item engine, Item image capture and cache, macOS computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Menu bar status items | Search Menu Bar Items menu action |
| controllo dell'interfaccia | Menu Bar Search | search query input and item selection |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | macOS computer | matching menu bar item temporarily shown and clicked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Menu bar status items | select Search Menu Bar Items from context menu | attiva | Ice/MenuBar/ControlItem/ControlItem.swift:438 | title: "Search Menu Bar Items" |
| 2 | Menu bar status items | Menu Bar Search | open floating search panel | attiva | Ice/MenuBar/ControlItem/ControlItem.swift:531 | searchPanel.show(on: screen) |
| 3 | Menu bar item engine | Menu Bar Search | managed items across enabled sections | legge | Ice/MenuBar/Search/MenuBarSearchPanel.swift:271 | itemManager.itemCache.managedItems(for: section) |
| 4 | Item image capture and cache | Menu Bar Search | captured item thumbnails | legge | Ice/MenuBar/Search/MenuBarSearchPanel.swift:412 | imageCache.images[item.info] |
| 5 | User | Menu Bar Search | fuzzy search query and item selection | attiva | Ice/MenuBar/Search/MenuBarSearchPanel.swift:194 | Search menu bar items |
| 6 | Menu Bar Search | Menu bar item engine | temporarily show and left-click selected item | chiama | Ice/MenuBar/Search/MenuBarSearchPanel.swift:308 | itemManager.tempShowItem(item, clickWhenFinished: true, mouseButton: .left) |
| 7 | Menu bar item engine | macOS computer | synthetic move and click CGEvents to activate target item | chiama | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift:1364 | try await click(item: item, with: mouseButton) |

### Drag-and-drop menu bar layout

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Menu Bar Layout, Menu bar item engine, Item image capture and cache, macOS computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Menu Bar Layout | drag-and-drop gesture on a LayoutBarItemView |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | macOS computer | system menu bar item repositioned to the dropped section and order |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Menu bar item engine | Menu Bar Layout | cached menu bar items per section | legge | Ice/UI/LayoutBar/LayoutBarContainer.swift:97 | cache.managedItems(for: section.name) |
| 2 | Item image capture and cache | Menu Bar Layout | cached item images | legge | Ice/UI/LayoutBar/LayoutBarItemView.swift:97 | let cgImage = images[item.info] |
| 3 | User | Menu Bar Layout | drag and drop menu bar item inside or across sections | attiva | Ice/UI/LayoutBar/LayoutBarItemView.swift:152 | override func mouseDragged(with event: NSEvent) |
| 4 | Menu Bar Layout | Menu bar item engine | move item to left or right of target item | chiama | Ice/UI/LayoutBar/LayoutBarPaddingView.swift:134 | appState.itemManager.slowMove(item: item, to: destination) |
| 5 | Menu bar item engine | macOS computer | synthetic Command-drag CGEvents to reorder status item | chiama | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift:1042 | try await scrombleEvent( |

### Menu bar appearance customization

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Menu Bar Appearance, Input event monitor, Menu bar section controller, Appearance Editor Popover, Menu bar appearance controller, Appearance configuration, Menu Bar Overlay, macOS computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Menu Bar Appearance | appearance controls in Settings |
| evento hardware | Input event monitor | right-click in empty menu bar space |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Appearance configuration | MenuBarAppearanceConfigurationV2 saved in UserDefaults |
| shown value | Menu Bar Overlay | styled overlay panel rendered across displays |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Menu Bar Appearance | changes to tint, shadow, border, dynamic mode, or shape | attiva | Ice/MenuBar/Appearance/MenuBarAppearanceEditor/MenuBarAppearanceEditor.swift:104 | Toggle("Use dynamic appearance" |
| 2 | User | Input event monitor | right-click in empty menu bar area | attiva | Ice/Events/EventManager.swift:32 | handleShowRightClickMenu() |
| 3 | Input event monitor | Menu bar section controller | display empty-area context menu | chiama | Ice/Events/EventManager.swift:265 | showRightClickMenu(at: mouseLocation) |
| 4 | Menu bar section controller | Appearance Editor Popover | open floating appearance editor popover | attiva | Ice/MenuBar/MenuBarManager.swift:391 | panel.showAppearanceEditorPopover() |
| 5 | Menu Bar Appearance | Menu bar appearance controller | updated or previewed appearance configuration | chiama | Ice/MenuBar/Appearance/MenuBarAppearanceEditor/MenuBarAppearanceEditor.swift:94 | appearanceManager.configuration = .defaultConfiguration |
| 6 | Appearance Editor Popover | Menu bar appearance controller | edited appearance settings from popover | chiama | Ice/MenuBar/Appearance/MenuBarAppearanceEditor/MenuBarAppearanceEditorPanel.swift:98 | .environmentObject(appState.appearanceManager) |
| 7 | Menu bar appearance controller | Appearance configuration | JSON-encoded MenuBarAppearanceConfigurationV2 | scrive | Ice/MenuBar/Appearance/MenuBarAppearanceManager.swift:86 | Defaults.set(data, forKey: .menuBarAppearanceConfigurationV2) |
| 8 | Menu bar appearance controller | Menu Bar Overlay | create and update overlay panels per screen | attiva | Ice/MenuBar/Appearance/MenuBarAppearanceManager.swift:140 | MenuBarOverlayPanel(appState: appState, owningScreen: screen) |
| 9 | macOS computer | Menu Bar Overlay | captured wallpaper slice and application menu frame | legge | Ice/MenuBar/Appearance/MenuBarOverlayPanel.swift:301 | ScreenCapture.captureWindow(wallpaperWindow.windowID |
| 10 | Menu Bar Overlay | User | rendered tint, shadow, border, and menu bar shape overlay | trasferisce | Ice/MenuBar/Appearance/MenuBarOverlayPanel.swift:646 | override func draw(_ dirtyRect: NSRect) |

### Menu bar item spacing adjustment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | User, General, Settings store manager, General and advanced settings, Menu bar spacing controller, Global macOS defaults, macOS computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | General | Apply or Reset menu bar item spacing button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Global macOS defaults | host-global status item spacing and padding updated or deleted |
| state change | macOS computer | apps owning menu bar items restarted to pick up new spacing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | General | spacing slider offset and click on Apply or Reset | attiva | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:239 | Button("Apply") |
| 2 | General | Settings store manager | updated itemSpacingOffset value | chiama | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:328 | manager.itemSpacingOffset = tempItemSpacingOffset |
| 3 | Settings store manager | General and advanced settings | ItemSpacingOffset preference | scrive | Ice/Settings/SettingsManagers/GeneralSettingsManager.swift:190 | Defaults.set(offset, forKey: .itemSpacingOffset) |
| 4 | General | Menu bar spacing controller | apply spacing offset to macOS | chiama | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:331 | appState.spacingManager.applyOffset() |
| 5 | Menu bar spacing controller | Global macOS defaults | NSStatusItemSpacing and NSStatusItemSelectionPadding via defaults -currentHost | scrive | Ice/MenuBar/Spacing/MenuBarItemSpacingManager.swift:68 | runCommand("defaults" |
| 6 | Menu bar spacing controller | macOS computer | terminate and relaunch running menu bar apps and ControlCenter | chiama | Ice/MenuBar/Spacing/MenuBarItemSpacingManager.swift:123 | NSWorkspace.shared.openApplication |

### Global hotkey configuration and execution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Hotkeys, Settings store manager, Hotkey bindings, Global hotkey registry, macOS computer, Menu bar section controller, Menu Bar Search |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Hotkeys | HotkeyRecorder control in Hotkeys pane |
| evento hardware | Global hotkey registry | global keyboard shortcut pressed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Hotkey bindings | shortcut bindings persisted in UserDefaults |
| state change | Menu bar section controller | configured hotkey action executed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Hotkeys | record or clear a keyboard shortcut | attiva | Ice/UI/HotkeyRecorder/HotkeyRecorder.swift:47 | model.startRecording() |
| 2 | macOS computer | Hotkeys | system-reserved symbolic hotkeys check | legge | Ice/UI/HotkeyRecorder/HotkeyRecorderModel.swift:78 | guard !keyCombination.isReservedBySystem else |
| 3 | Hotkeys | Settings store manager | updated hotkey keyCombination | chiama | Ice/UI/HotkeyRecorder/HotkeyRecorderModel.swift:82 | hotkey.keyCombination = keyCombination |
| 4 | Settings store manager | Hotkey bindings | JSON-encoded hotkey dictionary | scrive | Ice/Settings/SettingsManagers/HotkeySettingsManager.swift:72 | Defaults.set(dict, forKey: .hotkeys) |
| 5 | Hotkeys | Global hotkey registry | register shortcut listener | chiama | Ice/Hotkeys/Hotkey.swift:66 | appState.hotkeyRegistry.register( |
| 6 | Global hotkey registry | macOS computer | Carbon RegisterEventHotKey registration | chiama | Ice/Hotkeys/HotkeyRegistry.swift:152 | RegisterEventHotKey( |
| 7 | macOS computer | Global hotkey registry | system-wide kEventHotKeyPressed event | attiva | Ice/Hotkeys/HotkeyRegistry.swift:282 | registration.handler() |
| 8 | Global hotkey registry | Menu bar section controller | toggle section or application menus | chiama | Ice/Hotkeys/HotkeyAction.swift:26 | section.toggle() |
| 9 | Global hotkey registry | Menu Bar Search | toggle menu bar search panel | attiva | Ice/Hotkeys/HotkeyAction.swift:41 | searchPanel.toggle() |
| 10 | Global hotkey registry | Settings store manager | toggle useIceBar or showSectionDividers | chiama | Ice/Hotkeys/HotkeyAction.swift:43 | useIceBar.toggle() |

### Preference persistence and custom icon import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, General, Advanced, Custom icon image file, Settings store manager, General and advanced settings, Menu bar status items, Control item positions, macOS computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | General | General settings controls and fileImporter |
| controllo dell'interfaccia | Advanced | Advanced settings controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | General and advanced settings | user settings and custom icon data persisted to UserDefaults |
| state change | Control item positions | status item positions preserved across show/hide |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | General | general preference edits, Launch at Login, or Choose image | attiva | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:145 | Button("Choose image |
| 2 | User | Advanced | advanced setting toggles and delay sliders | attiva | Ice/Settings/SettingsPanes/AdvancedSettingsPane.swift:53 | Toggle("Hide application menus |
| 3 | Custom icon image file | General | custom icon image bytes via security-scoped fileImporter | legge | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:160 | let data = try Data(contentsOf: url) |
| 4 | General | macOS computer | register or unregister Launch at Login service | chiama | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:88 | LaunchAtLogin.Toggle() |
| 5 | General | Settings store manager | updated general settings and custom ControlItemImageSet | chiama | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:161 | manager.iceIcon = ControlItemImageSet( |
| 6 | Advanced | Settings store manager | updated advanced settings | chiama | Ice/Settings/SettingsPanes/AdvancedSettingsPane.swift:80 | manager.bindings.enableAlwaysHiddenSection |
| 7 | Settings store manager | General and advanced settings | persisted UserDefaults keys | scrive | Ice/Settings/SettingsManagers/GeneralSettingsManager.swift:138 | Defaults.set(data, forKey: .iceIcon) |
| 8 | General and advanced settings | Settings store manager | saved settings loaded on startup | legge | Ice/Settings/SettingsManagers/GeneralSettingsManager.swift:84 | Defaults.ifPresent(key: .showIceIcon |
| 9 | Settings store manager | Menu bar status items | icon visibility, custom image, and divider updates | chiama | Ice/MenuBar/ControlItem/ControlItem.swift:230 | generalSettingsManager.$showIceIcon |
| 10 | Control item positions | Menu bar status items | preferred menu bar position on init and hide | legge | Ice/MenuBar/ControlItem/ControlItem.swift:90 | StatusItemDefaults[.preferredPosition, autosaveName] |
| 11 | Menu bar status items | Control item positions | preserved preferred position when removing status item | scrive | Ice/MenuBar/ControlItem/ControlItem.swift:561 | StatusItemDefaults[.preferredPosition, autosaveName] = cached |

### App update check

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | User, About, Menu bar status items, Updater and notifications, Github Pages, Settings window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | About | Check for Updates button and automatic update toggles |
| controllo dell'interfaccia | Menu bar status items | Check for Updates menu item |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Updater and notifications | Sparkle update dialog or Debug-mode unsupported alert |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | About | click Check for Updates or toggle automatic update flags | attiva | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:128 | Button("Check for Updates") |
| 2 | User | Menu bar status items | choose Check for Updates from Ice menu | attiva | Ice/MenuBar/ControlItem/ControlItem.swift:497 | title: "Check for Updates |
| 3 | About | Updater and notifications | manual check or automatic update preference change | chiama | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:129 | updatesManager.checkForUpdates() |
| 4 | Menu bar status items | Updater and notifications | manual update check trigger | chiama | Ice/MenuBar/ControlItem/ControlItem.swift:540 | appState.updatesManager.checkForUpdates() |
| 5 | Updater and notifications | Settings window | activate app and open Settings window for Sparkle dialog | attiva | Ice/Updates/UpdatesManager.swift:88 | appState.openSettingsWindow() |
| 6 | Updater and notifications | Github Pages | HTTPS appcast feed check against SUFeedURL | chiama | Ice/Updates/UpdatesManager.swift:89 | updater.checkForUpdates() |

### Scheduled update reminder notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Github Pages, Updater and notifications, macOS computer, User, Settings window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Updater and notifications | Sparkle scheduled update check callback |
| evento del sistema operativo | Updater and notifications | UNUserNotificationCenterDelegate didReceive response |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | User | local macOS notification for available update |
| shown value | Settings window | Settings window and Sparkle update UI opened when notification is clicked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Pages | Updater and notifications | available release item from scheduled Sparkle appcast check | trasferisce | Ice/Updates/UpdatesManager.swift:119 | standardUserDriverWillHandleShowingUpdate( |
| 2 | Updater and notifications | macOS computer | request notification permission and post local UpdateCheck alert | chiama | Ice/UserNotifications/UserNotificationManager.swift:51 | notificationCenter.add(request) |
| 3 | macOS computer | User | macOS Notification Center banner announcing new Ice version | trasferisce | Ice/Updates/UpdatesManager.swift:130 | title: "A new update is available" |
| 4 | User | macOS computer | click on update notification | attiva | Ice/UserNotifications/UserNotificationManager.swift:62 | func userNotificationCenter( |
| 5 | macOS computer | Updater and notifications | default notification response for UpdateCheck | chiama | Ice/UserNotifications/UserNotificationManager.swift:80 | appState.updatesManager.checkForUpdates() |
| 6 | Updater and notifications | Settings window | open Settings window and present Sparkle update sheet | attiva | Ice/Updates/UpdatesManager.swift:88 | appState.openSettingsWindow() |

### Project links and acknowledgements

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, About, GitHub, Ice website, macOS computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | About | About bottom bar buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | GitHub | repository or issues page opened in default browser |
| shown value | Ice website | donation page opened in default browser |
| shown value | macOS computer | Acknowledgements.pdf opened in default PDF viewer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | About | click Contribute, Report a Bug, Support Ice, or Acknowledgements | attiva | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:144 | Button("Acknowledgements") |
| 2 | About | GitHub | open jordanbaird/Ice repository or issues page in browser | chiama | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:148 | openURL(contributeURL) |
| 3 | About | Ice website | open icemenubar.app/Donate page in browser | chiama | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:154 | openURL(donateURL) |
| 4 | About | macOS computer | open bundled Acknowledgements.pdf via NSWorkspace | chiama | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:145 | NSWorkspace.shared.open(acknowledgementsURL) |

### Background item and image caching

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | macOS computer, Global macOS defaults, Menu bar item engine, Menu bar section controller, Item image capture and cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Menu bar item engine | 5-second item cache timer and temp-shown rehide timer |
| orario | Item image capture and cache | 3-second image capture timer and space/screen notifications |
| orario | Menu bar section controller | 5-second average menu bar color timer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Menu bar item engine | in-memory itemCache updated and control items kept ordered |
| state change | Item image capture and cache | in-memory item image bitmaps refreshed for Ice Bar, Search, and Layout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | macOS computer | Menu bar item engine | menu bar window list via private CGS APIs every 5 seconds and on app changes | legge | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift:328 | Bridging.getWindowList(option: [.menuBarItems, .activeSpace]) |
| 2 | Menu bar item engine | macOS computer | enforce always-hidden divider order and rehide temporarily shown items on timer | chiama | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift:1486 | slowMove(item: alwaysHiddenControlItem |
| 3 | Global macOS defaults | Menu bar section controller | _HIHideMenuBar system auto-hide setting | legge | Ice/MenuBar/MenuBarManager.swift:109 | Defaults.globalDomain["_HIHideMenuBar"] |
| 4 | macOS computer | Menu bar section controller | sampled menu bar or wallpaper strip for average color every 5 seconds | legge | Ice/MenuBar/MenuBarManager.swift:248 | ScreenCapture.captureWindow(window.windowID |
| 5 | Menu bar item engine | Item image capture and cache | itemCache updates trigger bitmap capture | chiama | Ice/MenuBar/MenuBarItems/MenuBarItemImageCache.swift:57 | appState.itemManager.$itemCache |
| 6 | Menu bar section controller | Item image capture and cache | averageColorInfo updates trigger bitmap capture | chiama | Ice/MenuBar/MenuBarItems/MenuBarItemImageCache.swift:56 | appState.menuBarManager.$averageColorInfo |
| 7 | macOS computer | Item image capture and cache | composite or per-window menu bar item bitmaps every 3 seconds | legge | Ice/MenuBar/MenuBarItems/MenuBarItemImageCache.swift:136 | ScreenCapture.captureWindows(windowIDs, option: option) |

### SwiftLint code check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, SwiftLint workflow, Desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | SwiftLint workflow | push to main or pull_request touching Swift or lint config files |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | SwiftLint workflow | strict SwiftLint pass or failure status on GitHub |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | push to main or pull request modifying Swift files | scrive | .github/workflows/lint.yml:3 | push: |
| 2 | GitHub | Github Actions | workflow trigger event | attiva | .github/workflows/lint.yml:9 | pull_request: |
| 3 | Github Actions | SwiftLint workflow | execute action-swiftlint with --strict on ubuntu-latest | attiva | .github/workflows/lint.yml:21 | norio-nomura/action-swiftlint@3.2.1 |
| 4 | Desktop app | SwiftLint workflow | Swift sources under Ice/ linted against .swiftlint.yml | legge | .swiftlint.yml:2 | - Ice |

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
| xcode-target | . | Ice.xcodeproj/project.pbxproj |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | build | start | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ice | desktop | . | xcode | Ice.xcodeproj/project.pbxproj | Ice.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift, xml, json, yaml, markdown | `[{"tool": "swift", "version": "5.0", "declared_in": "Ice.xcodeproj/project.pbxproj:331"}, {"tool": "xcode", "version": "14.0 (LastUpgradeCheck 1640, objectVersion 70)", "declared_in": "Ice.xcodeproj/project.pbxproj:115"}, {"tool": "macos", "version": "14.0", "declared_in": "Ice.xcodeproj/project.pbxproj:236"}]` | swift, swiftui, appkit, cocoa, combine, coregraphics, screencapturekit, usernotifications, carbon-hitoolbox, applicationservices, oslog, objective-c-runtime, xcode, swiftpm, sparkle, axswift, launchatlogin-modern, compactslider, ifrit, swiftlint, github-actions, macos | `{"command": "xcodebuild -project Ice.xcodeproj -scheme Ice build", "declared_in": "Ice.xcodeproj/xcshareddata/xcschemes/Ice.xcscheme:5", "source": "convention"}` |  |  | yes | Native macOS SwiftUI/AppKit menu bar manager that hides, shows and rearranges menu bar items. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | url | used_by |
| --- | --- | --- | --- | --- | --- |
| Github Pages | servizio o API | Ice/Info.plist:6 | github.pages | https://jordanbaird.github.io/ice-releases/appcast.xml | Ice/Updates/UpdatesManager.swift::UpdatesManager |
| GitHub | servizio o API | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:23, Ice.xcodeproj/project.pbxproj:393 | github | https://github.com/jordanbaird/Ice | Ice/Settings/SettingsPanes/AboutSettingsPane.swift::AboutSettingsPane, Ice.xcodeproj/project.pbxproj |
| Ice website | servizio o API | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:32 |  | https://icemenubar.app/Donate | Ice/Settings/SettingsPanes/AboutSettingsPane.swift::AboutSettingsPane |
| Github Actions | servizio o API | .github/workflows/lint.yml:17 | github.actions |  | .github/workflows/lint.yml |

## 9. Entry points

### main

| kind | module | symbol | at |
| --- | --- | --- | --- |
| SwiftUI @main App | Ice | Ice/Main/IceApp.swift::IceApp | Ice/Main/IceApp.swift:9 |
| NSApplicationDelegate | Ice | Ice/Main/AppDelegate.swift::AppDelegate.applicationWillFinishLaunching | Ice/Main/AppDelegate.swift:14 |
| NSApplicationDelegate | Ice | Ice/Main/AppDelegate.swift::AppDelegate.applicationDidFinishLaunching | Ice/Main/AppDelegate.swift:27 |
| NSApplicationDelegate | Ice | Ice/Main/AppDelegate.swift::AppDelegate.applicationShouldTerminateAfterLastWindowClosed | Ice/Main/AppDelegate.swift:62 |
| ObjC menu action | Ice | Ice/Main/AppDelegate.swift::AppDelegate.openSettingsWindow | Ice/Main/AppDelegate.swift:84 |

### screen

| name | module | symbol | at | view |
| --- | --- | --- | --- | --- |
| Permissions window | Ice | Ice/Permissions/PermissionsWindow.swift::PermissionsWindow | Ice/Permissions/PermissionsWindow.swift:12 | Ice/Permissions/PermissionsView.swift::PermissionsView |
| Settings window | Ice | Ice/Settings/SettingsWindow.swift::SettingsWindow | Ice/Settings/SettingsWindow.swift:12 | Ice/Settings/SettingsView.swift::SettingsView |
| General | Ice | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift::GeneralSettingsPane | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:9 |  |
| Menu Bar Layout | Ice | Ice/Settings/SettingsPanes/MenuBarLayoutSettingsPane.swift::MenuBarLayoutSettingsPane | Ice/Settings/SettingsPanes/MenuBarLayoutSettingsPane.swift:8 |  |
| Menu Bar Appearance | Ice | Ice/Settings/SettingsPanes/MenuBarAppearanceSettingsPane.swift::MenuBarAppearanceSettingsPane | Ice/Settings/SettingsPanes/MenuBarAppearanceSettingsPane.swift:8 |  |
| Hotkeys | Ice | Ice/Settings/SettingsPanes/HotkeysSettingsPane.swift::HotkeysSettingsPane | Ice/Settings/SettingsPanes/HotkeysSettingsPane.swift:8 |  |
| Advanced | Ice | Ice/Settings/SettingsPanes/AdvancedSettingsPane.swift::AdvancedSettingsPane | Ice/Settings/SettingsPanes/AdvancedSettingsPane.swift:8 |  |
| About | Ice | Ice/Settings/SettingsPanes/AboutSettingsPane.swift::AboutSettingsPane | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:8 |  |
| Menu bar status items | Ice | Ice/MenuBar/ControlItem/ControlItem.swift::ControlItem | Ice/MenuBar/ControlItem/ControlItem.swift:101 |  |
| Ice Bar | Ice | Ice/UI/IceBar/IceBar.swift::IceBarPanel | Ice/UI/IceBar/IceBar.swift:11 |  |
| Menu Bar Search | Ice | Ice/MenuBar/Search/MenuBarSearchPanel.swift::MenuBarSearchPanel | Ice/MenuBar/Search/MenuBarSearchPanel.swift:11 |  |
| Menu Bar Overlay | Ice | Ice/MenuBar/Appearance/MenuBarOverlayPanel.swift::MenuBarOverlayPanel | Ice/MenuBar/Appearance/MenuBarOverlayPanel.swift:12 |  |
| Appearance Editor Popover | Ice | Ice/MenuBar/Appearance/MenuBarAppearanceEditor/MenuBarAppearanceEditorPanel.swift::MenuBarAppearanceEditorPanel | Ice/MenuBar/Appearance/MenuBarAppearanceEditor/MenuBarAppearanceEditorPanel.swift:12 |  |

### action

| module | label | in | at | handler | does |
| --- | --- | --- | --- | --- | --- |
| Ice | Grant Permission | Ice/Permissions/PermissionsView.swift | Ice/Permissions/PermissionsView.swift:156 | Ice/Permissions/Permission.swift::Permission.performRequest |  |
| Ice | Continue / Continue in Limited Mode | Ice/Permissions/PermissionsView.swift | Ice/Permissions/PermissionsView.swift:118 | Ice/Main/AppState.swift::AppState.performSetup |  |
| Ice | Quit (Permissions) | Ice/Permissions/PermissionsView.swift | Ice/Permissions/PermissionsView.swift:108 |  | terminates NSApp |
| Ice | Control item click / right-click | Ice/MenuBar/ControlItem/ControlItem.swift | Ice/MenuBar/ControlItem/ControlItem.swift:390 | Ice/MenuBar/ControlItem/ControlItem.swift::ControlItem.performAction |  |
| Ice | Ice Settings… | Ice/MenuBar/ControlItem/ControlItem.swift | Ice/MenuBar/ControlItem/ControlItem.swift:428 | Ice/Main/AppDelegate.swift::AppDelegate.openSettingsWindow |  |
| Ice | Search Menu Bar Items | Ice/MenuBar/ControlItem/ControlItem.swift | Ice/MenuBar/ControlItem/ControlItem.swift:438 | Ice/MenuBar/ControlItem/ControlItem.swift::ControlItem.showSearchPanel |  |
| Ice | Show/Hide Section | Ice/MenuBar/ControlItem/ControlItem.swift | Ice/MenuBar/ControlItem/ControlItem.swift:465 | Ice/MenuBar/ControlItem/ControlItem.swift::ControlItem.toggleMenuBarSection |  |
| Ice | Check for Updates… | Ice/MenuBar/ControlItem/ControlItem.swift | Ice/MenuBar/ControlItem/ControlItem.swift:497 | Ice/Updates/UpdatesManager.swift::UpdatesManager.checkForUpdates |  |
| Ice | Quit Ice (menu) | Ice/MenuBar/ControlItem/ControlItem.swift | Ice/MenuBar/ControlItem/ControlItem.swift:507 |  | terminates NSApp |
| Ice | Edit Menu Bar Appearance… | Ice/MenuBar/MenuBarManager.swift | Ice/MenuBar/MenuBarManager.swift:333 | Ice/MenuBar/MenuBarManager.swift::MenuBarManager.showAppearanceEditorPopover |  |
| Ice | Ice Settings… (empty menu bar right-click) | Ice/MenuBar/MenuBarManager.swift | Ice/MenuBar/MenuBarManager.swift:343 | Ice/Main/AppDelegate.swift::AppDelegate.openSettingsWindow |  |
| Ice | Launch at Login | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:88 |  | toggles macOS login item via LaunchAtLogin-Modern |
| Ice | Choose image… | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:145 |  | opens fileImporter to read custom Ice icon image bytes |
| Ice | Apply spacing | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:239 | Ice/MenuBar/Spacing/MenuBarItemSpacingManager.swift::MenuBarItemSpacingManager.applyOffset |  |
| Ice | Reset spacing | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:251 | Ice/MenuBar/Spacing/MenuBarItemSpacingManager.swift::MenuBarItemSpacingManager.applyOffset |  |
| Ice | Drag and drop menu bar item | Ice/UI/LayoutBar/LayoutBarPaddingView.swift | Ice/UI/LayoutBar/LayoutBarPaddingView.swift:87 | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift::MenuBarItemManager.slowMove |  |
| Ice | Reset appearance | Ice/MenuBar/Appearance/MenuBarAppearanceEditor/MenuBarAppearanceEditor.swift | Ice/MenuBar/Appearance/MenuBarAppearanceEditor/MenuBarAppearanceEditor.swift:93 |  | resets appearanceManager.configuration to defaultConfiguration |
| Ice | Record or clear hotkey | Ice/UI/HotkeyRecorder/HotkeyRecorder.swift | Ice/UI/HotkeyRecorder/HotkeyRecorder.swift:46 | Ice/UI/HotkeyRecorder/HotkeyRecorderModel.swift::HotkeyRecorderModel.startRecording |  |
| Ice | Grant Permission (Advanced) | Ice/Settings/SettingsPanes/AdvancedSettingsPane.swift | Ice/Settings/SettingsPanes/AdvancedSettingsPane.swift:159 | Ice/Permissions/Permission.swift::Permission.performRequest |  |
| Ice | Ice Bar item left/right click | Ice/UI/IceBar/IceBar.swift | Ice/UI/IceBar/IceBar.swift:359 | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift::MenuBarItemManager.tempShowItem |  |
| Ice | Select search result item | Ice/MenuBar/Search/MenuBarSearchPanel.swift | Ice/MenuBar/Search/MenuBarSearchPanel.swift:304 | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift::MenuBarItemManager.tempShowItem |  |
| Ice | Check for Updates | Ice/Settings/SettingsPanes/AboutSettingsPane.swift | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:128 | Ice/Updates/UpdatesManager.swift::UpdatesManager.checkForUpdates |  |
| Ice | Acknowledgements | Ice/Settings/SettingsPanes/AboutSettingsPane.swift | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:144 |  | opens bundled Acknowledgements.pdf via NSWorkspace |
| Ice | Contribute | Ice/Settings/SettingsPanes/AboutSettingsPane.swift | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:147 |  | opens https://github.com/jordanbaird/Ice |
| Ice | Report a Bug | Ice/Settings/SettingsPanes/AboutSettingsPane.swift | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:150 |  | opens https://github.com/jordanbaird/Ice/issues |
| Ice | Support Ice | Ice/Settings/SettingsPanes/AboutSettingsPane.swift | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:153 |  | opens https://icemenubar.app/Donate |
| Ice | Quit Ice (About) | Ice/Settings/SettingsPanes/AboutSettingsPane.swift | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:140 |  | terminates NSApp |

### event

| kind | module | at | handler | actions |
| --- | --- | --- | --- | --- |
| Carbon global hotkey handler | Ice | Ice/Hotkeys/HotkeyRegistry.swift:99 | Ice/Hotkeys/HotkeyAction.swift::HotkeyAction.perform | ToggleHiddenSection, ToggleAlwaysHiddenSection, SearchMenuBarItems, EnableIceBar, ShowSectionDividers, ToggleApplicationMenus |
| NSEvent mouseDownMonitor | Ice | Ice/Events/EventManager.swift:21 | Ice/Events/EventManager.swift::EventManager.handleShowOnClick |  |
| NSEvent mouseUpMonitor | Ice | Ice/Events/EventManager.swift:41 | Ice/Events/EventManager.swift::EventManager.handleLeftMouseUp |  |
| NSEvent mouseDraggedMonitor | Ice | Ice/Events/EventManager.swift:49 | Ice/Events/EventManager.swift::EventManager.handleLeftMouseDragged |  |
| NSEvent mouseMovedMonitor | Ice | Ice/Events/EventManager.swift:57 | Ice/Events/EventManager.swift::EventManager.handleShowOnHover |  |
| NSEvent scrollWheelMonitor | Ice | Ice/Events/EventManager.swift:65 | Ice/Events/EventManager.swift::EventManager.handleShowOnScroll |  |
| CGEventTap callback | Ice | Ice/Events/EventTap.swift:192 | Ice/Events/EventTap.swift::EventTap.performCallback |  |
| UNUserNotificationCenterDelegate response | Ice | Ice/UserNotifications/UserNotificationManager.swift:62 | Ice/UserNotifications/UserNotificationManager.swift::UserNotificationManager.userNotificationCenter |  |
| SPUUpdaterDelegate schedule callback | Ice | Ice/Updates/UpdatesManager.swift:96 | Ice/Updates/UpdatesManager.swift::UpdatesManager.updater |  |
| SPUStandardUserDriverDelegate update callback | Ice | Ice/Updates/UpdatesManager.swift:119 | Ice/Updates/UpdatesManager.swift::UpdatesManager.standardUserDriverWillHandleShowingUpdate |  |
| NSWorkspace activeSpaceDidChangeNotification | Ice | Ice/Main/AppState.swift:90 | Ice/Main/AppState.swift::AppState.configureCancellables |  |
| NSWorkspace frontmostApplication KVO | Ice | Ice/MenuBar/MenuBarManager.swift:119 | Ice/MenuBar/MenuBarManager.swift::MenuBarManager.configureCancellables |  |
| NSWorkspace runningApplications KVO | Ice | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift:189 | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift::MenuBarItemManager.cacheItemsIfNeeded |  |
| NSApplication didChangeScreenParametersNotification | Ice | Ice/MenuBar/Appearance/MenuBarAppearanceManager.swift:63 | Ice/MenuBar/Appearance/MenuBarAppearanceManager.swift::MenuBarAppearanceManager.configureOverlayPanels |  |
| DistributedNotificationCenter AppleInterfaceThemeChangedNotification | Ice | Ice/MenuBar/Appearance/MenuBarOverlayPanel.swift:115 | Ice/MenuBar/Appearance/MenuBarOverlayPanel.swift::MenuBarOverlayPanel.configureCancellables |  |

### scheduled

| module | what | every | at | handler |
| --- | --- | --- | --- | --- |
| Ice | polls Accessibility and Screen Recording permissions | 1s | Ice/Permissions/Permission.swift:68 | Ice/Permissions/Permission.swift::Permission.configureCancellables |
| Ice | refreshes cached menu bar item images | 3s | Ice/MenuBar/MenuBarItems/MenuBarItemImageCache.swift:45 | Ice/MenuBar/MenuBarItems/MenuBarItemImageCache.swift::MenuBarItemImageCache.updateCache |
| Ice | refreshes menu bar item list and enforces control item order | 5s | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift:176 | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift::MenuBarItemManager.cacheItemsIfNeeded |
| Ice | samples average color of menu bar while Settings window is visible | 5s | Ice/MenuBar/MenuBarManager.swift:144 | Ice/MenuBar/MenuBarManager.swift::MenuBarManager.updateAverageColorInfo |
| Ice | refreshes captured wallpaper slice under menu bar | 5s | Ice/MenuBar/Appearance/MenuBarOverlayPanel.swift:194 | Ice/MenuBar/Appearance/MenuBarOverlayPanel.swift::MenuBarOverlayPanel.updateDesktopWallpaper |
| Ice | refreshes active application menu frame for split overlay shape | 10s | Ice/MenuBar/Appearance/MenuBarOverlayPanel.swift:201 | Ice/MenuBar/Appearance/MenuBarOverlayPanel.swift::MenuBarOverlayPanel.updateApplicationMenuFrame |
| Ice | refreshes menu bar background color for Ice Bar styling | 5s | Ice/UI/IceBar/IceBarColorManager.swift:69 | Ice/UI/IceBar/IceBarColorManager.swift::IceBarColorManager.updateWindowImage |
| Ice | rehides section after mouse leaves menu bar in timed strategy | configured rehideInterval (one-shot) | Ice/MenuBar/MenuBarSection.swift:263 | Ice/MenuBar/MenuBarSection.swift::MenuBarSection.hide |
| Ice | returns temporarily shown items to their original menu bar positions | configured tempShowInterval (one-shot) | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift:1277 | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift::MenuBarItemManager.rehideTempShownItems |

### ci

| name | module | what | at |
| --- | --- | --- | --- |
| Lint Swift Files | Ice | runs norio-nomura/action-swiftlint@3.2.1 with --strict on push to main and pull_request | .github/workflows/lint.yml:15 |

### build_phase

| name | module | what | at |
| --- | --- | --- | --- |
| SwiftLint | Ice | PBXShellScriptBuildPhase running swiftlint if installed during Xcode builds | Ice.xcodeproj/project.pbxproj:150 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller | url | used_by |
| --- | --- | --- | --- | --- |
| Github Pages | Sparkle checks appcast XML feed configured via SUFeedURL in Ice/Info.plist:6 | Ice/Updates/UpdatesManager.swift:89 | https://jordanbaird.github.io/ice-releases/appcast.xml | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:129, Ice/MenuBar/ControlItem/ControlItem.swift:540, Ice/UserNotifications/UserNotificationManager.swift:80 |
| Github Pages | Sparkle SPUStandardUpdaterController background scheduled update checks against SUFeedURL | Ice/Updates/UpdatesManager.swift:22 | https://jordanbaird.github.io/ice-releases/appcast.xml |  |
| GitHub | opens the Ice GitHub repository in the default web browser | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:148 | https://github.com/jordanbaird/Ice |  |
| GitHub | opens the Ice GitHub issue tracker in the default web browser | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:151 | https://github.com/jordanbaird/Ice/issues |  |
| Ice website | opens the Ice donation page in the default web browser | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:154 | https://icemenubar.app/Donate |  |
| GitHub | SwiftPM fetches Sparkle, LaunchAtLogin-Modern, AXSwift, CompactSlider, and Ifrit repositories from GitHub at dependency resolution time | Ice.xcodeproj/project.pbxproj:393 |  |  |
| macOS System Settings | opens macOS Screen Recording privacy settings pane | Ice/Permissions/Permission.swift:83 | x-apple.systempreferences:com.apple.preference.security?Privacy_ScreenCapture |  |
| macOS defaults CLI | spawns /usr/bin/env defaults -currentHost write/delete -globalDomain for NSStatusItemSpacing and NSStatusItemSelectionPadding | Ice/MenuBar/Spacing/MenuBarItemSpacingManager.swift:50 |  |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| userdefaults/general_settings | macOS UserDefaults.standard keys (ShowIceIcon, IceIcon, CustomIceIconIsTemplate, UseIceBar, IceBarLocation, ShowOnClick, ShowOnHover, ShowOnScroll, ItemSpacingOffset, AutoRehide, RehideStrategy, RehideInterval) | Ice/Utilities/Defaults.swift:143 | entità | Ice/Settings/SettingsManagers/GeneralSettingsManager.swift::GeneralSettingsManager.configureCancellables | Ice/Settings/SettingsManagers/GeneralSettingsManager.swift::GeneralSettingsManager.loadInitialState |
| userdefaults/advanced_settings | macOS UserDefaults.standard keys (HideApplicationMenus, ShowSectionDividers, EnableAlwaysHiddenSection, CanToggleAlwaysHiddenSection, ShowOnHoverDelay, TempShowInterval, ShowAllSectionsOnUserDrag, ShowContextMenuOnRightClick) | Ice/Utilities/Defaults.swift:161 | entità | Ice/Settings/SettingsManagers/AdvancedSettingsManager.swift::AdvancedSettingsManager.configureCancellables | Ice/Settings/SettingsManagers/AdvancedSettingsManager.swift::AdvancedSettingsManager.loadInitialState |
| userdefaults/hotkeys | macOS UserDefaults.standard dictionary key Hotkeys mapping HotkeyAction raw values to JSON-encoded KeyCombination data | Ice/Utilities/Defaults.swift:157 | entità | Ice/Settings/SettingsManagers/HotkeySettingsManager.swift::HotkeySettingsManager.configureCancellables | Ice/Settings/SettingsManagers/HotkeySettingsManager.swift::HotkeySettingsManager.loadInitialState |
| userdefaults/menu_bar_appearance_v2 | macOS UserDefaults.standard JSON blob key MenuBarAppearanceConfigurationV2 | Ice/Utilities/Defaults.swift:172 | entità | Ice/MenuBar/Appearance/MenuBarAppearanceManager.swift::MenuBarAppearanceManager.configureCancellables, Ice/Utilities/MigrationManager.swift::MigrationManager.migrateAppearanceConfiguration0_11_10 | Ice/MenuBar/Appearance/MenuBarAppearanceManager.swift::MenuBarAppearanceManager.loadInitialState |
| userdefaults/status_item_positions | macOS UserDefaults.standard AppKit NSStatusItem Preferred Position and Visible keys for SItem, HItem, and AHItem | Ice/Utilities/StatusItemDefaults.swift:52 | entità | Ice/MenuBar/ControlItem/ControlItem.swift::ControlItem.init, Ice/MenuBar/ControlItem/ControlItem.swift::ControlItem.deinit, Ice/MenuBar/ControlItem/ControlItem.swift::ControlItem.removeFromMenuBar, Ice/Utilities/MigrationManager.swift::MigrationManager.migrateControlItems0_8_0, Ice/Utilities/MigrationManager.swift::MigrationManager.migrateControlItems0_10_0, Ice/Utilities/MigrationManager.swift::MigrationManager.migrateControlItems0_10_1 | Ice/MenuBar/ControlItem/ControlItem.swift::ControlItem.init, Ice/MenuBar/ControlItem/ControlItem.swift::ControlItem.deinit, Ice/MenuBar/ControlItem/ControlItem.swift::ControlItem.removeFromMenuBar, Ice/Utilities/MigrationManager.swift::MigrationManager.migrateControlItems0_8_0, Ice/Utilities/MigrationManager.swift::MigrationManager.migrateControlItems0_10_0, Ice/Utilities/MigrationManager.swift::MigrationManager.migrateControlItems0_10_1 |
| userdefaults/migrations | macOS UserDefaults.standard migration flags (hasMigrated0_8_0, hasMigrated0_10_0, hasMigrated0_10_1, hasMigrated0_11_10) and deprecated migration source keys | Ice/Utilities/Defaults.swift:181 | entità | Ice/Utilities/MigrationManager.swift::MigrationManager.migrate0_8_0, Ice/Utilities/MigrationManager.swift::MigrationManager.migrate0_10_0, Ice/Utilities/MigrationManager.swift::MigrationManager.migrate0_10_1, Ice/Utilities/MigrationManager.swift::MigrationManager.migrate0_11_10 | Ice/Utilities/MigrationManager.swift::MigrationManager.migrate0_8_0, Ice/Utilities/MigrationManager.swift::MigrationManager.migrate0_10_0, Ice/Utilities/MigrationManager.swift::MigrationManager.migrate0_10_1, Ice/Utilities/MigrationManager.swift::MigrationManager.migrate0_11_10 |
| userdefaults/global_domain | macOS NSGlobalDomain and per-host global preferences (_HIHideMenuBar, NSStatusItemSpacing, NSStatusItemSelectionPadding) | Ice/Utilities/Defaults.swift:12, Ice/MenuBar/Spacing/MenuBarItemSpacingManager.swift:14 | filesystem | Ice/MenuBar/Spacing/MenuBarItemSpacingManager.swift::MenuBarItemSpacingManager.setOffset, Ice/MenuBar/Spacing/MenuBarItemSpacingManager.swift::MenuBarItemSpacingManager.removeValue | Ice/MenuBar/MenuBarManager.swift::MenuBarManager.configureCancellables |
| memory/item_cache | In-memory published dictionary of MenuBarItem grouped by MenuBarSection.Name | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift:98 | entità | Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift::MenuBarItemManager.uncheckedCacheItems, Ice/MenuBar/MenuBarItems/MenuBarItemManager.swift::MenuBarItemManager.cacheItemsIfNeeded | Ice/MenuBar/MenuBarItems/MenuBarItemImageCache.swift::MenuBarItemImageCache.createImages, Ice/UI/IceBar/IceBar.swift:248, Ice/MenuBar/Search/MenuBarSearchPanel.swift:271, Ice/UI/LayoutBar/LayoutBarContainer.swift:97 |
| memory/image_cache | In-memory published dictionary mapping MenuBarItemInfo to captured CGImage bitmaps | Ice/MenuBar/MenuBarItems/MenuBarItemImageCache.swift:12 | entità | Ice/MenuBar/MenuBarItems/MenuBarItemImageCache.swift::MenuBarItemImageCache.updateCacheWithoutChecks | Ice/UI/IceBar/IceBar.swift:387, Ice/MenuBar/Search/MenuBarSearchPanel.swift:412, Ice/UI/LayoutBar/LayoutBarItemView.swift:97 |
| files/custom_ice_icon | User-selected local image file read via SwiftUI fileImporter | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:152 | filesystem |  | Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:160 |
| files/acknowledgements_pdf | Bundled Acknowledgements.pdf opened by NSWorkspace | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:18 | filesystem |  | Ice/Settings/SettingsPanes/AboutSettingsPane.swift:145 |

## 13. Configuration

| kind | declared_in | key | value | reads | note |
| --- | --- | --- | --- | --- | --- |
| Info.plist Sparkle feed URL | Ice/Info.plist:5 | SUFeedURL | https://jordanbaird.github.io/ice-releases/appcast.xml |  | read internally by Sparkle SPUUpdater |
| Info.plist Sparkle EdDSA public verification key | Ice/Info.plist:7 | SUPublicEDKey |  |  | public signature verification key read internally by Sparkle SPUUpdater; value omitted |
| macOS entitlement | Ice/Ice.entitlements:5 | com.apple.security.app-sandbox | no |  |  |
| macOS entitlement | Ice/Ice.entitlements:7 | com.apple.security.files.user-selected.read-only | yes |  |  |
| environment key (DEBUG builds only) | Ice/Main/AppState.swift:70 | XCODE_RUNNING_FOR_PREVIEWS |  | Ice/Main/AppState.swift:71 | set by Xcode Canvas when rendering SwiftUI Previews so AppDelegate skips full setup |
| Xcode build setting | Ice.xcodeproj/project.pbxproj:328 | PRODUCT_BUNDLE_IDENTIFIER | com.jordanbaird.Ice | Ice/Utilities/Constants.swift:20, Ice/Utilities/Logging.swift:15, Ice/UI/LayoutBar/LayoutBarItemView.swift:231 |  |
| Xcode build setting | Ice.xcodeproj/project.pbxproj:321 | INFOPLIST_KEY_LSUIElement | yes |  | launches Ice as a menu bar agent without a Dock icon until activated |
| Xcode build setting | Ice.xcodeproj/project.pbxproj:236 | MACOSX_DEPLOYMENT_TARGET | 14.0 |  |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | needs | in_daodan | before | note | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | Ice |  | . | xcodebuild, -resolvePackageDependencies, -project, Ice.xcodeproj, -scheme, Ice | convention | dichiarato | Ice.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:3 | "pins" : [ | Resolves the five pinned SwiftPM packages (AXSwift, CompactSlider, Ifrit, LaunchAtLogin-Modern, Sparkle) declared in Ice.xcodeproj. | `{"files": [{"name": "Ice.xcodeproj/project.pbxproj", "at": "Ice.xcodeproj/project.pbxproj:123"}, {"name": "Ice.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved", "at": "Ice.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:1"}], "tools": [{"name": "xcodebuild", "at": "Ice.xcodeproj/project.pbxproj:115"}]}` | not measured |  |  |  |
| builds | Ice |  | . | xcodebuild, -project, Ice.xcodeproj, -scheme, Ice, -configuration, Debug, build | convention | dichiarato | Ice.xcodeproj/xcshareddata/xcschemes/Ice.xcscheme:5 | <BuildAction | Compiles the Ice.app macOS desktop application target using the shared Ice Xcode scheme. | `{"files": [{"name": "Ice.xcodeproj/project.pbxproj", "at": "Ice.xcodeproj/xcshareddata/xcschemes/Ice.xcscheme:20"}], "tools": [{"name": "xcodebuild", "at": "Ice.xcodeproj/project.pbxproj:115"}, {"name": "macos-14+", "at": "Ice.xcodeproj/project.pbxproj:236"}]}` | not measured | `[{"root": ".", "argv": ["xcodebuild", "-resolvePackageDependencies", "-project", "Ice.xcodeproj", "-scheme", "Ice"], "declared_in": "Ice.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:3"}]` | project.pbxproj sets DEVELOPMENT_TEAM = K2ATHQPJDP and Automatic signing (lines 218, 310); building locally without the author's Apple Developer team requires overriding signing build settings (for example CODE_SIGNING_ALLOWED=NO). Also triggers the optional SwiftLint shell build phase if swiftlint is installed (project.pbxproj:167). |  |
| debug | Ice | Desktop app | . |  | project | dichiarato | Ice.xcodeproj/xcshareddata/xcschemes/Ice.xcscheme:32 | <LaunchAction | Builds and launches Ice.app under LLDB from Xcode using the shared Ice scheme. | `{"tools": [{"name": "xcode", "at": "Ice.xcodeproj/project.pbxproj:115"}, {"name": "macos-14+", "at": "Ice.xcodeproj/project.pbxproj:236"}]}` | not measured |  |  | `{"tool": "xcode", "type": "Xcode.DebuggerFoundation.Debugger.LLDB", "launcher": "Xcode.DebuggerFoundation.Launcher.LLDB", "scheme": "Ice", "configuration": "Debug", "product": "Ice.app"}` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | before | needs | rests_on | note | in_daodan | surface | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | Ice | Desktop app | . | open, build/Build/Products/Debug/Ice.app | proposal | proposto | Builds and launches the Ice macOS menu bar desktop application. | No script declares a CLI launch command; Ice.xcscheme builds and launches Ice.app in Xcode, so building into a local derivedDataPath and opening Ice.app starts the macOS desktop app. |  | `[{"root": ".", "argv": ["xcodebuild", "-project", "Ice.xcodeproj", "-scheme", "Ice", "-configuration", "Debug", "-derivedDataPath", "build", "build"], "declared_in": "Ice.xcodeproj/xcshareddata/xcschemes/Ice.xcscheme:5"}]` | `{"tools": [{"name": "xcodebuild", "at": "Ice.xcodeproj/project.pbxproj:115"}, {"name": "macos-14+", "at": "Ice.xcodeproj/project.pbxproj:236"}]}` | Ice.xcodeproj/xcshareddata/xcschemes/Ice.xcscheme:18, Ice.xcodeproj/xcshareddata/xcschemes/Ice.xcscheme:32, Ice.xcodeproj/project.pbxproj:96, Ice/Main/IceApp.swift:9 | Requires macOS 14.0+ and interactive Accessibility permission (and optional Screen Recording permission) on first launch; opens Permissions window if Accessibility is not granted. | not measured | desktop |  |
| starts |  | Desktop app | . | open, build/Build/Products/Debug/Ice.app | proposal | proposto | Builds and launches the complete Ice macOS desktop system. | Ice is a single-target standalone macOS desktop application with no companion backend or container services, so starting the built Ice.app starts the whole system. |  | `[{"root": ".", "argv": ["xcodebuild", "-project", "Ice.xcodeproj", "-scheme", "Ice", "-configuration", "Debug", "-derivedDataPath", "build", "build"], "declared_in": "Ice.xcodeproj/xcshareddata/xcschemes/Ice.xcscheme:5"}]` | `{"tools": [{"name": "xcodebuild", "at": "Ice.xcodeproj/project.pbxproj:115"}, {"name": "macos-14+", "at": "Ice.xcodeproj/project.pbxproj:236"}]}` | Ice.xcodeproj/xcshareddata/xcschemes/Ice.xcscheme:18, Ice.xcodeproj/xcshareddata/xcschemes/Ice.xcscheme:32, Ice/Main/IceApp.swift:9 |  | not measured | desktop | yes |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| XCODE_RUNNING_FOR_PREVIEWS | Checked in Debug builds so AppDelegate skips full menu bar and permissions setup when Xcode renders SwiftUI Previews. | no | Ice | starts, debug | Ice/Main/AppState.swift:71 | no | Xcode SwiftUI preview mode detection in Debug builds |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level Resources/ folder and root documentation files (README.md, FREQUENT_ISSUES.md, CODE_OF_CONDUCT.md, LICENSE, Ice/Resources/Acknowledgements.rtf) | Documentation, license, and marketing media (Figma icon, screenshots, GIF/MOV demos) that are not compiled into Ice.app or read at runtime |
| Sparkle network transport, signature verification, and release installation internals | Implemented inside the external Sparkle SwiftPM framework; project code only configures SUFeedURL and SUPublicEDKey in Ice/Info.plist and invokes SPUStandardUpdaterController |
| Launch at Login persistence mechanism | Encapsulated inside the LaunchAtLogin-Modern SwiftPM package invoked via LaunchAtLogin.Toggle() in GeneralSettingsPane.swift |
| Private CoreGraphics Services (CGS) window server contract | Ice/Bridging/Shims/Private.swift binds undocumented macOS SkyLight/CoreGraphics symbols via @_silgen_name whose implementation lives in macOS system frameworks outside the repository |

### Of the graph

| what | class |
| --- | --- |
| No HTTP server or network routes exist: Ice is a native macOS desktop menu bar utility; routes is empty and interaction enters through AppKit/SwiftUI windows, status items, global NSEvent monitors, Carbon hotkeys, and timers | note |
| Ice.xcodeproj/project.pbxproj uses Xcode 16 PBXFileSystemSynchronizedRootGroup (objectVersion 70) so Ice/ source files are compiled implicitly without PBXBuildFile source entries | note |
| Private undocumented macOS CoreGraphics Services symbols (CGS*) are bound via @_silgen_name in Ice/Bridging/Shims/Private.swift and GetProcessForPID in Ice/Bridging/Shims/Deprecated.swift | private_os_api |
| NSSplitViewItem.canCollapse is swizzled at startup via Objective-C runtime method_exchangeImplementations (Ice/Swizzling/NSSplitViewItem+swizzledCanCollapse.swift:20) | runtime_swizzling |
| Sparkle HTTP fetching of SUFeedURL, EdDSA signature verification, and update installation occur inside the external Sparkle package rather than in repository Swift files | address_in_library |
| LaunchAtLogin.Toggle() (Ice/Settings/SettingsPanes/GeneralSettingsPane.swift:88) delegates macOS SMAppService login-item registration to LaunchAtLogin-Modern | framework_callback |
| MenuBarAppearanceConfigurationV1.swift contains legacy migration helpers that are unused at runtime since MigrationManager.migrateAppearanceConfiguration0_11_10 decodes MenuBarAppearanceConfigurationV1 directly | no_caller_in_repository |
| Running and observing Ice dynamically requires macOS 14+, Xcode 16+, and interactive Accessibility and Screen Recording permissions, which cannot run in a Linux container | platform_unavailable |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| Ice | no unit or integration tests exist for Ice | Ice.xcodeproj/project.pbxproj declares only the Ice application target and Ice.xcodeproj/xcshareddata/xcschemes/Ice.xcscheme:25 has an empty TestAction with no test files in the repository | no_tests |
| Ice | no UI tests exist for Desktop app windows or panels | no XCUITest target or UI test files exist in the repository | no_ui_tests |
|  | the system has no login or user accounts | Ice is a local single-user macOS menu bar utility with no authentication flows | no_login |
| Ice | SwiftLint linting via norio-nomura/action-swiftlint@3.2.1 --strict (.github/workflows/lint.yml:21) and Xcode SwiftLint build phase script (Ice.xcodeproj/project.pbxproj:167), plus end-user Homebrew cask install brew install --cask jordanbaird-ice (README.md:35) | linting and release distribution install commands are none of the five command kinds | other_kind |
| Ice | unsigned local build and runtime execution in Linux containers | Ice targets macOS 14.0+ with Xcode 16+ (objectVersion 70), Apple frameworks, private CGS symbols, and DEVELOPMENT_TEAM = K2ATHQPJDP (Ice.xcodeproj/project.pbxproj:218); UpdatesManager.checkForUpdates() is also disabled in DEBUG builds (Ice/Updates/UpdatesManager.swift:77) | not_established |
| Ice | release signing, notarization, and publishing of the Sparkle appcast feed at https://jordanbaird.github.io/ice-releases/appcast.xml | no release workflow or appcast generation script is committed in this repository; Ice/Info.plist:6 references the external ice-releases GitHub Pages site | outside_repository |
