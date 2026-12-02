# htop (`htop`)

Written by `python tests/references/case_pages.py` from the references in `examples/htop/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/htop-dev/htop |
| commit | b9dc8aae875cfe2f6f21131bd86c56b8b4c8ef6d |
| licence | GPL-2.0-or-later |
| why | Cross-platform C99 ncurses terminal process viewer built with GNU Autotools, featuring multi-OS platform backends, an optional Performance Co-Pilot (pcp-htop) build variant, dlopen optional libraries, and a Lua/busted PTY TUI test suite. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 49 |
| flows | 14 |
| flow steps | 104 |
| modules | 1 |
| entry points | 56 |
| routes joined to callers | 0 |
| external calls | 13 |
| stores | 4 |
| declared commands | 32 |
| proposed commands | 3 |
| environment variables | 29 |
| of which secret | 2 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| htop | altro |  |  |  | Cross-platform interactive C99 ncurses process viewer and system monitor, including its native OS backends, the optional Performance Co-Pilot (pcp-htop) client variant, Autotools build and test tooling, and repository CI automation. | . | `[{"at": "configure.ac:17", "has": "AC_INIT([htop]"}, {"at": "README.md:15", "has": "cross-platform interactive process viewer"}]` |  |  |  |  |  |
| htop TUI | applicazione |  | htop | Terminal | The interactive ncurses terminal application: CLI startup, live meters and process table, interactive search/filter/sort/tree views, process control panels, inspection screens, setup UI, and htoprc/history persistence. | htop.c, CommandLine.c, CommandLine.h, CRT.c, CRT.h, ScreenManager.c, ScreenManager.h, MainPanel.c, MainPanel.h, Action.c, Action.h, Header.c, Header.h, HeaderLayout.h, Panel.c, Panel.h, FunctionBar.c, FunctionBar.h, IncSet.c, IncSet.h, LineEditor.c, LineEditor.h, History.c, History.h, Settings.c, Settings.h, Machine.c, Machine.h, ProcessTable.c, ProcessTable.h, Process.c, Process.h, Table.c, Table.h, Row.c, Row.h, RowField.h, UsersTable.c, UsersTable.h, Affinity.c, Affinity.h, Scheduling.c, Scheduling.h, Meter.c, Meter.h, MeterMode.h, CPUMeter.c, CPUMeter.h, MemoryMeter.c, MemoryMeter.h, SwapMeter.c, SwapMeter.h, MemorySwapMeter.c, MemorySwapMeter.h, LoadAverageMeter.c, LoadAverageMeter.h, TasksMeter.c, TasksMeter.h, UptimeMeter.c, UptimeMeter.h, DateTimeMeter.c, DateTimeMeter.h, BatteryMeter.c, BatteryMeter.h, HostnameMeter.c, HostnameMeter.h, DiskIOMeter.c, DiskIOMeter.h, NetworkIOMeter.c, NetworkIOMeter.h, FileDescriptorMeter.c, FileDescriptorMeter.h, SysArchMeter.c, SysArchMeter.h, GPUMeter.c, GPUMeter.h, DynamicColumn.c, DynamicColumn.h, DynamicMeter.c, DynamicMeter.h, DynamicScreen.c, DynamicScreen.h, CategoriesPanel.c, CategoriesPanel.h, DisplayOptionsPanel.c, DisplayOptionsPanel.h, HeaderOptionsPanel.c, HeaderOptionsPanel.h, MetersPanel.c, MetersPanel.h, AvailableMetersPanel.c, AvailableMetersPanel.h, ScreensPanel.c, ScreensPanel.h, ScreenTabsPanel.c, ScreenTabsPanel.h, ColumnsPanel.c, ColumnsPanel.h, AvailableColumnsPanel.c, AvailableColumnsPanel.h, ColorsPanel.c, ColorsPanel.h, SignalsPanel.c, SignalsPanel.h, AffinityPanel.c, AffinityPanel.h, InfoScreen.c, InfoScreen.h, OpenFilesScreen.c, OpenFilesScreen.h, ProcessLocksScreen.c, ProcessLocksScreen.h, TraceScreen.c, TraceScreen.h, EnvScreen.c, EnvScreen.h, CommandScreen.c, CommandScreen.h, BacktraceScreen.c, BacktraceScreen.h, Hashtable.c, Hashtable.h, Vector.c, Vector.h, Object.c, Object.h, ListItem.c, ListItem.h, OptionItem.c, OptionItem.h, RichString.c, RichString.h, XUtils.c, XUtils.h, Macros.h, Debug.h, ProvideCurses.h, ProvideTerm.h, htop.desktop, htop.png, htop.svg, htop-logo.png | `[{"at": "htop.c:16", "has": "int main(int argc, char** argv)"}, {"at": "Makefile.am:2", "has": "bin_PROGRAMS = htop"}]` |  |  |  |  |  |
| pcp-htop | applicazione |  | htop | Terminal | The Performance Co-Pilot build variant (--enable-pcp) that reuses the htop TUI while sampling live local/remote hosts or PCP archives through libpcp PMAPI and INI-configured dynamic columns, meters, and screen tabs. | pcp-htop.c, pcp | `[{"at": "pcp-htop.c:19", "has": "int main(int argc, char** argv)"}, {"at": "Makefile.am:5", "has": "bin_PROGRAMS = pcp-htop"}]` |  |  |  |  |  |
| Platform backends | funzionalità |  | htop |  | Operating-system-specific implementations of process enumeration, host meters, hardware/kernel probes, ZFS ARC stats, ptrace unwinding, and symbol demangling selected at configure time. | linux, freebsd, dragonflybsd, netbsd, openbsd, darwin, solaris, generic, zfs, unsupported | `[{"at": "configure.ac:34", "has": "case \"$host_os\" in"}, {"at": "Makefile.am:27", "has": "$(top_srcdir)/$(my_htop_platform)"}]` |  |  |  |  |  |
| Build and test suite | altro |  | htop |  | GNU Autotools build configuration, Lua/busted PTY test suite, Valgrind leak-check script, Include-What-You-Use runner, and PCP configuration linter. | autogen.sh, configure.ac, Makefile.am, m4, test_spec.lua, scripts, iwyu, check-pcp-style.sh | `[{"at": "autogen.sh:2", "has": "autoreconf --force --install"}, {"at": "test_spec.lua:193", "has": "describe(\"htop test suite\""}]` |  |  |  |  |  |
| Repository automation | altro |  | htop |  | GitHub Actions workflows for multi-OS CI builds, sanitizers, CodeQL, Coverity Scan, and release archives, plus Dependabot and legacy Travis CI configurations. | .github, .travis.yml | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": ".github/workflows/build_release.yml:1", "has": "Release"}]` |  |  |  |  |  |
| CLI entry and runtime loop | funzionalità |  | htop TUI |  | Parses command-line flags and NO_COLOR/LC_CTYPE/LC_ALL/TERM environment variables, initializes ncurses and crash signal handlers, runs the screen manager, and saves changed settings on clean exit. | htop.c, CommandLine.c, CommandLine.h, CRT.c, CRT.h | `[{"at": "CommandLine.c:409", "has": "int CommandLine_run(int argc, char** argv)"}, {"at": "CRT.c:1186", "has": "void CRT_init("}]` |  |  |  |  |  |
| Main screen | schermata |  | htop TUI | Terminal | Primary interactive TUI view showing configurable header meters, screen tabs (Main, I/O, or dynamic tabs), the sortable/filterable process list or tree, incremental search/filter bar, and function bar. | ScreenManager.c, ScreenManager.h, MainPanel.c, MainPanel.h, Header.c, Header.h, HeaderLayout.h, Panel.c, Panel.h, FunctionBar.c, FunctionBar.h, IncSet.c, IncSet.h, LineEditor.c, LineEditor.h, Action.c, Action.h | `[{"at": "MainPanel.c:241", "has": "MainPanel* MainPanel_new(void)"}, {"at": "ScreenManager.c:244", "has": "void ScreenManager_run("}]` |  |  |  |  |  |
| Setup screen | schermata |  | htop TUI | Terminal | F2/S/C configuration interface with categories for Display options, Header layout, Meters, Screen tabs (PCP), Screens/Columns, and Colors. | CategoriesPanel.c, CategoriesPanel.h, DisplayOptionsPanel.c, DisplayOptionsPanel.h, HeaderOptionsPanel.c, HeaderOptionsPanel.h, MetersPanel.c, MetersPanel.h, AvailableMetersPanel.c, AvailableMetersPanel.h, ScreensPanel.c, ScreensPanel.h, ScreenTabsPanel.c, ScreenTabsPanel.h, ColumnsPanel.c, ColumnsPanel.h, AvailableColumnsPanel.c, AvailableColumnsPanel.h, ColorsPanel.c, ColorsPanel.h | `[{"at": "CategoriesPanel.c:172", "has": "CategoriesPanel* CategoriesPanel_new("}, {"at": "Action.c:106", "has": "ScreenManager_run(scr, NULL, NULL, \"Setup\")"}]` |  |  |  |  |  |
| Help screen | schermata |  | htop TUI | Terminal | F1/h/? full-screen legend showing CPU, memory, and swap bar color codes, process state codes, and all interactive key bindings. | Action.c::actionHelp | `[{"at": "Action.c:766", "has": "static Htop_Reaction actionHelp(State* st)"}]` |  |  |  |  |  |
| Kill signal panel | schermata |  | htop TUI | Terminal | F9/k side panel listing POSIX signals to send to the selected or tagged processes. | SignalsPanel.c, SignalsPanel.h, Action.c::actionKill | `[{"at": "SignalsPanel.c:23", "has": "Panel* SignalsPanel_new("}, {"at": "Action.c:533", "has": "SignalsPanel_new(preSelectedSignal)"}]` |  |  |  |  |  |
| Process tuning panels | schermata |  | htop TUI | Terminal | Interactive picker panels for changing a process's CPU affinity (a), POSIX scheduling policy and priority (Y), and Linux I/O scheduling priority (i). | AffinityPanel.c, AffinityPanel.h, Scheduling.c, Scheduling.h, linux/IOPriorityPanel.c, linux/IOPriorityPanel.h | `[{"at": "AffinityPanel.c:379", "has": "Panel* AffinityPanel_new("}, {"at": "Scheduling.c:42", "has": "Panel* Scheduling_newPolicyPanel("}, {"at": "linux/IOPriorityPanel.c:22", "has": "Panel* IOPriorityPanel_new("}]` |  |  |  |  |  |
| Open files screen | schermata |  | htop TUI | Terminal | Modal InfoScreen (key l) displaying a snapshot of files and sockets open in the selected process by parsing lsof output. | OpenFilesScreen.c, OpenFilesScreen.h, InfoScreen.c, InfoScreen.h | `[{"at": "OpenFilesScreen.c:80", "has": "OpenFilesScreen* OpenFilesScreen_new("}]` |  |  |  |  |  |
| File locks screen | schermata |  | htop TUI | Terminal | Modal InfoScreen (key x) showing active file locks held by the selected process. | ProcessLocksScreen.c, ProcessLocksScreen.h | `[{"at": "ProcessLocksScreen.c:23", "has": "ProcessLocksScreen* ProcessLocksScreen_new("}]` |  |  |  |  |  |
| System call trace screen | schermata |  | htop TUI | Terminal | Modal InfoScreen (key s) streaming live system calls of the selected process from strace (Linux) or truss (BSD/Solaris). | TraceScreen.c, TraceScreen.h | `[{"at": "TraceScreen.c:37", "has": "TraceScreen* TraceScreen_new("}]` |  |  |  |  |  |
| Process environment screen | schermata |  | htop TUI | Terminal | Modal InfoScreen (key e) displaying the environment variables of the selected process. | EnvScreen.c, EnvScreen.h | `[{"at": "EnvScreen.c:25", "has": "EnvScreen* EnvScreen_new("}]` |  |  |  |  |  |
| Process command screen | schermata |  | htop TUI | Terminal | Modal InfoScreen (key w) displaying the full wrapped command line of the selected process. | CommandScreen.c, CommandScreen.h | `[{"at": "CommandScreen.c:81", "has": "CommandScreen* CommandScreen_new("}]` |  |  |  |  |  |
| Process backtrace screen | schermata |  | htop TUI | Terminal | Optional modal screen (key b, --enable-backtrace) showing stack frames of the selected process and its threads, with optional symbol demangling. | BacktraceScreen.c, BacktraceScreen.h | `[{"at": "BacktraceScreen.c:248", "has": "BacktracePanel* BacktracePanel_new("}]` |  |  |  |  |  |
| Process and system monitor | funzionalità |  | htop TUI |  | Core data model and sampling engine for host metrics, meters, tables, processes, users, and OS process-control operations (kill, setpriority, affinity, scheduler). | Machine.c, Machine.h, ProcessTable.c, ProcessTable.h, Process.c, Process.h, Table.c, Table.h, Row.c, Row.h, RowField.h, UsersTable.c, UsersTable.h, Affinity.c, Affinity.h, Scheduling.c::Scheduling_rowSetPolicy, Scheduling.c::Scheduling_readProcessPolicy, Meter.c, Meter.h, MeterMode.h, CPUMeter.c, CPUMeter.h, MemoryMeter.c, MemoryMeter.h, SwapMeter.c, SwapMeter.h, MemorySwapMeter.c, MemorySwapMeter.h, LoadAverageMeter.c, LoadAverageMeter.h, TasksMeter.c, TasksMeter.h, UptimeMeter.c, UptimeMeter.h, DateTimeMeter.c, DateTimeMeter.h, BatteryMeter.c, BatteryMeter.h, HostnameMeter.c, HostnameMeter.h, DiskIOMeter.c, DiskIOMeter.h, NetworkIOMeter.c, NetworkIOMeter.h, FileDescriptorMeter.c, FileDescriptorMeter.h, SysArchMeter.c, SysArchMeter.h, GPUMeter.c, GPUMeter.h, DynamicColumn.c, DynamicColumn.h, DynamicMeter.c, DynamicMeter.h, DynamicScreen.c, DynamicScreen.h | `[{"at": "Machine.c:100", "has": "void Machine_scanTables(Machine* this)"}, {"at": "Process.c:928", "has": "kill(Process_getPid(this), sgn.i)"}]` |  |  |  |  |  |
| Settings and history manager | funzionalità |  | htop TUI |  | Resolves XDG and legacy file locations, parses and atomically rewrites htoprc configuration files, and loads, migrates, and saves incremental search/filter history. | Settings.c, Settings.h, History.c, History.h | `[{"at": "Settings.c:1042", "has": "Settings* Settings_new("}, {"at": "History.c:87", "has": "History* History_new("}]` |  |  |  |  |  |
| htoprc configuration file | filesystem |  | htop TUI |  | User or system htoprc file ($HTOPRC, $XDG_CONFIG_HOME/htop/htoprc, ~/.config/htop/htoprc, ~/.pcp/htop/htoprc, legacy ~/.htoprc, or $SYSCONFDIR/htoprc) read at startup and atomically rewritten on clean exit when changed. | Settings.c::Settings_read, Settings.c::Settings_write, store:filesystem/htoprc | `[{"at": "Settings.c:1093", "has": "getenv(\"HTOPRC\")"}, {"at": "Settings.c:767", "has": "int Settings_write("}]` |  |  |  |  |  |
| Search and filter history file | filesystem |  | htop TUI |  | Line-delimited search and filter history file at $XDG_STATE_HOME/htop/htop_history (or ~/.local/state/htop/htop_history), migrated from legacy config directories when present. | History.c::History_load, History.c::History_save, store:filesystem/htop_history | `[{"at": "Settings.c:1023", "has": "htop_history"}, {"at": "History.c:113", "has": "void History_save("}]` |  |  |  |  |  |
| User settings | entità |  | htop TUI | htoprc configuration file | Persisted layout, header meters, screens, columns, sort keys, color scheme, update delay, mouse toggle, and display options. | Settings.h::Settings, store:filesystem/htoprc | `[{"at": "Settings.h:58", "has": "typedef struct Settings_"}]` |  |  |  |  |  |
| Search and filter history | entità |  | htop TUI | Search and filter history file | Deduplicated list of recent incremental search and filter terms shared across sessions. | History.h::History, store:filesystem/htop_history | `[{"at": "History.h:18", "has": "typedef struct History_"}]` |  |  |  |  |  |
| PCP PMAPI client | funzionalità |  | pcp-htop |  | Opens a Performance Co-Pilot context (host pmcd, archive, or local PMDA), resolves metric descriptors, enables per-client thread visibility, and samples host and process metrics. | pcp-htop.c, pcp/Platform.c, pcp/Platform.h, pcp/ProcessField.h, pcp/Metric.c, pcp/Metric.h, pcp/PCPMachine.c, pcp/PCPMachine.h, pcp/PCPProcessTable.c, pcp/PCPProcessTable.h, pcp/PCPProcess.c, pcp/PCPProcess.h, pcp/Instance.c, pcp/Instance.h, pcp/InDomTable.c, pcp/InDomTable.h | `[{"at": "pcp/Platform.c:374", "has": "pmNewContext(opts.context, source)"}, {"at": "pcp/Metric.c:241", "has": "pmFetch(total, pcp->fetch, &pcp->result)"}]` |  |  |  |  |  |
| PCP dynamic extensions | funzionalità |  | pcp-htop |  | Scans and parses INI configuration directories at startup to register custom PCP columns, meters, and dynamic screen tabs. | pcp/PCPDynamicColumn.c, pcp/PCPDynamicColumn.h, pcp/PCPDynamicMeter.c, pcp/PCPDynamicMeter.h, pcp/PCPDynamicScreen.c, pcp/PCPDynamicScreen.h | `[{"at": "pcp/PCPDynamicColumn.c:206", "has": "void PCPDynamicColumns_init("}, {"at": "pcp/PCPDynamicScreen.c:299", "has": "void PCPDynamicScreens_init("}]` |  |  |  |  |  |
| PCP configuration files | filesystem |  | pcp-htop |  | INI-style configuration files defining dynamic PCP columns, meters, and screens, bundled in pcp/ and loaded from PCP_HTOP_DIR, XDG config, system sysconf, and share directories. | pcp/columns, pcp/meters, pcp/screens | `[{"at": "pcp/PCPDynamicColumn.c:210", "has": "getenv(\"PCP_HTOP_DIR\")"}, {"at": "pcp/screens/cgroups:5", "has": "[cgroups]"}]` |  |  |  |  |  |
| Linux backend | funzionalità |  | Platform backends |  | Reads /proc and /sys for CPU, memory, swap, ZRAM, Zswap, hugepages, PSI, cgroups, GPU fdinfo, SELinux, and processes; optionally uses libcap, dlopen libsensors, dlopen libnl-3 delay accounting, libsystemd/systemctl, and OpenRC rc-status. | linux | `[{"at": "linux/LinuxMachine.c:864", "has": "void Machine_scan(Machine* super)"}, {"at": "linux/LinuxProcessTable.c:1891", "has": "LinuxProcessTable_recurseProcTree("}]` |  |  |  |  |  |
| BSD, macOS and Solaris backends | funzionalità |  | Platform backends |  | Platform backends for FreeBSD, DragonFlyBSD, NetBSD, OpenBSD, Darwin/macOS, and Solaris/illumos using sysctl, libkvm, libdevstat, libprop, Mach/IOKit, and libkstat/libproc, plus ZFS ARC meters. | freebsd, dragonflybsd, netbsd, openbsd, darwin, solaris, zfs | `[{"at": "freebsd/FreeBSDMachine.c:139", "has": "kvm_openfiles("}, {"at": "darwin/DarwinMachine.c:71", "has": "host_statistics64("}, {"at": "solaris/SolarisMachine.c:304", "has": "kstat_open()"}]` |  |  |  |  |  |
| Shared platform helpers | funzionalità |  | Platform backends |  | Shared clock, hostname, uname, sysctl ZFS/fd helpers, ptrace/libunwind-ptrace stack unwinding, C++ demangling, and the skeleton unsupported platform backend. | generic, unsupported | `[{"at": "generic/UnwindPtrace.c:54", "has": "void UnwindPtrace_makeBacktrace("}, {"at": "generic/Demangle.c:22", "has": "char* Demangle_demangle("}]` |  |  |  |  |  |
| CI workflow | altro |  | Repository automation | Github Actions | GitHub Actions CI building and distchecking htop across Linux, macOS, BSDs, and Solaris, running clang-analyzer and ASan/UBSan smoke runs, and linting whitespace and PCP config style. | .github/workflows/ci.yml, .github/workflows/htoprc | `[{"at": ".github/workflows/ci.yml:14", "has": "build-ubuntu-latest-minimal-gcc:"}, {"at": ".github/workflows/ci.yml:238", "has": "./htop -n 5"}]` |  |  |  |  |  |
| Release archive workflow | altro |  | Repository automation | Github Actions | Packages the tagged source tree with autoreconf into a .tar.xz archive and SHA-256 checksum when a GitHub Release is created and uploads both assets. | .github/workflows/build_release.yml | `[{"at": ".github/workflows/build_release.yml:24", "has": "autoreconf -i"}, {"at": ".github/workflows/build_release.yml:34", "has": "actions/upload-release-asset@v1"}]` |  |  |  |  |  |
| CodeQL analysis | lavoro a orario |  | Repository automation | Github Actions | Static security analysis workflow for C/C++ running on pushes/PRs to main and weekly every Sunday at 01:00 UTC. | .github/workflows/codeql-analysis.yml | `[{"at": ".github/workflows/codeql-analysis.yml:9", "has": "cron: '0 1 * * 0'"}, {"at": ".github/workflows/codeql-analysis.yml:32", "has": "github/codeql-action/init@v4"}]` |  |  |  |  |  |
| Coverity scan workflow | lavoro a orario |  | Repository automation | Github Actions | Daily scheduled workflow (01:00 UTC) that downloads Coverity Scan, builds htop under cov-build, and uploads the tarball to scan.coverity.com. | .github/workflows/coverity.yml | `[{"at": ".github/workflows/coverity.yml:4", "has": "cron:  '0 1 * * *'"}, {"at": ".github/workflows/coverity.yml:33", "has": "cov-build --dir cov-int make"}]` |  |  |  |  |  |
| Dependabot and legacy Travis CI | altro |  | Repository automation |  | Weekly GitHub Actions dependency updates via Dependabot, Hack Club Bank donation link, and legacy FreeBSD Travis CI build script. | .github/dependabot.yml, .github/FUNDING.yml, .travis.yml | `[{"at": ".github/dependabot.yml:6", "has": "package-ecosystem: github-actions"}, {"at": ".travis.yml:8", "has": "freebsd"}]` |  |  |  |  |  |
| System administrator | attore | external |  |  | The user running htop or pcp-htop in a terminal to inspect host resources, filter or trace processes, adjust priorities/affinity, send signals, or edit display settings. |  | `[{"at": "README.md:15", "has": "interactive process viewer"}, {"at": "Action.c:962", "has": "void Action_setBindings("}]` | htop.c:16, Action.c:962 |  |  |  |  |
| Developer | attore | external |  |  | The contributor building htop from source, running Valgrind/busted/linters, pushing commits, or publishing GitHub releases. |  | `[{"at": "README.md:100", "has": "./autogen.sh && ./configure && make"}]` | README.md:100, .github/workflows/ci.yml:3 |  |  |  |  |
| Terminal | dispositivo | external |  |  | The POSIX terminal emulator or console PTY providing curses screen output, keyboard input, and optional mouse events. |  | `[{"at": "CRT.c:1187", "has": "initscr();"}, {"at": "htop.desktop:69", "has": "Terminal=true"}]` | CRT.c:1187, htop.desktop:69 |  |  |  |  |
| Host operating system | dispositivo | external |  |  | The local OS kernel and system facilities (/proc, /sys, sysctl, kvm, kstat, Mach/IOKit, Netlink taskstats, libsensors, ptrace, POSIX signals and schedulers) queried and controlled by htop. |  | `[{"at": "linux/LinuxMachine.c:499", "has": "fopen(PROCSTATFILE, \"r\")"}, {"at": "Process.c:913", "has": "setpriority(PRIO_PROCESS"}]` | linux/LinuxMachine.c:172, Process.c:928, freebsd/FreeBSDMachine.c:139 |  |  |  |  |
| Performance Co-Pilot pmcd | servizio o API | external |  |  | Performance Co-Pilot collector daemon (local or remote host via --host) or PCP archive source supplying host, process, and custom dynamic metrics to pcp-htop. |  | `[{"at": "pcp/Platform.c:374", "has": "pmNewContext(opts.context, source)"}, {"at": "pcp/Metric.c:241", "has": "pmFetch(total, pcp->fetch, &pcp->result)"}]` | pcp/Platform.c:374, pcp/Metric.c:241 | piattaforma di integrazione | host and process telemetry collector daemon | PMAPI network, local, or archive context via libpcp |  |
| systemd | servizio o API | external |  |  | Linux systemd service manager (org.freedesktop.systemd1) queried by SystemdMeter and SystemdUserMeter for system state, failed units, names, and jobs. |  | `[{"at": "linux/SystemdMeter.c:137", "has": "org.freedesktop.systemd1"}, {"at": "linux/SystemdMeter.c:243", "has": "\"systemctl\""}]` | linux/SystemdMeter.c:102, linux/SystemdMeter.c:137, linux/SystemdMeter.c:242 | piattaforma di integrazione | Linux system and user service manager | D-Bus property reads via dlopen libsystemd.so.0 with systemctl subprocess fallback |  |
| OpenRC | servizio o API | external |  |  | OpenRC init system queried by OpenRCMeter and OpenRCUserMeter via rc-status to show the current runlevel and started/stopped service counts. |  | `[{"at": "linux/OpenRCMeter.c:76", "has": "execlp(\"rc-status\""}]` | linux/OpenRCMeter.c:76, linux/OpenRCMeter.c:82 | piattaforma di integrazione | Linux OpenRC service manager | rc-status subprocess with stdout pipe |  |
| Local diagnostic utilities (lsof, strace, truss) | servizio o API | external |  |  | External OS binaries (lsof, strace on Linux, truss on BSD/Solaris) spawned on demand to populate Open files and System call trace screens. |  | `[{"at": "OpenFilesScreen.c:134", "has": "execlp(\"lsof\""}, {"at": "TraceScreen.c:102", "has": "execlp(\"strace\""}]` | OpenFilesScreen.c:134, TraceScreen.c:96, TraceScreen.c:102 | provider | external process open-file and syscall inspection tools | fork and execlp subprocess with stdout/stderr pipe capture |  |
| Github Actions | servizio o API | external |  |  | Runs multi-platform CI builds, sanitizer smoke tests, CodeQL, Coverity Scan, and release asset packaging. |  | `[{"at": ".github/workflows/ci.yml:15", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/ci.yml:15, .github/workflows/build_release.yml:1, .github/workflows/codeql-analysis.yml:17, .github/workflows/coverity.yml:10 | provider | continuous integration, scan, and release runner | GitHub workflow YAML triggered by pushes, PRs, releases, and cron schedules | github.actions |
| GitHub CodeQL | servizio o API | external |  |  | Analyzes compiled C sources for security vulnerabilities and reports code scanning alerts. |  | `[{"at": ".github/workflows/codeql-analysis.yml:51", "has": "github/codeql-action/analyze@v4"}]` | .github/workflows/codeql-analysis.yml:32, .github/workflows/codeql-analysis.yml:51 | provider | static security analysis | GitHub Actions codeql-action/init and analyze | github.codeql |
| Coverity Scan | servizio o API | external |  |  | Hosted Coverity static analysis service at scan.coverity.com receiving daily htop build artifacts. |  | `[{"at": ".github/workflows/coverity.yml:43", "has": "https://scan.coverity.com/builds?project=htop.dev"}]` | .github/workflows/coverity.yml:19, .github/workflows/coverity.yml:43 | provider | static defect analysis | HTTPS download of Coverity tool and multipart tarball upload with secret token |  |
| GitHub | servizio o API | external |  |  | Hosts the htop-dev/htop repository and stores published release tarballs and SHA-256 checksums. |  | `[{"at": ".github/workflows/build_release.yml:34", "has": "actions/upload-release-asset@v1"}]` | .github/workflows/build_release.yml:34 | provider | source hosting and release asset distribution | release webhook trigger and upload-release-asset API | github |
| Dependabot | servizio o API | external |  |  | Checks GitHub Actions workflow versions weekly and opens pull requests for updates. |  | `[{"at": ".github/dependabot.yml:6", "has": "package-ecosystem: github-actions"}]` | .github/dependabot.yml:5 | provider | automated GitHub Actions version updates | repository dependabot.yml configuration | dependabot |
| TravisCI | servizio o API | external |  |  | Legacy FreeBSD gcc/clang build, distcheck, install, and installcheck configuration. |  | `[{"at": ".travis.yml:14", "has": "make distcheck"}]` | .travis.yml:1 | provider | legacy FreeBSD build verification | .travis.yml configuration | travisci |

## 4. Flows

### Startup and live system monitoring

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | System administrator, CLI entry and runtime loop, Settings and history manager, htoprc configuration file, User settings, Main screen, Process and system monitor, Linux backend, BSD, macOS and Solaris backends, Host operating system |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | CLI entry and runtime loop | htop process start in a terminal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Main screen | live refreshed meters and process list rendered on the terminal |
| state change | User settings | runtime settings populated from htoprc or defaults |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System administrator | CLI entry and runtime loop | htop invocation and CLI flags | attiva | htop.c:17 | CommandLine_run(argc, argv) |
| 2 | CLI entry and runtime loop | Settings and history manager | settings initialization request | chiama | CommandLine.c:437 | Settings_new(host, dm, dc, ds) |
| 3 | htoprc configuration file | Settings and history manager | saved htoprc key-value pairs | legge | Settings.c:1129 | Settings_read(this, this->filename |
| 4 | Settings and history manager | User settings | parsed screen, meter, and display settings | scrive | Settings.c:1147 | Settings_defaultScreens(this) |
| 5 | User settings | CLI entry and runtime loop | active delay, color scheme, sort key, and tabs | legge | CommandLine.c:475 | CRT_init(settings |
| 6 | CLI entry and runtime loop | Main screen | initialized header, main panel, and state | chiama | CommandLine.c:516 | ScreenManager_run(scr, NULL, NULL, NULL) |
| 7 | Main screen | Process and system monitor | periodic rescan on update interval | chiama | ScreenManager.c:147 | Machine_scan(host) |
| 8 | Process and system monitor | Linux backend | Linux host and process scan call | chiama | linux/LinuxMachine.c:864 | void Machine_scan(Machine* super) |
| 9 | Host operating system | Linux backend | procfs, sysfs, GPU fdinfo, Netlink taskstats, and sensor readings | legge | linux/LinuxProcessTable.c:1891 | LinuxProcessTable_recurseProcTree( |
| 10 | Process and system monitor | BSD, macOS and Solaris backends | BSD, Darwin, or Solaris host and process scan call | chiama | freebsd/FreeBSDMachine.c:397 | FreeBSDMachine_scanMemoryInfo(super) |
| 11 | Host operating system | BSD, macOS and Solaris backends | sysctl, kvm, Mach/IOKit, kstat, and ZFS ARC statistics | legge | darwin/DarwinMachine.c:71 | host_statistics64( |
| 12 | Linux backend | Process and system monitor | updated Linux process rows and host counters | trasferisce | linux/LinuxMachine.c:872 | LinuxMachine_scanCPUTime(this) |
| 13 | BSD, macOS and Solaris backends | Process and system monitor | updated BSD/macOS/Solaris process rows and counters | trasferisce | solaris/SolarisMachine.c:287 | SolarisMachine_scanCPUTime(this) |
| 14 | Process and system monitor | Main screen | sorted process rows and meter values | trasferisce | ScreenManager.c:166 | Table_rebuildPanel(host->activeTable) |
| 15 | Main screen | System administrator | rendered ncurses header meters, tabs, and process table | trasferisce | ScreenManager.c:271 | ScreenManager_drawPanels(this, focus, force_redraw) |

### Interactive search, filtering and history persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | System administrator, Main screen, Settings and history manager, Search and filter history, Search and filter history file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main screen | F3 / '/' search or F4 / '\' filter keybinding |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Search and filter history file | htop_history updated on disk |
| shown value | Main screen | matching process selected or table filtered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System administrator | Main screen | search (/, F3) or filter (\, F4) keystrokes and query text | attiva | Action.c:973 | keys['/'] = actionIncSearch |
| 2 | Search and filter history file | Settings and history manager | previously saved search and filter terms loaded at startup | legge | History.c:98 | History_load(this) |
| 3 | Settings and history manager | Search and filter history | loaded history entries | scrive | History.c:82 | History_add(this, line) |
| 4 | Search and filter history | Main screen | history navigation suggestions on Up/Down keys | legge | History.c:180 | History_navigate( |
| 5 | Main screen | Settings and history manager | confirmed search or filter string | chiama | IncSet.c:237 | History_add(this->history, text) |
| 6 | Settings and history manager | Search and filter history file | deduplicated history lines written with mode 0600 | scrive | IncSet.c:238 | History_save(this->history) |
| 7 | Main screen | System administrator | highlighted match or filtered process list | trasferisce | Action.c:318 | host->activeTable->incFilter = IncSet_filter(inc) |

### Process signal delivery

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | System administrator, Main screen, Kill signal panel, Process and system monitor, Host operating system |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main screen | F9 or k kill action |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Host operating system | signal delivered to each target PID (disabled under --readonly) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System administrator | Main screen | F9 or k keypress on selected or tagged processes | attiva | Action.c:1005 | keys['k'] = actionKill |
| 2 | Main screen | Kill signal panel | open signal selection list | chiama | Action.c:533 | SignalsPanel_new(preSelectedSignal) |
| 3 | System administrator | Kill signal panel | selected POSIX signal number | attiva | Action.c:534 | Action_pickFromVector(st, signalsPanel |
| 4 | Kill signal panel | Process and system monitor | chosen signal applied across selected or tagged rows | chiama | Action.c:540 | MainPanel_foreachRow(st->mainPanel, Process_rowSendSignal |
| 5 | Process and system monitor | Host operating system | POSIX kill(pid, signal) syscall | chiama | Process.c:928 | kill(Process_getPid(this), sgn.i) |

### Process priority, affinity, I/O priority and scheduling adjustment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | System administrator, Main screen, Process tuning panels, Process and system monitor, Linux backend, Host operating system |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main screen | F7/F8, a, Y, i, or {/} process tuning keys |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Host operating system | kernel priority, CPU mask, scheduling policy, I/O priority, or autogroup nice updated for target processes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System administrator | Main screen | F7/F8 nice, a affinity, Y scheduler, i I/O priority, or {/} autogroup keys | attiva | Action.c:998 | keys['a'] = actionSetAffinity |
| 2 | Main screen | Process and system monitor | nice delta (-1 or +1) for selected or tagged processes | chiama | Action.c:116 | Process_rowChangePriorityBy |
| 3 | Main screen | Process tuning panels | open CPU affinity, scheduling policy, or I/O priority picker | chiama | Action.c:464 | AffinityPanel_new(host, affinity1 |
| 4 | Process tuning panels | Process and system monitor | chosen CPU affinity mask or scheduling policy and priority | chiama | Action.c:470 | Affinity_rowSet |
| 5 | Process and system monitor | Host operating system | setpriority, sched_setaffinity/hwloc_set_proc_cpubind, or sched_setscheduler syscall | chiama | Scheduling.c:117 | sched_setscheduler(Process_getPid(p) |
| 6 | Process tuning panels | Linux backend | chosen Linux I/O scheduling class and priority | chiama | linux/Platform.c:186 | LinuxProcess_rowSetIOPriority |
| 7 | Main screen | Linux backend | Linux autogroup nice delta | chiama | linux/Platform.c:201 | LinuxProcess_rowChangeAutogroupPriorityBy |
| 8 | Linux backend | Host operating system | ioprio_set syscall or write to /proc/<pid>/autogroup | scrive | linux/LinuxProcess.c:171 | syscall(SYS_ioprio_set |

### Open files and system call tracing

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | System administrator, Main screen, Open files screen, System call trace screen, Local diagnostic utilities (lsof, strace, truss) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main screen | l (lsof) or s (strace/truss) keybinding |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Open files screen | open file descriptors of target process |
| shown value | System call trace screen | live system call trace stream (terminated with SIGTERM on exit) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System administrator | Main screen | l (open files) or s (trace syscalls) keypress on selected process | attiva | Action.c:1006 | keys['l'] = actionLsof |
| 2 | Main screen | Open files screen | selected process PID | chiama | Action.c:599 | OpenFilesScreen_new(p) |
| 3 | Open files screen | Local diagnostic utilities (lsof, strace, truss) | fork and execlp lsof -P -o -p <pid> -F | chiama | OpenFilesScreen.c:134 | execlp("lsof" |
| 4 | Local diagnostic utilities (lsof, strace, truss) | Open files screen | parsed file descriptor records over pipe | trasferisce | OpenFilesScreen.c:143 | fdopen(fdpair[0], "r") |
| 5 | Open files screen | System administrator | searchable table of open files and sockets | trasferisce | OpenFilesScreen.c:96 | Snapshot of files open in process |
| 6 | Main screen | System call trace screen | selected process PID | chiama | Action.c:664 | TraceScreen_new(p) |
| 7 | System call trace screen | Local diagnostic utilities (lsof, strace, truss) | fork and execlp strace or truss attached to PID | chiama | TraceScreen.c:102 | execlp("strace" |
| 8 | Local diagnostic utilities (lsof, strace, truss) | System call trace screen | non-blocking stream of traced syscall lines | trasferisce | TraceScreen.c:159 | fread(buffer, 1, sizeof(buffer) - 1, this->strace) |
| 9 | System call trace screen | System administrator | live auto-scrolling syscall log | trasferisce | TraceScreen.c:64 | Trace of process %d |

### Process locks, environment, command and backtrace inspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | System administrator, Main screen, File locks screen, Process environment screen, Process command screen, Process backtrace screen, Linux backend, Shared platform helpers, Host operating system |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main screen | x, e, w, or b process inspection keybinding |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | File locks screen | active file locks for the process |
| shown value | Process environment screen | environment variables of the process |
| shown value | Process command screen | wrapped full command line |
| shown value | Process backtrace screen | stack frames for the process and its threads |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System administrator | Main screen | x (locks), e (env), w (command), or b (backtrace) keypress | attiva | Action.c:1003 | keys['e'] = actionShowEnvScreen |
| 2 | Main screen | File locks screen | selected process PID | chiama | Action.c:617 | ProcessLocksScreen_new(p) |
| 3 | File locks screen | Linux backend | request locks for PID | chiama | ProcessLocksScreen.c:53 | Platform_getProcessLocks( |
| 4 | Host operating system | Linux backend | /proc/<pid>/fdinfo/ lock entries and /proc/<pid>/environ bytes | legge | linux/Platform.c:524 | %s/%"PRIi64"/environ |
| 5 | Linux backend | File locks screen | parsed file lock entries | trasferisce | linux/Platform.c:571 | Platform_getProcessLocks(pid_t pid) |
| 6 | File locks screen | System administrator | formatted lock list | trasferisce | ProcessLocksScreen.c:39 | Snapshot of file locks of process |
| 7 | Main screen | Process environment screen | selected process | chiama | Action.c:936 | EnvScreen_new(p) |
| 8 | Process environment screen | Linux backend | request environment block for PID | chiama | EnvScreen.c:45 | Platform_getProcessEnv( |
| 9 | Linux backend | Process environment screen | NUL-separated environment variables | trasferisce | linux/Platform.c:522 | Platform_getProcessEnv(pid_t pid) |
| 10 | Process environment screen | System administrator | process environment variables | trasferisce | Action.c:937 | InfoScreen_run((InfoScreen*)es) |
| 11 | Main screen | Process command screen | selected process command line | chiama | Action.c:954 | CommandScreen_new(p) |
| 12 | Process command screen | System administrator | multi-line wrapped command text | trasferisce | Action.c:955 | InfoScreen_run((InfoScreen*)cmdScr) |
| 13 | Main screen | Process backtrace screen | selected process and thread group | chiama | Action.c:642 | BacktracePanel_new(processes |
| 14 | Process backtrace screen | Shared platform helpers | unwind request for each thread PID | chiama | BacktraceScreen.c:160 | UnwindPtrace_makeBacktrace( |
| 15 | Host operating system | Shared platform helpers | target thread registers and stack via ptrace attach | legge | generic/UnwindPtrace.c:34 | ptrace(PTRACE_ATTACH |
| 16 | Shared platform helpers | Process backtrace screen | unwound and optionally demangled stack frames | trasferisce | generic/Demangle.c:31 | cplus_demangle(mangled, options) |
| 17 | Process backtrace screen | System administrator | scrollable stack trace panel | trasferisce | Action.c:646 | ScreenManager_run(screenManager |

### Setup configuration and htoprc persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | System administrator, Main screen, Setup screen, User settings, CLI entry and runtime loop, Settings and history manager, htoprc configuration file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main screen | F2/C/S setup keybinding |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | htoprc configuration file | updated htoprc saved on clean exit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System administrator | Main screen | F2, C, or S keypress to open Setup | attiva | Action.c:1016 | keys[KEY_F(2)] = actionSetup |
| 2 | Main screen | Setup screen | open setup categories and sub-panels | chiama | Action.c:105 | CategoriesPanel_new(scr, st->header, st->host) |
| 3 | System administrator | Setup screen | edits to display options, header layout, meters, screens, columns, or colors | attiva | CategoriesPanel.c:158 | categoriesPanelPages[selected].ctor(this) |
| 4 | Setup screen | User settings | updated settings and changed flag | scrive | Action.c:110 | Header_writeBackToSettings(st->header) |
| 5 | System administrator | Main screen | F10 or q clean exit | attiva | Action.c:1009 | keys['q'] = actionQuit |
| 6 | Main screen | CLI entry and runtime loop | return from ScreenManager_run | trasferisce | CommandLine.c:516 | ScreenManager_run(scr, NULL, NULL, NULL) |
| 7 | User settings | CLI entry and runtime loop | settings->changed status | legge | CommandLine.c:522 | if (settings->changed) |
| 8 | CLI entry and runtime loop | Settings and history manager | save request on clean exit | chiama | CommandLine.c:527 | Settings_write(settings, false) |
| 9 | Settings and history manager | htoprc configuration file | atomic temp-file write and rename of htoprc | scrive | Settings.c:911 | rename(tmpFilename, this->filename) |

### Remote and archive monitoring with pcp-htop

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | System administrator, PCP PMAPI client, PCP dynamic extensions, PCP configuration files, Performance Co-Pilot pmcd, Main screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | PCP PMAPI client | pcp-htop process launch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Main screen | live host or archive PCP metrics and dynamic screens displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System administrator | PCP PMAPI client | pcp-htop invocation with --host/--hostzone/--timezone flags and PCP environment variables (e.g. archive context) | attiva | pcp-htop.c:31 | pmGetOptions(argc, argv, &opts) |
| 2 | PCP PMAPI client | Performance Co-Pilot pmcd | open PMAPI host, archive, or local context and lookup metric descriptors | chiama | pcp/Platform.c:374 | pmNewContext(opts.context, source) |
| 3 | PCP PMAPI client | PCP dynamic extensions | initialize dynamic meters, columns, and screens | chiama | pcp/Platform.c:411 | PCPDynamicMeters_init(&pcp->meters) |
| 4 | PCP configuration files | PCP dynamic extensions | INI definitions from columns/, meters/, and screens/ directories | legge | pcp/PCPDynamicColumn.c:200 | PCPDynamicColumn_parseFile(columns, file) |
| 5 | PCP dynamic extensions | PCP PMAPI client | registered custom PCP metric names | trasferisce | pcp/Platform.c:418 | pmLookupName(total, pcp->names, pcp->pmids) |
| 6 | PCP PMAPI client | Performance Co-Pilot pmcd | periodic pmFetch of enabled host, process, and dynamic metrics | chiama | pcp/Metric.c:241 | pmFetch(total, pcp->fetch, &pcp->result) |
| 7 | Performance Co-Pilot pmcd | PCP PMAPI client | timestamped pmResult metric values | trasferisce | pcp/PCPMachine.c:376 | Metric_fetch(&timestamp) |
| 8 | PCP PMAPI client | Main screen | populated host meters, process rows, and dynamic screen tables | trasferisce | pcp/PCPProcessTable.c:487 | PCPProcessTable_updateProcesses(this) |
| 9 | Main screen | System administrator | live or replayed PCP metrics in the TUI | trasferisce | ScreenManager.c:271 | ScreenManager_drawPanels(this, focus, force_redraw) |

### Linux service manager status collection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, tecnico |
| nodes | Process and system monitor, Linux backend, systemd, OpenRC, Main screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Process and system monitor | periodic header meter update loop |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Main screen | systemd or OpenRC status rendered in header meters |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Process and system monitor | Linux backend | header meter refresh tick for Systemd and OpenRC meters | chiama | Header.c:232 | bool Header_updateData(Header* this) |
| 2 | Linux backend | systemd | D-Bus property query via libsystemd or systemctl show fallback | chiama | linux/SystemdMeter.c:141 | sym_sd_bus_get_property_string( |
| 3 | systemd | Linux backend | SystemState, NFailedUnits, NNames, NJobs, and NInstalledJobs | trasferisce | linux/SystemdMeter.c:270 | fgets(lineBuffer, sizeof(lineBuffer), commandOutput) |
| 4 | Linux backend | OpenRC | rc-status -C runlevel and INI service status invocation | chiama | linux/OpenRCMeter.c:76 | execlp("rc-status" |
| 5 | OpenRC | Linux backend | runlevel name and started/stopped service counts | trasferisce | linux/OpenRCMeter.c:119 | fgets(lineBuffer, sizeof(lineBuffer), commandOutput) |
| 6 | Linux backend | Main screen | formatted service manager health lines in header | trasferisce | Header.c:205 | void Header_draw(const Header* this) |

### Help screen display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | System administrator, Main screen, Help screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main screen | F1, h, or ? help keybinding |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Help screen | interactive help legend shown until any key is pressed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System administrator | Main screen | F1, h, or ? keypress | attiva | Action.c:1004 | keys['h'] = actionHelp |
| 2 | Main screen | Help screen | open online help screen | chiama | Action.c:1015 | keys[KEY_F(1)] = actionHelp |
| 3 | Help screen | System administrator | color legend, process state reference, and keybinding table | trasferisce | Action.c:775 | htop " VERSION " - " |

### Crash diagnostics and signal handling

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Host operating system, CLI entry and runtime loop, Settings and history manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | CLI entry and runtime loop | fatal OS signal delivered to htop |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CLI entry and runtime loop | terminal restored and stack trace written to stderr |
| returned value | Settings and history manager | serialized active settings written to stderr |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host operating system | CLI entry and runtime loop | fatal signal (SIGSEGV, SIGFPE, SIGILL, SIGBUS, SIGPIPE, SIGSYS, SIGABRT) | attiva | CRT.c:1089 | act.sa_handler = CRT_handleSIGSEGV |
| 2 | CLI entry and runtime loop | Settings and history manager | crash-time settings dump request to stderr | chiama | CRT.c:1478 | Settings_write(CRT_settings, true) |

### Multi-platform CI build and sanitizer verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI workflow, Build and test suite, htop TUI, pcp-htop |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | GitHub push or pull_request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | htop TUI | compiled and sanitizer-verified htop binary |
| returned value | pcp-htop | compiled pcp-htop binary on Ubuntu and macOS |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push or pull request event | attiva | .github/workflows/ci.yml:3 | on: [ push, pull_request ] |
| 2 | Github Actions | CI workflow | dispatch Linux, macOS, BSD, Solaris, and lint jobs | chiama | .github/workflows/ci.yml:14 | build-ubuntu-latest-minimal-gcc: |
| 3 | CI workflow | Build and test suite | run autogen.sh, configure, make, distcheck, and check-pcp-style.sh | chiama | .github/workflows/ci.yml:25 | run: ./autogen.sh |
| 4 | Build and test suite | htop TUI | compile htop and execute ASan/UBSan smoke runs (-h, -n 5, -n 5 -t, -d 1 -n 50) | chiama | .github/workflows/ci.yml:238 | run: ./htop -n 5 |
| 5 | Build and test suite | pcp-htop | configure --enable-pcp and compile pcp-htop on Ubuntu and macOS | chiama | .github/workflows/ci.yml:154 | --enable-pcp |

### Scheduled static security and quality scans

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, devops |
| nodes | Github Actions, CodeQL analysis, GitHub CodeQL, Coverity scan workflow, Coverity Scan |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | CodeQL analysis | weekly cron 0 1 * * 0 (and push/PR to main) |
| orario | Coverity scan workflow | daily cron 0 1 * * * |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub CodeQL | CodeQL security alerts updated |
| state change | Coverity Scan | new Coverity defect scan submitted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CodeQL analysis | weekly Sunday 01:00 UTC schedule or main push/PR | attiva | .github/workflows/codeql-analysis.yml:9 | cron: '0 1 * * 0' |
| 2 | CodeQL analysis | GitHub CodeQL | compiled C build database for CodeQL security analysis | chiama | .github/workflows/codeql-analysis.yml:51 | github/codeql-action/analyze@v4 |
| 3 | Github Actions | Coverity scan workflow | daily 01:00 UTC cron trigger | attiva | .github/workflows/coverity.yml:4 | cron:  '0 1 * * *' |
| 4 | Coverity scan workflow | Coverity Scan | cov-build htop.tgz tarball uploaded with COVERITY_TOKEN | chiama | .github/workflows/coverity.yml:43 | https://scan.coverity.com/builds?project=htop.dev |

### Release archive publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, Release archive workflow, Build and test suite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Release archive workflow | GitHub release created |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Build and test suite | htop-<version>.tar.xz and .sha256 files generated |
| state change | GitHub | source tarball and SHA-256 checksum attached to the release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | created GitHub release tag | attiva | .github/workflows/build_release.yml:7 | - created |
| 2 | GitHub | Github Actions | release created webhook | attiva | .github/workflows/build_release.yml:5 | release: |
| 3 | Github Actions | Release archive workflow | start release archive job | chiama | .github/workflows/build_release.yml:12 | runs-on: ubuntu-latest |
| 4 | Release archive workflow | Build and test suite | autoreconf -i and tar.xz + sha256sum packaging | chiama | .github/workflows/build_release.yml:24 | autoreconf -i |
| 5 | Release archive workflow | GitHub | uploaded htop-<version>.tar.xz and .sha256 release assets | scrive | .github/workflows/build_release.yml:34 | actions/upload-release-asset@v1 |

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
| autotools-package | . | configure.ac |
| make-target | . | Makefile.am |

## 6. Modules

| name | root | tool | manifest | also_manifests | lockfile | targets | languages | toolchains | technologies | build | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| htop | . | autotools | configure.ac | Makefile.am, autogen.sh |  | htop, pcp-htop | c, makefile, m4, shell, lua, yaml, roff | `[{"tool": "autoconf", "version": "2.69", "declared_in": "configure.ac:16"}, {"tool": "automake", "version": null, "declared_in": "configure.ac:25"}, {"tool": "c", "version": "c99", "declared_in": "configure.ac:102"}, {"tool": "gcc", "version": null, "declared_in": ".github/workflows/ci.yml:14"}, {"tool": "clang", "version": "22", "declared_in": ".github/workflows/ci.yml:41"}, {"tool": "make", "version": null, "declared_in": "Makefile.am:521"}, {"tool": "pkg-config", "version": null, "declared_in": "configure.ac:480"}, {"tool": "lua", "version": null, "declared_in": "test_spec.lua:1"}]` | c, c99, ncurses, ncursesw, gnu-autotools, autoconf, automake, make, pkg-config, libhwloc, libcap, libnl-3, libnl-genl-3, libsensors, libunwind, libunwind-ptrace, libexecinfo, libiberty, libdemangle, libsystemd, libpcp, performance-co-pilot, zfs, iokit, corefoundation, libkvm, libdevstat, libprop, libkstat, libproc, gpm, gcov, lcov, valgrind, cppcheck, iwyu, clang-static-analyzer, asan, ubsan, lua, busted, luaposix, rote, github-actions, codeql, coverity, dependabot, travis-ci | `{"command": "./autogen.sh && ./configure && make", "declared_in": "README.md:100"}` | `{"command": "./htop", "declared_in": ".github/workflows/ci.yml:238"}` | `{"command": "busted test_spec.lua", "declared_in": "test_spec.lua:193", "runner": "busted", "source": "convention"}` |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | used_by | registry | url |
| --- | --- | --- | --- | --- | --- |
| Performance Co-Pilot pmcd | servizio o API | configure.ac:152, pcp/Platform.c:374 | pcp/Platform.c::Platform_init, pcp/Metric.c::Metric_fetch, pcp/Metric.c::Metric_enableThreads |  |  |
| systemd | servizio o API | linux/SystemdMeter.c:102, linux/SystemdMeter.c:137, linux/SystemdMeter.c:243 | linux/SystemdMeter.c::updateViaLib, linux/SystemdMeter.c::updateViaExec |  |  |
| OpenRC | servizio o API | linux/OpenRCMeter.c:76, linux/OpenRCMeter.c:82 | linux/OpenRCMeter.c::OpenRCMeter_execRcStatus |  |  |
| lsof | servizio o API | OpenFilesScreen.c:134 | OpenFilesScreen.c::OpenFilesScreen_getProcessData |  |  |
| strace / truss | servizio o API | TraceScreen.c:96, TraceScreen.c:102 | TraceScreen.c::TraceScreen_forkTracer |  |  |
|  | servizio o API | .github/workflows/ci.yml:1, .github/workflows/build_release.yml:1, .github/workflows/codeql-analysis.yml:1, .github/workflows/coverity.yml:1 |  | github.actions |  |
|  | servizio o API | .github/workflows/codeql-analysis.yml:32, .github/workflows/codeql-analysis.yml:51 |  | github.codeql |  |
| Coverity Scan | servizio o API | .github/workflows/coverity.yml:19, .github/workflows/coverity.yml:43 |  |  | https://scan.coverity.com |
|  | servizio o API | .github/workflows/build_release.yml:34 |  | github |  |
|  | servizio o API | .github/dependabot.yml:5 |  | dependabot |  |
|  | servizio o API | .travis.yml:1 |  | travisci |  |

## 9. Entry points

### main

| module | binary | symbol | at | calls |
| --- | --- | --- | --- | --- |
| htop | htop | htop.c::main | htop.c:16 | CommandLine.c::CommandLine_run |
| htop | pcp-htop | pcp-htop.c::main | pcp-htop.c:19 | CommandLine.c::CommandLine_run |

### screen

| name | module | symbol | at |
| --- | --- | --- | --- |
| Main screen | htop | MainPanel.c::MainPanel_new | MainPanel.c:241 |
| Setup screen | htop | CategoriesPanel.c::CategoriesPanel_new | CategoriesPanel.c:172 |
| Display options panel | htop | DisplayOptionsPanel.c::DisplayOptionsPanel_new | DisplayOptionsPanel.c:251 |
| Header layout panel | htop | HeaderOptionsPanel.c::HeaderOptionsPanel_new | HeaderOptionsPanel.c:74 |
| Meters panel | htop | MetersPanel.c::MetersPanel_new | MetersPanel.c:209 |
| Screen tabs panel | htop | ScreenTabsPanel.c::ScreenTabsPanel_new | ScreenTabsPanel.c:138 |
| Screens panel | htop | ScreensPanel.c::ScreensPanel_new | ScreensPanel.c:372 |
| Colors panel | htop | ColorsPanel.c::ColorsPanel_new | ColorsPanel.c:92 |
| Help screen | htop | Action.c::actionHelp | Action.c:766 |
| Sort by panel | htop | Action.c::actionSetSortColumn | Action.c:177 |
| User filter panel | htop | Action.c::actionFilterByUser | Action.c:551 |
| Kill signal panel | htop | SignalsPanel.c::SignalsPanel_new | SignalsPanel.c:23 |
| Affinity panel | htop | AffinityPanel.c::AffinityPanel_new | AffinityPanel.c:379 |
| Scheduling policy panel | htop | Scheduling.c::Scheduling_newPolicyPanel | Scheduling.c:42 |
| Linux I/O priority panel | htop | linux/IOPriorityPanel.c::IOPriorityPanel_new | linux/IOPriorityPanel.c:22 |
| Open files screen | htop | OpenFilesScreen.c::OpenFilesScreen_new | OpenFilesScreen.c:80 |
| File locks screen | htop | ProcessLocksScreen.c::ProcessLocksScreen_new | ProcessLocksScreen.c:23 |
| System call trace screen | htop | TraceScreen.c::TraceScreen_new | TraceScreen.c:37 |
| Process environment screen | htop | EnvScreen.c::EnvScreen_new | EnvScreen.c:25 |
| Process command screen | htop | CommandScreen.c::CommandScreen_new | CommandScreen.c:81 |
| Process backtrace screen | htop | BacktraceScreen.c::BacktracePanel_new | BacktraceScreen.c:248 |

### action

| module | key | label | handler | at |
| --- | --- | --- | --- | --- |
| htop | F1 / h / ? | Help | Action.c::actionHelp | Action.c:1015 |
| htop | F2 / C / S | Setup | Action.c::actionSetup | Action.c:1016 |
| htop | F3 / / | Search | Action.c::actionIncSearch | Action.c:1017 |
| htop | F4 / \ | Filter | Action.c::actionIncFilter | Action.c:1018 |
| htop | F5 / t | Tree view | Action.c::actionToggleTreeView | Action.c:1019 |
| htop | F6 / > / . / < / , | SortBy | Action.c::actionSetSortColumn | Action.c:1020 |
| htop | F7 / ] | Nice - (higher priority) | Action.c::actionHigherPriority | Action.c:1021 |
| htop | F8 / [ | Nice + (lower priority) | Action.c::actionLowerPriority | Action.c:1022 |
| htop | F9 / k | Kill | Action.c::actionKill | Action.c:1023 |
| htop | F10 / q | Quit | Action.c::actionQuit | Action.c:1024 |
| htop | a | Set CPU affinity | Action.c::actionSetAffinity | Action.c:998 |
| htop | b | Show process backtrace | Action.c::actionBacktrace | Action.c:1000 |
| htop | e | Show process environment | Action.c::actionShowEnvScreen | Action.c:1003 |
| htop | l | List open files (lsof) | Action.c::actionLsof | Action.c:1006 |
| htop | s | Trace syscalls (strace/truss) | Action.c::actionStrace | Action.c:1010 |
| htop | u | Filter by user | Action.c::actionFilterByUser | Action.c:1012 |
| htop | w | Show full wrapped command | Action.c::actionShowCommandScreen | Action.c:1013 |
| htop | x | List file locks | Action.c::actionShowLocks | Action.c:1014 |
| htop | Y | Set scheduling policy | Action.c::actionSetSchedPolicy | Action.c:991 |
| htop | Z | Pause/resume updates | Action.c::actionTogglePauseUpdate | Action.c:993 |
| htop | Tab / Shift-Tab | Switch screen tab | Action.c::actionNextScreen | Action.c:1028 |
| htop | i | Set Linux I/O priority | linux/Platform.c::Platform_actionSetIOPriority | linux/Platform.c:224 |
| htop | { / } | Adjust Linux autogroup priority | linux/Platform.c::Platform_actionLowerAutogroupPriority | linux/Platform.c:225 |

### signal

| kind | module | symbol | at |
| --- | --- | --- | --- |
| crash signal handler | htop | CRT.c::CRT_handleSIGSEGV | CRT.c:1436 |
| termination signal handler | htop | CRT.c::CRT_handleSIGTERM | CRT.c:968 |

### scheduled

| kind | module | schedule | at |
| --- | --- | --- | --- |
| CodeQL weekly analysis | htop | 0 1 * * 0 | .github/workflows/codeql-analysis.yml:9 |
| Coverity Scan daily build | htop | 0 1 * * * | .github/workflows/coverity.yml:4 |
| Dependabot GitHub Actions updates | htop | weekly | .github/dependabot.yml:9 |

### test

| module | runner | scope | at |
| --- | --- | --- | --- |
| htop | busted | ui | test_spec.lua:193 |

### cli_script

| kind | module | at |
| --- | --- | --- |
| Autotools bootstrap | htop | autogen.sh:2 |
| PCP config style linter | htop | check-pcp-style.sh:1 |
| Valgrind leak check wrapper | htop | scripts/run_valgrind.sh:6 |
| Include-What-You-Use runner | htop | iwyu/run_iwyu.sh:15 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | target | operation | caller | at |
| --- | --- | --- | --- | --- |
| pmapi | Performance Co-Pilot pmcd | pmNewContext | pcp/Platform.c::Platform_init | pcp/Platform.c:374 |
| pmapi | Performance Co-Pilot pmcd | pmFetch | pcp/Metric.c::Metric_fetch | pcp/Metric.c:241 |
| pmapi | Performance Co-Pilot pmcd | pmStore (proc.control.perclient.threads) | pcp/Metric.c::Metric_enableThreads | pcp/Metric.c:221 |
| dbus_dlopen | systemd | dlopen libsystemd.so.0 / sd_bus_get_property_* | linux/SystemdMeter.c::updateViaLib | linux/SystemdMeter.c:102 |
| subprocess | systemd | execlp systemctl show | linux/SystemdMeter.c::updateViaExec | linux/SystemdMeter.c:242 |
| subprocess | OpenRC | execlp rc-status | linux/OpenRCMeter.c::OpenRCMeter_execRcStatus | linux/OpenRCMeter.c:76 |
| subprocess | lsof | execlp lsof -P -o -p <pid> -F | OpenFilesScreen.c::OpenFilesScreen_getProcessData | OpenFilesScreen.c:134 |
| subprocess | strace / truss | execlp strace / truss -p <pid> | TraceScreen.c::TraceScreen_forkTracer | TraceScreen.c:102 |
| dlopen_netlink | Host operating system (Netlink taskstats) | dlopen libnl-3.so & libnl-genl-3.so | linux/LibNl.c::load_libnl | linux/LibNl.c:81 |
| dlopen_sensors | Host operating system (lm-sensors) | dlopen libsensors.so | linux/LibSensors.c::LibSensors_init | linux/LibSensors.c:65 |
| syscall | Host operating system (ptrace) | ptrace PTRACE_ATTACH / libunwind-ptrace | generic/UnwindPtrace.c::ptraceAttach | generic/UnwindPtrace.c:34 |
| syscall | Host operating system (POSIX signals/scheduling) | kill / setpriority / sched_setaffinity / sched_setscheduler / ioprio_set | Process.c::Process_sendSignal | Process.c:928 |
| http | Coverity Scan | download tool and upload build tarball |  | .github/workflows/coverity.yml:43 |

## 12. Stores

| store | kind | path_pattern | reads | writes |
| --- | --- | --- | --- | --- |
| htoprc | filesystem | $HTOPRC \| $XDG_CONFIG_HOME/htop/htoprc \| ~/.config/htop/htoprc \| ~/.pcp/htop/htoprc \| ~/.htoprc (legacy) \| $SYSCONFDIR/htoprc | Settings.c::Settings_read | Settings.c::Settings_write |
| htop_history | filesystem | $XDG_STATE_HOME/htop/htop_history \| ~/.local/state/htop/htop_history | History.c::History_load, Settings.c::Settings_migrateHistory | History.c::History_save, Settings.c::Settings_migrateHistory |
| pcp_dynamic_configs | filesystem | $PCP_HTOP_DIR \| $XDG_CONFIG_HOME/htop \| ~/.pcp/htop \| $PCP_SYSCONF_DIR/htop \| $PCP_SHARE_DIR/htop ({columns,meters,screens}/*) | pcp/PCPDynamicColumn.c::PCPDynamicColumns_init, pcp/PCPDynamicMeter.c::PCPDynamicMeters_init, pcp/PCPDynamicScreen.c::PCPDynamicScreens_init |  |
| linux_procfs_sysfs | os_virtual_filesystem | $PROCDIR (/proc) and /sys | linux/LinuxMachine.c::LinuxMachine_scanMemoryInfo, linux/LinuxMachine.c::LinuxMachine_scanCPUTime, linux/LinuxProcessTable.c::LinuxProcessTable_recurseProcTree, linux/Platform.c::Platform_getProcessEnv, linux/Platform.c::Platform_getProcessLocks, linux/GPU.c::GPU_readProcessData, linux/SELinuxMeter.c::SELinuxMeter_updateValues | linux/LinuxProcess.c::LinuxProcess_rowChangeAutogroupPriorityBy |

## 13. Configuration

| what |
| --- |
| build_files |
| desktop_entry |
| sample_runtime_config |
| pcp_bundled_configs |
| ci_workflows |
| env_vars |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | also_in | before | from_docs | configured_in | shell | runner | scope | surface | evidence | note | interactive | port |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | htop |  |  | . | sudo, apt-get, install, --no-install-recommends, libncursesw5-dev | ci | dichiarato | .github/workflows/ci.yml:23 | sudo apt-get install --no-install-recommends libncursesw5-dev | Installs minimal ncurses development headers on Ubuntu CI runners. | `{"tools": [{"name": "apt-get", "at": ".github/workflows/ci.yml:22"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | htop |  |  | . | sudo, apt-get, install, --no-install-recommends, libncursesw5-dev, libhwloc-dev, libnl-3-dev, libnl-genl-3-dev, libsensors-dev, libcap-dev, libiberty-dev, libunwind-dev | ci | dichiarato | .github/workflows/ci.yml:79 | libncursesw5-dev libhwloc-dev libnl-3-dev libnl-genl-3-dev libsensors-dev libcap-dev libiberty-dev libunwind-dev | Installs full-featured Linux development libraries (ncurses, hwloc, libnl-3, libsensors, libcap, libiberty, libunwind) in CI. | `{"tools": [{"name": "apt-get", "at": ".github/workflows/ci.yml:78"}]}` | not measured | .github/workflows/ci.yml:228 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | htop |  |  | . | sudo, apt-get, install, --no-install-recommends, libpcp3-dev, libncursesw5-dev, libtinfo-dev, libgpm-dev | ci | dichiarato | .github/workflows/ci.yml:150 | libpcp3-dev libncursesw5-dev libtinfo-dev libgpm-dev | Installs Performance Co-Pilot and curses development packages for the pcp-htop CI build. | `{"tools": [{"name": "apt-get", "at": ".github/workflows/ci.yml:149"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | htop |  |  | . | ./autogen.sh | ci | dichiarato | .github/workflows/ci.yml:25 | run: ./autogen.sh | Generates the configure script and Makefile.in templates via Autotools. | `{"tools": [{"name": "autoconf", "at": "configure.ac:16"}, {"name": "automake", "at": "configure.ac:25"}]}` | not measured | .github/workflows/ci.yml:58, .github/workflows/ci.yml:81, .github/workflows/ci.yml:109, .github/workflows/ci.yml:132, .github/workflows/ci.yml:152, .github/workflows/ci.yml:170, .github/workflows/ci.yml:196, .github/workflows/ci.yml:230, .github/workflows/ci.yml:255, .github/workflows/ci.yml:281, .github/workflows/codeql-analysis.yml:42, .github/workflows/coverity.yml:27, .travis.yml:11 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | htop |  | autogen.sh | . | autoreconf, --force, --install, --verbose, -Wall | project | dichiarato | autogen.sh:2 | autoreconf --force --install --verbose -Wall | The autoreconf command inside autogen.sh that bootstraps the Autotools build system. | `{"tools": [{"name": "autoconf", "at": "configure.ac:16"}, {"name": "automake", "at": "configure.ac:25"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | htop |  |  | . | ./configure | ci | dichiarato | .github/workflows/coverity.yml:30 | run: ./configure | Runs the default Autotools configure script to generate Makefile, config.h, and htop.1. | `{"commands": [{"name": "./autogen.sh", "at": ".github/workflows/coverity.yml:27"}]}` | not measured |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": ".github/workflows/coverity.yml:27"}]` |  |  |  |  |  |  |  |  |  |  |
| prepares | htop |  |  | . | ./configure | project | dichiarato | README.md:100 | ./autogen.sh && ./configure && make | Documented local configure step generating Makefile and config.h. |  | not measured |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": "autogen.sh:2"}]` | yes | configure.ac:17 |  |  |  |  |  |  |  |  |
| prepares | htop |  |  | . | ./configure, --enable-werror, --enable-affinity, --disable-unicode, --disable-sensors, \|\|, (cat, config.log;, exit, 1) | ci | dichiarato | .github/workflows/ci.yml:27 | ./configure --enable-werror --enable-affinity --disable-unicode --disable-sensors | Configures a minimal non-Unicode htop build with -Werror in CI. | `{"env": [{"name": "CPPFLAGS", "at": ".github/workflows/ci.yml:11"}]}` | not measured | .github/workflows/ci.yml:60 | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": ".github/workflows/ci.yml:25"}]` |  |  | yes |  |  |  |  |  |  |  |
| prepares | htop |  |  | . | ./configure, --enable-werror, --enable-unicode, --enable-hwloc, --enable-delayacct, --enable-sensors, --enable-capabilities, --enable-backtrace, --enable-demangling, \|\|, (, cat, config.log;, exit, 1;, ) | ci | dichiarato | .github/workflows/ci.yml:83 | ./configure --enable-werror --enable-unicode --enable-hwloc --enable-delayacct --enable-sensors --enable-capabilities --enable-backtrace --enable-demangling | Configures a full-featured Linux htop build with Unicode, hwloc, delay accounting, sensors, capabilities, backtrace, and demangling. | `{"env": [{"name": "CPPFLAGS", "at": ".github/workflows/ci.yml:11"}, {"name": "CFLAGS", "at": ".github/workflows/ci.yml:70"}, {"name": "LDFLAGS", "at": ".github/workflows/ci.yml:71"}]}` | not measured | .github/workflows/ci.yml:111, .github/workflows/ci.yml:232 | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": ".github/workflows/ci.yml:81"}]` |  |  | yes |  |  |  |  |  |  |  |
| prepares | htop |  |  | . | ./configure, --enable-static, --enable-werror, --enable-unicode, --disable-hwloc, --disable-delayacct, --enable-sensors, --enable-capabilities, \|\|, (, cat, config.log;, exit, 1;, ) | ci | dichiarato | .github/workflows/ci.yml:134 | ./configure --enable-static --enable-werror --enable-unicode --disable-hwloc --disable-delayacct --enable-sensors --enable-capabilities | Configures a statically linked Linux htop build in CI. | `{"env": [{"name": "CPPFLAGS", "at": ".github/workflows/ci.yml:11"}, {"name": "CFLAGS", "at": ".github/workflows/ci.yml:121"}, {"name": "LDFLAGS", "at": ".github/workflows/ci.yml:122"}]}` | not measured |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": ".github/workflows/ci.yml:132"}]` |  |  | yes |  |  |  |  |  |  |  |
| prepares | htop |  |  | . | ./configure, --enable-werror, --enable-pcp, --enable-unicode, \|\|, (, cat, config.log;, exit, 1;, ) | ci | dichiarato | .github/workflows/ci.yml:154 | ./configure --enable-werror --enable-pcp --enable-unicode | Configures the Performance Co-Pilot (pcp-htop) build variant in CI. |  | not measured | .github/workflows/ci.yml:283 | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": ".github/workflows/ci.yml:152"}]` |  |  | yes |  |  |  |  |  |  |  |
| prepares | htop |  |  | . | scan-build-22, -analyze-headers, --status-bugs, ./configure, --enable-debug, --enable-werror, --enable-unicode, --enable-delayacct, --enable-sensors, --enable-capabilities, --enable-backtrace, --enable-demangling, \|\|, (, cat, config.log;, exit, 1;, ) | ci | dichiarato | .github/workflows/ci.yml:198 | scan-build-22 -analyze-headers --status-bugs ./configure | Configures htop with debug assertions under Clang Static Analyzer. | `{"env": [{"name": "CC", "at": ".github/workflows/ci.yml:179"}]}` | not measured |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": ".github/workflows/ci.yml:196"}]` |  |  | yes |  |  |  |  |  |  |  |
| prepares | htop |  |  | . | ./configure, --enable-werror | ci | dichiarato | .travis.yml:12 | ./configure --enable-werror | Configures htop with -Werror on FreeBSD in Travis CI. |  | not measured |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": ".travis.yml:11"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | htop |  |  | . | make, -k | ci | dichiarato | .github/workflows/ci.yml:34 | run: make -k | Compiles htop (or pcp-htop when configured with --enable-pcp) continuing past errors to report all compiler diagnostics. | `{"tools": [{"name": "make", "at": ".github/workflows/ci.yml:34"}]}` | not measured | .github/workflows/ci.yml:62, .github/workflows/ci.yml:85, .github/workflows/ci.yml:113, .github/workflows/ci.yml:136, .github/workflows/ci.yml:156, .github/workflows/ci.yml:174, .github/workflows/ci.yml:234, .github/workflows/ci.yml:259, .github/workflows/ci.yml:285, .travis.yml:13 | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": ".github/workflows/ci.yml:25"}, {"root": ".", "argv": ["./configure", "--enable-werror", "--enable-affinity", "--disable-unicode", "--disable-sensors", "\|\|", "(cat", "config.log;", "exit", "1)"], "declared_in": ".github/workflows/ci.yml:27"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | htop |  |  | . | make | ci | dichiarato | .github/workflows/codeql-analysis.yml:48 | run: make | Builds the htop binary in the CodeQL analysis workflow. |  | not measured |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": ".github/workflows/codeql-analysis.yml:42"}, {"root": ".", "argv": ["./configure", "--enable-werror", "--enable-unicode", "--enable-hwloc", "--enable-delayacct", "--enable-sensors", "--enable-capabilities"], "declared_in": ".github/workflows/codeql-analysis.yml:45"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | htop |  |  | . | make | project | dichiarato | README.md:100 | ./autogen.sh && ./configure && make | Builds the configured htop or pcp-htop binary locally. |  | not measured |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": "autogen.sh:2"}, {"root": ".", "argv": ["./configure"], "declared_in": "README.md:100"}]` | yes | Makefile.am:2 |  |  |  |  |  |  |  |  |
| builds | htop |  |  | . | gmake, -k | ci | dichiarato | .github/workflows/ci.yml:311 | gmake -k | Builds htop using GNU Make on DragonFlyBSD, FreeBSD, NetBSD, OpenBSD, and Solaris CI VMs. |  | not measured | .github/workflows/ci.yml:333, .github/workflows/ci.yml:360, .github/workflows/ci.yml:396, .github/workflows/ci.yml:418 |  |  |  |  |  |  |  |  |  |  |  |
| builds | htop |  |  | . | scan-build-22, -analyze-headers, --status-bugs, make, -j"$(nproc)" | ci | dichiarato | .github/workflows/ci.yml:200 | scan-build-22 -analyze-headers --status-bugs make | Builds htop under Clang Static Analyzer failing on any reported bug. |  | not measured |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": ".github/workflows/ci.yml:196"}, {"root": ".", "argv": ["scan-build-22", "-analyze-headers", "--status-bugs", "./configure", "--enable-debug", "--enable-werror", "--enable-unicode", "--enable-delayacct", "--enable-sensors", "--enable-capabilities", "--enable-backtrace", "--enable-demangling", "\|\|", "(", "cat", "config.log;", "exit", "1;", ")"], "declared_in": ".github/workflows/ci.yml:198"}]` |  |  | yes |  |  |  |  |  |  |  |
| builds | htop |  |  | . | make, distcheck, DISTCHECK_CONFIGURE_FLAGS="--enable-werror --enable-affinity --disable-unicode --disable-sensors" | ci | dichiarato | .github/workflows/ci.yml:36 | make distcheck DISTCHECK_CONFIGURE_FLAGS= | Verifies out-of-tree source tarball distribution and build with minimal configure flags. | `{"env": [{"name": "DISTCHECK_CONFIGURE_FLAGS", "at": ".github/workflows/ci.yml:36"}]}` | not measured | .github/workflows/ci.yml:64 |  |  |  | yes |  |  |  |  |  |  |  |
| builds | htop |  |  | . | make, distcheck, DISTCHECK_CONFIGURE_FLAGS='--enable-werror --enable-unicode --enable-hwloc --enable-delayacct --enable-sensors --enable-capabilities --enable-backtrace --enable-demangling' | ci | dichiarato | .github/workflows/ci.yml:87 | make distcheck DISTCHECK_CONFIGURE_FLAGS='--enable-werror --enable-unicode --enable-hwloc | Verifies out-of-tree distribution tarball build with full Linux feature flags. | `{"env": [{"name": "DISTCHECK_CONFIGURE_FLAGS", "at": ".github/workflows/ci.yml:87"}]}` | not measured | .github/workflows/ci.yml:115 |  |  |  | yes |  |  |  |  |  |  |  |
| builds | htop |  |  | . | make, debug | project | dichiarato | Makefile.am:523 | debug: | Builds htop with -ggdb3 -Og debug symbols and disabled optimization flags. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | htop |  |  | . | make, profile | project | dichiarato | Makefile.am:520 | profile: | Builds htop with gprof profiling instrumentation (-pg -O2 -DNDEBUG). |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | htop |  |  | . | make, coverage | project | dichiarato | Makefile.am:526 | coverage: | Builds htop with gcov coverage instrumentation (-fprofile-arcs -ftest-coverage -lgcov). |  | not measured | test_spec.lua:28 |  |  |  |  |  |  |  |  |  |  |  |
| tests | htop |  |  | . | ./htop, -h | ci | dichiarato | .github/workflows/ci.yml:236 | run: ./htop -h | Exercises CLI help flag parsing on the ASan/UBSan-instrumented htop binary. | `{"env": [{"name": "ASAN_OPTIONS", "at": ".github/workflows/ci.yml:208"}, {"name": "UBSAN_OPTIONS", "at": ".github/workflows/ci.yml:209"}]}` | not measured |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": ".github/workflows/ci.yml:230"}, {"root": ".", "argv": ["./configure", "--enable-werror", "--enable-unicode", "--enable-hwloc", "--enable-delayacct", "--enable-sensors", "--enable-capabilities", "--enable-backtrace", "--enable-demangling", "\|\|", "(", "cat", "config.log;", "exit", "1;", ")"], "declared_in": ".github/workflows/ci.yml:232"}, {"root": ".", "argv": ["make", "-k"], "declared_in": ".github/workflows/ci.yml:234"}]` |  |  |  | htop | integration |  |  |  |  |  |
| tests | htop | htop TUI |  | . | ./htop, -n, 5 | ci | dichiarato | .github/workflows/ci.yml:238 | run: ./htop -n 5 | Runs the sanitized htop TUI for 5 frame updates with the CI htoprc profile. | `{"env": [{"name": "TERM", "at": ".github/workflows/ci.yml:210"}, {"name": "HTOPRC", "at": ".github/workflows/ci.yml:211"}, {"name": "ASAN_OPTIONS", "at": ".github/workflows/ci.yml:208"}, {"name": "UBSAN_OPTIONS", "at": ".github/workflows/ci.yml:209"}], "files": [{"name": ".github/workflows/htoprc", "at": ".github/workflows/ci.yml:211"}]}` | not measured |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": ".github/workflows/ci.yml:230"}, {"root": ".", "argv": ["./configure", "--enable-werror", "--enable-unicode", "--enable-hwloc", "--enable-delayacct", "--enable-sensors", "--enable-capabilities", "--enable-backtrace", "--enable-demangling", "\|\|", "(", "cat", "config.log;", "exit", "1;", ")"], "declared_in": ".github/workflows/ci.yml:232"}, {"root": ".", "argv": ["make", "-k"], "declared_in": ".github/workflows/ci.yml:234"}]` |  |  |  | htop | ui | tui |  |  |  |  |
| tests | htop | htop TUI |  | . | ./htop, -n, 5, -t | ci | dichiarato | .github/workflows/ci.yml:240 | run: ./htop -n 5 -t | Runs the sanitized htop TUI in tree view for 5 iterations. | `{"env": [{"name": "TERM", "at": ".github/workflows/ci.yml:210"}, {"name": "HTOPRC", "at": ".github/workflows/ci.yml:211"}, {"name": "ASAN_OPTIONS", "at": ".github/workflows/ci.yml:208"}, {"name": "UBSAN_OPTIONS", "at": ".github/workflows/ci.yml:209"}]}` | not measured |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": ".github/workflows/ci.yml:230"}, {"root": ".", "argv": ["./configure", "--enable-werror", "--enable-unicode", "--enable-hwloc", "--enable-delayacct", "--enable-sensors", "--enable-capabilities", "--enable-backtrace", "--enable-demangling", "\|\|", "(", "cat", "config.log;", "exit", "1;", ")"], "declared_in": ".github/workflows/ci.yml:232"}, {"root": ".", "argv": ["make", "-k"], "declared_in": ".github/workflows/ci.yml:234"}]` |  |  |  | htop | ui | tui |  |  |  |  |
| tests | htop | htop TUI |  | . | ./htop, -d, 1, -n, 50 | ci | dichiarato | .github/workflows/ci.yml:242 | run: ./htop -d 1 -n 50 | Stress-tests 50 rapid refresh cycles (0.1s delay) under ASan and UBSan. | `{"env": [{"name": "TERM", "at": ".github/workflows/ci.yml:210"}, {"name": "HTOPRC", "at": ".github/workflows/ci.yml:211"}, {"name": "ASAN_OPTIONS", "at": ".github/workflows/ci.yml:208"}, {"name": "UBSAN_OPTIONS", "at": ".github/workflows/ci.yml:209"}]}` | not measured |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": ".github/workflows/ci.yml:230"}, {"root": ".", "argv": ["./configure", "--enable-werror", "--enable-unicode", "--enable-hwloc", "--enable-delayacct", "--enable-sensors", "--enable-capabilities", "--enable-backtrace", "--enable-demangling", "\|\|", "(", "cat", "config.log;", "exit", "1;", ")"], "declared_in": ".github/workflows/ci.yml:232"}, {"root": ".", "argv": ["make", "-k"], "declared_in": ".github/workflows/ci.yml:234"}]` |  |  |  | htop | ui | tui |  |  |  |  |
| tests | htop |  |  | . | make, installcheck | ci | dichiarato | .travis.yml:16 | make installcheck | Runs Automake std-options installcheck (--help and --version verification) on installed binaries. |  | not measured |  |  |  |  |  | automake | integration |  |  |  |  |  |
| tests | htop | htop TUI |  | . | busted, test_spec.lua | convention | dichiarato | test_spec.lua:193 | describe("htop test suite" | Runs the Lua/busted PTY test suite driving ./htop interactively via rote and luaposix. | `{"tools": [{"name": "lua", "at": "test_spec.lua:1"}, {"name": "busted", "at": "test_spec.lua:193"}, {"name": "luaposix", "at": "test_spec.lua:10"}, {"name": "rote", "at": "test_spec.lua:13"}]}` | not measured |  |  |  |  |  | busted | ui | tui | test_spec.lua:193, test_spec.lua:36 | test_spec.lua invokes make coverage (line 28), copies ./default.htoprc (missing from git, line 35), and runs make lcov && xdg-open at the end (line 685). |  |  |
| starts | htop | htop TUI |  | . | htop | project | dichiarato | htop.desktop:68 | Exec=htop | Launches the installed htop interactive terminal process viewer. |  | not measured |  |  |  |  |  |  |  | tui |  |  | yes |  |
| debug | htop | htop TUI |  | . | ./scripts/run_valgrind.sh | project | dichiarato | scripts/run_valgrind.sh:1 | #!/bin/sh | Runs ./htop under Valgrind with full leak, file-descriptor, and origin tracking using project suppressions. | `{"tools": [{"name": "valgrind", "at": "scripts/run_valgrind.sh:6"}], "files": [{"name": "scripts/htop_suppressions.valgrind", "at": "scripts/run_valgrind.sh:6"}]}` | not measured |  |  |  |  |  |  |  | tui |  |  | yes |  |
| debug | htop | htop TUI | scripts/run_valgrind.sh | . | valgrind, --leak-check=full, --show-reachable=yes, --show-leak-kinds=all, --track-fds=yes, --errors-for-leak-kinds=all, --track-origins=yes, --suppressions="${SCRIPTDIR}/htop_suppressions.valgrind", "${SCRIPTDIR}/../htop" | project | dichiarato | scripts/run_valgrind.sh:6 | valgrind --leak-check=full | The valgrind invocation inside scripts/run_valgrind.sh that checks ./htop for memory and descriptor leaks. | `{"tools": [{"name": "valgrind", "at": "scripts/run_valgrind.sh:6"}], "files": [{"name": "scripts/htop_suppressions.valgrind", "at": "scripts/run_valgrind.sh:6"}]}` | not measured |  |  |  |  | yes |  |  | tui |  |  | yes |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | interactive | port | before | rests_on | in_daodan | env | needs | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | htop | htop TUI | . | ./htop | proposal | proposto | Starts the locally built htop TUI binary. | No task file declares a local uninstalled run; after Autotools build, ./htop launches the interactive TUI from the project root. | tui | yes |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": "autogen.sh:2"}, {"root": ".", "argv": ["./configure"], "declared_in": "README.md:100"}, {"root": ".", "argv": ["make"], "declared_in": "README.md:100"}]` | htop.c:16, Makefile.am:2, README.md:100 | not measured |  |  |  |
| starts | htop | pcp-htop | . | ./pcp-htop | proposal | proposto | Starts the Performance Co-Pilot pcp-htop TUI with bundled dynamic columns, meters, and screens. | pcp-htop is built when --enable-pcp is passed to configure, and source comments show running it locally with PCP_HTOP_DIR=./pcp. | tui | yes |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": "autogen.sh:2"}, {"root": ".", "argv": ["./configure", "--enable-pcp"], "declared_in": "configure.ac:142"}, {"root": ".", "argv": ["make"], "declared_in": "README.md:100"}]` | pcp-htop.c:19, Makefile.am:5, configure.ac:142, pcp/PCPDynamicColumn.c:222 | not measured | `{"PCP_HTOP_DIR": "./pcp"}` | `{"services": [{"name": "Performance Co-Pilot pmcd", "at": "pcp/Platform.c:374"}], "env": [{"name": "PCP_HTOP_DIR", "at": "pcp/PCPDynamicColumn.c:210"}]}` |  |
| starts |  | htop TUI | . | ./htop | proposal | proposto | Starts the complete htop TUI application after building from source. | htop is a standalone terminal binary requiring no companion backend services to run. | tui | yes |  | `[{"root": ".", "argv": ["./autogen.sh"], "declared_in": "autogen.sh:2"}, {"root": ".", "argv": ["./configure"], "declared_in": "README.md:100"}, {"root": ".", "argv": ["make"], "declared_in": "README.md:100"}]` | htop.c:16, Makefile.am:2, README.md:100 | not measured |  |  | yes |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HTOPRC | Overrides the path of the htoprc configuration file. | no | htop | starts, tests | Settings.c:1093 | no | custom htoprc path | Settings.c:1106 | `[{"where": "ci", "at": ".github/workflows/ci.yml:211", "how": "literal"}, {"where": "script", "at": "test_spec.lua:36", "how": "literal"}]` |
| XDG_CONFIG_HOME | Base directory for htoprc and user PCP dynamic columns, meters, and screens. | no | htop | starts | Settings.c:1098, pcp/PCPDynamicColumn.c:209, pcp/PCPDynamicMeter.c:254, pcp/PCPDynamicScreen.c:302 | no | XDG user config directory | Settings.c:1106 |  |
| XDG_STATE_HOME | Base directory for the persisted htop_history file. | no | htop | starts | Settings.c:1011 | no | XDG search/filter history directory | Settings.c:1021 |  |
| XDG_RUNTIME_DIR | Required by OpenRCUserMeter before running rc-status --user. | no | htop | starts | linux/OpenRCMeter.c:48 | no | OpenRC user services meter |  |  |
| HOME | User home directory used for config and history fallbacks when XDG variables are unset. | no | htop | starts | Settings.c:919, pcp/PCPDynamicColumn.c:211, pcp/PCPDynamicMeter.c:256, pcp/PCPDynamicScreen.c:304 | no |  | Settings.c:921 |  |
| NO_COLOR | When non-empty, switches htop to monochrome mode per no-color.org. | no | htop | starts | CommandLine.c:152 | no | monochrome output |  |  |
| LC_CTYPE | Character classification locale used to determine UTF-8 support. | no | htop | starts | CommandLine.c:413 | no |  | CommandLine.c:416 |  |
| LC_ALL | Fallback locale override when LC_CTYPE is unset. | no | htop | starts, tests | CommandLine.c:413 | no |  | CommandLine.c:416 | `[{"where": "script", "at": "test_spec.lua:36", "how": "literal"}]` |
| TERM | Terminal type controlling horizontal scroll step and custom escape-sequence key definitions. | no | htop | starts, tests | CRT.c:1221 | no |  | CRT.c:1225 | `[{"where": "ci", "at": ".github/workflows/ci.yml:210", "how": "literal"}]` |
| PCP_HTOP_DIR | Developer override directory scanned first by pcp-htop for columns/, meters/, and screens/ INI files. | no | htop | starts | pcp/PCPDynamicColumn.c:210, pcp/PCPDynamicMeter.c:255, pcp/PCPDynamicScreen.c:303 | no | override directory for PCP dynamic extensions |  |  |
| VISUALDELAY | Enables live visual rendering of the rote PTY during test_spec.lua with the given delay in seconds. | no | htop | tests | test_spec.lua:3 | no | visual animated playback of Lua TUI tests | test_spec.lua:6 |  |
| CURSES_CFLAGS | Overrides auto-detected C compiler flags for curses/ncurses. | no | htop | prepares | configure.ac:500 | no |  |  |  |
| CURSES_LIBS | Overrides auto-detected linker flags for curses/ncurses. | no | htop | prepares | configure.ac:501 | no |  |  |  |
| LIBNL3_CFLAGS | Overrides libnl-3 header include flags for Linux delay accounting. | no | htop | prepares | configure.ac:1592 | no |  | configure.ac:1593 |  |
| LIBNL3_LIBDIR | Search directory baked into LIBNL3_LIBDIR for runtime dlopen of libnl-3. | no | htop | prepares | configure.ac:1615 | no |  | configure.ac:1617 |  |
| PKG_CONFIG | Path to pkg-config or pkgconf used by configure to locate ncurses, hwloc, libunwind, and libnl-3. | no | htop | prepares | configure.ac:651 | no |  | configure.ac:480 |  |
| CC | C99 compiler executable used by configure and make. | no | htop | prepares, builds | configure.ac:98 | no |  |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:41", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:247", "how": "literal"}, {"where": "script", "at": "iwyu/run_iwyu.sh:13", "how": "literal"}]` |
| CPPFLAGS | C preprocessor flags (set to fortified/format checks in CI). | no | htop | prepares, builds | configure.ac:705 | no |  |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:11", "how": "literal"}, {"where": "ci", "at": ".github/workflows/codeql-analysis.yml:25", "how": "literal"}]` |
| CFLAGS | C compiler flags (used in CI for LTO and ASan/UBSan builds). | no | htop | prepares, builds | configure.ac:125 | no |  |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:70", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:121", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:206", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:267", "how": "literal"}]` |
| LDFLAGS | Linker flags passed to configure and make. | no | htop | prepares, builds | configure.ac:126 | no |  |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:71", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:122", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:207", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:268", "how": "literal"}]` |
| FORCE_MAKE_DIST | Bypasses the dist-hook error when configure was generated without pkg.m4. | no | htop | release | Makefile.am:533 | no |  |  |  |
| DISTCHECK_CONFIGURE_FLAGS | Configure flags forwarded into Automake make distcheck. | no | htop | builds | .github/workflows/ci.yml:36, .travis.yml:14 | no |  |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:36", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:87", "how": "literal"}, {"where": "ci", "at": ".travis.yml:14", "how": "literal"}]` |
| ASAN_OPTIONS | AddressSanitizer runtime check options during CI smoke tests. | no | htop | tests | .github/workflows/ci.yml:208 | no |  |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:208", "how": "literal"}]` |
| UBSAN_OPTIONS | UndefinedBehaviorSanitizer runtime check options during CI smoke tests. | no | htop | tests | .github/workflows/ci.yml:209 | no |  |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:209", "how": "literal"}]` |
| IWYU | Include-What-You-Use binary name used by iwyu/run_iwyu.sh. | no | htop | builds | iwyu/run_iwyu.sh:9 | no |  | iwyu/run_iwyu.sh:9 |  |
| AUTOCONF_VERSION | Selects the autoconf meta-wrapper version on OpenBSD CI. | no |  | prepares | .github/workflows/ci.yml:389 | no |  |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:389", "how": "variable"}]` |
| AUTOMAKE_VERSION | Selects the automake meta-wrapper version on OpenBSD CI. | no |  | prepares | .github/workflows/ci.yml:392 | no |  |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:392", "how": "variable"}]` |
| COVERITY_TOKEN | GitHub Actions secret authenticating Coverity Scan tool download and tarball upload. | yes |  | release | .github/workflows/coverity.yml:24, .github/workflows/coverity.yml:45 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/coverity.yml:24", "how": "secret"}, {"where": "ci", "at": ".github/workflows/coverity.yml:45", "how": "secret"}]` |
| GITHUB_TOKEN | GitHub Actions token authorizing release tarball and checksum asset uploads. | yes |  | release | .github/workflows/build_release.yml:36, .github/workflows/build_release.yml:46 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/build_release.yml:36", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build_release.yml:46", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| docs/ folder and root documentation files (README.md, README, AUTHORS, COPYING, ChangeLog, NEWS, CODE_OF_CONDUCT.md, CONTRIBUTING.md, SECURITY.md, AGENTS.md, CLAUDE.md, TESTPLAN, htop.1.in, pcp-htop.5.in) | documentation: project manuals, contributor policies, changelog, and manual test plan, not runtime components |
| Non-Linux platform-specific inspection details across FreeBSD, DragonFlyBSD, NetBSD, OpenBSD, Darwin, and Solaris | Only one platform directory is compiled per configure invocation; BSD, macOS, and Solaris backends are grouped into a single node rather than duplicating per-OS monitoring flows |
| Runtime optional shared libraries (libsensors, libnl-3/libnl-genl-3, libsystemd) | Loaded dynamically via dlopen at runtime when present on Linux; absence degrades gracefully to hidden sensors/delayacct or systemctl fallback |

