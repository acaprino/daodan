"""The programs with a window that Daodan installs before it starts them (`display.installed`): those CMake and Meson
build, and the scripts Meson installs, with the typelibs their sources ask of GObject Introspection."""
from __future__ import annotations

import configparser
from pathlib import Path
import subprocess

from daodan.core.dynamic import runner
from daodan.core.preparation import cmake, display, meson, system_packages, typelibs

SHOPS = Path(__file__).parent / "fixtures/desktop-languages"


def start(argv, tool="meson", surface="desktop", root="."):
    build = {"meson": ["meson", "compile", "-C", "/daodan/state/build/shop"],
             "cmake": ["cmake", "--build", "/daodan/state/build/shop", "--target", "till"]}[tool]
    manifest = {"meson": "meson.build", "cmake": "CMakeLists.txt"}[tool]
    declared = manifest if root == "." else f"{root}/{manifest}"
    return {"root": root, "mode": "run", "runner": tool, "family": tool, "argv": argv, "declared_in": f"{declared}#till",
            "port": None, "needs_build": True, **({"surface": surface} if surface else {}),
            "build": {"root": root, "runner": tool, "argv": build, "declared_in": declared}}


def test_a_program_with_a_window_starts_after_the_installation_its_build_tool_declares():
    """**Example.** `shop-till` reads its settings from the schema `meson install` copies and compiles in
    `/usr/share/glib-2.0/schemas`. Daodan runs that installation, then `shop-till`. A console program of the same
    build starts as it is."""
    for tool, module, install in (("meson", meson, "meson install --no-rebuild -C /daodan/state/build/shop"),
                                  ("cmake", cmake, "cmake --install /daodan/state/build/shop")):
        shell, flag, script, *rest = module.command_argv(start(["/daodan/state/build/shop/till", "--new"], tool))
        assert (shell, flag, rest) == ("sh", "-c", ["sh", "/daodan/state/build/shop/till", "--new"])
        assert script.startswith(f"said=$({install} 2>&1) || ") and script.endswith('exec "$@"')
        assert module.command_argv(start(["/daodan/state/build/shop/stock"], tool, surface=None)) is None
    # the build keeps its own command
    assert meson.command_argv(start([])["build"])[:2] == ["sh", "-c"] and cmake.command_argv(start([], "cmake")["build"]) is None


def test_an_installation_that_fails_says_why_and_the_program_starts():
    """The app's log then holds the end of what the installation printed; one that passes adds nothing to it."""
    def run(install):
        argv = display.installed({"surface": "desktop", "argv": ["printf", "%s|", "window", "two words"]}, install)
        return subprocess.run(argv, capture_output=True, text=True)

    failed = run(["sh", "-c", "seq 30; echo 'no schema compiler' >&2; exit 3"])
    assert (failed.returncode, failed.stdout) == (0, "window|two words|")
    assert failed.stderr.splitlines()[0] == "12" and failed.stderr.splitlines()[-1] == "no schema compiler"
    passed = run(["echo", "Installing till"])
    assert (passed.returncode, passed.stdout, passed.stderr) == (0, "window|two words|", "")


def test_a_script_meson_installs_has_ubuntu_s_python_its_interpreter_and_its_typelibs_before_the_configure(tmp_path):
    """**Example.** `src/till.py` says `gi.require_version("Gtk", "4.0")` and `src/till.js` imports
    `gi://Gtk?version=4.0`. The preparation installs `gir1.2-gtk-4.0`; a compiled program, whose linker checked its
    libraries, asks for none."""
    (tmp_path / "src").mkdir()
    (tmp_path / "meson.build").write_text("project('shop')", encoding="utf-8")
    (tmp_path / "src/till.js").write_text("import Gtk from 'gi://Gtk?version=4.0';\n", encoding="utf-8")
    (tmp_path / "src/scan.py").write_text('import gi\ngi.require_version("GtkSource", "5")\n', encoding="utf-8")

    def prepared(one):
        planned = {"apps": [one], "toolchains": []}
        own = runner.restored(tmp_path, planned)
        return own, runner.build_scripts(planned, [], own)[0]

    own, script = prepared(start(["/usr/bin/shop-till"]))
    installed = system_packages.checked_install([*meson.POST_INSTALL, "gir1.2-gtk-4.0", "gir1.2-gtksource-5"], recommends=False)
    setup = f"meson setup --prefix=/usr --wrap-mode nodownload --buildtype=debug --native-file {meson.NATIVE} "
    assert own["keep_root"] and installed in script
    assert script.index(installed) < script.index(meson.PYTHON) < script.index(meson.GJS) < script.index(setup)

    own, script = prepared(start(["/daodan/state/build/shop/till"]))
    assert own["keep_root"] and system_packages.checked_install(meson.POST_INSTALL, recommends=False) in script
    assert "--native-file" not in script and meson.GJS not in script and "gir1.2-gtk-4.0" not in script

    own, script = prepared(start(["/daodan/state/build/shop/stock"], surface=None))
    assert not own.get("keep_root") and "gtk-update-icon-cache" not in script


