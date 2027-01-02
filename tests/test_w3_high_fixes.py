"""Regression unit tests for Wave W3 high-priority fixes (A1–A10).

Every test is pure host-side unit verification: no analyzed project code is executed and no container engine is started.
"""
from __future__ import annotations

import base64
import hashlib
import inspect
import io
import json
import subprocess
import sys
import tarfile
import types
from pathlib import Path

import pytest

from daodan.core import container, docker_build, egress, preparation, versions
from daodan.core.dynamic import (
    callgrind,
    callgrind_sites,
    javascript as js_observer,
    passive_run,
    runner,
    rust as rust_observer,
    ui_dialogue,
    window_probe,
    window_reader,
    zap,
)
from daodan.core.indexers import go as go_indexer
from daodan.core.preparation import (
    cmake as cmake_prep,
    display as display_prep,
    go_modules,
    jvm as jvm_prep,
    libraries as libraries_prep,
    node as node_prep,
    pkgconfig,
    python as py_prep,
    system_packages,
)


# -------------------------------------------------------------------------------- A1: engine & pod lifecycle

def test_a1_start_pod_uses_signal_pause_not_finite_sleep(monkeypatch):
    """`start_pod` must keep the pod alive with `signal.pause()` rather than a finite `sleep`."""
    calls: list[tuple] = []
    fake = container.Engine("fake", ("fake",))

    def fake_cli(_engine, *args, **_kw):
        calls.append(args)
        return subprocess.CompletedProcess(args, 0, b"", b"")

    monkeypatch.setattr(container, "cli", fake_cli)
    monkeypatch.setattr(container, "hold", lambda *_a: None)

    pod, err = container.start_pod(fake, [{"host": "db"}], "net-1", "tok1", 60)
    assert pod == "daodan-pod-tok1" and err is None
    create = next(args for args in calls if args[:1] == ("create",))
    assert "sleep" not in create
    assert create[-4:] == ("python3", "-I", "-c", "import signal; signal.pause()")


def test_a1_docker_build_sourced_and_runner_preserve_caller_owned_engine(tmp_path, monkeypatch):
    """Callers passing an explicit `engine` must pass `keep_engine=True` so multi-call loops do not stop it."""
    fake = container.Engine("fake", ("fake",))
    seen: list[dict] = []

    def fake_run(*_args, **kwargs):
        seen.append(kwargs)
        return {"state": "timeout", "cause": "stopped", "gaps": []}

    monkeypatch.setattr(container, "run_in_container", fake_run)
    monkeypatch.setattr(docker_build, "pinned", lambda image, **_kw: image)
    plan = {"image": "ubuntu:24.04", "gaps": [], "hosts": [], "plain_http": []}
    docker_build.sourced(plan, tmp_path / "s1", engine=fake)
    docker_build.sourced(plan, tmp_path / "s2", engine=None)
    assert seen[0].get("keep_engine") is True
    assert "keep_engine" not in seen[1]

    project = tmp_path / "project"
    project.mkdir()
    planned = {
        "apps": [{"root": ".", "family": "node", "runner": "npm", "mode": "start",
                  "argv": ["npm", "start"], "declared_in": "package.json#scripts.start"}],
        "gaps": [],
        "beside": {"services": [], "env": {}, "steps": [], "user_vars": []},
        "declared": {"hosts": [], "where": {}},
    }
    monkeypatch.setattr(container, "free_memory", lambda: 16 * 2**30)
    monkeypatch.setattr(runner, "restored", lambda _p, _pl: {
        "needs": [], "setup": [], "files": [], "inputs": {}, "lines": [], "hosts": (), "steps": [],
        "module_setup": {}, "checks": {}, "interpreters": {}, "env": {}, "gaps": [], "builds": [],
        "jvm": [], "jvm_files": [], "keep_root": False, "own": {},
    })
    monkeypatch.setattr(runner, "chains", lambda *_a, **_kw: {"lines": [], "files": [], "hosts": (), "gaps": []})
    seen.clear()
    runner.run_processes(project, planned, tmp_path / "out", engine=fake)
    assert seen and seen[0].get("keep_engine") is True


def test_a1_own_engine_wsl_readiness_handles_timeout_and_cleans_up_on_interrupt():
    source = inspect.getsource(container.own_engine)
    assert "except (OSError, subprocess.TimeoutExpired):" in source
    assert "except BaseException:" in source and "stop()" in source


# -------------------------------------------------------------------------------- A2: teardown & cleanup

