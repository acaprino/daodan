# btop++ (`btop`)

Written by `python tests/references/case_pages.py` from the references in `examples/btop/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/aristocratos/btop |
| commit | dff655f59e11bd0a571df43ca9128a96466c35bf |
| licence | Apache-2.0 |
| why | Cross-platform C++23 interactive terminal resource monitor (TUI) with parallel GNU Makefile and CMake build systems, a C Intel GPU PMU sub-library, five OS-specific kernel/hardware collectors, vendored headers, optional dynamic GPU libraries, and a GoogleTest suite. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 28 |
| flows | 11 |
| flow steps | 81 |
| modules | 3 |
| entry points | 12 |
| routes joined to callers | 0 |
| external calls | 7 |
| stores | 5 |
| declared commands | 19 |
| proposed commands | 3 |
| environment variables | 32 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| btop++ | altro |  |  |  | Cross-platform C++23 interactive terminal resource monitor (TUI) displaying live CPU, GPU, memory, disk, network, and process metrics, with interactive process control, themeable configuration, GoogleTest unit tests, parallel Make/CMake/Snap builds, and multi-OS CI. | . | `[{"at": "CMakeLists.txt:13", "has": "project(\"btop\""}, {"at": "src/btop.cpp:97", "has": "const string Version = \"1.4.8\";"}]` |  |  |  |  |  |
| Resource monitor | applicazione |  | btop++ | Terminal | The interactive btop terminal application combining CLI flag parsing, multi-platform system telemetry collection, ANSI/UTF-8 box and graph rendering, interactive menus, process signaling and renicing, theme loading, and diagnostic file logging. | src, themes, btop.desktop | `[{"at": "src/main.cpp:10", "has": "auto main(int argc, const char* argv[]) -> int"}, {"at": "btop.desktop:14", "has": "Exec=btop"}]` |  |  |  |  |  |
| Unit test suite | altro |  | btop++ |  | GoogleTest unit test executable (btop_test) verifying CPU model name trimming and string/humanizer formatting utilities against libbtop. | tests | `[{"at": "tests/CMakeLists.txt:16", "has": "add_executable(btop_test cpu_names.cpp tools.cpp)"}, {"at": "tests/CMakeLists.txt:20", "has": "gtest_discover_tests(btop_test)"}]` |  |  |  |  |  |
| Build and packaging | altro |  | btop++ |  | Parallel CMake and GNU Make build definitions, custom BSD CMake Find modules, Snapcraft strict-confinement recipe, manpage Markdown source, ANSI build banner, and desktop/icon assets. | CMakeLists.txt, Makefile, cmake, snap, manpage.md, ansi_banner.utf8, Img | `[{"at": "CMakeLists.txt:47", "has": "add_executable(btop src/main.cpp)"}, {"at": "Makefile:288", "has": "all: \| info rocm_smi info-quiet directories btop.1 config.h btop"}, {"at": "snap/snapcraft.yaml:1", "has": "name: btop"}]` |  |  |  |  |  |
| Repository automation | altro |  | btop++ |  | GitHub Actions workflows for multi-OS Make and CMake builds, Snap build/review checks, zizmor workflow security analysis, path filters, and Renovate dependency update configuration. | .github | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": ".github/workflows/cmake.yml:1", "has": "name: CI (CMake)"}, {"at": ".github/renovate.json5:2", "has": "renovate-schema.json"}]` |  |  |  |  |  |
| CLI parser | funzionalità |  | Resource monitor |  | Parses command-line options (--config, --debug, --filter, --force-utf, --low-color, --preset, --tty, --no-tty, --themes-dir, --update) and prints immediate --help, --version (with build info from config.h), and --default-config output. | src/main.cpp, src/btop_cli.hpp, src/btop_cli.cpp, src/config.h.in | `[{"at": "src/btop_cli.cpp:54", "has": "auto parse(const std::span<const std::string_view> args)"}, {"at": "src/btop_cli.cpp:201", "has": "auto default_config() noexcept -> Result"}]` |  |  |  |  |  |
| Monitoring dashboard | schermata |  | Resource monitor | Terminal | Main full-screen TUI view and event loop coordinating the async Runner worker thread, CPU/GPU/memory/disk/network/process box drawing, process detail/tree/filter controls, keyboard and SGR mouse input handling, and terminal/signal lifecycle. | src/btop.cpp, src/btop.hpp, src/btop_draw.hpp, src/btop_draw.cpp, src/btop_input.hpp, src/btop_input.cpp, src/btop_tools.hpp, src/btop_tools.cpp, src/btop_shared.hpp, src/btop_shared.cpp | `[{"at": "src/btop.cpp:827", "has": "auto btop_main(const std::span<const std::string_view> args) -> int"}, {"at": "src/btop_draw.cpp:2248", "has": "void calcSizes()"}, {"at": "src/btop_input.cpp:214", "has": "void process(const std::string_view key)"}]` |  |  |  |  |  |
| Main menu | schermata |  | Resource monitor | Terminal | Centered game-style modal overlay opened with Esc or m offering Options, Help, and Quit actions with keyboard and mouse hitboxes. | src/btop_menu.cpp::mainMenu, src/btop_menu.hpp | `[{"at": "src/btop_menu.cpp:1233", "has": "static int mainMenu(const string& key)"}, {"at": "src/btop_input.cpp:228", "has": "Menu::show(Menu::Menus::Main);"}]` |  |  |  |  |  |
| Options menu | schermata |  | Resource monitor | Terminal | Categorized configuration editor overlay opened with F2 or o allowing users to browse themes, edit presets and intervals, toggle display options, change log level, and trigger immediate config writes. | src/btop_menu.cpp::optionsMenu, src/btop_menu.hpp | `[{"at": "src/btop_menu.cpp:1312", "has": "static int optionsMenu(const string& key)"}, {"at": "src/btop_input.cpp:236", "has": "Menu::show(Menu::Menus::Options);"}]` |  |  |  |  |  |
| Help menu | schermata |  | Resource monitor | Terminal | Paginated keybinding and mouse control reference overlay opened with F1, ?, or h. | src/btop_menu.cpp::helpMenu, src/btop_menu.hpp | `[{"at": "src/btop_menu.cpp:1757", "has": "static int helpMenu(const string& key)"}, {"at": "src/btop_input.cpp:232", "has": "Menu::show(Menu::Menus::Help);"}]` |  |  |  |  |  |
| Process control dialogs | schermata |  | Resource monitor | Terminal | Interactive modal dialogs for confirming SIGTERM/SIGKILL, choosing any POSIX signal number, displaying signal failure feedback, setting a process nice priority, and reporting insufficient terminal size. | src/btop_menu.cpp::signalChoose, src/btop_menu.cpp::signalSend, src/btop_menu.cpp::signalReturn, src/btop_menu.cpp::reniceMenu, src/btop_menu.cpp::sizeError | `[{"at": "src/btop_menu.cpp:1015", "has": "static int signalChoose(const string& key)"}, {"at": "src/btop_menu.cpp:1153", "has": "static int signalSend(const string& key)"}, {"at": "src/btop_menu.cpp:1810", "has": "static int reniceMenu(const string& key)"}]` |  |  |  |  |  |
| Configuration and theme engine | funzionalità |  | Resource monitor |  | Manages thread-safe config locking, validation, preset parsing, btop.conf loading/writing, theme directory discovery, and 24-bit/256-color/TTY color gradient generation. | src/btop_config.hpp, src/btop_config.cpp, src/btop_theme.hpp, src/btop_theme.cpp | `[{"at": "src/btop_config.cpp:768", "has": "void load(const fs::path& conf_file, vector<string>& load_warnings)"}, {"at": "src/btop_config.cpp:840", "has": "void write()"}, {"at": "src/btop_theme.cpp:451", "has": "void setTheme()"}]` |  |  |  |  |  |
| Diagnostic logger | funzionalità |  | Resource monitor |  | Thread-safe leveled logger writing UTC timestamped messages to btop.log with automatic 1 MiB rotation (.1) and temporary SUID privilege drop. | src/btop_log.hpp, src/btop_log.cpp | `[{"at": "src/btop_log.cpp:93", "has": "void init(const fs::path& path)"}, {"at": "src/btop_log.cpp:120", "has": "void log_write(Level level, const std::string_view msg)"}]` |  |  |  |  |  |
| System telemetry collectors | funzionalità |  | Resource monitor |  | Platform-specific collector implementations selected at compile time for Linux, macOS, FreeBSD, OpenBSD, and NetBSD to sample CPU, GPU, memory, disks, network interfaces, and processes. | src/linux, src/osx, src/freebsd, src/openbsd, src/netbsd | `[{"at": "CMakeLists.txt:69", "has": "if(APPLE)"}, {"at": "CMakeLists.txt:77", "has": "elseif(LINUX)"}]` |  |  |  |  |  |
| Linux collector | funzionalità |  | System telemetry collectors |  | Linux telemetry backend reading /proc, /sys, /etc/fstab, /etc/mtab, /etc/passwd, RAPL energy counters, amdgpu sysfs, Intel i915 PMU counters via the C igt sub-library, and dynamically loaded NVIDIA NVML and AMD ROCm SMI libraries. | src/linux/btop_collect.cpp, src/linux/intel_gpu_top | `[{"at": "src/linux/btop_collect.cpp:333", "has": "void init()"}, {"at": "src/linux/btop_collect.cpp:1104", "has": "auto collect(bool no_update) -> cpu_info&"}, {"at": "src/linux/intel_gpu_top/CMakeLists.txt:3", "has": "add_library(igt OBJECT"}]` |  |  |  |  |  |
| macOS collector | funzionalità |  | System telemetry collectors |  | macOS telemetry backend reading sysctl, Mach host/VM statistics, CoreFoundation/IOKit, SMC and HID thermal sensors, Apple Silicon IOReport GPU channels, getifaddrs, and libproc process stats. | src/osx | `[{"at": "src/osx/btop_collect.cpp:659", "has": "void init()"}, {"at": "src/osx/btop_collect.cpp:294", "has": "IOReportCopyChannelsInGroup"}, {"at": "src/osx/smc.cpp:19", "has": "#include \"smc.hpp\""}]` |  |  |  |  |  |
| BSD collectors | funzionalità |  | System telemetry collectors |  | FreeBSD, OpenBSD, and NetBSD telemetry backends querying sysctl, libkvm, libdevstat, NetBSD proplib envsys sensors, ZFS kstat, getmntinfo, and getifaddrs, including an OpenBSD sysctlbyname shim. | src/freebsd, src/openbsd, src/netbsd | `[{"at": "src/freebsd/btop_collect.cpp:608", "has": "sysctl(mib, 4, &(memActive), &len, nullptr, 0);"}, {"at": "src/openbsd/btop_collect.cpp:1098", "has": "kvm_openfiles"}, {"at": "src/netbsd/btop_collect.cpp:242", "has": "prop_dictionary_recv_ioctl"}]` |  |  |  |  |  |
| Configuration file | filesystem |  | Resource monitor |  | User configuration file ($XDG_CONFIG_HOME/btop/btop.conf, $HOME/.config/btop/btop.conf, or --config <file>) storing display, graph, filter, theme, preset, and logging preferences. | src/btop_config.cpp::get_config_dir, src/btop_config.cpp::load, src/btop_config.cpp::write, store:btop-config/btop.conf | `[{"at": "src/btop.cpp:869", "has": "Config::conf_file = Config::conf_dir / \"btop.conf\";"}, {"at": "src/btop_config.cpp:844", "has": "std::ofstream cwrite(conf_file, std::ios::trunc);"}]` |  |  |  |  |  |
| Theme files | filesystem |  | Resource monitor |  | Color palette .theme files bundled under themes/ (installed to share/btop/themes) plus user themes in $XDG_CONFIG_HOME/btop/themes and optional --themes-dir overrides. | themes, src/btop_theme.cpp::updateThemes, src/btop_theme.cpp::loadFile, store:btop-themes/themes | `[{"at": "src/btop.cpp:914", "has": "Theme::theme_dir = fs::canonical(Global::self_path / \"../share/btop/themes\", ec);"}, {"at": "src/btop_theme.cpp:394", "has": "std::ifstream themefile(filepath);"}]` |  |  |  |  |  |
| Diagnostic log file | filesystem |  | Resource monitor |  | Persistent diagnostic log ($XDG_STATE_HOME/btop.log or $HOME/.local/state/btop.log) and rotated backup btop.log.1 written by Logger. | src/btop_config.cpp::get_log_file, src/btop_log.cpp::log_write, store:btop-state/btop.log | `[{"at": "src/btop_config.cpp:878", "has": "return state_home / \"btop.log\";"}, {"at": "src/btop_log.cpp:150", "has": "auto file = std::ofstream { path, std::ios::app };"}]` |  |  |  |  |  |
| User | attore | external |  |  | Person running btop interactively in a terminal to monitor host resources, adjust settings, or signal and renice processes. |  | `[{"at": "src/btop_cli.cpp:246", "has": "Usage:"}, {"at": "src/btop_input.cpp:224", "has": "if (key == \"q\")"}]` | src/btop_cli.cpp:246, src/btop_input.cpp:214 |  |  |  |  |
| Developer | attore | external |  |  | Contributor or maintainer compiling btop with Make or CMake, running GoogleTest unit tests, and pushing changes to GitHub. |  | `[{"at": "README.md:611", "has": "cmake -B build -G Ninja"}, {"at": "README.md:1292", "has": "ctest --test-dir <build>"}]` | README.md:508, README.md:1292, .github/workflows/ci.yml:5 |  |  |  |  |
| Terminal | dispositivo | external |  |  | Interactive POSIX TTY or terminal emulator providing raw stdin keystrokes, SGR mouse events, window size ioctls, SIGWINCH/SIGTSTP/SIGCONT signals, and alternate-screen ANSI/UTF-8 output. |  | `[{"at": "src/btop_tools.cpp:152", "has": "initialized = (bool)isatty(STDIN_FILENO);"}, {"at": "btop.desktop:15", "has": "Terminal=true"}]` | src/btop_tools.cpp:150, btop.desktop:15 |  |  |  |  |
| Host operating system and hardware | dispositivo | external |  |  | Monitored host kernel, CPUs, GPUs, sensors, batteries, memory, mounted disks, network interfaces, /proc and /sys pseudo-filesystems, and running OS processes controlled via kill() and setpriority(). |  | `[{"at": "src/linux/btop_collect.cpp:336", "has": "fs::path(\"/proc\")"}, {"at": "src/btop_menu.cpp:1176", "has": "if (kill(s_pid.value(), signalToSend) != 0)"}, {"at": "src/btop_shared.cpp:98", "has": "setpriority(PRIO_PROCESS, pid, priority)"}]` | src/linux/btop_collect.cpp:336, src/osx/btop_collect.cpp:254, src/freebsd/btop_collect.cpp:608, src/btop_menu.cpp:1176, src/btop_shared.cpp:98 |  |  |  |  |
| GPU vendor libraries | servizio o API | external |  |  | Optional vendor GPU management libraries (libnvidia-ml.so and librocm_smi64.so) probed at runtime on Linux for GPU utilization, VRAM, temperature, power, clock, and PCIe metrics. |  | `[{"at": "src/linux/btop_collect.cpp:1265", "has": "nvml_dl_handle = dlopen(l, RTLD_LAZY);"}, {"at": "src/linux/btop_collect.cpp:1578", "has": "rsmi_dl_handle = dlopen(l, RTLD_LAZY);"}]` | src/linux/btop_collect.cpp:1265, src/linux/btop_collect.cpp:1578, CMakeLists.txt:179 | provider | optional host NVIDIA NVML and AMD ROCm SMI telemetry libraries | runtime dynamic loading via dlopen/dlsym or optional static link for ROCm SMI |  |
| Github Actions | servizio o API | external |  |  | Executes cross-platform Make and CMake builds across Linux, macOS, and BSD VMs, verifies Snap package creation/review, and runs zizmor workflow security scans. |  | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": ".github/workflows/cmake.yml:1", "has": "name: CI (CMake)"}, {"at": ".github/workflows/zizmor.yml:28", "has": "zizmorcore/zizmor-action"}]` | .github/workflows/ci.yml:1, .github/workflows/cmake.yml:1, .github/workflows/test-snap-can-build.yml:1, .github/workflows/zizmor.yml:1 | provider | multi-OS CI build, Snap packaging check, and workflow security auditing | GitHub Actions workflows triggered on push, pull request, and manual dispatch | github.actions |
| GitHub | servizio o API | external |  |  | Hosts the btop repository, supplies GoogleTest v1.17.0 for CMake FetchContent, and serves musl-cross toolchain tarballs during Linux CI builds. |  | `[{"at": "tests/CMakeLists.txt:6", "has": "https://github.com/google/googletest.git"}, {"at": ".github/workflows/ci.yml:88", "has": "https://github.com/cross-tools/musl-cross/releases/download/"}]` | tests/CMakeLists.txt:6, .github/workflows/ci.yml:88, snap/snapcraft.yaml:45 | provider | repository host and build-time dependency and toolchain download source | Git fetch via CMake FetchContent and HTTPS release archive downloads | github |
| Renovate | servizio o API | external |  |  | Monitors pinned GitHub Actions and dependency versions according to .github/renovate.json5. |  | `[{"at": ".github/renovate.json5:2", "has": "https://docs.renovatebot.com/renovate-schema.json"}]` | .github/renovate.json5:2 | provider | automated dependency and GitHub Actions version updates | repository configuration file (.github/renovate.json5) | renovate |

