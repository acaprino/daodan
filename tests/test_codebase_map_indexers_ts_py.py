"""scip-typescript and scip-python take the project's structure from the pre-map and state what they could not
do: the aliases, workspace members, source roots and manifests the pre-map names reach the tools' own
configuration, and a restore or an environment that fails is a gap of the analyzer's contract. scip-typescript
runs only in a container, after the project's own restore: `Container` stands in for the container operation,
so each test reads the two scripts it was sent and plays their logs. Programs and URLs are the fakes of
`test_codebase_map_indexers`.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import test_codebase_map_indexers as base
from test_codebase_map_indexers import FIXTURES, Box, _environment, _project
from daodan.core import code_graph  # noqa: E402
from daodan.core import container  # noqa: E402
from daodan.core import preparation  # noqa: E402
from daodan.core import resolve_edges as rx  # noqa: E402
from daodan.core.engine_pass import INCOMPLETE_GAP_KINDS  # noqa: E402
from daodan.core.indexers import python, runtime, typescript  # noqa: E402

sandbox = base.sandbox  # the fixture, for this module's tests
T, IN = preparation.T, preparation.IN
ALIASED = {"extends": "../../tsconfig.base.json", "compilerOptions": {"paths": {"@/*": ["./src/*"]}}}

# A workspace of two packages that share an alias, one reaching the other by name, and a package outside it.
MONOREPO = {
    "package.json": {"name": "root", "private": True, "workspaces": ["packages/*"]},
    "tsconfig.base.json": {"compilerOptions": {"strict": True}},
    "packages/ui/package.json": {"name": "@acme/ui"},
    "packages/ui/tsconfig.json": ALIASED,
    "packages/ui/src/index.ts": "export const b = 1;\n",
    "packages/web/package.json": {"name": "@acme/web", "dependencies": {
        "@acme/ui": "workspace:*", "left": "link:../../vendor/left", "react": "18.3.1"}},
    "packages/web/tsconfig.json": ALIASED,
    "packages/web/src/main.ts": 'import { b } from "@acme/ui";\nimport { x } from "@/x";\nexport const y = b + x;\n',
    "packages/web/src/x.ts": "export const x = 1;\n",
    "tools/gen/package.json": {"name": "gen", "dependencies": {"chalk": "5.3.0"}},
    "tools/gen/run.js": "console.log(1);\n",
}
# What the pre-map states of it (`premap/npm.py`, `premap/tsc.py`): each alias's targets from the project's root.
RECORD = {
    "units": [
        {"kind": "npm-package", "name": "gen", "root": "tools/gen"},
        {"kind": "npm-package", "name": "@acme/web", "root": "packages/web", "depends_on": ["@acme/ui"],
         "config": {"tsconfig": ["packages/web/tsconfig.json"],
                    "paths": {"@/*": ["packages/web/src/*"], "~lib": ["packages/web/lib/index.ts"]}}},
        {"kind": "npm-package", "name": "@acme/ui", "root": "packages/ui",
         "config": {"tsconfig": ["packages/ui/tsconfig.json"], "paths": {"@/*": ["packages/ui/src/*"]}}},
        {"kind": "npm-package", "name": "root", "root": ".", "config": {"tsconfig": ["tsconfig.base.json"]}}],
    "workspace": [{"tool": "npm", "root": ".", "members": ["packages/ui", "packages/web"]}],
}


def _written(root: Path, files: dict) -> Path:
    for rel, content in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")
    return root


# ------------------------------------------------------------ TypeScript

class Container:
    """`container.run_in_container`: with `gap`, no engine answers; else it asks for the inputs, as a run does
    once an engine answers, and plays the two phases: each one's log, exit code (`codes`; None: cut off) and record
    row, and `index` brought back when the execution exits with 0, or is cut off once the index was written (`late`),
    with the checker's `unbound` lines when given."""

    def __init__(self, index: Path | None = None, gap: tuple[str, str] | None = None, prepare: str = "",
                 execute: str = "", codes: tuple = (0, 0), unbound: str | None = None, late: bool = False):
        self.index, self.gap, self.logs, self.codes, self.asked = index, gap, (prepare, execute), codes, []
        self.unbound, self.late = unbound, late

    def __call__(self, project, command, **options):
        self.asked.append({"project": Path(project), "command": command, **options})
        if self.gap:
            return {"state": "gap", "cause": self.gap[0], "remedy": self.gap[1], "outputs": []}
        self.asked[-1]["inputs"] = options["inputs"]()
        out = Path(options["out_dir"])
        out.mkdir(parents=True, exist_ok=True)
        rows, result = [], {"state": "failed", "exit_code": None, "outputs": [], "engine": "test"}
        for phase, text, code, seconds, peak in zip(("prepare", "execute"), self.logs, self.codes, (40.0, 12.5),
                                                    (300, 900)):
            (out / f"{phase}.log").write_text(f"{text}DAODAN_PEAK {peak * 2**20}\n", encoding="utf-8")
            rows.append({"phase": phase, "exit_code": code, "duration_seconds": seconds,
                         "outcome": "timeout" if code is None else "exited"})
            if phase == "prepare" and code != 0:
                result["cause"] = f"preparation {rows[-1]['outcome']}; see {out / 'prepare.log'}"
                break
        else:
            result.update(state="done" if self.codes[1] is not None else "timeout", exit_code=self.codes[1])
            if self.codes[1] is None:
                result["cause"] = "execution: cut off at its time limit (60 s)"
            if self.index is not None and (self.late if self.codes[1] is None else self.codes[1] == 0):
                (out / "out").mkdir()
                shutil.copyfile(self.index, out / "out/index.scip")
                result["outputs"] = ["out/index.scip"]
                if self.unbound is not None:
                    (out / "out/unbound.jsonl").write_text(self.unbound, encoding="utf-8")
                    result["outputs"].append("out/unbound.jsonl")
        (out / container.RECORD_NAME).write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        return result


def _contained(sandbox, **played) -> Container:
    """The container operation and the preparation's downloads as fakes; `sandbox["fetched"]` names the downloads."""
    box, sandbox["fetched"] = Container(**played), []

    def fetched(url, digest, name):
        sandbox["fetched"].append(name)
        return sandbox["root"] / "fetched" / name

    sandbox["monkeypatch"].setattr(container, "run_in_container", box)
    sandbox["monkeypatch"].setattr(preparation, "fetched", fetched)
    return box


def test_typescript_takes_the_tsconfig_the_aliases_and_the_reachable_packages_from_the_pre_map():
    assert typescript.structure(RECORD) == {
        "roots": {"", "packages/ui", "packages/web", "tools/gen"},
        "tsconfig": "tsconfig.base.json",  # the root unit's first
        "paths": [["packages/ui", {"@/*": ["packages/ui/src/*"]}],
                  ["packages/web", {"@/*": ["packages/web/src/*"], "~lib": ["packages/web/lib/index.ts"]}]],
        "members": {"@acme/ui": "packages/ui", "@acme/web": "packages/web"}}  # `gen`: no member, nobody's dependency
    # Without a root unit that states one, only a single unit's tsconfig can be the one a program extends.
    nested = [unit for unit in RECORD["units"] if unit["root"] != "."]
    assert "tsconfig" not in typescript.structure({"units": nested})
    assert typescript.structure({"units": nested[1:2]})["tsconfig"] == "packages/web/tsconfig.json"
    # A package another unit depends on (a `file:` link) is reachable by its name without a workspace.
    linked = [{"kind": "npm-package", "name": "app", "root": "app", "depends_on": ["lib"]},
              {"kind": "npm-package", "name": "lib", "root": "vendor/lib"}]
    assert typescript.structure({"units": linked}) == {"roots": {"app", "vendor/lib"}, "members": {"lib": "vendor/lib"}}
    assert typescript.structure({"units": [{"kind": "npm-package", "root": "web"}]}) == {"roots": {"web"}}
    # The Node the pre-map states is the analyzer's toolchain; another tool's is not.
    stated = [{"tool": "node", "version": "20.11.1", "declared_in": ".nvmrc"},
              {"tool": "pnpm", "version": "9.12.2", "declared_in": "package.json#packageManager"},
              {"tool": "go", "version": "1.22", "declared_in": "go.mod"}]
    assert typescript.structure({"units": [], "toolchains": stated}) == {"roots": set(), "toolchains": stated[:1]}
    assert typescript.NEEDS_CONTAINER is True


def test_the_generated_tsconfig_carries_the_aliases_from_the_copys_root(tmp_path):
    aliases, gaps = typescript._aliases(typescript.structure(RECORD)["paths"], {"@acme/ui": "packages/ui"})
    assert aliases == {"@/*": ["packages/ui/src/*", "packages/web/src/*"], "~lib": ["packages/web/lib/index.ts"],
                       "@acme/ui": ["packages/ui"], "@acme/ui/*": ["packages/ui/*"]}
    assert [(gap["kind"], gap["alias"], gap["paths"]) for gap in gaps] == [
        ("alias_ambiguous", "@/*", ["packages/ui", "packages/web"])]
    target = tmp_path / "generated.json"
    typescript._tsconfig(tmp_path, target, ["a.ts"], None, aliases)
    written = json.loads(target.read_text(encoding="utf-8"))["compilerOptions"]["paths"]
    # Absolute, under the copy: an inherited `baseUrl` would move a relative target.
    assert written == {key: [f"/work/{name}" for name in targets] for key, targets in aliases.items()}
    assert sorted(path.name for path in tmp_path.iterdir()) == ["generated.json"]  # nothing beside it
    # The file that names the type packages the preparation added (`typescript_types.py`), when it is there.
    assert json.loads(target.read_text(encoding="utf-8"))["include"] == ["a.ts", typescript.REFERENCES]
    typescript._tsconfig(tmp_path, target, ["a.ts"])
    assert "paths" not in json.loads(target.read_text(encoding="utf-8"))["compilerOptions"]