def test_a2_xvfb_and_bun_cleanup_traps_and_socket_check():
    lines = display_prep.execute_lines([{"pilot": "electron"}])
    joined = "\n".join(lines)
    assert "DAODAN_XVFB_PID=$!" in joined
    assert "EXIT INT TERM" in joined
    assert "DAODAN-MISSING xvfb@display" in joined

    bun_sh = (Path(js_observer.__file__).with_name("javascript_record_bun.sh")).read_text(encoding="utf-8")
    assert bun_sh.count("EXIT INT TERM") >= 2
    assert "EXIT'" not in bun_sh


def test_a2_zap_wait_ready_timeout_and_route_single_teardown(tmp_path, monkeypatch):
    fake = container.Engine("fake", ("fake",))
    seen_timeouts: list[int | None] = []

    def fake_cli(_engine, *args, **kwargs):
        seen_timeouts.append(kwargs.get("timeout"))
        return subprocess.CompletedProcess(args, 0, b"running healthy\n", b"")

    monkeypatch.setattr(container, "cli", fake_cli)
    zap.wait_ready(fake, "container:zap-1", seconds=5)
    assert seen_timeouts == [15]

    teardowns: list[object] = []
    monkeypatch.setattr(container, "running", lambda _e, _t: (tmp_path / "r.json", {"containers": [], "names": []}))
    monkeypatch.setattr(zap, "_teardown", lambda _e, child: teardowns.append(child))

    with zap.route(fake, network="net", boxes=[], port=3000, origin=["localhost:3000"], links=[],
                   egress="not-a-valid-proxy", out_dir=tmp_path) as found:
        assert "cause" in found
    assert len(teardowns) == 1


def test_a2_js_drivers_signal_cleanup_and_tauri_port_reservation():
    app_js = (Path(runner.__file__).with_name("app.cjs")).read_text(encoding="utf-8")
    explore_js = (Path(runner.__file__).with_name("explore.cjs")).read_text(encoding="utf-8")

    assert "process.once('SIGTERM'" in app_js and "process.once('SIGINT'" in app_js
    assert "while (members(pid).length && Date.now() < killUntil)" in app_js
    assert "activeVisits" in explore_js and "process.kill(-child.pid, 'SIGKILL')" in explore_js
    assert "portLock" in explore_js and "reserved.has(chosen)" in explore_js
    assert "process.once('SIGTERM'" in explore_js and "process.once('SIGINT'" in explore_js


def test_a2_passive_run_logs_diagnostic_record_when_served_thread_stays_alive(tmp_path, monkeypatch):
    """If a served container thread outlives `kill` + `join`, `Visits.ended` appends a diagnostic teardown record."""
    fake = container.Engine("fake", ("fake",))
    monkeypatch.setattr(container, "cli", lambda *_a, **_kw: subprocess.CompletedProcess((), 0, b"", b""))

    class StuckThread:
        def join(self, _timeout=None):
            pass

        def is_alive(self):
            return True

    visits = passive_run.Visits({0: {"port": 3000}}, seconds=5)
    visits.ended({"engine": fake, "out_dir": tmp_path}, 0, StuckThread(), "box-0", tmp_path, [], True, False)
    records = [json.loads(line) for line in (tmp_path / container.RECORD_NAME).read_text(encoding="utf-8").splitlines()]
    assert any(row["phase"] == "served-0-teardown" and row["outcome"] == "timeout" for row in records)


# -------------------------------------------------------------------------------- A3: readiness, windows & forms

