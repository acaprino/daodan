"""The pre-map's `tsc` source: an alias a tsconfig inherits is resolved where it is written.

TypeScript resolves `paths` against the folder of the tsconfig that writes them, and `tsc --showConfig` prints
them as written, whatever file they come from: the answers here are what tsc prints for these files.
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

from daodan.core.premap import tsc  # noqa: E402


def context(files: dict) -> SimpleNamespace:
    texts = {rel: text if isinstance(text, str) else json.dumps(text) for rel, text in files.items()}
    return SimpleNamespace(inventory=SimpleNamespace(files=sorted(texts), headers=dict.fromkeys(texts, {}),
                                                     text=texts.__getitem__))


def stated(files: dict, shown: dict) -> dict:
    """The aliases each unit gets, by its folder, when tsc shows `shown` for the tsconfigs of `files`."""
    given = context(files)
    commands = tsc.commands(given)
    results = [{"returncode": 0, "stderr": "", "stdout": json.dumps(
        shown[tsc._join(command["cwd"], command["argv"][-1])])} for command in commands]
    read = tsc.read(given, commands, results)
    assert not read["gaps"], read["gaps"]
    return {unit["root"]: unit["config"].get("paths") for unit in read["facts"]["units"]}


def test_an_alias_a_generated_tsconfig_writes_is_resolved_from_that_file():
    """SvelteKit: the root tsconfig extends `.svelte-kit/tsconfig.json`, which the install generates and the
    snapshot does not hold; its `$lib` is `../src/lib` from there."""
    files = {"package.json": {"name": "notes"},
             "tsconfig.json": {"extends": "./.svelte-kit/tsconfig.json", "compilerOptions": {"strict": True}}}
    shown = {"tsconfig.json": {"compilerOptions": {"strict": True, "paths": {
        "$lib": ["../src/lib"], "$lib/*": ["../src/lib/*"]}}}}
    assert stated(files, shown) == {".": {"$lib": ["src/lib"], "$lib/*": ["src/lib/*"]}}


def test_an_alias_a_base_tsconfig_writes_is_resolved_from_the_base_through_the_chain():
    files = {"package.json": {"name": "root"}, "packages/web/package.json": {"name": "web"},
             "tsconfig.base.json": '{\n  // shared\n  "compilerOptions": {"paths": {"@acme/*": ["packages/*/src"]}}\n}',
             "packages/tsconfig.shared.json": {"extends": "../tsconfig.base"},
             "packages/web/tsconfig.json": {"extends": "../tsconfig.shared.json", "include": ["src"]}}
    inherited = {"compilerOptions": {"paths": {"@acme/*": ["packages/*/src"]}}}
    shown = {"tsconfig.base.json": inherited, "packages/tsconfig.shared.json": inherited,
             "packages/web/tsconfig.json": inherited}
    assert stated(files, shown) == {".": {"@acme/*": ["packages/*/src"]},
                                    "packages/web": {"@acme/*": ["packages/*/src"]}}


def test_an_alias_a_tsconfig_writes_itself_or_under_a_base_url_stays_where_it_was():
    files = {"web/package.json": {"name": "web"},
             "web/tsconfig.json": {"extends": "../base.json", "compilerOptions": {"paths": {"@/*": ["./src/*"]}}},
             "api/package.json": {"name": "api"},
             "api/tsconfig.json": {"extends": "@tsconfig/node20/tsconfig.json"}}
    shown = {"web/tsconfig.json": {"compilerOptions": {"paths": {"@/*": ["./src/*"]}}},
             "api/tsconfig.json": {"compilerOptions": {"baseUrl": "./lib", "paths": {"~/*": ["*"]}}}}
    assert stated(files, shown) == {"web": {"@/*": ["web/src/*"]}, "api": {"~/*": ["api/lib/*"]}}


def test_an_alias_of_an_array_extends_is_resolved_from_the_entry_typescript_keeps_it_from():
    """TypeScript 5's array `extends`: a later entry, with its own chain, overrides an earlier one, and `paths` are
    resolved from the file that writes them: `web` keeps the base's (its later entry writes none), `api` its later
    entry's chain's."""
    files = {"package.json": {"name": "root"}, "apps/web/package.json": {"name": "web"},
             "apps/api/package.json": {"name": "api"},
             "tsconfig.base.json": {"compilerOptions": {"paths": {"@lib/*": ["libs/*"]}}},
             "apps/web/tsconfig.json": {"extends": ["../../tsconfig.base.json", "./tsconfig.strict.json"]},
             "apps/web/tsconfig.strict.json": {"compilerOptions": {"strict": True}},
             "apps/api/tsconfig.json": {"extends": ["../../tsconfig.base.json", "./tsconfig.local.json"]},
             "apps/api/tsconfig.local.json": {"extends": "./config/paths.json"},
             "apps/api/config/paths.json": {"compilerOptions": {"paths": {"@lib/*": ["../src/*"]}}}}
    base = {"compilerOptions": {"paths": {"@lib/*": ["libs/*"]}}}
    local = {"compilerOptions": {"paths": {"@lib/*": ["../src/*"]}}}
    shown = {"tsconfig.base.json": base, "apps/web/tsconfig.json": {**base, "compilerOptions": {
        **base["compilerOptions"], "strict": True}}, "apps/web/tsconfig.strict.json": {"compilerOptions": {"strict": True}},
        "apps/api/tsconfig.json": local, "apps/api/tsconfig.local.json": local}
    assert stated(files, shown) == {".": {"@lib/*": ["libs/*"]}, "apps/web": {"@lib/*": ["libs/*"]},
                                    "apps/api": {"@lib/*": ["apps/api/src/*"]}}


def test_tsconfig_info_handles_jsonc_comments_and_ts5_extends_array(tmp_path):
    """Tree-sitter JSON reading ignores commented-out `paths` and follows TS 5+ array `extends` right-to-left."""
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
    extends, has_paths = tsc.tsconfig_info(files["packages/app/tsconfig.json"])
    assert extends == ["../../tsconfig.base.json", "../../tsconfig.override.json"] and not has_paths

    given = context(files)
    cmds = tsc.commands(given)
    shown = {
        "tsconfig.base.json": {"compilerOptions": {"paths": {"@base/*": ["src/*"]}}},
        "tsconfig.override.json": {"compilerOptions": {"paths": {"@ov/*": ["ov/*"]}}},
        "packages/app/tsconfig.json": {"compilerOptions": {"paths": {"@ov/*": ["ov/*"]}}},
    }
    res = [{"returncode": 0, "stderr": "", "stdout": json.dumps(
        shown[tsc._join(c["cwd"], c["argv"][-1])])} for c in cmds]
    read = tsc.read(given, cmds, res)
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
    res = [{"returncode": 0, "stderr": "", "stdout": json.dumps(
        shown[tsc._join(c["cwd"], c["argv"][-1])])} for c in cmds]
    read = tsc.read(given, cmds, res)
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
