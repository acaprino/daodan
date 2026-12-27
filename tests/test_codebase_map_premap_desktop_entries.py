"""The window a desktop menu entry (`*.desktop`) declares for a program the pre-map starts."""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from daodan.core import premap, snapshot
from daodan.core.module_inventory import StaleSource
from daodan.core.premap import desktop_entries, python_build

ENTRY = "[Desktop Entry]\nType=Application\nName=Shop\nName[it]=Negozio\nExec=shop %U\nTerminal=false\n"
SCRIPTS = '[project]\nname = "shop"\nversion = "1"\n[project.scripts]\nshop = "shop:main"\nshop-stock = "shop:stock"\n'


def surfaces(tmp_path, files: dict[str, str]) -> dict[str, dict]:
    """The starts of a Python project with two programs and `files`, by program, from the whole pre-map."""
    project = tmp_path / "project"
    for rel, text in {"pyproject.toml": SCRIPTS, "shop/__init__.py": "", **files}.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return {start["runner"]: start for start in premap.write(manifest, sources=(python_build,))["starts"]}


@pytest.mark.parametrize("name, text", [
    ("data/shop.desktop", ENTRY),
    ("data/org.example.Shop.desktop.in.in", ENTRY.replace("Exec=shop", 'Exec="@bindir@/shop"')),
    ("data/shop.desktop", ENTRY.replace(" %U", "") + "\n[Desktop Action New]\nName=New\nExec=shop --new\n")])
def test_an_entry_that_runs_the_program_alone_puts_its_start_on_the_desktop_surface(tmp_path, name, text):
    """The menu opens `shop` in a window, from the file or a template of it; `shop-stock`, which no entry runs, stays as
    the project's script states it."""
    starts = surfaces(tmp_path, {name: text})
    assert (starts["shop"]["surface"], starts["shop"]["surface_declared_in"]) == ("desktop", name)
    assert "surface" not in starts["shop-stock"]


@pytest.mark.parametrize("text", [
    ENTRY.replace("Terminal=false", "Terminal=true"),  # writes in a terminal
    ENTRY.replace("shop %U", "shop --settings %U"),  # an option, a subcommand: another thing than the start does
    ENTRY.replace("shop %U", "shop serve"),
    ENTRY.replace("shop %U", "env GDK_BACKEND=x11 shop"),  # another program runs it
    ENTRY.replace("shop %U", "@BIN@ %U"),  # a template's variable, or its own syntax
    ENTRY.replace("shop %U", "{{ 'shop"),
    ENTRY.replace("Exec=shop %U\n", ""),
    ENTRY + "NoDisplay=true\n",  # a background service
    ENTRY + "Hidden=true\n",
    ENTRY.replace("Application", "Link"),
    "Exec=shop\n"])  # no group: another kind of file
def test_an_entry_that_does_not_open_the_program_s_window_says_nothing(tmp_path, text):
    assert "surface" not in surfaces(tmp_path, {"shop.desktop": text})["shop"]


def test_the_entries_name_the_programs_that_a_folder_s_build_opens_and_no_variable_of_a_template():
    texts = {"desk/till.desktop.in": ENTRY.replace("shop", "@CMAKE_INSTALL_FULL_BINDIR@/till"),
             "labels/a.desktop": ENTRY.replace("shop", "labels"), "b.desktop.in": ENTRY.replace("shop", "desk-@KIND@"),
             "c.desktop.in": ENTRY.replace("shop", "${DESK}")}
    opened = desktop_entries.programs(SimpleNamespace(files=[*texts], text=texts.__getitem__))
    assert opened == {"till": "desk/till.desktop.in", "labels": "labels/a.desktop"}
    assert [desktop_entries.opens(opened, folder) for folder in (".", "desk", "server")] == [
        {"opens": ["till", "labels"]}, {"opens": ["till"]}, {}]


def test_two_entries_of_one_program_that_disagree_about_the_terminal_say_nothing(tmp_path):
    starts = surfaces(tmp_path, {"a.desktop": ENTRY, "b.desktop": ENTRY.replace("Terminal=false", "Terminal=true")})
    assert "surface" not in starts["shop"]


def test_an_entry_changed_after_the_snapshot_says_nothing():
    """The other entry, still the snapshot's, holds."""
    def text(rel):
        if rel == "changed.desktop":
            raise StaleSource("source changed since the snapshot")
        return ENTRY.replace("shop", "stock")

    record = {"starts": [{"root": ".", "argv": ["shop"]}, {"root": ".", "argv": ["stock"]}]}
    desktop_entries.attach(record, SimpleNamespace(files=["changed.desktop", "stock.desktop"], text=text))
    assert [start.get("surface") for start in record["starts"]] == [None, "desktop"]


@pytest.mark.parametrize("start, found", [
    ({"argv": ["cargo", "run", "--bin", "shop"]}, True),
    ({"argv": ["cargo", "run", "--bin", "shop", "--", "serve"]}, False),  # its systemd service's subcommand
    ({"argv": ["go", "run", "./cmd/desk"], "program": "shop"}, True),
    ({"argv": ["go", "run", "./cmd/shop"]}, False),  # the go command named no file
    ({"argv": ["dotnet", "run", "--project", "Desk.csproj"], "program": "shop"}, True),
    ({"argv": ["bazel", "run", "//desk:shop"]}, True),
    ({"argv": ["/daodan/build/src/shop"]}, True),  # CMake's, Meson's and Autotools' executables
    ({"argv": ["npm", "run", "shop"]}, False),
    ({"image": {"image": "shop"}}, False)])
def test_the_program_of_a_start_is_read_from_its_command(start, found):
    record = {"starts": [dict(start)]}
    desktop_entries.attach(record, SimpleNamespace(files=["shop.desktop"], text=lambda rel: ENTRY))
    assert record["starts"] == [{**start, **({"surface": "desktop", "surface_declared_in": "shop.desktop"} if found else {})}]


def test_a_surface_a_source_states_stays_and_one_inferred_from_imports_becomes_declared():
    """`reaches` marks what an import suggests, which the UI detector can overrule; the entry is the project's word."""
    stated, inferred = ({"argv": ["shop"], "surface": "webview"},
                        {"argv": ["shop"], "surface": "desktop", "reaches": {"tech": "winit"}})
    record = {"starts": [stated, inferred]}
    desktop_entries.attach(record, SimpleNamespace(files=["shop.desktop"], text=lambda rel: ENTRY))
    assert record["starts"] == [stated, {"argv": ["shop"], "surface": "desktop", "surface_declared_in": "shop.desktop"}]
