"""The system packages a build asks pkg-config for: the wrapper that records the modules the image's pkg-config does
not find, and the gaps that name their packages."""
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


def test_the_gaps_name_the_package_of_each_module_pkg_config_did_not_find(tmp_path, monkeypatch):
    monkeypatch.setattr(pkgconfig.libraries, "PKGCONFIG", tmp_path / "table.tsv")
    (tmp_path / "table.tsv").write_text(TABLE, encoding="utf-8")
    (tmp_path / pkgconfig.RECORD).write_text("dbus-1\nprefix\ntwice\n", encoding="utf-8")
    assert pkgconfig.gaps(tmp_path) == [
        {"kind": "system_package_unavailable", "detail": "pkg-config did not find dbus-1: Ubuntu ships it in libdbus-1-dev"},
        {"kind": "system_package_unavailable", "detail": "pkg-config did not find twice: Ubuntu ships it in "
                                                         "libtwice-dev or libtwice-alt-dev, a choice Daodan does not make"},
    ]
    assert pkgconfig.gaps(tmp_path / "none") == []


def test_the_wrapper_is_written_in_every_preparation():
    prepare, _ = runner.build_scripts({"apps": [], "toolchains": []}, [])
    assert f"\n{pkgconfig.SETUP}\n" in prepare
    assert f"{base.T}/bin/pkg-config" in pkgconfig.SETUP
