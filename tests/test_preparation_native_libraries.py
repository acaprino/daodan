"""The system libraries a program with a window is compiled with (`preparation/native_libraries.py`): what Go and Cargo
say of them before the build, and the preparation that installs their packages. The tools are small scripts here; the
real ones run in Kiri (`benchmarks/window-starts/README.md`)."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess

import pytest

from daodan.core import preparation
from daodan.core.preparation import display, go, libraries, native_libraries, pkgconfig, rust

TILL = {"root": "till", "surface": "desktop", "family": "go", "argv": ["go", "run", "."]}
LABELS = {"root": "labels", "surface": "desktop", "family": "cargo", "argv": ["cargo", "run", "--bin", "labels"],
          "build": {"runner": "cargo", "argv": ["cargo", "build", "--features", "sound"]}}


@pytest.fixture
def tools(tmp_path, monkeypatch):
    """`tools(name=script)` puts scripts first on the PATH. The compiler has OpenGL and glibc's static `libdl.a`,
    pkg-config has `gl`, and the program does not run as root."""
    def put(**scripts):
        for name, text in scripts.items():
            (tmp_path / name).write_text(f"#!/bin/sh\n{text}\n", encoding="utf-8")
            (tmp_path / name).chmod(0o755)
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")
    monkeypatch.setattr(native_libraries.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(native_libraries, "PKG_CONFIG", str(tmp_path / "pkg-config"))
    put(gcc='f=${1#-print-file-name=}; case $f in libGL.so|libdl.a) echo "/usr/lib/$f" ;; *) echo "$f" ;; esac',
        **{"pkg-config": '[ "$1 $2" = "--exists gl" ]'})
    return put


def named(capsys, *argv: str) -> list[str]:
    assert native_libraries.main(list(argv)) == 0
    return capsys.readouterr().out.split()


def test_go_says_the_libraries_of_the_cgo_lines_and_only_those_the_image_lacks_are_printed(tools, capsys):
    """**Example.** The till's package `player` has `#cgo LDFLAGS: -lmpv`: `libmpv.so` is `libmpv-dev`'s."""
    tools(go="printf '%s\\n' gl.pc alsa.pc -lGL -L/opt/homebrew/lib -lmpv -ldl -lmpv -Wl,-rpath=/x /till/libsum.a")
    assert named(capsys, "go", "list") == ["alsa.pc", "libmpv.so"]
    assert libraries.packages(["libmpv.so"]) == {"libmpv.so": ["libmpv-dev"]}
    assert pkgconfig.table()["alsa"] == ["libasound2-dev"]


def test_a_go_command_that_fails_names_nothing(tools, capsys):
    tools(go="echo libmpv.pc; exit 1")
    assert native_libraries.main(["go", "list"]) == 1 and capsys.readouterr().out == ""


CARGO = """
[ "$*" = 'check --features sound --offline --keep-going --message-format=json' ] || exit 2
[ -x "$RUSTC_WRAPPER" ] && [ "$CARGO_TARGET_DIR" != "${CARGO_TARGET_DIR#$TMPDIR/}" ] || exit 3
echo x11 alsa >> "$DAODAN_PKG_CONFIG_MISSING"
cat <<'SAID'
%s
SAID
exit %d"""
SAID = [{"reason": "compiler-artifact", "target": {"name": "serde"}},
        {"reason": "build-script-executed", "package_id": "libxdo-sys", "linked_libs": ["xdo", "GL"], "linked_paths": []},
        {"reason": "build-script-executed", "package_id": "skia", "linked_libs": ["static=skia", "dylib=mpv"]},
        {"reason": "build-finished", "success": False}]


def test_cargo_says_what_its_build_scripts_link_and_a_failed_one_what_it_asked_pkg_config_for(tools, capsys):
    """**Example.** `alsa-sys` stops because pkg-config has no `alsa`, and `libxdo-sys` links `xdo` without asking."""
    said = "\n".join(json.dumps(one) for one in SAID)
    words = ("cargo", "check", "--features", "sound")
    tools(cargo=CARGO % (said, 101))
    assert named(capsys, *words) == ["x11.pc", "alsa.pc", "libxdo.so", "libmpv.so"]
    # every script passed: one that did without a module has another way to its library
    tools(cargo=CARGO % (said, 0))
    assert named(capsys, *words) == ["libxdo.so", "libmpv.so"]


def test_the_compiler_works_only_for_what_a_build_script_or_a_macro_needs(tmp_path):
    (tmp_path / "wrapper").write_text(native_libraries.SKIP, encoding="utf-8")
    def ran(*words, **env):
        done = subprocess.run(["sh", tmp_path / "wrapper", "echo", "ran", *words], capture_output=True, text=True,
                              env={"PATH": os.environ["PATH"], **env}, timeout=20)
        assert done.returncode == 0
        return done.stdout.startswith("ran")
    assert not ran("--crate-type", "lib", "--emit=dep-info,metadata", "-C", "opt-level=0")
    assert ran("--crate-type", "proc-macro", "--emit=dep-info,link") and ran("--emit=dep-info,metadata,link")
    assert ran("-vV") and ran("--emit=dep-info,metadata", CARGO_CFG_TARGET_ARCH="x86_64")  # a script's own trial


def test_the_build_scripts_run_without_root_s_rights(monkeypatch):
    """They are the project's code, and the preparation of a program with a window is root's, for APT."""
    seen, owned = [], []
    monkeypatch.setattr(native_libraries.os, "geteuid", lambda: 0)
    monkeypatch.setattr(native_libraries.os, "chown", lambda path, *user: owned.append(user))
    monkeypatch.setattr(native_libraries, "run", lambda argv, **_: seen.append(argv) or subprocess.CompletedProcess(argv, 0, ""))
    assert native_libraries.crates(["cargo", "check"]) == []
    assert seen[0][:6] == ["setpriv", "--reuid=65532", "--regid=65532", "--clear-groups", "--no-new-privs", "cargo"]
    assert owned == [(65532, 65532)]


def install(tmp_path: Path, asked: list[str], command: str) -> str:
    """What the preparation's lines say, with `command` in the place of `apt-get install`."""
    (tmp_path / "libraries.tsv").write_text("libmpv.so\tlibmpv-dev\nlibjack.so\tlibjack-dev libjack-jackd2-dev\n", encoding="utf-8")
    (tmp_path / "modules.tsv").write_text("alsa.pc\tlibasound2-dev\n", encoding="utf-8")
    lines = libraries.compiled(asked, command, str(tmp_path / "libraries.tsv"), str(tmp_path / "modules.tsv"))
    done = subprocess.run(["sh", "-c", "set -u\n" + "\n".join(lines)], capture_output=True, text=True, timeout=60,
                          env={**os.environ, "TMPDIR": str(tmp_path)})
    assert done.returncode == 0, done.stderr
    return done.stderr


