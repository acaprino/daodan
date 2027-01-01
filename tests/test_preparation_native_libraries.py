"""The system libraries a program with a window is compiled with (`preparation/native_libraries.py`): what Go and Cargo
say of them before the build, and the packages the preparation installs. The tools are small scripts here; the real ones
run in Kiri (`benchmarks/window-starts/README.md`)."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shlex
import subprocess

import pytest

from daodan.core import preparation
from daodan.core.preparation import display, go, libraries, native_libraries, rust

TILL = {"root": "till", "surface": "desktop", "family": "go", "argv": ["go", "run", "."]}
LABELS = {"root": "labels", "surface": "desktop", "family": "cargo", "argv": ["cargo", "run", "--bin", "labels"],
          "build": {"runner": "cargo", "argv": ["cargo", "build", "--features", "sound"]}}
SOUND = ["labels", ["cargo", "check", "--features", "sound"]]


@pytest.fixture
def container(tmp_path, monkeypatch, capfd):
    """`container(questions, name=script)` runs the program with scripts first on the PATH and gives its output and what
    the scripts wrote in `$SAID`. The compiler has OpenGL and glibc's static `libdl.a`, and pkg-config has `gl` and what
    `apt-get` installed; `apt-get` refuses the packages in `REFUSED`. Ubuntu's own tables name the packages."""
    tools, said = tmp_path / "bin", tmp_path / "said"
    for folder in (tools, tmp_path / "work/till", tmp_path / "work/labels"):
        folder.mkdir(parents=True)
    monkeypatch.setenv("PATH", f"{tools}:{os.environ['PATH']}")
    monkeypatch.setenv("SAID", str(said))
    monkeypatch.setenv("CARGO_HOME", str(tmp_path / "cargo"))
    monkeypatch.setattr(native_libraries, "PKG_CONFIG", str(tools / "pkg-config"))

    def program(questions, refused="none", **scripts):
        monkeypatch.setenv("REFUSED", refused)
        said.write_text("", encoding="utf-8")
        for name, text in {
            "gcc": 'f=${1#-print-file-name=}; case $f in libGL.so|libdl.a) echo "/usr/lib/$f" ;; *) echo "$f" ;; esac',
            "pkg-config": '[ "$2" = gl ] || { [ "$2" = alsa ] && grep -q "apt-get .*libasound2-dev" "$SAID"; }',
            "chown": 'echo "chown $*" >> "$SAID"',
            "setpriv": 'while case $1 in --*) true ;; *) false ;; esac; do o="$o $1"; shift; done\n'
                       'echo "setpriv$o, $1 $2 $3, $5" >> "$SAID"; exec "$@"',
            "apt-get": 'shift 6; for one; do case "$one" in $REFUSED) exit 1 ;; esac; done; echo "apt-get $*" >> "$SAID"',
            **scripts}.items():
            (tools / name).write_text(f"#!/bin/sh\n{text}\n", encoding="utf-8")
            (tools / name).chmod(0o755)
        native_libraries.main(str(tmp_path / "work"), str(libraries.TABLE.parent), questions)
        return capfd.readouterr().out, said.read_text(encoding="utf-8").splitlines()
    return program


def installed(said: list[str]) -> list[str]:
    return [line.removeprefix("apt-get --no-remove ") for line in said if line.startswith("apt-get ")]


def test_go_says_the_libraries_of_the_cgo_lines_and_the_packages_of_those_the_image_lacks_go_in(container):
    """**Example.** The till's package `player` has `#cgo LDFLAGS: -lmpv`: `libmpv.so` is `libmpv-dev`'s."""
    said, ran = container([["till", ["go", "list"]]], go="""[ "${PWD##*/}" = till ] && echo asked >> "$SAID"
printf '%s\\n' gl.pc alsa.pc -lGL -L/opt/homebrew/lib -lmpv -ldl -lmpv -Wl,-rpath=/x /till/libsum.a -lwgpu_native""")
    assert ran == ["asked", "apt-get --no-remove libasound2-dev libmpv-dev"]  # asked once: it answered
    assert "libwgpu_native.so is in no package" in said and "libdl" not in said and preparation.missing(said) == []


def test_a_name_in_more_than_one_package_is_a_line_of_the_log_and_nothing_goes_in(container):
    said, ran = container([["till", ["go", "list"]]], go="echo haisrt.pc")
    assert ran == [] and "haisrt.pc is in more than one package: libsrt-gnutls-dev libsrt-openssl-dev" in said


# A build script asks for one module after another and stops at the first that is not there, as that of ffmpeg-sys-next.
CARGO = """
[ "$*" = 'check --features sound --keep-going --message-format=json-render-diagnostics' ] && [ "$CARGO_NET_OFFLINE" = true ] || exit 2
[ -x "$RUSTC_WRAPPER" ] && [ "$CARGO_TARGET_DIR" = "$TMPDIR/target" ] || exit 3
printf '%s\\n' '{"reason": "compiler-artifact", "target": {"name": "serde"}}' \
 '{"reason": "build-script-executed", "linked_libs": ["GL", "static=skia", "dylib=xdo"], "linked_paths": []}'
echo x-none >> "$DAODAN_PKG_CONFIG_MISSING"
for one in alsa:libasound2-dev libavcodec:libavcodec-dev; do
  grep -q "apt-get .*${one#*:}" "$SAID" || { echo ${one%:*} >> "$DAODAN_PKG_CONFIG_MISSING"; exit ${STOPS:-101}; }
done"""


