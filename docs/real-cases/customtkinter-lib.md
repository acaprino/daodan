# CustomTkinter (`customtkinter-lib`)

Written by `python tests/references/case_pages.py` from the references in `examples/customtkinter-lib/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/TomSchimansky/CustomTkinter |
| commit | 33a77cb1dbe40a7d869d7d13567090e21e8846af |
| licence | MIT AND Apache-2.0 (bundled Roboto fonts) |
| why | Python desktop widget library with Tkinter event loops, themed canvas rendering, appearance and DPI tracking, optional Pillow-backed images, runnable desktop examples, script-based GUI tests, and a setuptools build. LICENSE and the setup.cfg classifier say MIT, while the setup.cfg license field says CC0. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 21 |
| flows | 9 |
| flow steps | 32 |
| modules | 1 |
| entry points | 20 |
| routes joined to callers | 0 |
| external calls | 6 |
| stores | 4 |
| declared commands | 4 |
| proposed commands | 13 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | evidence | family | registry | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CustomTkinter | applicazione |  |  | Python library and asset package for themed desktop interfaces. | `[{"at": "customtkinter/__init__.py:40", "has": "from .windows import CTk"}]` | customtkinter, pyproject.toml, setup.cfg |  |  |  |  |  |
| Desktop examples and showroom | schermata |  | CustomTkinter | Widget showroom and example desktop windows. | `[{"at": "customtkinter/__init__.py:92", "has": "def run_showroom"}, {"at": "examples/simple_example.py:72", "has": "app.mainloop()"}]` | examples, customtkinter/__init__.py |  |  |  |  |  |
| Widgets and window classes | funzionalità |  | CustomTkinter | Window classes and widgets handle interaction, geometry and styling. | `[{"at": "customtkinter/windows/ctk_tk.py:18", "has": "class CTk("}, {"at": "customtkinter/windows/widgets/ctk_button.py:13", "has": "class CTkButton("}]` | customtkinter/windows/ctk_tk.py, customtkinter/windows/ctk_toplevel.py, customtkinter/windows/widgets/ctk_button.py, customtkinter/windows/widgets/core_widget_classes |  |  |  |  |  |
| Tk canvas rendering | funzionalità |  | CustomTkinter | DrawEngine uses Tk canvases with platform-selected paths for rounded controls. | `[{"at": "customtkinter/windows/widgets/core_rendering/draw_engine.py:127", "has": "return self.__draw_rounded_rect_with_border_polygon_shapes"}]` | customtkinter/windows/widgets/core_rendering |  |  |  |  |  |
| Theme manager | funzionalità |  | CustomTkinter | Loads named or custom theme JSON and selects platform-specific defaults. | `[{"at": "customtkinter/windows/widgets/theme/theme_manager.py:21", "has": "cls.theme = json.load(f)"}, {"at": "customtkinter/windows/widgets/theme/theme_manager.py:34", "has": "cls.theme[key] = cls.theme[key][\"macOS\"]"}]` | customtkinter/windows/widgets/theme/theme_manager.py |  |  |  |  |  |
| Appearance mode tracker | funzionalità |  | CustomTkinter | Tracks explicit or system light/dark mode and notifies registered widgets. | `[{"at": "customtkinter/windows/widgets/appearance_mode/appearance_mode_tracker.py:48", "has": "darkdetect.theme()"}, {"at": "customtkinter/windows/widgets/appearance_mode/appearance_mode_tracker.py:87", "has": "cls.update_callbacks()"}]` | customtkinter/windows/widgets/appearance_mode |  |  |  |  |  |
| DPI and scaling tracker | funzionalità |  | CustomTkinter | Combines widget/window scaling settings with per-window DPI and notifies subscribers. | `[{"at": "customtkinter/windows/widgets/scaling/scaling_tracker.py:22", "has": "* cls.widget_scaling"}, {"at": "customtkinter/windows/widgets/scaling/scaling_tracker.py:164", "has": "GetDpiForMonitor"}]` | customtkinter/windows/widgets/scaling |  |  |  |  |  |
| Font registration | funzionalità |  | CustomTkinter | Registers bundled fonts on Windows and copies them into the Linux user font directory. | `[{"at": "customtkinter/windows/widgets/font/font_manager.py:53", "has": "cls.windows_load_font"}, {"at": "customtkinter/windows/widgets/font/font_manager.py:58", "has": "shutil.copy"}]` | customtkinter/windows/widgets/font |  |  |  |  |  |
| Scaled image adapter | funzionalità |  | CustomTkinter | Caches Tk-compatible light and dark images by their scaled size. | `[{"at": "customtkinter/windows/widgets/image/ctk_image.py:101", "has": "ImageTk.PhotoImage(self._light_image.resize"}, {"at": "customtkinter/windows/widgets/image/ctk_image.py:111", "has": "def create_scaled_photo_image"}]` | customtkinter/windows/widgets/image |  |  |  |  |  |
| Desktop test scripts | altro |  | CustomTkinter | Direct assertion harnesses and visual checks for windows and widgets. | `[{"at": "test/unit_tests/test_all.py:5", "has": "TestCTk().main()"}, {"at": "test/unit_tests/test_ctk.py:42", "has": "assert self.root_ctk.current_width"}]` | test |  |  |  |  |  |
| Setuptools packaging | altro |  | CustomTkinter | PEP 517 setuptools backend and packaging configuration include theme, icon and font assets. | `[{"at": "pyproject.toml:3", "has": "setuptools.build_meta"}, {"at": "MANIFEST.in:5", "has": "include customtkinter/assets/themes/*"}]` | pyproject.toml, setup.cfg, MANIFEST.in |  |  |  |  |  |
| Desktop user | attore | external |  | Interacts with desktop controls in the example or host application. | `[{"at": "customtkinter/windows/widgets/ctk_button.py:129", "has": "\"<ButtonRelease-1>\""}]` |  | customtkinter/windows/widgets/ctk_button.py:129 |  |  |  |  |
| Application developer | attore | external |  | Imports the package and runs local demos, tests or release builds. | `[{"at": "Readme.md:69", "has": "import customtkinter"}, {"at": "dev-proces.md:24", "has": "python -m build"}]` |  | Readme.md:69, dev-proces.md:24 |  |  |  |  |
| Tkinter desktop toolkit | servizio o API | external |  | Local Tk widget, canvas and main-loop API shipped with supported Python installations. | `[{"at": "customtkinter/windows/ctk_tk.py:1", "has": "import tkinter"}, {"at": "customtkinter/windows/ctk_tk.py:170", "has": "super().mainloop"}]` |  | customtkinter/windows/ctk_tk.py:1, customtkinter/windows/ctk_tk.py:170 | provider | tkinter | desktop rendering and event delivery | local Python API |
| Windows display API | servizio o API | external |  | Windows APIs for monitor DPI and private font registration. | `[{"at": "customtkinter/windows/widgets/scaling/scaling_tracker.py:164", "has": "GetDpiForMonitor"}, {"at": "customtkinter/windows/widgets/font/font_manager.py:41", "has": "AddFontResourceExW"}]` |  | customtkinter/windows/widgets/scaling/scaling_tracker.py:164, customtkinter/windows/widgets/font/font_manager.py:41 | provider |  | system DPI and font registration | ctypes calls to Windows DLLs |
| darkdetect appearance provider | servizio o API | external |  | Python dependency reporting the system appearance mode. | `[{"at": "customtkinter/windows/widgets/appearance_mode/appearance_mode_tracker.py:48", "has": "darkdetect.theme()"}]` |  | customtkinter/windows/widgets/appearance_mode/appearance_mode_tracker.py:48 | provider |  | system theme detection | local Python API |
| Pillow image toolkit | servizio o API | external |  | Optional image decoding, resizing and conversion to Tk PhotoImage. | `[{"at": "customtkinter/windows/widgets/image/ctk_image.py:3", "has": "from PIL import Image, ImageTk"}]` |  | customtkinter/windows/widgets/image/ctk_image.py:3 | provider | pillow | image decoding and scaling | local Python API |
| Theme JSON resources | filesystem | external |  | Bundled named themes and optional caller-supplied JSON path. | `[{"at": "customtkinter/windows/widgets/theme/theme_manager.py:20", "has": "f\"{theme_name_or_path}.json\""}, {"at": "customtkinter/windows/widgets/theme/theme_manager.py:23", "has": "open(theme_name_or_path"}]` |  | customtkinter/windows/widgets/theme/theme_manager.py:20, customtkinter/windows/widgets/theme/theme_manager.py:23 |  |  |  |  |
| Bundled fonts | filesystem | external |  | Roboto and shape-font files bundled in the Python package. | `[{"at": "customtkinter/windows/widgets/font/__init__.py:14", "has": "Roboto-Regular.ttf"}, {"at": "customtkinter/windows/widgets/font/__init__.py:18", "has": "CustomTkinter_shapes_font.otf"}]` |  | customtkinter/windows/widgets/font/__init__.py:14, customtkinter/windows/widgets/font/__init__.py:18 |  |  |  |  |
| Linux per-user font directory | filesystem | external |  | Linux user font directory receiving copied bundled fonts. | `[{"at": "customtkinter/windows/widgets/font/font_manager.py:9", "has": "linux_font_path = \"~/.fonts/\""}, {"at": "customtkinter/windows/widgets/font/font_manager.py:58", "has": "shutil.copy"}]` |  | customtkinter/windows/widgets/font/font_manager.py:9, customtkinter/windows/widgets/font/font_manager.py:58 |  |  |  |  |
| Example image files | filesystem | external |  | Bundled images loaded by desktop examples. | `[{"at": "examples/image_example.py:19", "has": "CustomTkinter_logo_single.png"}]` |  | examples/image_example.py:19 |  |  |  |  |

## 4. Flows

### Launch a desktop widget demo

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Application developer, Tkinter desktop toolkit, Desktop examples and showroom, Widgets and window classes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application developer | Runs an example or calls run_showroom. |

**Effects**

| node | what |
| --- | --- |
| Tkinter desktop toolkit | Tk enters the window event loop. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Desktop examples and showroom | showroom startup | attiva | customtkinter/__init__.py:92 | def run_showroom |
| 2 | Desktop examples and showroom | Widgets and window classes | root window construction | chiama | examples/simple_example.py:6 | app = customtkinter.CTk() |
| 3 | Widgets and window classes | Tkinter desktop toolkit | native event loop dispatch | chiama | customtkinter/windows/ctk_tk.py:170 | super().mainloop |

### Handle a button release and redraw the control

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Desktop user, Desktop examples and showroom, Widgets and window classes, Tk canvas rendering, Tkinter desktop toolkit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop user | Releases the pointer over an enabled button. |

**Effects**

| node | what |
| --- | --- |
| Desktop examples and showroom | The demo callback prints the selected value. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Widgets and window classes | button release event | attiva | customtkinter/windows/widgets/ctk_button.py:129 | "<ButtonRelease-1>" |
| 2 | Widgets and window classes | Tk canvas rendering | scaled rounded rectangle geometry | chiama | customtkinter/windows/widgets/ctk_button.py:197 | draw_rounded_rect_with_border |
| 3 | Tk canvas rendering | Tkinter desktop toolkit | polygon drawing | chiama | customtkinter/windows/widgets/core_rendering/draw_engine.py:139 | self._canvas.create_polygon |
| 4 | Widgets and window classes | Desktop examples and showroom | application callback | chiama | customtkinter/windows/widgets/ctk_button.py:564 | self._command() |

### Load a named or custom color theme

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Application developer, Widgets and window classes, Theme manager, Theme JSON resources |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Application developer | Calls set_default_color_theme with a built-in name or file path. |

**Effects**

| node | what |
| --- | --- |
| Widgets and window classes | Widgets use themed style defaults. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Theme manager | theme name or path | chiama | customtkinter/__init__.py:70 | ThemeManager.load_theme |
| 2 | Theme JSON resources | Theme manager | theme JSON input | legge | customtkinter/windows/widgets/theme/theme_manager.py:21 | json.load(f) |
| 3 | Theme manager | Widgets and window classes | platform-filtered defaults | trasferisce | customtkinter/windows/widgets/theme/theme_manager.py:34 | cls.theme[key] = cls.theme[key]["macOS"] |

### Follow changes to the system appearance

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Appearance mode tracker, Widgets and window classes, Tkinter desktop toolkit, darkdetect appearance provider |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Appearance mode tracker | Tk schedules the appearance check while an application window exists. |

**Effects**

| node | what |
| --- | --- |
| Widgets and window classes | Registered widgets receive the changed light or dark mode. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tkinter desktop toolkit | Appearance mode tracker | after callback | attiva | customtkinter/windows/widgets/appearance_mode/appearance_mode_tracker.py:35 | app.after(cls.update_loop_interval, cls.update) |
| 2 | Appearance mode tracker | darkdetect appearance provider | OS appearance query | chiama | customtkinter/windows/widgets/appearance_mode/appearance_mode_tracker.py:48 | darkdetect.theme() |
| 3 | Appearance mode tracker | Widgets and window classes | updated light or dark mode | trasferisce | customtkinter/windows/widgets/appearance_mode/appearance_mode_tracker.py:76 | callback("Dark") |

### Apply monitor DPI and user scaling

| field | value |
| --- | --- |
| area | funzioni principali |
| types | hardware |
| nodes | DPI and scaling tracker, Widgets and window classes, Tkinter desktop toolkit, Windows display API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | DPI and scaling tracker | A Tk timer checks registered windows for DPI changes. |

**Effects**

| node | what |
| --- | --- |
| Widgets and window classes | Window and widget sizes reflect effective scaling. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tkinter desktop toolkit | DPI and scaling tracker | after callback | attiva | customtkinter/windows/widgets/scaling/scaling_tracker.py:83 | window_root.after(100, cls.check_dpi_scaling) |
| 2 | DPI and scaling tracker | Windows display API | Windows monitor DPI query | chiama | customtkinter/windows/widgets/scaling/scaling_tracker.py:164 | GetDpiForMonitor |
| 3 | DPI and scaling tracker | Widgets and window classes | monitor DPI multiplied by user widget scaling | trasferisce | customtkinter/windows/widgets/scaling/scaling_tracker.py:22 | * cls.widget_scaling |

### Render an image for the current appearance and scale

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Application developer, Tkinter desktop toolkit, Desktop examples and showroom, Example image files, Widgets and window classes, Scaled image adapter, Pillow image toolkit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application developer | Runs the image example with Pillow available. |

**Effects**

| node | what |
| --- | --- |
| Tkinter desktop toolkit | A label receives the scaled image selected for its appearance mode. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Desktop examples and showroom | image example startup | attiva | examples/image_example.py:117 | app.mainloop() |
| 2 | Example image files | Desktop examples and showroom | local image data | legge | examples/image_example.py:19 | Image.open |
| 3 | Desktop examples and showroom | Widgets and window classes | example widget uses CTkImage | chiama | examples/image_example.py:19 | customtkinter.CTkImage |
| 4 | Widgets and window classes | Scaled image adapter | widget scaling and mode | chiama | customtkinter/windows/widgets/ctk_button.py:174 | create_scaled_photo_image |
| 5 | Scaled image adapter | Pillow image toolkit | resize and create a Tk photo image | chiama | customtkinter/windows/widgets/image/ctk_image.py:101 | ImageTk.PhotoImage |
| 6 | Scaled image adapter | Tkinter desktop toolkit | scaled photo image in a Tk label | trasferisce | customtkinter/windows/widgets/ctk_button.py:174 | self._image_label.configure |

### Register bundled fonts on desktop systems

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Application developer, Font registration, Bundled fonts, Windows display API, Linux per-user font directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Application developer | Imports the library and triggers font module initialization. |

**Effects**

| node | what |
| --- | --- |
| Font registration | Fonts are available for widget rendering when registration succeeds. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Font registration | font subsystem initialization | attiva | customtkinter/windows/widgets/font/__init__.py:10 | FontManager.init_font_manager() |
| 2 | Bundled fonts | Font registration | Roboto and shape font paths | legge | customtkinter/windows/widgets/font/__init__.py:18 | CustomTkinter_shapes_font.otf |
| 3 | Font registration | Windows display API | private Windows font registration | chiama | customtkinter/windows/widgets/font/font_manager.py:41 | AddFontResourceExW |
| 4 | Font registration | Linux per-user font directory | Linux font copy | scrive | customtkinter/windows/widgets/font/font_manager.py:58 | shutil.copy |

### Run the GUI test harness

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Application developer, Desktop test scripts, Widgets and window classes, Tkinter desktop toolkit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Application developer | Runs the bundled sequential script for CTk, CTkToplevel and CTkButton. |

**Effects**

| node | what |
| --- | --- |
| Desktop test scripts | The scripts exercise actual windows and check selected behavior. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Desktop test scripts | start CTk test runner | attiva | test/unit_tests/test_all.py:5 | TestCTk().main() |
| 2 | Desktop test scripts | Widgets and window classes | create a test root window | chiama | test/unit_tests/test_ctk.py:7 | customtkinter.CTk() |
| 3 | Desktop test scripts | Tkinter desktop toolkit | GUI test event loop | chiama | test/unit_tests/test_ctk.py:16 | self.root_ctk.mainloop() |

### Build the Python distribution

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Application developer, Setuptools packaging, Theme JSON resources, Bundled fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Application developer | Runs the release guide's Python build command from the root. |

**Effects**

| node | what |
| --- | --- |
| Setuptools packaging | The build backend uses package metadata and includes shipped assets. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Setuptools packaging | distribution build command | attiva | dev-proces.md:24 | python -m build |
| 2 | Theme JSON resources | Setuptools packaging | theme bundle inclusion | legge | MANIFEST.in:5 | include customtkinter/assets/themes/* |
| 3 | Bundled fonts | Setuptools packaging | font bundle inclusion | legge | MANIFEST.in:3 | include customtkinter/assets/fonts/Roboto/* |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-project | . | pyproject.toml |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | note | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| customtkinter | library | . | setuptools | pyproject.toml |  | python, toml, ini, json, yaml, markdown | `[{"tool": "python", "version": ">=3.7", "declared_in": "setup.cfg:22"}]` | python, tkinter, setuptools, wheel, darkdetect, pillow, packaging, typing_extensions, tbump | One setuptools distribution defined by setup.cfg and built via pyproject.toml; desktop examples and tests are scripts in that source tree. | no | Python UI library of modern, themed and scalable widgets built on Tkinter. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Tkinter desktop toolkit | servizio o API | customtkinter/windows/ctk_tk.py:1 | tkinter |
| Windows display API | servizio o API | customtkinter/windows/widgets/scaling/scaling_tracker.py:164, customtkinter/windows/widgets/font/font_manager.py:41 |  |
| darkdetect appearance provider | servizio o API | customtkinter/windows/widgets/appearance_mode/appearance_mode_tracker.py:3 |  |
| Pillow image toolkit | servizio o API | customtkinter/windows/widgets/image/ctk_image.py:3 | pillow |

## 9. Entry points

### library

| module | what | symbol | at |
| --- | --- | --- | --- |
| customtkinter | Host application root window | customtkinter/windows/ctk_tk.py::CTk | customtkinter/windows/ctk_tk.py:18 |
| customtkinter | Widget with configured user callbacks | customtkinter/windows/widgets/ctk_button.py::CTkButton | customtkinter/windows/widgets/ctk_button.py:13 |
| customtkinter | Switch between light, dark and system modes | customtkinter/__init__.py::set_appearance_mode | customtkinter/__init__.py:55 |
| customtkinter | Choose a built-in theme or theme file | customtkinter/__init__.py::set_default_color_theme | customtkinter/__init__.py:68 |
| customtkinter | Set widget scaling | customtkinter/__init__.py::set_widget_scaling | customtkinter/__init__.py:73 |
| customtkinter | Set window scaling | customtkinter/__init__.py::set_window_scaling | customtkinter/__init__.py:78 |
| customtkinter | Construct scalable appearance-sensitive images | customtkinter/windows/widgets/image/ctk_image.py::CTkImage | customtkinter/windows/widgets/image/ctk_image.py:8 |
| customtkinter | Open the built-in desktop widget showroom | customtkinter/__init__.py::run_showroom | customtkinter/__init__.py:92 |

### main

| module | what | at |
| --- | --- | --- |
| customtkinter | Simple widget showcase | examples/simple_example.py:72 |
| customtkinter | Complex desktop demo with appearance and scaling controls | examples/complex_example.py:164 |
| customtkinter | Background-image desktop example | examples/example_background_image.py:61 |
| customtkinter | Light and dark image asset example | examples/image_example.py:117 |
| customtkinter | Scrollable checkboxes, radiobuttons and image rows | examples/scrollable_frame_example.py:133 |

### test

| module | what | at | runner | scope |
| --- | --- | --- | --- | --- |
| customtkinter | Runs the CTk, CTkToplevel and CTkButton test harnesses sequentially. | test/unit_tests/test_all.py:5 | python | unit |
| customtkinter | Exercises CTk geometry, scaling, appearance mode and iconification. | test/unit_tests/test_ctk.py:107 | python | unit |
| customtkinter | Exercises window iconification with a button. | test/unit_tests/test_ctk_button.py:38 | python | unit |
| customtkinter | Checks CTkEntry configuration and StringVar binding in a window that needs closing. | test/unit_tests/test_ctk_entry.py:55 | python | unit |
| customtkinter | Opens a visual integration check for widget colors and appearance mode. | test/manual_integration_tests/test_theme_colors.py:85 | python | ui |

### scheduled

| module | what | at |
| --- | --- | --- |
| customtkinter | Schedule appearance polling on the Tk root. | customtkinter/windows/widgets/appearance_mode/appearance_mode_tracker.py:35 |
| customtkinter | Schedule per-window DPI checks. | customtkinter/windows/widgets/scaling/scaling_tracker.py:83 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller | at |
| --- | --- | --- | --- |
| Tkinter desktop toolkit | Run the Tk event loop | customtkinter/windows/ctk_tk.py:170 | customtkinter/windows/ctk_tk.py:170 |
| Tkinter desktop toolkit | Create a Tk canvas polygon for rounded widget geometry | customtkinter/windows/widgets/core_rendering/draw_engine.py:139 | customtkinter/windows/widgets/core_rendering/draw_engine.py:139 |
| Windows display API | Read effective Windows monitor DPI | customtkinter/windows/widgets/scaling/scaling_tracker.py:164 | customtkinter/windows/widgets/scaling/scaling_tracker.py:164 |
| Windows display API | Register a private Windows font | customtkinter/windows/widgets/font/font_manager.py:46 | customtkinter/windows/widgets/font/font_manager.py:46 |
| darkdetect appearance provider | Detect dark or light system appearance | customtkinter/windows/widgets/appearance_mode/appearance_mode_tracker.py:48 | customtkinter/windows/widgets/appearance_mode/appearance_mode_tracker.py:48 |
| Pillow image toolkit | Resize the source and build a Tk photo image | customtkinter/windows/widgets/image/ctk_image.py:101 | customtkinter/windows/widgets/image/ctk_image.py:101 |

## 12. Stores

| store | kind | reads | writes |
| --- | --- | --- | --- |
| theme JSON files | filesystem | customtkinter/windows/widgets/theme/theme_manager.py:21, customtkinter/windows/widgets/theme/theme_manager.py:24 |  |
| bundled font files | filesystem | customtkinter/windows/widgets/font/__init__.py:14, customtkinter/windows/widgets/font/__init__.py:15, customtkinter/windows/widgets/font/__init__.py:18 |  |
| Linux user font directory | filesystem |  | customtkinter/windows/widgets/font/font_manager.py:17, customtkinter/windows/widgets/font/font_manager.py:58 |
| demo image assets | filesystem | examples/image_example.py:19, examples/example_background_image.py:21 |  |

## 13. Configuration

| what | at |
| --- | --- |
| PEP 517 setuptools build backend | pyproject.toml:3 |
| tbump release version configuration | pyproject.toml:8 |
| Supported Python and package discovery configuration | setup.cfg:22 |
| Runtime dependency declarations | setup.cfg:35 |
| Separate development dependency constraints | requirements.txt:1 |
| Include theme, icon and font assets | MANIFEST.in:1 |
| Built-in theme names and custom JSON file handling | customtkinter/windows/widgets/theme/theme_manager.py:11 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | customtkinter | . | python, -m, pip, install, --upgrade, build | project | dichiarato | dev-proces.md:22 | python -m pip install --upgrade build | Installs the build frontend used by the release guide. | not measured | yes |  |
| prepares | customtkinter | . | pip3, install, customtkinter | project | dichiarato | Readme.md:55 | pip3 install customtkinter | Installs the published package from the package index for host applications. | not measured | yes |  |
| prepares | customtkinter | . | pip3, install, customtkinter, --upgrade | project | dichiarato | Readme.md:57 | pip3 install customtkinter --upgrade | Upgrades a published CustomTkinter installation. | not measured | yes |  |
| builds | customtkinter | . | python, -m, build | project | dichiarato | dev-proces.md:24 | python -m build | Builds the source distribution and wheel using the declared setuptools backend. | not measured | yes | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "--upgrade", "build"], "declared_in": "dev-proces.md:22"}]` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | in_daodan | surface | interactive | needs | before | runner | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | customtkinter |  | . | python, -m, pip, install, . | proposal | proposto | Installs the pinned checkout and its runtime requirements into the active environment. | The checkout declares a PEP 517 backend and runtime dependencies, while the README's installation command names the published package. | pyproject.toml:3, setup.cfg:35 | not measured |  |  |  |  |  |  |
| starts | customtkinter | Desktop examples and showroom | . | python, -c, import customtkinter as ctk; ctk.run_showroom() | proposal | proposto | Opens the desktop showroom. | The README invokes the showroom in a Python snippet. This command uses that snippet via the Python interpreter. | Readme.md:97, Readme.md:98, customtkinter/__init__.py:92 | not measured | desktop | yes | `{"tools": [{"name": "Python >=3.7 with Tkinter and a graphical display", "at": "customtkinter/windows/ctk_tk.py:1"}]}` | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "."], "rests_on": ["pyproject.toml:3", "setup.cfg:35"]}]` |  |  |
| starts | customtkinter | Desktop examples and showroom | . | python, examples/simple_example.py | proposal | proposto | Simple widget showcase. | This example instantiates the desktop app and enters its Tk main loop. It has no separate shell script. | examples/simple_example.py:72 | not measured | desktop | yes | `{"tools": [{"name": "Python >=3.7 with Tkinter and a graphical display", "at": "customtkinter/windows/ctk_tk.py:1"}]}` | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "."], "rests_on": ["pyproject.toml:3", "setup.cfg:35"]}]` |  |  |
| starts | customtkinter | Desktop examples and showroom | . | python, examples/complex_example.py | proposal | proposto | Complex desktop demo with appearance and scaling controls. | This example instantiates the desktop app and enters its Tk main loop. It has no separate shell script. | examples/complex_example.py:164 | not measured | desktop | yes | `{"tools": [{"name": "Python >=3.7 with Tkinter and a graphical display", "at": "customtkinter/windows/ctk_tk.py:1"}]}` | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "."], "rests_on": ["pyproject.toml:3", "setup.cfg:35"]}]` |  |  |
| starts | customtkinter | Desktop examples and showroom | . | python, examples/example_background_image.py | proposal | proposto | Background-image desktop example. | This example instantiates the desktop app and enters its Tk main loop. It has no separate shell script. | examples/example_background_image.py:61 | not measured | desktop | yes | `{"tools": [{"name": "Python >=3.7 with Tkinter and a graphical display", "at": "customtkinter/windows/ctk_tk.py:1"}, {"name": "Pillow", "at": "examples/image_example.py:3"}]}` | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "."], "rests_on": ["pyproject.toml:3", "setup.cfg:35"]}]` |  |  |
| starts | customtkinter | Desktop examples and showroom | . | python, examples/image_example.py | proposal | proposto | Light and dark image asset example. | This example instantiates the desktop app and enters its Tk main loop. It has no separate shell script. | examples/image_example.py:117 | not measured | desktop | yes | `{"tools": [{"name": "Python >=3.7 with Tkinter and a graphical display", "at": "customtkinter/windows/ctk_tk.py:1"}, {"name": "Pillow", "at": "examples/image_example.py:3"}]}` | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "."], "rests_on": ["pyproject.toml:3", "setup.cfg:35"]}]` |  |  |
| starts | customtkinter | Desktop examples and showroom | . | python, examples/scrollable_frame_example.py | proposal | proposto | Scrollable checkboxes, radiobuttons and image rows. | This example instantiates the desktop app and enters its Tk main loop. It has no separate shell script. | examples/scrollable_frame_example.py:133 | not measured | desktop | yes | `{"tools": [{"name": "Python >=3.7 with Tkinter and a graphical display", "at": "customtkinter/windows/ctk_tk.py:1"}, {"name": "Pillow", "at": "examples/image_example.py:3"}]}` | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "."], "rests_on": ["pyproject.toml:3", "setup.cfg:35"]}]` |  |  |
| tests | customtkinter | Desktop examples and showroom | . | python, test/unit_tests/test_all.py | proposal | proposto | Runs the CTk, CTkToplevel and CTkButton test harnesses sequentially. | The file directly starts a local Tk test window when invoked as a Python script. | test/unit_tests/test_all.py:5 | not measured |  |  | `{"tools": [{"name": "Python >=3.7 with Tkinter and a graphical display", "at": "customtkinter/windows/ctk_tk.py:1"}]}` | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "."], "rests_on": ["pyproject.toml:3", "setup.cfg:35"]}]` | python | unit |
| tests | customtkinter | Desktop examples and showroom | . | python, test/unit_tests/test_ctk.py | proposal | proposto | Exercises CTk geometry, scaling, appearance mode and iconification. | The file directly starts a local Tk test window when invoked as a Python script. | test/unit_tests/test_ctk.py:107 | not measured |  |  | `{"tools": [{"name": "Python >=3.7 with Tkinter and a graphical display", "at": "customtkinter/windows/ctk_tk.py:1"}]}` | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "."], "rests_on": ["pyproject.toml:3", "setup.cfg:35"]}]` | python | unit |
| tests | customtkinter | Desktop examples and showroom | . | python, test/unit_tests/test_ctk_button.py | proposal | proposto | Exercises window iconification with a button. | The file directly starts a local Tk test window when invoked as a Python script. | test/unit_tests/test_ctk_button.py:38 | not measured |  |  | `{"tools": [{"name": "Python >=3.7 with Tkinter and a graphical display", "at": "customtkinter/windows/ctk_tk.py:1"}]}` | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "."], "rests_on": ["pyproject.toml:3", "setup.cfg:35"]}]` | python | unit |
| tests | customtkinter | Desktop examples and showroom | . | python, test/unit_tests/test_ctk_entry.py | proposal | proposto | Checks CTkEntry configuration and StringVar binding in a window that needs closing. | The file directly starts a local Tk test window when invoked as a Python script. | test/unit_tests/test_ctk_entry.py:55 | not measured |  |  | `{"tools": [{"name": "Python >=3.7 with Tkinter and a graphical display", "at": "customtkinter/windows/ctk_tk.py:1"}]}` | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "."], "rests_on": ["pyproject.toml:3", "setup.cfg:35"]}]` | python | unit |
| tests | customtkinter | Desktop examples and showroom | . | python, test/manual_integration_tests/test_theme_colors.py | proposal | proposto | Opens a visual integration check for widget colors and appearance mode. | The file directly starts a local Tk test window when invoked as a Python script. | test/manual_integration_tests/test_theme_colors.py:85 | not measured | desktop |  | `{"tools": [{"name": "Python >=3.7 with Tkinter and a graphical display", "at": "customtkinter/windows/ctk_tk.py:1"}]}` | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "."], "rests_on": ["pyproject.toml:3", "setup.cfg:35"]}]` | python | ui |
| debug | customtkinter | Desktop examples and showroom | . | python, -m, pdb, examples/simple_example.py | proposal | proposto | Starts the simple desktop demo under the standard Python debugger. | The source demo is an ordinary Python script with a Tk main loop. pdb can pause before the loop or in a widget callback. | examples/simple_example.py:6, examples/simple_example.py:72 | not measured | desktop | yes | `{"tools": [{"name": "Python >=3.7 with Tkinter and a graphical display", "at": "customtkinter/windows/ctk_tk.py:1"}]}` | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "."], "rests_on": ["pyproject.toml:3", "setup.cfg:35"]}]` |  |  |