def test_a3_window_probe_filters_override_redirect_tiny_and_decodes_utf8_titles(monkeypatch):
    fake_x = types.SimpleNamespace(IsViewable=2, InputOutput=1)
    fake_xatom = types.SimpleNamespace(ATOM=4)

    class FakeBadWindow(Exception):
        pass

    fake_xlib = types.ModuleType("Xlib")
    fake_xlib.X = fake_x
    fake_xlib.Xatom = fake_xatom
    fake_xlib.error = types.SimpleNamespace(BadWindow=FakeBadWindow)
    monkeypatch.setitem(sys.modules, "Xlib", fake_xlib)

    class FakeWindow:
        def __init__(self, wid, *, override=False, width=800, height=600, wm_name="", net_name=None):
            self.id = wid
            self._override = override
            self._width, self._height = width, height
            self._wm_name = wm_name
            self._net_name = net_name

        def get_attributes(self):
            return types.SimpleNamespace(map_state=2, win_class=1, override_redirect=self._override)

        def get_geometry(self):
            return types.SimpleNamespace(width=self._width, height=self._height)

        def get_wm_name(self):
            return self._wm_name

        def get_wm_transient_for(self):
            return None

        def get_property(self, atom, *_args):
            if atom == "_NET_WM_NAME" and self._net_name is not None:
                return types.SimpleNamespace(value=self._net_name)
            return None

    class FakeConnection:
        def intern_atom(self, name):
            return name

    root = types.SimpleNamespace(query_tree=lambda: types.SimpleNamespace(children=[
        FakeWindow(0x1, override=True, wm_name="Tooltip"),
        FakeWindow(0x2, width=1, height=1, wm_name="Sentinel"),
        FakeWindow(0x3, wm_name=b"Caf\xc3\xa9"),
        FakeWindow(0x4, wm_name="", net_name=b"Main \xe2\x80\x94 App"),
        FakeWindow(0x5, wm_name="Welcome \xe2\x80\x93 Till", net_name=b"Welcome \xe2\x80\x93 Till"),  # winit's two
    ]))

    found = list(window_probe._visible(root, connection=FakeConnection()))
    assert found == [
        {"id": "0x3", "title": "Café"},
        {"id": "0x4", "title": "Main — App"},
        {"id": "0x5", "title": "Welcome – Till"},
    ]


def test_a3_window_reader_press_refuses_disabled_or_hidden_controls(monkeypatch):
    class FakeGLibError(Exception):
        pass

    state_type = types.SimpleNamespace(ENABLED="ENABLED", SENSITIVE="SENSITIVE", SHOWING="SHOWING", DEFUNCT="DEFUNCT")
    fake_gi = types.ModuleType("gi")
    fake_repo = types.ModuleType("gi.repository")
    fake_repo.GLib = types.SimpleNamespace(Error=FakeGLibError)
    fake_repo.Atspi = types.SimpleNamespace(StateType=state_type)
    fake_gi.repository = fake_repo
    monkeypatch.setitem(sys.modules, "gi", fake_gi)
    monkeypatch.setitem(sys.modules, "gi.repository", fake_repo)

    class Node:
        def __init__(self, role, name, actions=(), states=("ENABLED", "SHOWING"), children=()):
            self._role, self._name, self._actions = role, name, list(actions)
            self._states, self._children = set(states), list(children)
            self.pressed = 0

        def get_child_count(self):
            return len(self._children)

        def get_child_at_index(self, idx):
            return self._children[idx]

        def get_action_iface(self):
            return bool(self._actions)

        def get_n_actions(self):
            return len(self._actions)

        def get_action_name(self, idx):
            return self._actions[idx]

        def get_role_name(self):
            return self._role

        def get_name(self):
            return self._name

        def get_state_set(self):
            return types.SimpleNamespace(contains=lambda s: s in self._states)

        def do_action(self, _idx):
            self.pressed += 1
            return True

    disabled = Node("push button", "Submit", ["click"], states=("SHOWING",))
    hidden = Node("push button", "Secret", ["click"], states=("ENABLED",))
    desktop = Node("desktop", "", children=[disabled, hidden])

    assert window_reader.press(desktop, {"path": [0], "role": "push button", "name": "Submit"}) == {
        "pressed": False, "reason": "not_operable", "delivery": "not_delivered",
    }
    assert window_reader.press(desktop, {"path": [1], "role": "push button", "name": "Secret"}) == {
        "pressed": False, "reason": "not_operable", "delivery": "not_delivered",
    }
    assert disabled.pressed == 0 and hidden.pressed == 0


def test_a3_js_drivers_ipv4_mapped_loopback_log_cap_form_action_and_opacity_visibility():
    base = Path(runner.__file__).parent
    app_js = (base / "app.cjs").read_text(encoding="utf-8")
    explore_js = (base / "explore.cjs").read_text(encoding="utf-8")
    webkit_js = (base / "webkit.cjs").read_text(encoding="utf-8")
    coverage_js = (base / "control_coverage.js").read_text(encoding="utf-8")

    assert "0000000000000000FFFF00000100007F" in app_js
    assert "LOG_CAP" in app_js
    assert "reason: 'not_operable'" in app_js
    assert "function printedAddresses(" in app_js

    assert "formAction" in explore_js and "leaves_the_app" in explore_js
    for source in (explore_js, webkit_js, coverage_js):
        assert "opacityProperty: true" in source


# -------------------------------------------------------------------------------- A4: python_record.py hardening