def test_a_script_gets_only_what_the_sources_of_its_own_build_ask_and_the_log_names_what_ubuntu_does_not_have(tmp_path):
    """**Example.** `till/meson.build` installs the script, and `till/till.py` asks for a library of the shop itself, which
    no package of Ubuntu has: the log names it. `report/report.py`, in another build, asks for GTK 3: the till does not
    get it."""
    for folder, namespace, version in (("till", "ShopStock", "1"), ("report", "Gtk", "3.0")):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / "meson.build").write_text("project('shop')", encoding="utf-8")
        (tmp_path / folder / f"{folder}.py").write_text(f'gi.require_version("{namespace}", "{version}")\n', encoding="utf-8")
    one = start(["/usr/bin/shop-till"], root="till")
    plan = meson.plan(tmp_path, {"apps": [one]})
    unknown, install = plan["setup"]
    assert "DAODAN-LIBRARIES ShopStock-1.typelib is in no single package" in unknown
    assert "gir1.2" not in install and "DAODAN-MISSING meson-install@ubuntu" in install
    assert plan["hosts"] == system_packages.ARCHIVES  # what the installation runs comes from there


def test_a_script_gets_ubuntu_s_python_and_the_interpreter_gjs_1_0_names(tmp_path):
    """The lines the preparation runs, with the paths of the container moved to `tmp_path`."""
    def run(line):
        subprocess.run(["sh", "-c", line], check=True, capture_output=True)

    native = tmp_path / "native.ini"
    run(meson.PYTHON.replace(meson.NATIVE, str(native)))
    machine = configparser.ConfigParser()
    machine.read(native, encoding="utf-8")
    assert machine["binaries"]["python"] == "'/usr/bin/python3'"

    gjs, installed = tmp_path / "gjs", tmp_path / "installed"
    (config := tmp_path / "pkg-config").write_text(
        f'#!/bin/sh\n[ "$*" = "--variable=gjs_console gjs-1.0" ] && echo {gjs}\n', encoding="utf-8")
    config.chmod(0o755)
    line = meson.GJS.replace("/usr/bin/pkg-config", str(config)).replace(
        system_packages.checked_install(["gjs"], recommends=False), f"touch {installed}")
    run(line)
    assert installed.exists()  # its development package is there, the interpreter is not
    installed.unlink()
    gjs.write_text("#!/bin/sh\n", encoding="utf-8")
    gjs.chmod(0o755)
    run(line)
    assert not installed.exists()


def test_the_typelibs_are_read_from_the_syntax_tree_of_python_and_of_javascript_modules(tmp_path):
    (tmp_path / "till.js").write_text(
        "import Gtk from 'gi://Gtk?version=4.0';\nimport Gio from 'gi://Gio';\nimport { Soup } from \"gi://Soup?version=3.0\";\n"
        "// import Old from 'gi://Old?version=1.0';\nconst text = 'gi://Text?version=2.0';\n"
        "import web from 'https://Web?version=1.0';\nimport bad from 'gi://[?version=1';\nimport odd from 'gi://A b?version=1';\n",
        encoding="utf-8")
    (tmp_path / "till.py").write_text('import gi\ngi.require_version("Adw", "1")\n', encoding="utf-8")
    (tmp_path / "notes.md").write_text("import Gdk from 'gi://Gdk?version=4.0'", encoding="utf-8")
    assert typelibs.asked(tmp_path, ["till.js", "till.py", "notes.md", "gone.js", "../out.js"]) == [
        "Adw-1.typelib", "Gio-2.0.typelib", "Gtk-4.0.typelib", "Soup-3.0.typelib"]


def test_an_import_with_no_version_asks_the_only_one_ubuntu_has(tmp_path):
    """**Example.** `import Adw from 'gi://Adw'`: Ubuntu 24.04 has libadwaita 1 alone, and `gir1.2-adw-1` is installed.
    It has three versions of Gdk, and GTK's own package brings the right one."""
    (tmp_path / "till.js").write_text(
        "import Adw from 'gi://Adw';\nimport Gdk from 'gi://Gdk';\nimport Own from 'gi://OwnShop';\n", encoding="utf-8")
    assert typelibs.packages(tmp_path, ["till.js"]) == (["gir1.2-adw-1"], [])


def test_the_shops_that_prove_it_ask_the_typelib_no_package_of_their_configure_brings():
    """The two shops of the real proof (`tests/test_desktop_languages.py`) state GTK 4 in their sources alone."""
    for name, source in (("meson-python", "src/till.py"), ("meson-gjs", "src/till.js")):
        packages, unknown = typelibs.packages(SHOPS / name, [source])
        assert "gir1.2-gtk-4.0" in packages and not unknown
