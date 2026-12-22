"""Worker limits in both phases. Run the native probes on Modal with modal_engine_pytest.py --smoke WORKERS."""
import ctypes
import os
import subprocess
import sys
from contextvars import ContextVar
from types import SimpleNamespace

import pytest

from daodan.core import container, engine_tools, node_preparation, preparation
from daodan.core.dynamic import module_runtime, runner

GIB = 2**30
in_kiri = pytest.mark.skipif(os.environ.get("DAODAN_WORKERS_SMOKE") != "1", reason="requires Kiri in a Modal VM")


@pytest.mark.parametrize("free,least,workers,limit", [(16, 3, 4, 16), (6, 6, 2, 6), (3, 3, 1, 3), (2, 3, 1, 3)])
def test_workers_follow_free_memory_even_if_the_tool_needs_more(monkeypatch, free, least, workers, limit):
    readings = iter([free * 2**30])
    monkeypatch.setattr(container, "free_memory", lambda: next(readings))
    assert preparation.resources(preparation.go, least=least * 2**30, env={"CI": "true"}) == {
        "env": {"CI": "true", "DAODAN_CPUS": str(workers)}, "memory": limit * 2**30, "memory_exact": True,
        "workers": {"count": workers, "variables": ("GOMAXPROCS",)}}


def _held(name, kib="7.340.032 K"):  # 7 GB, where the machine of 8 GB uses 1
    return f'"{name}","7976","Services","0","{kib}"\r\n'


@pytest.mark.parametrize("running,machine_free,tasklist,free,workers,limit", [
    (True, 1, _held("vmmemWSL"), 13, 2, 7),  # 6 GB of cached files
    (True, 7, _held("vmmem", "5,242,880 K") + _held("vmmemWSL"), 13, 2, 7),  # the same files, removed a moment ago
    (True, 7, _held("vmmem"), 13, 2, 7),  # the name an older Windows gives it
    (True, 1, _held("vmmem") * 2, 13, 2, 7),  # beside another virtual machine of that name: the cache alone
    (True, 1, "INFO: No tasks are running which match the specified criteria.\r\n", 13, 2, 7),
    (True, 1, None, 13, 2, 7),  # `tasklist` does not answer
    (True, None, _held("vmmemWSL"), 7, 2, 5),  # WSL does not answer
    (False, 1, _held("vmmemWSL"), 7, 2, 5)])  # a reading never starts a WSL machine
def test_on_windows_what_the_running_engine_does_not_use_is_free(monkeypatch, running, machine_free, tasklist, free,
                                                                 workers, limit):
    """Windows counts as used all it gave the WSL 2 machine: the files it caches and, for seconds, what was just freed.
    After an analysis's installs that was 6 GB, and a container started then got one worker's 2.5 GB. The machine has
    less than the PC: a container gets no more than the 7 GB it has."""
    def status(reference):
        reference._obj.available, reference._obj.page_free = 7 * GIB, 20 * GIB
        return 1

    def wsl(*args, timeout):
        assert running and args == ("-d", container.DISTRO, "--cd", "/", "--exec", "cat", "/proc/meminfo")
        if machine_free is None:
            raise subprocess.TimeoutExpired(args, timeout)
        sizes = {"MemTotal": 8, "MemFree": machine_free, "MemAvailable": 7}
        said = "".join(f"{key}:  {size * 2**20} kB\n" for key, size in sizes.items()) + "HugePages_Total:  0\n"
        return subprocess.CompletedProcess(args, 0, said.encode())

    def listed(argv, timeout, **_):
        if tasklist is None:
            raise subprocess.TimeoutExpired(argv, timeout)
        return subprocess.CompletedProcess(argv, 0, tasklist.encode())

    monkeypatch.setattr(ctypes, "windll", SimpleNamespace(kernel32=SimpleNamespace(GlobalMemoryStatusEx=status)),
                        raising=False)
    monkeypatch.setattr(container, "wsl_program", lambda: "wsl.exe")
    monkeypatch.setattr(container, "wsl", wsl)
    monkeypatch.setattr(engine_tools, "program", {"tasklist": "tasklist.exe"}.get)
    with node_preparation.analysis():
        if running:
            node_preparation.windows_engine(lambda: container.Engine("kiri-test", ("wsl", "engine")))
        handed = node_preparation.child_environment()
        with monkeypatch.context() as windows:
            windows.setattr(engine_tools, "os", SimpleNamespace(name="nt"))
            windows.setattr(engine_tools.subprocess, "run", listed)
            read, granted = container.free_memory(), container.granted(container.WORKER)
            for name in ("SESSION", "OWNED_ENGINE"):  # as in the process of an analyzer
                windows.setattr(node_preparation, name, ContextVar(name, default=None))
            windows.setenv(node_preparation.CHILD_ENV, handed[node_preparation.CHILD_ENV])
            assert container.free_memory() == read
    assert (read, granted) == (free * GIB, (workers, limit * GIB))