def test_a4_python_record_guards_reentrancy_threads_fork_and_positional_bytecode():
    source = (Path(runner.__file__).with_name("python_record.py")).read_text(encoding="utf-8")
    assert "if getattr(hook_local, \"busy\", False):" in source
    assert "interval_lock" in source
    assert "os.register_at_fork(after_in_child=after_fork)" in source
    assert "def close_wakeup(" in source
    assert "seq.index(first_ins)" not in source
    assert "first_idx = load_attr_idx + 1" in source


# -------------------------------------------------------------------------------- A5: confinement & archive integrity

def test_a5_jvm_word_version_rejects_traversal_and_fetched_verifies_sidecar(tmp_path):
    assert jvm_prep._is_word_version("..") is False
    assert jvm_prep._is_word_version("1..2") is False
    assert jvm_prep._is_word_version(".8.0") is False
    assert jvm_prep._is_word_version("8.10.2") is True

    target = tmp_path / "gradle-8.10.2-bin.zip"
    target.write_bytes(b"original-bytes")
    sidecar = tmp_path / "gradle-8.10.2-bin.zip.sha256"
    sidecar.write_text(hashlib.sha256(b"original-bytes").hexdigest() + "\n", encoding="ascii")

    url = "https://services.gradle.org/distributions/gradle-8.10.2-bin.zip"
    assert jvm_prep.fetched(url, target, None) == target

    target.write_bytes(b"tampered-bytes")
    with pytest.raises(container.Gap, match="cached checksum mismatch"):
        jvm_prep.fetched(url, target, None)


def test_a5_go_modules_verifies_h1_digest_and_rejects_corrupt_cached_tar(tmp_path):
    mod_file = tmp_path / "v1.0.0.mod"
    mod_bytes = b"module example.com/demo\n\ngo 1.24\n"
    mod_file.write_bytes(mod_bytes)
    summary = f"{hashlib.sha256(mod_bytes).hexdigest()}  go.mod\n".encode("utf-8")
    good_h1 = "h1:" + base64.b64encode(hashlib.sha256(summary).digest()).decode("ascii")
    bad_h1 = "h1:" + base64.b64encode(b"\x00" * 32).decode("ascii")

    go_modules.verify_h1(mod_file, good_h1)
    with pytest.raises(ValueError, match="go.sum checksum mismatch"):
        go_modules.verify_h1(mod_file, bad_h1)

    corrupt = tmp_path / "corrupt.tar"
    corrupt.write_bytes(b"not-a-tar-archive")
    assert go_modules._valid_cached_tar(corrupt, ["a/@v/v1.mod"]) is False

    partial = tmp_path / "partial.tar"
    with tarfile.open(partial, "w") as bundle:
        info = tarfile.TarInfo("a/@v/v1.mod")
        info.size = len(mod_bytes)
        bundle.addfile(info, io.BytesIO(mod_bytes))
    assert go_modules._valid_cached_tar(partial, ["a/@v/v1.mod"]) is True
    assert go_modules._valid_cached_tar(partial, ["a/@v/v1.mod", "b/@v/v1.zip"]) is False