## 16. Environment variables and credentials

None.

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Cross-platform visual rendering and monitor changes | The routines and OS branches are observable statically; the rendered result depends on the local Tk build, display, platform and fonts. |
| Custom theme persistence | ThemeManager.save_theme opens the external theme file in read mode before json.dump, so a functional write is not established by the code. |
| Manual integration coverage | Representative window and theme flows are mapped; the manual test directories contain additional visual checks without a single automated runner. |

### Of the graph

| what | why |
| --- | --- |
| Network routes or external data services | The mapped library and examples present local desktop windows and call local libraries and OS APIs. |
| Optional Pillow installation | The package imports Pillow conditionally and checks for it in CTkImage, but does not declare it in setup.cfg install_requires. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| customtkinter | No root CLI or desktop executable | setup.cfg declares packages with no console-script entry point. Desktop startup is via Python examples or the documented run_showroom function. | not_started |
| customtkinter | No debugger workflow is declared | Examples are regular Python scripts. The debug command is a local proposal. | no_debug |
| customtkinter | No application login | The library controls local desktop widgets and does not provide sign-in. | no_login |
| customtkinter | Release publishing and version bump | dev-proces.md documents tbump and twine upload as maintainer release steps. | other_kind |
| customtkinter | No exhaustive GUI test command | test_all.py invokes three test classes. The CTkEntry script and many manual integration scripts run separately and can require a human to close the window. | not_established |