@pytest.mark.parametrize("free,room,least,shape", [
    (13, 7.2, 2, (2, 7)),  # the limit is the machine's, and so is the memory a killed process names
    (13, 1.9, 2, (1, 2)),  # never under what the tool starts with
    (13, 7.2, 8, (2, 8)),
    (6, 7.2, 2, (2, 5)),  # the PC has less than the machine
    (24, 15.4, 2, (4, 15)),
    (13, None, 2, (4, 10))])  # Linux, or an engine that does not run yet
def test_a_container_gets_no_more_than_the_machine_of_its_engine_has(monkeypatch, free, room, least, shape):
    monkeypatch.setattr(container, "engine_room", lambda: None if room is None else int(room * GIB))
    assert container.allocation(None, free * GIB, least * GIB) == (shape[0], shape[1] * GIB)


def test_a_control_two_experts_share_is_capped_once():
    """tox and Python both apply to a tox project, and tox's controls are Python's: each is exported once."""
    workers = preparation.resources(preparation.python, preparation.tox, shape=(2, 3 * GIB))["workers"]
    assert workers["variables"] == preparation.python.WORKERS
    assert preparation.worker_limits(workers["variables"]).count("export PYTHON_CPU_COUNT=") == 1


@pytest.mark.skipif(not hasattr(os, "sched_getaffinity"), reason="Linux CPU affinity")
def test_worker_limits_follow_allowed_cpu_ids_and_keep_smaller_settings():
    ids = sorted(os.sched_getaffinity(0))
    if len(ids) < 3:
        pytest.skip("needs three CPUs")
    options = preparation.resources(preparation.rust, preparation.go, preparation.python, preparation.meson,
                                    shape=(4, container.MEMORY))
    script = preparation.parallelism(**options["workers"])
    probe = 'echo "$DAODAN_CPUS $CARGO_BUILD_JOBS $RUST_TEST_THREADS $GOMAXPROCS $PYTEST_XDIST_AUTO_NUM_WORKERS $MESON_TESTTHREADS"'
    run = subprocess.run(["taskset", "-c", f"{ids[0]},{ids[-1]}", "sh", "-uc", f"{script}\n{probe}"],
                         env={"DAODAN_CPUS": "4", "CARGO_BUILD_JOBS": "1", "GOMAXPROCS": "20", "OMP_NUM_THREADS": "20"},
                         check=True, capture_output=True, text=True)
    assert run.stdout.strip() == "2 1 2 2 2 2"


@pytest.mark.skipif(not hasattr(os, "sched_getaffinity"), reason="Linux CPU affinity")
def test_missing_affinity_tool_stops_before_the_project_runs(tmp_path):
    script = preparation.parallelism(2, ()) + "\necho started"
    run = subprocess.run(["/bin/sh", "-uc", script], env={"PATH": str(tmp_path)}, capture_output=True, text=True)
    assert run.returncode == 70 and "taskset" in run.stderr and not run.stdout