def test_the_packages_come_from_both_tables_and_a_choice_or_an_unknown_name_is_a_line_of_the_log(tmp_path):
    said = install(tmp_path, ["printf '%s\\n' libmpv.so libjack.so", "printf '%s\\n' alsa.pc prefix.pc", "false"], "echo GOT")
    assert "GOT --no-remove libmpv-dev libasound2-dev\n" in said
    assert "libjack.so is in more than one package" in said and "prefix.pc is in no package" in said
    assert "the names a program asks for were not read" in said and preparation.missing(said) == []
    assert "GOT" not in install(tmp_path, ["true"], "echo GOT")


def test_a_package_that_apt_refuses_keeps_no_other_out(tmp_path):
    (tmp_path / "apt").write_text("#!/bin/sh\ncase \"$*\" in *libmpv*) exit 1 ;; esac\necho \"GOT $*\"\n", encoding="utf-8")
    (tmp_path / "apt").chmod(0o755)
    said = install(tmp_path, ["printf '%s\\n' libmpv.so alsa.pc"], str(tmp_path / "apt"))
    assert "GOT --no-remove libasound2-dev\n" in said
    [gap] = preparation.missing(said)
    assert (gap["kind"], gap["tool"]) == ("toolchain_unavailable", "libraries") and "libmpv-dev" in gap["detail"]


def test_a_program_with_a_window_asks_its_own_tool_in_its_folder_and_no_other_start_does():
    [asked] = go.native_libraries([TILL, TILL, {**TILL, "root": "api", "surface": "web"}, LABELS])
    assert asked.startswith("( cd /work/till && ") and " go list -e -deps -f " in asked and asked.endswith(" ./... )")
    [asked] = rust.native_libraries([LABELS, {**LABELS, "root": "sync", "surface": "web"}, TILL])
    assert asked.startswith("( cd /work/labels && ") and asked.endswith("native_libraries.py cargo check --features sound )")
    [plain] = rust.native_libraries([{**LABELS, "build": None}])
    assert plain.endswith("native_libraries.py cargo check )")
    files = {libraries.TABLE.name, libraries.PKGCONFIG.name, "native_libraries.py"}
    for one in (TILL, LABELS):
        assert set(display.plan(Path("."), {"apps": [one]})["inputs"]) == files
        lines = display.after_prepare([one])
        asks, scans = (next(n for n, line in enumerate(lines) if word in line) for word in ("native_libraries.py", "find /work "))
        assert 0 < asks < scans  # after the toolkit's own packages, before what the loader lacks
    window = {"root": "app", "surface": "desktop", "family": "dotnet", "argv": ["dotnet", "run"]}
    assert set(display.plan(Path("."), {"apps": [window]})["inputs"]) == {libraries.TABLE.name}
    assert "native_libraries.py" not in "\n".join(display.after_prepare([window]))