def test_cargo_is_asked_again_after_each_installation_until_its_build_scripts_pass(container):
    """**Example.** `alsa-sys` stops because pkg-config has no `alsa`, and `libxdo-sys` links `xdo` without asking."""
    said, ran = container([SOUND], cargo=CARGO)
    assert installed(ran) == ["libasound2-dev libxdo-dev", "libavcodec-dev"]
    assert "x-none.pc is in no package" in said and "skia" not in said


def test_a_module_that_a_build_script_did_without_is_not_installed(container, monkeypatch):
    monkeypatch.setenv("STOPS", "0")  # it passes, and has another way to ALSA
    said, ran = container([SOUND, ["till", ["cargo", "check"]]], cargo=CARGO)  # the second fails for another reason
    assert installed(ran) == ["libxdo-dev"] and "alsa" not in said


def test_the_build_scripts_have_no_root_s_rights_and_the_copy_is_theirs_for_the_question_alone(container, tmp_path):
    """They are the project's code, and the preparation of a program with a window is root's, for APT. The time limit is
    the same user's: root has no `CAP_KILL` there."""
    _, ran = container([SOUND], cargo="exit 101")
    work, owner = tmp_path / "work", os.stat(tmp_path / "work")
    assert ran == [
        f"chown -Rh 65532:65532 {work}",
        "setpriv --reuid=65532 --regid=65532 --clear-groups --no-new-privs, timeout -k 30, cargo",
        f"chown -Rh {owner.st_uid}:{owner.st_gid} {work}"]


def test_the_build_scripts_user_may_read_every_source_of_a_crate_and_nothing_else_of_cargo_s(container, tmp_path):
    """**Example.** The `lib.rs` of `fnv` 1.0.7 is `rw-r-----` in its package, and Cargo unpacks it so."""
    source, login = tmp_path / "cargo/registry/src/index/fnv-1.0.7/lib.rs", tmp_path / "cargo/credentials.toml"
    source.parent.mkdir(parents=True)
    for file in (source, login):
        file.touch()
        file.chmod(0o640)
    container([SOUND], cargo=f'[ -n "$(find {source} -perm -004)" ] && echo readable >> "$SAID"')
    assert "readable" in (tmp_path / "said").read_text(encoding="utf-8")
    assert [oct(file.stat().st_mode)[-3:] for file in (source, login)] == ["644", "640"]


def test_a_question_that_does_not_end_is_stopped_and_the_others_go_on(container, monkeypatch):
    monkeypatch.setattr(native_libraries, "LIMIT", 0)
    _, ran = container([SOUND, ["till", ["go", "list"]]], cargo="exec sleep 60", go="echo -lmpv")
    assert installed(ran) == ["libmpv-dev"]


def test_each_package_that_apt_refuses_is_a_gap_and_keeps_no_other_out(container):
    said, ran = container([["till", ["go", "list"]]], refused="lib[mx]*", go="printf '%s\\n' alsa.pc -lmpv -lxdo")
    assert installed(ran) == ["libasound2-dev"]
    gaps = preparation.missing(said)
    assert [(gap["kind"], gap["tool"]) for gap in gaps] == [
        ("toolchain_unavailable", "libmpv-dev"), ("toolchain_unavailable", "libxdo-dev")]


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


def test_a_program_with_a_window_asks_its_own_tool_in_its_folder_and_no_other_start_does():
    [(root, command)] = go.native_libraries([TILL, TILL, {**TILL, "root": "api", "surface": "web"}, LABELS])
    assert root == "till" and command == ["go", "list", "-e", "-deps", "-f", go.CGO, "./..."]
    tagged = {**TILL, "build": {"argv": ["go", "build", "-tags", "video", "."]}}
    assert go.native_libraries([tagged])[0][1][4:6] == ["-tags", "video"]
    assert go.native_libraries([{**TILL, "argv": ["go", "run", "-tags=video", "."]}])[0][1][4:6] == ["-tags=video", "-f"]
    assert rust.native_libraries([LABELS, {**LABELS, "root": "sync", "surface": "web"}, TILL]) == [("labels", SOUND[1])]
    alone = {**LABELS, "build": None, "argv": ["cargo", "run", "--features", "gui", "--", "--window"]}
    assert rust.native_libraries([alone]) == [("labels", ["cargo", "check", "--features", "gui"])]


def test_the_preparation_asks_after_the_toolkit_and_before_what_the_loader_lacks():
    files = {libraries.TABLE.name, libraries.PKGCONFIG.name, "native_libraries.py"}
    for one, asked in ((TILL, go), (LABELS, rust)):
        assert set(display.plan(Path("."), {"apps": [one]})["inputs"]) == files
        lines = display.after_prepare([one])
        asks, scans = (next(n for n, line in enumerate(lines) if word in line) for word in ("native_libraries.py", "find /work "))
        assert 0 < asks < scans
        words = shlex.split(lines[asks])
        assert words[:5] == ["/usr/bin/python3", "-Iu", "/daodan/state/in/native_libraries.py", "/work", "/daodan/state/in"]
        assert json.loads(words[5]) == [list(question) for question in asked.native_libraries([one])]
    window = {"root": "app", "surface": "desktop", "family": "dotnet", "argv": ["dotnet", "run"]}
    assert set(display.plan(Path("."), {"apps": [window]})["inputs"]) == {libraries.TABLE.name}
    assert "native_libraries.py" not in "\n".join(display.after_prepare([window]))
