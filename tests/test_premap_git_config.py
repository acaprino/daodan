"""Submodule exclusions come from the Git config syntax tree."""
from types import SimpleNamespace

import pytest

from daodan.core.premap import gitmodules


def _read(project, config):
    (project / ".gitmodules").write_text(config, encoding="utf-8")
    return gitmodules.run(SimpleNamespace(root=project))


def test_quoted_path_with_a_trailing_comment_and_unrelated_sections(tmp_path):
    submodule = tmp_path / "vendor" / "a # b"
    submodule.mkdir(parents=True)
    (submodule / "lib.c").write_text("", encoding="utf-8")
    config = ('[SubModule "one"]\n PATH = "vendor/a # b" ; trailing comment\n'
              '[include]\n path = other\n[core]\n path = ignored\n')
    assert _read(tmp_path, config) == {
        "facts": {"excluded": [{"path": "vendor/a # b/", "why": "submodule"}]}, "gaps": []}


@pytest.mark.parametrize("config", ['[submodule "x"]\n url = here\n', '[submodule "broken"\n path = lib\n'])
def test_missing_or_unreadable_path_never_excludes_the_section_name(tmp_path, config):
    out = _read(tmp_path, config)
    assert not out["facts"]["excluded"]
    [gap] = out["gaps"]
    assert gap["kind"] == "manifest_unreadable" and gap["detail"] and gap["remedy"]


def test_an_absolute_path_is_not_made_relative(tmp_path):
    out = _read(tmp_path, '[submodule "outside"]\n path = /vendor/other\n')
    assert not out["facts"]["excluded"]
    [gap] = out["gaps"]
    assert gap["kind"] == "submodule_outside_project" and gap["remedy"]