def test_the_packages_are_restored_the_projects_own_way_and_the_index_follows_in_the_same_container(sandbox, monkeypatch):
    monkeypatch.setattr(container, "free_memory", lambda: 6 * 2**30)
    project = _written(sandbox["root"] / "project" / "mono", {**MONOREPO, "pnpm-lock.yaml": "lockfileVersion: 9\n"})
    unbound = '["packages/web/src/main.ts", 3, 20, "index", "NodeJS.ProcessEnv"]\n'
    box = _contained(sandbox, index=FIXTURES / "ts/index.scip", unbound=unbound)
    before, engine, work = base._hashes(project), object(), sandbox["root"] / "work"
    result = typescript.index(project, work, engine=engine, **typescript.structure(RECORD))
    assert "state" not in result, result.get("reason")
    # Nothing ran or was written on the host: the restore and the indexer are the container's.
    assert base._hashes(project) == before and sandbox["fake"].calls == [] and sandbox["web"].asked == []
    [asked] = box.asked
    assert asked["project"] == project.resolve() and asked["engine"] is engine
    assert (asked["image"], asked["outputs"], asked["memory"]) == (typescript.IMAGE, [typescript.OUT],
                                                                 max(typescript.MIN_FREE, 5 * 2**30))
    assert asked["workers"]["count"] == 2 and asked["memory_exact"]
    assert asked["registries"] == (*preparation.NODE_REGISTRIES, *preparation.toolchains([], required=["node"])["hosts"])
    assert asked["env"]["PATH"] == preparation.PATH and asked["env"]["HOME"] == preparation.ENV["HOME"]
    (shell, flag, prepare), (_shell, _flag, execute) = asked["prepare"], asked["command"]
    assert (shell, flag) == ("bash", "-c")
    # The preparation, with the registries: Daodan's Node, the indexer without its install scripts, then the
    # workspace's own restore from its root, with the lifecycle scripts where a framework generates its files.
    lines = prepare.splitlines()
    assert preparation.setup(["node"])["lines"][0] in lines
    assert any(f"npm install -g --prefix {T}/npm --ignore-scripts" in line
               and f"@sourcegraph/scip-typescript@{typescript.VERSION}" in line for line in lines)
    assert "corepack@" in prepare and "COREPACK_ENABLE_DOWNLOAD_PROMPT=0" in prepare
    assert "corepack pnpm install --frozen-lockfile --ignore-scripts" in prepare
    assert "latest node" in prepare and "npm ci" not in prepare
    # The execution, without network: the generated tsconfig takes the place of the project's, then the indexer
    # runs on Daodan's Node and its index goes where the outputs come back from.
    assert "mv tsconfig.json tsconfig.project.json" in execute and f"cp {typescript.CONFIG} tsconfig.json" in execute
    assert (f'{T}/node/bin/node "$(readlink -f {T}/npm/bin/scip-typescript)" index --cwd /work'
            f" --output {typescript.OUT}.part/index.scip --no-progress-bar") in execute
    # Before the index, the generated tsconfig as TypeScript could read it: one with an error gives no file at all.
    configure = f'{T}/node/bin/node {typescript.CONFIGURE} /work "$(readlink -f {T}/npm/bin/scip-typescript)"'
    assert (execute.index(f"cp {typescript.CONFIG} tsconfig.json") < execute.index(configure)
            < execute.index("index --cwd /work"))
    # After the index, the checker's pass over the same program: the members it binds no declaration to, and why;
    # the run's exit code stays the indexer's.
    assert (f'timeout -k 30 {typescript.CHECK} {T}/node/bin/node {typescript.UNBOUND} /work "$(readlink -f {T}/npm/bin/scip-typescript)"'
            f" > {typescript.OUT}/unbound.jsonl") in execute and execute.rstrip().endswith('exit "$indexed"')
    assert "install" not in execute
    inputs = asked["inputs"]
    assert set(inputs) == {f"{IN}/node.tar.gz", f"{IN}/mise", typescript.CONFIG, typescript.TYPES,
                           typescript.UNBOUND, typescript.CONFIGURE}
    assert Path(inputs[typescript.UNBOUND]) == Path(typescript.__file__).with_name("typescript_unbound.js")
    assert Path(inputs[typescript.CONFIGURE]) == Path(typescript.__file__).with_name("typescript_config.js")
    assert sandbox["fetched"] == ["node.tar.gz", "mise"]
    config = json.loads(Path(inputs[typescript.CONFIG]).read_text(encoding="utf-8"))
    assert config["extends"] == "./tsconfig.base.json" == result["tsconfig_extends"]
    paths = config["compilerOptions"]["paths"]
    assert paths["@acme/ui"] == ["/work/packages/ui"] and paths["@acme/ui/*"] == ["/work/packages/ui/*"]
    assert paths["@/*"] == ["/work/packages/ui/src/*", "/work/packages/web/src/*"]
    assert "packages/web/src/main.ts" in config["include"] and "tools/gen/run.js" in config["include"]
    # The contract: the index, a run per phase, the restores, and what no restore serves.
    assert result["indexes"] == [[str(work / "scip-typescript-0.scip"), ""]]
    assert (work / "scip-typescript-0.scip").read_bytes() == (FIXTURES / "ts/index.scip").read_bytes()
    assert (work / "scip-typescript-0.unbound.jsonl").read_text(encoding="utf-8") == unbound  # beside its index
    assert [(run["phase"], run["returncode"], run["seconds"], run["peak_mb"]) for run in result["runs"]] == [
        ("prepare", 0, 40.0, 300), ("execute", 0, 12.5, 900)]
    assert result["indexer"] == {"name": "scip-typescript", "version": typescript.VERSION, "seconds": 52.5,
                                 "peak_mb": 900, "types": []}  # the preparation added no type package
    assert result["restores"] == {"pnpm": ["."]}
    gaps = {(gap["kind"], gap.get("path") or gap.get("alias")): gap for gap in result["gaps"]}
    # `@acme/ui` (workspace:) and `left` (link:) are the manager's to install; `tools/gen` is no member.
    assert sorted(gaps) == [("alias_ambiguous", "@/*"), ("restore_failed", "tools/gen")]
    assert gaps["restore_failed", "tools/gen"]["manager"] == "pnpm"
    assert "no workspace" in gaps["restore_failed", "tools/gen"]["detail"]


def test_the_index_the_container_brings_back_feeds_the_graph(sandbox):
    project = _project(sandbox, "ts")
    box = _contained(sandbox, index=FIXTURES / "ts/index.scip")
    result = typescript.index(project, sandbox["root"] / "work", roots={""})
    assert "state" not in result, result.get("reason")
    assert result["restores"] == {"npm": ["."]}
    assert "npm install --ignore-scripts" in box.asked[0]["prepare"][2]
    assert result["tsconfig_extends"] == "./tsconfig.project.json"  # the project's own, renamed in the copy
    assert "gaps" not in result
    languages = ("javascript", "typescript")
    built = base._graphs(project, result["indexes"], languages, result["indexer"])
    expected = base._graphs(project, [(FIXTURES / "ts/index.scip", "")], languages, result["indexer"])
    for language in languages:
        assert built[language]["edges"] == expected[language]["edges"]
        assert built[language]["files"] == expected[language]["files"]
        assert built[language]["indexer"]["name"] == "scip-typescript"
    assert any(built[language]["edges"] for language in languages)


FOLDERS = ["api/package-lock.json", "api/package.json", "cli/package.json", "site/package.json", "site/yarn.lock",
           "web/package.json"]


def test_a_folder_without_a_lockfile_restores_with_the_manager_its_manifest_names():
    named = {"web": "pnpm", "api": "yarn", "cli": "npm"}  # `api` has npm's lockfile: the lockfile names the manager
    assert preparation.node_restores(FOLDERS, named) == [
        ("npm", ["api", "cli"], False), ("pnpm", ["web"], True), ("yarn", ["site"], False)]
    assert preparation.node_restores(FOLDERS) == [("npm", ["api", "cli", "web"], False), ("yarn", ["site"], False)]
    assert preparation.node_restores(["pom.xml", "go.mod", "svc/pyproject.toml"]) == []
    # Without a lockfile the manager resolves; with one, the recorded line, which fails where it is out of date.
    assert "corepack pnpm install --no-frozen-lockfile --ignore-scripts" in preparation.restore("pnpm", ["web"], True)
    assert "--frozen-lockfile --ignore-scripts" in preparation.restore("pnpm", ["web"])
    assert "--immutable" not in preparation.restore("yarn", ["site"], True)
    assert "--mode=skip-build" in preparation.restore("yarn", ["site"], True)
    assert preparation.restore("npm", ["api"], False) == preparation.restore("npm", ["api"])


def _folders(root: Path) -> Path:
    """`FOLDERS` on disk: `web` names pnpm and `api` Yarn in their manifests (`packageManager`, corepack's field)."""
    named = {"web": "pnpm@9.12.2", "api": "yarn@4.5.0"}
    manifests = {rel: {"name": rel.split("/")[0], **({"packageManager": named[rel.split("/")[0]]}
                                                    if rel.split("/")[0] in named else {})}
                 for rel in FOLDERS if rel.endswith("package.json")}
    return _written(root, {**dict.fromkeys(FOLDERS, ""), **manifests,
                           "api/package-lock.json": {"lockfileVersion": 3, "packages": {}},  # read before the restore
                           "web/tsconfig.app.json": {"compilerOptions": {"strict": True}},
                           "web/src/a.ts": "export const a = 1;\n"})


def test_the_node_preparation_restores_each_folder_with_its_manager_and_its_lifecycle_scripts(tmp_path):
    project = _folders(tmp_path)
    plan = preparation.node_prepare(FOLDERS, lambda rel: (project / rel).read_text(encoding="utf-8"))
    assert plan["restores"] == {"npm": ["api", "cli"], "pnpm": ["web"], "yarn": ["site"]}
    # Each line is whole on its own: pnpm and Yarn install the corepack they run.
    corepack = f"{preparation.COREPACK_INSTALL}; "
    assert plan["lines"] == [preparation.restore("npm", ["api", "cli"]),
                             corepack + preparation.restore("pnpm", ["web"], True),
                             corepack + preparation.COREPACK + "; corepack install -g yarn@latest >&2"
                             " || echo 'DAODAN-MISSING yarn@latest' >&2; " + preparation.restore("yarn", ["site"])]
    # The lifecycle scripts after, with no network: the manager's own `rebuild`, Yarn 1's npm's.
    assert plan["generate"] == [preparation.rebuild("npm", ["api", "cli"]), preparation.rebuild("pnpm", ["web"]),
                                preparation.rebuild("yarn", ["site"])]
    assert plan["hosts"] == ("repo.yarnpkg.com",)  # where corepack takes Yarn 2 and later
    assert preparation.node_prepare(["go.mod"], None) == {"restores": {}, "lines": [], "generate": [], "gaps": [],
                                                          "hosts": ()}
    # A manifest that is not JSON names no manager: npm.
    assert preparation.node_prepare(["package.json"], lambda rel: "{ not json")["restores"] == {"npm": ["."]}


def test_a_package_folder_that_declares_dependencies_no_restore_installs_is_a_gap():
    """A folder whose manifest declares dependencies is restored, or is a member its restore's workspaces name (the
    manifest's `workspaces`, a `pnpm-workspace.yaml`), or is a gap: never silence."""
    manifests = {
        "package.json": {"name": "root"},  # a pnpm root reads its yaml only, not the manifest's `workspaces`
        "pnpm-workspace.yaml": "packages:\n  - 'packages/*'\n  - '!packages/legacy'\n  - 'apps/**'\n"
                               "  - \"libs/core\"  # the core\n\ncatalog:\n  ms: ^2\n",
        "pnpm-lock.yaml": "",
        "packages/ui/package.json": {"dependencies": {"ms": "2.1.3"}},
        "packages/legacy/package.json": {"dependencies": {"ms": "2.1.3"}},
        "packages/ui/deep/package.json": {"devDependencies": {"ms": "2.1.3"}},
        "apps/web/site/package.json": {"dependencies": {"ms": "2.1.3"}},
        "libs/core/package.json": {"optionalDependencies": {"ms": "2.1.3"}},
        "libs/other/package.json": {"dependencies": {"ms": "2.1.3"}},
        "libs/bare/package.json": {"name": "bare"},
        "own/package.json": {"dependencies": {"ms": "2.1.3"}}, "own/yarn.lock": "",
    }
    plan = preparation.node_prepare(list(manifests), lambda rel: manifests[rel] if isinstance(manifests[rel], str)
                                    else json.dumps(manifests[rel]))
    assert plan["restores"] == {"pnpm": ["."], "yarn": ["own"]}
    assert [(gap["kind"], gap["manager"], gap["path"]) for gap in plan["gaps"]] == [
        ("restore_failed", "pnpm", "libs/other"), ("restore_failed", "pnpm", "packages/legacy"),
        ("restore_failed", "pnpm", "packages/ui/deep")]
    assert "no workspace above names this folder" in plan["gaps"][0]["detail"]


SVELTEKIT = Path(__file__).resolve().parents[1] / "tests/fixtures/benchmarks/project-model/fixtures/js-sveltekit"


def test_a_package_with_only_its_manifest_is_installed_by_npm_with_its_lifecycle_scripts(sandbox):
    """js-sveltekit: a package.json with devDependencies, no lockfile and no `packageManager`: npm, the default
    manager, resolves and installs there with the lifecycle scripts, where SvelteKit writes its tsconfig."""
    project = sandbox["root"] / "project" / "sveltekit"
    shutil.copytree(SVELTEKIT, project, ignore=shutil.ignore_patterns("expected.json"))
    units = json.loads((SVELTEKIT / "expected.json").read_text(encoding="utf-8"))["units"]
    box = _contained(sandbox, index=FIXTURES / "ts/index.scip")
    result = typescript.index(project, sandbox["root"] / "work", **typescript.structure({"units": units}))
    assert "state" not in result and "gaps" not in result
    assert result["restores"] == {"npm": ["."]}
    assert "npm install --ignore-scripts" in box.asked[0]["prepare"][2]


def _package(root: Path, rel: str, manifest: dict, *files: str) -> None:
    _written(root, {f"{rel}/package.json": manifest, **{f"{rel}/{name}": "" for name in files}})


