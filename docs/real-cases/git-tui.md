# git-tui application (`git-tui`)

Written by `python tests/references/case_pages.py` from the references in `examples/git-tui/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/ArthurSonzogni/git-tui |
| commit | 43e954de171444168ab1b896200491506487ff4f |
| licence | MIT |
| why | Single C++ and CMake terminal application providing interactive Git diff and log views, with other subcommands delegated to native Git. It uses FTXUI and subprocess, a find-or-fetch CMake resolver, a Linux/macOS/Windows compiler matrix, CPack release artifacts and a separate Snap recipe. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 14 |
| flows | 6 |
| flow steps | 31 |
| modules | 1 |
| entry points | 8 |
| routes joined to callers | 0 |
| external calls | 6 |
| stores | 2 |
| declared commands | 9 |
| proposed commands | 1 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| git-tui application | applicazione |  |  | C++ terminal application providing Git diff and history views. | `[{"at": "CMakeLists.txt:22", "has": "add_executable(git-tui"}]` | src, CMakeLists.txt |  |  |  |  |  |
| Command dispatcher | funzionalità |  | git-tui application | Dispatches diff, log, help and version or forwards arguments to Git. | `[{"at": "src/main.cpp:27", "has": "gittui::diff::main"}, {"at": "src/main.cpp:45", "has": "gittui::git::main"}]` | src/main.cpp |  |  |  |  |  |
| Diff TUI | schermata |  | git-tui application | Interactive changed-file list and split or joined patch viewer with hunk context controls. | `[{"at": "src/diff.cpp:261", "has": "\"git\", \"diff\""}, {"at": "src/diff.cpp:377", "has": "screen.Loop(final_container)"}]` | src/diff.cpp, src/diff.hpp |  |  |  |  |  |
| Commit log TUI | schermata |  | git-tui application | Walks commit parents from HEAD and displays commit descriptions or selected file changes. | `[{"at": "src/log.cpp:127", "has": "todo.push(ResolveHead())"}, {"at": "src/log.cpp:320", "has": "screen.Loop(container)"}]` | src/log.cpp, src/log.hpp |  |  |  |  |  |
| Diff parser and rendering | funzionalità |  | git-tui application | Parses unified diff output and builds scrollable split or joined terminal layouts. | `[{"at": "src/diff.cpp:60", "has": "std::vector<File> Parse"}, {"at": "src/diff.cpp:236", "has": "RenderSplit(hunk)"}, {"at": "src/scroller.cpp:41", "has": "bool OnEvent(Event event)"}]` | src/diff.cpp, src/scroller.cpp, src/section.cpp |  |  |  |  |  |
| Native Git delegation | funzionalità |  | git-tui application | Builds an argument vector for native Git and returns the child exit status. | `[{"at": "src/git.cpp:17", "has": "args.push_back(argv[i])"}, {"at": "src/git.cpp:19", "has": ".returncode"}]` | src/git.cpp |  |  |  |  |  |
| Help and version | funzionalità |  | git-tui application | Prints usage or the version substituted by CMake. | `[{"at": "src/help.cpp:14", "has": "git tui <command>"}, {"at": "src/version.cpp:12", "has": "project_version"}]` | src/help.cpp, src/version.cpp, src/environment.h.in |  |  |  |  |  |
| CMake and release packaging | altro |  | git-tui application | Configures dependencies, compiles the target and packages it with CPack or Snap. | `[{"at": "CMakeLists.txt:101", "has": "include(CPack)"}, {"at": ".github/workflows/build.yaml:58", "has": "cmake --build . --target git-tui"}, {"at": "snap/snapcraft.yaml:18", "has": "plugin: cmake"}]` | CMakeLists.txt, cmake, .github/workflows/build.yaml, snap, tools |  |  |  |  |  |
| Terminal user | attore | external |  | Invokes the Git extension and navigates its terminal views. | `[{"at": "README.md:58", "has": "git tui diff"}, {"at": "README.md:61", "has": "git tui log"}]` |  | README.md:58, README.md:61 |  |  |  |  |
| Terminal | dispositivo | external |  | Displays fullscreen FTXUI components and supplies keyboard and mouse events. | `[{"at": "src/diff.cpp:301", "has": "ScreenInteractive::Fullscreen"}, {"at": "src/scroller.cpp:42", "has": "event.is_mouse()"}]` |  | src/diff.cpp:301, src/scroller.cpp:42 |  |  |  |  |
| Git executable | servizio o API | external |  | Local Git executable queried through subprocess argument lists. | `[{"at": "src/git.cpp:13", "has": "\"git\""}, {"at": "src/log.cpp:35", "has": "\"git\", \"rev-list\""}]` |  | src/git.cpp:13, src/log.cpp:35 | provider | local repository commands | child process |  |
| Local Git repository | filesystem | external |  | The current checkout supplying working-tree changes and commit history. | `[{"at": "src/diff.cpp:261", "has": "\"git\", \"diff\""}, {"at": "src/log.cpp:35", "has": "\"git\", \"rev-list\", \"HEAD\""}]` |  | src/diff.cpp:261, src/log.cpp:35 |  |  |  |  |
| GitHub dependency repositories | servizio o API | external |  | Optional remote sources from which CMake fetches missing development dependencies. | `[{"at": "CMakeLists.txt:11", "has": "github.com/ArthurSonzogni/ftxui"}, {"at": "CMakeLists.txt:16", "has": "github.com/benman64/subprocess"}]` |  | CMakeLists.txt:11, CMakeLists.txt:16 | provider | dependency source hosting | Git repositories over HTTPS | github |
| Github Actions | servizio o API | external |  | Runs configured compiler builds and packages for GitHub releases. | `[{"at": ".github/workflows/build.yaml:37", "has": "runs-on: "}, {"at": ".github/workflows/build.yaml:105", "has": "cmake --build . --target package"}]` |  | .github/workflows/build.yaml:37, .github/workflows/build.yaml:105 | provider | CI runner and artifact publication | GitHub Actions workflow | github.actions |

## 4. Flows

### View working-tree changes in the diff screen

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Terminal, Command dispatcher, Diff TUI, Git executable, Local Git repository, Diff parser and rendering |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Invokes git tui diff in a Git repository. |

**Effects**

| node | what |
| --- | --- |
| Terminal | Displays changed files and patch hunks when the diff has entries. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Command dispatcher | diff launch | attiva | README.md:58 | git tui diff |
| 2 | Command dispatcher | Diff TUI | diff subcommand | chiama | src/main.cpp:27 | gittui::diff::main |
| 3 | Diff TUI | Git executable | git diff with configured context and forwarded arguments | chiama | src/diff.cpp:261 | "git", "diff" |
| 4 | Local Git repository | Git executable | repository comparison data | legge | src/diff.cpp:261 | "git", "diff" |
| 5 | Git executable | Diff parser and rendering | unified diff on standard output | trasferisce | src/diff.cpp:273 | Parse(process.cout) |
| 6 | Diff parser and rendering | Terminal | interactive diff screen | trasferisce | src/diff.cpp:377 | screen.Loop(final_container) |

### Browse commit history and selected commit changes

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Terminal, Command dispatcher, Commit log TUI, Git executable, Local Git repository, Diff parser and rendering |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Invokes git tui log. |

**Effects**

| node | what |
| --- | --- |
| Terminal | Shows commit titles, description and file diffs. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Command dispatcher | log launch | attiva | README.md:61 | git tui log |
| 2 | Command dispatcher | Commit log TUI | log subcommand | chiama | src/main.cpp:30 | gittui::log::main |
| 3 | Commit log TUI | Git executable | resolve HEAD and query commit data | chiama | src/log.cpp:35 | "git", "rev-list" |
| 4 | Local Git repository | Git executable | commit objects | legge | src/log.cpp:69 | "cat-file" |
| 5 | Git executable | Commit log TUI | commit metadata text | trasferisce | src/log.cpp:78 | process.cout |
| 6 | Commit log TUI | Git executable | patch from parent to selected commit | chiama | src/log.cpp:159 | commit->hash + "~..." |
| 7 | Git executable | Diff parser and rendering | selected commit patch text | trasferisce | src/log.cpp:167 | diff::Parse(process.cout) |
| 8 | Commit log TUI | Terminal | interactive commit and file menus | trasferisce | src/log.cpp:320 | screen.Loop(container) |

### Change the diff display inside the terminal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Terminal, Diff TUI, Diff parser and rendering |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Terminal user | Uses the display keys or scroll controls in an open view. |

**Effects**

| node | what |
| --- | --- |
| Terminal | The view can switch layouts, change context, or scroll. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Terminal | keyboard or mouse event | attiva | src/scroller.cpp:42 | event.is_mouse() |
| 2 | Terminal | Diff TUI | layout toggle key | trasferisce | src/diff.cpp:352 | Event::Character('s') |
| 3 | Terminal | Diff parser and rendering | scroll events | trasferisce | src/scroller.cpp:46 | Event::ArrowUp |
| 4 | Diff TUI | Diff parser and rendering | select split or joined rendering | chiama | src/diff.cpp:236 | RenderSplit(hunk) |
| 5 | Diff parser and rendering | Terminal | new scroll position | trasferisce | src/scroller.cpp:38 | vscroll_indicator |

### Forward other supported arguments to native Git

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Command dispatcher, Native Git delegation, Git executable |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Invokes an unhandled Git subcommand through git tui. |

**Effects**

| node | what |
| --- | --- |
| Terminal user | The native Git command runs with forwarded arguments and its exit code is returned. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Command dispatcher | unhandled command arguments | attiva | src/main.cpp:42 | fallback to git |
| 2 | Command dispatcher | Native Git delegation | original subcommand and arguments | chiama | src/main.cpp:45 | gittui::git::main |
| 3 | Native Git delegation | Git executable | native Git process | chiama | src/git.cpp:19 | subprocess::run |
| 4 | Git executable | Terminal user | native command status | trasferisce | src/git.cpp:19 | .returncode |

### Print usage and version information

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Terminal, Command dispatcher, Help and version |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Requests help or version. |

**Effects**

| node | what |
| --- | --- |
| Terminal | Prints usage or the configured project version on standard output. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Command dispatcher | help/version option | attiva | src/main.cpp:32 | command == "version" |
| 2 | Command dispatcher | Help and version | help branch | chiama | src/main.cpp:36 | gittui::help::main |
| 3 | Command dispatcher | Help and version | version branch | chiama | src/main.cpp:33 | gittui::version::main |
| 4 | Help and version | Terminal | project version string | trasferisce | src/version.cpp:12 | std::cout << project_version |

### Configure and package the native application

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, CMake and release packaging, GitHub dependency repositories, git-tui application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Runs a compiler matrix or packages a tagged release. |

**Effects**

| node | what |
| --- | --- |
| CMake and release packaging | Builds the executable and creates platform-specific CPack artifacts on the release path. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CMake and release packaging | configure build matrix | attiva | .github/workflows/build.yaml:55 | cmake .. |
| 2 | CMake and release packaging | GitHub dependency repositories | fetch a dependency when no installed package is found | chiama | cmake/find_or_fetch_package.cmake:28 | FetchContent_Populate |
| 3 | CMake and release packaging | git-tui application | build the executable target | chiama | .github/workflows/build.yaml:58 | --target git-tui |
| 4 | CMake and release packaging | Github Actions | package outputs matched by workflow artifact paths | trasferisce | .github/workflows/build.yaml:109 | asset_path: |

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
| cmake-target | . | CMakeLists.txt |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | toolchains | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| git-tui | module | app | tui | yes | . | cmake | CMakeLists.txt |  | cpp, cmake, yaml, shell | cmake, ftxui, subprocess, git, cpack | `[{"tool": "cmake", "version": ">=3.15", "declared_in": "CMakeLists.txt:1"}]` | C++ terminal app built with FTXUI that gives interactive Git diff and log views and passes other subcommands to Git. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Git executable | servizio o API | src/git.cpp:13, src/log.cpp:35 |  |
| GitHub dependency repositories | servizio o API | CMakeLists.txt:11, CMakeLists.txt:16 | github |
| Github Actions | servizio o API | .github/workflows/build.yaml:37, .github/workflows/build.yaml:105 | github.actions |

## 9. Entry points

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| git-tui | Executable dispatch entrypoint | src/main.cpp::main | src/main.cpp:9 |

### command

| name | module | what | at |
| --- | --- | --- | --- |
| diff | git-tui | Open the interactive diff viewer. | src/main.cpp:27 |
| log | git-tui | Open the commit graph traversal and patch viewer. | src/main.cpp:30 |
| version | git-tui | Print the configured version. | src/main.cpp:33 |
| help | git-tui | Print subcommand usage. | src/main.cpp:36 |
| git fallback | git-tui | Invoke the native Git subprocess with user arguments. | src/main.cpp:45 |

### tui

| module | what | at |
| --- | --- | --- |
| git-tui | Diff event loop | src/diff.cpp:377 |
| git-tui | Log event loop | src/log.cpp:320 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | caller | at | operation |
| --- | --- | --- | --- | --- |
| child process | Git executable | src/diff.cpp:266 | src/diff.cpp:266 | git diff with selected context |
| child process | Git executable | src/log.cpp:35 | src/log.cpp:35 | git rev-list HEAD -1 |
| child process | Git executable | src/log.cpp:66 | src/log.cpp:66 | git cat-file commit |
| child process | Git executable | src/log.cpp:154 | src/log.cpp:154 | git diff for selected commit |
| child process | Git executable | src/git.cpp:19 | src/git.cpp:19 | forward original arguments and return status |
| build-time dependency fetch | GitHub dependency repositories | cmake/find_or_fetch_package.cmake:28 | cmake/find_or_fetch_package.cmake:28 | FetchContent populates git dependencies if missing |

## 12. Stores

| store | kind | reads | writes |
| --- | --- | --- | --- |
| local Git repository | filesystem | src/diff.cpp:261, src/log.cpp:35, src/log.cpp:66, src/log.cpp:154 |  |
| commit metadata cache | in-memory | src/log.cpp:59 | src/log.cpp:62 |

## 13. Configuration

| what | at |
| --- | --- |
| CMake project name and release version | CMakeLists.txt:2 |
| Installed-package lookup before fetching | cmake/find_or_fetch_package.cmake:4 |
| FTXUI fallback tag v7.0.0 | CMakeLists.txt:12 |
| subprocess fallback Git commit | CMakeLists.txt:17 |
| Generate the version header | CMakeLists.txt:67 |
| Platform-specific CPack generator list | CMakeLists.txt:77 |
| Debug builds across Linux GCC, Linux Clang, macOS clang and Windows MSVC | .github/workflows/build.yaml:20 |
| Separate Snap package version and packaging configuration | snap/snapcraft.yaml:2 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | needs | before | shell | note | surface | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | git-tui |  | . | sudo, snap, install, git-tui | project | dichiarato | README.md:37 | sudo snap install git-tui | Installs the published Snap package. | not measured | yes | `{"tools": [{"name": "Snap and installation privileges", "at": "README.md:37"}]}` |  |  |  |  |  |
| prepares | git-tui |  | build | cmake, .. | project | dichiarato | README.md:49 | cmake .. | Configures the source build in the build directory, resolving or fetching dependencies. | not measured | yes | `{"tools": [{"name": "CMake >=3.15", "at": "CMakeLists.txt:1"}, {"name": "C++ compiler", "at": "CMakeLists.txt:3"}, {"name": "Git for FetchContent fallback when dependencies are absent", "at": "cmake/find_or_fetch_package.cmake:16"}], "services": [{"name": "GitHub dependency repositories for FetchContent fallback", "at": "CMakeLists.txt:11"}]}` | `[{"root": ".", "argv": ["mkdir", "build"], "declared_in": "README.md:47"}]` |  |  |  |  |
| prepares | git-tui |  | build | cmake, .., -DCMAKE_CXX_COMPILER=${{ matrix.compiler }}, -DCMAKE_BUILD_TYPE=Debug | ci | dichiarato | .github/workflows/build.yaml:55 | cmake .. | Configures a Debug build using the CI compiler matrix. | not measured |  | `{"tools": [{"name": "CMake >=3.15", "at": "CMakeLists.txt:1"}, {"name": "C++ compiler", "at": "CMakeLists.txt:3"}, {"name": "Git for FetchContent fallback when dependencies are absent", "at": "cmake/find_or_fetch_package.cmake:16"}], "services": [{"name": "GitHub dependency repositories for FetchContent fallback", "at": "CMakeLists.txt:11"}]}` | `[{"root": ".", "argv": ["mkdir", "build"], "declared_in": ".github/workflows/build.yaml:53"}]` | yes | GitHub Actions substitutes the compiler. The Windows job enables the MSVC command prompt first. |  |  |
| prepares | git-tui |  | build | cmake, .., -DCMAKE_BUILD_TYPE=Release | ci | dichiarato | .github/workflows/build.yaml:104 | cmake ..  -DCMAKE_BUILD_TYPE=Release | Configures the Release packaging build. | not measured |  | `{"tools": [{"name": "CMake >=3.15", "at": "CMakeLists.txt:1"}, {"name": "C++ compiler", "at": "CMakeLists.txt:3"}, {"name": "Git for FetchContent fallback when dependencies are absent", "at": "cmake/find_or_fetch_package.cmake:16"}], "services": [{"name": "GitHub dependency repositories for FetchContent fallback", "at": "CMakeLists.txt:11"}]}` | `[{"root": ".", "argv": ["mkdir", "build"], "declared_in": ".github/workflows/build.yaml:102"}]` |  |  |  |  |
| builds | git-tui |  | build | sudo, make, install, -j | project | dichiarato | README.md:50 | sudo make install -j | Builds and installs the binary into the CMake installation prefix on a Make-based system. | not measured | yes | `{"tools": [{"name": "CMake >=3.15", "at": "CMakeLists.txt:1"}, {"name": "C++ compiler", "at": "CMakeLists.txt:3"}, {"name": "Make and system-prefix install permission", "at": "README.md:50"}]}` | `[{"root": ".", "argv": ["mkdir", "build"], "declared_in": "README.md:47"}, {"root": "build", "argv": ["cmake", ".."], "declared_in": "README.md:49"}]` |  |  |  |  |
| builds | git-tui |  | build | cmake, --build, ., --target, git-tui | ci | dichiarato | .github/workflows/build.yaml:58 | cmake --build . --target git-tui | Compiles the application in the CI Debug matrix. | not measured |  | `{"tools": [{"name": "CMake >=3.15", "at": "CMakeLists.txt:1"}, {"name": "C++ compiler", "at": "CMakeLists.txt:3"}]}` | `[{"root": ".", "argv": ["mkdir", "build"], "declared_in": ".github/workflows/build.yaml:53"}, {"root": "build", "argv": ["cmake", "..", "-DCMAKE_CXX_COMPILER=${{ matrix.compiler }}", "-DCMAKE_BUILD_TYPE=Debug"], "declared_in": ".github/workflows/build.yaml:55", "shell": true}]` |  | Matrix: Linux GCC (ubuntu-latest), Linux Clang (ubuntu-latest), MacOS clang (macos-latest), Windows MSVC (windows-latest). The job labelled Tests performs a build check. |  |  |
| builds | git-tui |  | build | cmake, --build, ., --target, package, --config, Release | ci | dichiarato | .github/workflows/build.yaml:105 | cmake --build . --target package --config Release | Runs the build-system packaging target to produce release artifacts using CPack. | not measured |  | `{"tools": [{"name": "CMake >=3.15", "at": "CMakeLists.txt:1"}, {"name": "C++ compiler", "at": "CMakeLists.txt:3"}]}` | `[{"root": ".", "argv": ["mkdir", "build"], "declared_in": ".github/workflows/build.yaml:102"}, {"root": "build", "argv": ["cmake", "..", "-DCMAKE_BUILD_TYPE=Release"], "declared_in": ".github/workflows/build.yaml:104"}]` |  | The release package matrix includes Linux, macOS and Windows. |  |  |
| starts | git-tui | Diff TUI | . | git, tui, diff | project | dichiarato | README.md:58 | git tui diff | Opens the interactive working-tree diff view when the Git command returns displayable changes. | not measured | yes | `{"tools": [{"name": "Git executable on PATH", "at": "src/git.cpp:13"}, {"name": "Interactive terminal and installed git-tui binary", "at": "README.md:54"}]}` |  |  | Run inside the repository to inspect. | tui | yes |
| starts | git-tui | Commit log TUI | . | git, tui, log | project | dichiarato | README.md:61 | git tui log | Opens the commit browser, starting at HEAD and walking parent commits. | not measured | yes | `{"tools": [{"name": "Git executable on PATH", "at": "src/git.cpp:13"}, {"name": "Interactive terminal and installed git-tui binary", "at": "README.md:54"}]}` |  |  | Run inside a repository with commits. This view does not forward log arguments. | tui | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | surface | interactive | before | needs | in_daodan | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | git-tui | Commit log TUI | . | gdb, --args, ./build/git-tui, log | proposal | proposto | Starts the commit browser under GDB in a Linux checkout with a commit at HEAD. | The CI Debug configuration provides a symbol-bearing executable. GDB can launch that binary in a terminal on Linux. | .github/workflows/build.yaml:57, CMakeLists.txt:22, src/main.cpp:30 | tui | yes | `[{"root": ".", "argv": ["cmake", "-S", ".", "-B", "build", "-DCMAKE_BUILD_TYPE=Debug"], "rests_on": [".github/workflows/build.yaml:55", ".github/workflows/build.yaml:57"]}, {"root": ".", "argv": ["cmake", "--build", "build", "--target", "git-tui"], "rests_on": [".github/workflows/build.yaml:58"]}]` | `{"tools": [{"name": "GDB (proposed debugger for Linux)", "at": ".github/workflows/build.yaml:21"}, {"name": "Git executable and interactive terminal", "at": "src/log.cpp:118"}]}` | not measured | The build workflow supplies the Linux context and does not install a debugger. |

## 16. Environment variables and credentials

None.

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Native Git fallback behaviors | The wrapper delegates normal Git commands to the installed Git executable. Actual repository changes and network use depend on those commands and Git configuration. |
| Rendering behavior for every patch form | The viewer parses unified diff output. Binary and other nonstandard outputs are not covered by an automated repository test. |

### Of the graph

| what | why |
| --- | --- |
| No hosted API or server routes. | Runtime primarily invokes native Git and drives a local interactive terminal. |
| Effective dependency versions when packages are preinstalled. | The CMake lookup accepts installed packages. The fallback tag and revision do not force an installed version. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| git-tui | No automated test runner or test target is declared. | The GitHub Actions job named Tests configures and compiles git-tui. CMake does not add a CTest test. | no_tests |
| git-tui | No debugger launch configuration is declared. | The Debug target is documented in CI. The GDB launch is a local proposal. | no_debug |
| git-tui | No login is required for the local TUI views. | Diff and log query the local Git repository. Authentication used by other delegated Git operations is owned by Git. | no_login |
| git-tui | Help/version, release upload and formatting are distinct from the lifecycle commands. | src/help.cpp and src/version.cpp print text. The CI workflow handles release upload, and tools/format.sh and tools/iwyu.sh are maintenance scripts. | other_kind |
