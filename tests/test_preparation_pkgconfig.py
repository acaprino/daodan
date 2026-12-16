"""The system packages a build asks pkg-config for: the wrapper that records the modules the image's pkg-config does
not find, and the runs again with their packages installed in the preparation."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess

from daodan.core.dynamic import runner
from daodan.core.preparation import base, pkgconfig

# The image's pkg-config, as far as the wrapper sees it: it knows `glib-2.0` alone.
IMAGE_PKG_CONFIG = """\
#!/bin/sh
set -f
for word in "$@"; do
  case $word in -*) continue ;; esac
  for name in $word; do
    case $name in glib-2.0|'>='|[0-9]*) ;; *) echo "Package $name was not found in the pkg-config search path" >&2; exit 1 ;; esac
  done
done
case " $* " in *" --exists "*) ;; *) echo "-lglib-2.0" ;; esac
"""
TABLE = """\
# a header line
alsa.pc\tlibasound2-dev
dbus-1.pc\tlibdbus-1-dev
gdk-3.0.pc\tlibgtk-3-dev
twice.pc\tlibtwice-dev libtwice-alt-dev
"""


def wrapped(tmp_path: Path, *arguments: str) -> subprocess.CompletedProcess:
    real, out = tmp_path / "pkg-config.real", tmp_path / "out"
    real.write_text(IMAGE_PKG_CONFIG, encoding="utf-8")
    real.chmod(0o755)
    out.mkdir(exist_ok=True)
    setup = (pkgconfig.SETUP.replace(pkgconfig.IMAGE_PKG_CONFIG, str(real)).replace(f"{base.OUT}/", f"{out}/")
             .replace(base.T, str(tmp_path / "tools")))
    subprocess.run(["sh", "-c", setup], check=True, timeout=30)  # the preparation's line that writes the wrapper
    return subprocess.run([str(tmp_path / "tools" / "bin" / "pkg-config"), *arguments], capture_output=True,
                          text=True, timeout=30, env={**os.environ, "LC_ALL": "C"})


def test_the_wrapper_answers_as_the_image_s_pkg_config_and_records_what_it_did_not_find(tmp_path):
    found = wrapped(tmp_path, "--libs", "--cflags", "glib-2.0")
    assert (found.returncode, found.stdout) == (0, "-lglib-2.0\n")
    assert not (tmp_path / "out" / pkgconfig.RECORD).exists()
    lacked = wrapped(tmp_path, "--libs", "--cflags", "dbus-1", "dbus-1 >= 1.6", "glib-2.0")
    assert lacked.returncode == 1 and "was not found" in lacked.stderr
    recorded = (tmp_path / "out" / pkgconfig.RECORD).read_text(encoding="utf-8").split()
    assert "dbus-1" in recorded and "glib-2.0" not in recorded


def test_only_words_the_table_holds_are_modules(tmp_path, monkeypatch):
    monkeypatch.setattr(pkgconfig.libraries, "PKGCONFIG", tmp_path / "table.tsv")
    (tmp_path / "table.tsv").write_text(TABLE, encoding="utf-8")
    (tmp_path / pkgconfig.RECORD).write_text("dbus-1\ndbus-1\n>=\n1.6\nprefix\nalsa\n", encoding="utf-8")
    assert pkgconfig.missing(tmp_path) == ["dbus-1", "alsa"]


def test_a_stopped_run_runs_again_with_the_packages_until_none_is_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(pkgconfig.libraries, "PKGCONFIG", tmp_path / "table.tsv")
    (tmp_path / "table.tsv").write_text(TABLE, encoding="utf-8")
    back = tmp_path / "out"
    lacking = [["dbus-1"], ["gdk-3.0", "twice"], []]  # a build stops at the first module: the next shows next
    asked = []

    def start(packages: list[str]) -> dict:
        asked.append(list(packages))
        back.mkdir(exist_ok=True)
        (back / pkgconfig.RECORD).write_text("\n".join(lacking[len(asked) - 1]), encoding="utf-8")
        return {"state": "done"}

    result, gaps = pkgconfig.runs(start, back, lambda: bool(lacking[len(asked) - 1]))
    assert asked == [[], ["libdbus-1-dev"], ["libdbus-1-dev", "libgtk-3-dev"]]
    assert result == {"state": "done"} and [gap["kind"] for gap in gaps] == ["system_package_unavailable"]
    assert "twice" in gaps[0]["detail"] and "libtwice-alt-dev" in gaps[0]["detail"]


def test_a_module_a_build_only_probes_for_costs_no_run(tmp_path, monkeypatch):
    monkeypatch.setattr(pkgconfig.libraries, "PKGCONFIG", tmp_path / "table.tsv")
    (tmp_path / "table.tsv").write_text(TABLE, encoding="utf-8")
    asked = []

    def start(packages: list[str]) -> dict:
        asked.append(packages)
        (tmp_path / pkgconfig.RECORD).write_text("alsa\n", encoding="utf-8")
        return {"state": "done"}

    assert pkgconfig.runs(start, tmp_path, lambda: False) == ({"state": "done"}, []) and asked == [[]]


def test_runs_stop_after_the_last_one_again_and_name_the_package(tmp_path, monkeypatch):
    monkeypatch.setattr(pkgconfig.libraries, "PKGCONFIG", tmp_path / "table.tsv")
    (tmp_path / "table.tsv").write_text(TABLE, encoding="utf-8")
    back, modules, asked = tmp_path / "out", iter(["dbus-1", "gdk-3.0", "alsa", "alsa"]), []

    def start(packages: list[str]) -> dict:
        asked.append(packages)
        back.mkdir(exist_ok=True)
        (back / pkgconfig.RECORD).write_text(next(modules), encoding="utf-8")
        return {"state": "done"}

    _, gaps = pkgconfig.runs(start, back, lambda: True)
    assert len(asked) == pkgconfig.AGAIN + 1
    assert gaps == [{"kind": "system_package_unavailable",
                     "detail": f"pkg-config did not find alsa after {pkgconfig.AGAIN} runs more; its package is "
                               "libasound2-dev"}]


def test_the_packages_install_as_root_in_the_preparation_and_the_wrapper_is_in_every_one():
    assert pkgconfig.install([]) == []
    line, = pkgconfig.install(["libdbus-1-dev", "libgtk-3-dev"])
    assert "install -y --no-install-recommends --no-remove libdbus-1-dev libgtk-3-dev" in line
    assert "DAODAN-MISSING pkg-config@ubuntu" in line
    prepare, _ = runner.build_scripts({"apps": [], "toolchains": []}, [])
    assert f"\n{pkgconfig.SETUP}\n" in prepare
    assert f"{base.T}/bin/pkg-config" in pkgconfig.SETUP
