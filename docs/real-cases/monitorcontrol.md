# MonitorControl (`monitorcontrol`)

Written by `python tests/references/case_pages.py` from the references in `examples/monitorcontrol/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/MonitorControl/MonitorControl |
| commit | 7cfe64500d19cbbcbf82121a91c826f658a403bd |
| licence | MIT |
| why | Native macOS Swift/AppKit menu-bar app built from an Xcode project with two targets (the app and an embedded login-item helper), SwiftPM packages pinned to git branches in Package.resolved, hardware control of external displays over DDC/CI on I2C (Intel framebuffer and Apple silicon IOAVService), private macOS display frameworks, UserDefaults settings, Sparkle updates, and no tests or CI build. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 34 |
| flows | 16 |
| flow steps | 90 |
| modules | 2 |
| entry points | 44 |
| routes joined to callers | 0 |
| external calls | 6 |
| stores | 4 |
| declared commands | 3 |
| proposed commands | 2 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MonitorControl | altro |  |  |  | Native macOS menu-bar utility in Swift and AppKit that controls brightness, contrast and volume of external displays over DDC/CI, of Apple displays through DisplayServices, and dims any screen in software; built from one Xcode project with an app target and a login-item helper target. | . | `[{"at": "README.md:5", "has": "Controls your external display brightness and volume and shows native OSD."}, {"at": "MonitorControl.xcodeproj/project.pbxproj:397", "has": "name = MonitorControl;"}]` |  |  |  |  |  |
| MonitorControl app | applicazione |  | MonitorControl | Mac | The menu-bar agent application (app.monitorcontrol.MonitorControl, LSUIElement) with the status-item menu, the Settings window, keyboard handling, display control and Sparkle updates. | MonitorControl | `[{"at": "MonitorControl/main.swift:33", "has": "let mcDelegate = AppDelegate()"}, {"at": "MonitorControl.xcodeproj/project.pbxproj:892", "has": "PRODUCT_BUNDLE_IDENTIFIER = app.monitorcontrol.MonitorControl;"}, {"at": "MonitorControl/Info.plist:28", "has": "<true/>"}]` |  |  |  |  |  |
| Login helper | applicazione |  | MonitorControl | Mac | Background-only helper app (app.monitorcontrol.MonitorControlHelper) copied into Contents/Library/LoginItems of the main app; macOS starts it at login and it launches the main app unless it is already running, then quits. | MonitorControlHelper | `[{"at": "MonitorControlHelper/main.swift:16", "has": "NSWorkspace.shared.launchApplication(path)"}, {"at": "MonitorControlHelper/Info.plist:25", "has": "LSBackgroundOnly"}, {"at": "MonitorControl.xcodeproj/project.pbxproj:67", "has": "dstPath = Contents/Library/LoginItems;"}]` |  |  |  |  |  |
| Xcode project and build scripts | altro |  | MonitorControl |  | The Xcode project with its two targets, the shared scheme, the SwiftPM package pins and the shell build phases that run SwiftFormat, SwiftLint, a skipped BartyCrouch step, the build-number increment and the helper version sync. | MonitorControl.xcodeproj, .swiftlint.yml, .swiftformat, .bartycrouch.toml, .swift-version | `[{"at": "MonitorControl.xcodeproj/project.pbxproj:451", "has": "compatibilityVersion = \"Xcode 13.0\";"}, {"at": "MonitorControl.xcodeproj/project.pbxproj:615", "has": "swiftlint"}]` |  |  |  |  |  |
| Repository automation | altro |  | MonitorControl |  | Dependabot configuration for GitHub Actions versions, the stale-issue bot settings, funding metadata and issue templates; no workflow builds or tests the app. | .github | `[{"at": ".github/.dependabot.yml:3", "has": "package-ecosystem: \"github-actions\""}, {"at": ".github/stale.yml:2", "has": "daysUntilStale: 365"}]` |  |  |  |  |  |
| Menu bar menu | schermata |  | MonitorControl app | Mac | Status-item menu with brightness, contrast and volume sliders per display (separate, relevant or combined) plus Settings, Check for updates and Quit items. | MonitorControl/Support/MenuHandler.swift, MonitorControl/Support/SliderHandler.swift | `[{"at": "MonitorControl/Support/MenuHandler.swift:89", "has": "func setupMenuSliderHandler(command: Command, display: Display, title: String) -> SliderHandler"}, {"at": "MonitorControl/Support/MenuHandler.swift:287", "has": "Check for updates"}]` |  |  |  |  |  |
| Settings window | schermata |  | MonitorControl app | Mac | Settings window of the sindresorhus/Settings package with five panes (Main, Menu & Sliders, Keyboard, Displays, About) whose views live in Main.storyboard. | MonitorControl/Extensions/Preferences+Extension.swift, MonitorControl/UI/Base.lproj/Main.storyboard | `[{"at": "MonitorControl/Extensions/Preferences+Extension.swift:7", "has": "static let main = Self(\"Main\")"}, {"at": "MonitorControl/Support/AppDelegate.swift:80", "has": "@objc func prefsClicked(_: AnyObject) {"}]` |  |  |  |  |  |
| Main settings pane | schermata |  | Settings window | Mac | General options: start at login, automatic update checks, combined hardware and software brightness, smooth brightness, brightness sync, startup action, advanced options and the reset of all settings. | MonitorControl/View Controllers/Preferences/MainPrefsViewController.swift | `[{"at": "MonitorControl/main.swift:24", "has": "withIdentifier: \"MainPrefsVC\""}, {"at": "MonitorControl/View Controllers/Preferences/MainPrefsViewController.swift:160", "has": "@IBAction func resetPrefsClicked(_: NSButton) {"}]` |  |  |  |  |  |
| Menu & Sliders settings pane | schermata |  | Settings window | Mac | Options for the menu-bar icon, the menu item style, which sliders appear and how sliders for several displays are grouped. | MonitorControl/View Controllers/Preferences/MenuslidersPrefsViewController.swift | `[{"at": "MonitorControl/main.swift:26", "has": "withIdentifier: \"MenuslidersPrefsVC\""}, {"at": "MonitorControl/View Controllers/Preferences/MenuslidersPrefsViewController.swift:108", "has": "@IBAction func icon(_ sender: NSPopUpButton) {"}]` |  |  |  |  |  |
| Keyboard settings pane | schermata |  | Settings window | Mac | Choice between Apple media keys and custom shortcuts for brightness and volume, shortcut recorders, multi-display targeting and fine OSD scale. | MonitorControl/View Controllers/Preferences/KeyboardPrefsViewController.swift | `[{"at": "MonitorControl/main.swift:27", "has": "withIdentifier: \"KeyboardPrefsVC\""}, {"at": "MonitorControl/View Controllers/Preferences/KeyboardPrefsViewController.swift:119", "has": "KeyboardShortcuts.RecorderCocoa(for: .brightnessUp)"}]` |  |  |  |  |  |
| Displays settings pane | schermata |  | Settings window | Mac | Table of detected displays with per-display options: friendly name, disable, force software dimming, avoid gamma, DDC polling, delays, min/max/curve/invert/remap overrides per DDC control and a per-display reset. | MonitorControl/View Controllers/Preferences/DisplaysPrefsViewController.swift, MonitorControl/View Controllers/Preferences/DisplaysPrefsCellView.swift | `[{"at": "MonitorControl/main.swift:25", "has": "withIdentifier: \"DisplaysPrefsVC\""}, {"at": "MonitorControl/View Controllers/Preferences/DisplaysPrefsCellView.swift:146", "has": "display.savePref(true, key: .forceSw)"}]` |  |  |  |  |  |
| About settings pane | schermata |  | Settings window | Mac | Version and build, a Check for Updates button and buttons that open the donation page, the project website and the GitHub contributors page. | MonitorControl/View Controllers/Preferences/AboutPrefsViewController.swift | `[{"at": "MonitorControl/main.swift:28", "has": "withIdentifier: \"AboutPrefsVC\""}, {"at": "MonitorControl/View Controllers/Preferences/AboutPrefsViewController.swift:28", "has": "@IBAction func checkForUpdates(sender: NSButton) {"}]` |  |  |  |  |  |
| Onboarding window | schermata |  | MonitorControl app | Mac | First-launch window that offers start at login and asks for the Accessibility permission needed by the Apple media keys. | MonitorControl/View Controllers/Onboarding/OnboardingViewController.swift | `[{"at": "MonitorControl/main.swift:29", "has": "withIdentifier: \"onboardingViewController\""}, {"at": "MonitorControl/View Controllers/Onboarding/OnboardingViewController.swift:19", "has": "@IBAction func askForPermissionsButtonTouched(_: NSButton) {"}]` |  |  |  |  |  |
| App lifecycle | funzionalità |  | MonitorControl app |  | Entry point and AppDelegate: first-run defaults, display reconfiguration and sleep/wake observers, the brightness refresh job, start at login, permission checks, the settings reset and the updater start. | MonitorControl/main.swift, MonitorControl/Support/AppDelegate.swift | `[{"at": "MonitorControl/Support/AppDelegate.swift:54", "has": "func applicationDidFinishLaunching(_: Notification) {"}, {"at": "MonitorControl/Support/AppDelegate.swift:251", "has": "private func job(start: Bool = false) {"}]` |  |  |  |  |  |
| Display manager | funzionalità |  | MonitorControl app |  | Detects online displays, classifies them as Apple (DisplayServices) or other (DDC or software), keeps per-display values, steps and sets brightness, contrast and volume, applies combined hardware and software dimming and engages mirroring. | MonitorControl/Support/DisplayManager.swift, MonitorControl/Model/Display.swift, MonitorControl/Model/AppleDisplay.swift, MonitorControl/Model/OtherDisplay.swift | `[{"at": "MonitorControl/Support/DisplayManager.swift:167", "has": "CGGetOnlineDisplayList(16, &onlineDisplayIDs, &displayCount)"}, {"at": "MonitorControl/Model/OtherDisplay.swift:380", "has": "func writeDDCValues(command: Command, value: UInt16) {"}]` |  |  |  |  |  |
| Software dimming | funzionalità |  | MonitorControl app |  | Dims a display below its hardware minimum, or when DDC is unavailable, by rewriting its gamma transfer table or by fading a black shade window over it; detects other apps that change gamma. | MonitorControl/Model/Display.swift::Display.setSwBrightness | `[{"at": "MonitorControl/Model/Display.swift:237", "has": "CGSetDisplayTransferByTable(self.identifier"}, {"at": "MonitorControl/Model/Display.swift:231", "has": "readPrefAsBool(key: .avoidGamma)"}]` |  |  |  |  |  |
| DDC/CI engine | funzionalità |  | MonitorControl app |  | Builds and checksums DDC/CI VCP packets and exchanges them over I2C: IOAVService on Apple silicon, IOFramebuffer I2C interfaces on Intel Macs. | MonitorControl/Support/Arm64DDC.swift, MonitorControl/Support/IntelDDC.swift, MonitorControl/Enums/Command.swift | `[{"at": "MonitorControl/Support/Arm64DDC.swift:103", "has": "IOAVServiceWriteI2C(service"}, {"at": "MonitorControl/Support/IntelDDC.swift:172", "has": "IOI2CSendRequest(connect, IOOptionBits(), &request)"}]` |  |  |  |  |  |
| Media key tap | funzionalità |  | MonitorControl app |  | Intercepts the Apple brightness, volume and mute keys through the MediaKeyTap package, routes them to the affected displays and checks the Accessibility permission it needs. | MonitorControl/Support/MediaKeyTapManager.swift | `[{"at": "MonitorControl/Support/MediaKeyTapManager.swift:183", "has": "MediaKeyTap(delegate: self, on: KeyPressMode.keyDownAndUp, for: keys, observeBuiltIn: true)"}, {"at": "MonitorControl/Support/MediaKeyTapManager.swift:218", "has": "AXIsProcessTrustedWithOptions(options)"}]` |  |  |  |  |  |
| Custom keyboard shortcuts | funzionalità |  | MonitorControl app |  | Vendored replacement of the KeyboardShortcuts package: records shortcuts, stores them in UserDefaults, registers Carbon global hot keys and dispatches brightness, contrast, volume and mute actions with key repeat. | MonitorControl/Support/KeyboardShortcutsManager.swift, MonitorControl/Support/KeyboardShortcuts.swift, MonitorControl/Extensions/KeyboardShortcuts+Extension.swift | `[{"at": "MonitorControl/Support/KeyboardShortcuts.swift:249", "has": "RegisterEventHotKey("}, {"at": "MonitorControl/Support/KeyboardShortcutsManager.swift:20", "has": "KeyboardShortcuts.onKeyDown(for: .brightnessUp)"}]` |  |  |  |  |  |
| OSD presenter | funzionalità |  | MonitorControl app |  | Shows the native brightness, contrast and volume on-screen display through the private OSD framework, or the OSDUIHelper XPC service on newer macOS. | MonitorControl/Support/OSDUtils.swift | `[{"at": "MonitorControl/Support/OSDUtils.swift:64", "has": "OSDManager.sharedManager()"}, {"at": "MonitorControl/Support/OSDUtils.swift:104", "has": "NSXPCConnection(machServiceName: \"com.apple.OSDUIHelper\", options: [])"}]` |  |  |  |  |  |
| Updater | funzionalità |  | MonitorControl app |  | Sparkle SPUStandardUpdaterController started at launch; it reads the feed URL and public EdDSA key from Info.plist and adds the beta channel when the user chose it. | MonitorControl/Support/UpdaterDelegate.swift | `[{"at": "MonitorControl/Support/AppDelegate.swift:32", "has": "SPUStandardUpdaterController(startingUpdater: false"}, {"at": "MonitorControl/Support/UpdaterDelegate.swift:8", "has": "PrefKey.isBetaChannel.rawValue"}]` |  |  |  |  |  |
| App preferences | filesystem |  | MonitorControl app | Mac | The app's UserDefaults.standard domain, holding app-wide options, per-display and per-command values and the shortcut bindings; Sparkle reads SUEnableAutomaticChecks from it. | MonitorControl/Enums/PrefKey.swift | `[{"at": "MonitorControl/main.swift:20", "has": "let prefs = UserDefaults.standard"}, {"at": "MonitorControl/Support/AppDelegate.swift:298", "has": "prefs.removePersistentDomain(forName: bundleID)"}]` |  |  |  |  |  |
| App-wide settings | entità |  | App preferences | App preferences | Keys of PrefKey above the display-specific section: first launch, build number, update channel, keyboard modes, menu layout, startup action, sync and dimming options. | store:UserDefaults/appAlreadyLaunched, store:UserDefaults/buildNumber, store:UserDefaults/SUEnableAutomaticChecks, store:UserDefaults/isBetaChannel, store:UserDefaults/keyboardBrightness, store:UserDefaults/keyboardVolume, store:UserDefaults/startupAction, store:UserDefaults/enableBrightnessSync, store:UserDefaults/menuIcon | `[{"at": "MonitorControl/Enums/PrefKey.swift:61", "has": "case startupAction"}, {"at": "MonitorControl/Enums/PrefKey.swift:85", "has": "case enableBrightnessSync"}]` |  |  |  |  |  |
| Per-display settings | entità |  | App preferences | App preferences | Keys made of a PrefKey, an optional DDC command code and the display's prefsId: current values, user overrides and DDC options of each display. | store:UserDefaults/value, store:UserDefaults/forceSw, store:UserDefaults/avoidGamma, store:UserDefaults/SwBrightness, store:UserDefaults/friendlyName, store:UserDefaults/remapDDC | `[{"at": "MonitorControl/Model/Display.swift:43", "has": "prefs.set(value, forKey: self.getKey(key: key, for: command))"}, {"at": "MonitorControl/Enums/PrefKey.swift:131", "has": "case value"}]` |  |  |  |  |  |
| Shortcut bindings | entità |  | App preferences | App preferences | JSON-encoded shortcuts stored under KeyboardShortcuts_<name> keys, kept compatible with the original package. | store:UserDefaults/KeyboardShortcuts_brightnessUp, store:UserDefaults/KeyboardShortcuts_volumeUp, store:UserDefaults/KeyboardShortcuts_mute | `[{"at": "MonitorControl/Support/KeyboardShortcuts.swift:315", "has": "UserDefaults.standard.set(string, forKey: self.userDefaultsKey(for: name))"}, {"at": "MonitorControl/Support/KeyboardShortcuts.swift:118", "has": "KeyboardShortcuts_"}]` |  |  |  |  |  |
| Mac | dispositivo | external |  |  | The Apple Mac (Intel or Apple silicon, macOS 10.14+ per target) running the app: WindowServer and CoreGraphics display APIs, private DisplayServices, CoreDisplay and OSD frameworks, IOKit, CoreAudio, TCC Accessibility and the login-item service. |  | `[{"at": "MonitorControl.xcodeproj/project.pbxproj:890", "has": "MACOSX_DEPLOYMENT_TARGET = 10.14;"}, {"at": "MonitorControl.xcodeproj/project.pbxproj:134", "has": "PrivateFrameworks/OSD.framework"}]` | MonitorControl.xcodeproj/project.pbxproj:890, MonitorControl/Support/AppDelegate.swift:322 |  |  |  |  |
| External display | dispositivo | external |  |  | A non-Apple monitor reached over USB-C, DisplayPort, HDMI, DVI or VGA that implements DDC/CI (MCCS VCP codes for brightness, contrast, volume and mute); virtual and DDC-less screens get software dimming only. |  | `[{"at": "MonitorControl/Support/Arm64DDC.swift:6", "has": "This works with DisplayPort devices"}, {"at": "README.md:87", "has": "DDC/CI protocol"}]` | MonitorControl/Support/Arm64DDC.swift:6, MonitorControl/Support/IntelDDC.swift:125 |  |  |  |  |
| Apple display | dispositivo | external |  |  | Built-in and Apple external displays, whose brightness is read and set through the private DisplayServices framework. |  | `[{"at": "MonitorControl/Model/AppleDisplay.swift:28", "has": "DisplayServicesSetBrightness(self.identifier, value)"}, {"at": "README.md:88", "has": "Apple displays and built-in displays are supported using native protocols."}]` | MonitorControl/Model/AppleDisplay.swift:28, MonitorControl/Support/DisplayManager.swift:515 |  |  |  |  |
| Keyboard | dispositivo | external |  |  | Apple or other keyboard whose media keys and custom shortcuts reach the app as system key events. |  | `[{"at": "README.md:44", "has": "standard brightness and media keys on Apple keyboards"}]` | MonitorControl/Support/MediaKeyTapManager.swift:183, MonitorControl/Support/KeyboardShortcuts.swift:289 |  |  |  |  |
| User | attore | external |  |  | The Mac user who adjusts displays from the menu or keyboard and configures the app in Settings. |  | `[{"at": "README.md:66", "has": "Use your keyboard or the sliders in the app menu"}]` | README.md:66, MonitorControl/View Controllers/Onboarding/OnboardingViewController.swift:19 |  |  |  |  |
| Developer | attore | external |  |  | The contributor who opens the project in Xcode and builds it, with SwiftLint and SwiftFormat installed. |  | `[{"at": "README.md:120", "has": "open the `MonitorControl.xcodeproj` with Xcode"}]` | README.md:120, MonitorControl.xcodeproj/project.pbxproj:543 |  |  |  |  |
| MonitorControl website | servizio o API | external |  |  | monitorcontrol.app, serving appcast2.xml for updates and the project web page. |  | `[{"at": "MonitorControl/Info.plist:36", "has": "https://monitorcontrol.app/appcast2.xml"}, {"at": "MonitorControl/View Controllers/Preferences/AboutPrefsViewController.swift:39", "has": "https://monitorcontrol.app"}]` | MonitorControl/Info.plist:36, MonitorControl/View Controllers/Preferences/AboutPrefsViewController.swift:39, MonitorControl/InternetAccessPolicy.plist:17 | provider | host of the Sparkle appcast feed and of the project home page | HTTPS feed polled by Sparkle; home page opened in the default browser |  |
| GitHub | servizio o API | external |  |  | github.com and githubusercontent.com: release assets named in the update policy, the contributors page and the four package repositories. |  | `[{"at": "MonitorControl/View Controllers/Preferences/AboutPrefsViewController.swift:45", "has": "https://github.com/MonitorControl/MonitorControl/graphs/contributors"}, {"at": "MonitorControl/InternetAccessPolicy.plist:31", "has": "github.com"}]` | MonitorControl/View Controllers/Preferences/AboutPrefsViewController.swift:45, MonitorControl/InternetAccessPolicy.plist:31, MonitorControl.xcodeproj/project.pbxproj:1063 | provider | source repository, contributors page, release downloads and host of the SwiftPM packages | links opened in the default browser; HTTPS downloads by Sparkle and by Xcode package resolution | github |
| Open Collective | servizio o API | external |  |  | opencollective.com page of the project, linked from About and from the repository funding file. |  | `[{"at": "MonitorControl/View Controllers/Preferences/AboutPrefsViewController.swift:33", "has": "https://opencollective.com/monitorcontrol/donate"}]` | MonitorControl/View Controllers/Preferences/AboutPrefsViewController.swift:33, .github/FUNDING.yml:3 | provider | donation page | URL opened in the default browser |  |

## 4. Flows

### Step external display brightness with Apple media keys

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Keyboard, Media key tap, Display manager, DDC/CI engine, External display, OSD presenter, Mac, Per-display settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | Keyboard | brightness up or down media key |

**Effects**

| node | what |
| --- | --- |
| External display | the monitor backlight changes |
| Mac | the native brightness OSD appears |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Keyboard | brightness key press | attiva | README.md:44 | standard brightness and media keys on Apple keyboards |
| 2 | Keyboard | Media key tap | media key event | attiva | MonitorControl/Support/MediaKeyTapManager.swift:183 | MediaKeyTap(delegate: self |
| 3 | Media key tap | Display manager | step brightness up or down on each affected display | chiama | MonitorControl/Support/MediaKeyTapManager.swift:121 | display.stepBrightness(isUp: mediaKey == .brightnessUp |
| 4 | Display manager | DDC/CI engine | VCP brightness code and value | chiama | MonitorControl/Model/OtherDisplay.swift:413 | Arm64DDC.write(service: self.arm64avService, command: controlCode, value: value) |
| 5 | DDC/CI engine | External display | DDC/CI set-VCP packet over I2C | scrive | MonitorControl/Support/Arm64DDC.swift:103 | IOAVServiceWriteI2C(service |
| 6 | Display manager | OSD presenter | brightness level to show | chiama | MonitorControl/Model/OtherDisplay.swift:321 | OSDUtils.showOsd(displayID: self.identifier, command: .brightness, value: osdValue |
| 7 | OSD presenter | Mac | OSD image and filled chiclets | chiama | MonitorControl/Support/OSDUtils.swift:38 | manager.showImage(osdImage.rawValue |
| 8 | Display manager | Per-display settings | new value of the display and command | scrive | MonitorControl/Model/OtherDisplay.swift:355 | self.savePref(value, for: .brightness) |

### Set brightness, contrast or volume with menu sliders

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Menu bar menu, Display manager, DDC/CI engine, External display, Apple display, Per-display settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Menu bar menu | brightness, contrast or volume slider of a display |

**Effects**

| node | what |
| --- | --- |
| External display | the monitor applies the new value |
| Apple display | the Apple display brightness changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Menu bar menu | slider drag | attiva | MonitorControl/Support/SliderHandler.swift:215 | action: #selector(SliderHandler.valueChanged) |
| 2 | Menu bar menu | Display manager | slider value for the display | chiama | MonitorControl/Support/SliderHandler.swift:293 | otherDisplay.setBrightness(value) |
| 3 | Display manager | DDC/CI engine | VCP code and converted value | chiama | MonitorControl/Model/OtherDisplay.swift:416 | self.ddc?.write(command: controlCode, value: value, errorRecoveryWaitTime: 2000) |
| 4 | DDC/CI engine | External display | DDC/CI packet on the framebuffer I2C bus | scrive | MonitorControl/Support/IntelDDC.swift:172 | IOI2CSendRequest(connect, IOOptionBits(), &request) |
| 5 | Display manager | Apple display | brightness 0 to 1 | scrive | MonitorControl/Model/AppleDisplay.swift:28 | DisplayServicesSetBrightness(self.identifier, value) |
| 6 | Menu bar menu | Per-display settings | slider value per command | scrive | MonitorControl/Support/SliderHandler.swift:303 | otherDisplay.savePref(value, for: self.command) |

### Change external display volume and mute with media keys

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Keyboard, Media key tap, Mac, Display manager, DDC/CI engine, External display, OSD presenter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | Keyboard | volume up, volume down or mute key |

**Effects**

| node | what |
| --- | --- |
| External display | the monitor speakers change volume or mute |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Keyboard | Media key tap | volume or mute key event | attiva | MonitorControl/Support/MediaKeyTapManager.swift:183 | observeBuiltIn: true |
| 2 | Mac | Media key tap | default audio output device | legge | MonitorControl/Support/MediaKeyTapManager.swift:170 | app.coreAudio.defaultOutputDevice |
| 3 | Media key tap | Display manager | step volume or toggle mute on the affected displays | chiama | MonitorControl/Support/MediaKeyTapManager.swift:95 | display.stepVolume(isUp: mediaKey == .volumeUp |
| 4 | Display manager | DDC/CI engine | speaker volume and mute VCP values | chiama | MonitorControl/Model/OtherDisplay.swift:188 | self.writeDDCValues(command: .audioSpeakerVolume |
| 5 | DDC/CI engine | External display | DDC/CI set-VCP packet | scrive | MonitorControl/Support/Arm64DDC.swift:103 | IOAVServiceWriteI2C(service |
| 6 | Display manager | OSD presenter | volume level to show | chiama | MonitorControl/Model/OtherDisplay.swift:192 | OSDUtils.showOsd(displayID: self.identifier, command: .audioSpeakerVolume |

### Record and use custom keyboard shortcuts

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati, hardware |
| nodes | User, Keyboard settings pane, Custom keyboard shortcuts, Shortcut bindings, Mac, Keyboard, Display manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Keyboard settings pane | shortcut recorder field |
| evento hardware | Keyboard | registered global hot key |

**Effects**

| node | what |
| --- | --- |
| Shortcut bindings | the shortcut is stored |
| Display manager | the matching display value is stepped |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Keyboard settings pane | key combination typed in a recorder | attiva | MonitorControl/View Controllers/Preferences/KeyboardPrefsViewController.swift:119 | let customBrightnessUpRecorder |
| 2 | Keyboard settings pane | Custom keyboard shortcuts | recorded shortcut | chiama | MonitorControl/View Controllers/Preferences/KeyboardPrefsViewController.swift:119 | KeyboardShortcuts.RecorderCocoa(for: .brightnessUp) |
| 3 | Custom keyboard shortcuts | Shortcut bindings | JSON-encoded shortcut | scrive | MonitorControl/Support/KeyboardShortcuts.swift:315 | UserDefaults.standard.set(string, forKey: self.userDefaultsKey(for: name)) |
| 4 | Shortcut bindings | Custom keyboard shortcuts | stored shortcut | legge | MonitorControl/Support/KeyboardShortcuts.swift:183 | UserDefaults.standard.string(forKey: userDefaultsKey(for: name)) |
| 5 | Custom keyboard shortcuts | Mac | Carbon global hot key registration | chiama | MonitorControl/Support/KeyboardShortcuts.swift:249 | RegisterEventHotKey( |
| 6 | Keyboard | Custom keyboard shortcuts | hot key pressed and released events | attiva | MonitorControl/Support/KeyboardShortcuts.swift:289 | InstallEventHandler(dispatcher, shortcutsEventHandler |
| 7 | Custom keyboard shortcuts | Display manager | step brightness, contrast, volume or mute | chiama | MonitorControl/Support/KeyboardShortcutsManager.swift:152 | display.stepBrightness(isUp: isUp |

### Detect displays and apply the startup action

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, hardware |
| nodes | Mac, App lifecycle, Display manager, DDC/CI engine, External display, App-wide settings, Per-display settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Mac | the app is launched |
| evento del sistema operativo | Mac | display reconfiguration callback |

**Effects**

| node | what |
| --- | --- |
| Display manager | displays are classified and their current values are known or restored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mac | App lifecycle | launch and display reconfiguration events | attiva | MonitorControl/Support/AppDelegate.swift:66 | CGDisplayRegisterReconfigurationCallback |
| 2 | App lifecycle | Display manager | configure displays | chiama | MonitorControl/Support/AppDelegate.swift:160 | DisplayManager.shared.configureDisplays() |
| 3 | Mac | Display manager | online display IDs | legge | MonitorControl/Support/DisplayManager.swift:167 | CGGetOnlineDisplayList(16, &onlineDisplayIDs, &displayCount) |
| 4 | App-wide settings | App lifecycle | startupAction (do nothing, write or read) | legge | MonitorControl/Support/AppDelegate.swift:163 | prefs.integer(forKey: PrefKey.startupAction.rawValue) |
| 5 | Display manager | DDC/CI engine | read current and max value per DDC command | chiama | MonitorControl/Model/OtherDisplay.swift:108 | self.readDDCValues(for: command, tries: UInt(self.pollingCount), minReplyDelay: delay) |
| 6 | Mac | DDC/CI engine | IOAVService entries of the I/O Registry matched to displays | legge | MonitorControl/Support/Arm64DDC.swift:235 | IORegistryGetRootEntry(kIOMasterPortDefault) |
| 7 | External display | DDC/CI engine | DDC/CI get-VCP reply | legge | MonitorControl/Support/Arm64DDC.swift:107 | IOAVServiceReadI2C(service |
| 8 | Per-display settings | Display manager | saved value of each display and command | legge | MonitorControl/Model/Display.swift:47 | prefs.float(forKey: self.getKey(key: key, for: command)) |

### Restore displays after sleep and wake

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, hardware |
| nodes | Mac, App lifecycle, Display manager, Per-display settings, DDC/CI engine, External display |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Mac | screens did wake or system did wake notification |

**Effects**

| node | what |
| --- | --- |
| External display | the saved values are written back |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mac | App lifecycle | wake notification | attiva | MonitorControl/Support/AppDelegate.swift:196 | NSWorkspace.didWakeNotification |
| 2 | App lifecycle | Display manager | restore other displays when the startup action is write | chiama | MonitorControl/Support/AppDelegate.swift:242 | DisplayManager.shared.restoreOtherDisplays() |
| 3 | Per-display settings | Display manager | saved DDC value | legge | MonitorControl/Model/OtherDisplay.swift:74 | func getDDCValueFromPrefs(_ command: Command) -> UInt16 { |
| 4 | Display manager | DDC/CI engine | restored value | chiama | MonitorControl/Model/OtherDisplay.swift:82 | self.writeDDCValues(command: command, value: restoreValue) |
| 5 | DDC/CI engine | External display | DDC/CI set-VCP packet | scrive | MonitorControl/Support/IntelDDC.swift:172 | IOI2CSendRequest( |

### Synchronize brightness from Apple displays

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | App lifecycle, Apple display, Display manager, App-wide settings, DDC/CI engine, External display, Menu bar menu |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | App lifecycle | refresh job rescheduled every 0.1 s after a change, 1 s otherwise |

**Effects**

| node | what |
| --- | --- |
| External display | follows ambient-light and Touch Bar changes of the Apple display |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App lifecycle | Display manager | refresh brightness of every display | chiama | MonitorControl/Support/AppDelegate.swift:262 | let delta = display.refreshBrightness() |
| 2 | Apple display | Display manager | current brightness from DisplayServices | legge | MonitorControl/Model/AppleDisplay.swift:19 | DisplayServicesGetBrightness(self.identifier, &brightness) |
| 3 | App-wide settings | App lifecycle | enableBrightnessSync | legge | MonitorControl/Support/AppDelegate.swift:265 | PrefKey.enableBrightnessSync.rawValue |
| 4 | Display manager | DDC/CI engine | target display brightness plus the delta | chiama | MonitorControl/Model/OtherDisplay.swift:347 | self.writeDDCValues(command: .brightness |
| 5 | DDC/CI engine | External display | DDC/CI set-VCP packet | scrive | MonitorControl/Support/Arm64DDC.swift:103 | IOAVServiceWriteI2C(service |
| 6 | App lifecycle | Menu bar menu | new slider value of the target display | scrive | MonitorControl/Support/AppDelegate.swift:271 | slider.setValue(newValue, displayID: targetDisplay.identifier) |

### Dim displays in software with gamma tables or shades

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Display manager, Software dimming, Mac, Per-display settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Display manager | brightness below the combined switching point, or a software-only display |

**Effects**

| node | what |
| --- | --- |
| Mac | the display gamma table or a shade window darkens the image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Display manager | Software dimming | software part of the combined brightness | chiama | MonitorControl/Model/OtherDisplay.swift:349 | _ = self.setSwBrightness(brightnessSwValue) |
| 2 | Mac | Software dimming | default gamma transfer table | legge | MonitorControl/Model/Display.swift:194 | CGGetDisplayTransferByTable(self.identifier, 256 |
| 3 | Per-display settings | Software dimming | avoidGamma choice | legge | MonitorControl/Model/Display.swift:231 | self.readPrefAsBool(key: .avoidGamma) |
| 4 | Software dimming | Mac | scaled gamma table | scrive | MonitorControl/Model/Display.swift:237 | CGSetDisplayTransferByTable(self.identifier |
| 5 | Software dimming | Per-display settings | SwBrightness value | scrive | MonitorControl/Model/Display.swift:215 | self.savePref(brightnessValue, key: .SwBrightness) |

### Check for app updates with Sparkle

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | App lifecycle, Updater, User, About settings pane, Menu bar menu, Main settings pane, App-wide settings, MonitorControl website, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App lifecycle | the updater starts with the app |
| controllo dell'interfaccia | About settings pane | Check for Updates button |
| controllo dell'interfaccia | Menu bar menu | Check for updates menu item |

**Effects**

| node | what |
| --- | --- |
| Updater | Sparkle offers, downloads and installs a newer signed release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App lifecycle | Updater | start of the scheduled update checks | attiva | MonitorControl/Support/AppDelegate.swift:69 | self.updaterController.startUpdater() |
| 2 | User | About settings pane | Check for Updates click | attiva | MonitorControl/View Controllers/Preferences/AboutPrefsViewController.swift:28 | @IBAction func checkForUpdates(sender: NSButton) { |
| 3 | About settings pane | Updater | manual update check | chiama | MonitorControl/View Controllers/Preferences/AboutPrefsViewController.swift:29 | app.updaterController.checkForUpdates(sender) |
| 4 | Menu bar menu | Updater | manual update check | chiama | MonitorControl/Support/MenuHandler.swift:287 | #selector(app.updaterController.checkForUpdates(_:)) |
| 5 | Main settings pane | App-wide settings | SUEnableAutomaticChecks | scrive | MonitorControl/View Controllers/Preferences/MainPrefsViewController.swift:85 | prefs.set(true, forKey: PrefKey.SUEnableAutomaticChecks.rawValue) |
| 6 | App-wide settings | Updater | beta channel choice | legge | MonitorControl/Support/UpdaterDelegate.swift:8 | prefs.bool(forKey: PrefKey.isBetaChannel.rawValue) |
| 7 | Updater | MonitorControl website | HTTPS GET of appcast2.xml | chiama | MonitorControl/Info.plist:36 | https://monitorcontrol.app/appcast2.xml |
| 8 | Updater | GitHub | download of the release archive | chiama | MonitorControl/InternetAccessPolicy.plist:31 | github.com |

### Start MonitorControl at login

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | User, Onboarding window, Main settings pane, App lifecycle, Mac, Login helper, MonitorControl app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Onboarding window | start at login checkbox |
| controllo dell'interfaccia | Main settings pane | start at login checkbox |
| evento del sistema operativo | Mac | the user logs in |

**Effects**

| node | what |
| --- | --- |
| MonitorControl app | the app runs after login |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Onboarding window | start at login toggle | attiva | MonitorControl/View Controllers/Onboarding/OnboardingViewController.swift:15 | @IBAction func toggleStartAtLoginTouched(_ sender: NSButton) { |
| 2 | Onboarding window | App lifecycle | enabled or disabled | chiama | MonitorControl/View Controllers/Onboarding/OnboardingViewController.swift:16 | app.setStartAtLogin(enabled: sender.state == .on) |
| 3 | Main settings pane | App lifecycle | enabled or disabled | chiama | MonitorControl/View Controllers/Preferences/MainPrefsViewController.swift:75 | app.setStartAtLogin(enabled: true) |
| 4 | App lifecycle | Mac | login item for the helper bundle identifier | chiama | MonitorControl/Support/AppDelegate.swift:322 | SMLoginItemSetEnabled(identifier, enabled) |
| 5 | Mac | Login helper | start of the login item from Contents/Library/LoginItems | attiva | MonitorControl.xcodeproj/project.pbxproj:67 | dstPath = Contents/Library/LoginItems; |
| 6 | Login helper | MonitorControl app | launch of the enclosing app bundle when it is not running | attiva | MonitorControlHelper/main.swift:16 | NSWorkspace.shared.launchApplication(path) |

### Grant Accessibility permission for media keys

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | App-wide settings, App lifecycle, Onboarding window, User, Media key tap, Mac |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App lifecycle | first launch |
| controllo dell'interfaccia | Onboarding window | permissions button |

**Effects**

| node | what |
| --- | --- |
| Mac | the system Accessibility prompt is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App-wide settings | App lifecycle | appAlreadyLaunched | legge | MonitorControl/Support/AppDelegate.swift:58 | prefs.bool(forKey: PrefKey.appAlreadyLaunched.rawValue) |
| 2 | App lifecycle | Onboarding window | first-launch onboarding | attiva | MonitorControl/Support/AppDelegate.swift:59 | self.showOnboardingWindow() |
| 3 | User | Onboarding window | permissions button click | attiva | MonitorControl/View Controllers/Onboarding/OnboardingViewController.swift:19 | askForPermissionsButtonTouched |
| 4 | Onboarding window | App lifecycle | permission check on first ask | chiama | MonitorControl/View Controllers/Onboarding/OnboardingViewController.swift:20 | app.checkPermissions(firstAsk: true) |
| 5 | App lifecycle | Media key tap | acquire privileges when media keys are enabled | chiama | MonitorControl/Support/AppDelegate.swift:186 | MediaKeyTapManager.acquirePrivileges(firstAsk: firstAsk) |
| 6 | Media key tap | Mac | Accessibility trust check with prompt | chiama | MonitorControl/Support/MediaKeyTapManager.swift:218 | AXIsProcessTrustedWithOptions(options) |

### Reset all settings

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Main settings pane, App lifecycle, Display manager, App preferences |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main settings pane | Reset settings button confirmed in a sheet |

**Effects**

| node | what |
| --- | --- |
| App preferences | the whole defaults domain is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Main settings pane | reset click and Yes in the alert | attiva | MonitorControl/View Controllers/Preferences/MainPrefsViewController.swift:160 | @IBAction func resetPrefsClicked(_: NSButton) { |
| 2 | Main settings pane | App lifecycle | settings reset | chiama | MonitorControl/View Controllers/Preferences/MainPrefsViewController.swift:151 | app.settingsReset() |
| 3 | App lifecycle | Display manager | reset of software brightness on all displays | chiama | MonitorControl/Support/AppDelegate.swift:295 | DisplayManager.shared.resetSwBrightnessForAllDisplays(async: false) |
| 4 | App lifecycle | App preferences | removal of the app defaults domain | scrive | MonitorControl/Support/AppDelegate.swift:298 | prefs.removePersistentDomain(forName: bundleID) |

### Edit per-display options

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Displays settings pane, Per-display settings, Display manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Displays settings pane | per-display switch, popup or text field |

**Effects**

| node | what |
| --- | --- |
| Display manager | the display uses the new option |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Display manager | Displays settings pane | list of detected displays | legge | MonitorControl/View Controllers/Preferences/DisplaysPrefsViewController.swift:49 | DisplayManager.shared.getAllDisplays() |
| 2 | User | Displays settings pane | option change such as friendly name | attiva | MonitorControl/View Controllers/Preferences/DisplaysPrefsCellView.swift:162 | @IBAction func friendlyNameValueChanged(_ sender: NSTextFieldCell) { |
| 3 | Displays settings pane | Per-display settings | forceSw and other per-display options | scrive | MonitorControl/View Controllers/Preferences/DisplaysPrefsCellView.swift:146 | display.savePref(true, key: .forceSw) |
| 4 | Per-display settings | Display manager | forceSw choice | legge | MonitorControl/Model/OtherDisplay.swift:262 | PrefKey.forceSw.rawValue + self.prefsId |

### Mirror displays with Command and brightness down

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Keyboard, Media key tap, Display manager, Mac |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | Keyboard | Command + brightness down |

**Effects**

| node | what |
| --- | --- |
| Mac | online displays mirror the main display, or mirroring stops |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Keyboard | Media key tap | Command + brightness down | attiva | MonitorControl/Support/MediaKeyTapManager.swift:20 | mediaKey == .brightnessDown |
| 2 | Media key tap | Display manager | engage mirror | chiama | MonitorControl/Support/MediaKeyTapManager.swift:20 | DisplayManager.engageMirror() |
| 3 | Display manager | Mac | display mirror configuration | scrive | MonitorControl/Support/DisplayManager.swift:491 | CGConfigureDisplayMirrorOfDisplay(displayConfigRef, onlineDisplayID, mainDisplayId) |

### Run format, lint and version scripts in Xcode builds

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Xcode project and build scripts, MonitorControl app, Login helper |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | build of the MonitorControl scheme in Xcode or xcodebuild |

**Effects**

| node | what |
| --- | --- |
| MonitorControl app | Swift sources reformatted in place and lint warnings |
| Login helper | both tracked Info.plist files rewritten with the new build number; CFBundleShortVersionString rewritten with its unchanged $(MARKETING_VERSION) text |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Xcode project and build scripts | scheme build with implicit dependencies | attiva | MonitorControl.xcodeproj/xcshareddata/xcschemes/MonitorControl.xcscheme:5 | <BuildAction |
| 2 | Xcode project and build scripts | MonitorControl app | sources rewritten by swiftformat . and checked by swiftlint; CFBundleVersion of MonitorControl/Info.plist incremented | scrive | MonitorControl.xcodeproj/project.pbxproj:543 | swiftformat . |
| 3 | Xcode project and build scripts | Login helper | CFBundleVersion incremented and CFBundleShortVersionString copied from the main Info.plist into the helper Info.plist | scrive | MonitorControl.xcodeproj/project.pbxproj:562 | Set :CFBundleVersion ${new_build_number} |
| 4 | MonitorControl app | Login helper | CFBundleShortVersionString entry, the same $(MARKETING_VERSION) text in both Info.plist files; each target resolves its own MARKETING_VERSION (4.4.0 app, 4.1.0 helper) | stessa informazione | MonitorControl.xcodeproj/project.pbxproj:581 | Print CFBundleShortVersionString |

### Open project links from the About pane

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, About settings pane, Open Collective, MonitorControl website, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | About settings pane | Donate, Website and Contributors buttons |

**Effects**

| node | what |
| --- | --- |
| About settings pane | the page opens in the default browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | About settings pane | button click | attiva | MonitorControl/View Controllers/Preferences/AboutPrefsViewController.swift:32 | @IBAction func openDonate(_: NSButton) { |
| 2 | About settings pane | Open Collective | donation URL | chiama | MonitorControl/View Controllers/Preferences/AboutPrefsViewController.swift:33 | https://opencollective.com/monitorcontrol/donate |
| 3 | About settings pane | MonitorControl website | home page URL | chiama | MonitorControl/View Controllers/Preferences/AboutPrefsViewController.swift:39 | https://monitorcontrol.app |
| 4 | About settings pane | GitHub | contributors page URL | chiama | MonitorControl/View Controllers/Preferences/AboutPrefsViewController.swift:45 | graphs/contributors |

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
| xcode-target | . | MonitorControl.xcodeproj/project.pbxproj |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | build | start | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MonitorControl | desktop | . | xcode | MonitorControl.xcodeproj/project.pbxproj | MonitorControl.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | swift, objective-c, xml, json, markdown | `[{"tool": "swift", "version": "5.5", "declared_in": "MonitorControl.xcodeproj/project.pbxproj:897"}, {"tool": "xcode", "version": "13.0 (compatibilityVersion)", "declared_in": "MonitorControl.xcodeproj/project.pbxproj:451"}, {"tool": "macos", "version": "10.14", "declared_in": "MonitorControl.xcodeproj/project.pbxproj:890"}]` | swift, appkit, cocoa, iokit, coregraphics, coredisplay, displayservices, osd-framework, servicemanagement, carbon-hitoolbox, applicationservices, oslog, xcode, swiftpm, sparkle, mediakeytap, simplycoreaudio, settings, swiftlint, swiftformat, bartycrouch, macos | `{"command": "xcodebuild -project MonitorControl.xcodeproj -scheme MonitorControl build", "declared_in": "MonitorControl.xcodeproj/xcshareddata/xcschemes/MonitorControl.xcscheme:5", "source": "convention"}` |  |  | yes | macOS menu bar app in Swift and AppKit that controls the brightness, volume and contrast of external displays over DDC/CI and of Apple displays. |
| MonitorControlHelper | worker | . | xcode | MonitorControl.xcodeproj/project.pbxproj |  | swift, xml | `[{"tool": "swift", "version": "5.5", "declared_in": "MonitorControl.xcodeproj/project.pbxproj:969"}, {"tool": "macos", "version": "10.14", "declared_in": "MonitorControl.xcodeproj/project.pbxproj:964"}]` | swift, appkit, cocoa, xcode, macos |  |  |  | yes | Login item helper embedded in the app: macOS starts it at login, it launches MonitorControl and quits. |

## 7. Edges between modules

| kind | from | to | what | at |
| --- | --- | --- | --- | --- |
| embeds | MonitorControl | MonitorControlHelper | the [Login] Copy Helper to start at Login copy-files phase copies MonitorControlHelper.app into Contents/Library/LoginItems; no PBXTargetDependency exists, the scheme builds it through buildImplicitDependencies | MonitorControl.xcodeproj/project.pbxproj:58 |
| launches | MonitorControl | MonitorControlHelper | SMLoginItemSetEnabled registers the helper as login item; the helper then launches the main app (MonitorControlHelper/main.swift:16) | MonitorControl/Support/AppDelegate.swift:322 |

## 8. External services and projects

| name | type | declared_in | url | used_by | registry |
| --- | --- | --- | --- | --- | --- |
| MonitorControl website | servizio o API | MonitorControl/Info.plist:36, MonitorControl/InternetAccessPolicy.plist:17 | https://monitorcontrol.app/appcast2.xml | MonitorControl/Support/AppDelegate.swift:69, MonitorControl/UI/Base.lproj/Main.storyboard:2057 |  |
| GitHub | servizio o API | MonitorControl/InternetAccessPolicy.plist:31, MonitorControl/InternetAccessPolicy.plist:45, MonitorControl.xcodeproj/project.pbxproj:1063 | https://github.com/MonitorControl/MonitorControl | MonitorControl/UI/Base.lproj/Main.storyboard:2031, MonitorControl.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved | github |
| Open Collective | servizio o API | .github/FUNDING.yml:3 | https://opencollective.com/monitorcontrol/donate | MonitorControl/UI/Base.lproj/Main.storyboard:2042 |  |

## 9. Entry points

### main

| kind | module | symbol | at |
| --- | --- | --- | --- |
| NSApplication run with AppDelegate (LSUIElement agent) | MonitorControl | MonitorControl/Support/AppDelegate.swift::AppDelegate.applicationDidFinishLaunching | MonitorControl/main.swift:35 |
| NSApplication run, background-only login item | MonitorControlHelper | MonitorControlHelper/main.swift::AppDelegate.applicationDidFinishLaunching | MonitorControlHelper/main.swift:26 |

### screen

| name | module | symbol | at | controller |
| --- | --- | --- | --- | --- |
| Menu bar menu | MonitorControl | MonitorControl/Support/MenuHandler.swift::MenuHandler | MonitorControl/Support/AppDelegate.swift:14 |  |
| Settings window | MonitorControl | MonitorControl/Support/AppDelegate.swift::AppDelegate.prefsClicked | MonitorControl/Support/AppDelegate.swift:42 |  |
| Main settings pane | MonitorControl |  | MonitorControl/UI/Base.lproj/Main.storyboard:13 | MainPrefsViewController |
| Menu & Sliders settings pane | MonitorControl |  | MonitorControl/UI/Base.lproj/Main.storyboard:317 | MenuslidersPrefsViewController |
| Keyboard settings pane | MonitorControl |  | MonitorControl/UI/Base.lproj/Main.storyboard:710 | KeyboardPrefsViewController |
| Displays settings pane | MonitorControl |  | MonitorControl/UI/Base.lproj/Main.storyboard:1210 | DisplaysPrefsViewController |
| About settings pane | MonitorControl |  | MonitorControl/UI/Base.lproj/Main.storyboard:1967 | AboutPrefsViewController |
| Onboarding window | MonitorControl |  | MonitorControl/UI/Base.lproj/Main.storyboard:2078 | OnboardingViewController |

### action

| module | label | in | at | handler | action |
| --- | --- | --- | --- | --- | --- |
| MonitorControl | brightness, contrast or volume slider | MonitorControl/Support/MenuHandler.swift | MonitorControl/Support/SliderHandler.swift:215 | MonitorControl/Support/SliderHandler.swift::SliderHandler.valueChanged |  |
| MonitorControl | Settings… | MonitorControl/Support/MenuHandler.swift | MonitorControl/Support/MenuHandler.swift:286 | MonitorControl/Support/AppDelegate.swift::AppDelegate.prefsClicked |  |
| MonitorControl | Check for updates… | MonitorControl/Support/MenuHandler.swift | MonitorControl/Support/MenuHandler.swift:287 |  | SPUStandardUpdaterController.checkForUpdates |
| MonitorControl | Quit | MonitorControl/Support/MenuHandler.swift | MonitorControl/Support/MenuHandler.swift:290 | MonitorControl/Support/AppDelegate.swift::AppDelegate.quitClicked |  |
| MonitorControl | Start at login | MonitorControl/UI/Base.lproj/Main.storyboard | MonitorControl/UI/Base.lproj/Main.storyboard:256 | MonitorControl/Support/AppDelegate.swift::AppDelegate.setStartAtLogin | MainPrefsViewController.startAtLoginClicked |
| MonitorControl | Automatically check for updates | MonitorControl/UI/Base.lproj/Main.storyboard | MonitorControl/UI/Base.lproj/Main.storyboard:269 |  | MainPrefsViewController.automaticUpdateCheck |
| MonitorControl | Reset settings | MonitorControl/UI/Base.lproj/Main.storyboard | MonitorControl/UI/Base.lproj/Main.storyboard:282 | MonitorControl/Support/AppDelegate.swift::AppDelegate.settingsReset | MainPrefsViewController.resetPrefsClicked |
| MonitorControl | menu icon popup | MonitorControl/UI/Base.lproj/Main.storyboard | MonitorControl/UI/Base.lproj/Main.storyboard:377 | MonitorControl/Support/AppDelegate.swift::AppDelegate.updateMenusAndKeys | MenuslidersPrefsViewController.icon |
| MonitorControl | keyboard brightness popup | MonitorControl/UI/Base.lproj/Main.storyboard | MonitorControl/UI/Base.lproj/Main.storyboard:769 | MonitorControl/Support/AppDelegate.swift::AppDelegate.updateMenusAndKeys | KeyboardPrefsViewController.keyboardBrightness |
| MonitorControl | keyboard volume popup | MonitorControl/UI/Base.lproj/Main.storyboard | MonitorControl/UI/Base.lproj/Main.storyboard:1016 | MonitorControl/Support/AppDelegate.swift::AppDelegate.updateMenusAndKeys | KeyboardPrefsViewController.keyboardVolume |
| MonitorControl | Check for Updates | MonitorControl/UI/Base.lproj/Main.storyboard | MonitorControl/UI/Base.lproj/Main.storyboard:2019 |  | AboutPrefsViewController.checkForUpdates(sender:) |
| MonitorControl | Special thanks to our contributors! | MonitorControl/UI/Base.lproj/Main.storyboard | MonitorControl/UI/Base.lproj/Main.storyboard:2031 |  | AboutPrefsViewController.openContributorsPage |
| MonitorControl | Donate | MonitorControl/UI/Base.lproj/Main.storyboard | MonitorControl/UI/Base.lproj/Main.storyboard:2042 |  | AboutPrefsViewController.openDonate |
| MonitorControl | https://monitorcontrol.app | MonitorControl/UI/Base.lproj/Main.storyboard | MonitorControl/UI/Base.lproj/Main.storyboard:2057 |  | AboutPrefsViewController.openWebPage |
| MonitorControl | Start MonitorControl at Login | MonitorControl/UI/Base.lproj/Main.storyboard | MonitorControl/UI/Base.lproj/Main.storyboard:2162 | MonitorControl/Support/AppDelegate.swift::AppDelegate.setStartAtLogin | OnboardingViewController.toggleStartAtLoginTouched |
| MonitorControl | Open System Settings… | MonitorControl/UI/Base.lproj/Main.storyboard | MonitorControl/UI/Base.lproj/Main.storyboard:2246 | MonitorControl/Support/AppDelegate.swift::AppDelegate.checkPermissions | OnboardingViewController.askForPermissionsButtonTouched |
| MonitorControl | Start using MonitorControl | MonitorControl/UI/Base.lproj/Main.storyboard | MonitorControl/UI/Base.lproj/Main.storyboard:2260 |  | OnboardingViewController.closeButtonTouched |

### event

| kind | module | at | handler | actions |
| --- | --- | --- | --- | --- |
| MediaKeyTap media key event tap | MonitorControl | MonitorControl/Support/MediaKeyTapManager.swift:183 | MonitorControl/Support/MediaKeyTapManager.swift::MediaKeyTapManager.handle |  |
| Carbon global hot key handler | MonitorControl | MonitorControl/Support/KeyboardShortcuts.swift:289 | MonitorControl/Support/KeyboardShortcutsManager.swift::KeyboardShortcutsManager.brightness | brightnessUp, brightnessDown, contrastUp, contrastDown, volumeUp, volumeDown, mute |
| CoreGraphics display reconfiguration callback | MonitorControl | MonitorControl/Support/AppDelegate.swift:66 | MonitorControl/Support/AppDelegate.swift::AppDelegate.displayReconfigured |  |
| ColorSync display profile change (distributed notification) | MonitorControl | MonitorControl/Support/AppDelegate.swift:192 | MonitorControl/Support/AppDelegate.swift::AppDelegate.displayReconfigured |  |
| default audio output device changed (SimplyCoreAudio) | MonitorControl | MonitorControl/Support/AppDelegate.swift:191 | MonitorControl/Support/AppDelegate.swift::AppDelegate.audioDeviceChanged |  |
| NSWorkspace screensDidSleep / willSleep | MonitorControl | MonitorControl/Support/AppDelegate.swift:193 | MonitorControl/Support/AppDelegate.swift::AppDelegate.sleepNotification |  |
| NSWorkspace screensDidWake / didWake | MonitorControl | MonitorControl/Support/AppDelegate.swift:194 | MonitorControl/Support/AppDelegate.swift::AppDelegate.wakeNotification |  |
| accessibility API change (distributed notification) | MonitorControl | MonitorControl/Support/AppDelegate.swift:197 |  |  |
| NSMenuDelegate menuWillOpen | MonitorControl | MonitorControl/Support/MenuHandler.swift:22 | MonitorControl/Support/MenuHandler.swift::MenuHandler.menuWillOpen |  |

### scheduled

| module | what | every | at | handler |
| --- | --- | --- | --- | --- |
| MonitorControl | refreshes brightness of every display and syncs the delta to the others when enableBrightnessSync is on | 0.1s after a change, else 1s | MonitorControl/Support/AppDelegate.swift:278 | MonitorControl/Support/AppDelegate.swift::AppDelegate.job |
| MonitorControl | Sparkle scheduled update checks when SUEnableAutomaticChecks is on | Sparkle schedule | MonitorControl/Support/AppDelegate.swift:69 |  |

### build_phase

| name | module | what | at |
| --- | --- | --- | --- |
| [Format] Run SwiftFormat | MonitorControl | runs swiftformat . on the project folder if installed, rewriting sources during the build | MonitorControl.xcodeproj/project.pbxproj:543 |
| [Lint] Run SwiftLint | MonitorControl | runs swiftlint if installed | MonitorControl.xcodeproj/project.pbxproj:615 |
| [Localization] Run BartyCrouch | MonitorControl | prints Skipping bartycrouch; the update and lint commands are commented out | MonitorControl.xcodeproj/project.pbxproj:600 |
| [Login] Copy Helper to start at Login | MonitorControl | copies MonitorControlHelper.app into Contents/Library/LoginItems | MonitorControl.xcodeproj/project.pbxproj:64 |
| Increase Build Number | MonitorControlHelper | when project files are newer than the helper Info.plist, increments CFBundleVersion with PlistBuddy in both MonitorControl/Info.plist and MonitorControlHelper/Info.plist, rewriting tracked files | MonitorControl.xcodeproj/project.pbxproj:562 |
| Sync Version Numbers | MonitorControlHelper | copies CFBundleShortVersionString from MonitorControl/Info.plist into MonitorControlHelper/Info.plist with PlistBuddy | MonitorControl.xcodeproj/project.pbxproj:581 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller | url |
| --- | --- | --- | --- |
| MonitorControl website | Sparkle SPUStandardUpdaterController scheduled checks of the appcast set by SUFeedURL in MonitorControl/Info.plist:36, signatures verified with SUPublicEDKey | MonitorControl/Support/AppDelegate.swift:69 | https://monitorcontrol.app/appcast2.xml |
| MonitorControl website | manual Check for updates from the menu | MonitorControl/Support/MenuHandler.swift:287 | https://monitorcontrol.app/appcast2.xml |
| GitHub | update downloads from github.com and githubusercontent.com declared with purpose SoftwareUpdatePurpose; the transfer happens inside Sparkle | MonitorControl/InternetAccessPolicy.plist:31 | https://github.com |
| GitHub | AboutPrefsViewController.openContributorsPage opens the page in the default browser | MonitorControl/UI/Base.lproj/Main.storyboard:2031 | https://github.com/MonitorControl/MonitorControl/graphs/contributors |
| Open Collective | AboutPrefsViewController.openDonate opens the page in the default browser | MonitorControl/UI/Base.lproj/Main.storyboard:2042 | https://opencollective.com/monitorcontrol/donate |
| MonitorControl website | AboutPrefsViewController.openWebPage opens the page in the default browser | MonitorControl/UI/Base.lproj/Main.storyboard:2057 | https://monitorcontrol.app |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| userdefaults/app_settings | macOS UserDefaults.standard keys named by PrefKey raw values above the display section (appAlreadyLaunched, buildNumber, SUEnableAutomaticChecks, isBetaChannel, menuIcon, menuItemStyle, keyboardBrightness, keyboardVolume, startupAction, enableBrightnessSync, multiSliders and others) | MonitorControl/Enums/PrefKey.swift:4, MonitorControl/main.swift:20 | entità | MonitorControl/Support/AppDelegate.swift::AppDelegate.setDefaultPrefs, MonitorControl/Support/AppDelegate.swift::AppDelegate.setPrefsBuildNumber | MonitorControl/Support/AppDelegate.swift::AppDelegate.configure, MonitorControl/Support/UpdaterDelegate.swift::UpdaterDelegate.allowedChannels, MonitorControl/Support/KeyboardShortcutsManager.swift::KeyboardShortcutsManager.brightness |
| userdefaults/per_display | macOS UserDefaults.standard keys built as PrefKey raw value + optional DDC command code + display prefsId (value, isTouched, forceSw, avoidGamma, SwBrightness, friendlyName, minDDCOverride, maxDDCOverride, curveDDC, invertDDC, remapDDC and others) | MonitorControl/Enums/PrefKey.swift:90, MonitorControl/Model/Display.swift:62 | entità | MonitorControl/Model/Display.swift:43, MonitorControl/Support/SliderHandler.swift:303, MonitorControl/Model/Display.swift:215 | MonitorControl/Model/Display.swift:47, MonitorControl/Model/OtherDisplay.swift:262, MonitorControl/Model/OtherDisplay.swift::OtherDisplay.getDDCValueFromPrefs |
| userdefaults/keyboard_shortcuts | macOS UserDefaults.standard string keys KeyboardShortcuts_<name> holding JSON-encoded shortcuts, or false when cleared | MonitorControl/Support/KeyboardShortcuts.swift:118 | entità | MonitorControl/Support/KeyboardShortcuts.swift:315 | MonitorControl/Support/KeyboardShortcuts.swift:183 |
| macos/global_preferences | read-only use of host preferences: ~/Library/Preferences/.GlobalPreferences.plist and the InitialKeyRepeat and KeyRepeat defaults | MonitorControl/Support/AppDelegate.swift:327 | filesystem |  | MonitorControl/Support/AppDelegate.swift::AppDelegate.getSystemSettings, MonitorControl/Support/KeyboardShortcutsManager.swift:81 |

## 13. Configuration

| kind | declared_in | key | value | reads | note |
| --- | --- | --- | --- | --- | --- |
| Info.plist Sparkle feed URL | MonitorControl/Info.plist:36 | SUFeedURL | https://monitorcontrol.app/appcast2.xml |  | read inside Sparkle |
| Info.plist Sparkle EdDSA public verification key | MonitorControl/Info.plist:37 | SUPublicEDKey |  |  | read inside Sparkle; value omitted |
| Info.plist Sparkle release-notes option | MonitorControl/Info.plist:34 | SUEnableJavaScript | yes |  |  |
| Info.plist agent app without Dock icon | MonitorControl/Info.plist:28 | LSUIElement | yes |  |  |
| helper Info.plist background-only app | MonitorControlHelper/Info.plist:26 | LSBackgroundOnly | yes |  |  |
| Info.plist build number, rewritten by the Increase Build Number phase | MonitorControl/Info.plist:22 | CFBundleVersion | 7152 | MonitorControl/Support/AppDelegate.swift::AppDelegate.setPrefsBuildNumber |  |
| Swift constant: settings of an older build are wiped | MonitorControl/main.swift:14 | MIN_PREVIOUS_BUILD_NUMBER | 6262 | MonitorControl/Support/AppDelegate.swift:124 |  |
| Swift compile-time debug switches | MonitorControl/main.swift:7, MonitorControl/main.swift:10 | DEBUG_SW / DEBUG_VIRTUAL / DEBUG_MACOS10 / DEBUG_GAMMA_ENFORCER | no |  |  |
| build setting | MonitorControl.xcodeproj/project.pbxproj:891, MonitorControl.xcodeproj/project.pbxproj:965 | MARKETING_VERSION | 4.4.0 (app) / 4.1.0 (helper) |  | the Sync Version Numbers phase (project.pbxproj:581) copies CFBundleShortVersionString between the two source Info.plist files, which both hold the text $(MARKETING_VERSION) (MonitorControl/Info.plist:20, MonitorControlHelper/Info.plist:20), so each target keeps its own version |
| build setting | MonitorControl.xcodeproj/project.pbxproj:804, MonitorControl.xcodeproj/project.pbxproj:890, MonitorControl.xcodeproj/project.pbxproj:964 | MACOSX_DEPLOYMENT_TARGET | 10.15 (project) / 10.14 (targets) |  |  |
| macOS entitlement of the Debug configuration | MonitorControl/MonitorControlDebug.entitlements:5, MonitorControl.xcodeproj/project.pbxproj:872 | com.apple.security.cs.disable-library-validation | yes |  |  |
| macOS entitlement in a file no build configuration names | MonitorControl/MonitorControl.entitlements:5 | com.apple.security.cs.allow-jit | yes |  |  |
| macOS entitlement of the helper | MonitorControlHelper/MonitorControlHelper.entitlements:5, MonitorControl.xcodeproj/project.pbxproj:949 | com.apple.security.app-sandbox | yes |  |  |
| Little Snitch internet access policy: monitorcontrol.app, github.com, githubusercontent.com on TCP 443 for software updates | MonitorControl/InternetAccessPolicy.plist:17, MonitorControl/InternetAccessPolicy.plist:31, MonitorControl/InternetAccessPolicy.plist:45 | InternetAccessPolicy |  |  |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | needs | note | in_daodan | before | targets | surface | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | MonitorControl |  | . | xcodebuild, -resolvePackageDependencies, -project, MonitorControl.xcodeproj, -scheme, MonitorControl | convention | dichiarato | MonitorControl.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:3 | "pins" : [ | Resolves the four SwiftPM packages declared in the Xcode project (MediaKeyTap and Settings on a branch, Sparkle on branch 2.x, SimplyCoreAudio on a revision) and the transitive swift-atomics, as pinned in Package.resolved. | `{"files": [{"name": "MonitorControl.xcodeproj/project.pbxproj", "at": "MonitorControl.xcodeproj/project.pbxproj:1039"}, {"name": "MonitorControl.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved", "at": "MonitorControl.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:3"}], "tools": [{"name": "xcodebuild", "at": "MonitorControl.xcodeproj/project.pbxproj:451"}]}` | README.md:120 gives the same step in Xcode: File > Packages > Resolve Package Versions. | not measured |  |  |  |  |
| builds | MonitorControl |  | . | xcodebuild, -project, MonitorControl.xcodeproj, -scheme, MonitorControl, -configuration, Debug, build | convention | dichiarato | MonitorControl.xcodeproj/xcshareddata/xcschemes/MonitorControl.xcscheme:5 | <BuildAction | Compiles MonitorControl.app and, through the scheme's implicit dependencies and the copy-files phase, MonitorControlHelper.app embedded in Contents/Library/LoginItems. | `{"files": [{"name": "MonitorControl.xcodeproj/project.pbxproj", "at": "MonitorControl.xcodeproj/xcshareddata/xcschemes/MonitorControl.xcscheme:20"}], "tools": [{"name": "xcodebuild", "at": "MonitorControl.xcodeproj/project.pbxproj:451"}, {"name": "macos", "at": "MonitorControl.xcodeproj/project.pbxproj:890"}, {"name": "swiftlint", "at": "MonitorControl.xcodeproj/project.pbxproj:615"}, {"name": "swiftformat", "at": "MonitorControl.xcodeproj/project.pbxproj:543"}]}` | The build runs swiftformat . (rewrites sources) and swiftlint when they are installed, and the helper phases rewrite both tracked Info.plist files with PlistBuddy: CFBundleVersion incremented in both, CFBundleShortVersionString copied into the helper (project.pbxproj:562, 581). The Debug configuration signs with Apple Development for the project's team; a local build without that team needs signing overrides. | not measured | `[{"root": ".", "argv": ["xcodebuild", "-resolvePackageDependencies", "-project", "MonitorControl.xcodeproj", "-scheme", "MonitorControl"], "declared_in": "MonitorControl.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:3"}]` | MonitorControlHelper |  |  |
| debug | MonitorControl | MonitorControl app | . |  | project | dichiarato | MonitorControl.xcodeproj/xcshareddata/xcschemes/MonitorControl.xcscheme:42 | <LaunchAction | Builds and launches MonitorControl.app under LLDB from Xcode with the shared scheme; the Debug configuration adds MonitorControlDebug.entitlements (disable-library-validation). | `{"tools": [{"name": "xcode", "at": "MonitorControl.xcodeproj/project.pbxproj:451"}, {"name": "macos", "at": "MonitorControl.xcodeproj/project.pbxproj:890"}]}` |  | not measured |  |  | desktop | `{"tool": "xcode", "type": "Xcode.DebuggerFoundation.Debugger.LLDB", "launcher": "Xcode.DebuggerFoundation.Launcher.LLDB", "scheme": "MonitorControl", "configuration": "Debug", "product": "MonitorControl.app"}` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | port | before | needs | rests_on | note | in_daodan | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | MonitorControl | MonitorControl app | . | open, build/Build/Products/Debug/MonitorControl.app | proposal | proposto | Builds and launches the MonitorControl menu-bar app. | No script declares a launch command; the scheme's LaunchAction runs MonitorControl.app, so building into a local derivedDataPath and opening the bundle starts the menu-bar app. | desktop |  | `[{"root": ".", "argv": ["xcodebuild", "-project", "MonitorControl.xcodeproj", "-scheme", "MonitorControl", "-configuration", "Debug", "-derivedDataPath", "build", "build"], "declared_in": "MonitorControl.xcodeproj/xcshareddata/xcschemes/MonitorControl.xcscheme:5"}]` | `{"tools": [{"name": "xcodebuild", "at": "MonitorControl.xcodeproj/project.pbxproj:451"}, {"name": "macos", "at": "MonitorControl.xcodeproj/project.pbxproj:890"}]}` | MonitorControl.xcodeproj/xcshareddata/xcschemes/MonitorControl.xcscheme:18, MonitorControl.xcodeproj/xcshareddata/xcschemes/MonitorControl.xcscheme:42, MonitorControl.xcodeproj/project.pbxproj:406, MonitorControl/main.swift:35 | Runs only on macOS; media keys need the Accessibility permission, and DDC control needs a real external display. | not measured |  |
| starts |  | MonitorControl app | . | open, build/Build/Products/Debug/MonitorControl.app | proposal | proposto | Builds and launches the complete MonitorControl system. | The system is the menu-bar app plus its login helper, which only relaunches the app at login; there is no backend, so opening MonitorControl.app starts the whole system. | desktop |  | `[{"root": ".", "argv": ["xcodebuild", "-project", "MonitorControl.xcodeproj", "-scheme", "MonitorControl", "-configuration", "Debug", "-derivedDataPath", "build", "build"], "declared_in": "MonitorControl.xcodeproj/xcshareddata/xcschemes/MonitorControl.xcscheme:5"}]` | `{"tools": [{"name": "xcodebuild", "at": "MonitorControl.xcodeproj/project.pbxproj:451"}, {"name": "macos", "at": "MonitorControl.xcodeproj/project.pbxproj:890"}]}` | MonitorControl.xcodeproj/xcshareddata/xcschemes/MonitorControl.xcscheme:42, MonitorControl/main.swift:35, MonitorControlHelper/main.swift:16 |  | not measured | yes |

## 16. Environment variables and credentials

None.

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Sparkle appcast fetching, EdDSA signature verification and update installation | they run inside the Sparkle package; the repository only sets SUFeedURL and SUPublicEDKey in MonitorControl/Info.plist and starts SPUStandardUpdaterController |
| Media key interception and the Settings window chrome | they run inside the MediaKeyTap and sindresorhus Settings packages |
| Behaviour of DisplayServices, CoreDisplay, OSD, IOAVService and the OSDUIHelper XPC service | private macOS frameworks and services declared in MonitorControl/Support/Bridging-Header.h; their implementation is outside the repository |
| Release packaging and the publication of appcast2.xml | no release script or workflow is committed; the feed is served from monitorcontrol.app |

### Of the graph

| what | class |
| --- | --- |
| No HTTP server or network routes: MonitorControl is a native macOS menu-bar agent; interaction enters through the status-item menu, storyboard actions, a media key event tap, Carbon hot keys, system notifications and a timer | note |
| Private macOS frameworks and symbols (DisplayServices, CoreDisplay, OSD, IOAVService, CGSIsHDREnabled) are declared in MonitorControl/Support/Bridging-Header.h and linked from /System/Library/PrivateFrameworks; their behaviour lives outside the repository | private_os_api |
| Sparkle appcast fetching, EdDSA verification and installation happen inside the Sparkle package; the repository only sets SUFeedURL and SUPublicEDKey and calls SPUStandardUpdaterController | address_in_library |
| Media key interception happens inside the MediaKeyTap package (MonitorControl/Support/MediaKeyTapManager.swift:183); the Settings window chrome comes from the sindresorhus Settings package | framework_callback |
| Storyboard actions of the Settings panes and onboarding are wired by Interface Builder in MonitorControl/UI/Base.lproj/Main.storyboard; their Swift handlers live under MonitorControl/View Controllers, a folder whose name has a space, so this graph names them by class and method instead of a place | note |
| Running and observing the app needs macOS on a Mac with displays attached, Accessibility permission and Xcode; it cannot run in a Linux container | platform_unavailable |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| MonitorControl | no unit or integration tests exist | the project declares only the MonitorControl and MonitorControlHelper application targets, and the scheme's TestAction has an empty Testables list (MonitorControl.xcodeproj/xcshareddata/xcschemes/MonitorControl.xcscheme:39) | no_tests |
| MonitorControlHelper | no unit or integration tests exist for the login helper | no test target exists in MonitorControl.xcodeproj/project.pbxproj and the shared scheme builds and tests only MonitorControl (MonitorControl.xcodeproj/xcshareddata/xcschemes/MonitorControl.xcscheme:18, 39) | no_tests |
| MonitorControlHelper | no debug command for the login helper | no scheme launches MonitorControlHelper: the only shared scheme's LaunchAction runs MonitorControl.app (MonitorControl.xcodeproj/xcshareddata/xcschemes/MonitorControl.xcscheme:42, 58) | no_debug |
| MonitorControl | no UI tests exist for the menu, Settings panes or onboarding | no XCUITest target or UI test files exist in the repository | no_ui_tests |
| MonitorControlHelper | the login helper is not started on its own | macOS launches it as a login item registered with SMLoginItemSetEnabled (MonitorControl/Support/AppDelegate.swift:322); it only launches the main app and quits (MonitorControlHelper/main.swift:16), and no scheme launches it | not_started |
|  | the system has no login or user accounts | MonitorControl is a local single-user menu-bar utility; the only permission is macOS Accessibility for media keys | no_login |
| MonitorControl | SwiftFormat and SwiftLint build phases (project.pbxproj:543, 615), the skipped BartyCrouch localization phase (project.pbxproj:600), the build-number and version-sync phases (project.pbxproj:562, 581), and the end-user install brew install --cask monitorcontrol (README.md:31) | formatting, linting, localization, version bookkeeping and distribution installs are none of the five command kinds | other_kind |
| MonitorControl | a signed local build, and any run in a Linux container | the app needs Xcode on macOS, links private frameworks from /System/Library/PrivateFrameworks (project.pbxproj:134) and signs Debug with Apple Development for the project's team (project.pbxproj:874); DDC control needs real displays | not_established |
| MonitorControl | release signing, notarization, DMG packaging and publishing of the Sparkle appcast at https://monitorcontrol.app/appcast2.xml | no release workflow, archive script or appcast generator is committed; MonitorControl/Info.plist:36 points at the external feed and .github holds no workflows | outside_repository |