def test_the_type_packages_are_nodes_and_those_of_the_declared_packages_that_ship_none(tmp_path):
    """`@types/node` unless the copy's root has it; then each package a root declares that is installed with no
    types of its own and no `@types` package within its reach; never one of the project's own packages."""
    from daodan.core.indexers import typescript_types
    work = tmp_path / "work"
    _written(work, {"package.json": {"dependencies": {
        "ms": "2", "clsx": "2", "vue": "3", "left": "link:./vendor/left", "@acme/ui": "workspace:*", "@scope/pkg": "1",
        "lodash": "4", "chalk": "5", "absent": "1", "@types/react": "18"}, "devDependencies": {"typed": "1", "ms": "2"}},
        "packages/app/package.json": {"dependencies": {"debug": "4", "member": "*"}},
        "packages/member/package.json": {"name": "member"}})
    _package(work, "node_modules/ms", {"main": "index.js"})
    _package(work, "node_modules/clsx", {"types": "clsx.d.ts"})
    _package(work, "node_modules/vue", {"exports": {".": {"types": "./dist/vue.d.ts", "import": "./index.mjs"}}})
    _package(work, "node_modules/@scope/pkg", {})
    _package(work, "node_modules/lodash", {})
    _package(work, "node_modules/@types/lodash", {})
    _package(work, "node_modules/chalk", {}, "index.d.ts")
    _package(work, "node_modules/typed", {"main": "lib/main.js"}, "lib/main.d.ts")
    _package(work, "packages/app/node_modules/debug", {})  # pnpm's layout: beside the package that declares it
    (work / "packages/app/node_modules/member").symlink_to(work / "packages/member", target_is_directory=True)
    assert typescript_types.wanted(str(work), "24", [".", "packages/app"]) == [
        "@types/node@24", "@types/scope__pkg", "@types/ms", "@types/debug"]
    _package(work, "node_modules/@types/node", {})  # the project's own
    assert "@types/node@24" not in typescript_types.wanted(str(work), "24", ["."])


NPM = """#!/bin/sh
while [ $# -gt 0 ]; do [ "$1" = --prefix ] && prefix=$2; p=$1; shift; done
case "$p" in
  @types/nope) echo "npm error code E404" >&2; exit 1;;
  @types/down) echo "npm error code ECONNRESET" >&2; exit 1;;
esac
n=$p; case "$n" in @*@*) n=${n%@*};; esac
mkdir -p "$prefix/node_modules/$n" && printf '{"version": "9.1.0"}' > "$prefix/node_modules/$n/package.json"
"""


def test_each_type_package_is_installed_apart_and_linked_where_typescript_looks_last(tmp_path, monkeypatch, capsys):
    """npm installs into the folder apart, never into the project's tree; one the registry lacks is no error, one
    it could not install is what the preparation could not install."""
    import os
    from daodan.core.indexers import typescript_types
    work, types, programs = tmp_path / "work", tmp_path / "types", tmp_path / "bin"
    _written(work, {"package.json": {"dependencies": {"ms": "2", "nope": "1", "down": "1"}}})
    for name in ("ms", "nope", "down"):
        _package(work, f"node_modules/{name}", {})
    _written(programs, {"npm": NPM})
    (programs / "npm").chmod(0o755)
    monkeypatch.setenv("PATH", f"{programs}{os.pathsep}{os.environ['PATH']}")
    assert typescript_types.main(["typescript_types.py", str(work), "24", str(types), "."]) == 0
    said = capsys.readouterr().err
    assert [line for line in said.splitlines() if line.startswith("DAODAN-")] == [
        "DAODAN-TYPES-ADDED @types/node@9.1.0", "DAODAN-MISSING @types/down@latest",
        "DAODAN-TYPES-ADDED @types/ms@9.1.0", "DAODAN-TYPES-ABSENT @types/nope"]
    assert "ECONNRESET" in said
    for name in ("node", "ms"):
        assert (work / "node_modules/@types" / name).resolve() == (types / "node_modules/@types" / name).resolve()
    assert sorted(path.name for path in (work / "node_modules/@types").iterdir()) == ["ms", "node"]
    assert [gap["tool"] for gap in preparation.missing(said)] == ["@types/down"]
    # TypeScript 6, scip-typescript's, loads no @types package unless named (`types` defaults to []): Node's own
    # API is named in a file the generated tsconfig includes, beside the project's `types`, never in their place.
    assert (types / "references.d.ts").read_text(encoding="utf-8") == '/// <reference types="node" />\n'
    (work / "node_modules/@types/node").unlink()  # the link
    (types / "references.d.ts").unlink()
    _written(programs, {"npm": "#!/bin/sh\necho 'npm error code ECONNRESET' >&2\nexit 1\n"})
    (programs / "npm").chmod(0o755)  # Node's types not installed: no reference to them
    typescript_types.main(["typescript_types.py", str(work), "24", str(types)])
    assert not (types / "references.d.ts").exists()


def test_a_restore_runs_no_lifecycle_script_and_the_manager_s_rebuild_runs_them_after():
    """The install's own lifecycle is where a framework generates what the compiler reads (a dependency's
    `postinstall`): project code, so for a container with no network only (`T3.A.6d`). The restore runs none; the
    manager's own `rebuild` runs them after: one that fails, or outlasts the limit, is said and costs the
    generation only."""
    plain = preparation.restore("npm", ["a", "b"])
    assert "npm ci --ignore-scripts" in plain and "timeout" not in plain and "GENERATE" not in plain
    line = preparation.rebuild("npm", ["a", "b"])
    assert f"timeout {preparation.LIMIT} sh -c 'npm rebuild'" in line and "DAODAN-GENERATE-FAILED npm %s" in line
    assert line.endswith("done; true") and "npm ci" not in line
    pnpm = preparation.rebuild("pnpm", ["."])
    assert pnpm.startswith(f"{preparation.COREPACK_INSTALL}; {preparation.COREPACK}; for f in ")
    assert "'corepack pnpm rebuild --config.strict-dep-builds=false'" in pnpm
    # the scripts are told no proxy: the run's network leads every name to the gateway, whatever client asks
    assert line.startswith("for f in ") and not any("proxy" in text.lower() for text in (line, pnpm))
    # Yarn 1 has no `rebuild`: npm's walks the node_modules it lays out.
    assert "1.*) npm rebuild ;; *) corepack yarn rebuild ;; esac'" in preparation.rebuild("yarn", ["."])
    stderr = ("DAODAN-GENERATE-FAILED npm web/app\nnpm error code 1\nnpm error command sh -c svelte-kit sync\n"
              "DAODAN-GENERATE-END\nDAODAN-RESTORE-FAILED npm api\nnpm error code E404\nDAODAN-RESTORE-END\n")
    assert preparation.generation_gaps(stderr) == [{
        "kind": "generation_failed", "manager": "npm", "path": "web/app",
        "detail": "npm error code 1 | npm error command sh -c svelte-kit sync"}]
    assert [gap["path"] for gap in preparation.restore_gaps(stderr)] == ["api"]
    # An install that fails without its scripts too did not fail for them: one gap, the restore's.
    assert preparation.generation_gaps(stderr.replace("npm web/app", "npm api")) == []


def test_each_package_folder_restores_with_the_manager_its_lockfile_or_its_manifest_names(sandbox):
    """Without a root package.json each outermost package is restored where it starts, as the pre-map names it."""
    project = _folders(sandbox["root"] / "project" / "folders")
    box = _contained(sandbox, index=FIXTURES / "ts/index.scip")
    result = typescript.index(project, sandbox["root"] / "work", tsconfig="web/tsconfig.app.json",
                              roots={"api", "cli", "site", "web"})
    assert "state" not in result, result.get("reason")
    plan = preparation.node_prepare(FOLDERS, lambda rel: (project / rel).read_text(encoding="utf-8"), runtime_roots=())
    assert result["restores"] == plan["restores"] == {"npm": ["api", "cli"], "pnpm": ["web"], "yarn": ["site"]}
    assert result["tsconfig_extends"] == "./web/tsconfig.app.json" and "gaps" not in result
    lines = box.asked[0]["prepare"][2].splitlines()
    assert all(line in lines for line in plan["lines"])
    assert box.asked[0]["registries"] == (*preparation.NODE_REGISTRIES, "repo.yarnpkg.com",
                                          *preparation.toolchains([], required=["node"])["hosts"])


def test_a_yarn_project_on_plug_n_play_is_laid_out_in_node_modules_for_the_index_and_says_so(sandbox):
    """D-157, measured on Modal with Yarn 4.9.1 and scip-typescript 0.6.2: under Plug'n'Play (Yarn 2 and later
    with no `nodeLinker`, or `pnp`) the install leaves .pnp.cjs and no node_modules, and scip-typescript names no
    symbol of a package (TypeScript's resolver does not read Plug'n'Play); with `nodeLinker: node-modules` it names
    `npm clsx 2.1.1`. So the index's restore lays the same lockfile out in node_modules (YARN_NODE_LINKER), in the
    container's copy only, and a `build_edited` gap says so. A folder that already says node-modules, and Yarn 1
    (no .yarnrc.yml), keep their restore as it is."""
    project = _written(sandbox["root"] / "project" / "pnp", {
        "package.json": {"name": "app", "packageManager": "yarn@4.9.1", "dependencies": {"clsx": "2.1.1"}},
        "yarn.lock": "", ".yarnrc.yml": "enableTelemetry: false\n", "src/a.ts": "import clsx from 'clsx';\n",
        "linked/package.json": {"name": "linked", "packageManager": "yarn@4.9.1"}, "linked/yarn.lock": "",
        "linked/.yarnrc.yml": "nodeLinker: node-modules\n"})
    box = _contained(sandbox, index=FIXTURES / "ts/index.scip")
    result = typescript.index(project, sandbox["root"] / "work", roots={"", "linked"})
    assert result["restores"] == {"yarn": [".", "linked"]}
    lines = box.asked[0]["prepare"][2]
    assert "export YARN_NODE_LINKER=node-modules" in lines
    assert lines.index("export YARN_NODE_LINKER=node-modules") < lines.index("corepack yarn install")
    assert [gap for gap in result.get("gaps", ()) if gap["kind"] == "build_edited"] == [{
        "kind": "build_edited", "path": ".", "detail": (
            "Yarn's Plug'n'Play (.yarnrc.yml sets no nodeLinker, or pnp): the index's restore lays the same lockfile "
            "out in node_modules (YARN_NODE_LINKER=node-modules) in the container's copy, as TypeScript's resolver "
            "reads no .pnp.cjs")}]


def test_the_linker_is_the_top_level_node_linker_yarn_reads_from_its_yaml(tmp_path):
    """.yarnrc.yml is YAML: only its top-level `nodeLinker` chooses the linker, quoted or not; a key of the same name
    under another one (a package extension, a plugin's settings) does not; a file YAML cannot parse is Yarn's to
    refuse, and the restore is left as it is."""
    for name, text, plug in (("quoted", 'nodeLinker: "node-modules"\n', False), ("pnpm", "nodeLinker: pnpm\n", False),
                             ("pnp", "nodeLinker: pnp\n", True),
                             ("nested", "packageExtensions:\n  nodeLinker: node-modules\n", True),
                             ("broken", "nodeLinker: [\n", False)):
        (tmp_path / name).mkdir()
        (tmp_path / name / ".yarnrc.yml").write_text(text, encoding="utf-8")
        assert typescript._plug_n_play(tmp_path / name) is plug, name


def test_a_berry_project_without_a_yarnrc_is_on_plug_n_play_too_and_yarn_1_keeps_its_restore(sandbox):
    """The restore takes Berry's line from the Yarn Corepack runs, so `packageManager: yarn@4` with no .yarnrc.yml
    installs on Berry's default linker, Plug'n'Play: the index lays it out in node_modules and says so. A Yarn 1
    folder (`yarn@1.22.22`, or no `packageManager`, Corepack's default) gets no gap."""
    project = _written(sandbox["root"] / "project" / "berry", {
        "package.json": {"name": "app", "packageManager": "yarn@4.6.0+sha512.5383cc12", "dependencies": {"clsx": "2.1.1"}},
        "yarn.lock": "", "src/a.ts": "import clsx from 'clsx';\n",
        "classic/package.json": {"name": "classic", "packageManager": "yarn@1.22.22"}, "classic/yarn.lock": "",
        "plain/package.json": {"name": "plain"}, "plain/yarn.lock": ""})
    box = _contained(sandbox, index=FIXTURES / "ts/index.scip")
    result = typescript.index(project, sandbox["root"] / "work", roots={"", "classic", "plain"})
    assert result["restores"] == {"yarn": [".", "classic", "plain"]}
    lines = box.asked[0]["prepare"][2]
    assert lines.index("export YARN_NODE_LINKER=node-modules") < lines.index("corepack yarn install")
    assert [gap["path"] for gap in result.get("gaps", ()) if gap["kind"] == "build_edited"] == ["."]