@pytest.mark.skipif(sys.version_info < (3, 13) or not hasattr(os, "sched_getaffinity"), reason="Python 3.13 on Linux")
def test_python_cpu_count_obeys_the_specialist_even_when_the_host_has_more():
    options = preparation.resources(preparation.python, shape=(1, 3 * 2**30))
    script = preparation.parallelism(**options["workers"]) + """\nexec "$1" -c 'import os; print(os.cpu_count())'"""
    run = subprocess.run(["sh", "-uc", script, "probe", sys.executable], capture_output=True, text=True, check=True)
    assert run.stdout.strip() == "1"


@in_kiri
def test_generation_and_ci_steps_keep_the_go_limit_in_separate_shells(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "go.mod").write_text("module example.org/project\n", encoding="utf-8")
    probe = 'echo "$(nproc) $DAODAN_CPUS $GOMAXPROCS"'
    out = tmp_path / "run"
    step = {"declared_in": "ci.yml", "cwd": ".", "run": probe,
            "env": {"GOMAXPROCS": "20", "DAODAN_CPUS": "20", "OMP_NUM_THREADS": "20"}}
    with container.beside([], {"GOMAXPROCS": "20"}, [step]):
        result = container.run_in_container(
            project, ["sh", "-c", probe], image=preparation.IMAGE, out_dir=out,
            prepare=["sh", "-c", probe], generate=probe,
            **preparation.resources(preparation.go, shape=(2, 5 * 2**30)))
    assert result["state"] == "done" and result["exit_code"] == 0, result
    assert (out / "prepare.log").read_text().splitlines().count("2 2 2") == 3
    assert (out / "execute.log").read_text().strip() == "2 2 2"


# Real tools, no project dependencies. On a machine with more CPUs the runtime, or a build's
# worker count where the tool exposes it, must equal the two assigned CPUs. No run may silently skip.
@in_kiri
@pytest.mark.parametrize("tool,files,probe", [
    ("python", {}, """python3 -c 'import os; print(len(os.sched_getaffinity(0)))'"""),
    ("node", {}, """node -p 'os.availableParallelism()'"""),
    ("cmake", {"CMakeLists.txt": "cmake_minimum_required(VERSION 3.20)\nproject(probe NONE)\n"
               "add_custom_target(flags ALL COMMAND printenv MAKEFLAGS)\n"},
     'cmake -S . -B build -G "Unix Makefiles" >&2 && cmake --build build | grep -oE -- "-j[0-9]+" | cut -c3-'),
    ("go", {"count.go": 'package main\nimport ("fmt"; "runtime")\nfunc main(){fmt.Println(runtime.GOMAXPROCS(0))}'},
     "go run count.go"),
    ("jvm", {"Count.java": "class Count { public static void main(String[] args) {"
             "System.out.println(Runtime.getRuntime().availableProcessors()); } }"}, "java Count.java"),
    ("dotnet", {"count.proj": '<Project><PropertyGroup><Count>$([System.Environment]::ProcessorCount)</Count>'
                '</PropertyGroup></Project>'}, "dotnet msbuild count.proj -nologo -getProperty:Count"),
    ("rust", {"Cargo.toml": '[package]\nname="probe"\nversion="0.1.0"\nedition="2021"\n',
              "build.rs": 'fn main(){println!("cargo:rustc-env=COUNT={}",std::env::var("NUM_JOBS").unwrap());}',
              "src/main.rs": 'fn main(){println!("{}",env!("COUNT"));}'}, "cargo run -q --offline"),
])
def test_native_worker_count_in_kiri(tmp_path, tool, files, probe):
    _, log = native(tmp_path, tool, files, probe)
    assert "2" in log.splitlines()