## 4. Flows

### CLI inspection and argument parsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Terminal, CLI parser, Configuration and theme engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User | User invokes btop with CLI flags such as --help, --version, or --default-config |

**Effects**

| node | what |
| --- | --- |
| Terminal | Prints usage, version/build metadata, default btop.conf, or argument error to stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Terminal | btop CLI invocation and options | attiva | src/btop_cli.cpp:246 | Usage: |
| 2 | Terminal | CLI parser | argc and argv string span | chiama | src/main.cpp:11 | return btop_main( |
| 3 | CLI parser | Configuration and theme engine | request for serialized default config | chiama | src/btop_cli.cpp:204 | auto config = Config::current_config(); |
| 4 | Configuration and theme engine | CLI parser | default btop.conf key-value buffer | trasferisce | src/btop_config.cpp:881 | auto current_config() -> std::string |
| 5 | CLI parser | Terminal | help, version, build info, or default config text | scrive | src/btop_cli.cpp:238 | fmt::print("{}", buffer); |

### Startup initialization and theme loading

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, tecnico |
| nodes | CLI parser, Monitoring dashboard, Configuration and theme engine, Configuration file, Theme files, Diagnostic logger, Diagnostic log file, System telemetry collectors, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | CLI parser | Parsed CLI options start interactive btop_main initialization |

**Effects**

| node | what |
| --- | --- |
| Terminal | Alternate screen, raw input mode, mouse tracking, and initial box outlines active |
| Diagnostic log file | Startup diagnostics written to btop.log when logging is enabled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI parser | Monitoring dashboard | parsed Cli options struct | trasferisce | src/btop.cpp:847 | auto result = Cli::parse(args); |
| 2 | Configuration file | Configuration and theme engine | saved key-value settings from btop.conf | legge | src/btop_config.cpp:780 | std::ifstream cread(conf_file); |
| 3 | Monitoring dashboard | Configuration and theme engine | initial config load and theme selection | chiama | src/btop.cpp:934 | init_config(cli.low_color, cli.filter); |
| 4 | Theme files | Configuration and theme engine | discovered .theme file color definitions | legge | src/btop_theme.cpp:394 | std::ifstream themefile(filepath); |
| 5 | Configuration and theme engine | Monitoring dashboard | active config settings, presets, and ANSI color/gradient palette | trasferisce | src/btop_theme.cpp:468 | Term::fg = colors.at("main_fg"); |
| 6 | Monitoring dashboard | Diagnostic logger | log file path and configured log level | chiama | src/btop.cpp:873 | Logger::init(log_file.value()); |
| 7 | Diagnostic logger | Diagnostic log file | startup log header and diagnostics | scrive | src/btop_log.cpp:154 | file << buffer; |
| 8 | Monitoring dashboard | System telemetry collectors | platform probe and initial hardware snapshot | chiama | src/btop.cpp:1031 | Shared::init(); |
| 9 | System telemetry collectors | Monitoring dashboard | detected CPU cores, sensors, GPUs, and initial memory stats | trasferisce | src/linux/btop_collect.cpp:383 | Cpu::cpuName = Cpu::get_cpuName(); |
| 10 | Monitoring dashboard | Terminal | termios raw mode, alt screen, mouse mode, and initial box frames | scrive | src/btop_tools.cpp:169 | cout << alt_screen << hide_cursor |

### Periodic system telemetry collection and rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo, hardware |
| nodes | Monitoring dashboard, System telemetry collectors, Linux collector, macOS collector, BSD collectors, Host operating system and hardware, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Monitoring dashboard | Main loop triggers Runner::run("all") at the update_ms interval |

**Effects**

| node | what |
| --- | --- |
| Terminal | Synchronized ANSI/UTF-8 CPU, GPU, memory, disk, network, and process frames rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Monitoring dashboard | System telemetry collectors | collection trigger on secondary _runner thread | attiva | src/btop.cpp:1153 | Runner::run("all"); |
| 2 | System telemetry collectors | Linux collector | Linux build-time collector dispatch | chiama | CMakeLists.txt:78 | target_sources(libbtop PRIVATE src/linux/btop_collect.cpp) |
| 3 | System telemetry collectors | macOS collector | macOS build-time collector dispatch | chiama | CMakeLists.txt:70 | target_sources(libbtop PRIVATE src/osx/btop_collect.cpp src/osx/sensors.cpp src/osx/smc.cpp) |
| 4 | System telemetry collectors | BSD collectors | FreeBSD/OpenBSD/NetBSD build-time collector dispatch | chiama | CMakeLists.txt:72 | target_sources(libbtop PRIVATE src/freebsd/btop_collect.cpp) |
| 5 | Host operating system and hardware | Linux collector | CPU, sensors, battery, RAPL, drm/i915 PMU, meminfo, mounts, net, and /proc pid stats | legge | src/linux/btop_collect.cpp:1120 | cread.open(Shared::procPath / "stat"); |
| 6 | Host operating system and hardware | macOS collector | sysctl, Mach VM, IOKit/SMC/HID sensors, Apple Silicon IOReport GPU, and process stats | legge | src/osx/btop_collect.cpp:294 | IOReportCopyChannelsInGroup |
| 7 | Host operating system and hardware | BSD collectors | sysctl, libkvm processes, libdevstat/ZFS disks, envsys proplib sensors, and getifaddrs stats | legge | src/openbsd/btop_collect.cpp:1098 | kvm_openfiles |
| 8 | Linux collector | Monitoring dashboard | Linux cpu_info, gpu_info, mem_info, net_info, and proc_info snapshots | trasferisce | src/btop.cpp:538 | auto cpu = Cpu::collect(conf.no_update); |
| 9 | macOS collector | Monitoring dashboard | macOS resource and process metric snapshots | trasferisce | src/btop.cpp:592 | auto mem = Mem::collect(conf.no_update); |
| 10 | BSD collectors | Monitoring dashboard | BSD resource and process metric snapshots | trasferisce | src/btop.cpp:632 | auto proc = Proc::collect(conf.no_update); |
| 11 | Monitoring dashboard | Terminal | ANSI-styled boxes, braille/block/tty graphs, clock, and optional debug timing overlay | scrive | src/btop.cpp:721 | cout << (term_sync ? Term::sync_start : "") |

### Linux GPU vendor library telemetry

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, hardware |
| nodes | Linux collector, GPU vendor libraries, Monitoring dashboard, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Linux collector | Shared::init and Gpu::collect probe and poll NVIDIA NVML and AMD ROCm SMI libraries |

**Effects**

| node | what |
| --- | --- |
| Terminal | GPU utilization, VRAM, temperature, clock, power, and PCIe metrics drawn in GPU and CPU boxes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Linux collector | GPU vendor libraries | dlopen/dlsym symbol binding and NVML/ROCm SMI metric queries | chiama | src/linux/btop_collect.cpp:1265 | nvml_dl_handle = dlopen(l, RTLD_LAZY); |
| 2 | GPU vendor libraries | Linux collector | NVIDIA and AMD GPU utilization, VRAM, temperature, power, and PCIe telemetry | trasferisce | src/linux/btop_collect.cpp:1421 | result = nvmlDeviceGetUtilizationRates(devices[i], &utilization); |
| 3 | Linux collector | Monitoring dashboard | collected Gpu::gpu_info vector | trasferisce | src/btop.cpp:526 | gpus = Gpu::collect(conf.no_update); |
| 4 | Monitoring dashboard | Terminal | rendered GPU panel ANSI output | scrive | src/btop.cpp:577 | output += Gpu::draw(gpus_ref[gpu_panels[i]] |

### Interactive dashboard filtering and layout control

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Terminal, Monitoring dashboard, Configuration and theme engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | User presses dashboard keys (1-9, 0, p, f, /, e, u, F, i, d, b, n, z, +, -) or clicks/scrolls with mouse |

**Effects**

| node | what |
| --- | --- |
| Terminal | Updated box layout, preset, sort order, process tree/filter, or network/disk view redrawn |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Terminal | keyboard keystrokes and SGR mouse clicks or scroll wheel events | attiva | src/btop_input.cpp:113 | read(STDIN_FILENO, buf, sizeof(buf)) |
| 2 | Terminal | Monitoring dashboard | parsed key name or mouse hit-tested action | trasferisce | src/btop.cpp:1174 | else Input::process(Input::get()); |
| 3 | Monitoring dashboard | Configuration and theme engine | runtime toggle of shown_boxes, presets, proc_filter, proc_sorting, io_mode, or update_ms | chiama | src/btop_input.cpp:252 | Config::toggle_box(boxes.at(intKey)) |
| 4 | Configuration and theme engine | Monitoring dashboard | updated active box list, presets, filter, and sort state for layout calculation | trasferisce | src/btop_input.cpp:257 | Draw::calcSizes(); |
| 5 | Monitoring dashboard | Terminal | recalculated geometry and redrawn dashboard frame | scrive | src/btop_input.cpp:259 | Runner::run("all", false, true); |

### Process signaling and priority adjustment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Terminal, Monitoring dashboard, Process control dialogs, Host operating system and hardware |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | User selects a process and presses t (SIGTERM), k (SIGKILL), s (choose signal), or N (renice) |

**Effects**

| node | what |
| --- | --- |
| Host operating system and hardware | Target PID receives the chosen POSIX signal via kill() or new scheduling priority via setpriority() |
| Terminal | Confirmation dialog, signal picker, renice prompt, or errno error box displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Terminal | process signal or renice shortcut and confirmation keystrokes | attiva | src/btop_input.cpp:504 | else if (is_in(key, "t", kill_key) |
| 2 | Terminal | Monitoring dashboard | dispatched process action key | trasferisce | src/btop.cpp:1173 | if (Menu::active) Menu::process(Input::get()); |
| 3 | Monitoring dashboard | Process control dialogs | target PID and requested dialog (SignalSend, SignalChoose, or Renice) | attiva | src/btop_input.cpp:507 | Menu::show(Menu::Menus::SignalSend |
| 4 | Process control dialogs | Host operating system and hardware | POSIX kill(pid, signal) or setpriority(PRIO_PROCESS, pid, nice) | chiama | src/btop_menu.cpp:1176 | if (kill(s_pid.value(), signalToSend) != 0) |
| 5 | Process control dialogs | Terminal | signal confirmation, signal grid, renice input, or failure overlay | scrive | src/btop_menu.cpp:1171 | Global::overlay = messageBox(); |

### Menu navigation and interactive option persistence

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Terminal, Monitoring dashboard, Main menu, Options menu, Help menu, Configuration and theme engine, Theme files, Configuration file, Diagnostic logger, Diagnostic log file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | User opens Main menu (Esc/m), Options menu (F2/o), or Help menu (F1/?/h) |

**Effects**

| node | what |
| --- | --- |
| Configuration file | Updated preferences saved to btop.conf immediately on save_config_on_exit toggle or on exit |
| Diagnostic log file | Records log_level change notice in btop.log |
| Terminal | Active menu overlay and newly selected theme rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Terminal | menu open, category navigation, option edits, and selection keys | attiva | src/btop_input.cpp:227 | else if (is_in(key, "escape", "m")) |
| 2 | Terminal | Monitoring dashboard | menu shortcut event | trasferisce | src/btop.cpp:1173 | if (Menu::active) Menu::process(Input::get()); |
| 3 | Monitoring dashboard | Main menu | Main menu activation | attiva | src/btop_input.cpp:228 | Menu::show(Menu::Menus::Main); |
| 4 | Main menu | Options menu | switch to Options menu | attiva | src/btop_menu.cpp:1273 | currentMenu = Menus::Options; |
| 5 | Main menu | Help menu | switch to Help menu | attiva | src/btop_menu.cpp:1277 | currentMenu = Menus::Help; |
| 6 | Options menu | Configuration and theme engine | validated option changes, theme switch, and manual save trigger | chiama | src/btop_menu.cpp:1402 | Config::set(option, editor.text); |
| 7 | Theme files | Configuration and theme engine | reloaded .theme color values | legge | src/btop_menu.cpp:1735 | Theme::setTheme(); |
| 8 | Configuration and theme engine | Configuration file | serialized btop.conf key-value settings | scrive | src/btop_menu.cpp:1538 | Config::write(); |
| 9 | Options menu | Diagnostic logger | updated runtime log_level threshold | chiama | src/btop_menu.cpp:1584 | Logger::set_log_level(optList.at(i)); |
| 10 | Diagnostic logger | Diagnostic log file | INFO record of updated log level | scrive | src/btop_menu.cpp:1585 | Logger::info("Logger set to {}", optList.at(i)); |
| 11 | Options menu | Terminal | rendered categorized options overlay and warnings | scrive | src/btop_menu.cpp:1962 | Runner::run("overlay"); |
| 12 | Help menu | Terminal | rendered paginated keybindings help overlay | scrive | src/btop_menu.cpp:1798 | cjust("Key:", 20) |

### Configuration hot reload via shortcut or SIGUSR2

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, dati |
| nodes | User, Terminal, Monitoring dashboard, Configuration file, Theme files, Configuration and theme engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | User presses Ctrl+R or sends SIGUSR2 to reload btop.conf and themes without restarting |

**Effects**

| node | what |
| --- | --- |
| Terminal | Dashboard redrawn with reloaded configuration and theme palette |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Terminal | Ctrl+R keystroke or external SIGUSR2 signal | attiva | src/btop_input.cpp:285 | else if (is_in(key, "ctrl_r")) |
| 2 | Terminal | Monitoring dashboard | SIGUSR2 sets Global::reload_conf flag | attiva | src/btop.cpp:318 | Global::reload_conf = true; |
| 3 | Configuration file | Configuration and theme engine | updated btop.conf contents from disk | legge | src/btop.cpp:1126 | init_config(cli.low_color, cli.filter); |
| 4 | Theme files | Configuration and theme engine | re-scanned and reloaded .theme files | legge | src/btop.cpp:1127 | Theme::updateThemes(); |
| 5 | Monitoring dashboard | Configuration and theme engine | unlock and re-initialize config and theme caches | chiama | src/btop.cpp:1128 | Theme::setTheme(); |
| 6 | Configuration and theme engine | Monitoring dashboard | refreshed settings and regenerated ANSI theme palette | trasferisce | src/btop_theme.cpp:468 | Term::fg = colors.at("main_fg"); |
| 7 | Monitoring dashboard | Terminal | forced full resize and redraw output | scrive | src/btop.cpp:1142 | else Runner::run("all", true, true); |

### Terminal resize, suspend, clean shutdown, and log rotation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Terminal, Monitoring dashboard, Configuration and theme engine, Configuration file, GPU vendor libraries, Diagnostic logger, Diagnostic log file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Terminal | OS delivers SIGWINCH, SIGTSTP, SIGCONT, SIGINT, or crash signal, or user quits with q |

**Effects**

| node | what |
| --- | --- |
| Terminal | Resized layout or restored normal screen, cursor, and original termios settings |
| Configuration file | Pending setting changes flushed to btop.conf on clean exit |
| GPU vendor libraries | NVML and ROCm SMI handles shut down cleanly on exit |
| Diagnostic log file | Rotated (>1 MiB -> .1) and appended runtime/exit log entries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal | Monitoring dashboard | POSIX SIGWINCH, SIGTSTP, SIGCONT, SIGINT, or crash signal | attiva | src/btop.cpp:290 | static void _signal_handler(const int sig) |
| 2 | Monitoring dashboard | GPU vendor libraries | NVML and ROCm SMI shutdown calls on exit | chiama | src/btop.cpp:229 | Gpu::Nvml::shutdown(); |
| 3 | Monitoring dashboard | Configuration and theme engine | save_config_on_exit flush request | chiama | src/btop.cpp:239 | Config::write(); |
| 4 | Configuration and theme engine | Configuration file | updated btop.conf written under dropped privileges | scrive | src/btop_config.cpp:847 | cwrite << current_config(); |
| 5 | Monitoring dashboard | Diagnostic logger | runtime summary and error/warning diagnostic messages | chiama | src/btop.cpp:252 | Logger::info("Quitting! Runtime: {}" |
| 6 | Diagnostic logger | Diagnostic log file | size-checked rotation (.1) and appended UTC log entries | scrive | src/btop_log.cpp:57 | fs::rename(path, old_path, errc); |
| 7 | Monitoring dashboard | Terminal | resize warning/redraw or Term::restore() normal-screen reset | scrive | src/btop.cpp:244 | Term::restore(); |

### GoogleTest unit test build and execution

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build and packaging, GitHub, Unit test suite, Monitoring dashboard, Configuration and theme engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | Developer runs CMake configure/build (with BUILD_TESTING=ON) and ctest --test-dir build |

**Effects**

| node | what |
| --- | --- |
| Unit test suite | Executes cpu_names and tools GoogleTest cases against libbtop |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build and packaging | cmake configure, build, and ctest commands | attiva | README.md:1292 | ctest --test-dir <build> |
| 2 | Build and packaging | GitHub | FetchContent git fetch of googletest v1.17.0 when GTest is not installed | chiama | tests/CMakeLists.txt:4 | FetchContent_Declare( |
| 3 | GitHub | Build and packaging | GoogleTest v1.17.0 sources and GTest::gtest_main target | trasferisce | tests/CMakeLists.txt:10 | FetchContent_MakeAvailable(googletest) |
| 4 | Build and packaging | Unit test suite | compiled btop_test binary and discovered GoogleTest cases | attiva | tests/CMakeLists.txt:20 | gtest_discover_tests(btop_test) |
| 5 | Unit test suite | Monitoring dashboard | calls Cpu::trim_name, Tools::ssplit, and Tools::floating_humanizer | chiama | tests/cpu_names.cpp:8 | Cpu::trim_name( |
| 6 | Unit test suite | Configuration and theme engine | sets base_10_sizes and base_10_bitrate during parameterized humanizer tests | chiama | tests/tools.cpp:57 | Config::set("base_10_sizes", test.base10_sizes); |
| 7 | Configuration and theme engine | Monitoring dashboard | base_10_sizes and base_10_bitrate settings read by Tools::floating_humanizer | trasferisce | src/btop_tools.cpp:423 | bool mega = Config::getB("base_10_sizes"); |
| 8 | Monitoring dashboard | Unit test suite | trimmed CPU names, split vectors, and humanized size strings verified by EXPECT_EQ | trasferisce | tests/tools.cpp:69 | EXPECT_EQ(actual, test.expected); |

### Multi-OS CI compilation, Snap verification, and security audit

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, Repository automation, Build and packaging, Renovate |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Developer | Push to main, pull request, or workflow_dispatch event on GitHub |
| orario | Renovate | Scheduled Renovate check against .github/renovate.json5 |

**Effects**

| node | what |
| --- | --- |
| Github Actions | Uploads compiled btop artifacts, validates Snap build/review, and uploads zizmor SARIF security findings |
| Repository automation | Path-filtered CI matrix and automated dependency update PRs maintained |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | Git push or pull request | attiva | .github/workflows/ci.yml:6 | push: |
| 2 | GitHub | Github Actions | workflow trigger for ci.yml, cmake.yml, test-snap-can-build.yml, and zizmor.yml | attiva | .github/workflows/cmake.yml:5 | on: |
| 3 | Github Actions | Repository automation | path-filter evaluation and zizmor workflow audit | chiama | .github/workflows/ci.yml:41 | filters: .github/filters.yml |
| 4 | Github Actions | GitHub | HTTPS download of musl-cross toolchain release archives and SHA-256 checksums | chiama | .github/workflows/ci.yml:88 | https://github.com/cross-tools/musl-cross/releases/download/ |
| 5 | Repository automation | Build and packaging | invokes make, gmake, cmake/ninja, and snapcraft builds across Linux, macOS, and BSD targets | attiva | .github/workflows/cmake.yml:96 | run: cmake --build build --verbose |
| 6 | Build and packaging | Github Actions | compiled bin/btop artifacts uploaded via actions/upload-artifact | trasferisce | .github/workflows/ci.yml:97 | actions/upload-artifact |
| 7 | Repository automation | Renovate | Renovate preset configuration (.github/renovate.json5) | legge | .github/renovate.json5:3 | extends: ["config:recommended"] |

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
| cmake-project | . | CMakeLists.txt |
| make-project | . | Makefile |
| cmake-target | src/linux/intel_gpu_top | src/linux/intel_gpu_top/CMakeLists.txt |
| cmake-target | tests | tests/CMakeLists.txt |
| snapcraft-package | snap | snap/snapcraft.yaml |

## 6. Modules

| name | root | tool | manifest | lockfile | build_tools | targets | languages | toolchains | technologies | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| btop | . | cmake | CMakeLists.txt |  | `[{"tool": "cmake", "manifest": "CMakeLists.txt", "targets": ["libbtop", "btop", "generate_manpage"], "declared_in": ["CMakeLists.txt:13", "CMakeLists.txt:47", "CMakeLists.txt:48", "CMakeLists.txt:263"]}, {"tool": "make", "manifest": "Makefile", "targets": ["btop", "btop.1", "config.h", "rocm_smi"], "declared_in": ["Makefile:288", "Makefile:335", "Makefile:343", "Makefile:431", "Makefile:454"]}, {"tool": "snapcraft", "manifest": "snap/snapcraft.yaml", "targets": ["btop"], "declared_in": ["snap/snapcraft.yaml:1", "snap/snapcraft.yaml:44"]}]` | libbtop, btop, generate_manpage, btop.1, config.h, rocm_smi | cpp, cmake, makefile, yaml, json5 | `[{"tool": "cmake", "version": "3.25", "declared_in": "CMakeLists.txt:6"}, {"tool": "c++", "version": "23", "declared_in": "CMakeLists.txt:25"}, {"tool": "c++", "version": "23", "declared_in": "Makefile:235"}, {"tool": "gcc", "version": "14, 16 (CI matrix)", "declared_in": ".github/workflows/cmake.yml:54"}, {"tool": "clang", "version": "21, 23 (CI matrix)", "declared_in": ".github/workflows/cmake.yml:60"}, {"tool": "gcc", "version": "16 (macOS / FreeBSD CI)", "declared_in": ".github/workflows/ci.yml:145"}, {"tool": "llvm", "version": "23 (FreeBSD CI)", "declared_in": ".github/workflows/ci.yml:166"}, {"tool": "gcc", "version": "14 (NetBSD CI / Snapcraft)", "declared_in": "snap/snapcraft.yaml:50"}, {"tool": "ninja", "version": null, "declared_in": ".github/workflows/cmake.yml:18"}, {"tool": "make", "version": null, "declared_in": "Makefile:1"}, {"tool": "mold", "version": null, "declared_in": ".github/workflows/cmake.yml:69"}, {"tool": "lowdown", "version": null, "declared_in": "CMakeLists.txt:253"}, {"tool": "node", "version": "20.x", "declared_in": ".github/workflows/test-snap-can-build.yml:43"}]` | cpp23, cmake, gnu-make, ninja, gcc, clang, mold, lld, pthreads, fmt, widecharwidth, termios, ansi-tui, procfs, sysfs, nvml, rocm-smi, iokit, ioreport, corefoundation, libkvm, libdevstat, libelf, proplib, lowdown, snapcraft, github-actions, zizmor, renovate |  |
| igt | src/linux/intel_gpu_top | cmake | src/linux/intel_gpu_top/CMakeLists.txt |  |  | igt | c, cmake | `[{"tool": "cmake", "version": "3.25", "declared_in": "CMakeLists.txt:6"}, {"tool": "c", "version": null, "declared_in": "src/linux/intel_gpu_top/CMakeLists.txt:1"}]` | c, cmake, gnu-make, linux-perf, drm-i915, sysfs, igt-gpu-tools |  |
| btop_test | tests | cmake | tests/CMakeLists.txt |  |  | libbtop_test, btop_test | cpp, cmake | `[{"tool": "cmake", "version": "3.25", "declared_in": "CMakeLists.txt:6"}, {"tool": "c++", "version": "23", "declared_in": "CMakeLists.txt:25"}]` | cpp23, cmake, ctest, googletest | `{"command": "ctest --test-dir <build>", "declared_in": "README.md:1292", "runner": "ctest", "source": "project"}` |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| add_subdirectory and $<TARGET_OBJECTS:igt> linked into libbtop on Linux when BTOP_GPU is ON (and compiled via Makefile:255 on linux x86_64 non-static builds) | btop | igt | CMakeLists.txt:80 |
| add_subdirectory(tests) when BUILD_TESTING is ON; libbtop_test links libbtop and includes src/ | btop_test | btop | tests/CMakeLists.txt:14 |

## 8. External services and projects

| type | declared_in | registry | used_by |
| --- | --- | --- | --- |
| servizio o API | .github/workflows/ci.yml:1, .github/workflows/cmake.yml:1, .github/workflows/test-snap-can-build.yml:1, .github/workflows/zizmor.yml:1 | github.actions | .github/workflows/ci.yml, .github/workflows/cmake.yml, .github/workflows/test-snap-can-build.yml, .github/workflows/zizmor.yml |
| servizio o API | tests/CMakeLists.txt:6, .github/workflows/ci.yml:88, snap/snapcraft.yaml:45 | github | tests/CMakeLists.txt, .github/workflows/ci.yml, snap/snapcraft.yaml |
| servizio o API | .github/renovate.json5:2 | renovate | .github/renovate.json5 |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| btop | src/main.cpp::main | src/main.cpp:10 | Executable entry point converting argv into std::vector<std::string_view> and delegating to btop_main() |
| btop | src/btop.cpp::btop_main | src/btop.cpp:827 | Core application entry point handling SUID privilege drop, CLI option parsing, XDG config/log/theme setup, UTF-8 locale checks, Term::init, Shared::init, POSIX signal installation, Runner thread launch, and main input/redraw loop |

### thread

| module | symbol | at | how |
| --- | --- | --- | --- |
| btop | src/btop.cpp::_runner | src/btop.cpp:455 | Secondary POSIX thread spawned by pthread_create at src/btop.cpp:1067 executing periodic telemetry collection and ANSI/UTF-8 box drawing under Runner::do_work binary semaphore and SUID gain_priv guard |

### signal

| module | symbol | at | how |
| --- | --- | --- | --- |
| btop | src/btop.cpp::_signal_handler | src/btop.cpp:290 | POSIX signal handler registered at src/btop.cpp:1049-1054 for SIGINT (quit), SIGTSTP (suspend), SIGCONT (resume), SIGWINCH (resize), SIGUSR1 (input poll interrupt), and SIGUSR2 (config hot-reload) |
| btop | src/btop.cpp::_crash_handler | src/btop.cpp:280 | Fatal signal handler registered at src/btop.cpp:1056-1060 for SIGSEGV, SIGABRT, SIGTRAP, SIGBUS, and SIGILL to restore terminal state before re-raising |
| btop | src/btop.cpp::_exit_handler | src/btop.cpp:276 | std::atexit cleanup hook registered at src/btop.cpp:1048 calling clean_quit(-1) |

### test

| name | module | at | symbol | runner | how |
| --- | --- | --- | --- | --- | --- |
| cpu_names (amd, intel) | btop_test | tests/CMakeLists.txt:20 | tests/cpu_names.cpp::cpu_names | ctest | GoogleTest suite in tests/cpu_names.cpp:7-35 testing Cpu::trim_name against AMD and Intel CPU brand strings, registered via gtest_discover_tests(btop_test) |
| tools.string_split and FloatingHumanizerTest (Branches, Rounding) | btop_test | tests/CMakeLists.txt:20 | tests/tools.cpp::FloatingHumanizerTest | ctest | GoogleTest unit and parameterized tests in tests/tools.cpp:12-176 verifying Tools::ssplit and Tools::floating_humanizer across binary/decimal units and rounding boundaries |

### workflow

| name | module | at | triggers | how |
| --- | --- | --- | --- | --- |
| CI |  | .github/workflows/ci.yml:1 | push, pull_request | GNU Make CI building 22 Linux musl cross-compile targets, Alpine Linux GPU, macOS 26 (gcc@16), FreeBSD 15.1 (llvm 23, gcc 16), OpenBSD 7.9, and NetBSD 11.0 (gcc14) |
| CI (CMake) |  | .github/workflows/cmake.yml:1 | push, pull_request | CMake + Ninja CI across Linux (gcc 14/16, clang 21/23 with mold), macOS 26 (Homebrew llvm/lld), FreeBSD 15.1, OpenBSD 7.9, and NetBSD 11.0 with -DBUILD_TESTING=OFF |
| Test snap can be built on x86_64 |  | .github/workflows/test-snap-can-build.yml:1 | workflow_dispatch, push, pull_request | Builds and reviews the strict-confined Snap package from snap/snapcraft.yaml via snapcore/action-build and diddlesnaps/snapcraft-review-action |
| GitHub Actions Security Analysis with zizmor |  | .github/workflows/zizmor.yml:1 | push, pull_request | Runs zizmorcore/zizmor-action to audit GitHub Actions workflow security and upload SARIF results |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| github | fetches googletest v1.17.0 via CMake FetchContent from https://github.com/google/googletest.git when system GTest is absent | tests/CMakeLists.txt:4 |
| github | downloads musl-cross cross-compilation toolchain tarballs and SHA-256 checksums from github.com/cross-tools/musl-cross releases | .github/workflows/ci.yml:88 |
| github.actions | runs actions/checkout, dorny/paths-filter, vmactions/{freebsd,openbsd,netbsd}-vm, and actions/upload-artifact | .github/workflows/ci.yml:33 |
| github.actions | runs actions/checkout, dorny/paths-filter, rui314/setup-mold, apt.llvm.org install script, and vmactions/{freebsd,openbsd,netbsd}-vm | .github/workflows/cmake.yml:77 |
| github.actions | builds and audits the Snap package via snapcore/action-build and diddlesnaps/snapcraft-review-action | .github/workflows/test-snap-can-build.yml:50 |
| github.actions | executes zizmorcore/zizmor-action security analysis and SARIF upload | .github/workflows/zizmor.yml:28 |
| renovate | configures Renovate dependency update automation with config:recommended | .github/renovate.json5:3 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| files/btop-conf | user INI-like key-value configuration file ($XDG_CONFIG_HOME/btop/btop.conf, $HOME/.config/btop/btop.conf, or --config <file>) | src/btop.cpp:869, src/btop_config.cpp:407, src/btop_config.cpp:768, src/btop_config.cpp:840 | filesystem | src/btop_config.cpp::write | src/btop_config.cpp::load |
| files/themes | color palette .theme files in bundled themes/ (49 files), system share/btop/themes, user $XDG_CONFIG_HOME/btop/themes, and --themes-dir | themes/dracula.theme, src/btop.cpp:876, src/btop.cpp:914, src/btop_theme.cpp:389, src/btop_theme.cpp:429 | filesystem |  | src/btop_theme.cpp::updateThemes, src/btop_theme.cpp::loadFile |
| files/btop-log | diagnostic log file ($XDG_STATE_HOME/btop.log or $HOME/.local/state/btop.log) with single-file rotation to btop.log.1 above 1 MiB | src/btop_config.cpp:877, src/btop_log.cpp:48, src/btop_log.cpp:150 | filesystem | src/btop_log.cpp::log_write, src/btop_log.cpp::rotate_log_file |  |
| files/kernel-and-system | host OS pseudo-filesystems and system files read by collectors (/proc/*, /sys/class/hwmon, /sys/class/power_supply, /sys/class/powercap, /sys/class/drm, /sys/class/net, /sys/block, /sys/fs/cgroup, /sys/devices/*, /etc/fstab, /etc/mtab, /etc/passwd, /dev/tty, container markers) | src/linux/btop_collect.cpp:336, src/linux/btop_collect.cpp:497, src/linux/btop_collect.cpp:2469, src/linux/btop_collect.cpp:2981, src/btop_shared.cpp:340, src/btop_tools.cpp:98, src/linux/intel_gpu_top/intel_name_lookup_shim.c:34, src/linux/intel_gpu_top/igt_perf.c:118 | filesystem |  | src/linux/btop_collect.cpp::init, src/linux/btop_collect.cpp::collect, src/btop_shared.cpp::detect_container, src/btop_tools.cpp::refresh, src/linux/intel_gpu_top/intel_name_lookup_shim.c::find_intel_gpu_dir, src/linux/intel_gpu_top/intel_gpu_top.c::pmu_parse |
| files/generated-build-artifacts | build-time generated config.h (from src/config.h.in) and optional btop.1 manpage (from manpage.md via lowdown) | src/config.h.in:1, CMakeLists.txt:98, CMakeLists.txt:258, Makefile:337, Makefile:343 | filesystem |  | src/btop_cli.cpp:23 |

## 13. Configuration

| kind | declared_in | key | value | reads |
| --- | --- | --- | --- | --- |
| CMake build option | CMakeLists.txt:31 | BTOP_STATIC | no | CMakeLists.txt:42, CMakeLists.txt:191, CMakeLists.txt:196, CMakeLists.txt:225, CMakeLists.txt:233 |
| CMake build option | CMakeLists.txt:32 | BTOP_GPU | yes | CMakeLists.txt:33, CMakeLists.txt:79, CMakeLists.txt:164, CMakeLists.txt:205 |
| CMake dependent build option | CMakeLists.txt:33 | BTOP_RSMI_STATIC | no | CMakeLists.txt:167 |
| CMake build option (ON for Release/RelWithDebInfo) | CMakeLists.txt:37, CMakeLists.txt:39 | BTOP_LTO |  | CMakeLists.txt:63, src/linux/intel_gpu_top/CMakeLists.txt:10 |
| CMake CTest option | CMakeLists.txt:276 | BUILD_TESTING | yes | CMakeLists.txt:277, .github/workflows/cmake.yml:93 |
| Makefile build variable | Makefile:97, Makefile:133, .github/workflows/ci.yml:16, snap/snapcraft.yaml:52 | STATIC |  | Makefile:97, Makefile:133, Makefile:169, Makefile:217 |
| Makefile variable and preprocessor macro | Makefile:98, Makefile:103, Makefile:110, CMakeLists.txt:165, CMakeLists.txt:206 | GPU_SUPPORT |  | src/btop.cpp:144, src/linux/btop_collect.cpp:59, src/osx/btop_collect.cpp:74 |
| Makefile variable and preprocessor macro | Makefile:422, Makefile:446, CMakeLists.txt:183 | RSMI_STATIC |  | src/linux/btop_collect.cpp:46, src/linux/btop_collect.cpp:236, src/linux/btop_collect.cpp:1565 |
| compile-time preprocessor macro | CMakeLists.txt:197, Makefile:141 | STATIC_BUILD |  | src/linux/btop_collect.cpp:50, src/linux/btop_collect.cpp:3384 |
| compile-time preprocessor macro | Makefile:124, src/btop_tools.hpp:22 | BTOP_DEBUG |  | src/btop_tools.hpp:43, src/btop_tools.hpp:334, src/btop_tools.hpp:355 |
| compile-time Snap confinement macro | snap/snapcraft.yaml:53 | SNAPPED |  | src/linux/btop_collect.cpp:2474, src/linux/btop_collect.cpp:2526, src/linux/btop_collect.cpp:2644, src/linux/btop_collect.cpp:2659 |
| compile-time vendored fmt macro | CMakeLists.txt:151, Makefile:238 | FMT_HEADER_ONLY |  | include/fmt/base.h:2991, include/fmt/format.h:1173, include/fmt/format.h:4373 |
| compile-time large-file macro | CMakeLists.txt:152, Makefile:238 | _FILE_OFFSET_BITS | 64 |  |
| runtime environment variable | src/btop_config.cpp:411 | XDG_CONFIG_HOME |  | src/btop_config.cpp:411 |
| runtime environment variable | src/btop_config.cpp:855 | XDG_STATE_HOME |  | src/btop_config.cpp:855 |
| runtime environment variable | src/btop_config.cpp:415 | HOME |  | src/btop_config.cpp:415, src/btop_config.cpp:859 |
| runtime locale environment variable | src/btop.cpp:944, snap/snapcraft.yaml:31 | LANG |  | src/btop.cpp:945 |
| runtime locale environment variable | src/btop.cpp:944, snap/snapcraft.yaml:30 | LC_ALL |  | src/btop.cpp:945 |
| runtime locale environment variable | src/btop.cpp:944 | LC_CTYPE |  | src/btop.cpp:945 |
| runtime environment variable | src/btop_tools.cpp:645 | LOGNAME |  | src/btop_tools.cpp:645 |
| runtime environment variable | src/btop_tools.cpp:646 | USER |  | src/btop_tools.cpp:646 |
| runtime environment variable (BSD/macOS) | src/freebsd/btop_collect.cpp:600 | BTOP_SNAPPED |  | src/freebsd/btop_collect.cpp:600, src/netbsd/btop_collect.cpp:708, src/openbsd/btop_collect.cpp:593, src/osx/btop_collect.cpp:1247 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | also_in | configured_in | needs | in_daodan | before | targets | note | from_docs | runner | scope | evidence | interactive | surface | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| builds | btop |  | . | make | ci | dichiarato | .github/workflows/ci.yml:95 | run: make | Builds static stripped btop binaries via GNU Make in CI across 22 Linux musl cross-compilation toolchains and on macOS with gcc@16. | .github/workflows/ci.yml:150 | Makefile:288 | `{"env": [{"name": "STATIC", "at": ".github/workflows/ci.yml:16"}, {"name": "STRIP", "at": ".github/workflows/ci.yml:17"}, {"name": "VERBOSE", "at": ".github/workflows/ci.yml:18"}, {"name": "CXX", "at": ".github/workflows/ci.yml:77"}], "tools": [{"name": "make", "at": ".github/workflows/ci.yml:95"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | btop |  | . | apk, add, --update, --no-cache, g++, linux-headers, make, mold | ci | dichiarato | .github/workflows/ci.yml:120 | apk add --update --no-cache g++ linux-headers make mold | Installs g++, Linux kernel headers, GNU Make, and the mold linker in the Alpine CI container before building Linux GPU support. |  |  | `{"tools": [{"name": "apk", "at": ".github/workflows/ci.yml:120"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | btop |  | . | make, GPU_SUPPORT=true | ci | dichiarato | .github/workflows/ci.yml:123 | make GPU_SUPPORT=true | Builds a dynamic Linux btop binary with GPU support (NVML, ROCm SMI, AMD sysfs, and Intel i915 PMU) on Alpine using GNU Make and mold. |  | Makefile:109 | `{"env": [{"name": "CXX", "at": ".github/workflows/ci.yml:110"}, {"name": "LDFLAGS", "at": ".github/workflows/ci.yml:111"}, {"name": "STATIC", "at": ".github/workflows/ci.yml:112"}, {"name": "STRIP", "at": ".github/workflows/ci.yml:17"}, {"name": "VERBOSE", "at": ".github/workflows/ci.yml:18"}], "tools": [{"name": "make", "at": ".github/workflows/ci.yml:123"}, {"name": "g++", "at": ".github/workflows/ci.yml:120"}, {"name": "mold", "at": ".github/workflows/ci.yml:120"}]}` | not measured | `[{"root": ".", "argv": ["apk", "add", "--update", "--no-cache", "g++", "linux-headers", "make", "mold"], "declared_in": ".github/workflows/ci.yml:120"}]` |  |  |  |  |  |  |  |  |  |
| builds | btop |  | . | gmake | ci | dichiarato | .github/workflows/ci.yml:195 | gmake | Builds btop using GNU Make (gmake) inside FreeBSD, OpenBSD, and NetBSD CI VMs. | .github/workflows/ci.yml:222, .github/workflows/ci.yml:251 | Makefile:288 | `{"env": [{"name": "STATIC", "at": ".github/workflows/ci.yml:16"}, {"name": "STRIP", "at": ".github/workflows/ci.yml:17"}, {"name": "CXX", "at": ".github/workflows/ci.yml:189"}, {"name": "LDFLAGS", "at": ".github/workflows/ci.yml:190"}], "tools": [{"name": "gmake", "at": ".github/workflows/ci.yml:195"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | btop |  | . | cmake, -B, build, -DBUILD_TESTING=OFF | ci | dichiarato | .github/workflows/cmake.yml:93 | cmake -B build -DBUILD_TESTING=OFF | Configures the out-of-source CMake Debug build with Ninja and unit testing disabled across Linux, macOS, and BSD CI jobs. | .github/workflows/cmake.yml:118, .github/workflows/cmake.yml:143, .github/workflows/cmake.yml:166, .github/workflows/cmake.yml:192 | CMakeLists.txt:6 | `{"env": [{"name": "CMAKE_BUILD_TYPE", "at": ".github/workflows/cmake.yml:16"}, {"name": "CMAKE_COLOR_DIAGNOSTICS", "at": ".github/workflows/cmake.yml:17"}, {"name": "CMAKE_GENERATOR", "at": ".github/workflows/cmake.yml:18"}, {"name": "CC", "at": ".github/workflows/cmake.yml:67"}, {"name": "CXX", "at": ".github/workflows/cmake.yml:68"}, {"name": "LDFLAGS", "at": ".github/workflows/cmake.yml:69"}], "tools": [{"name": "cmake", "at": ".github/workflows/cmake.yml:93"}, {"name": "ninja", "at": ".github/workflows/cmake.yml:18"}, {"name": "mold", "at": ".github/workflows/cmake.yml:77"}]}` | not measured |  | btop, igt |  |  |  |  |  |  |  |  |
| builds | btop |  | . | cmake, --build, build, --verbose | ci | dichiarato | .github/workflows/cmake.yml:96 | cmake --build build --verbose | Compiles libbtop, igt (on Linux), and the btop executable with verbose Ninja output in CI. | .github/workflows/cmake.yml:121, .github/workflows/cmake.yml:144, .github/workflows/cmake.yml:167, .github/workflows/cmake.yml:193 |  | `{"tools": [{"name": "cmake", "at": ".github/workflows/cmake.yml:96"}, {"name": "ninja", "at": ".github/workflows/cmake.yml:18"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-B", "build", "-DBUILD_TESTING=OFF"], "declared_in": ".github/workflows/cmake.yml:93"}]` |  |  |  |  |  |  |  |  |  |
| builds | btop |  | . | make, all | project | dichiarato | Makefile:288 | all: \| info rocm_smi info-quiet directories btop.1 config.h btop | Default Makefile target that generates obj/config.h, optionally builds btop.1 via lowdown and static ROCm SMI, and compiles bin/btop. |  |  | `{"tools": [{"name": "make", "at": "Makefile:1"}, {"name": "sed", "at": "Makefile:340"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | btop |  | . | make, config.h | project | dichiarato | Makefile:335 | config.h: $(BUILDDIR)/config.h | Generates obj/config.h from src/config.h.in by substituting git commit, configure command, compiler, and compiler version. |  |  | `{"files": [{"name": "src/config.h.in", "at": "Makefile:337"}], "tools": [{"name": "make", "at": "Makefile:1"}, {"name": "sed", "at": "Makefile:340"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | btop |  | . | make, btop | project | dichiarato | Makefile:454 | btop: $(OBJECTS) \| rocm_smi directories | Compiles all C++23 (and on Linux x86_64 GPU, Intel i915 C) object files and links bin/btop. |  |  | `{"tools": [{"name": "make", "at": "Makefile:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | btop |  | . | make, btop.1 | project | dichiarato | Makefile:343 | btop.1: manpage.md \| directories | Renders the Unix manpage btop.1 from manpage.md using lowdown when available. |  |  | `{"files": [{"name": "manpage.md", "at": "Makefile:343"}], "tools": [{"name": "make", "at": "Makefile:1"}, {"name": "lowdown", "at": "Makefile:346"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | btop |  | . | make, rocm_smi | project | dichiarato | Makefile:431 | rocm_smi: | Optionally configures and builds librocm_smi64.a from an external lib/rocm_smi_lib checkout when GPU_SUPPORT=true and RSMI_STATIC=true. |  |  | `{"env": [{"name": "GPU_SUPPORT", "at": "Makefile:422"}, {"name": "RSMI_STATIC", "at": "Makefile:422"}, {"name": "ROCM_DIR", "at": "Makefile:423"}], "tools": [{"name": "make", "at": "Makefile:1"}, {"name": "cmake", "at": "Makefile:434"}]}` | not measured |  |  | Requires manually cloning https://github.com/rocm/rocm_smi_lib into lib/rocm_smi_lib first (README.md:483). |  |  |  |  |  |  |  |
| builds | btop |  | . | make, GPU_SUPPORT=false | project | dichiarato | README.md:468 | make GPU_SUPPORT=false | Builds btop with GNU Make while disabling Linux/macOS GPU monitoring support. |  | Makefile:105 | `{"tools": [{"name": "make", "at": "Makefile:1"}]}` | not measured |  |  |  | yes |  |  |  |  |  |  |
| prepares | btop |  | . | cmake, -B, build, -G, Ninja | project | dichiarato | README.md:611 | cmake -B build -G Ninja | Configures an out-of-source CMake + Ninja build including libbtop, btop, igt (on Linux), and btop_test (BUILD_TESTING defaults to ON). | README.md:777, README.md:934, README.md:1251 | CMakeLists.txt:6 | `{"tools": [{"name": "cmake", "at": "CMakeLists.txt:6"}, {"name": "ninja", "at": "README.md:611"}]}` | not measured |  | btop, igt, btop_test | Fetches googletest v1.17.0 from GitHub via FetchContent unless GTest is installed locally or -DBUILD_TESTING=OFF is passed. | yes |  |  |  |  |  |  |
| builds | btop |  | . | cmake, --build, build | project | dichiarato | README.md:613 | cmake --build build | Compiles the configured CMake targets (libbtop, igt on Linux, btop, generate_manpage if lowdown exists, and btop_test if BUILD_TESTING=ON). | README.md:779, README.md:936, README.md:1097, README.md:1253 | CMakeLists.txt:47 | `{"tools": [{"name": "cmake", "at": "CMakeLists.txt:6"}, {"name": "ninja", "at": "README.md:611"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-B", "build", "-G", "Ninja"], "declared_in": "README.md:611"}]` |  |  | yes |  |  |  |  |  |  |
| tests | btop_test |  | . | ctest, --test-dir, <build> | project | dichiarato | README.md:1292 | ctest --test-dir <build> | Runs the GoogleTest unit test suite (cpu_names and tools) discovered by CTest in the CMake build directory. |  | tests/CMakeLists.txt:20 | `{"tools": [{"name": "ctest", "at": "README.md:1292"}, {"name": "cmake", "at": "CMakeLists.txt:276"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-B", "build", "-G", "Ninja"], "declared_in": "README.md:611"}, {"root": ".", "argv": ["cmake", "--build", "build"], "declared_in": "README.md:613"}]` |  | Replace <build> with the CMake build directory (for example, build). | yes | ctest | unit |  |  |  |  |
| tests | btop_test |  | . | ctest, --test-dir, build, --output-on-failure | convention | dichiarato | tests/CMakeLists.txt:20 | gtest_discover_tests(btop_test) | Runs CTest on the built GoogleTest target btop_test printing failure diagnostics on error. |  |  | `{"tools": [{"name": "ctest", "at": "CMakeLists.txt:276"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-B", "build", "-G", "Ninja"], "declared_in": "README.md:611"}, {"root": ".", "argv": ["cmake", "--build", "build"], "declared_in": "README.md:613"}]` |  |  |  | ctest | unit | tests/cpu_names.cpp:7, tests/tools.cpp:12 |  |  |  |
| starts | btop | Resource monitor | . | btop | project | dichiarato | btop.desktop:14 | Exec=btop | Starts the installed btop interactive terminal resource monitor TUI. | manpage.md:11 |  | `{"env": [{"name": "LANG", "at": "src/btop.cpp:944"}]}` | not measured |  |  | Requires an interactive TTY and a UTF-8 locale in LANG/LC_ALL/LC_CTYPE (or passing --force-utf on Linux/BSD). |  |  |  |  | yes | tui |  |
| starts | btop | Resource monitor | . | usr/local/bin/btop | project | dichiarato | snap/snapcraft.yaml:28 | command: usr/local/bin/btop | Starts btop inside its Snapcraft strict-confinement package with C.UTF-8 locale. |  |  | `{"env": [{"name": "LC_ALL", "at": "snap/snapcraft.yaml:30"}, {"name": "LANG", "at": "snap/snapcraft.yaml:31"}]}` | not measured |  |  |  |  |  |  |  | yes | tui | `{"LC_ALL": "C.UTF-8", "LANG": "C.UTF-8"}` |
| debug | btop | Resource monitor | . | btop, --debug | project | dichiarato | src/btop_cli.cpp:253 | -d, --debug | Starts the btop TUI in debug mode, forcing DEBUG log level and rendering the on-screen collect/draw microsecond timing box. | manpage.md:27 |  | `{"env": [{"name": "LANG", "at": "src/btop.cpp:944"}]}` | not measured |  |  | For compiler debug symbols (-O0 -g and -DBTOP_DEBUG), build with make DEBUG=true (Makefile:123,244) or cmake -DCMAKE_BUILD_TYPE=Debug. |  |  |  |  | yes | tui |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | interactive | surface | rests_on | before | needs | in_daodan | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | btop | Resource monitor | . | ./bin/btop | proposal | proposto | Starts the locally built GNU Make btop TUI executable directly from ./bin/btop. | Makefile links the executable to bin/btop (TARGETDIR := bin) without installing it to PATH. | yes | tui | Makefile:226, Makefile:459, src/main.cpp:10, src/btop.cpp:1005 | `[{"root": ".", "argv": ["make", "all"], "declared_in": "Makefile:288"}]` | `{"env": [{"name": "LANG", "at": "src/btop.cpp:944"}]}` | not measured |  |
| starts | btop | Resource monitor | . | ./build/btop | proposal | proposto | Starts the locally built CMake btop TUI executable directly from ./build/btop. | CMake builds the btop executable inside the out-of-source build directory (build/btop). | yes | tui | CMakeLists.txt:47, README.md:611, README.md:613, src/main.cpp:10 | `[{"root": ".", "argv": ["cmake", "-B", "build", "-G", "Ninja"], "declared_in": "README.md:611"}, {"root": ".", "argv": ["cmake", "--build", "build"], "declared_in": "README.md:613"}]` | `{"env": [{"name": "LANG", "at": "src/btop.cpp:944"}]}` | not measured |  |
| starts |  | Resource monitor | . | ./bin/btop | proposal | proposto | Builds and launches the complete standalone btop TUI application. | btop is a single standalone TUI binary with no separate backend services; building with Make and running ./bin/btop starts the whole system. | yes | tui | Makefile:288, Makefile:459, src/main.cpp:10 | `[{"root": ".", "argv": ["make", "all"], "declared_in": "Makefile:288"}]` | `{"env": [{"name": "LANG", "at": "src/btop.cpp:944"}]}` | not measured | yes |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LANG | POSIX locale checked by btop_main to verify UTF-8 terminal support. | no | btop | starts, debug | src/btop.cpp:944, src/btop.cpp:945 | no | UTF-8 locale auto-detection on startup (one of LANG/LC_ALL/LC_CTYPE required on Linux/BSD unless --force-utf is passed) |  | `[{"where": "deployment", "at": "snap/snapcraft.yaml:31", "how": "literal"}]` |
| LC_ALL | POSIX override locale checked alongside LANG and LC_CTYPE for UTF-8 terminal support. | no | btop | starts, debug | src/btop.cpp:944, src/btop.cpp:945 | no | UTF-8 locale auto-detection on startup (alternative to LANG/LC_CTYPE) |  | `[{"where": "deployment", "at": "snap/snapcraft.yaml:30", "how": "literal"}]` |
| LC_CTYPE | Character-classification locale checked alongside LANG and LC_ALL for UTF-8 terminal support. | no | btop | starts, debug | src/btop.cpp:944, src/btop.cpp:945 | no | UTF-8 locale auto-detection on startup (alternative to LANG/LC_ALL) |  |  |
| XDG_CONFIG_HOME | Base directory for btop configuration and user themes; falls back to $HOME/.config/btop. | no | btop | starts, debug | src/btop_config.cpp:411 | no | custom XDG directory for btop.conf and user themes ($XDG_CONFIG_HOME/btop) | src/btop_config.cpp:418 |  |
| XDG_STATE_HOME | Base state directory where Logger writes btop.log; falls back to $HOME/.local/state. | no | btop | starts, debug | src/btop_config.cpp:855 | no | custom XDG state directory for btop.log ($XDG_STATE_HOME/btop.log) | src/btop_config.cpp:861 |  |
| HOME | Fallback user home directory for ~/.config/btop and ~/.local/state/btop.log. | no | btop | starts, debug | src/btop_config.cpp:415, src/btop_config.cpp:859 | no | persistent btop.conf, user themes, and btop.log when XDG_CONFIG_HOME / XDG_STATE_HOME are unset |  |  |
| LOGNAME | Primary environment variable read by Tools::username() to expand /user in the top clock. | no | btop | starts, debug | src/btop_tools.cpp:645 | no | /user token in clock_format |  |  |
| USER | Fallback environment variable read by Tools::username(). | no | btop | starts, debug | src/btop_tools.cpp:646 | no | fallback /user token in clock_format when LOGNAME is unset or empty |  |  |
| BTOP_SNAPPED | Runtime flag checked by FreeBSD, NetBSD, OpenBSD, and macOS disk collectors to detect Snap confinement. | no | btop | starts, debug | src/freebsd/btop_collect.cpp:600, src/netbsd/btop_collect.cpp:708, src/openbsd/btop_collect.cpp:593, src/osx/btop_collect.cpp:1247 | no | Snap confinement mountpoint adjustments on BSD and macOS collectors |  |  |
| CXX | C++23 compiler executable used by GNU Make and CMake. | no | btop, btop_test | prepares, builds | Makefile:82, Makefile:117, Makefile:459, .github/workflows/cmake.yml:83 | no | selecting the C++23 compiler (g++-14+, clang++-19+, or musl cross-compiler) |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:77", "how": "variable"}, {"where": "ci", "at": ".github/workflows/ci.yml:110", "how": "literal"}, {"where": "ci", "at": ".github/workflows/cmake.yml:68", "how": "variable"}, {"where": "deployment", "at": "snap/snapcraft.yaml:50", "how": "literal"}]` |
| CC | C compiler executable used by Make and CMake to compile src/linux/intel_gpu_top/*.c. | no | btop, igt | prepares, builds | Makefile:258, Makefile:480 | no | selecting the C compiler for the Linux Intel GPU PMU (igt) C sources |  | `[{"where": "ci", "at": ".github/workflows/cmake.yml:67", "how": "variable"}, {"where": "deployment", "at": "snap/snapcraft.yaml:49", "how": "literal"}]` |
| CXXFLAGS | Extra C++ compiler flags preserved and appended by Makefile. | no | btop | builds | Makefile:74, Makefile:239 | no | appending custom C++ compiler flags to Makefile builds | Makefile:239 | `[{"where": "docs", "at": "README.md:1005", "how": "literal"}]` |
| LDFLAGS | Linker flags passed to GNU Make and CMake (for example -fuse-ld=mold in CI). | no | btop | prepares, builds | Makefile:75, Makefile:240, .github/workflows/cmake.yml:186 | no | selecting alternative linkers (mold, lld) or custom rpath/linker flags | Makefile:240 | `[{"where": "ci", "at": ".github/workflows/ci.yml:111", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:190", "how": "literal"}, {"where": "ci", "at": ".github/workflows/cmake.yml:69", "how": "literal"}]` |
| STATIC | When true, enables -DSTATIC_BUILD and static linking in Makefile (disables Linux dynamic GPU support). | no | btop | builds | Makefile:97, Makefile:133, Makefile:169 | no | static binary linking in GNU Make builds |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:16", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:112", "how": "literal"}, {"where": "deployment", "at": "snap/snapcraft.yaml:52", "how": "literal"}]` |
| STRIP | When true, adds -s to Makefile ADDFLAGS to strip symbols from bin/btop. | no | btop | builds | Makefile:149 | no | stripping debug symbols via -s during GNU Make linking |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:17", "how": "literal"}]` |
| VERBOSE | Controls verbose command echoing in GNU Make builds. | no | btop | builds | Makefile:153, Makefile:279 | no | printing full compiler and linker command lines in Makefile builds | Makefile:156 | `[{"where": "ci", "at": ".github/workflows/ci.yml:18", "how": "literal"}]` |
| QUIET | When true, reduces GNU Make build output. | no | btop | builds | Makefile:70, Makefile:290 | no | suppressing Makefile banner and build progress messages | Makefile:71 |  |
| DEBUG | Switches Makefile OPTFLAGS to -O0 -g and defines BTOP_DEBUG. | no | btop | builds, debug | Makefile:123, Makefile:244, Makefile:425 | no | unoptimized -O0 -g build with -DBTOP_DEBUG enabled |  |  |
| GPU_SUPPORT | Enables or disables GPU monitoring code and -DGPU_SUPPORT in Makefile. | no | btop, igt | builds | Makefile:105, Makefile:109, Makefile:254, Makefile:422 | no | GPU monitoring support in GNU Make builds (defaults true on linux x86_64 non-static and macos arm64) | Makefile:98 | `[{"where": "ci", "at": ".github/workflows/ci.yml:123", "how": "literal"}]` |
| RSMI_STATIC | When true alongside GPU_SUPPORT=true, builds and links librocm_smi64.a statically. | no | btop | builds | Makefile:219, Makefile:422 | no | statically building and linking ROCm SMI from lib/rocm_smi_lib in Makefile |  |  |
| ROCM_DIR | Directory containing rocm_smi_lib sources for the Makefile rocm_smi target; defaults to lib/rocm_smi_lib. | no | btop | builds | Makefile:423 | no | custom source path for static ROCm SMI compilation in Makefile | Makefile:423 |  |
| ADDFLAGS | Additional flags added to both CXXFLAGS and LDFLAGS in Makefile. | no | btop | builds | Makefile:110, Makefile:238 | no | appending custom preprocessor, compiler, and linker flags (such as -D SNAPPED or -march=native) |  | `[{"where": "deployment", "at": "snap/snapcraft.yaml:53", "how": "literal"}]` |
| PLATFORM | Target operating system name for selecting src/<platform> collector sources in Makefile. | no | btop | builds | Makefile:80, Makefile:93 | no | overriding auto-detected target OS platform in Makefile | Makefile:80 |  |
| ARCH | Target CPU architecture used by Makefile to decide default GPU support. | no | btop | builds | Makefile:88, Makefile:90 | no | overriding auto-detected CPU architecture in Makefile | Makefile:90 |  |
| BUILD_TYPE | Makefile release mode selector enabling link-time optimization. | no | btop | builds | Makefile:208 | no | enabling LTO (-flto) in Makefile when set to Release |  |  |
| PREFIX | Installation prefix for Makefile install targets; defaults to /usr/local. | no | btop | release | Makefile:77, Makefile:364, Makefile:391, Makefile:399, Makefile:405 | no | installation prefix for make install/uninstall/setcap/setuid | Makefile:77 | `[{"where": "deployment", "at": "snap/snapcraft.yaml:51", "how": "literal"}]` |
| DESTDIR | Optional staging root prepended to PREFIX by Makefile install and packaging targets. | no | btop | release | Makefile:364, Makefile:391, Makefile:399, Makefile:405 | no | staged root directory prepended during make install/uninstall |  |  |
| SU_USER | User account applied by chown in the Makefile setuid target; defaults to root. | no | btop | release | Makefile:242, Makefile:392, Makefile:393 | no | owner user for make setuid | Makefile:242 |  |
| SU_GROUP | Group applied by chown in the Makefile setuid target; defaults to root on Linux and wheel on macOS/BSD. | no | btop | release | Makefile:163, Makefile:392, Makefile:393 | no | owner group for make setuid | Makefile:163 |  |
| CMAKE_BUILD_TYPE | CMake build configuration variable read at CMakeLists.txt:36 and set to Debug in CI. | no | btop, igt, btop_test | prepares, builds | CMakeLists.txt:36, .github/workflows/cmake.yml:140 | no | selecting Debug vs Release/RelWithDebInfo build type and default LTO in CMake |  | `[{"where": "ci", "at": ".github/workflows/cmake.yml:16", "how": "literal"}]` |
| CMAKE_COLOR_DIAGNOSTICS | Enables colored compiler diagnostics in CMake CI runs. | no | btop, igt, btop_test | prepares, builds | .github/workflows/cmake.yml:140, .github/workflows/cmake.yml:163, .github/workflows/cmake.yml:186 | no | colored compiler diagnostics in CMake builds | CMakeLists.txt:28 | `[{"where": "ci", "at": ".github/workflows/cmake.yml:17", "how": "literal"}]` |
| CMAKE_GENERATOR | CMake generator set to Ninja in .github/workflows/cmake.yml. | no | btop, igt, btop_test | prepares, builds | .github/workflows/cmake.yml:140, .github/workflows/cmake.yml:163, .github/workflows/cmake.yml:186 | no | selecting Ninja as default CMake generator |  | `[{"where": "ci", "at": ".github/workflows/cmake.yml:18", "how": "literal"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| include/ (include/fmt/ v12.0.0 and include/widechar_width.hpp for Unicode 17.0.0) | vendored third-party header-only libraries included at compile time rather than runtime project subsystems |
| Root documentation and repository metadata files (README.md, CHANGELOG.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md, LICENSE, .editorconfig, .gitignore, .github/FUNDING.yml, .github/ISSUE_TEMPLATE/) | documentation and repository configuration files outside runtime flows |
| Optional static ROCm SMI source tree (lib/rocm_smi_lib) | referenced conditionally by CMakeLists.txt:179 (BTOP_RSMI_STATIC) and Makefile:423 (RSMI_STATIC=true) but absent from the checkout unless cloned separately by the user |
| Runtime binding of NVIDIA NVML (libnvidia-ml.so) and AMD ROCm SMI (librocm_smi64.so) GPU libraries | loaded dynamically via dlopen/dlsym at runtime depending on host drivers installed outside the repository |
| Host OS pseudo-filesystems and kernel APIs across five platforms (/proc, /sys, /etc/fstab, /etc/mtab, /etc/passwd, sysctl, libkvm, libdevstat, proplib, IOKit/SMC/IOReport, perf_event_open) | compile-time platform selection chooses a single OS collector per binary, and exact accessible files/sensors depend on host OS, kernel privileges (setcap/setuid/root), and hardware |

### Of the graph

| what | class |
| --- | --- |
| Parallel build systems at root '.' (CMakeLists.txt, Makefile, and snap/snapcraft.yaml wrapping Makefile) build the same btop binary over src/: consolidated into one root module btop with all three entries in build_tools. | shared_root_build_systems |
| btop is an interactive terminal resource monitor (TUI) with no HTTP server, routes, databases, or runtime network services; all telemetry is collected from local kernel interfaces and optional local GPU driver libraries. | tui_without_network_routes |
| NVIDIA NVML (libnvidia-ml.so) and AMD ROCm SMI (librocm_smi64.so) are loaded dynamically at runtime via dlopen/dlsym on Linux (src/linux/btop_collect.cpp:1265,1578), while static ROCm SMI linking expects an external unvendored checkout at lib/rocm_smi_lib (CMakeLists.txt:179, Makefile:423). | optional_dynamic_or_external_native_libs |
| include/fmt/ ({fmt} v12.0.0) and include/widechar_width.hpp (Unicode 17.0.0 widecharwidth) are vendored third-party headers; src/linux/intel_gpu_top/ adapts C sources from igt-gpu-tools (commit in source.txt) alongside btop's intel_name_lookup_shim.c; src/openbsd/sysctlbyname.{cpp,h} and internal.h adapt Brian Callahan's OpenBSD shim. | vendored_and_adapted_code |
| Five OS-specific collector directories under src/ (linux, osx, freebsd, openbsd, netbsd) are mutually exclusive at compile time; only one compiles per target operating system. | platform_conditional_sources |
| CI workflows in .github/workflows/cmake.yml pass -DBUILD_TESTING=OFF, so the GoogleTest suite (tests/CMakeLists.txt, fetching googletest v1.17.0 via FetchContent) is never built or executed in CI. | tests_disabled_in_ci |
| Extracting an accurate C++23 compile database and generating config.h from src/config.h.in requires running CMake configure or GNU Make inside Daodan's container. | needs_build |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | btop has no authentication, user accounts, or login screen | btop is a local POSIX terminal resource monitor running under the invoking OS user (or optional setcap/setuid privileges) | no_login |
| btop | no automated TUI interaction or terminal rendering tests exist for Resource monitor | tests/ only contains GoogleTest unit tests for Cpu::trim_name, Tools::ssplit, and Tools::floating_humanizer; no PTY or TUI test suite exists | no_ui_tests |
| igt | src/linux/intel_gpu_top (igt) has no unit or integration tests | tests/CMakeLists.txt does not test Intel GPU PMU discovery or sampling C code | no_tests |
| igt | igt is a CMake OBJECT library with no standalone start command | src/linux/intel_gpu_top/CMakeLists.txt builds object files linked into libbtop rather than an executable | not_started |
| btop_test | btop_test is a run-to-completion GoogleTest executable with no start command | tests/CMakeLists.txt only produces the unit test binary run via CTest | not_started |
| igt | no debug launcher or attach configuration is declared for igt | no IDE launch configuration or standalone debugger script exists for the C object library | no_debug |
| btop_test | no debug launcher or attach configuration is declared for btop_test | no IDE launch configuration or debugger target exists for the GoogleTest binary | no_debug |
| btop | make clean (Makefile:352), make distclean (Makefile:358), make install (Makefile:363), make setuid (Makefile:390), make setcap (Makefile:398), make uninstall (Makefile:404), make info (Makefile:291), make help (Makefile:314), cmake --install build (README.md:633), cmake --build build -t clean (README.md:648), snapcraft build/review action (.github/workflows/test-snap-can-build.yml:50), zizmor workflow security audit (.github/workflows/zizmor.yml:28), and OS package manager installation commands in README.md | cleanup, system installation/uninstallation, capability/SUID setup, informational output, packaging review, and workflow security linting are none of the five command kinds | other_kind |
| btop_test | whether btop_test currently compiles and passes with CTest and GoogleTest | .github/workflows/cmake.yml passes -DBUILD_TESTING=OFF in all CI jobs, tests/CMakeLists.txt fetches googletest v1.17.0 via FetchContent unless GTest is pre-installed, and no project code was executed | not_established |