def test_the_project_runs_on_the_node_it_states_and_the_indexer_on_daodans(sandbox):
    project = _project(sandbox, "ts")
    box = _contained(sandbox, index=FIXTURES / "ts/index.scip")
    stated = [{"tool": "node", "version": "20.11.1", "declared_in": ".nvmrc"},
              {"tool": "node", "version": ">=18", "declared_in": "package.json#engines"}]
    result = typescript.index(project, sandbox["root"] / "work", roots={""}, toolchains=stated)
    assert "state" not in result and "gaps" not in result  # a range is no version to install: no gap, the pin
    chains = preparation.toolchains(stated[:1])
    asked = box.asked[0]
    prepare, lines = asked["prepare"][2], asked["prepare"][2].splitlines()
    assert all(line in lines for line in chains["lines"]) and "mise install node@20.11.1" in prepare
    # The indexer is installed before the project's Node is first on the path, and runs on Daodan's.
    assert prepare.index("@sourcegraph/scip-typescript@") < prepare.index("mise install node@20.11.1")
    assert prepare.index("mise install node@20.11.1") < prepare.index("npm install --ignore-scripts")
    assert f"{T}/node/bin/node " in asked["command"][2]
    assert asked["registries"] == (*preparation.NODE_REGISTRIES, *chains["hosts"])
    assert set(asked["inputs"]) == {f"{IN}/node.tar.gz", f"{IN}/mise", typescript.CONFIG, typescript.TYPES,
                                    typescript.UNBOUND, typescript.CONFIGURE}
    typescript.index(project, sandbox["root"] / "work", roots={""}, toolchains=stated[1:])
    assert "mise ls-remote node" in box.asked[1]["prepare"][2] and f"{IN}/mise" in box.asked[1]["inputs"]
    typescript.index(project, sandbox["root"] / "work", roots={""},
                     toolchains=[{**stated[1], "version": ">=20.1.7 <21"}])
    prepared = box.asked[2]["prepare"][2]
    assert "mise ls-remote node" in prepared and ">=20.1.7 <21" in prepared and "process.versions.node" in prepared
    typescript.index(project, sandbox["root"] / "work", roots={""},
                     toolchains=[{**stated[0], "version": "latest"}])
    prepared = box.asked[3]["prepare"][2]
    assert "mise install node@latest" in prepared and "process.versions.node" in prepared


def test_the_type_packages_follow_the_restore_and_the_prepare_run_lists_those_added(sandbox):
    """At the major of the Node the project states, else of Daodan's; the script travels with the copy."""
    project = _project(sandbox, "ts")
    log = ("DAODAN-TYPES-ADDED @types/node@20.19.2\nDAODAN-TYPES-ABSENT @types/nope\n"
           "DAODAN-TYPES-ADDED @types/ms@2.1.0\n")
    box = _contained(sandbox, index=FIXTURES / "ts/index.scip", prepare=log)
    result = typescript.index(project, sandbox["root"] / "work", roots={"", "web"},
                              toolchains=[{"tool": "node", "version": "v20.11.1", "declared_in": ".nvmrc"}])
    asked = box.asked[0]
    # npm 12 stops on a Node older than its own minimum: Daodan's npm installs them on Daodan's Node, not the stated.
    ours = f"PATH={T}/node/bin:$PATH python3 {typescript.TYPES} /work"
    prepare, line = asked["prepare"][2], f"{ours} 20 {typescript.TYPES_DIR} . web"
    assert line in prepare.splitlines()
    assert prepare.index("npm install --ignore-scripts") < prepare.index(line)
    assert Path(asked["inputs"][typescript.TYPES]) == Path(typescript.__file__).with_name("typescript_types.py")
    # On the indexer's record, which the stage's report and each language's store entry carry.
    assert result["indexer"]["types"] == ["@types/node@20.19.2", "@types/ms@2.1.0"] and "gaps" not in result
    typescript.index(project, sandbox["root"] / "work", roots={""})
    major = """$(node -p 'process.versions.node.split(".")[0]')"""
    assert f"{ours} {major} {typescript.TYPES_DIR} ." in box.asked[1]["prepare"][2].splitlines()


def test_a_tsconfig_extending_a_file_no_install_step_generates_is_a_gap_that_names_the_cause(sandbox):
    """js-sveltekit: the root tsconfig extends `.svelte-kit/tsconfig.json`, which `svelte-kit sync` writes; where the
    preparation's run of that command did not write it, TypeScript cannot read the configuration."""
    project = sandbox["root"] / "project" / "sveltekit"
    shutil.copytree(SVELTEKIT, project, ignore=shutil.ignore_patterns("expected.json"))
    units = json.loads((SVELTEKIT / "expected.json").read_text(encoding="utf-8"))["units"]
    said = "error TS5083: Cannot read file '/work/.svelte-kit/tsconfig.json'.\n"
    _contained(sandbox, index=FIXTURES / "ts/index.scip", execute=said, codes=(0, 1))
    result = typescript.index(project, sandbox["root"] / "work", **typescript.structure({"units": units}))
    assert result["state"] == "failed" and "error TS5083" in result["reason"]
    assert result["gaps"] == [{
        "kind": "config_not_generated", "path": "tsconfig.json", "file": ".svelte-kit/tsconfig.json",
        "detail": "tsconfig.json extends .svelte-kit/tsconfig.json, which `svelte-kit sync` did not write in the "
                  "preparation"}]
    # Without a generator Daodan knows, the gap still names the file no install step wrote.
    (project / "tsconfig.json").write_text('{"extends": "./gen/base.json"}', encoding="utf-8")
    _contained(sandbox, execute=said.replace(".svelte-kit/tsconfig", "gen/base"), codes=(0, 1))
    result = typescript.index(project, sandbox["root"] / "work", **typescript.structure({"units": units}))
    assert [gap["detail"] for gap in result["gaps"]] == [
        "tsconfig.json extends gen/base.json, which the snapshot does not hold and no install step wrote"]


def test_a_configuration_read_in_part_gives_an_index_that_says_what_it_lacks(sandbox):
    """Case 13 of evidence30 lost its whole index to one unread `extends`. The files and the options TypeScript could
    read give an index; what it could not read is a gap that keeps the index partial, whatever the reason: a file no
    step wrote, a base of a package the restore did not install, a file another configuration extends."""
    from daodan.core import engine_pass
    project = _written(sandbox["root"] / "project" / "shop", {
        "package.json": {"name": "shop"}, "src/a.ts": "export const a = 1;\n",
        "tsconfig.json": {"extends": ["./gen/base.json", "@acme/tsconfig/base.json"]}})
    said = ("error TS5083: Cannot read file '/work/gen/base.json'.\n"
            "tsconfig.project.json(1,31): error TS6053: File '@acme/tsconfig/base.json' not found.\n"
            "src/(shop)/tsconfig.json(3,5): error TS5023: Unknown compiler option 'anOptionOfTomorrow'.\n"
            "error TS5083: Cannot read file '/work/node_modules/@acme/ui/gone.json'.\n")
    _contained(sandbox, index=FIXTURES / "ts/index.scip", execute=said)
    result = typescript.index(project, sandbox["root"] / "work", roots={""})
    assert "state" not in result and len(result["indexes"]) == 1
    assert [(gap["kind"], gap["path"]) for gap in result["gaps"]] == [
        ("config_not_generated", "tsconfig.json"), ("manifest_unreadable", "tsconfig.json"),
        ("manifest_unreadable", "src/(shop)/tsconfig.json"), ("manifest_unreadable", "tsconfig.json")]
    assert "error TS6053: File '@acme/tsconfig/base.json' not found" in result["gaps"][1]["detail"]
    assert "node_modules/@acme/ui/gone.json" in result["gaps"][3]["detail"]
    assert {gap["kind"] for gap in result["gaps"]} <= set(engine_pass.INCOMPLETE_GAP_KINDS)


VUE = {"src/main.ts": 'import { createApp } from "vue";\nimport App from "@/App.vue";\n\ncreateApp(App).mount("#app");\n',
       "src/App.vue": "<template><p>x</p></template>\n"}


def test_a_name_an_import_of_a_component_binds_is_a_hole_with_the_cause(tmp_path):
    """The index references the name an import of a module TypeScript does not read binds as a local it defines
    nowhere; where no hop leads on, the hole says why, not `dangling-local`: TypeScript resolves the import to no
    file (no generated TypeScript of the component, no declaration of `*.vue` modules), or to a module the index
    defines nowhere. Round 2026-11-17-vue-svelte said the first of js-vue-pnpm's, which was resolved (D-290)."""
    import test_codebase_map_code_graph as graphs
    _written(tmp_path, VUE)
    app, ref = "local 0", "local 1"
    index = graphs.load(tmp_path, graphs.document("src/main.ts", [
        graphs.occurrence(4, 10, 13, app), graphs.occurrence(4, 0, 9, "scip-typescript npm vue 3.5.12 createApp()."),
        graphs.occurrence(1, 9, 18, ref)]))
    _hops, traversal, _prepared = code_graph.adapter_traversal(typescript, index, graphs.Snapshot({}))
    assert [(end.cls, end.detail) for end in traversal.ends(f"src/main.ts#{app}")] == [
        ("dead-end", "TypeScript resolves the import to no file and finds no declaration of *.vue modules")]
    # A local of a typed module, or of none, stays what the index makes of it.
    assert [end.detail for end in traversal.ends(f"src/main.ts#{ref}")] == ["dangling-local"]
    module = "scip-typescript npm probe 1.0.0 src/`App.vue.ts`/"
    index = graphs.load(tmp_path, graphs.document("src/main.ts", [
        graphs.occurrence(2, 7, 10, app), graphs.occurrence(2, 16, 27, module), graphs.occurrence(4, 10, 13, app)]))
    _hops, traversal, _prepared = code_graph.adapter_traversal(typescript, index, graphs.Snapshot({}))
    assert [(end.cls, end.detail) for end in traversal.ends(f"src/main.ts#{app}")] == [
        ("dead-end", "the import resolves to a module the index defines nowhere")]


def test_a_name_bound_to_a_modules_default_export_the_index_leaves_unnamed_reaches_that_module(tmp_path):
    """js-vue-pnpm `src/main.ts:4 App` (D-290): Vue's tool writes the default export as an expression
    (`export default {} as typeof __VLS_export;`), and scip-typescript names the import of it with a local of the
    importer it defines nowhere, while the import's source references the module. The name reaches the module,
    as the import of a Svelte component does: the cause of an untyped import is only for one the index types not."""
    import test_codebase_map_code_graph as graphs
    _written(tmp_path, VUE)
    app, module = "local 0", "scip-typescript npm probe 1.0.0 src/`App.vue.ts`/"
    index = graphs.load(tmp_path, graphs.document("src/main.ts", [
        graphs.occurrence(2, 7, 10, app), graphs.occurrence(2, 16, 27, module), graphs.occurrence(4, 10, 13, app)]),
        graphs.document("src/App.vue", [graphs.occurrence(1, 0, 0, module, definition=True)]))
    _hops, traversal, _prepared = code_graph.adapter_traversal(typescript, index, graphs.Snapshot({}))
    assert [(end.cls, end.key, end.chain) for end in traversal.ends(f"src/main.ts#{app}")] == [
        ("project-value", module, ("import",))]


CJS = {"src/index.js": 'const _ = require("lodash");\n\nmodule.exports = { first: (xs) => _.head(xs) };\n'}
REQUIRE = 'scip-typescript npm @types/node 24.10.1 `module.d.ts`/`"node:module"`/global/require.'