def native(tmp_path, tool, files, probe, *, env=None, steps=()):
    project = tmp_path / "project"
    for path, text in (files or {"empty": ""}).items():
        target = project / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    if ".cargo/config.toml" in files:
        # Dot directories enter the project copy when Git tracks them.
        subprocess.run(["git", "init", "-q"], cwd=project, check=True)
        subprocess.run(["git", "add", ".cargo/config.toml"], cwd=project, check=True)
    setup = preparation.setup([tool])
    prepare = [f'mkdir -p {preparation.T}/bin "$HOME"', *setup["lines"]]
    if tool == "rust":
        setup["files"].append(preparation.rust.RUST_STD)
        prepare.append(preparation.rust.STD_SETUP)
    if tool == "jvm":
        setup["files"].append((*preparation.TEMURIN, "temurin-17.tar.gz"))
        prepare.append(preparation.UNPACK_JDK)
    prepare.append('echo "prepared $(nproc) $DAODAN_CPUS"')
    execute = f'echo "executed $(nproc) $DAODAN_CPUS $(nproc --all)"\n{probe}'
    if tool == "jvm":
        execute = preparation.jvm.script("execute", execute)
    out = tmp_path / "observed"
    env = {**preparation.ENV, "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1",
           "DOTNET_SYSTEM_GLOBALIZATION_INVARIANT": "1", **(env or {})}
    with container.beside([], {}, list(steps)):
        result = container.run_in_container(
            project, ["bash", "-c", execute], image=preparation.IMAGE, out_dir=out,
            prepare=["bash", "-c", "\n".join(prepare)],
            **preparation.resources(preparation.TECHNOLOGIES[tool], shape=(2, 5 * GIB), env=env),
            inputs=lambda: {f"{preparation.IN}/{name}": preparation.fetched(url, digest, name)
                            for url, digest, name in setup["files"]})
    logs = [(out / f"{phase}.log").read_text(errors="replace") if (out / f"{phase}.log").exists() else ""
            for phase in ("prepare", "execute")]
    print(tool, *(log[-1600:] for log in logs))
    assert result["state"] == "done" and result["exit_code"] == 0, (result, logs)
    assert "prepared 2 2" in logs[0] and "executed 2 2 " in logs[1]
    return logs


@in_kiri
def test_ci_step_native_go(tmp_path):
    step = {"declared_in": "ci.yml", "cwd": ".", "env": {"GOMAXPROCS": "20"},
            "run": 'echo "step=$DAODAN_CPUS/$(go run count.go)"'}
    files = {"go.mod": "module example.org/project\n",
             "count.go": 'package main\nimport ("fmt"; "runtime")\nfunc main(){fmt.Println(runtime.GOMAXPROCS(0))}'}
    prep, execute = native(tmp_path, "go", files, 'echo "exec=$DAODAN_CPUS/$(go run count.go)"', steps=[step])
    assert "exec=2/2" in execute.splitlines()
    assert "step=2/2" in prep.splitlines()


@in_kiri
def test_make_nproc_with_openmp(tmp_path):
    build = runner._exec_command({"runner": "autotools", "argv": ["make", "-C", ".", "all"]})
    _, log = native(tmp_path, "cmake", {"Makefile": 'all:\n\t@echo "make=$(MAKEFLAGS)"\n'},
                   'echo "nproc=$(nproc)"\nmake -j"$(nproc)"\n' + build, env={"OMP_NUM_THREADS": "20"})
    assert "nproc=2\n" in log and log.count("-j2 ") == 2


@in_kiri
def test_meson_module_active_jobs(tmp_path):
    meson = """project('demo')
foreach i : range(8)
  custom_target('job' + i.to_string(), output: 'file' + i.to_string(),
    command: ['sh', '-c', 'sleep 0.4 && touch "$1"', 'sh', '@OUTPUT@'], build_by_default: true)
endforeach
"""
    command = runner._exec_command({"runner": "meson", "argv": ["meson", "compile", "-C", "build"]})
    _, log = native(tmp_path, "meson", {"meson.build": meson},
                   'meson setup build\n' + command + '\necho CONTROL\nmeson compile -C build --clean\n'
                   'meson compile -C build -j "$DAODAN_CPUS"', env={"NINJA_STATUS": "active=%r "})
    def peak(section):
        return max(int(line.split()[0].split("=")[1]) for line in section.splitlines() if line.startswith("active="))
    default, explicit = log.split("CONTROL\n")
    assert peak(explicit) == 2
    assert peak(default) <= 2