def test_a5_preparation_readers_reject_escaping_symlinks(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    outside_pkg = outside / "package.json"
    outside_pkg.write_text('{"name":"escaped","dependencies":{"a":"1.0.0"}}', encoding="utf-8")
    outside_setup = outside / "setup.py"
    outside_setup.write_text("from setuptools import setup; setup()\n", encoding="utf-8")
    outside_vcpkg = outside / "vcpkg.json"
    outside_vcpkg.write_text('{"dependencies":["zlib"]}', encoding="utf-8")
    outside_props = outside / "gradle-wrapper.properties"
    outside_props.write_text(
        "distributionUrl=https\\://services.gradle.org/distributions/gradle-8.10.2-bin.zip\n",
        encoding="utf-8",
    )

    project = tmp_path / "project"
    (project / "gradle" / "wrapper").mkdir(parents=True)
    (project / "build.gradle").write_text("", encoding="utf-8")
    try:
        (project / "package.json").symlink_to(outside_pkg)
        (project / "setup.py").symlink_to(outside_setup)
        (project / "vcpkg.json").symlink_to(outside_vcpkg)
        (project / "gradle" / "wrapper" / "gradle-wrapper.properties").symlink_to(outside_props)
    except OSError:
        pytest.skip("symlinks unavailable on this filesystem")

    assert node_prep.prepared_roots(project, ["."])["lines"] == []
    assert py_prep.packaged(project, ".") is False
    assert cmake_prep.managed_restores(project, ["."]) == {}
    with pytest.raises(container.Gap, match="gradle wrapper"):
        jvm_prep.wanted(project)


def test_a5_libraries_drops_root_privileges_before_ldd():
    lines = libraries_prep.lines(["/work"], "apt-get -q install -y --no-install-recommends", "/in/table")
    assert lines[0].startswith("find /work ")
    assert "setpriv --reuid=65532 --regid=65532 --clear-groups --no-new-privs" in lines[0]
    assert 'for f do ldd "$f"; done' in lines[0]


# -------------------------------------------------------------------------------- A6: centralized version comparisons

def test_a6_versions_helpers_handle_prereleases_trailing_zeros_and_go_tags():
    assert versions.semver_at_least("0.3.0-rc.1", (0, 3, 0)) is False
    assert versions.semver_at_least("0.3.0", (0, 3, 0)) is True
    assert versions.semver_at_least("0.3.0+build.4", (0, 3, 0)) is True
    assert versions.semver_at_least("0.2.9", (0, 3, 0)) is False

    assert versions.release_order("1.24") == versions.release_order("1.24.0")
    assert versions.release_order("1.24.0-rc.1") < versions.release_order("1.24.0")

    assert versions.go_release_at_least("1.24.0", "go1.24") is True
    assert versions.go_release_at_least("1.24.0", "go1.25") is False
    assert versions.go_release_at_least("1.24.0", "linux") is False
    assert go_indexer._tag("go1.24", "linux", "amd64", True, (), "1.24.1") is True
    assert go_indexer._tag("go1.25", "linux", "amd64", True, (), "1.24.1") is False


def test_a6_java_vendor_pin_narrowing_and_node_version_rules():
    wanted, _ranges, gaps, _hosts = preparation._requests([
        {"tool": "java", "version": "21", "declared_in": "pom.xml"},
        {"tool": "java", "version": "21.0.2", "vendor": "ADOPTIUM", "declared_in": "gradle/gradle-daemon-jvm.properties"},
    ])
    assert wanted["java"] == "temurin-21.0.2" and gaps == []

    lines = node_prep.module_lines({"root": ".", "family": "node"})
    assert any(node_prep.SATISFIES_RULE in line and ' -- "$v"' in line for line in lines)
    assert "includePrerelease: true" in node_prep.SATISFIES_RULE
    assert "includePrerelease" not in node_prep.SATISFIES

    runtime = node_prep.plan_runtime(
        ["a", "b"], {}, {}, lambda _rel: "",
        [
            {"tool": "node", "version": "v20", "declared_in": "a/.nvmrc"},
            {"tool": "node", "version": "20", "declared_in": "b/.node-version"},
        ],
    )
    assert runtime["scopes"]["a"]["bin"] == runtime["scopes"]["b"]["bin"]


def test_the_projects_own_version_goes_before_an_images_whoever_read_it_first():
    image = {"tool": "node", "version": "18", "declared_in": "Dockerfile"}
    native = {"tool": "node", "version": "20", "declared_in": ".github/workflows/ci.yml"}
    for stated in ([image, native], [native, image]):
        wanted, _ranges, gaps, _hosts = preparation._requests(stated)
        assert wanted == {"node": "20"}
        assert [(gap["kind"], gap["path"]) for gap in gaps] == [("toolchain_unavailable", image["declared_in"])]
    assert preparation._requests([image])[0] == {"node": "18"}  # alone, the image says it
    # The developer's container is where the code is edited: another version there is no conflict.
    editor = {**image, "declared_in": ".devcontainer/devcontainer.json"}
    for stated in ([editor, native], [native, editor]):
        wanted, _ranges, gaps, _hosts = preparation._requests(stated)
        assert (wanted, gaps) == ({"node": "20"}, [])
    assert preparation._requests([editor])[0] == {"node": "18"}


# -------------------------------------------------------------------------------- A7: pkg-config missing-file path

def test_a7_pkgconfig_wrapper_honors_env_override_and_rust_exports_it():
    assert '${DAODAN_PKG_CONFIG_MISSING:-/daodan/out/pkg-config-missing}' in pkgconfig.WRAPPER
    _prepare, execute, _extra = rust_observer.scripts({
        "runs": [{"root": ".", "runner": "cargo", "argv": ["cargo", "test"]}],
        "toolchains": [],
    })
    assert 'export DAODAN_PKG_CONFIG_MISSING="$OUT/pkg-config-missing"' in execute


# -------------------------------------------------------------------------------- A8: Callgrind resilience

def test_a8_callgrind_streaming_compression_and_sigkill():
    assert callgrind_sites.document((part for part in ()), "/work", lambda _path, _addresses: None) == {
        "processes": 0, "cut": 0, "calls": [], "unread": {},
    }
    assert "--compress-strings=no" not in callgrind.OPTIONS
    assert "--compress-pos=no" in callgrind.OPTIONS  # a fifth more to write, a fifth of the time to read

    sigkill_entry = {"root": ".", "argv": ["cargo", "test"]}
    sigkill_gap = callgrind.stopped(sigkill_entry, "137 60", 60, 2**30)
    assert sigkill_entry["state"] == "timeout"
    assert sigkill_gap and "SIGKILL" in sigkill_gap["detail"] and "writes no trace" in sigkill_gap["detail"]

    sigterm_entry = {"root": ".", "argv": ["cargo", "test"]}
    sigterm_gap = callgrind.stopped(sigterm_entry, "124 60", 60, 2**30)
    assert sigterm_entry["state"] == "timeout"
    assert sigterm_gap and "what ran until then is observed" in sigterm_gap["detail"]


# -------------------------------------------------------------------------------- A9: dpkg verification & Playwright

def test_a9_system_packages_display_python_and_libraries_verify_dpkg_state(tmp_path):
    assert "--no-install-recommends" not in system_packages.install(["xvfb"])
    checked = system_packages.checked_install(["xvfb"], recommends=False)
    assert "--no-install-recommends" in checked and "dpkg-query" in checked

    disp_lines = display_prep.after_prepare([{"root": ".", "surface": "desktop", "family": "python"}])
    assert any("dpkg-query" in line and "xvfb" in line for line in disp_lines)
    assert any("dpkg-query" in line and "$(cat" in line for line in disp_lines)

    project = tmp_path / "project"
    project.mkdir()
    (project / "pyproject.toml").write_text('[project]\nname = "demo"\nversion = "0.1.0"\n', encoding="utf-8")
    plan = py_prep.plan(project, {
        "apps": [{"root": ".", "family": "python", "argv": ["python", "app.py"]}],
        "source_builds": [{"name": "pycairo", "declared_in": "pyproject.toml"}],
    })
    assert any("dpkg-query" in line for line in plan.get("setup", ()))


def test_a9_javascript_playwright_script_mode_passes_controls_and_prepare_sets_timeouts():
    _prep, execute, _chains = js_observer.scripts(
        {"runs": [{"root": ".", "runner": "playwright", "argv": ["npx", "playwright", "test"], "script": True}],
         "toolchains": []},
        [],
    )
    assert "DYN_CONTROLS_OUT=" in execute
    assert f"/{js_observer.PLAYWRIGHT_CONTROLS.name}" in execute

    prep_js = (Path(js_observer.__file__).with_name("playwright_prepare.cjs")).read_text(encoding="utf-8")
    for ms in ("timeout: 120000", "timeout: 30000", "timeout: 900000"):
        assert ms in prep_js
    assert "playwright prepare failed:" in prep_js


# -------------------------------------------------------------------------------- A10: ui_window & ui_dialogue

def test_a10_ui_window_snapshot_id_is_alphanumeric_and_ui_dialogue_prevents_leaks(tmp_path, monkeypatch):
    ui_window_js = (Path(runner.__file__).with_name("ui_window.cjs")).read_text(encoding="utf-8")
    assert "randomBytes(6).toString('hex')" in ui_window_js

    monkeypatch.setattr(egress, "shared_cache_dir", lambda: tmp_path)
    monkeypatch.setattr(ui_dialogue, "shared_cache_dir", lambda: tmp_path)
    monkeypatch.setattr(egress, "answerable", lambda _p: True)

    project = "demo-project"
    ui_dialogue.begin(project)
    with pytest.raises(ValueError, match="text is required"):
        ui_dialogue.show(project, ui_dialogue.PNG + b"pixels", "   ")
    assert list(tmp_path.rglob("*.png")) == []

    # Simulate a stale answer present when `ask` hits expiry: `ask` must atomically expire and clear `answers`.
    real_read = egress._read
    injected = [False]

    def read_with_late_answer(name: str) -> dict:
        data = real_read(name)
        if name == ui_dialogue.FILE and not injected[0]:
            row = data.get(project)
            if isinstance(row, dict) and row.get("messages"):
                ask_id = row["messages"][-1].get("id")
                if ask_id:
                    row.setdefault("answers", {})[ask_id] = "secret-value"
                    injected[0] = True
        return data

    monkeypatch.setattr(egress, "_read", read_with_late_answer)
    outcome = ui_dialogue.ask(project, {"kind": "secret", "question": "OTP?"}, seconds=0.0)
    assert outcome == {"state": "expired"}

    persisted = real_read(ui_dialogue.FILE)[project]
    assert persisted["answers"] == {}
    assert persisted["messages"][-1]["state"] == "expired"


# -------------------------------------------------------------------------------- A11: transparent gateway review fixes

def _tls_client_hello(host: str) -> bytes:
    """Real OpenSSL TLS ClientHello naming `host` in SNI, without completing a handshake."""
    import ssl

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    incoming, outgoing = ssl.MemoryBIO(), ssl.MemoryBIO()
    client = context.wrap_bio(incoming, outgoing, server_hostname=host)
    try:
        client.do_handshake()
    except ssl.SSLWantReadError:
        pass
    return outgoing.read()


def test_a11_egress_proxy_unreachable_open_host_emits_mark_unreached_not_host_denied(tmp_path, monkeypatch):
    """An upstream `OSError` on an allowed host must emit `MARK_UNREACHED` rather than `MARK_REFUSED`, so
    `egress.collect(..., egress.refused(log))` emits zero false `host_denied` gaps."""
    import socket
    from daodan.core import egress_proxy

    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    monkeypatch.setattr(egress_proxy, "connect_public",
                        lambda _host, _port, timeout=30.0: (_ for _ in ()).throw(socket.gaierror("offline")))
    output = io.StringIO()
    with egress_proxy.EgressProxy(allowed=("pypi.org", "http://archive.ubuntu.com"),
                                  bind="127.0.0.1", out=output) as proxy:
        with socket.create_connection(("127.0.0.1", proxy.tls_port), timeout=5) as tls_sock:
            tls_sock.sendall(_tls_client_hello("pypi.org"))
            assert tls_sock.recv(64) == egress_proxy.TLS_UNREACHED
        with socket.create_connection(("127.0.0.1", proxy.tunnel_port), timeout=5) as tun_sock:
            tun_sock.sendall(b"CONNECT pypi.org:443 HTTP/1.1\r\n\r\n")
            assert tun_sock.recv(64).startswith(b"HTTP/1.1 502")
        with socket.create_connection(("127.0.0.1", proxy.http_port), timeout=5) as http_sock:
            http_sock.sendall(b"GET /dists/noble/InRelease HTTP/1.1\r\nHost: archive.ubuntu.com\r\n\r\n")
            assert http_sock.recv(64).startswith(b"HTTP/1.1 502")

    log = output.getvalue()
    assert egress.refused(log, egress.UNREACHED) == [
        {"host": "pypi.org", "port": "443"},
        {"host": "archive.ubuntu.com", "port": "80"},
    ]
    assert egress.refused(log) == []
    assert egress.collect(str((tmp_path / "proj").resolve()), egress.refused(log)) == ([], [])


def test_a11_egress_proxy_half_pool_overflow_emits_gone_without_premature_refusal(tmp_path, monkeypatch):
    """When half the connection pool already waits, an undecided host must log `MARK_ASKED` + `MARK_GONE` without
    `MARK_REFUSED`, so approving it during the run produces zero `host_denied`, while refusing it reports it via
    `Asked.settle()`. `node_preparation._seed` must also settle `Asked`."""
    import socket
    import time
    from daodan.core import egress_proxy, node_preparation

    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    monkeypatch.setattr(egress, "resolve", lambda rows, *_: [{**row, "address": None, "network": True} for row in rows])
    output = io.StringIO()
    waiting = []
    with egress_proxy.EgressProxy(allowed=("pypi.org",), ask_dir=str(tmp_path / "ask"), bind="127.0.0.1",
                                  out=output, max_connections=4) as proxy:
        try:
            for idx in range(2):
                sock = socket.create_connection(("127.0.0.1", proxy.tls_port), timeout=5)
                waiting.append(sock)
                sock.sendall(_tls_client_hello(f"held{idx}.example.org"))
            deadline = time.monotonic() + 5
            while len(egress_proxy.parse_events(output.getvalue(), egress_proxy.MARK_ASKED)) < 2:
                assert time.monotonic() < deadline
                time.sleep(0.01)
            with socket.create_connection(("127.0.0.1", proxy.tls_port), timeout=5) as overflow:
                overflow.sendall(_tls_client_hello("third.example.org"))
                assert overflow.recv(64) != b""
        finally:
            for sock in waiting:
                sock.close()

    log = output.getvalue()
    assert {"host": "third.example.org", "port": "443"} in egress.refused(log, egress.ASKED)
    assert {"host": "third.example.org", "port": "443"} in egress.refused(log, egress.GONE)
    assert egress.refused(log) == []

    project = str((tmp_path / "proj").resolve())
    asked = container.Asked(None, "unused", project)
    row = {"host": "third.example.org", "port": "443"}
    asked.rows[row["host"]] = row
    asked.gone.add(row["host"])
    asked.deadlines[row["host"]] = time.monotonic() + 60
    egress.respond(row["host"], project, "once")
    assert asked.settle() == ([], True)
    assert egress.collect(project, egress.refused(log)) == ([], [])

    project_denied = str((tmp_path / "proj-denied").resolve())
    asked_denied = container.Asked(None, "unused", project_denied)
    asked_denied.rows[row["host"]] = row
    asked_denied.gone.add(row["host"])
    asked_denied.deadlines[row["host"]] = time.monotonic() + 60
    egress.respond(row["host"], project_denied, "no")
    denied_late, again = asked_denied.settle()
    assert (denied_late, again) == ([row], False)
    _, gaps = egress.collect(project_denied, denied_late)
    assert [g["host"] for g in gaps if g["kind"] == "host_denied"] == ["third.example.org"]

    assert "active_ask.settle()" in inspect.getsource(node_preparation._seed)


def test_a11_premap_egress_state_and_ask_again_keep_bare_host_on_port_80(tmp_path, monkeypatch):
    """Port-80 requests must be decided by bare host in `premap`, matching `egress.requests()` and `egress.wait()`:
    a canonical bare registry (`pypi.org`) stays `'allow'` on port 80, and an `http://`-only canonical archive
    (`http://apt.example.org`) stays `'ask'` on a refused port-80 request and is re-published by `ask_again`."""
    from daodan.core import premap

    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    monkeypatch.setattr(egress, "resolve", lambda rows, *_: [{**row, "address": None, "network": False} for row in rows])
    monkeypatch.setattr(egress, "REGISTRIES", (*egress.REGISTRIES, "http://apt.example.org"))
    project = tmp_path / "proj"
    project.mkdir()

    denied_record = {
        "binding": {"root": str(project)},
        "sources": [{"source": "probe@1", "tools": ["probe-tool"], "state": "ran"}],
        "gaps": [{
            "kind": "host_denied",
            "source": "probe@1",
            "host": "pypi.org",
            "port": "80",
            "requests": [{"host": "pypi.org", "port": "80"}],
            "detail": "443 only",
        }],
    }
    assert premap.egress_state(denied_record) == {"pypi.org": "allow"}

    asked_record = {
        "binding": {"root": str(project)},
        "sources": [{"source": "probe@1", "tools": ["probe-tool"], "state": "ran"}],
        "gaps": [{
            "kind": "approval_required",
            "source": "probe@1",
            "hosts": ["apt.example.org"],
            "requests": [{"host": "apt.example.org", "port": "80"}],
            "detail": "asked",
        }],
    }
    assert premap.egress_state(asked_record) == {"apt.example.org": "ask"}
    premap.ask_again(asked_record)
    pending = egress.pending(str(project.resolve()))
    assert len(pending) == 1
    assert (pending[0]["host"], pending[0]["port"], pending[0]["tool"]) == ("apt.example.org", "80", "probe-tool")


def test_a11_browser_pilot_blocks_gvt1_and_resolvers_has_lock():
    """Both `browserPilot` and `electronPilot` must pass `UNRESOLVED_GVT1`, and `container._RESOLVERS_LOCK` must guard
    `RESOLVERS` across concurrent threads."""
    import threading

    explore_js = (Path(runner.__file__).with_name("explore.cjs")).read_text(encoding="utf-8")
    assert "const UNRESOLVED_GVT1 = '--host-resolver-rules=MAP *.gvt1.com ~NOTFOUND';" in explore_js
    browser_start = explore_js.index("async function browserPilot(")
    electron_start = explore_js.index("async function electronPilot(")
    assert "UNRESOLVED_GVT1" in explore_js[browser_start:electron_start]
    assert "UNRESOLVED_GVT1" in explore_js[electron_start:]
    assert isinstance(container._RESOLVERS_LOCK, type(threading.Lock()))