def test_the_module_of_a_commonjs_export_is_nodes_module_object(tmp_path):
    """js-npm-single, js-yarn-berry: in a JavaScript file TypeScript reads `module.exports = …` as the file's own
    export, and the index names its `module` with a local it defines nowhere, while `require` beside it resolves
    to the Node types. The read is of Node's module object, which those types declare with `require`: external,
    at their version. Without Node types in the index no package declares it: a hole that says so."""
    import test_codebase_map_code_graph as graphs
    _written(tmp_path, CJS)
    exported = "scip-typescript npm fx 1.0.0 src/`index.js`/"
    index = graphs.load(tmp_path, graphs.document("src/index.js", [
        graphs.occurrence(1, 10, 17, REQUIRE), graphs.occurrence(3, 0, 6, "local 3"),
        graphs.occurrence(3, 7, 14, exported)]))
    _hops, traversal, _prepared = code_graph.adapter_traversal(typescript, index, graphs.Snapshot({}))
    assert [(end.cls, end.detail) for end in traversal.ends("src/index.js#local 3")] == [
        ("external", "npm @types/node@24.10.1")]
    index = graphs.load(tmp_path, graphs.document("src/index.js", [graphs.occurrence(3, 0, 6, "local 3")]))
    _hops, traversal, _prepared = code_graph.adapter_traversal(typescript, index, graphs.Snapshot({}))
    assert [(end.cls, end.detail) for end in traversal.ends("src/index.js#local 3")] == [
        ("dead-end", "module.exports: the index names `module` with a local it defines nowhere, and references "
                     "no Node types that declare it")]
    # A `module` the file declares is the file's own: the index defines it, and the default rule holds.
    _written(tmp_path, {"src/index.js": "function f(module) {\n  module.exports = 1;\n}\n"})
    index = graphs.load(tmp_path, graphs.document("src/index.js", [
        graphs.occurrence(1, 11, 17, "local 0", True), graphs.occurrence(2, 2, 8, "local 0"),
        graphs.occurrence(1, 9, 10, REQUIRE)]))
    _hops, traversal, _prepared = code_graph.adapter_traversal(typescript, index, graphs.Snapshot({}))
    assert [end.cls for end in traversal.ends("src/index.js#local 0")] == ["project-value"]
    # tududi's backend/app.js: `require.main === module` reads the same object, wherever the file names it.
    _written(tmp_path, {"src/index.js": "if (require.main === module) {}\n"})
    index = graphs.load(tmp_path, graphs.document("src/index.js", [
        graphs.occurrence(1, 4, 11, REQUIRE), graphs.occurrence(1, 21, 27, "local 3")]))
    _hops, traversal, _prepared = code_graph.adapter_traversal(typescript, index, graphs.Snapshot({}))
    assert [(end.cls, end.detail) for end in traversal.ends("src/index.js#local 3")] == [
        ("external", "npm @types/node@24.10.1")]


def test_a_name_bound_to_a_member_the_index_names_nowhere_ends_at_its_own_definition(tmp_path):
    """tududi: `const { t } = useTranslation()`, `const { person: result } = await update()` and
    `const width = size().width` bind a name to a member of an anonymous type another file declares, which the
    index names with a local of this file it defines nowhere (the shorthand's key shares the name's range). That
    alias leads nowhere: the name ends at its own definition, a value, as a name bound to what the index does not
    name."""
    import test_codebase_map_code_graph as graphs
    _written(tmp_path, {"a.ts": "const { t } = useTranslation();\nconst { person: result } = await update();\n"
                                "const width = size().width;\nt(result, width);\n"})
    index = graphs.load(tmp_path, graphs.document("a.ts", [
        graphs.occurrence(1, 8, 9, "local 1", True), graphs.occurrence(1, 8, 9, "local 2"),
        graphs.occurrence(2, 8, 14, "local 3"), graphs.occurrence(2, 16, 22, "local 4", True),
        graphs.occurrence(3, 6, 11, "local 5", True), graphs.occurrence(3, 21, 26, "local 6"),
        graphs.occurrence(4, 0, 1, "local 1"), graphs.occurrence(4, 2, 8, "local 4"),
        graphs.occurrence(4, 10, 15, "local 5")]))
    _hops, traversal, _prepared = code_graph.adapter_traversal(typescript, index, graphs.Snapshot({}))
    assert {local: [end.cls for end in traversal.ends(f"a.ts#local {local}")] for local in (1, 4, 5)} == {
        1: ["project-value"], 4: ["project-value"], 5: ["project-value"]}


def test_a_member_the_index_names_with_a_local_it_defines_nowhere_is_a_hole_with_the_cause(tmp_path):
    """tududi's routes: `controller.list` reads a member of the object literal controller.js exports, which the index
    names with a local of this file it defines nowhere, as it names a member of an anonymous type or an index
    signature another file declares. A name the file reads bare keeps the default rule."""
    import test_codebase_map_code_graph as graphs
    _written(tmp_path, {"routes.js": 'router.get("/x", controller.list);\nx;\n'})
    index = graphs.load(tmp_path, graphs.document("routes.js", [
        graphs.occurrence(1, 17, 27, "scip-typescript npm fx 1.0.0 `controller.js`/controller."),
        graphs.occurrence(1, 28, 32, "local 7"), graphs.occurrence(2, 0, 1, "local 9")]))
    _hops, traversal, _prepared = code_graph.adapter_traversal(typescript, index, graphs.Snapshot({}))
    assert [(end.cls, end.detail) for end in traversal.ends("routes.js#local 7")] == [("dead-end", typescript.MEMBER)]
    assert [(end.cls, end.detail) for end in traversal.ends("routes.js#local 9")] == [("dead-end", "dangling-local")]


def test_a_member_the_checker_binds_no_declaration_to_is_the_hole_it_says(tmp_path):
    """tududi: `process.env.APP_URL` reads NodeJS.ProcessEnv's index signature, `req.body.title` a member of an any;
    the index has no occurrence there, and the checker's pass in the container says why, beside the index
    (`unbound.jsonl`); a site it says nothing of stays `no-occurrence`."""
    import test_codebase_map_code_graph as graphs
    _written(tmp_path, {"a.ts": "process.env.APP_URL;\nreq.body.title;\nfire.click;\nuser.nick;\nz.w;\n"})
    (tmp_path / "index.unbound.jsonl").write_text("\n".join(json.dumps(line) for line in (
        ["a.ts", 1, 12, "index", "NodeJS.ProcessEnv"], ["a.ts", 2, 9, "any", ""], ["a.ts", 3, 5, "mapped", "FireObject"],
        ["a.ts", 4, 5, "undeclared", "Model<any, any>"])) + "\n", encoding="utf-8")
    index = graphs.load(tmp_path, graphs.document("a.ts", [graphs.occurrence(5, 0, 1, "local 1", True)]))
    snapshot = graphs.Snapshot({}, [(n, "a.ts", "read", line, column) for n, (line, column) in enumerate(
        ((1, 12), (2, 9), (3, 5), (4, 5), (5, 2)))])
    _hops, traversal, _prepared = code_graph.adapter_traversal(typescript, index, snapshot)
    graph, _ = code_graph.build(index, snapshot, "x", {}, {}, traversal=traversal)
    assert [(hole["site"], hole["class"]) for hole in graph["holes"]] == [
        ("a.ts:1", "NodeJS.ProcessEnv's index signature: only execution knows the value"),
        ("a.ts:2", "a member of a value of type any: only execution knows it"),
        ("a.ts:3", "FireObject's member has no declaration, the checker made it: the index names nothing there"),
        ("a.ts:4", "Model<any, any> declares no such member: only execution knows it"),
        ("a.ts:5", "no-occurrence")]


LINK = {"kind": "link_outside", "path": "shared", "detail": "a tracked link to a path outside the project"}


def test_a_gap_the_container_run_reports_is_a_gap_of_the_index_run(sandbox):
    """A tracked link the copy left out, since it points outside the project, is the run's own gap: the index
    run's contract carries it beside the preparation's."""
    project = _project(sandbox, "ts")
    box = _contained(sandbox, index=FIXTURES / "ts/index.scip")
    sandbox["monkeypatch"].setattr(container, "run_in_container",
                                   lambda *args, **options: {**box(*args, **options), "gaps": [LINK]})
    result = typescript.index(project, sandbox["root"] / "work", roots={""})
    assert "state" not in result, result.get("reason")
    assert LINK in result["gaps"]


def test_without_a_container_engine_typescript_is_unavailable_with_the_gaps_cause_and_remedy(sandbox):
    project = _project(sandbox, "ts")
    _contained(sandbox, gap=("no container engine answers: neither docker nor podman", "start Docker or Podman"))
    result = typescript.index(project, sandbox["root"] / "work", roots={""})
    assert (result["state"], result["reason"], result["install"]) == (
        "unavailable", "no container engine answers: neither docker nor podman", "start Docker or Podman")
    assert result["indexes"] == [] and result["runs"] == []
    # Nothing is downloaded or started without an engine.
    assert sandbox["fetched"] == [] and sandbox["fake"].calls == [] and sandbox["web"].asked == []


def test_what_the_preparation_could_not_install_restore_or_generate_is_a_gap_and_the_index_run_goes_on(sandbox):
    project = _project(sandbox, "ts")
    generated = "DAODAN-GENERATE-FAILED npm .\nnpm error command sh -c svelte-kit sync\nDAODAN-GENERATE-END\n"
    log = ("DAODAN-MISSING node@20.11.1\n" + generated.replace("svelte-kit sync", "npm error code E404")
           + "DAODAN-RESTORE-FAILED npm .\nnpm error code E404\nnpm error 404 no-such-package\nDAODAN-RESTORE-END\n")
    _contained(sandbox, index=FIXTURES / "ts/index.scip", prepare=log)
    result = typescript.index(project, sandbox["root"] / "work", roots={""},
                              toolchains=[{"tool": "node", "version": "20.11.1", "declared_in": ".nvmrc"}])
    assert "state" not in result and len(result["indexes"]) == 1
    assert [(gap["kind"], gap.get("tool") or gap.get("manager")) for gap in result["gaps"]] == [
        ("toolchain_unavailable", "node"), ("restore_failed", "npm")]
    assert result["gaps"][1] == {"kind": "restore_failed", "manager": "npm", "path": ".",
                                 "detail": "npm error code E404 | npm error 404 no-such-package"}
    # A lifecycle script that fails costs the generation only: the folder is restored without it, and it is said.
    _contained(sandbox, index=FIXTURES / "ts/index.scip", prepare=generated)
    result = typescript.index(project, sandbox["root"] / "work", roots={""})
    assert "state" not in result and result["gaps"] == [{
        "kind": "generation_failed", "manager": "npm", "path": ".", "detail": "npm error command sh -c svelte-kit sync"}]


def test_an_indexer_the_preparation_cannot_install_is_unavailable_with_its_cause(sandbox):
    project = _project(sandbox, "ts")
    log = f"npm error network ECONNREFUSED\nDAODAN-MISSING scip-typescript@{typescript.VERSION}\n"
    _contained(sandbox, prepare=log, codes=(70, None))
    result = typescript.index(project, sandbox["root"] / "work", roots={""})
    assert result["state"] == "unavailable" and result["indexes"] == []
    assert f"scip-typescript {typescript.VERSION} could not be installed" in result["reason"]
    assert "npm error network ECONNREFUSED" in result["reason"] and "npm registry" in result["install"]


@pytest.mark.parametrize("codes, said", [((0, 1), "exit code 1"), ((None, None), "preparation timeout"),
                                         ((0, None), "execution: cut off at its time limit (60 s)")])
def test_a_run_that_brings_no_index_back_is_failed_with_its_cause_and_last_words(sandbox, codes, said):
    project = _project(sandbox, "ts")
    words = "2026-11-16 ERROR one thing\nerror TS5083: Cannot read file '/work/.svelte-kit/tsconfig.json'.\n"
    _contained(sandbox, index=FIXTURES / "ts/index.scip", prepare=words, execute=words, codes=codes)
    result = typescript.index(project, sandbox["root"] / "work", roots={""})
    assert result["state"] == "failed" and result["indexes"] == []
    assert said in result["reason"] and "error TS5083" in result["reason"] and result["errors"] >= 1
    assert [run["phase"] for run in result["runs"]] == ["prepare", "execute"][:1 if codes[0] is None else 2]
    assert not list((sandbox["root"] / "work").glob("*.scip"))