@in_kiri
def test_bazel_receives_the_module_limit_in_its_parsed_options(tmp_path):
    files = {"MODULE.bazel": 'module(name="probe")\n', "BUILD.bazel": 'filegroup(name="demo")\n'}
    command = runner._exec_command({"runner": "bazel", "argv": [
        "bazel", "build", "--noanalyze", "--build_event_json_file=/tmp/events.json", "//:demo"]})
    _, log = native(tmp_path, "bazel", files, command + """ || exit $?
python3 - <<'PY'
import json
for line in open("/tmp/events.json"):
    options = json.loads(line).get("optionsParsed")
    if options:
        print(*[flag for flag in options["cmdLine"] if flag.startswith("--jobs=")])
PY""", env={"USER": "daodan"})
    assert "--jobs=2" in log.splitlines()


@in_kiri
def test_cargo_keep_stricter_config(tmp_path):
    files = {"Cargo.toml": '[package]\nname="probe"\nversion="0.1.0"\nedition="2021"\n',
             ".cargo/config.toml": "[build]\njobs=1\n",
             "build.rs": 'fn main(){println!("cargo:rustc-env=COUNT={}",std::env::var("NUM_JOBS").unwrap());}',
             "src/main.rs": 'fn main(){println!("{}",env!("COUNT"));}'}
    _, log = native(tmp_path, "rust", files,
                   'cat .cargo/config.toml\n'
                   'echo "configured=$(env -u CARGO_BUILD_JOBS CARGO_TARGET_DIR=/tmp/one cargo run -q --offline)"\n'
                   'echo "observed=$(cargo run -q --offline)"')
    assert "configured=1" in log.splitlines()
    assert "observed=1" in log.splitlines()


@in_kiri
def test_node_without_next_preserves_ci(tmp_path):
    script = "\n".join(preparation.node.module_lines({"root": ".", "family": "node"}))
    _, log = native(tmp_path, "node", {"package.json": "{}"},
                   'set +e\n' + script + '\necho "shards=${CIRCLE_NODE_TOTAL:-unset}"', env={"CIRCLE_NODE_TOTAL": "7"})
    assert "shards=7" in log.splitlines()


def test_observer_respects_project_memory(tmp_path, monkeypatch):
    from daodan.core import commands
    from test_codebase_map_dynamic_python import Played, observe
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    monkeypatch.setattr(container, "free_memory", lambda: 64 * GIB)
    project = tmp_path / "project"
    project.mkdir()
    commands.set_memory_gb(str(project), 6)
    assert runner.shape(project) == (4, 6 * GIB)
    played = Played()
    observe(tmp_path, played)
    [call] = played.calls
    assert call["memory"] == 6 * GIB


@pytest.mark.skipif(not hasattr(os, "sched_getaffinity"), reason="Linux CPU affinity")
def test_js_reports_available_cpus_when_affinity_is_smaller(tmp_path):
    """Run the actual pin under a smaller CPU set, then replay the resulting log in the observer."""
    from test_codebase_map_dynamic_javascript import Played, observe
    ids = sorted(os.sched_getaffinity(0))
    if len(ids) < 2:
        pytest.skip("needs two CPUs")
    limits = preparation.resources(preparation.node, shape=(4, 16 * GIB))
    pin = preparation.parallelism(**limits["workers"])
    sample = subprocess.run(["taskset", "-c", f"{ids[0]},{ids[-1]}", "sh", "-uc",
                             pin + "\n" + module_runtime.CPUS_LINE],
                            text=True, capture_output=True, check=True)
    assert sample.stdout.startswith("DAODAN-CPUS 2 ")
    played = Played({"tests-0.log": "ok\n"}, {"execute.log": sample.stdout + "DAODAN-DYNAMIC 0 exit 0 3\n"})
    [run] = observe(tmp_path, played)["runs"]
    assert played.given["workers"]["count"] == 4
    assert run["cpus"] == 2
