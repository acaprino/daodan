# Frogmouth (`frogmouth`)

Written by `python tests/references/case_pages.py` from the references in `examples/frogmouth/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/Textualize/frogmouth |
| commit | 15c3e85a6e84b2e4a6845723acf12beb54c81eb2 |
| licence | MIT |
| why | Single Poetry package Textual terminal Markdown browser that opens local files and URLs, resolves README files on GitHub, GitLab, Bitbucket and Codeberg, and keeps history, bookmarks and settings as JSON files under XDG folders; the case proves a small TUI with no tests, no CI and Makefile-only commands. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 30 |
| flows | 19 |
| flow steps | 90 |
| modules | 1 |
| entry points | 52 |
| routes joined to callers | 0 |
| external calls | 11 |
| stores | 3 |
| declared commands | 12 |
| proposed commands | 0 |
| environment variables | 3 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Frogmouth | altro |  |  |  | Terminal Markdown browser built with Textual: opens local files and URLs, resolves repository README files on code forges, and keeps history, bookmarks and settings on disk. | . | `[{"at": "pyproject.toml:5", "has": "A Markdown document viewer for the terminal"}, {"at": "pyproject.toml:48", "has": "frogmouth = \"frogmouth.app.app:run\""}]` |  |  |  |  |  |
| Markdown Viewer | applicazione |  | Frogmouth | Terminal | The `frogmouth` Textual application: address bar, document viewer, navigation sidebar, dialogs and the JSON files it keeps. | frogmouth | `[{"at": "frogmouth/app/app.py:15", "has": "class MarkdownViewer(App[None]):"}, {"at": "frogmouth/__main__.py:3", "has": "from .app import run"}]` |  |  |  |  |  |
| Development tasks | altro |  | Frogmouth |  | Makefile targets run through Poetry (run, debug, setup, build, lint, type checks, formatting, Textual tools) and the pre-commit black hook. | Makefile, .pre-commit-config.yaml, .pylintrc | `[{"at": "Makefile:4", "has": "run     := poetry run"}, {"at": ".pre-commit-config.yaml:2", "has": "https://github.com/psf/black"}]` |  |  |  |  |  |
| Application shell | funzionalità |  | Markdown Viewer |  | Command-line parsing, the Textual App class that applies the theme and pushes the main screen, and the branding constants (title, user agent, links). | frogmouth/app, frogmouth/__main__.py, frogmouth/__init__.py, frogmouth/utility/advertising.py | `[{"at": "frogmouth/app/app.py:76", "has": "def run() -> None:"}, {"at": "frogmouth/app/app.py:70", "has": "parser.add_argument(\"file\""}]` |  |  |  |  |  |
| Main Screen | schermata |  | Markdown Viewer | Terminal | The single main screen: address bar on top, navigation sidebar and document viewer side by side, footer; routes every visit, link, forge command and key binding. | frogmouth/screens | `[{"at": "frogmouth/screens/main.py:41", "has": "class Main(Screen[None]):"}, {"at": "frogmouth/screens/main.py:114", "has": "def visit(self, location: Path \| URL, remember: bool = True)"}]` |  |  |  |  |  |
| Omnibox | funzionalità |  | Main Screen |  | Address and command bar: takes a URL, a path, a directory or a command (gh, gl, bb, cb, cd, toc, history, bookmarks, help, quit, obsidian, discord, changelog). | frogmouth/widgets/omnibox.py | `[{"at": "frogmouth/widgets/omnibox.py:19", "has": "class Omnibox(Input):"}, {"at": "frogmouth/widgets/omnibox.py:53", "has": "\"gh\": \"github\""}]` |  |  |  |  |  |
| Document Viewer | funzionalità |  | Main Screen |  | Renders a Markdown document loaded from a local file or fetched over HTTP, and keeps the in-memory back/forward history. | frogmouth/widgets/viewer.py | `[{"at": "frogmouth/widgets/viewer.py:102", "has": "class Viewer(VerticalScroll"}, {"at": "frogmouth/widgets/viewer.py:257", "has": "def visit(self, location: Path \| URL"}]` |  |  |  |  |  |
| Navigation Sidebar | funzionalità |  | Main Screen |  | Tabbed sidebar (table of contents, local files, bookmarks, history) that can be hidden and docked left or right. | frogmouth/widgets/navigation.py, frogmouth/widgets/__init__.py, frogmouth/widgets/navigation_panes/__init__.py, frogmouth/widgets/navigation_panes/navigation_pane.py, frogmouth/widgets/navigation_panes/table_of_contents.py | `[{"at": "frogmouth/widgets/navigation.py:23", "has": "class Navigation(Vertical"}, {"at": "frogmouth/widgets/navigation_panes/table_of_contents.py:10", "has": "class TableOfContents(NavigationPane):"}]` |  |  |  |  |  |
| Local Files pane | funzionalità |  | Navigation Sidebar |  | Directory tree of the home folder (or a chosen folder) filtered to folders and Markdown files. | frogmouth/widgets/navigation_panes/local_files.py | `[{"at": "frogmouth/widgets/navigation_panes/local_files.py:45", "has": "class LocalFiles(NavigationPane):"}, {"at": "frogmouth/widgets/navigation_panes/local_files.py:70", "has": "FilteredDirectoryTree(Path(\"~\").expanduser())"}]` |  |  |  |  |  |
| Bookmarks pane | funzionalità |  | Navigation Sidebar |  | List of saved bookmarks with open, rename and delete. | frogmouth/widgets/navigation_panes/bookmarks.py | `[{"at": "frogmouth/widgets/navigation_panes/bookmarks.py:46", "has": "class Bookmarks(NavigationPane):"}]` |  |  |  |  |  |
| History pane | funzionalità |  | Navigation Sidebar |  | List of visited locations with revisit, delete one and clear all. | frogmouth/widgets/navigation_panes/history.py | `[{"at": "frogmouth/widgets/navigation_panes/history.py:58", "has": "class History(NavigationPane):"}]` |  |  |  |  |  |
| Help | schermata |  | Markdown Viewer | Terminal | Modal help document listing key bindings and address bar commands. | frogmouth/dialogs/help_dialog.py | `[{"at": "frogmouth/dialogs/help_dialog.py:94", "has": "class HelpDialog(ModalScreen[None]):"}]` |  |  |  |  |  |
| Message and prompt dialogs | schermata |  | Markdown Viewer | Terminal | Modal error, information (About), text input and yes/no confirmation dialogs. | frogmouth/dialogs/__init__.py, frogmouth/dialogs/error.py, frogmouth/dialogs/information.py, frogmouth/dialogs/input_dialog.py, frogmouth/dialogs/text_dialog.py, frogmouth/dialogs/yes_no_dialog.py | `[{"at": "frogmouth/dialogs/input_dialog.py:13", "has": "class InputDialog(ModalScreen[str]):"}, {"at": "frogmouth/dialogs/yes_no_dialog.py:12", "has": "class YesNoDialog(ModalScreen[bool]):"}]` |  |  |  |  |  |
| Forge URL resolver | funzionalità |  | Markdown Viewer |  | Builds the raw-file URL of a repository file on GitHub, GitLab, Bitbucket or Codeberg, probing the main and master branches with HEAD requests. | frogmouth/utility/forge.py | `[{"at": "frogmouth/utility/forge.py:10", "has": "async def build_raw_forge_url("}, {"at": "frogmouth/utility/forge.py:43", "has": "response = await client.head("}]` |  |  |  |  |  |
| Configuration file | filesystem |  | Markdown Viewer |  | `configuration.json` under the XDG config folder (textualize/frogmouth): light mode, Markdown extensions, navigation side. | frogmouth/data/config.py | `[{"at": "frogmouth/data/config.py:42", "has": "configuration.json"}, {"at": "frogmouth/data/config.py:57", "has": "config_file().write_text("}]` |  |  |  |  |  |
| Bookmarks file | filesystem |  | Markdown Viewer |  | `bookmarks.json` under the XDG data folder (textualize/frogmouth): title and location of each bookmark. | frogmouth/data/bookmarks.py | `[{"at": "frogmouth/data/bookmarks.py:30", "has": "bookmarks.json"}, {"at": "frogmouth/data/bookmarks.py:54", "has": "bookmarks_file().write_text("}]` |  |  |  |  |  |
| History file | filesystem |  | Markdown Viewer |  | `history.json` under the XDG data folder (textualize/frogmouth): the visited paths and URLs. | frogmouth/data/history.py | `[{"at": "frogmouth/data/history.py:21", "has": "history.json"}, {"at": "frogmouth/data/history.py:45", "has": "history_file().write_text("}]` |  |  |  |  |  |
| Bookmark | entità |  | Markdown Viewer | Bookmarks file | A saved location (local path or URL) with its title. | frogmouth/data/bookmarks.py::Bookmark | `[{"at": "frogmouth/data/bookmarks.py:15", "has": "class Bookmark(NamedTuple):"}]` | frogmouth/data/bookmarks.py:54 |  |  |  |  |
| Reader | attore | external |  |  | Person reading Markdown documents in the terminal with the keyboard or the mouse. |  | `[{"at": "frogmouth/app/app.py:70", "has": "The Markdown file to view"}]` | frogmouth/app/app.py:70, frogmouth/screens/main.py:74 |  |  |  |  |
| Developer | attore | external |  |  | Maintainer running the Makefile targets to run, debug, check and build the package. |  | `[{"at": "Makefile:36", "has": "build:"}]` | Makefile:15, Makefile:36 |  |  |  |  |
| Terminal | dispositivo | external |  |  | Terminal emulator on Linux, macOS or Windows that hosts the Textual application. |  | `[{"at": "pyproject.toml:12", "has": "Environment :: Console"}]` | pyproject.toml:12, frogmouth/app/app.py:15 |  |  |  |  |
| Local Markdown files | filesystem | external |  |  | The reader's own Markdown files and folders (including Obsidian vaults in iCloud on macOS) opened by path or picked in the directory tree. |  | `[{"at": "frogmouth/widgets/viewer.py:199", "has": "await self.document.load(location)"}]` | frogmouth/widgets/viewer.py:199, frogmouth/widgets/navigation_panes/local_files.py:70, frogmouth/widgets/omnibox.py:374 |  |  |  |  |
| Remote web servers | servizio o API | external |  |  | Any web server whose URL the reader types, bookmarks or follows as a link. |  | `[{"at": "frogmouth/widgets/viewer.py:221", "has": "response = await client.get("}]` | frogmouth/widgets/viewer.py:221, frogmouth/widgets/viewer.py:245 | piattaforma di integrazione | source of remote Markdown documents at any http or https URL | HTTP GET with httpx, following redirects, accepting only plain-text or Markdown content types |  |
| GitHub | servizio o API | external |  |  | GitHub raw file host reached by the gh command (and changelog, which reads the project's own ChangeLog from GitHub). |  | `[{"at": "frogmouth/utility/forge.py:83", "has": "raw.githubusercontent.com"}]` | frogmouth/utility/forge.py:83, frogmouth/widgets/omnibox.py:306 | piattaforma di integrazione | source of repository README and other raw files | HTTPS HEAD probe then GET on raw.githubusercontent.com | github |
| Gitlab | servizio o API | external |  |  | GitLab raw file host reached by the gl command. |  | `[{"at": "frogmouth/utility/forge.py:114", "has": "https://gitlab.com/"}]` | frogmouth/utility/forge.py:114 | piattaforma di integrazione | source of repository README and other raw files | HTTPS HEAD probe then GET on gitlab.com raw URLs | gitlab |
| Atlassian Bitbucket | servizio o API | external |  |  | Bitbucket raw file host reached by the bb command. |  | `[{"at": "frogmouth/utility/forge.py:145", "has": "https://bitbucket.org/"}]` | frogmouth/utility/forge.py:145 | piattaforma di integrazione | source of repository README and other raw files | HTTPS HEAD probe then GET on bitbucket.org raw URLs | atlassian.bitbucket |
| Codeberg | servizio o API | external |  |  | Codeberg raw file host reached by the cb command. |  | `[{"at": "frogmouth/utility/forge.py:176", "has": "https://codeberg.org/"}]` | frogmouth/utility/forge.py:176 | piattaforma di integrazione | source of repository README and other raw files | HTTPS HEAD probe then GET on codeberg.org raw URLs |  |
| Web browser | altro | external |  |  | The operating system's default browser or file handler. |  | `[{"at": "frogmouth/screens/main.py:145", "has": "open_url(str(location), new=2, autoraise=True)"}]` | frogmouth/screens/main.py:145, frogmouth/widgets/viewer.py:255, frogmouth/dialogs/help_dialog.py:150, frogmouth/app/app.py:43 | provider | opens links and resources the viewer does not render | Python webbrowser module handing the URL or file to the operating system |  |
| Textual devtools console | altro | external |  |  | The Textual development console started by make console. |  | `[{"at": "Makefile:60", "has": "$(textual) console"}]` | Makefile:60, Makefile:20, pyproject.toml:38 | provider | development console that receives the running app's logs | textual console from textual-dev, with the app run under TEXTUAL=devtools |  |
| Distribution packages | filesystem | external |  |  | The `dist/` folder (ignored by git) where poetry build writes the wheel and the source archive. |  | `[{"at": "Makefile:41", "has": "rm -rf dist"}]` | Makefile:37, .gitignore:2 |  |  |  |  |

## 4. Flows

### Application start

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Application shell, Configuration file, Main Screen, History file, Omnibox, Document Viewer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Application shell | frogmouth [FILE ...] or python -m frogmouth |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Document Viewer | the requested or last visited document on screen |
| cambio di stato | Omnibox | the initial location handled as address bar input |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Application shell | frogmouth command with an optional file, URL or address bar command | attiva | frogmouth/app/app.py:70 | parser.add_argument("file" |
| 2 | Configuration file | Application shell | light mode setting | legge | frogmouth/app/app.py:31 | load_config().light_mode |
| 3 | Application shell | Main Screen | initial location from the command line | chiama | frogmouth/app/app.py:35 | self.push_screen(Main( |
| 4 | History file | Main Screen | saved visited locations | legge | frogmouth/screens/main.py:158 | load_history() |
| 5 | Main Screen | Omnibox | initial location submitted as if typed | chiama | frogmouth/screens/main.py:173 | await omnibox.action_submit() |
| 6 | Main Screen | Document Viewer | last visited location when no location is given | chiama | frogmouth/screens/main.py:167 | visit(history[-1], remember=False) |

### Local document viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Omnibox, Main Screen, Document Viewer, Local Markdown files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Omnibox | a path typed and submitted in the address bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Document Viewer | the rendered Markdown document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Omnibox | typed file path | attiva | frogmouth/widgets/omnibox.py:138 | def on_input_submitted |
| 2 | Omnibox | Main Screen | local view command with the resolved path | chiama | frogmouth/widgets/omnibox.py:161 | LocalViewCommand(path) |
| 3 | Main Screen | Document Viewer | Markdown location to visit | chiama | frogmouth/screens/main.py:125 | self.query_one(Viewer).visit(location, remember) |
| 4 | Local Markdown files | Document Viewer | Markdown text of the file | legge | frogmouth/widgets/viewer.py:199 | await self.document.load(location) |

### Remote document viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Reader, Omnibox, Main Screen, Document Viewer, Remote web servers, Web browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Omnibox | a URL typed and submitted in the address bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Document Viewer | the rendered remote Markdown document |
| comando a un dispositivo | Web browser | a non-Markdown page opened in the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Omnibox | typed http or https URL | attiva | frogmouth/widgets/omnibox.py:138 | def on_input_submitted |
| 2 | Omnibox | Main Screen | remote view command with the URL | chiama | frogmouth/widgets/omnibox.py:156 | RemoteViewCommand(URL(submitted)) |
| 3 | Main Screen | Document Viewer | URL that looks like Markdown | chiama | frogmouth/screens/main.py:125 | self.query_one(Viewer).visit(location, remember) |
| 4 | Document Viewer | Remote web servers | GET request with the frogmouth user agent | chiama | frogmouth/widgets/viewer.py:221 | response = await client.get( |
| 5 | Remote web servers | Document Viewer | plain-text or Markdown response body | legge | frogmouth/widgets/viewer.py:249 | self.document.update(response.text) |
| 6 | Document Viewer | Web browser | URL whose content type is not Markdown | chiama | frogmouth/widgets/viewer.py:255 | open_url(str(location)) |
| 7 | Main Screen | Web browser | URL that does not look like Markdown | chiama | frogmouth/screens/main.py:145 | open_url(str(location), new=2, autoraise=True) |

### Repository README lookup

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, hardware |
| nodes | Reader, Omnibox, Main Screen, Forge URL resolver, GitHub, Gitlab, Atlassian Bitbucket, Codeberg, Document Viewer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Omnibox | a forge command typed in the address bar or given on the command line |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Document Viewer | the repository's README or named file rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Omnibox | gh, gl, bb or cb command with owner, repository, optional branch and file | attiva | frogmouth/widgets/omnibox.py:306 | def command_github |
| 2 | Omnibox | Main Screen | forge command with owner, repository, branch and file | chiama | frogmouth/screens/main.py:254 | async def on_omnibox_git_hub_command |
| 3 | Main Screen | Forge URL resolver | owner, repository, branch and file | chiama | frogmouth/screens/main.py:241 | if url := await builder( |
| 4 | Forge URL resolver | GitHub | HEAD probe of the raw file URL on main or master | chiama | frogmouth/utility/forge.py:83 | raw.githubusercontent.com |
| 5 | Forge URL resolver | Gitlab | HEAD probe of the raw file URL on main or master | chiama | frogmouth/utility/forge.py:114 | https://gitlab.com/ |
| 6 | Forge URL resolver | Atlassian Bitbucket | HEAD probe of the raw file URL on main or master | chiama | frogmouth/utility/forge.py:145 | https://bitbucket.org/ |
| 7 | Forge URL resolver | Codeberg | HEAD probe of the raw file URL on main or master | chiama | frogmouth/utility/forge.py:176 | https://codeberg.org/ |
| 8 | Main Screen | Document Viewer | resolved raw file URL | chiama | frogmouth/screens/main.py:244 | self.visit(url) |
| 9 | GitHub | Document Viewer | raw README Markdown | legge | frogmouth/widgets/viewer.py:221 | client.get( |
| 10 | Gitlab | Document Viewer | raw README Markdown | legge | frogmouth/widgets/viewer.py:221 | client.get( |
| 11 | Atlassian Bitbucket | Document Viewer | raw README Markdown | legge | frogmouth/widgets/viewer.py:221 | client.get( |
| 12 | Codeberg | Document Viewer | raw README Markdown | legge | frogmouth/widgets/viewer.py:221 | client.get( |

### Local file picking

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Local Files pane, Local Markdown files, Main Screen, Document Viewer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Local Files pane | a file selected in the local files tree |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Document Viewer | the chosen file rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Local Markdown files | Local Files pane | folders and Markdown file names | legge | frogmouth/widgets/navigation_panes/local_files.py:39 | maybe_markdown(path) |
| 2 | Reader | Local Files pane | file chosen in the directory tree | attiva | frogmouth/widgets/navigation_panes/local_files.py:97 | def on_directory_tree_file_selected |
| 3 | Local Files pane | Main Screen | go-to request with the file path | chiama | frogmouth/widgets/navigation_panes/local_files.py:106 | self.post_message(self.Goto(Path(event.path))) |
| 4 | Main Screen | Document Viewer | file location to visit | chiama | frogmouth/screens/main.py:306 | self.visit(event.location) |
| 5 | Local Markdown files | Document Viewer | Markdown text of the file | legge | frogmouth/widgets/viewer.py:199 | await self.document.load(location) |

### Link following

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Document Viewer, Main Screen, Web browser, Message and prompt dialogs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document Viewer | a link clicked in the document |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Document Viewer | the linked document or anchor |
| comando a un dispositivo | Web browser | the link opened outside the app |
| valore mostrato | Message and prompt dialogs | an error dialog |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Document Viewer | click on a link in the rendered document | attiva | frogmouth/widgets/viewer.py:147 | yield Markdown( |
| 2 | Document Viewer | Main Screen | link clicked event with the href | chiama | frogmouth/screens/main.py:383 | def on_markdown_link_clicked |
| 3 | Main Screen | Document Viewer | absolute URL, remote-relative URL or local file to visit | chiama | frogmouth/screens/main.py:400 | self.visit(current_location.copy_with().join(event.href)) |
| 4 | Main Screen | Web browser | link that is not Markdown | chiama | frogmouth/screens/main.py:145 | open_url(str(location), new=2, autoraise=True) |
| 5 | Main Screen | Message and prompt dialogs | error for a link it cannot handle | chiama | frogmouth/screens/main.py:425 | Unable to handle link |

### Browsing history record

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Document Viewer, Main Screen, History file, History pane |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Document Viewer | a document loaded and remembered |
| avvio di un processo | Main Screen | history read when the main screen mounts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | History file | history.json rewritten |
| valore mostrato | History pane | the updated history list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Document Viewer | Main Screen | history updated message with the visited locations | chiama | frogmouth/widgets/viewer.py:186 | self.post_message(self.HistoryUpdated(self)) |
| 2 | Main Screen | History file | visited paths and URLs as JSON | scrive | frogmouth/screens/main.py:359 | save_history(event.viewer.history.locations) |
| 3 | Main Screen | History pane | visited locations to list | chiama | frogmouth/screens/main.py:358 | history.update_from(event.viewer.history.locations) |
| 4 | History file | Main Screen | saved locations at start | legge | frogmouth/screens/main.py:158 | load_history() |
| 5 | Main Screen | Document Viewer | saved history | chiama | frogmouth/screens/main.py:159 | self.query_one(Viewer).load_history(history) |

### History revisit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, History pane, Main Screen, Document Viewer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | History pane | an entry selected in the history list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Document Viewer | the earlier document shown again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | History pane | history entry chosen | attiva | frogmouth/widgets/navigation_panes/history.py:121 | def on_option_list_option_selected |
| 2 | History pane | Main Screen | go-to request with the location | chiama | frogmouth/widgets/navigation_panes/history.py:129 | self.post_message(self.Goto(event.option.location)) |
| 3 | Main Screen | Document Viewer | location to visit | chiama | frogmouth/screens/main.py:125 | self.query_one(Viewer).visit(location, remember) |

### History deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Reader, History pane, Message and prompt dialogs, Main Screen, Document Viewer, History file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | History pane | delete or backspace pressed in the history pane |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | History file | history.json without the deleted entries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | History pane | delete key on an entry or backspace to clear all | attiva | frogmouth/widgets/navigation_panes/history.py:154 | def action_delete |
| 2 | History pane | Message and prompt dialogs | confirmation question | chiama | frogmouth/widgets/navigation_panes/history.py:160 | YesNoDialog( |
| 3 | Message and prompt dialogs | History pane | yes or no answer | chiama | frogmouth/dialogs/yes_no_dialog.py:125 | self.dismiss(event.button.id == "yes") |
| 4 | History pane | Main Screen | delete or clear request | chiama | frogmouth/widgets/navigation_panes/history.py:152 | self.post_message(self.Delete(history_id)) |
| 5 | Main Screen | Document Viewer | history index to delete, or an empty history | chiama | frogmouth/screens/main.py:324 | delete_history(event.history_id) |
| 6 | Document Viewer | Main Screen | history updated message | chiama | frogmouth/widgets/viewer.py:325 | self.post_message(self.HistoryUpdated(self)) |
| 7 | Main Screen | History file | remaining locations as JSON | scrive | frogmouth/screens/main.py:359 | save_history(event.viewer.history.locations) |

### Bookmark creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Main Screen, Message and prompt dialogs, Bookmarks pane, Bookmarks file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main Screen | ctrl+d pressed while viewing a document |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Bookmarks file | bookmarks.json with the new bookmark |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Main Screen | ctrl+d on the current document | attiva | frogmouth/screens/main.py:77 | "ctrl+d", "bookmark_this" |
| 2 | Main Screen | Message and prompt dialogs | default title from the file name | chiama | frogmouth/screens/main.py:540 | InputDialog("Bookmark title:", title) |
| 3 | Message and prompt dialogs | Main Screen | edited title | chiama | frogmouth/dialogs/input_dialog.py:96 | self.dismiss(value) |
| 4 | Main Screen | Bookmarks pane | title and location | chiama | frogmouth/screens/main.py:516 | bookmarks.add_bookmark(bookmark, location) |
| 5 | Bookmarks pane | Bookmarks file | bookmarks sorted by title, as JSON | scrive | frogmouth/widgets/navigation_panes/bookmarks.py:97 | save_bookmarks(self._bookmarks) |

### Bookmark opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Bookmarks file, Reader, Bookmarks pane, Main Screen, Document Viewer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bookmarks pane | a bookmark selected in the bookmarks pane |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Document Viewer | the bookmarked document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bookmarks file | Bookmarks pane | saved bookmarks | legge | frogmouth/widgets/navigation_panes/bookmarks.py:75 | load_bookmarks() |
| 2 | Reader | Bookmarks pane | bookmark chosen | attiva | frogmouth/widgets/navigation_panes/bookmarks.py:123 | def on_option_list_option_selected |
| 3 | Bookmarks pane | Main Screen | go-to request with the bookmark | chiama | frogmouth/widgets/navigation_panes/bookmarks.py:131 | self.post_message(self.Goto(event.option.bookmark)) |
| 4 | Main Screen | Document Viewer | bookmarked location | chiama | frogmouth/screens/main.py:336 | self.visit(event.bookmark.location) |

### Bookmark renaming and deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Bookmarks pane, Message and prompt dialogs, Bookmarks file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bookmarks pane | delete or r pressed in the bookmarks pane |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Bookmarks file | bookmarks.json with the bookmark renamed or removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Bookmarks pane | delete or r key on a bookmark | attiva | frogmouth/widgets/navigation_panes/bookmarks.py:67 | Binding("delete", "delete" |
| 2 | Bookmarks pane | Message and prompt dialogs | confirmation question or title prompt | chiama | frogmouth/widgets/navigation_panes/bookmarks.py:148 | YesNoDialog( |
| 3 | Message and prompt dialogs | Bookmarks pane | yes or no answer, or the new title | chiama | frogmouth/dialogs/yes_no_dialog.py:125 | self.dismiss(event.button.id == "yes") |
| 4 | Bookmarks pane | Bookmarks file | bookmarks after the change, as JSON | scrive | frogmouth/widgets/navigation_panes/bookmarks.py:97 | save_bookmarks(self._bookmarks) |

### Theme switch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Main Screen, Configuration file, Application shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main Screen | F10 pressed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Configuration file | configuration.json with the new theme |
| valore mostrato | Application shell | light or dark theme applied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Main Screen | F10 key | attiva | frogmouth/screens/main.py:89 | "f10", "toggle_theme" |
| 2 | Main Screen | Configuration file | toggled light_mode flag | scrive | frogmouth/screens/main.py:548 | save_config(config) |
| 3 | Configuration file | Application shell | light_mode flag at the next start | legge | frogmouth/app/app.py:31 | load_config().light_mode |

### Navigation side switch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Navigation Sidebar, Configuration file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation Sidebar | backslash pressed in the sidebar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Configuration file | configuration.json with the new side |
| valore mostrato | Navigation Sidebar | sidebar docked on the other side |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Navigation Sidebar | backslash key | attiva | frogmouth/widgets/navigation.py:50 | Dock left/right |
| 2 | Navigation Sidebar | Configuration file | toggled navigation_left flag | scrive | frogmouth/widgets/navigation.py:188 | save_config(config) |
| 3 | Configuration file | Navigation Sidebar | navigation_left flag when the sidebar mounts | legge | frogmouth/widgets/navigation.py:77 | load_config().navigation_left |

### In-app help

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Main Screen, Help, Web browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main Screen | F1 pressed or help typed in the address bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Help | the help document |
| comando a un dispositivo | Web browser | a linked page opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Main Screen | F1 key or help command | attiva | frogmouth/screens/main.py:85 | Binding("f1", "help", "Help") |
| 2 | Main Screen | Help | help request | chiama | frogmouth/screens/main.py:495 | self.app.push_screen(HelpDialog()) |
| 3 | Help | Web browser | link clicked in the help text | chiama | frogmouth/dialogs/help_dialog.py:150 | webbrowser.open(event.href) |

### About information

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Main Screen, Message and prompt dialogs, Application shell, Web browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main Screen | F2 pressed or about typed in the address bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Message and prompt dialogs | the About dialog |
| comando a un dispositivo | Web browser | a linked page opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Main Screen | F2 key or about command | attiva | frogmouth/screens/main.py:86 | Binding("f2", "about", "About") |
| 2 | Main Screen | Message and prompt dialogs | version and links to Textual, Textualize and the repository | chiama | frogmouth/screens/main.py:500 | InformationDialog( |
| 3 | Message and prompt dialogs | Application shell | clicked link through the app.visit action | chiama | frogmouth/screens/main.py:502 | app.visit |
| 4 | Application shell | Web browser | link URL | chiama | frogmouth/app/app.py:43 | open_url(url) |

### Package build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Development tasks, Markdown Viewer, Distribution packages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Development tasks | make build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Distribution packages | built distributions in dist/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Development tasks | make build | attiva | Makefile:36 | build: |
| 2 | Markdown Viewer | Development tasks | the frogmouth package declared in pyproject.toml | legge | pyproject.toml:9 | packages = [{include = "frogmouth"}] |
| 3 | Development tasks | Distribution packages | wheel and source archive | scrive | Makefile:37 | poetry build |

### Code checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Development tasks, Markdown Viewer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Development tasks | make checkall |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Development tasks | lint and type-check report |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Development tasks | make checkall, lint or typecheck | attiva | Makefile:102 | checkall: lint stricttypecheck |
| 2 | Markdown Viewer | Development tasks | package sources read by pylint | legge | Makefile:91 | $(lint) $(package) |
| 3 | Markdown Viewer | Development tasks | package sources read by mypy in strict mode | legge | Makefile:99 | --scripts-are-modules --strict $(package) |

### Debug session with the Textual console

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Development tasks, Textual devtools console, Application shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Development tasks | make console and make debug |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Textual devtools console | the app's logs in the console |
| cambio di stato | Application shell | the app running in devtools mode |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Development tasks | make console, then make debug | attiva | Makefile:19 | debug: |
| 2 | Development tasks | Textual devtools console | console start | chiama | Makefile:60 | $(textual) console |
| 3 | Development tasks | Application shell | app run with TEXTUAL=devtools | chiama | Makefile:20 | TEXTUAL=devtools make run |
| 4 | Application shell | Textual devtools console | log messages of the running app | chiama | Makefile:20 | TEXTUAL=devtools |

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
| python-project | . | pyproject.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | note | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| frogmouth | module | app | tui | yes | . | poetry | pyproject.toml | poetry.lock | python, toml, yaml, ini, makefile, markdown | `[{"tool": "python", "version": "^3.8", "declared_in": "pyproject.toml:30"}]` | python, textual, textual-dev, httpx, xdg, typing-extensions, markdown-it-py, mdit-py-plugins, rich, poetry, poetry-core, pylint, mypy, pre-commit, black, isort, make | `{"command": "$(python) -m $(package)", "declared_in": "Makefile:16", "surface": "tui"}` |  | One flat Poetry package (`packages = [{include = "frogmouth"}]`) with the console script `frogmouth = frogmouth.app.app:run`; no tests and no CI. | Textual terminal Markdown browser that opens local files, URLs and forge README files, with history and bookmarks. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | url | used_by |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | frogmouth/utility/forge.py:83 | github | https://raw.githubusercontent.com | frogmouth/utility/forge.py::build_raw_github_url, frogmouth/widgets/omnibox.py::Omnibox.command_changelog, frogmouth/widgets/viewer.py::Viewer._remote_load |
|  | servizio o API | frogmouth/utility/forge.py:114 | gitlab | https://gitlab.com | frogmouth/utility/forge.py::build_raw_gitlab_url, frogmouth/widgets/viewer.py::Viewer._remote_load |
|  | servizio o API | frogmouth/utility/forge.py:145 | atlassian.bitbucket | https://bitbucket.org | frogmouth/utility/forge.py::build_raw_bitbucket_url, frogmouth/widgets/viewer.py::Viewer._remote_load |
| Codeberg | servizio o API | frogmouth/utility/forge.py:176 |  | https://codeberg.org | frogmouth/utility/forge.py::build_raw_codeberg_url, frogmouth/widgets/viewer.py::Viewer._remote_load |
| Remote web servers | servizio o API | frogmouth/widgets/viewer.py:221 |  |  | frogmouth/widgets/viewer.py::Viewer._remote_load |
| Web browser | altro | frogmouth/screens/main.py:8, frogmouth/widgets/viewer.py:8, frogmouth/dialogs/help_dialog.py:3, frogmouth/app/app.py:4, frogmouth/widgets/omnibox.py:8 |  |  | frogmouth/screens/main.py::Main.visit, frogmouth/widgets/viewer.py::Viewer._remote_load, frogmouth/dialogs/help_dialog.py::HelpDialog.on_markdown_link_clicked, frogmouth/app/app.py::MarkdownViewer.action_visit, frogmouth/widgets/omnibox.py::Omnibox.command_discord |
| Textual devtools console | altro | Makefile:60, pyproject.toml:38 |  |  | Makefile |

## 9. Entry points

### main

| name | kind | module | at | handler |
| --- | --- | --- | --- | --- |
| frogmouth | console_script | frogmouth | pyproject.toml:48 | frogmouth/app/app.py::run |
| python -m frogmouth | module_main | frogmouth | frogmouth/__main__.py:5 | frogmouth/app/app.py::run |

### screen

| name | module | at | symbol |
| --- | --- | --- | --- |
| Frogmouth | frogmouth | frogmouth/app/app.py:15 | frogmouth/app/app.py::MarkdownViewer |
| Main | frogmouth | frogmouth/screens/main.py:41 | frogmouth/screens/main.py::Main |
| Help | frogmouth | frogmouth/dialogs/help_dialog.py:94 | frogmouth/dialogs/help_dialog.py::HelpDialog |
| Error | frogmouth | frogmouth/dialogs/error.py:8 | frogmouth/dialogs/error.py::ErrorDialog |
| About | frogmouth | frogmouth/dialogs/information.py:6 | frogmouth/dialogs/information.py::InformationDialog |
| Input | frogmouth | frogmouth/dialogs/input_dialog.py:13 | frogmouth/dialogs/input_dialog.py::InputDialog |
| Yes/No | frogmouth | frogmouth/dialogs/yes_no_dialog.py:12 | frogmouth/dialogs/yes_no_dialog.py::YesNoDialog |

### action

| module | label | in | at | handler | note |
| --- | --- | --- | --- | --- | --- |
| frogmouth | / or : (Omnibox) | frogmouth/screens/main.py | frogmouth/screens/main.py:75 | frogmouth/screens/main.py::Main.action_omnibox |  |
| frogmouth | ctrl+b (bookmarks) | frogmouth/screens/main.py | frogmouth/screens/main.py:76 | frogmouth/screens/main.py::Main.action_bookmarks |  |
| frogmouth | ctrl+d (bookmark this) | frogmouth/screens/main.py | frogmouth/screens/main.py:77 | frogmouth/screens/main.py::Main.action_bookmark_this |  |
| frogmouth | ctrl+l (local files) | frogmouth/screens/main.py | frogmouth/screens/main.py:78 | frogmouth/screens/main.py::Main.action_local_files |  |
| frogmouth | ctrl+left (back) | frogmouth/screens/main.py | frogmouth/screens/main.py:79 | frogmouth/screens/main.py::Main.action_backward |  |
| frogmouth | ctrl+right (forward) | frogmouth/screens/main.py | frogmouth/screens/main.py:80 | frogmouth/screens/main.py::Main.action_forward |  |
| frogmouth | ctrl+r (reload) | frogmouth/screens/main.py | frogmouth/screens/main.py:81 | frogmouth/screens/main.py::Main.action_reload |  |
| frogmouth | ctrl+t (table of contents) | frogmouth/screens/main.py | frogmouth/screens/main.py:82 | frogmouth/screens/main.py::Main.action_table_of_contents |  |
| frogmouth | ctrl+y (history) | frogmouth/screens/main.py | frogmouth/screens/main.py:83 | frogmouth/screens/main.py::Main.action_history |  |
| frogmouth | escape | frogmouth/screens/main.py | frogmouth/screens/main.py:84 | frogmouth/screens/main.py::Main.action_escape |  |
| frogmouth | F1 Help | frogmouth/screens/main.py | frogmouth/screens/main.py:85 | frogmouth/screens/main.py::Main.action_help |  |
| frogmouth | F2 About | frogmouth/screens/main.py | frogmouth/screens/main.py:86 | frogmouth/screens/main.py::Main.action_about |  |
| frogmouth | ctrl+n Navigation | frogmouth/screens/main.py | frogmouth/screens/main.py:87 | frogmouth/screens/main.py::Main.action_navigation |  |
| frogmouth | ctrl+q Quit | frogmouth/screens/main.py | frogmouth/screens/main.py:88 |  | Textual's built-in app.quit action. |
| frogmouth | F10 (toggle theme) | frogmouth/screens/main.py | frogmouth/screens/main.py:89 | frogmouth/screens/main.py::Main.action_toggle_theme |  |
| frogmouth | previous tab | frogmouth/widgets/navigation.py | frogmouth/widgets/navigation.py:48 | frogmouth/widgets/navigation.py::Navigation.action_previous_tab |  |
| frogmouth | next tab | frogmouth/widgets/navigation.py | frogmouth/widgets/navigation.py:49 | frogmouth/widgets/navigation.py::Navigation.action_next_tab |  |
| frogmouth | \ Dock left/right | frogmouth/widgets/navigation.py | frogmouth/widgets/navigation.py:50 | frogmouth/widgets/navigation.py::Navigation.action_toggle_dock |  |
| frogmouth | Delete the bookmark | frogmouth/widgets/navigation_panes/bookmarks.py | frogmouth/widgets/navigation_panes/bookmarks.py:67 | frogmouth/widgets/navigation_panes/bookmarks.py::Bookmarks.action_delete |  |
| frogmouth | Rename the bookmark | frogmouth/widgets/navigation_panes/bookmarks.py | frogmouth/widgets/navigation_panes/bookmarks.py:68 | frogmouth/widgets/navigation_panes/bookmarks.py::Bookmarks.action_rename |  |
| frogmouth | Delete the history item | frogmouth/widgets/navigation_panes/history.py | frogmouth/widgets/navigation_panes/history.py:78 | frogmouth/widgets/navigation_panes/history.py::History.action_delete |  |
| frogmouth | Clean the history | frogmouth/widgets/navigation_panes/history.py | frogmouth/widgets/navigation_panes/history.py:79 | frogmouth/widgets/navigation_panes/history.py::History.action_clear |  |

### command

| name | module | at | handler |
| --- | --- | --- | --- |
| contents, c, toc | frogmouth | frogmouth/widgets/omnibox.py:194 | frogmouth/widgets/omnibox.py::Omnibox.command_contents |
| local, l | frogmouth | frogmouth/widgets/omnibox.py:201 | frogmouth/widgets/omnibox.py::Omnibox.command_local |
| bookmarks, b, bm | frogmouth | frogmouth/widgets/omnibox.py:208 | frogmouth/widgets/omnibox.py::Omnibox.command_bookmarks |
| quit, q | frogmouth | frogmouth/widgets/omnibox.py:215 | frogmouth/widgets/omnibox.py::Omnibox.command_quit |
| history, h | frogmouth | frogmouth/widgets/omnibox.py:222 | frogmouth/widgets/omnibox.py::Omnibox.command_history |
| about, a | frogmouth | frogmouth/widgets/omnibox.py:229 | frogmouth/widgets/omnibox.py::Omnibox.command_about |
| help, ? | frogmouth | frogmouth/widgets/omnibox.py:236 | frogmouth/widgets/omnibox.py::Omnibox.command_help |
| chdir, cd | frogmouth | frogmouth/widgets/omnibox.py:240 | frogmouth/widgets/omnibox.py::Omnibox.command_chdir |
| github, gh | frogmouth | frogmouth/widgets/omnibox.py:306 | frogmouth/widgets/omnibox.py::Omnibox.command_github |
| gitlab, gl | frogmouth | frogmouth/widgets/omnibox.py:317 | frogmouth/widgets/omnibox.py::Omnibox.command_gitlab |
| bitbucket, bb | frogmouth | frogmouth/widgets/omnibox.py:328 | frogmouth/widgets/omnibox.py::Omnibox.command_bitbucket |
| codeberg, cb | frogmouth | frogmouth/widgets/omnibox.py:339 | frogmouth/widgets/omnibox.py::Omnibox.command_codeberg |
| discord | frogmouth | frogmouth/widgets/omnibox.py:347 | frogmouth/widgets/omnibox.py::Omnibox.command_discord |
| changelog, cl | frogmouth | frogmouth/widgets/omnibox.py:351 | frogmouth/widgets/omnibox.py::Omnibox.command_changelog |
| obsidian, obs | frogmouth | frogmouth/widgets/omnibox.py:355 | frogmouth/widgets/omnibox.py::Omnibox.command_obsidian |

### event

| name | kind | module | at | handler |
| --- | --- | --- | --- | --- |
| MarkdownViewer.on_mount | textual_lifecycle | frogmouth | frogmouth/app/app.py:33 | frogmouth/app/app.py::MarkdownViewer.on_mount |
| Main.on_mount | textual_lifecycle | frogmouth | frogmouth/screens/main.py:147 | frogmouth/screens/main.py::Main.on_mount |
| Navigation.on_mount | textual_lifecycle | frogmouth | frogmouth/widgets/navigation.py:75 | frogmouth/widgets/navigation.py::Navigation.on_mount |
| paste of a file path (terminal drag and drop) | textual_event | frogmouth | frogmouth/screens/main.py:430 | frogmouth/screens/main.py::Main.on_paste |
| Viewer._local_load worker | textual_worker | frogmouth | frogmouth/widgets/viewer.py:190 | frogmouth/widgets/viewer.py::Viewer._local_load |
| Viewer._remote_load worker | textual_worker | frogmouth | frogmouth/widgets/viewer.py:210 | frogmouth/widgets/viewer.py::Viewer._remote_load |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| github | HEAD probe of raw.githubusercontent.com/{owner}/{repository}/{branch}/{file} on main then master | frogmouth/utility/forge.py:43 |
| gitlab | HEAD probe of gitlab.com/{owner}/{repository}/-/raw/{branch}/{file} on main then master | frogmouth/utility/forge.py:43 |
| atlassian.bitbucket | HEAD probe of bitbucket.org/{owner}/{repository}/raw/{branch}/{file} on main then master | frogmouth/utility/forge.py:43 |
| Codeberg | HEAD probe of codeberg.org/{owner}/{repository}/raw//branch/{branch}/{file} on main then master | frogmouth/utility/forge.py:43 |
| Remote web servers | GET of the document URL (any http or https URL, including the resolved forge raw URLs) with the frogmouth user agent | frogmouth/widgets/viewer.py:221 |
| Web browser | opens an existing non-Markdown local file as a file:/// URL | frogmouth/screens/main.py:131 |
| Web browser | opens a URL that does not look like Markdown | frogmouth/screens/main.py:145 |
| Web browser | opens a fetched URL whose content type is not plain text or Markdown | frogmouth/widgets/viewer.py:255 |
| Web browser | opens a link clicked in the help text | frogmouth/dialogs/help_dialog.py:150 |
| Web browser | opens the links of the About dialog | frogmouth/app/app.py:43 |
| Web browser | opens the Textualize Discord invitation | frogmouth/widgets/omnibox.py:349 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| config/configuration.json | JSON file in $XDG_CONFIG_HOME/textualize/frogmouth | frogmouth/data/config.py:42 | filesystem | frogmouth/data/config.py::save_config | frogmouth/data/config.py::load_config | `{"writes": ["frogmouth/screens/main.py::Main.action_toggle_theme", "frogmouth/widgets/navigation.py::Navigation.action_toggle_dock"], "reads": ["frogmouth/app/app.py::MarkdownViewer.__init__", "frogmouth/widgets/navigation.py::Navigation.on_mount", "frogmouth/utility/type_tests.py::maybe_markdown"]}` | load_config writes a default file when none exists (config.py:82) and is cached with lru_cache. |
| data/bookmarks.json | JSON list of [title, location] in $XDG_DATA_HOME/textualize/frogmouth | frogmouth/data/bookmarks.py:30 | filesystem | frogmouth/data/bookmarks.py::save_bookmarks | frogmouth/data/bookmarks.py::load_bookmarks | `{"writes": ["frogmouth/widgets/navigation_panes/bookmarks.py::Bookmarks._bookmarks_updated"], "reads": ["frogmouth/widgets/navigation_panes/bookmarks.py::Bookmarks.__init__"]}` |  |
| data/history.json | JSON list of visited paths and URLs in $XDG_DATA_HOME/textualize/frogmouth | frogmouth/data/history.py:21 | filesystem | frogmouth/data/history.py::save_history | frogmouth/data/history.py::load_history | `{"writes": ["frogmouth/screens/main.py::Main.on_viewer_history_updated"], "reads": ["frogmouth/screens/main.py::Main.on_mount"]}` |  |

## 13. Configuration

| declared_in | key | reads | note |
| --- | --- | --- | --- |
| frogmouth/data/config.py:19 | light_mode | frogmouth/app/app.py:31 | Theme; toggled with F10 (main.py:547). |
| frogmouth/data/config.py:22 | markdown_extensions | frogmouth/utility/type_tests.py:28 | File suffixes treated as Markdown; default .md and .markdown; no screen edits it. |
| frogmouth/data/config.py:25 | navigation_left | frogmouth/widgets/navigation.py:77 | Side of the navigation sidebar; toggled with backslash (navigation.py:187). |
| frogmouth/data/config.py:39 | XDG_CONFIG_HOME | frogmouth/data/config.py:39 | Read by the xdg library through xdg_config_home(); decides where configuration.json lives. |
| frogmouth/data/data_directory.py:19 | XDG_DATA_HOME | frogmouth/data/data_directory.py:19 | Read by the xdg library through xdg_data_home(); decides where bookmarks.json and history.json live. |
| Makefile:20 | TEXTUAL | Makefile:20 | Set to devtools by make debug; read by Textual to connect to the devtools console. |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | before | note | whole_system | interactive | port | surface | from_docs | configured_in | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | frogmouth |  |  | . | make, setup | project | dichiarato | Makefile:25 | setup: | Installs the dependencies with Poetry and the pre-commit git hook. | `{"tools": [{"name": "poetry", "at": "Makefile:26"}, {"name": "make", "at": "Makefile:25"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | frogmouth |  | Makefile:25 | . | poetry, install | project | dichiarato | Makefile:26 | poetry install | Installs the locked runtime and dev dependencies into Poetry's virtual environment. | `{"files": [{"name": "poetry.lock", "at": "Makefile:26"}], "tools": [{"name": "poetry", "at": "Makefile:26"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | frogmouth |  | Makefile:25 | . | $(run), pre-commit, install | project | dichiarato | Makefile:27 | $(run) pre-commit install | Installs the pre-commit git hook that runs black. | `{"files": [{"name": ".pre-commit-config.yaml", "at": ".pre-commit-config.yaml:2"}], "tools": [{"name": "poetry", "at": "Makefile:4"}]}` | not measured | `[{"root": ".", "argv": ["poetry", "install"], "declared_in": "Makefile:26"}]` | argv keeps the make variable as Makefile:27 writes it; $(run) is defined at Makefile:4 as poetry run. |  |  |  |  |  |  |  |
| starts |  | Markdown Viewer |  | . | make, run | project | dichiarato | Makefile:15 | run: | Starts the Frogmouth terminal application. | `{"tools": [{"name": "poetry", "at": "Makefile:4"}, {"name": "make", "at": "Makefile:15"}]}` | not measured | `[{"root": ".", "argv": ["poetry", "install"], "declared_in": "Makefile:26"}]` | The application is the whole system; it listens on no port. | yes | yes |  | tui |  |  |  |
| starts | frogmouth | Markdown Viewer | Makefile:15 | . | $(python), -m, $(package) | project | dichiarato | Makefile:16 | $(python) -m $(package) | Runs the package's __main__ module inside Poetry's environment. | `{"tools": [{"name": "poetry", "at": "Makefile:4"}]}` | not measured | `[{"root": ".", "argv": ["poetry", "install"], "declared_in": "Makefile:26"}]` | argv keeps the make variables as Makefile:16 writes them; $(python) is defined at Makefile:5 as $(run) python, $(run) at Makefile:4 as poetry run, and $(package) at Makefile:3 as frogmouth. |  | yes |  | tui |  |  |  |
| starts | frogmouth | Markdown Viewer |  | . | frogmouth, README.md | project | dichiarato | README.md:96 | frogmouth README.md | Starts the installed frogmouth console script on a local Markdown file. | `{"tools": [{"name": "frogmouth console script", "at": "pyproject.toml:48"}]}` | not measured |  |  |  | yes |  | tui | yes | pyproject.toml:48 |  |
| starts | frogmouth | Markdown Viewer |  | . | frogmouth, gh, textualize/textual | project | dichiarato | README.md:108 | frogmouth gh textualize/textual | Starts frogmouth on the README of a GitHub repository, fetched over the network. | `{"tools": [{"name": "frogmouth console script", "at": "pyproject.toml:48"}]}` | not measured |  | Needs outbound HTTPS to raw.githubusercontent.com. |  | yes |  | tui | yes | pyproject.toml:48 |  |
| debug | frogmouth | Markdown Viewer |  | . | make, debug | project | dichiarato | Makefile:19 | debug: | Runs the application in Textual devtools mode, sending its logs to the devtools console. | `{"services": [{"name": "Textual devtools console (make console)", "at": "Makefile:59"}], "tools": [{"name": "make", "at": "Makefile:19"}]}` | not measured |  |  |  | yes |  | tui |  |  |  |
| debug | frogmouth | Markdown Viewer | Makefile:19 | . | make, run | project | dichiarato | Makefile:20 | TEXTUAL=devtools make run | Re-enters make run with TEXTUAL=devtools so Textual connects to the console. | `{"services": [{"name": "Textual devtools console (make console)", "at": "Makefile:59"}], "env": [{"name": "TEXTUAL", "at": "Makefile:20"}]}` | not measured |  |  |  | yes |  | tui |  |  | `{"TEXTUAL": "devtools"}` |
| debug | frogmouth |  | Makefile:59 | . | $(textual), console | project | dichiarato | Makefile:60 | $(textual) console | Starts the Textual devtools console that a debug run sends its logs to; it runs until stopped. | `{"tools": [{"name": "textual-dev", "at": "pyproject.toml:38"}]}` | not measured |  | Reached as make console; argv keeps the make variable as Makefile:60 writes it; $(textual) is defined at Makefile:6 as $(run) textual, with $(run) at Makefile:4 as poetry run. |  | yes |  |  |  |  |  |
| builds | frogmouth |  |  | . | make, build | project | dichiarato | Makefile:36 | build: | Builds the wheel and the source archive into dist/. | `{"tools": [{"name": "make", "at": "Makefile:36"}, {"name": "poetry", "at": "Makefile:37"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| builds | frogmouth |  | Makefile:36 | . | poetry, build | project | dichiarato | Makefile:37 | poetry build | Builds the distributions with poetry-core. | `{"tools": [{"name": "poetry", "at": "Makefile:37"}]}` | not measured |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TEXTUAL | Textual feature flags; devtools makes the app log to the devtools console. | no | frogmouth | debug | Makefile:20 | no | connection to the Textual devtools console |  | `[{"where": "script", "at": "Makefile:20", "how": "literal"}]` |
| XDG_CONFIG_HOME | Base folder of the configuration file, read by the xdg library (defaults to ~/.config). | no | frogmouth | starts, debug | frogmouth/data/config.py:39 | no | location of configuration.json |  |  |
| XDG_DATA_HOME | Base folder of the bookmarks and history files, read by the xdg library (defaults to ~/.local/share). | no | frogmouth | starts, debug | frogmouth/data/data_directory.py:19 | no | location of bookmarks.json and history.json |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| README.md, ChangeLog.md, LICENSE | documentation, not code |
| poetry.lock | lockfile generated by Poetry, not code |
| Discord, Textual and Textualize links (the discord command, the About dialog links) | the app only hands these URLs to the web browser and never connects to them, so they are not nodes; the opening is drawn as calls to Web browser |
| Back and forward navigation (ctrl+left, ctrl+right), reload (ctrl+r), table of contents jumps and in-document anchors | they stay inside Document Viewer and Navigation Sidebar with their in-memory state and touch no other node, so they are not separate flows |
| Tests and continuous integration | the repository has no test files and no CI workflow, so there is no test or CI flow |
| Formatting (black, isort, the pre-commit hook), Textual preview targets (borders, colours, easing, keys, diagnose), update, repl, shell and housekeeping Makefile targets | developer conveniences that produce no artefact of the system; they belong to Development tasks without a flow of their own |
| Markdown extensions setting (markdown_extensions in configuration.json) | read by frogmouth/utility/type_tests.py to decide what counts as Markdown; no screen writes it, it is only edited by hand in the file |

### Of the graph

| what | class |
| --- | --- |
| Frogmouth is a terminal application with no HTTP server or routes (`routes` is empty); it enters through the command line, key bindings, address bar commands and Textual messages | no_http_routes |
| Widgets post Textual messages (Omnibox.*Command, LocalFiles.Goto, Bookmarks.Goto, History.Goto/Delete/Clear, Viewer.LocationChanged/HistoryUpdated) that Main handles through on_<widget>_<message> methods joined by naming convention | framework_callback |
| Address bar commands are dispatched with getattr(self, f"command_{...}") over an alias table (omnibox.py:44-61) | dynamic_dispatch |
| markdown_it, mdit_py_plugins and rich are imported directly but come only as transitive dependencies of textual | transitive_import |
| The repository has no test files and no CI workflow | no_tests |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| frogmouth | Frogmouth has no login of any kind | it is a local terminal viewer; the forges and web servers it reads are fetched anonymously | no_login |
| frogmouth | the repository has no test files and declares no test runner | no tests folder, no pytest or other runner in pyproject.toml, no CI workflow | no_tests |
| frogmouth | Markdown Viewer has no interface tests | there are no tests at all, and no Textual snapshot or pilot tests | no_ui_tests |
| frogmouth | lint (pylint), typecheck and stricttypecheck (mypy), checkall, black, isort, reformat, the pre-commit black hook, clean, update (poetry update), borders, colours, diagnose, easing, keys, repl, shell, help and housekeeping Makefile targets | lint, type check, format, dependency update, Textual preview tools and housekeeping are none of the five kinds | other_kind |
| frogmouth | black target (Makefile:78) | it runs $(black), defined at Makefile:9 as poetry run black, but black is neither in pyproject.toml nor in poetry.lock; it exists only as the pre-commit hook pinned in .pre-commit-config.yaml, so whether poetry run finds a black depends on the machine. The isort target (Makefile:82) runs isort, which poetry.lock installs as a dependency of pylint (poetry.lock:903) | not_established |