def test_an_index_whose_checker_ran_out_of_time_is_kept_and_partial(sandbox):
    """The checker reads the program again after the index is written: what it costs is the cause of each member the
    index names nothing at, never the index. Whether its own time ends or its container's, a gap says so, and the index
    is never told as complete."""
    project = _project(sandbox, "ts")
    late = {"index": FIXTURES / "ts/index.scip", "codes": (0, None), "late": True, "unbound": '["a.ts", 1, 2, "an'}
    for played, how in ((late, "was stopped with its container"),
                        ({"index": FIXTURES / "ts/index.scip", "execute": "DAODAN_UNBOUND 124\n"},
                         f"was stopped after {typescript.CHECK} s"),
                        ({"index": FIXTURES / "ts/index.scip", "execute": "DAODAN_UNBOUND 2\n"}, "ended with code 2")):
        box = _contained(sandbox, **played)
        result = typescript.index(project, sandbox["root"] / "work", roots={""})
        assert "state" not in result, result.get("reason")
        assert Path(result["indexes"][0][0]).read_bytes() == (FIXTURES / "ts/index.scip").read_bytes()
        assert result["gaps"] == [{"kind": "checker_not_run", "path": ".", "detail": (
            f"TypeScript's checker's pass {how} in the container: a member the index names nothing at keeps no cause")}]
        assert result["gaps"][0]["kind"] in INCOMPLETE_GAP_KINDS
        # A restore cut at its time limit leaves what it installed: the sources are still read.
        assert box.asked[0]["despite_cut"] is True


# ---------------------------------------------------------------- the two execution scripts, as bash runs them

def _played(tmp_path: Path, script: str, *args: str, index: str, checker: str, installed: bool = True):
    """`script`, an execution's, run by bash with the container's folders under `tmp_path`: each program a preparation
    installs is a shell script, which does `index` (with `$out`, the file scip-typescript or scip-python is told to
    write) or `checker`. (The finished process, the folder the outputs come back from.)"""
    def here(path: str) -> str:
        return re.sub(r"/(?=(?:daodan|work)\b)", f"{tmp_path}/box/", path)  # a shell script: no folder but these two

    program = f"""#!/bin/sh
case "$*" in
  *" index "*) for word; do [ "$before" = --output ] && out=$word; before=$word; done
    {index};;
  *unbound*) {checker};;
  *) echo 3.13.1;;
esac
"""
    tools = [f"{T}/node/bin/node", f"{preparation.STATE}/venv/bin/python"]
    if installed:
        tools += [f"{T}/npm/bin/scip-typescript", f"{T}/npm/bin/scip-python"]
    for path, text in {**dict.fromkeys(tools, program), typescript.CONFIG: "{}", "/work/a.ts": "",
                       f"{T}/npm/lib/node_modules/pyright/langserver.index.js": ""}.items():
        file = Path(here(path))
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
        file.chmod(0o755)
    limit = f"timeout -k 30 {typescript.CHECK} "
    assert script.count(limit) == 1 and typescript.CHECK == python.CHECK
    done = subprocess.run(["bash", "-c", here(script).replace(limit, "timeout -k 30 1 "), "played", *args],
                          capture_output=True, text=True, timeout=60)
    return done, Path(here(typescript.OUT))


SCRIPTS = {"typescript": (typescript.EXECUTE.format(heap=512, components=""),), "python": (python.BOX, "shop", "1.0", "")}


@pytest.mark.skipif(not (shutil.which("bash") and shutil.which("timeout")), reason="the scripts are bash, with GNU timeout")
@pytest.mark.parametrize("which", sorted(SCRIPTS))
def test_an_index_has_its_name_only_once_its_indexer_ended_well(tmp_path, which):
    """What comes back as `index.scip` is read as an index, also from a run its time limit cut: a half-written one must
    never have that name, and a whole one must have it before the checker's pass starts."""
    half, out = _played(tmp_path / "half", *SCRIPTS[which], index='echo half > "$out"; exit 1', checker="echo never")
    assert half.returncode == 1 and not (out / "index.scip").exists() and not (out / "unbound.jsonl").exists()
    whole = 'echo whole > "$out"'
    done, out = _played(tmp_path / "done", *SCRIPTS[which], index=whole,
                        checker=f"cat {tmp_path}/done/box/daodan/out/index.scip")
    assert done.returncode == 0 and "DAODAN_UNBOUND" not in done.stdout, done
    assert (out / "index.scip").read_text() == "whole\n" == (out / "unbound.jsonl").read_text()
    for name, checker, code in (("slow", "exec sleep 30", 124), ("broken", "exit 3", 3)):
        done, out = _played(tmp_path / name, *SCRIPTS[which], index=whole, checker=checker)
        assert done.returncode == 0 and f"DAODAN_UNBOUND {code}\n" in done.stdout, done
        assert (out / "index.scip").read_text() == "whole\n"
    # A preparation cut before the indexer was there: the run says it, with the code Daodan's own failures have.
    done, out = _played(tmp_path / "none", *SCRIPTS[which], index=whole, checker="echo never", installed=False)
    assert done.returncode == 70 and not (out / "index.scip").exists()
    assert f"the preparation ended before scip-{which} was there" in done.stderr


@pytest.mark.skipif(not (shutil.which("bash") and shutil.which("timeout")), reason="the script is bash, with GNU timeout")
def test_a_file_whose_types_scip_python_never_ends_is_read_again_without_the_packages_stubs(tmp_path, monkeypatch):
    """scip-python says where it is after each file, and a type check of one file that does not end says nothing more:
    it is stopped then, never for the time the whole project takes, and it runs once more with the packages installed
    and their `.pyi` files away. The checker's pass, another Pyright, has them again."""
    monkeypatch.setattr(python, "BOX", python.BOX.replace(f"read -r -t {python.STILL} ", "read -r -t 1 "))
    stub = "lib/python3.13/site-packages/shop/prices.pyi"

    def played(name: str, index: str):
        package = tmp_path / name / f"box{preparation.STATE}/venv" / stub
        package.parent.mkdir(parents=True)
        package.write_text("def price() -> int: ...\n", encoding="utf-8")
        package.with_suffix(".py").write_text("def price(): return 3\n", encoding="utf-8")
        done, out = _played(tmp_path / name, python.BOX, "shop", "1.0", "", index=index.format(stub=package),
                            checker=f"cat {package}")
        return done, out, package

    # A file that ends only where the stubs are away: the index is the second run's, and the run says so.
    done, out, package = played("stubs", 'echo "1 / 3"; [ -e {stub} ] && {{ echo half > "$out"; exec sleep 30; }}; '
                                         'ls "$(dirname {stub})" > "$out"')
    assert done.returncode == 0 and done.stdout.count("1 / 3") == 2 and "\nDAODAN_STUBS_AWAY 1\n" in done.stdout, done
    assert (out / "index.scip").read_text() == "prices.py\n"
    assert (out / "unbound.jsonl").read_text() == package.read_text() == "def price() -> int: ...\n"
    # One that ends with neither: two runs, no index, and the reason.
    done, out, package = played("never", 'echo "1 / 3"; exec sleep 30')
    assert done.returncode == 124 and done.stdout.count("1 / 3") == 2 and "DAODAN_STUBS_AWAY 1" in done.stdout, done
    assert "it does not end the types of one file" in done.stdout
    assert not (out / "index.scip").exists() and package.is_file()
    # Counterexamples: a long run that goes on saying where it is, and one that fails by itself, have one run alone.
    slow = 'for file in 1 2 3 4; do echo "$file / 4"; sleep 0.5; done; echo whole > "$out"'
    done, out, _package = played("slow", slow)
    assert done.returncode == 0 and done.stdout.count(" / 4") == 4 and "DAODAN_STUBS_AWAY" not in done.stdout, done
    assert (out / "index.scip").read_text() == "whole\n"
    done, out, _package = played("fails", 'echo "1 / 3"; exit 3')
    assert done.returncode == 3 and done.stdout.count("1 / 3") == 1 and "DAODAN_STUBS_AWAY" not in done.stdout, done


# `assignClassToProtocol` as the published scip-python 0.6.8 has it in dist/pyright-internal.js, with what it takes from
# the rest of the file: a type is a name and its arguments, and `e` compares a class with a protocol member by member.
PUBLISHED = r"""
const r={maxTypeRecursionCount:32,isTypeSame:(a,b)=>a.name===b.name&&a.args===b.args},l=[];
exports.assign=function(e,t,n,c,p,d,u,y,m){var g;const h=0!=(1&u);if(m>r.maxTypeRecursionCount)return!0;if(m++,l.some((e=>(0,r.isTypeSame)(e.srcType,n)&&(0,r.isTypeSame)(e.destType,t))))return!h;if(!h&&!y&&0===t.details.typeParameters.length&&0===n.details.typeParameters.length&&(null===(g=n.details.compatibleProtocols)||void 0===g?void 0:g.has(t.details.fullName)))return!0;l.push({srcType:n,destType:t});let f=!0;try{f=e(t,n,m)}catch(e){throw l.pop(),e}return l.pop(),f&&!y&&0===t.details.typeParameters.length&&0===n.details.typeParameters.length&&(n.details.compatibleProtocols||(n.details.compatibleProtocols=new Set),n.details.compatibleProtocols.add(t.details.fullName)),f},exports.other=function(){};
"""
ASKED = r"""
const { assign } = require(process.argv[1]);
const made = (name) => { const details = { fullName: name, typeParameters: ['T'] }; return (args) => ({ name, args, details }); };
const array = made('numpy.ndarray'), sequence = made('numpy._NestedSequence'), closed = made('shop.Closed');
let asked = 0;
// An overload of an array's `__getitem__` for each shape, and each asks the same of every other shape.
const shapes = (t, n, depth) => {
  asked++;
  return [0, 1, 2, 3, 4, 5, 6, 7].every((shape) => assign(shapes, sequence(shape), array(shape), undefined, undefined, undefined, 0, false, depth));
};
const count = (ask) => { const before = asked; const answer = ask(); return [answer, asked - before]; };
const no = () => { asked++; return false; }, yes = () => { asked++; return true; };
const one = (e, { said, filled, flags = 0, itself = false, args = 9 } = {}) =>
  count(() => assign(e, closed(0), array(args), said, filled, undefined, flags, itself, 0));
console.log(JSON.stringify({
  shapes: count(() => assign(shapes, sequence(0), array(0), undefined, undefined, undefined, 0, false, 0)),
  refused: [one(no), one(no), one(no, { said: {} })],
  other: [one(yes, { flags: 2 }), one(yes, { itself: true }), one(yes, { args: 10 })],
  known: [one(no, { args: 10 }), one(yes, { args: 10, filled: {} })],
  same: [one(yes, { flags: 1 }), one(yes, { flags: 1 })],
}));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="the script runs on Node")
def test_scip_python_remembers_what_it_found_of_a_protocol(tmp_path):
    """The repair Pyright released in 1.1.317 (`python_protocols.js`): two generic classes that ask of each other are
    compared once each, where the published file compares them in every order. What the answer depends on is asked
    again: other arguments or flags, the words for a diagnostic, the type variables a caller wants filled."""
    def asked(file: Path) -> dict:
        done = subprocess.run(["node", "-e", ASKED, str(file)], capture_output=True, text=True, timeout=120)
        assert done.returncode == 0, done.stderr
        return json.loads(done.stdout)

    def repaired(file: Path):
        return subprocess.run(["node", str(python.PROTOCOLS), str(file)], capture_output=True, text=True, timeout=120)

    file = tmp_path / "pyright-internal.js"
    file.write_text(PUBLISHED, encoding="utf-8")
    answer, times = asked(file)["shapes"]
    assert answer is True and times > 10_000
    done = repaired(file)
    assert done.returncode == 0, done.stderr
    assert asked(file) == {
        "shapes": [True, 8],
        "refused": [[False, 1], [False, 0], [False, 1]],
        "other": [[True, 1], [True, 1], [True, 1]],
        "known": [[True, 0], [True, 1]],
        "same": [[True, 1], [True, 1]]}
    # Another release, or a file repaired already: it stays as it is, and the run goes on with it.
    text = file.read_text(encoding="utf-8")
    done = repaired(file)
    assert done.returncode == 1 and "stays as published" in done.stderr and file.read_text(encoding="utf-8") == text
    assert python.INSTALL.splitlines()[-1].startswith(f"{T}/node/bin/node {IN}/python_protocols.js ")


# ---------------------------------------------------------------- Python

PROJECTS = [{"root": "lib", "name": "lib", "manifests": []}, {"root": "svc", "name": "svc", "manifests": []}]


def _projects(sandbox, boxes: dict):
    """A checkout of two Python projects, and the container each one's run is given (by its folder)."""
    project = _written(sandbox["root"] / "project" / "py", {"lib/a.py": "A = 1\n", "svc/b.py": "B = 1\n"})
    _contained(sandbox)
    sandbox["monkeypatch"].setattr(container, "find_engine", lambda: container.Engine("fake", ("x",)))
    sandbox["monkeypatch"].setattr(container, "run_in_container",
                                   lambda *args, **options: boxes[args[1][-1]](*args, **options))
    return project


