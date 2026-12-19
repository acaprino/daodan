"""The pre-map's `tsc` source: an alias a tsconfig inherits is resolved from the folder TypeScript resolves it from.

`tsc --showConfig` prints `paths` as written, whatever file they come from, and TypeScript resolves them from its
`baseUrl`, else from the folder of the tsconfig whose `paths` it keeps: the answers here are what tsc and TypeScript's
`getPathsBasePath` give for these files (TypeScript 6.0).
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import container_runner  # noqa: E402
from daodan.core.premap import tsc  # noqa: E402


def context(files: dict) -> SimpleNamespace:
    texts = {rel: text if isinstance(text, str) else json.dumps(text) for rel, text in files.items()}
    return SimpleNamespace(inventory=SimpleNamespace(files=sorted(texts), headers=dict.fromkeys(texts, {}),
                                                     text=texts.__getitem__))


def answers(commands: list, shown: dict, bases: dict) -> list[dict]:
    """tsc's `shown` configuration for each tsconfig, and TypeScript's `bases`, the folder each one's `paths` resolve
    from, for the one command that asks it of every tsconfig."""
    asked = len(tsc.BASES)
    return [{"returncode": 0, "stderr": "", "stdout": json.dumps(
        {file: bases.get(file) for file in command["argv"][asked:]} if command["argv"][:asked] == tsc.BASES
        else shown[tsc._join(command["cwd"], command["argv"][-1])])} for command in commands]


def stated(files: dict, shown: dict, bases: dict) -> dict:
    """The aliases each unit gets, by its folder, when tsc shows `shown` for the tsconfigs of `files`."""
    given = context(files)
    commands = tsc.commands(given)
    read = tsc.read(given, commands, answers(commands, shown, bases))
    assert not read["gaps"], read["gaps"]
    return {unit["root"]: unit["config"].get("paths") for unit in read["facts"]["units"]}


def test_an_alias_a_generated_tsconfig_writes_is_resolved_from_that_file():
    """SvelteKit: the root tsconfig extends `.svelte-kit/tsconfig.json`, which the install generates and the
    snapshot does not hold; its `$lib` is `../src/lib` from there."""
    files = {"package.json": {"name": "notes"},
             "tsconfig.json": {"extends": "./.svelte-kit/tsconfig.json", "compilerOptions": {"strict": True}}}
    shown = {"tsconfig.json": {"compilerOptions": {"strict": True, "paths": {
        "$lib": ["../src/lib"], "$lib/*": ["../src/lib/*"]}}}}
    bases = {"tsconfig.json": ".svelte-kit"}
    assert stated(files, shown, bases) == {".": {"$lib": ["src/lib"], "$lib/*": ["src/lib/*"]}}


def test_an_alias_a_base_tsconfig_writes_is_resolved_from_the_base_through_the_chain():
    files = {"package.json": {"name": "root"}, "packages/web/package.json": {"name": "web"},
             "tsconfig.base.json": '{\n  // shared\n  "compilerOptions": {"paths": {"@acme/*": ["packages/*/src"]}}\n}',
             "packages/tsconfig.shared.json": {"extends": "../tsconfig.base"},
             "packages/web/tsconfig.json": {"extends": "../tsconfig.shared.json", "include": ["src"]}}
    inherited = {"compilerOptions": {"paths": {"@acme/*": ["packages/*/src"]}}}
    shown = {"tsconfig.base.json": inherited, "packages/tsconfig.shared.json": inherited,
             "packages/web/tsconfig.json": inherited}
    assert stated(files, shown, dict.fromkeys(shown, ".")) == {".": {"@acme/*": ["packages/*/src"]},
                                                               "packages/web": {"@acme/*": ["packages/*/src"]}}


def test_an_alias_a_tsconfig_writes_itself_or_under_a_base_url_stays_where_it_was():
    files = {"web/package.json": {"name": "web"},
             "web/tsconfig.json": {"extends": "../base.json", "compilerOptions": {"paths": {"@/*": ["./src/*"]}}},
             "api/package.json": {"name": "api"},
             "api/tsconfig.json": {"extends": "@tsconfig/node20/tsconfig.json"}}
    shown = {"web/tsconfig.json": {"compilerOptions": {"paths": {"@/*": ["./src/*"]}}},
             "api/tsconfig.json": {"compilerOptions": {"baseUrl": "./lib", "paths": {"~/*": ["*"]}}}}
    bases = {"web/tsconfig.json": "web", "api/tsconfig.json": "api/lib"}
    assert stated(files, shown, bases) == {"web": {"@/*": ["web/src/*"]}, "api": {"~/*": ["api/lib/*"]}}


def test_an_alias_of_an_array_extends_is_resolved_from_the_entry_typescript_keeps_it_from():
    """TypeScript 5's array `extends`: a later entry overrides an earlier one, also one the snapshot does not hold
    (SvelteKit's generated tsconfig after the shared base), and TypeScript names the folder its `paths` come from;
    every tsconfig is asked in one command, from the project's root."""
    files = {"package.json": {"name": "root"}, "apps/web/package.json": {"name": "web"},
             "tsconfig.base.json": {"compilerOptions": {"paths": {"@lib/*": ["libs/*"]}}},
             "apps/web/tsconfig.json": {"extends": ["../../tsconfig.base.json", "./.svelte-kit/tsconfig.json"]}}
    commands = tsc.commands(context(files))
    assert commands[-1] == {"tool": "tsc", "argv": [*tsc.BASES, "apps/web/tsconfig.json", "tsconfig.base.json"],
                            "cwd": ".", "env": {}, "phase": "execute"}
    shown = {"tsconfig.base.json": {"compilerOptions": {"paths": {"@lib/*": ["libs/*"]}}},
             "apps/web/tsconfig.json": {"compilerOptions": {"paths": {"$lib": ["../src/lib"]}}}}
    bases = {"tsconfig.base.json": ".", "apps/web/tsconfig.json": "apps/web/.svelte-kit"}
    assert stated(files, shown, bases) == {".": {"@lib/*": ["libs/*"]}, "apps/web": {"$lib": ["apps/web/src/lib"]}}


def test_paths_typescript_gives_no_folder_for_are_a_gap_and_no_alias():
    files = {"package.json": {"name": "web"}, "tsconfig.json": {"compilerOptions": {"paths": {"@/*": ["./src/*"]}}}}
    given = context(files)
    commands = tsc.commands(given)
    results = answers(commands, {"tsconfig.json": {"compilerOptions": {"paths": {"@/*": ["./src/*"]}}}}, {})
    results[-1] = {"returncode": 1, "stdout": "", "stderr": "SyntaxError: Unexpected token"}
    read = tsc.read(given, commands, results)
    assert "paths" not in read["facts"]["units"][0]["config"]
    [gap] = read["gaps"]
    assert (gap["kind"], gap["path"]) == ("model_partial", "tsconfig.json") and "SyntaxError" in gap["detail"]


def test_tsconfig_extends_handles_jsonc_comments_and_ts5_extends_array(tmp_path):
    """Tree-sitter JSON reading ignores comments and keeps TS 5+ array `extends` in order."""
    from daodan.core.indexers import typescript

    files = {
        "package.json": {"name": "root"},
        "packages/app/package.json": {"name": "app"},
        "tsconfig.base.json": '{\n  "compilerOptions": {"paths": {"@base/*": ["src/*"]}}\n}',
        "tsconfig.override.json": '{\n  /* override paths */\n  "compilerOptions": {"paths": {"@ov/*": ["ov/*"]}}\n}',
        "packages/app/tsconfig.json": (
            '{\n  // "paths": {"@fake/*": ["nope/*"]}\n'
            '  "extends": ["../../tsconfig.base.json", "../../tsconfig.override.json"]\n}\n'
        ),
    }
    assert tsc.tsconfig_extends(files["packages/app/tsconfig.json"]) == ["../../tsconfig.base.json",
                                                                          "../../tsconfig.override.json"]

    given = context(files)
    cmds = tsc.commands(given)
    shown = {
        "tsconfig.base.json": {"compilerOptions": {"paths": {"@base/*": ["src/*"]}}},
        "tsconfig.override.json": {"compilerOptions": {"paths": {"@ov/*": ["ov/*"]}}},
        "packages/app/tsconfig.json": {"compilerOptions": {"paths": {"@ov/*": ["ov/*"]}}},
    }
    read = tsc.read(given, cmds, answers(cmds, shown, dict.fromkeys(shown, ".")))
    units = {u["root"]: u for u in read["facts"]["units"]}
    assert units["packages/app"]["config"]["paths"] == {"@ov/*": ["ov/*"]}

    (tmp_path / "packages/app").mkdir(parents=True)
    (tmp_path / "packages/app/tsconfig.json").write_text(files["packages/app/tsconfig.json"], encoding="utf-8")
    extended = [(here, target) for here, _folder, target, _cmd in typescript._extending(tmp_path)]
    assert extended == [
        ("packages/app/tsconfig.json", "tsconfig.base.json"),
        ("packages/app/tsconfig.json", "tsconfig.override.json"),
    ]


def test_tsc_read_emits_composite_builds_cross_unit_references_and_command_files():
    files = {
        "package.json": {"name": "root"},
        "tsconfig.json": {"files": [], "references": [{"path": "./packages/core"}, {"path": "./packages/app"}]},
        "packages/core/package.json": {"name": "core"},
        "packages/core/tsconfig.json": {"compilerOptions": {"composite": True}},
        "packages/app/package.json": {"name": "app"},
        "packages/app/tsconfig.json": {"compilerOptions": {"noEmit": True}, "references": [{"path": "../core"}]},
    }
    shown = {
        "tsconfig.json": {"files": [], "references": [{"path": "./packages/core"}, {"path": "./packages/app"}]},
        "packages/core/tsconfig.json": {"compilerOptions": {"composite": True}},
        "packages/app/tsconfig.json": {"compilerOptions": {"noEmit": True}, "references": [{"path": "../core"}]},
    }
    given = context(files)
    cmds = tsc.commands(given)
    read = tsc.read(given, cmds, answers(cmds, shown, {}))
    assert not read["gaps"]
    units = {u["root"]: u for u in read["facts"]["units"]}
    assert units["."]["config"]["references"] == ["packages/core/tsconfig.json", "packages/app/tsconfig.json"]
    assert units["packages/app"]["config"]["references"] == ["packages/core/tsconfig.json"]
    assert [(b["root"], b["argv"]) for b in read["facts"]["builds"]] == [
        (".", ["npx", "--no", "--", "tsc", "-b"]),
        ("packages/app", ["npx", "--no", "--", "tsc", "-b"]),
    ]
    nodes = {cf["path"]: cf["nodes"][0] for cf in read["facts"]["command_files"]}
    assert nodes["tsconfig.json"]["call"] == ["npx", "--no", "--", "tsc", "-b"]
    assert nodes["tsconfig.json"]["needs"] == ["packages/core/tsconfig.json", "packages/app/tsconfig.json"]
    assert nodes["packages/core/tsconfig.json"]["call"] == ["npx", "--no", "--", "tsc", "-p", "tsconfig.json"]
    assert nodes["packages/app/tsconfig.json"]["call"] == ["npx", "--no", "--", "tsc", "-b"]


def test_the_container_installs_the_typescript_of_version():
    """`VERSION` names the source (`premap.label`) and is what `tests/fixtures/premap/tsc/record.py` records: the
    container installs that TypeScript for a project that has none."""
    assert container_runner._npm(f"typescript@{tsc.VERSION}") in container_runner.TOOLS["tsc"]["setup"]


NODE_BIN = Path(os.path.realpath(shutil.which("node"))).parent if shutil.which("node") else Path("/nowhere")


@pytest.mark.skipif(not (NODE_BIN / "npx").is_file(), reason="npm's npx, beside Node, runs the line")
@pytest.mark.parametrize("flags", (["-b"], ["-b", "tsconfig.lib.json"], ["--noEmit", "-p", "tsconfig.json"]))
def test_the_flags_of_a_build_line_reach_tsc_not_npx(tmp_path, flags):
    """Without `--` npx kept `-b` for itself (`Unknown cli config "--b"`) and read `-p <file>` as a package to
    install: `npx --no tsc -b` built nothing on actual and electron-fiddle (Kiri corpus, run 48558041954). The `tsc`
    here is a stand-in in the project's `node_modules/.bin` that writes what it is given."""
    stand_in = tmp_path / "node_modules/.bin/tsc"
    stand_in.parent.mkdir(parents=True)
    stand_in.write_text('#!/bin/sh\necho "$@"\n', encoding="utf-8")
    stand_in.chmod(0o755)
    (tmp_path / "package.json").write_text('{"name": "probe", "private": true}', encoding="utf-8")
    done = subprocess.run([*tsc.CLI, *flags], cwd=tmp_path, capture_output=True, text=True, timeout=120,
                          env={**os.environ, "npm_config_cache": str(tmp_path / "npm-cache"),
                               "PATH": f"{NODE_BIN}{os.pathsep}{os.environ['PATH']}"})
    assert (done.returncode, done.stdout.split()) == (0, flags), done.stderr


VIEWER_MODULES = ROOT / "viewer/node_modules"


@pytest.mark.skipif(not (NODE_BIN / "node").is_file() or not (VIEWER_MODULES / "typescript").is_dir(),
                    reason="Node and the viewer's TypeScript (`npm ci` in viewer/) answer")
def test_typescript_names_the_folder_of_the_paths_it_keeps(tmp_path):
    """The `BASES` line, run by a real TypeScript (the one in the container is found the same way, from the
    tsconfig's folder up): the later entry of an array `extends` wins, also over a base that writes `paths`; a
    `baseUrl` wins over both; a tsconfig with no `paths` has no folder."""
    files = {"tsconfig.base.json": {"compilerOptions": {"paths": {"@lib/*": ["libs/*"]}}},
             "apps/web/tsconfig.json": {"extends": ["../../tsconfig.base.json", "./.svelte-kit/tsconfig.json"]},
             "apps/web/.svelte-kit/tsconfig.json": {"compilerOptions": {"paths": {"$lib": ["../src/lib"]}}},
             "apps/api/tsconfig.json": {"extends": "../../tsconfig.base.json", "compilerOptions": {"baseUrl": "./lib"}},
             "apps/api/tsconfig.strict.json": {"compilerOptions": {"strict": True}}}
    for rel, text in files.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(json.dumps(text), encoding="utf-8")
    asked = [rel for rel in files if ".svelte-kit" not in rel]
    done = subprocess.run([*tsc.BASES, *asked], cwd=tmp_path, capture_output=True, text=True, timeout=120,
                          env={**os.environ, "NODE_PATH": str(VIEWER_MODULES),
                               "PATH": f"{NODE_BIN}{os.pathsep}{os.environ['PATH']}"})
    assert json.loads(done.stdout) == {"tsconfig.base.json": ".", "apps/web/tsconfig.json": "apps/web/.svelte-kit",
                                       "apps/api/tsconfig.json": "apps/api/lib", "apps/api/tsconfig.strict.json": None}