### Of the graph

| what | why |
| --- | --- |
| Compile-time platform polymorphism across nine backend directories | configure.ac selects one platform directory (linux, freebsd, dragonflybsd, netbsd, openbsd, darwin, solaris, pcp, or unsupported) via -I$(top_srcdir)/$(my_htop_platform); static analysis without a generated config.h sees duplicate Platform.h and Machine_scan/ProcessTable_goThroughEntries definitions. |
| Remaining minor keyboard bindings in Action.c::Action_setBindings (lines 963-1028) | 23 primary interactive actions are enumerated in entry_points.action; secondary display toggles (Space tag, c tag children, U untag, # hide meters, +/-/* tree expand/collapse, N/P/M/T/I sort shortcuts, H/K/O thread/container filters, p/m command toggles, F follow, Ctrl-L redraw) are all bound in the same function Action.c:962. |
| Runtime optional Linux libraries loaded via dlopen | libsensors (linux/LibSensors.c:65), libnl-3/libnl-genl-3 (linux/LibNl.c:81), and libsystemd (linux/SystemdMeter.c:102) are resolved dynamically at runtime unless built statically. |
| PCP library-internal environment variables and remote metric namespaces | pcp-htop.c:31 delegates PMAPI option and environment parsing (e.g. PCP_HOST, PCP_ARCHIVE) to external libpcp (pmGetOptions), which lives outside this repository. |
| Missing ./default.htoprc referenced by test_spec.lua:35 | The Lua busted test suite copies ./default.htoprc before launching ./htop, but no default.htoprc file exists in the repository checkout. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | htop and pcp-htop have no application login | Both binaries are local POSIX terminal programs relying on operating-system user permissions (and optional Linux capability dropping via --drop-capabilities); no authentication screen exists. | no_login |
| htop | no C unit test suite is declared in Makefile.am or CI | Makefile.am defines no check_PROGRAMS or TESTS targets; automated verification consists of CI sanitizer smoke runs (./htop -h/-n) and the Lua busted PTY suite test_spec.lua. | no_unit_tests |
| htop | pcp-htop has no UI/TUI tests | CI only compiles pcp-htop (without running it) and test_spec.lua invokes only ./htop. | no_ui_tests |
| htop | no debug launcher is declared for pcp-htop | scripts/run_valgrind.sh targets only ../htop, and no gdb/lldb configuration is committed for pcp-htop. | no_debug |
| htop | make install (README.md:104, .travis.yml:15), make cppcheck (Makefile.am:529), make lcov (Makefile.am:545), make target (Makefile.am:517), ./check-pcp-style.sh (.github/workflows/ci.yml:436), ./iwyu/run_iwyu.sh (iwyu/run_iwyu.sh:15), git diff-tree --check (.github/workflows/ci.yml:427), cov-build (.github/workflows/coverity.yml:33), and release tarball packaging (.github/workflows/build_release.yml:24) | Installation, static linting, coverage report generation, Coverity submission, and release archiving are outside the five command kinds. | other_kind |
| htop | default.htoprc required by test_spec.lua:35 and libpcp-internal PCP_* environment variables | test_spec.lua copies ./default.htoprc which does not exist in the repository checkout, and pcp-htop.c:31 delegates PMAPI environment variable parsing to external libpcp (pmGetOptions). | not_established |