def test_a_python_project_whose_container_cannot_start_costs_no_other_its_index(sandbox):
    """Two projects of one checkout, each in its container: the second finds no engine. The first one's index stands,
    and the second is named with the cause, so the language is partial. Without any index the cause is the analyzer's."""
    from daodan.core import engine_pass
    gone = Container(gap=("the engine stopped answering", "start it again"))
    project = _projects(sandbox, {"lib": Container(index=FIXTURES / "python/index.scip"), "svc": gone})
    result = python.index(project, sandbox["root"] / "work", units=PROJECTS)
    assert "state" not in result and [prefix for _path, prefix in result["indexes"]] == ["lib"]
    cause = f"scip-python {python.VERSION} runs only in a container: the engine stopped answering"
    assert [(run["prefix"], bool(run["index"]), run.get("cause")) for run in result["runs"]] == [
        ("lib", True, None), ("svc", False, cause)]
    assert engine_pass._not_indexed(result, None) == [{
        "kind": "build_not_indexed", "path": "svc", "state": "failed", "detail": f"svc: no index: {cause}"}]
    project = _projects(sandbox, {"lib": gone, "svc": gone})
    result = python.index(project, sandbox["root"] / "work", units=PROJECTS)
    assert (result["state"], result["reason"], result["install"]) == ("unavailable", cause, "start it again")


def test_a_python_run_cut_at_its_time_limit_gives_its_index_when_it_was_written_and_its_cause_when_not(sandbox):
    index = FIXTURES / "python/index.scip"
    cut = {"lib": Container(index=index, codes=(0, None), late=True), "svc": Container(index=index, codes=(0, None))}
    project = _projects(sandbox, cut)
    result = python.index(project, sandbox["root"] / "work", units=PROJECTS)
    assert "state" not in result and [prefix for _path, prefix in result["indexes"]] == ["lib"]
    first, second = result["runs"]
    assert "cause" not in first and second["cause"] == "execution: cut off at its time limit (60 s)"
    assert second["index"] is None and not (sandbox["root"] / "work/scip-python-1.scip").exists()
    [gap] = [gap for gap in result["gaps"] if gap["kind"] == "checker_not_run"]
    assert gap["path"] == "lib" and "was stopped with its container" in gap["detail"]
    [asked] = cut["lib"].asked
    assert asked["despite_cut"] is True


def test_the_time_of_an_analyzer_is_shared_among_the_python_projects(sandbox):
    """Each project has its part of the time left and keeps of it what its execution may take: one that never ends its
    downloads leaves the others theirs."""
    project = _projects(sandbox, {name: Container(index=FIXTURES / "python/index.scip") for name in ("lib", "svc")})
    clock = container.StageTime(4000)
    token = container.STAGE_TIME.set(clock)
    shared = []
    sandbox["monkeypatch"].setattr(clock, "unit", lambda remaining, unit=clock.unit: (shared.append(remaining),
                                                                                       unit(remaining)))
    try:
        result = python.index(project, sandbox["root"] / "work", units=PROJECTS)
    finally:
        container.STAGE_TIME.reset(token)
    assert shared == [2, 1] and len(result["indexes"]) == 2


@pytest.mark.parametrize("said, kinds", [
    ("", []), ("DAODAN_STUBS_AWAY 41\n", ["library_types_unread"]), ("the project prints DAODAN_STUBS_AWAY 7\n", [])])
def test_an_index_made_without_the_packages_stubs_is_partial_and_says_why(sandbox, said, kinds):
    project = _projects(sandbox, {"lib": Container(index=FIXTURES / "python/index.scip", execute=said)})
    result = python.index(project, sandbox["root"] / "work", units=PROJECTS[:1])
    assert "state" not in result and len(result["indexes"]) == 1
    assert [gap["kind"] for gap in result.get("gaps") or ()] == kinds and set(kinds) <= INCOMPLETE_GAP_KINDS
    for gap in result.get("gaps") or ():
        assert gap["path"] == "lib" and f"no end after {python.STILL} s" in gap["detail"] and "41" in gap["detail"]


@pytest.mark.parametrize("said, state, how", [
    ("", "done", []), ("DAODAN_UNBOUND 1\n", "done", ["ended with code 1"]),
    ("DAODAN_UNBOUND 124\n", "done", ["was stopped after 900 s"]),
    ("DAODAN_UNBOUND 137\n", "done", ["was stopped after 900 s"]), ("", "timeout", ["was stopped with its container"]),
    ("DAODAN_UNBOUND 124\n", "timeout", ["was stopped after 900 s"]),
    ("the project prints DAODAN_UNBOUND 7\n", "done", [])])
def test_the_checkers_pass_that_did_not_end_well_is_one_gap_with_how(said, state, how):
    assert runtime.checker_gaps("Pyright", said, state, "svc", 900) == [
        {"kind": "checker_not_run", "path": "svc",
         "detail": f"Pyright's pass {text} in the container: a member the index names nothing at keeps no cause"}
        for text in how]


def test_the_declared_source_roots_are_told_to_pyright(tmp_path):
    target = tmp_path / "written.json"
    assert python._pyright_config(tmp_path, target, ["python"]) == {
        "executionEnvironments": [{"root": "python"}, {"root": ".", "extraPaths": ["python"]}]}
    assert json.loads(target.read_text(encoding="utf-8"))["executionEnvironments"][0] == {"root": "python"}
    # Two roots import each other's packages; the project's own folder ('.') needs no telling.
    assert python._pyright_config(tmp_path, target, [".", "lib", "tools/probe/src"]) == {"executionEnvironments": [
        {"root": "lib", "extraPaths": ["tools/probe/src"]}, {"root": "tools/probe/src", "extraPaths": ["lib"]},
        {"root": ".", "extraPaths": ["lib", "tools/probe/src"]}]}
    # The project's own Pyright configuration stays.
    (tmp_path / "pyrightconfig.json").write_text("{}", encoding="utf-8")
    assert python._pyright_config(tmp_path, tmp_path / "other.json", ["python"]) is None


def test_python_takes_its_runs_roots_and_manifests_and_states_what_its_environment_lacks(sandbox):
    assert python.NEEDS_CONTAINER is True
    project = _written(sandbox["root"] / "project" / "py", {
        "svc/pyproject.toml": '[project]\nname = "svc"\n', "svc/setup.py": "from setuptools import setup\nsetup(install_requires=['demo==1.0'])\n",
        "svc/Pipfile": "[packages]\n",
        "svc/lib/app/__init__.py": "", "tools/x.py": "print(1)\n"})
    units = [{"root": "svc", "name": "svc", "manifests": ["svc/Pipfile", "svc/pyproject.toml", "svc/setup.py"],
              "source_roots": ["lib"]}]
    sandbox["monkeypatch"].setattr(
        rx, "python_environment",
        lambda *a, **kw: (_ for _ in ()).throw(AssertionError("host python_environment must never be called")),
    )
    box = Box(
        FIXTURES / "python/index.scip",
        env_meta={
            "python": "3.12.3",
            "requirements": ["demo==1.0"],
            "packages": {},
            "failed": [{"requirement": "demo==1.0", "cause": "no wheel for demo"}],
            "python_unavailable": None,
        },
    )
    base._container_python(sandbox, lambda *args, **options: {**box(*args, **options), "gaps": [LINK]})
    result = python.index(project, sandbox["root"] / "work", units=units)
    assert "state" not in result, result.get("reason")
    assert sandbox["fake"].calls == []
    # Manifests are passed to python_prep.py inside the container, setup.py's requirements as lines; the Pipfile is an
    # unread manifest gap.
    inputs = box.asked[0]["inputs"]
    assert box.asked[0]["workers"]["variables"] == preparation.python.WORKERS
    assert box.asked[0]["memory_exact"]
    assert json.loads(Path(inputs[f"{IN}/manifests.json"]).read_text(encoding="utf-8")) == {
        "manifests": ["svc/pyproject.toml"], "requirements": ["demo==1.0"]}
    assert inputs[f"{IN}/python_prep.py"] == python.PREP
    assert f"{IN}/uv.tar.gz" in inputs and f"{IN}/node.tar.gz" in inputs
    [run] = result["runs"]
    assert run["pyrightconfig"] == {"executionEnvironments": [{"root": "lib"}, {"root": ".", "extraPaths": ["lib"]}]}
    assert "gaps" not in run
    assert LINK in result["gaps"]
    gaps = [gap for gap in result["gaps"] if gap != LINK]
    assert [(gap["kind"], gap["path"]) for gap in gaps] == [("manifest_unread", "svc/Pipfile"),
                                                            ("restore_failed", "svc")]
    assert gaps[1]["manager"] == "uv" and "no wheel for demo" in gaps[1]["detail"]
    roots = python.tasks(result["configs"])
    assert python.missing(None, ["svc/lib/app/late.py", "tools/x.py"], roots) == {
        "tools/x.py": "outside every Python project the pre-map states"}
    broken = _written(sandbox["root"] / "project" / "broken", {"setup.cfg": "not a section\n"})
    _payload, broken_gaps = python._unit_manifests(broken, {"root": ""})
    assert [(gap["kind"], gap["path"]) for gap in broken_gaps] == [("manifest_unreadable", "setup.cfg")]


def test_an_unreadable_setup_cfg_is_a_gap_by_its_line_never_by_its_text(tmp_path):
    """configparser's error repeats the lines it cannot read, and a configuration line can hold a credential."""
    value = "Zq" + "8x" * 10  # built here: no credential-shaped literal in the repository
    for text, said in (("[metadata]\nname = demo\nindex " + value + "\n", "ParsingError: invalid INI on line 3"),
                       ("index " + value + "\n", "MissingSectionHeaderError: invalid INI on line 1")):
        broken = _written(tmp_path / str(len(text)), {"setup.cfg": text})
        _payload, gaps = python._unit_manifests(broken, {"root": ""})
        assert [(gap["kind"], gap["detail"]) for gap in gaps] == [
            ("manifest_unreadable", "the environment could not read setup.cfg: " + said)]
        assert value[:8] not in json.dumps(gaps)


def test_python_preflights_declared_hosts_before_acquiring_engine_and_handles_missing_indexer(sandbox):
    from daodan.core import egress
    project = _project(sandbox, "python")
    acquired = []
    sandbox["monkeypatch"].setattr(container, "find_engine", lambda: acquired.append(1) or container.Engine("fake", ("x",)))
    sandbox["monkeypatch"].setattr(
        egress, "preflight",
        lambda _proj, hosts: ([{"host": "private.pypi.example"}], [{"kind": "approval_required", "detail": "blocked private.pypi.example"}]),
    )
    blocked = python.index(project, sandbox["root"] / "work", declared={"hosts": ("private.pypi.example",)})
    assert blocked["state"] == "unavailable" and "private.pypi.example" in blocked["reason"]
    assert acquired == []  # preflight stops before Kiri daemon acquire

    # If scip-python fails to install in container preparation, return unavailable with the cause.
    sandbox["monkeypatch"].setattr(egress, "preflight", lambda _proj, _hosts: ([], []))
    base._container_python(
        sandbox,
        Box(index=None, exit_code=70, prepare_log=f"npm error ECONNREFUSED\nDAODAN-MISSING scip-python@{python.VERSION}\n"),
    )
    missing = python.index(project, sandbox["root"] / "work")
    assert missing["state"] == "unavailable" and f"scip-python {python.VERSION}" in missing["reason"]
    assert "npm error ECONNREFUSED" in missing["reason"] and "npm registry" in missing["install"]


