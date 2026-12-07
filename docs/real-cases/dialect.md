# Dialect (`dialect`)

Written by `python tests/references/case_pages.py` from the references in `examples/dialect/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/dialect-app/dialect |
| commit | d237666bec2f364ba341c54fb27d9798204897ad |
| licence | GPL-3.0-or-later (LICENSE, the SPDX header of every source file and the metainfo project_license); the AppStream metainfo data is CC0-1.0 (metadata_license in data/app.drey.Dialect.metainfo.xml.in.in) |
| why | Python GTK4/libadwaita desktop translation app built with Meson (Blueprint UI, GResource, configured launchers) and packaged with Flatpak, with a separate D-Bus GNOME Shell search provider process, seven pluggable web translation providers over libsoup, GSettings preferences and API keys in the Secret Service keyring; a uv pyproject only for dev tooling and an absent po submodule. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 44 |
| flows | 19 |
| flow steps | 73 |
| modules | 2 |
| entry points | 45 |
| routes joined to callers | 0 |
| external calls | 26 |
| stores | 6 |
| declared commands | 15 |
| proposed commands | 2 |
| environment variables | 5 |
| of which secret | 0 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Dialect | altro |  |  |  | GNOME translation desktop app in Python with GTK4 and libadwaita: a translator window, a GNOME Shell search provider process, seven pluggable web translation and text-to-speech providers, GSettings preferences and API keys in the system keyring; built with Meson and shipped as a Flatpak. | dialect, data, build-aux, subprojects, .github/workflows, meson.build, meson_options.txt, pyproject.toml, uv.lock, setup.cfg, __builtins__.pyi, .zed, .codespellrc, dialect.doap | `[{"at": "meson.build:2", "has": "'dialect'"}, {"at": "data/app.drey.Dialect.desktop.in.in:10", "has": "Comment=Translate between languages"}]` |  |  |  |  |  |  |
| Translation app | applicazione |  | Dialect | Linux desktop computer, Linux phone | Adw.Application (app id app.drey.Dialect) started by the configured dialect launcher or by D-Bus activation; holds the translator window, preferences, shortcuts and about dialogs, command-line options and speech playback. | dialect/main.py, dialect/window.py, dialect/window.blp, dialect/preferences.py, dialect/preferences.ui, dialect/shortcuts.py, dialect/shortcuts.blp, dialect/widgets, dialect/languages.py, dialect/utils.py, dialect/asyncio.py, dialect/dialect.in, dialect/define.in, dialect/define.pyi, dialect/dialect.gresource.xml, dialect/style.css, dialect/style-dark.css, dialect/icons, data/app.drey.Dialect.desktop.in.in, data/app.drey.Dialect.service.in, data/app.drey.Dialect.metainfo.xml.in.in, data/app.drey.Dialect.svg, data/app.drey.Dialect.Devel.svg, data/app.drey.Dialect.Source.svg, data/app.drey.Dialect-symbolic.svg | `[{"at": "dialect/main.py:35", "has": "class Dialect(Adw.Application):"}, {"at": "dialect/dialect.in:39", "has": "from dialect import main"}]` |  |  |  |  |  |  |
| Search provider | servizio o API |  | Dialect | Linux desktop computer | Separate D-Bus-activated Gio.Application (app.drey.Dialect.SearchProvider) implementing org.gnome.Shell.SearchProvider2 so GNOME Shell's overview can show live translations and launch the app. | dialect/search_provider | `[{"at": "dialect/search_provider/search_provider.in:53", "has": "org.gnome.Shell.SearchProvider2"}, {"at": "dialect/search_provider/search_provider.in:85", "has": "application_id=\"@APP_ID@.SearchProvider\""}]` |  |  |  |  |  |  |
| Translation providers | funzionalità |  | Dialect |  | Provider layer shared by the app and the search provider: auto-discovered provider modules for translation and text-to-speech, their base classes, the shared libsoup HTTP session and per-provider settings and API keys. | dialect/providers, dialect/session.py | `[{"at": "dialect/providers/__init__.py:38", "has": "importlib.import_module(\"dialect.providers.modules.\" + modname).Provider"}, {"at": "dialect/session.py:10", "has": "class Session(Soup.Session):"}]` |  |  |  |  |  |  |
| Settings store | database |  | Dialect | Linux desktop computer | GSettings schemas app.drey.Dialect (window, theme, live translation, search provider, shortcuts, font size), its translators and tts children and the relocatable per-provider translator schema, kept in the desktop's settings backend. | data/app.drey.Dialect.gschema.xml.in, dialect/settings.py | `[{"at": "data/app.drey.Dialect.gschema.xml.in:3", "has": "<schema id=\"@app-id@\" path=\"/app/drey/Dialect/\">"}, {"at": "dialect/settings.py:20", "has": "class Settings(Gio.Settings):"}]` |  |  |  |  |  |  |
| Build and packaging | altro |  | Dialect |  | Meson build (Blueprint compilation, GResource bundle, configured launchers, desktop, metainfo, GSettings and D-Bus files, validation tests) and the stable and Devel Flatpak manifests with their PyPI module. | meson.build, meson_options.txt, data/meson.build, dialect/meson.build, dialect/search_provider/meson.build, build-aux/flatpak, subprojects/blueprint-compiler.wrap | `[{"at": "dialect/meson.build:17", "has": "'batch-compile'"}, {"at": "build-aux/flatpak/app.drey.Dialect.json:2", "has": "\"id\": \"app.drey.Dialect\""}]` |  |  |  |  |  |  |
| CI workflow | altro |  | Dialect |  | GitHub Actions workflow with a codespell job and a Flatpak Builder job that builds the Devel manifest, runs its tests and uploads the bundle. | .github/workflows/CI.yml | `[{"at": ".github/workflows/CI.yml:12", "has": "flatpak-builder:"}]` |  |  |  |  |  |  |
| Developer environment | altro |  | Dialect |  | uv virtual project with the Python runtime and dev dependencies (type stubs, ruff, ty), linters' settings and editor hints; not used by the Meson build. | pyproject.toml, uv.lock, setup.cfg, __builtins__.pyi, .zed/settings.json, .codespellrc | `[{"at": "pyproject.toml:2", "has": "name = \"Dialect\""}, {"at": "uv.lock:156", "has": "source = { virtual = \".\" }"}]` |  |  |  |  |  |  |
| Translation window | schermata |  | Translation app | Linux desktop computer, Linux phone | Main window titled Dialect: loading, error and API-key status pages and the translate page with language selectors, source and target text, mistakes, pronunciation, history, copy, paste, suggest and listen buttons, in desktop and mobile layouts. | dialect/window.py, dialect/window.blp, dialect/widgets/lang_selector.py, dialect/widgets/lang_selector.blp, dialect/widgets/lang_row.blp, dialect/widgets/textview.py, dialect/widgets/theme_switcher.py, dialect/widgets/theme_switcher.blp, dialect/languages.py | `[{"at": "dialect/window.blp:40", "has": "template $DialectWindow : Adw.ApplicationWindow"}, {"at": "dialect/window.blp:160", "has": "name: \"translate\";"}]` |  |  |  |  |  |  |
| Preferences | schermata |  | Translation app | Linux desktop computer, Linux phone | Preferences dialog: translator and text-to-speech provider choice, live translation, search provider switch, translate shortcut, auto source language and default font size. | dialect/preferences.py, dialect/preferences.ui | `[{"at": "dialect/preferences.ui:3", "has": "DialectPreferencesDialog"}, {"at": "dialect/preferences.ui:10", "has": "id=\"translator\""}]` |  |  |  |  |  |  |
| Provider Preferences | schermata |  | Translation app | Linux desktop computer, Linux phone | Subpage of the preferences for the active provider: instance URL, API key and character usage. | dialect/widgets/provider_preferences.py, dialect/widgets/provider_preferences.blp | `[{"at": "dialect/widgets/provider_preferences.blp:5", "has": "title: _(\"Provider Preferences\");"}, {"at": "dialect/widgets/provider_preferences.blp:52", "has": "title: _(\"API Key\");"}]` |  |  |  |  |  |  |
| Keyboard Shortcuts | schermata |  | Translation app | Linux desktop computer | Shortcuts window listing the app and window accelerators. | dialect/shortcuts.py, dialect/shortcuts.blp | `[{"at": "dialect/shortcuts.blp:3", "has": "template $DialectShortcutsWindow : ShortcutsWindow"}]` |  |  |  |  |  |  |
| About | schermata |  | Translation app | Linux desktop computer, Linux phone | About dialog built from the bundled AppStream metainfo with version, credits and donation link. | dialect/main.py::Dialect._on_about, data/app.drey.Dialect.metainfo.xml.in.in | `[{"at": "dialect/main.py:186", "has": "Adw.AboutDialog.new_from_appdata"}]` |  |  |  |  |  |  |
| Command-line options | funzionalità |  | Translation app |  | Options --selection, --text, --src and --dest that translate the primary selection or a given text when the app is launched. | dialect/main.py::Dialect.do_command_line, dialect/main.py::Dialect.process_command_line | `[{"at": "dialect/main.py:55", "has": "self.add_main_option(\"text\""}, {"at": "dialect/main.py:108", "has": "def process_command_line(self):"}]` |  |  |  |  |  |  |
| Speech playback | funzionalità |  | Translation app |  | Asks the text-to-speech provider for audio of the source or target text and plays it with a GStreamer playbin. | dialect/window.py::DialectWindow._on_speech, dialect/widgets/speech_button.py, dialect/widgets/speech_button.blp | `[{"at": "dialect/window.py:124", "has": "Gst.ElementFactory.make(\"playbin\", \"player\")"}, {"at": "dialect/window.py:868", "has": "async def _on_speech("}]` |  |  |  |  |  |  |
| Provider framework | funzionalità |  | Translation providers |  | Provider discovery into TRANSLATORS and TTS, BaseProvider with the in-memory translation history, libsoup request helpers with retries, provider errors, and ProviderSettings (GSettings keys plus API key in the keyring). | dialect/providers/__init__.py, dialect/providers/base.py, dialect/providers/soup.py, dialect/providers/local.py, dialect/providers/errors.py, dialect/providers/settings.py, dialect/session.py | `[{"at": "dialect/providers/base.py:93", "has": "class BaseProvider:"}, {"at": "dialect/providers/soup.py:93", "has": "Session.get().send_and_read_async(message, 0)"}]` |  |  |  |  |  |  |
| Google provider | funzionalità |  | Translation providers |  | Default translator and text-to-speech provider: web RPC to translate.google.* and speech through gTTS. | dialect/providers/modules/google.py | `[{"at": "dialect/providers/modules/google.py:229", "has": "name = \"google\""}]` |  |  |  |  |  |  |
| DeepL provider | funzionalità |  | Translation providers |  | Translator using the DeepL v2 API (free or pro host chosen by the key) with required API key and character usage. | dialect/providers/modules/deepl.py | `[{"at": "dialect/providers/modules/deepl.py:13", "has": "name = \"deepl\""}]` |  |  |  |  |  |  |
| Bing provider | funzionalità |  | Translation providers |  | Translator scraping bing.com/translator for languages and anti-abuse parameters, then posting to /ttranslatev3. | dialect/providers/modules/bing.py | `[{"at": "dialect/providers/modules/bing.py:14", "has": "name = \"bing\""}]` |  |  |  |  |  |  |
| Yandex provider | funzionalità |  | Translation providers |  | Translator reading languages from translate.yandex.com and posting to the Android client endpoint of translate.yandex.net. | dialect/providers/modules/yandex.py | `[{"at": "dialect/providers/modules/yandex.py:19", "has": "name = \"yandex\""}]` |  |  |  |  |  |  |
| Kagi provider | funzionalità |  | Translation providers |  | Translator using translate.kagi.com/api with a required API key. | dialect/providers/modules/kagi.py | `[{"at": "dialect/providers/modules/kagi.py:19", "has": "name = \"kagi\""}]` |  |  |  |  |  |  |
| LibreTranslate provider | funzionalità |  | Translation providers |  | Translator for a LibreTranslate instance (default lt.dialectapp.org) with optional or required key and suggestions. | dialect/providers/modules/libretrans.py | `[{"at": "dialect/providers/modules/libretrans.py:22", "has": "name = \"libretranslate\""}, {"at": "dialect/providers/modules/libretrans.py:29", "has": "lt.dialectapp.org"}]` |  |  |  |  |  |  |
| Lingva provider | funzionalità |  | Translation providers |  | Translator and text-to-speech provider for a Lingva Translate instance (default lingva.dialectapp.org). | dialect/providers/modules/lingva.py | `[{"at": "dialect/providers/modules/lingva.py:20", "has": "name = \"lingva\""}, {"at": "dialect/providers/modules/lingva.py:29", "has": "lingva.dialectapp.org"}]` |  |  |  |  |  |  |
| Speech audio temporary files | filesystem |  | Translation providers | Linux desktop computer | NamedTemporaryFile written with the downloaded speech audio and played from its file:// URI. | dialect/providers/modules/google.py::Provider.speech, dialect/providers/modules/lingva.py::Provider.speech | `[{"at": "dialect/providers/modules/google.py:430", "has": "file = NamedTemporaryFile()"}, {"at": "dialect/providers/modules/lingva.py:115", "has": "file = NamedTemporaryFile()"}]` |  |  |  |  |  |  |
| Application preferences | entità |  | Settings store | Settings store | Keys window-size, color-scheme, live-translation, sp-translation, show-pronunciation, src-auto, translate-accel, custom-default-font-size and default-font-size. | store:gsettings/app.drey.Dialect | `[{"at": "data/app.drey.Dialect.gschema.xml.in:15", "has": "name=\"live-translation\""}]` |  |  |  |  |  |  |
| Active provider selection | entità |  | Settings store | Settings store | Children translators and tts (list and active, google by default) naming the active translator and text-to-speech provider. | store:gsettings/app.drey.Dialect.translators, store:gsettings/app.drey.Dialect.tts | `[{"at": "data/app.drey.Dialect.gschema.xml.in:55", "has": "<override name=\"active\">\"google\"</override>"}, {"at": "dialect/settings.py:30", "has": "self.get_child(\"translators\")"}]` |  |  |  |  |  |  |
| Provider settings | entità |  | Settings store | Settings store | Relocatable schema at /app/drey/Dialect/translators/<provider>/ with init, recent src-langs and dest-langs, instance-url and a legacy api-key key migrated to the keyring. | store:gsettings/app.drey.Dialect.translator | `[{"at": "data/app.drey.Dialect.gschema.xml.in:59", "has": "<schema id=\"@app-id@.translator\">"}, {"at": "dialect/providers/settings.py:34", "has": "path=f\"/app/drey/Dialect/translators/{name}/\""}]` |  |  |  |  |  |  |
| User | attore | external |  |  | Person translating text in the window, the GNOME Shell overview or from the command line. |  | `[{"at": "dialect/window.blp:414", "has": "win.translation"}]` | dialect/window.blp:414, dialect/preferences.ui:10 |  |  |  |  |  |
| Developer | attore | external |  |  | Contributor who builds Dialect with Meson or Flatpak and pushes changes that run CI. |  | `[{"at": ".github/workflows/CI.yml:2", "has": "push:"}]` | .github/workflows/CI.yml:2, README.md:91 |  |  |  |  |  |
| Linux desktop computer | dispositivo | external |  |  | Linux desktop (GNOME, Wayland or X11, PulseAudio) running the Flatpak or installed app; its clipboards feed and receive text and its speakers play speech. |  | `[{"at": "build-aux/flatpak/app.drey.Dialect.json:12", "has": "--socket=wayland"}, {"at": "data/app.drey.Dialect.desktop.in.in:1", "has": "[Desktop Entry]"}]` | data/app.drey.Dialect.desktop.in.in:1, build-aux/flatpak/app.drey.Dialect.json:12, build-aux/flatpak/app.drey.Dialect.json:13 |  |  |  |  |  |
| Linux phone | dispositivo | external |  |  | Linux mobile device (Workstation;Mobile form factor) using the window's mobile layout. |  | `[{"at": "data/app.drey.Dialect.desktop.in.in:16", "has": "X-Purism-FormFactor=Workstation;Mobile;"}, {"at": "dialect/window.blp:52", "has": "layout-name: \"mobile\""}]` | data/app.drey.Dialect.desktop.in.in:16, dialect/window.blp:52 |  |  |  |  |  |
| GNOME Shell | servizio o API | external |  |  | GNOME desktop shell whose search overview calls the search provider and shows its results. |  | `[{"at": "dialect/search_provider/app.drey.Dialect.SearchProvider.ini:3", "has": "BusName=@APP_ID@.SearchProvider"}]` | dialect/search_provider/app.drey.Dialect.SearchProvider.ini:3, dialect/search_provider/search_provider.in:53 | piattaforma di integrazione | desktop overview search that queries the search provider | D-Bus calls to org.gnome.Shell.SearchProvider2 |  |  |
| Secret Service keyring | servizio o API | external |  |  | Desktop keyring reached through libsecret, holding one secret per provider with the attribute provider. |  | `[{"at": "dialect/providers/settings.py:77", "has": "Secret.password_store_sync("}]` | dialect/providers/settings.py:65, dialect/providers/settings.py:77, dialect/providers/settings.py:88 | provider | secure storage of provider API keys | libsecret password store, lookup and clear |  |  |
| Google Translate | servizio o API | external |  |  | Google Translate web endpoints: language list, batchexecute translation RPC and speech through the gTTS library. |  | `[{"at": "dialect/providers/modules/google.py:27", "has": "TranslateWebserverUi/data/batchexecute"}, {"at": "dialect/providers/modules/google.py:432", "has": "gTTS(text, lang=lang, lang_check=False)"}]` | dialect/providers/modules/google.py:27, dialect/providers/modules/google.py:254, dialect/providers/modules/google.py:432 | provider | default translation and text-to-speech service | unofficial web RPC to translate.google.* and gTTS speech requests | gcp.translate |  |
| DeepL | servizio o API | external |  |  | DeepL API: languages, translate and usage. |  | `[{"at": "dialect/providers/modules/deepl.py:32", "has": "api-free.deepl.com"}, {"at": "dialect/providers/modules/deepl.py:33", "has": "api.deepl.com"}]` | dialect/providers/modules/deepl.py:32, dialect/providers/modules/deepl.py:33, dialect/providers/modules/deepl.py:57 | provider | translation service with API key | REST API v2 on api-free.deepl.com or api.deepl.com | deepl |  |
| Bing Translator | servizio o API | external |  |  | Bing translator web page and its translation endpoint on www.bing.com. |  | `[{"at": "dialect/providers/modules/bing.py:43", "has": "\"www.bing.com\", \"/translator\""}, {"at": "dialect/providers/modules/bing.py:53", "has": "/ttranslatev3"}]` | dialect/providers/modules/bing.py:43, dialect/providers/modules/bing.py:53 | provider | translation service | scraped web page and private /ttranslatev3 endpoint |  |  |
| Yandex Translate | servizio o API | external |  |  | translate.yandex.com page for languages and translate.yandex.net API for translation. |  | `[{"at": "dialect/providers/modules/yandex.py:47", "has": "translate.yandex.net"}, {"at": "dialect/providers/modules/yandex.py:52", "has": "translate.yandex.com"}]` | dialect/providers/modules/yandex.py:47, dialect/providers/modules/yandex.py:52 | provider | translation service | scraped web page and Android client JSON endpoint |  |  |
| Kagi Translate | servizio o API | external |  |  | Kagi Translate API for languages and translation. |  | `[{"at": "dialect/providers/modules/kagi.py:36", "has": "translate.kagi.com/api"}]` | dialect/providers/modules/kagi.py:36 | provider | translation service with API key | JSON API on translate.kagi.com/api |  |  |
| LibreTranslate | servizio o API | external |  |  | LibreTranslate instance (lt.dialectapp.org by default) with /languages, /translate, /suggest, /detect and /frontend/settings. |  | `[{"at": "dialect/providers/modules/libretrans.py:58", "has": "self.format_url(self.instance_url, \"/translate\")"}]` | dialect/providers/modules/libretrans.py:29, dialect/providers/modules/libretrans.py:58 | provider | self-hostable translation service | REST API of a chosen instance |  |  |
| Lingva Translate | servizio o API | external |  |  | Lingva instance (lingva.dialectapp.org by default) with languages, translation and audio endpoints. |  | `[{"at": "dialect/providers/modules/lingva.py:46", "has": "/api/v1/{src}/{dest}/{text}"}]` | dialect/providers/modules/lingva.py:29, dialect/providers/modules/lingva.py:46 | provider | self-hostable translation and text-to-speech front end | REST API of a chosen instance |  |  |
| Github Actions | servizio o API | external |  |  | Runs the codespell and Flatpak Builder jobs in the gnome-nightly flatpak container. |  | `[{"at": ".github/workflows/CI.yml:22", "has": "flatpak-github-actions/flatpak-builder@v6"}]` | .github/workflows/CI.yml:1, .github/workflows/CI.yml:22 | provider | continuous integration runner | workflow file run on push and pull request | github.actions |  |
| Gitlab (gitlab.gnome.org) | servizio o API | external |  |  | GNOME GitLab hosting the blueprint-compiler and libspelling repositories the build fetches. |  | `[{"at": "subprojects/blueprint-compiler.wrap:3", "has": "gitlab.gnome.org/jwestman/blueprint-compiler.git"}, {"at": "build-aux/flatpak/app.drey.Dialect.json:36", "has": "gitlab.gnome.org/GNOME/libspelling.git"}]` | subprojects/blueprint-compiler.wrap:3, build-aux/flatpak/app.drey.Dialect.json:24, build-aux/flatpak/app.drey.Dialect.json:36 | provider | source of blueprint-compiler and libspelling | git clone by Meson wrap and flatpak-builder | gitlab |  |
| PyPI | servizio o API | external |  |  | files.pythonhosted.org wheels of beautifulsoup4, gTTS and their dependencies. |  | `[{"at": "build-aux/flatpak/pypi-dependencies.json:54", "has": "files.pythonhosted.org"}]` | build-aux/flatpak/pypi-dependencies.json:15, build-aux/flatpak/pypi-dependencies.json:54 | provider | source of Python wheels for the Flatpak | file downloads by flatpak-builder |  |  |
| Translations submodule | altro | unseen |  |  | Gettext catalogues and po/meson.build for the UI and CLDR language names, included by subdir('po'). |  | `[{"at": ".gitmodules:3", "has": "https://github.com/dialect-app/po"}, {"at": "meson.build:68", "has": "subdir('po')"}]` |  |  |  |  |  | git submodule po -> https://github.com/dialect-app/po (gitlink 366f2ad81ddfc5af1f75075436a3da6cadf4ca08), not checked out |

## 4. Flows

### Text translation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, Translation window, Active provider selection, Google provider, Google Translate |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Translation window | the translate button or the translate shortcut |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Translation window | the translated text in the target view |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Translation window | source text and languages | attiva | dialect/window.blp:414 | win.translation |
| 2 | Active provider selection | Translation window | active translator name | legge | dialect/window.py:309 | Settings.get().active_translator |
| 3 | Translation window | Google provider | translation request | chiama | dialect/window.py:1166 | await self.provider["trans"].translate(request) |
| 4 | Google provider | Google Translate | text, source and target language | chiama | dialect/providers/modules/google.py:312 | await self.post(self.translate_url |
| 5 | Google provider | Translation window | translated text | trasferisce | dialect/window.py:1177 | self.dest_buffer.props.text = translation.text |

### Translation provider switch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Preferences, Active provider selection, Translation window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Preferences | a translator is chosen in the Translator row |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Translation window | the new translator is loaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Preferences | chosen translator | attiva | dialect/preferences.ui:18 | _switch_translator |
| 2 | Preferences | Active provider selection | provider name | scrive | dialect/preferences.py:119 | Settings.get().active_translator = provider |
| 3 | Active provider selection | Translation window | provider-changed signal | attiva | dialect/window.py:233 | provider-changed |

### Provider API key setup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, dati |
| nodes | User, Provider Preferences, DeepL provider, DeepL, Provider framework, Provider settings, Secret Service keyring |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Provider Preferences | the API key row is applied |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Secret Service keyring | the provider's API key is stored in the keyring |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Provider Preferences | API key | attiva | dialect/widgets/provider_preferences.blp:56 | _on_api_key_apply |
| 2 | Provider Preferences | DeepL provider | API key to validate | chiama | dialect/widgets/provider_preferences.py:179 | validate_api_key |
| 3 | DeepL provider | DeepL | languages request authorised with the new key | chiama | dialect/providers/modules/deepl.py:84 | await self.get(url, headers) |
| 4 | Provider Preferences | Provider framework | validated API key to save | chiama | dialect/widgets/provider_preferences.py:180 | self.provider.api_key = self.new_api_key |
| 5 | Provider framework | Secret Service keyring | API key with the provider attribute | scrive | dialect/providers/settings.py:77 | Secret.password_store_sync( |
| 6 | Secret Service keyring | Provider framework | API key | legge | dialect/providers/settings.py:65 | Secret.password_lookup_sync( |
| 7 | Provider settings | Secret Service keyring | legacy api-key value migrated and cleared | trasferisce | dialect/providers/settings.py:58 | # Save to secret |

### Self-hosted instance configuration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | User, Provider Preferences, LibreTranslate provider, LibreTranslate, Provider settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Provider Preferences | the Instance URL row is applied |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Provider settings | instance-url saved for the provider |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Provider Preferences | instance URL | attiva | dialect/widgets/provider_preferences.blp:25 | _on_instance_apply |
| 2 | Provider Preferences | LibreTranslate provider | instance URL to validate | chiama | dialect/widgets/provider_preferences.py:116 | validate_instance(self.new_instance_url) |
| 3 | LibreTranslate provider | LibreTranslate | spec request | chiama | dialect/providers/modules/libretrans.py:61 | "/spec" |
| 4 | Provider Preferences | Provider settings | instance URL | scrive | dialect/widgets/provider_preferences.py:117 | self.provider.instance_url = self.new_instance_url |

### Text-to-speech playback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Translation window, Active provider selection, Speech playback, Google provider, Google Translate, Speech audio temporary files, Linux desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Translation window | a listen button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Linux desktop computer | the speech is played on the speakers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Translation window | listen request | attiva | dialect/window.blp:391 | win.listen-src |
| 2 | Active provider selection | Speech playback | active text-to-speech provider | legge | dialect/window.py:465 | Settings.get().active_tts |
| 3 | Speech playback | Google provider | text and language | chiama | dialect/window.py:889 | await self.provider["tts"].speech( |
| 4 | Google provider | Google Translate | speech request through gTTS | chiama | dialect/providers/modules/google.py:432 | gTTS(text, lang=lang, lang_check=False) |
| 5 | Google provider | Speech audio temporary files | audio | scrive | dialect/providers/modules/google.py:433 | tts.write_to_fp(file) |
| 6 | Speech audio temporary files | Speech playback | audio file URI | legge | dialect/window.py:890 | uri = "file://" + file_.name |
| 7 | Speech playback | Linux desktop computer | audio stream | trasferisce | dialect/window.py:892 | Gst.State.PLAYING |

### Translation suggestion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Translation window, LibreTranslate provider, LibreTranslate |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Translation window | the suggestion is confirmed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | LibreTranslate | the suggested translation is sent to the instance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Translation window | edited translation | attiva | dialect/window.blp:534 | win.suggest-ok |
| 2 | Translation window | LibreTranslate provider | source, target and suggested text | chiama | dialect/window.py:826 | await self.provider["trans"].suggest( |
| 3 | LibreTranslate provider | LibreTranslate | suggestion | chiama | dialect/providers/modules/libretrans.py:54 | "/suggest" |

### API character usage

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Provider Preferences, DeepL provider, DeepL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Provider Preferences | the provider page is opened |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Provider Preferences | characters used and limit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Provider Preferences | DeepL provider | usage request | chiama | dialect/widgets/provider_preferences.py:85 | await self.provider.api_char_usage() |
| 2 | DeepL provider | DeepL | usage request with the API key | chiama | dialect/providers/modules/deepl.py:113 | await self.get(self.usage_url, self.headers) |

### Translator loading and API key check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Translation window, Active provider selection, DeepL provider, Provider framework, Secret Service keyring, DeepL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Translation window | the window opens or the active translator changes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Translation window | the translate page, or the API key page when the key is missing or invalid |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Active provider selection | Translation window | active translator name | legge | dialect/window.py:309 | Settings.get().active_translator |
| 2 | Translation window | DeepL provider | provider initialisation | chiama | dialect/window.py:329 | await self.provider["trans"].init_trans() |
| 3 | DeepL provider | DeepL | source and target language list requests with the API key header | chiama | dialect/providers/modules/deepl.py:69 | await self.get(self.source_lang_url, self.headers) |
| 4 | Secret Service keyring | Provider framework | stored API key | legge | dialect/providers/settings.py:65 | Secret.password_lookup_sync( |
| 5 | Translation window | DeepL provider | stored API key to validate | chiama | dialect/window.py:368 | validate_api_key(self.provider["trans"].api_key) |
| 6 | DeepL provider | DeepL | languages request authorised with the stored key | chiama | dialect/providers/modules/deepl.py:84 | await self.get(url, headers) |

### GNOME Shell search translation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | GNOME Shell, Search provider, Application preferences, Active provider selection, Provider settings, Translation providers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Search provider | GetInitialResultSet over D-Bus with the typed terms |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | GNOME Shell | translation result and a copy-to-clipboard result |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GNOME Shell | Search provider | search terms | chiama | dialect/search_provider/search_provider.in:54 | GetInitialResultSet |
| 2 | Application preferences | Search provider | live-translation and sp-translation | legge | dialect/search_provider/search_provider.in:158 | Settings.get().live_translation and Settings.get().sp_translation |
| 3 | Active provider selection | Search provider | active translator name | legge | dialect/search_provider/search_provider.in:277 | TRANSLATORS[Settings.get().active_translator]() |
| 4 | Provider settings | Search provider | recent target language | legge | dialect/search_provider/search_provider.in:285 | self.translator.recent_dest_langs[0] |
| 5 | Search provider | Translation providers | translation request | chiama | dialect/search_provider/search_provider.in:185 | await self.translator.translate(request) |
| 6 | Search provider | GNOME Shell | translated text and clipboard text | trasferisce | dialect/search_provider/search_provider.in:251 | clipboardText |

### Translation opened from a search result

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | GNOME Shell, Search provider, Command-line options, Translation window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Search provider | ActivateResult or LaunchSearch over D-Bus |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Translation window | the search text translated in the app |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GNOME Shell | Search provider | activated result and terms | chiama | dialect/search_provider/search_provider.in:269 | def LaunchSearch |
| 2 | Search provider | Command-line options | --text with the search text | attiva | dialect/search_provider/search_provider.in:271 | ["@BIN@", "--text", text] |
| 3 | Command-line options | Translation window | text and languages | chiama | dialect/main.py:127 | self.window.translate(text, langs["src"], langs["dest"]) |

### Primary selection translation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Command-line options, Translation window, Linux desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command-line options | dialect --selection |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Translation window | the selected text translated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Command-line options | --selection option | attiva | dialect/main.py:48 | "selection" |
| 2 | Command-line options | Translation window | source and target languages | chiama | dialect/main.py:125 | queue_selection_translation |
| 3 | Linux desktop computer | Translation window | primary selection text | legge | dialect/window.py:541 | display.get_primary_clipboard() |

### Copy translation to clipboard

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Translation window, Linux desktop computer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Translation window | the copy button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Linux desktop computer | the translation is on the clipboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Translation window | copy request | attiva | dialect/window.blp:495 | win.copy |
| 2 | Translation window | Linux desktop computer | translated text | trasferisce | dialect/window.py:797 | display.get_clipboard().set(dest_text) |

### Preferences persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | User, Preferences, Application preferences, Translation window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Preferences | a preference row is changed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application preferences | the GSettings key is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Preferences | live translation switch | attiva | dialect/preferences.ui:79 | id="live_translation" |
| 2 | Preferences | Application preferences | live-translation and other bound keys | scrive | dialect/preferences.py:47 | "live-translation" |
| 3 | Translation window | Application preferences | color scheme | scrive | dialect/widgets/theme_switcher.py:55 | bind("color-scheme" |

### Window size persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Translation window, Application preferences, Translation app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Translation window | the window is closed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Translation app | the next window opens with the saved size |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Translation window | Application preferences | window width and height | scrive | dialect/window.py:560 | Settings.get().window_size = (size.width, size.height) |
| 2 | Application preferences | Translation app | window size | legge | dialect/main.py:75 | Settings.get().window_size |

### Recent languages memory

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Translation window, Provider framework, Provider settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Translation window | a language is chosen or the window is closed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Provider settings | src-langs and dest-langs saved per provider |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Translation window | Provider framework | recent source languages | scrive | dialect/window.py:562 | self.provider["trans"].recent_src_langs = self.src_langs |
| 2 | Provider framework | Provider settings | src-langs list | scrive | dialect/providers/settings.py:103 | self.set_strv("src-langs", src_langs) |
| 3 | Provider settings | Translation window | recent source languages | legge | dialect/window.py:317 | self.provider["trans"].recent_src_langs |

### Translation history navigation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Translation window, Provider framework |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Translation window | a translation completes, then back or forward |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Translation window | an earlier translation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Translation window | Provider framework | translation | scrive | dialect/window.py:611 | history.insert(0, translation) |
| 2 | Provider framework | Translation window | earlier translation | legge | dialect/window.py:730 | def _on_back_action |

### Meson build and install

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build and packaging, Gitlab (gitlab.gnome.org), Translations submodule, Translation app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build and packaging | meson builddir, then ninja -C builddir install or run |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Translation app | installed launcher, resources, schemas and D-Bus files |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build and packaging | build directory and prefix | usa | README.md:92 | meson configure builddir |
| 2 | Build and packaging | Gitlab (gitlab.gnome.org) | blueprint-compiler sources when not installed | chiama | subprojects/blueprint-compiler.wrap:3 | gitlab.gnome.org/jwestman/blueprint-compiler.git |
| 3 | Build and packaging | Translations submodule | translation catalogues | usa | meson.build:68 | subdir('po') |
| 4 | Build and packaging | Translation app | compiled Blueprint UI files | scrive | dialect/meson.build:17 | 'batch-compile' |
| 5 | Build and packaging | Translation app | run target that starts the launcher | attiva | dialect/meson.build:53 | run_target |

### Flatpak CI build and checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Translations submodule, Build and packaging, PyPI, Gitlab (gitlab.gnome.org), CI workflow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to main or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Actions | dialect-devel.flatpak bundle, validation tests and spelling check results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push or pull request | attiva | .github/workflows/CI.yml:2 | push: |
| 2 | CI workflow | Github Actions | codespell job | usa | .github/workflows/CI.yml:11 | codespell-project/actions-codespell@master |
| 3 | Github Actions | Translations submodule | submodule checkout | trasferisce | .github/workflows/CI.yml:21 | submodules: recursive |
| 4 | Github Actions | Build and packaging | Devel manifest with tests | usa | .github/workflows/CI.yml:25 | build-aux/flatpak/app.drey.Dialect.Devel.json |
| 5 | Build and packaging | PyPI | Python wheel downloads | chiama | build-aux/flatpak/pypi-dependencies.json:54 | files.pythonhosted.org |
| 6 | Build and packaging | Gitlab (gitlab.gnome.org) | libspelling sources | chiama | build-aux/flatpak/app.drey.Dialect.Devel.json:36 | gitlab.gnome.org/GNOME/libspelling.git |

### Application version

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Build and packaging, Developer environment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Build and packaging | a release bumps the version |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Developer environment | pyproject still says 2.6.0 while Meson says 2.6.1 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Build and packaging | Developer environment | application version | stessa informazione | meson.build:3 | version: '2.6.1' |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-project | . | pyproject.toml |
| meson-target | . | meson.build |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | build_tools |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Dialect | . | uv | pyproject.toml | uv.lock | python, toml | `[{"tool": "python", "version": ">=3.10", "declared_in": "pyproject.toml:4"}]` | python, uv, beautifulsoup4, gtts, ruff, ty, pygobject-stubs, pyright, black, isort, flake8, codespell |  |
| dialect | . | meson | meson.build |  | python, blueprint, gtk-builder-xml, meson, xml, json, css, ini, yaml | `[{"tool": "meson", "version": ">= 0.59.0", "declared_in": "meson.build:4"}, {"tool": "org.gnome.Platform", "version": "48", "declared_in": "build-aux/flatpak/app.drey.Dialect.json:4"}, {"tool": "org.gnome.Platform", "version": "master", "declared_in": "build-aux/flatpak/app.drey.Dialect.Devel.json:4"}, {"tool": "blueprint-compiler", "version": "v0.16.0", "declared_in": "subprojects/blueprint-compiler.wrap:4"}]` | python, meson, ninja, flatpak, pygobject, gtk4, libadwaita, blueprint-compiler, glib, gio, gsettings, gresource, d-bus, gstreamer, libsoup-3, libsecret, libspelling, gtksourceview-5, gettext, beautifulsoup4, gtts, appstream, desktop-file-utils | `[{"tool": "meson", "manifest": "meson.build", "targets": ["blueprints (dialect/meson.build:6)", "dialect gresource (dialect/meson.build:22)", "dialect launcher (dialect/meson.build:35)", "run (dialect/meson.build:53)"]}, {"tool": "flatpak-builder", "manifest": "build-aux/flatpak/app.drey.Dialect.json"}, {"tool": "flatpak-builder", "manifest": "build-aux/flatpak/app.drey.Dialect.Devel.json"}]` |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | servizio o API | dialect/providers/modules/google.py:27, dialect/providers/modules/google.py:287 | gcp.translate | dialect/providers/modules/google.py::Provider |
|  | servizio o API | dialect/providers/modules/deepl.py:32, dialect/providers/modules/deepl.py:33 | deepl | dialect/providers/modules/deepl.py::Provider |
| Bing Translator | servizio o API | dialect/providers/modules/bing.py:43, dialect/providers/modules/bing.py:53 |  | dialect/providers/modules/bing.py::Provider |
| Yandex Translate | servizio o API | dialect/providers/modules/yandex.py:47, dialect/providers/modules/yandex.py:52 |  | dialect/providers/modules/yandex.py::Provider |
| Kagi Translate | servizio o API | dialect/providers/modules/kagi.py:36 |  | dialect/providers/modules/kagi.py::Provider |
| LibreTranslate | servizio o API | dialect/providers/modules/libretrans.py:29 |  | dialect/providers/modules/libretrans.py::Provider |
| Lingva Translate | servizio o API | dialect/providers/modules/lingva.py:29 |  | dialect/providers/modules/lingva.py::Provider |
| Secret Service keyring | servizio o API | dialect/providers/settings.py:12 |  | dialect/providers/settings.py::ProviderSettings |
| GNOME Shell | servizio o API | dialect/search_provider/app.drey.Dialect.SearchProvider.ini:1, dialect/search_provider/search_provider.in:53 |  | dialect/search_provider/search_provider.in::TranslateServiceApplication |
|  | servizio o API | .github/workflows/CI.yml:1 | github.actions | .github/workflows/CI.yml |
|  | servizio o API | subprojects/blueprint-compiler.wrap:3, build-aux/flatpak/app.drey.Dialect.json:24, build-aux/flatpak/app.drey.Dialect.json:36 | gitlab | subprojects/blueprint-compiler.wrap, build-aux/flatpak/app.drey.Dialect.json |
| PyPI | servizio o API | build-aux/flatpak/pypi-dependencies.json:15 |  | build-aux/flatpak/pypi-dependencies.json |

## 9. Entry points

### route

None.

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| dialect | dialect/dialect.in | dialect/dialect.in:33 | configured Python launcher installed as bin/dialect; loads the GResource and calls dialect.main.main |
| dialect | dialect/main.py::main | dialect/main.py:200 | runs the Dialect Adw.Application on the GLib asyncio loop |
| dialect | dialect/search_provider/search_provider.in::main | dialect/search_provider/search_provider.in:304 | configured script installed in pkgdatadir; runs the D-Bus search provider service |

### command

| module | what | handler | at |
| --- | --- | --- | --- |
| dialect | dialect --selection (-n) | dialect/main.py::Dialect.process_command_line | dialect/main.py:48 |
| dialect | dialect --text (-t) | dialect/main.py::Dialect.process_command_line | dialect/main.py:55 |
| dialect | dialect --src (-s) | dialect/main.py::Dialect.process_command_line | dialect/main.py:56 |
| dialect | dialect --dest (-d) | dialect/main.py::Dialect.process_command_line | dialect/main.py:58 |

### screen

| module | title | template | at |
| --- | --- | --- | --- |
| dialect | Dialect main window | dialect/window.blp | dialect/window.blp:40 |
| dialect | Preferences | dialect/preferences.ui | dialect/preferences.ui:3 |
| dialect | Provider Preferences | dialect/widgets/provider_preferences.blp | dialect/widgets/provider_preferences.blp:4 |
| dialect | Keyboard Shortcuts | dialect/shortcuts.blp | dialect/shortcuts.blp:3 |
| dialect | About | data/app.drey.Dialect.metainfo.xml.in.in | dialect/main.py:186 |

### action

| module | label | in | at | handler |
| --- | --- | --- | --- | --- |
| dialect | Translate | dialect/window.blp | dialect/window.blp:414 | dialect/window.py::DialectWindow._on_translation |
| dialect | Back in history | dialect/window.blp | dialect/window.blp:249 | dialect/window.py::DialectWindow._on_back_action |
| dialect | Forward in history | dialect/window.blp | dialect/window.blp:257 | dialect/window.py::DialectWindow._on_forward_action |
| dialect | Switch languages | dialect/window.blp | dialect/window.blp:274 | dialect/window.py::DialectWindow._on_switch_action |
| dialect | Clear source text | dialect/window.blp | dialect/window.blp:379 | dialect/window.py::DialectWindow._on_clear_action |
| dialect | Paste | dialect/window.blp | dialect/window.blp:385 | dialect/window.py::DialectWindow._on_paste_action |
| dialect | Listen to source | dialect/window.blp | dialect/window.blp:391 | dialect/window.py::DialectWindow._on_src_listen_action |
| dialect | Copy translation | dialect/window.blp | dialect/window.blp:495 | dialect/window.py::DialectWindow._on_copy_action |
| dialect | Suggest translation | dialect/window.blp | dialect/window.blp:503 | dialect/window.py::DialectWindow._on_suggest_action |
| dialect | Listen to translation | dialect/window.blp | dialect/window.blp:509 | dialect/window.py::DialectWindow._on_dest_listen_action |
| dialect | Cancel suggestion | dialect/window.blp | dialect/window.blp:527 | dialect/window.py::DialectWindow._on_suggest_cancel_action |
| dialect | Save suggestion | dialect/window.blp | dialect/window.blp:534 | dialect/window.py::DialectWindow._on_suggest_ok_action |
| dialect | Retry loading the translator | dialect/window.blp | dialect/window.blp:95 | dialect/window.py::DialectWindow._on_retry_load_translator_clicked |
| dialect | Remove key and reload | dialect/window.blp | dialect/window.blp:136 | dialect/window.py::DialectWindow._on_remove_key_and_reload_clicked |
| dialect | Translator | dialect/preferences.ui | dialect/preferences.ui:18 | dialect/preferences.py::DialectPreferencesDialog._switch_translator |
| dialect | Text-to-speech | dialect/preferences.ui | dialect/preferences.ui:50 | dialect/preferences.py::DialectPreferencesDialog._switch_tts |
| dialect | Instance URL apply | dialect/widgets/provider_preferences.blp | dialect/widgets/provider_preferences.blp:25 | dialect/widgets/provider_preferences.py::ProviderPreferences._on_instance_apply |
| dialect | API Key apply | dialect/widgets/provider_preferences.blp | dialect/widgets/provider_preferences.blp:56 | dialect/widgets/provider_preferences.py::ProviderPreferences._on_api_key_apply |
| dialect | Reset API Key | dialect/widgets/provider_preferences.blp | dialect/widgets/provider_preferences.blp:66 | dialect/widgets/provider_preferences.py::ProviderPreferences._on_reset_api_key |
| dialect | app.preferences | dialect/main.py | dialect/main.py:139 | dialect/main.py::Dialect._on_preferences |
| dialect | app.about | dialect/main.py | dialect/main.py:143 | dialect/main.py::Dialect._on_about |
| dialect | app.pronunciation | dialect/main.py | dialect/main.py:135 | dialect/main.py::Dialect._on_pronunciation |
| dialect | app.quit | dialect/main.py | dialect/main.py:147 | dialect/main.py::Dialect._on_quit |

### ipc

| module | what | handler | at |
| --- | --- | --- | --- |
| dialect | org.gnome.Shell.SearchProvider2.GetInitialResultSet | dialect/search_provider/search_provider.in::TranslateServiceApplication.GetInitialResultSet | dialect/search_provider/search_provider.in:54 |
| dialect | org.gnome.Shell.SearchProvider2.GetSubsearchResultSet | dialect/search_provider/search_provider.in::TranslateServiceApplication.GetSubsearchResultSet | dialect/search_provider/search_provider.in:58 |
| dialect | org.gnome.Shell.SearchProvider2.GetResultMetas | dialect/search_provider/search_provider.in::TranslateServiceApplication.GetResultMetas | dialect/search_provider/search_provider.in:63 |
| dialect | org.gnome.Shell.SearchProvider2.ActivateResult | dialect/search_provider/search_provider.in::TranslateServiceApplication.ActivateResult | dialect/search_provider/search_provider.in:67 |
| dialect | org.gnome.Shell.SearchProvider2.LaunchSearch | dialect/search_provider/search_provider.in::TranslateServiceApplication.LaunchSearch | dialect/search_provider/search_provider.in:72 |
| dialect | D-Bus activation of app.drey.Dialect (dialect --gapplication-service) | dialect/main.py::Dialect | data/app.drey.Dialect.service.in:3 |
| dialect | D-Bus activation of app.drey.Dialect.SearchProvider | dialect/search_provider/search_provider.in::main | dialect/search_provider/app.drey.Dialect.SearchProvider.service.in:3 |

### test

| module | what | at | runner |
| --- | --- | --- | --- |
| dialect | Validate desktop file (desktop-file-validate) | data/meson.build:18 | meson test |
| dialect | Validate appstream file (appstreamcli validate --no-net) | data/meson.build:40 | meson test |
| dialect | Validate schema file (glib-compile-schemas --strict --dry-run) | data/meson.build:58 | meson test |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| gcp.translate | loads the language list from /translate_a/l | dialect/providers/modules/google.py:254 |
| gcp.translate | posts the batchexecute translation RPC | dialect/providers/modules/google.py:312 |
| gcp.translate | requests speech audio through gTTS | dialect/providers/modules/google.py:432 |
| deepl | gets source and target languages from /v2/languages | dialect/providers/modules/deepl.py:69 |
| deepl | validates an API key with /v2/languages | dialect/providers/modules/deepl.py:84 |
| deepl | posts a translation to /v2/translate | dialect/providers/modules/deepl.py:100 |
| deepl | gets character usage from /v2/usage | dialect/providers/modules/deepl.py:113 |
| Bing Translator | gets the translator page and scrapes languages and tokens | dialect/providers/modules/bing.py:56 |
| Bing Translator | posts a translation to /ttranslatev3 | dialect/providers/modules/bing.py:108 |
| Yandex Translate | gets the translate.yandex.com page for languages | dialect/providers/modules/yandex.py:53 |
| Yandex Translate | posts a translation to /api/v1/tr.json/translate | dialect/providers/modules/yandex.py:82 |
| Kagi Translate | validates the API key | dialect/providers/modules/kagi.py:56 |
| Kagi Translate | gets the language list | dialect/providers/modules/kagi.py:65 |
| Kagi Translate | posts a translation | dialect/providers/modules/kagi.py:83 |
| LibreTranslate | validates an instance with /spec | dialect/providers/modules/libretrans.py:61 |
| LibreTranslate | validates an API key with /detect | dialect/providers/modules/libretrans.py:79 |
| LibreTranslate | gets /frontend/settings and /languages | dialect/providers/modules/libretrans.py:85 |
| LibreTranslate | posts a translation to /translate | dialect/providers/modules/libretrans.py:117 |
| LibreTranslate | posts a suggestion to /suggest | dialect/providers/modules/libretrans.py:138 |
| Lingva Translate | validates an instance | dialect/providers/modules/lingva.py:53 |
| Lingva Translate | gets the language list | dialect/providers/modules/lingva.py:64 |
| Lingva Translate | gets a translation | dialect/providers/modules/lingva.py:89 |
| Lingva Translate | gets speech audio | dialect/providers/modules/lingva.py:112 |
| Secret Service keyring | looks up the provider API key | dialect/providers/settings.py:65 |
| Secret Service keyring | stores the provider API key | dialect/providers/settings.py:77 |
| Secret Service keyring | clears the provider API key | dialect/providers/settings.py:88 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| gsettings/app.drey.Dialect | GSettings schema app.drey.Dialect at /app/drey/Dialect/ (window-size, color-scheme, live-translation, sp-translation, show-pronunciation, src-auto, translate-accel, custom-default-font-size, default-font-size) | data/app.drey.Dialect.gschema.xml.in:3 | entità | dialect/settings.py:80, dialect/settings.py:151, dialect/settings.py:159, dialect/settings.py:167, dialect/settings.py:179, dialect/settings.py:187, dialect/settings.py:106, dialect/settings.py:115, dialect/preferences.py:46, dialect/widgets/theme_switcher.py:55 | dialect/settings.py:74, dialect/settings.py:97, dialect/settings.py:102, dialect/settings.py:111, dialect/settings.py:147, dialect/settings.py:155, dialect/settings.py:163, dialect/settings.py:171, dialect/settings.py:183 |
| gsettings/app.drey.Dialect.translators | GSettings child translators (list, active; active defaults to google) | data/app.drey.Dialect.gschema.xml.in:40, data/app.drey.Dialect.gschema.xml.in:54 | entità | dialect/settings.py:55, dialect/settings.py:69 | dialect/settings.py:51, dialect/settings.py:59 |
| gsettings/app.drey.Dialect.tts | GSettings child tts (list, active) | data/app.drey.Dialect.gschema.xml.in:39, data/app.drey.Dialect.gschema.xml.in:78 | entità | dialect/settings.py:142 | dialect/settings.py:131 |
| gsettings/app.drey.Dialect.translator | relocatable GSettings schema per provider at /app/drey/Dialect/translators/<name>/ (init, src-langs, dest-langs, instance-url, legacy api-key) | data/app.drey.Dialect.gschema.xml.in:59, dialect/providers/settings.py:34 | entità | dialect/providers/settings.py:48, dialect/providers/settings.py:103, dialect/providers/settings.py:112, dialect/providers/settings.py:60 | dialect/providers/settings.py:44, dialect/providers/settings.py:58, dialect/providers/settings.py:99, dialect/providers/settings.py:108 |
| keyring/provider-api-key | Secret Service item per provider (schema app.drey.Dialect, attribute provider) in the default collection | dialect/providers/settings.py:12 | servizio o API | dialect/providers/settings.py:77, dialect/providers/settings.py:88 | dialect/providers/settings.py:65 |
| files/speech-temp | NamedTemporaryFile holding downloaded speech audio, played by GStreamer | dialect/providers/modules/google.py:430, dialect/providers/modules/lingva.py:115 | filesystem | dialect/providers/modules/google.py:433, dialect/providers/modules/lingva.py:117 | dialect/window.py:890 |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| data/app.drey.Dialect.gschema.xml.in:4 | window-size | dialect/settings.py:74 |
| data/app.drey.Dialect.gschema.xml.in:7 | color-scheme | dialect/settings.py:147, dialect/widgets/theme_switcher.py:55 |
| data/app.drey.Dialect.gschema.xml.in:15 | live-translation | dialect/settings.py:155 |
| data/app.drey.Dialect.gschema.xml.in:18 | sp-translation | dialect/settings.py:163 |
| data/app.drey.Dialect.gschema.xml.in:21 | show-pronunciation | dialect/settings.py:171 |
| data/app.drey.Dialect.gschema.xml.in:24 | src-auto | dialect/settings.py:183 |
| data/app.drey.Dialect.gschema.xml.in:27 | translate-accel | dialect/settings.py:97 |
| data/app.drey.Dialect.gschema.xml.in:31 | custom-default-font-size | dialect/settings.py:102 |
| data/app.drey.Dialect.gschema.xml.in:34 | default-font-size | dialect/settings.py:111 |
| data/app.drey.Dialect.gschema.xml.in:48, data/app.drey.Dialect.gschema.xml.in:55 | translators.active | dialect/settings.py:59 |
| data/app.drey.Dialect.gschema.xml.in:48, data/app.drey.Dialect.gschema.xml.in:79 | tts.active | dialect/settings.py:131 |
| data/app.drey.Dialect.gschema.xml.in:63 | translator.src-langs | dialect/providers/settings.py:99 |
| data/app.drey.Dialect.gschema.xml.in:66 | translator.dest-langs | dialect/providers/settings.py:108 |
| data/app.drey.Dialect.gschema.xml.in:69 | translator.instance-url | dialect/providers/settings.py:44 |
| data/app.drey.Dialect.gschema.xml.in:72 | translator.api-key | dialect/providers/settings.py:58 |
| meson_options.txt:1 | profile | meson.build:17 |
| dialect/dialect.in:15 | MESON_BUILD_ROOT | dialect/dialect.in:15 |
| dialect/dialect.in:18 | MESON_SOURCE_ROOT | dialect/dialect.in:18 |
| dialect/dialect.in:20 | XDG_DATA_DIRS | dialect/dialect.in:20 |
| dialect/preferences.py:85 | XDG_CURRENT_DESKTOP | dialect/preferences.py:85 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | from_docs | in_daodan | also_in | needs | shell | note | before | surface | port | configured_in | runner | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | Dialect |  | . | uv, sync | project | dichiarato | CONTRIBUTING.md:5 | uv sync | Creates the uv virtual environment with the Python runtime and dev dependencies (gtts, beautifulsoup4, pygobject-stubs, ruff, ty) for editing and linting. | yes | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | dialect |  | . | pip, install, gtts | project | dichiarato | README.md:74 | pip install gtts | Installs the gTTS Python package needed by the Google text-to-speech provider before a Meson build. | yes | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | dialect |  | . | git, clone, --recurse-submodules, https://github.com/dialect-app/dialect.git | project | dichiarato | README.md:80 | git clone --recurse-submodules | Clones the repository with the po translations submodule that the Meson build includes. | yes | not measured | README.md:89 |  |  |  |  |  |  |  |  |  |
| prepares | dialect |  | . | meson, builddir, --prefix=/usr/local | project | dichiarato | README.md:82 | meson builddir --prefix=/usr/local | Configures a system-wide Meson build directory under /usr/local. | yes | not measured |  | `{"tools": [{"name": "meson", "at": "README.md:66"}, {"name": "blueprint-compiler", "at": "dialect/meson.build:17"}]}` |  |  |  |  |  |  |  |  |
| prepares | dialect |  | . | meson, builddir | project | dichiarato | README.md:91 | meson builddir | Configures a Meson build directory for a local developer install. | yes | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | dialect |  | . | meson, configure, builddir, -Dprefix=$(pwd)/builddir/testdir | project | dichiarato | README.md:92 | meson configure builddir -Dprefix=$(pwd)/builddir/testdir | Points the install prefix inside the build directory so the app can run without a system install. | yes | not measured |  |  | yes |  |  |  |  |  |  |  |
| prepares | dialect |  | . | pip3, install, --verbose, --exists-action=i, --no-index, --find-links=file://${PWD}, --prefix=${FLATPAK_DEST}, beautifulsoup4, --no-build-isolation | project | dichiarato | build-aux/flatpak/pypi-dependencies.json:10 | pip3 install --verbose --exists-action=i --no-index | Installs Beautiful Soup and its dependencies from the downloaded wheels into the Flatpak. |  | not measured |  | `{"env": [{"name": "FLATPAK_DEST", "at": "build-aux/flatpak/pypi-dependencies.json:10"}]}` | yes | runs inside the flatpak-builder sandbox on wheels downloaded by the manifest |  |  |  |  |  |  |
| prepares | dialect |  | . | pip3, install, --verbose, --exists-action=i, --no-index, --find-links=file://${PWD}, --prefix=${FLATPAK_DEST}, gtts, --no-build-isolation | project | dichiarato | build-aux/flatpak/pypi-dependencies.json:34 | pip3 install --verbose --exists-action=i --no-index | Installs gTTS and its dependencies from the downloaded wheels into the Flatpak. |  | not measured |  | `{"env": [{"name": "FLATPAK_DEST", "at": "build-aux/flatpak/pypi-dependencies.json:34"}]}` | yes | runs inside the flatpak-builder sandbox on wheels downloaded by the manifest |  |  |  |  |  |  |
| builds | dialect |  | . | sudo, ninja, -C, builddir, install | project | dichiarato | README.md:83 | sudo ninja -C builddir install | Builds the Blueprint UI, GResource and configured scripts and installs Dialect system-wide. | yes | not measured |  |  |  |  | `[{"root": ".", "argv": ["meson", "builddir", "--prefix=/usr/local"], "declared_in": "README.md:82"}]` |  |  |  |  |  |
| builds | dialect |  | . | ninja, -C, builddir, install | project | dichiarato | README.md:93 | ninja -C builddir install | Builds and installs Dialect into builddir/testdir for a local run. | yes | not measured |  |  |  |  | `[{"root": ".", "argv": ["meson", "builddir"], "declared_in": "README.md:91"}, {"root": ".", "argv": ["meson", "configure", "builddir", "-Dprefix=$(pwd)/builddir/testdir"], "declared_in": "README.md:92"}]` |  |  |  |  |  |
| starts | dialect | Translation app | . | ninja, -C, builddir, run | project | dichiarato | README.md:94 | ninja -C builddir run | Starts the Dialect window through the Meson run target from the local install. | yes | not measured |  |  |  |  | `[{"root": ".", "argv": ["meson", "builddir"], "declared_in": "README.md:91"}, {"root": ".", "argv": ["meson", "configure", "builddir", "-Dprefix=$(pwd)/builddir/testdir"], "declared_in": "README.md:92"}, {"root": ".", "argv": ["ninja", "-C", "builddir", "install"], "declared_in": "README.md:93"}]` | desktop |  | dialect/meson.build:53 |  |  |
| starts | dialect | Translation app | . | dialect | project | dichiarato | data/app.drey.Dialect.desktop.in.in:8 | Exec=dialect | Starts the installed Dialect app from its desktop entry. |  | not measured |  |  |  |  |  | desktop |  |  |  |  |
| starts | dialect | Translation app | . | @bindir@/dialect, --gapplication-service | project | dichiarato | data/app.drey.Dialect.service.in:3 | Exec=@bindir@/dialect --gapplication-service | D-Bus activation of the app as app.drey.Dialect (the desktop entry is DBusActivatable). |  | not measured |  |  |  |  |  | desktop |  |  |  |  |
| starts | dialect | Search provider | . | @pkgdatadir@/search_provider | project | dichiarato | dialect/search_provider/app.drey.Dialect.SearchProvider.service.in:3 | Exec=@pkgdatadir@/search_provider | D-Bus activation of the GNOME Shell search provider service app.drey.Dialect.SearchProvider. |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | dialect |  | . | meson, test, -C, builddir | convention | dichiarato | data/meson.build:18 | test('Validate desktop file' | Runs the three Meson tests that validate the desktop file, the AppStream metainfo and the GSettings schema. |  | not measured | data/meson.build:40, data/meson.build:58 |  |  |  | `[{"root": ".", "argv": ["meson", "builddir"], "declared_in": "README.md:91"}]` |  |  |  | meson test | integration |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | port | rests_on | in_daodan | whole_system | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | dialect | Translation app | . | flatpak, run, app.drey.Dialect | proposal | proposto | Starts the installed Flatpak build of Dialect. | The manifest declares the Flatpak id app.drey.Dialect and the command dialect; flatpak run starts that command. | desktop |  | build-aux/flatpak/app.drey.Dialect.json:2, build-aux/flatpak/app.drey.Dialect.json:6 | not measured |  |  |
| starts |  | Translation app | . | dialect | proposal | proposto | Starts the whole system: the Dialect window, with the search provider activated by D-Bus when GNOME Shell searches. | The system is one desktop app plus a search provider that the session bus activates on demand from its service file; only the system install of README.md:82-83 puts that file and the search provider where the session bus and GNOME Shell look, which the local testdir prefix of the run target does not, so the whole system is the installed dialect command. | desktop |  | README.md:82, README.md:83, data/app.drey.Dialect.desktop.in.in:8, dialect/search_provider/meson.build:1, dialect/search_provider/app.drey.Dialect.SearchProvider.service.in:3 | not measured | yes | `[{"root": ".", "argv": ["meson", "builddir", "--prefix=/usr/local"], "declared_in": "README.md:82"}, {"root": ".", "argv": ["sudo", "ninja", "-C", "builddir", "install"], "declared_in": "README.md:83"}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MESON_BUILD_ROOT | When set (by Meson's run target), the launcher disables bytecode writes, adds MESON_SOURCE_ROOT to sys.path and prepends the build data directory to XDG_DATA_DIRS. | no | dialect | starts | dialect/dialect.in:15 | no | running from the build directory |  |  |
| MESON_SOURCE_ROOT | Source directory added to the Python path when the launcher runs from the build tree. | no | dialect | starts | dialect/dialect.in:18 | no | running from the build directory |  |  |
| XDG_DATA_DIRS | Data directories the launcher extends so GSettings schemas and icons are found. | no | dialect | starts | dialect/dialect.in:20 | no |  | dialect/dialect.in:20 |  |
| XDG_CURRENT_DESKTOP | Hides the search provider option unless the desktop is GNOME. | no | dialect | starts | dialect/preferences.py:85 | no | search provider preference row |  |  |
| FLATPAK_DEST | Install prefix given by flatpak-builder to the pip3 build commands. | no | dialect | prepares | build-aux/flatpak/pypi-dependencies.json:10, build-aux/flatpak/pypi-dependencies.json:34 | yes |  |  |  |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Provider Preferences | api key | Adw.PasswordEntryRow api_key_entry | A DeepL API key, kept in the keyring, is required to translate with DeepL. | DeepL | dialect/widgets/provider_preferences.blp:51 | dialect/widgets/provider_preferences.py:179 | `{"from": "external", "env": [], "at": null}` | Provider API key setup, API character usage |
|  | Provider Preferences | api key | Adw.PasswordEntryRow api_key_entry | A Kagi API key, kept in the keyring, is required to translate with Kagi Translate. | Kagi Translate | dialect/widgets/provider_preferences.blp:51 | dialect/widgets/provider_preferences.py:179 | `{"from": "external", "env": [], "at": null}` | Provider API key setup |
|  | Provider Preferences | api key | Adw.PasswordEntryRow api_key_entry | An API key of the chosen LibreTranslate instance, asked only when that instance requires one. | LibreTranslate | dialect/widgets/provider_preferences.blp:51 | dialect/widgets/provider_preferences.py:179 | `{"from": "external", "env": [], "at": null}` | Provider API key setup |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Translations submodule po | git submodule https://github.com/dialect-app/po is not checked out; its meson.build and catalogues cannot be read. |
| Which provider modules exist at run time | dialect/providers/__init__.py imports every module of dialect/providers/modules with pkgutil at start; the list is the folder content, not a declaration. |
| Generated UI and configured files | window.ui, shortcuts.ui and widgets/*.ui are produced by blueprint-compiler, and dialect, define.py and search_provider are configured from .in templates at build time; only their sources are in the repository. |

### Of the graph

| what | class |
| --- | --- |
| po submodule (https://github.com/dialect-app/po) is not checked out: po/meson.build and the gettext catalogues used by subdir('po') and data/meson.build cannot be read | outside_repository |
| Translation and TTS providers are discovered at run time by pkgutil.iter_modules over dialect/providers/modules; the provider list is the folder content | dynamic_dispatch |
| window.ui, shortcuts.ui and widgets/*.ui are generated by blueprint-compiler from .blp files; the GResource bundle and the configured dialect, define.py and search_provider scripts exist only after the Meson build | generated_code |
| The callers of the D-Bus SearchProvider2 interface and of the app's D-Bus activation (GNOME Shell, desktop launchers) are outside the repository | no_caller_in_repository |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| dialect | no Python unit tests | the only tests are the three Meson validation tests of the desktop, AppStream and GSettings files | no_unit_tests |
| dialect | the Translation app and the Search provider have no interface tests | no UI test runner, file or command exists in the repository | no_ui_tests |
| dialect | no debug command for the app or the search provider | neither the README, Meson nor the Flatpak manifests declare one, and none can be proposed from a file of the project | no_debug |
| Dialect | the uv virtual project Dialect is not started directly | pyproject.toml and uv.lock (source = { virtual = "." } at uv.lock:156) manage the dev environment and tooling; the app and search provider are built and started through the Meson unit dialect | not_started |
| Dialect | no Python tests declared for the uv project Dialect | pyproject.toml declares no test runner or test suite; the only tests are the three Meson validation tests under dialect | no_tests |
| Dialect | ruff check --select I --fix && ruff format (CONTRIBUTING.md:14); codespell (.github/workflows/CI.yml:11); uv export --no-emit-workspace --no-dev --no-annotate --no-hashes --output-file requirements.txt (requirements.txt:2) | lint, import sorting, formatting and dependency export are none of the five kinds | other_kind |
| dialect | the CI Flatpak build and its tests run inside bilelmoussaoui/flatpak-github-actions/flatpak-builder@v6 (.github/workflows/CI.yml:22) | the action's commands live in another repository; the workflow only passes the Devel manifest and run-tests | outside_repository |
| dialect | po submodule https://github.com/dialect-app/po | its Meson file and catalogues are needed by subdir('po') (meson.build:68) and are not in the checkout | outside_repository |
| dialect | translations with DeepL and Kagi Translate | both providers require a real API key of the external service; Google, Bing, Yandex, Lingva and the default LibreTranslate instance need none | external_account_required |