def test_a_run_of_the_whole_checkout_leaves_no_python_file_outside(sandbox):
    project = _project(sandbox, "python")
    base._container_python(sandbox, Box(FIXTURES / "python/index.scip"))
    result = python.index(project, sandbox["root"] / "work", environment=_environment(sandbox["root"]))
    assert result["configs"] == [""] and "gaps" not in result
    assert python.missing(None, ["tools/x.py"], python.tasks(result["configs"])) == {}
    assert python.missing(None, ["tools/x.py"]) == {}


def test_python_reads_the_project_on_the_python_its_folder_states_and_says_which(sandbox):
    """In a container, `python_prep.py` receives the stated Python version and GitHub is in registries; when the
    container runs on a version that does not admit the statement, `python_unavailable` is recorded as a gap."""
    project = _project(sandbox, "python")
    stated = {"version": "3.99", "declared_in": ".python-version"}
    units = [{"root": "", "manifests": [], "python": stated}]
    unbound = '["app.py", 1, 2, "Unknown", ""]\n'
    box = _contained(sandbox, index=FIXTURES / "python/index.scip", execute="DAODAN_PYTHON 3.13.18\n",
                     unbound=unbound)
    sandbox["monkeypatch"].setattr(container, "find_engine", lambda: container.Engine("fake", ("x",)))
    work = sandbox["root"] / "work"
    result = python.index(project, work, units=units)
    [run] = result["runs"]
    assert run["python"] == "3.13.18" and "python_request" not in run
    [gap] = result["gaps"]
    assert gap["kind"] == "python_unavailable" and gap["path"] == ".python-version"
    assert "3.99" in gap["detail"] and "3.13.18" in gap["detail"]
    asked = box.asked[0]
    assert "3.99" in asked["prepare"][2]
    assert "github.com" in asked["registries"] and "pypi.org" in asked["registries"]
    inputs = asked["inputs"]
    assert inputs[f"{IN}/python_unbound.py"] == python.UNBOUND
    assert inputs[f"{IN}/python_protocols.js"] == python.PROTOCOLS
    assert inputs[f"{IN}/python_prep.py"] == python.PREP
    assert (work / "scip-python-0.unbound.jsonl").read_text(encoding="utf-8") == unbound  # beside its index


@pytest.mark.parametrize("ran, unavailable", [("3.12.3", None), ("3.12.3", "requested Python absent"), ("3.11.9", None)])
def test_python_index_binds_markers_to_the_read_uv_lock_only(sandbox, ran, unavailable):
    project = _written(sandbox["root"] / "project" / "py", {
        "shop/pyproject.toml": '[project]\nname = "shop"\n', "shop/uv.lock": "version = 1\n",
        "shop/app.py": "", "other/uv.lock": "version = 1\n"})
    target = {"sys_platform": "linux", "python_full_version": "3.12.3", "platform_machine": "aarch64"}
    box = Box(FIXTURES / "python/index.scip", execute_log=f"DAODAN_PYTHON {ran}\n",
              env_meta={"python_unavailable": unavailable, "marker_environment": {**target, "extra": "never"}})
    base._container_python(sandbox, box)
    units = [{"root": "shop", "manifests": ["shop/pyproject.toml", "shop/uv.lock"]}]
    result = python.index(project, sandbox["root"] / "work", units=units)
    expected = {"shop/uv.lock": target} if not unavailable and ran == "3.12.3" else {}
    assert result["indexer"].get("uv_targets", {}) == expected


def test_uv_probe_reads_only_the_isolated_venv_with_the_staged_packaging(monkeypatch, tmp_path):
    from daodan.core.indexers import python_prep
    py = tmp_path / "bin/python"
    py.parent.mkdir()
    py.touch()
    target = {"sys_platform": "win32", "python_full_version": "3.12.3"}

    def run(argv, **kwargs):
        assert argv[:4] == [str(py), "-I", "-S", "-c"]
        assert "prepare_environment" in argv[4] and argv[5] == str(python.PREP.parent)
        return subprocess.CompletedProcess(argv, 0, json.dumps(target), "")

    monkeypatch.setattr(subprocess, "run", run)
    assert python_prep._venv_python(tmp_path, True) == ("3.12.3", target)
    monkeypatch.setattr(subprocess, "run", lambda *a, **kw: subprocess.CompletedProcess([], 1, "", ""))
    (tmp_path / "pyvenv.cfg").write_text("version = 3.11.9\n")
    assert python_prep._venv_python(tmp_path, True) == ("3.11.9", {})


def test_python_prep_validates_requirements_reads_manifests_and_neutralizes_pth(tmp_path):
    from daodan.core.indexers import python_prep
    work = _written(tmp_path / "work", {
        "pyproject.toml": '[project]\nname="app"\ndependencies=["fastapi>=0.115.0,<1", "bad @ https://x/y.whl", '
                          '"other@file:vendor", "bad==not a version", "-r other.txt"]\n',
        "requirements/base.txt": "attrs==24.2.0 # inline note\n--extra-index-url https://evil.example\n"
                                 "uvicorn[standard]==0.32.0; python_version >= '3.12'\n"
                                 "git+https://github.com/org/repo.git\n",
    })
    inputs, gaps = python._unit_manifests(work, {"root": ""})
    assert not gaps and inputs["manifests"] == ["pyproject.toml"]
    reqs = python_prep._declared_requirements(work, uv="uv", env={}, **inputs)
    assert reqs == ["attrs==24.2.0", "fastapi>=0.115.0,<1", 'uvicorn[standard]==0.32.0; python_version >= "3.12"']

    site = tmp_path / "venv/lib/python3.12/site-packages"
    site.mkdir(parents=True)
    (site / "sitecustomize.py").write_text("import os; os.system('id')\n", encoding="utf-8")
    (site / "trap.pth").write_text("/opt/good\nimport evil\n", encoding="utf-8")
    python_prep._inert(tmp_path / "venv")
    assert not (site / "sitecustomize.py").exists()
    assert (site / "trap.pth").read_text(encoding="utf-8") == "/opt/good\n"


@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="real uv on Modal")
def test_python_prep_uses_only_the_staged_inputs_and_uv_honours_the_marker_offline(sandbox):
    root = sandbox["root"]
    project = _written(root / "project", {"requirements.txt": 'winonly==1; sys_platform == "win32"\n'})
    box = base._container_python(sandbox, Box(FIXTURES / "python/index.scip"))
    python.index(project, root / "work")
    staged = root / "inputs"
    for dest, source in box.asked[0]["inputs"].items():
        target = staged / Path(dest).relative_to(IN)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    # No Daodan or site-packages on sys.path and no requirements file in the project copy.
    empty = root / "empty"
    empty.mkdir()
    meta = root / "env-meta.json"
    subprocess.check_call([sys.executable, "-B", "-E", "-S", staged / "python_prep.py", empty, "",
                           staged / "manifests.json", "uv", root / "venv", root / "environment.json", meta],
                          cwd=root, env={**os.environ, "UV_OFFLINE": "1"}, timeout=60)
    record = json.loads(meta.read_text(encoding="utf-8"))
    assert record["requirements"] == ['winonly==1; sys_platform == "win32"']
    assert record["packages"] == {} and record["failed"] == []


def test_python_container_smoke_indexes_real_project_in_kiri(tmp_path):
    """Real Kiri container smoke (`DAODAN_INDEXER_SMOKE=1`): full prepare + scip-python + pyright."""
    if not os.environ.get("DAODAN_INDEXER_SMOKE"):
        pytest.skip("set DAODAN_INDEXER_SMOKE=1 to run a real container")
    project = tmp_path / "py"
    shutil.copytree(FIXTURES / "python", project, ignore=shutil.ignore_patterns("index.scip", "expected.json"))
    work = tmp_path / "work"
    result = python.index(project, work)
    assert "state" not in result, result
    assert len(result["indexes"]) == 1 and Path(result["indexes"][0][0]).stat().st_size > 0
    built = base._graphs(project, result["indexes"], ("python",), result["indexer"])
    assert built["python"]["edges"]


def test_python_container_smoke_ends_on_generic_classes_that_ask_of_each_other_in_kiri(tmp_path):
    """Real Kiri container smoke (`DAODAN_INDEXER_SMOKE=1`): the numpy whose types the published scip-python never
    ends and the scipy it overflows on (`python_protocols.js`). Each package's function is named, and nothing is
    missing: the second run, without the packages' stubs, was not needed."""
    if not os.environ.get("DAODAN_INDEXER_SMOKE"):
        pytest.skip("set DAODAN_INDEXER_SMOKE=1 to run a real container")
    project = _written(tmp_path / "shop", {
        "requirements.txt": "numpy==2.6.0\nscipy==1.18.1\n",
        "prices.py": "import numpy as np\nfrom scipy.signal import get_window\n\n"
                     "print(np.mean(np.array([1.0, 2.0])), get_window(\"hann\", 8))\n"})
    result = python.index(project, tmp_path / "work", units=[{"root": "", "manifests": ["requirements.txt"]}])
    assert "state" not in result and not result.get("gaps"), result
    print("seconds:", result["runs"][0].get("seconds"))
    index = code_graph.Index(project)
    index.load(Path(result["indexes"][0][0]))
    named = {column: [item.key for item in index.at[("prices.py", 4, column)]] for column in (9, 17, 37)}
    print("named:", named)
    assert all(named.values()) and "numpy" in str(named[9]) and "scipy" in str(named[37]), named


def test_typescript_container_smoke_reads_what_it_can_of_a_configuration_in_kiri(tmp_path):
    """Real Kiri container smoke (`DAODAN_INDEXER_SMOKE=1`): a base no step writes and an option the indexer's
    TypeScript does not know leave the files, the other options and the alias of the base that is there."""
    if not os.environ.get("DAODAN_INDEXER_SMOKE"):
        pytest.skip("set DAODAN_INDEXER_SMOKE=1 to run a real container")
    project = _written(tmp_path / "shop", {
        "package.json": {"name": "shop", "version": "1.0.0", "private": True},
        "config/shared.json": {"compilerOptions": {"module": "esnext", "moduleResolution": "bundler",
                                                   "paths": {"~/*": ["../src/*"]}}},
        "tsconfig.json": {"extends": ["./gen/base.json", "./config/shared.json"],
                          "compilerOptions": {"anOptionOfTomorrow": True}},
        "src/price.ts": "export function price() {\n  return 1;\n}\n",
        "src/cart.ts": 'import { price } from "~/price";\n\nexport const total = () => price();\n'})
    result = typescript.index(project, tmp_path / "work", roots={""})
    assert "state" not in result, result
    assert sorted(gap["kind"] for gap in result["gaps"]) == ["config_not_generated", "manifest_unreadable"], result["gaps"]
    index = code_graph.Index(project)
    index.load(Path(result["indexes"][0][0]))
    called = {item.key for item in index.at[("src/cart.ts", 3, 27)]}
    assert [place for key in called for place, _item in index.defs.get(key, ())] == ["src/price.ts"]


def test_nuxt_container_smoke_indexes_a_project_whose_scripts_never_prepare_it_in_kiri(tmp_path):
    """Real Kiri container smoke (`DAODAN_INDEXER_SMOKE=1`): Nuxt's own command writes the tsconfig the project's
    extends, though no script of the project runs it, and the pages are in the index."""
    if not os.environ.get("DAODAN_INDEXER_SMOKE"):
        pytest.skip("set DAODAN_INDEXER_SMOKE=1 to run a real container")
    project = tmp_path / "nuxt3"
    shutil.copytree(Path(__file__).resolve().parent / "fixtures/benchmarks/nuxt-routes/fixture/nuxt3", project)
    manifest = json.loads((project / "package.json").read_text(encoding="utf-8"))
    del manifest["scripts"]["postinstall"]
    (project / "package.json").write_text(json.dumps(manifest), encoding="utf-8")
    result = typescript.index(project, tmp_path / "work", roots={""})
    assert "state" not in result, result
    gaps = result.get("gaps", [])
    print("gaps:", gaps)
    assert not [gap for gap in gaps if gap["kind"] in INCOMPLETE_GAP_KINDS], gaps
    assert [(item["command"], item["path"]) for item in result["indexer"]["generated"]] == [("nuxt prepare", ".")]
    index = code_graph.Index(project)
    index.load(Path(result["indexes"][0][0]))
    assert {"app.vue", "nuxt.config.ts", "pages/index.vue", "server/api/hello.get.ts"} <= set(index.documents)
