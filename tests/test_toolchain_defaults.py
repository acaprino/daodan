"""The version choice belongs to the preparation. No tool or project runs on the host."""
import os
import subprocess

import pytest

from daodan.core import container_runner, preparation
from daodan.core.dynamic import runner
from daodan.core.preparation import jvm, native_tools, node


@pytest.mark.parametrize("tool", sorted(preparation.MISE_HOSTS))
def test_each_supported_installer_resolves_an_absent_version_exactly_once(tool):
    empty = {"tool": tool, "version": None}
    plan = preparation.toolchains([empty], required=(tool, tool))
    assert plan == preparation.toolchains([], required=(tool,))
    assert not plan["gaps"] and plan["files"].count(preparation.MISE) == 1
    script = "\n".join(plan["lines"])
    backend = "pypi:tox" if tool == "tox" else tool
    assert script.count(f" latest {backend}") == 1
    assert f' install {backend}@"$v"' in script and f"DAODAN-MISSING {tool}@latest" in script
    assert empty == {"tool": tool, "version": None}
    assert preparation.mised_tools([], required=(tool,)) == {tool}


@pytest.mark.parametrize(("tool", "pin"), [("arm-none-eabi", "15.2.rel1"), ("vcpkg", "2026-10-29"),
                                            ("conan", "2.34.0")])
def test_native_dependencies_keep_their_own_version_request(tool, pin):
    command = {"tool": "cmake", "needs": [tool]}
    setup, *_ = container_runner.plan("cmake", [command])
    assert f"DAODAN-MISSING {tool}@latest" in setup["argv"][2]
    setup, *_ = container_runner.plan("cmake", [command], [{"tool": tool, "version": pin}])
    assert f"DAODAN-MISSING {tool}@{pin}" in setup["argv"][2]
    assert f"DAODAN-MISSING {tool}@latest" not in setup["argv"][2]


def test_cargo_minimums_do_not_pin_the_toolchain_of_other_workspaces():
    stated = [{"tool": "rust", "version": "1.77.2", "declared_in": "legacy/Cargo.toml"},
              {"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml#L6"}]
    assert preparation.requests(stated) == []
    assert preparation.toolchains(stated) == preparation.toolchains([], required=("rust",))
    for declarations in (stated, stated[::-1]):
        assert container_runner.plan("cargo", [], declarations) == container_runner.plan("cargo", [])
    assert [item["version"] for item in stated] == ["1.77.2", "1.85"]


@pytest.mark.parametrize(("site", "version"), [
    ("rust-toolchain", "stable"), ("rust-toolchain.toml", "1.85.1"), (".tool-versions", "1.86.0"),
])
def test_cargo_minimum_keeps_an_explicit_project_rust_request(site, version):
    request = {"tool": "rust", "version": version, "declared_in": site}
    minimum = {"tool": "rust", "version": "1.77.2", "declared_in": "member/Cargo.toml"}
    for stated in ([minimum, request], [request, minimum]):
        assert preparation.requests(stated) == [request]
        assert container_runner.plan("cargo", [], stated) == container_runner.plan("cargo", [], [request])


def test_arm_uses_only_official_release_identifiers():
    assert native_tools.arm_release("16.2.rel1") and native_tools.arm_release("13.2.Rel1")
    for bad in ("12.2.mpacbti-bet1", "15.3.rc1", "16.2.rel", "16.2.rel1-rc", "16.2.rel1/other"):
        assert not native_tools.arm_release(bad)


def test_corrupt_native_download_leaves_no_executable(tmp_path, monkeypatch):
    from io import BytesIO
    monkeypatch.setattr(native_tools, "urlopen", lambda *args, **kwargs: BytesIO(b"altered"))
    with pytest.raises(ValueError, match="SHA-256"):
        native_tools.download("https://example.invalid", "0" * 64, tmp_path / "compiler")
    assert not list(tmp_path.iterdir())


def test_vcpkg_rejects_a_prerelease_before_checkout(tmp_path, monkeypatch):
    from io import BytesIO
    body = b'{"tag_name":"2026-12-01","prerelease":true,"draft":false}'
    monkeypatch.setattr(native_tools, "urlopen", lambda *args, **kwargs: BytesIO(body))
    with pytest.raises(ValueError, match="stable"):
        native_tools.vcpkg("latest", tmp_path, tmp_path)
    assert not list(tmp_path.iterdir())


def test_only_missing_requirements_are_filled_in_and_unknown_backends_never_run():
    assert not preparation.toolchains([])["lines"]
    request = {"tool": "node", "version": "22.14.0", "declared_in": "web/.nvmrc"}
    plan = preparation.toolchains([{"tool": "node"}, request], required=["node", "go", "custom:unsafe"])
    script = "\n".join(plan["lines"])
    assert "install node@22.14.0 " in script and " latest node" not in script
    assert " latest go" in script and "custom:unsafe" not in script
    assert [gap["tool"] for gap in plan["gaps"]] == ["custom:unsafe"]
    conflict = preparation.toolchains([request, {"tool": "node", "version": ">=25"}], required=["node"])
    assert conflict["gaps"] and not conflict["lines"]
    unsupported = preparation.toolchains([{"tool": "zig", "version": ">1"}], required=["zig"])
    assert unsupported["gaps"] and not unsupported["lines"]


FAKE_MISE = r"""#!/bin/sh
echo "$*" >> "$CALLS"
case "$1" in
  latest) [ "$RELEASE" != offline ] || exit 1; echo "$RELEASE";;
  install) test -z "$FAIL";;
  bin-paths) test -z "$EMPTY" && echo "$REAL";;
  x) printf '%s\n' "$2";;
  *) exit 2;;
esac
"""


@pytest.mark.parametrize("release", [
    "26.0.0-rc.1", "3.15.0b1", "27-ea+14", "1.0-alpha", "preview", "latest",
    "nightly", "offline", "", '1.2.3"; exit 0', "1.0\n2.0", "3..0", "3.+1", "3+1+2", "3.2+1.1",
])
def test_untrusted_or_prerelease_answer_cannot_install_or_execute(tmp_path, release):
    result, calls = resolve(tmp_path, release)
    assert result.returncode and "DAODAN-MISSING node@latest" in result.stderr
    assert calls == ["latest node"]


def resolve(tmp_path, release, **options):
    (tmp_path / "bin").mkdir()
    (tmp_path / "real").mkdir()
    (tmp_path / "real/node").touch(mode=0o755)
    mise = tmp_path / "bin/mise"
    mise.write_text(FAKE_MISE)
    mise.chmod(0o755)
    calls = tmp_path / "calls"
    env = dict(os.environ, RELEASE=release, CALLS=str(calls), REAL=str(tmp_path / "real"),
               FAIL="", EMPTY="")
    script = preparation.toolchains([], required=["node"])["lines"][-1].replace(preparation.T, str(tmp_path))
    result = subprocess.run(["sh", "-uc", script], env={**env, **options}, text=True, capture_output=True)
    return result, calls.read_text().splitlines()


@pytest.mark.parametrize("failure", ["FAIL", "EMPTY"])
def test_failed_download_or_missing_bin_path_stops_before_execution(tmp_path, failure):
    result, _ = resolve(tmp_path, "22.14.0", **{failure: "1"})
    assert result.returncode and "DAODAN-MISSING node@latest" in result.stderr
    assert not (tmp_path / "bin/node").exists()


def test_offline_wrapper_keeps_the_release_even_if_the_registry_moves(tmp_path):
    result, calls = resolve(tmp_path, "22.14.0")
    assert result.returncode == 0, result.stderr
    assert calls == ["latest node", "install node@22.14.0", "bin-paths node@22.14.0"]
    actual = subprocess.check_output([tmp_path / "bin/node", "--version"], text=True,
                                     env=dict(os.environ, CALLS=str(tmp_path / "calls"), RELEASE="23.0.0"))
    assert actual.strip() == "node@22.14.0"


def test_workspace_scopes_share_a_default_but_never_override_a_sibling_pin():
    unscoped = {"tool": "node", "version": "20.19.0"}
    assert node.toolchains_at([unscoped], "nested") == [unscoped]
    pin = {**unscoped, "declared_in": "a/.nvmrc"}
    runtime = node.plan_runtime({"a": set(), "b": set(), "c": set(), "d": {"bun"}}, {}, {}, None, [pin])
    a, b, c, d = (runtime["scopes"][root] for root in "abcd")
    assert a["bin"] != b["bin"] == c["bin"] and a["declared"] == [pin]
    assert b["declared"] == d["declared"] == [] and b["required"] == ["node"]
    assert d["required"] == ["bun", "node"]
    assert f'test -x {d["bin"]}/bun' in node.verify(d)
    assert sum(" latest bun" in line for line in runtime["lines"]) == 1


def test_npm_is_resolved_separately_from_node_and_respects_the_nearest_manifest():
    folders = ["p", "q", "r", "s"]
    manifests = {"p": {"packageManager": "npm@10.8.2+sha512.abcdef"},
                 "r": {"engines": {"npm": ">=10 <12"}}, "s": {"engines": {"npm": "10.8.2"}}}
    plan = node.plan_runtime(folders, {"npm": folders}, manifests, None, [])
    scripts = "\n".join(plan["lines"])
    assert scripts.count(" latest npm") == scripts.count(" install npm@10.8.2 ") == 1
    assert "ls-remote npm" in scripts and ">=10 <12" in scripts
    assert plan["scopes"]["p"]["bin"] == plan["scopes"]["s"]["bin"] != plan["scopes"]["q"]["bin"]
    assert plan["scopes"]["q"]["declared"] == [] and plan["scopes"]["q"]["required"] == ["node", "npm"]


@pytest.mark.parametrize("manifest, stated, asked", [
    ({}, [], ["<12"]),
    ({"engines": {"npm": ">=9"}}, [], [">=9", "<12"]),
    ({"engines": {"npm": "10.8.2"}}, [], ["10.8.2"]),
    ({"engines": {"npm": ">=12"}}, [], [">=12"]),
    ({"packageManager": "npm@12.2.3"}, [], ["12.2.3"]),
    ({"engines": {"npm": "latest"}}, [], ["latest"]),
    ({}, [{"tool": "node", "version": "22"}], []),  # its own npm is 10
    ({"engines": {"npm": ">=9"}}, [{"tool": "node", "version": "22"}], [">=9", "<12"]),
])
def test_a_shrinkwrap_holds_an_open_npm_to_the_lines_that_read_it(manifest, stated, asked):
    """npm 12 installs nothing from npm-shrinkwrap.json: its `npm ci` stops when the file stands alone."""
    member = {"packages/ui": {"name": "ui"}, ".": manifest}
    plan = node.plan_runtime([".", "packages/ui"], {"npm": ["."]}, member, None, stated, files={"npm-shrinkwrap.json"})
    for scope in plan["scopes"].values():
        assert [item["version"] for item in scope["declared"] if item["tool"] == "npm"] == asked
    assert plan["gaps"] == []
    plain = node.plan_runtime(["."], {"npm": ["."]}, {".": manifest}, None, stated, files={"package-lock.json"})
    assert "<12" not in [item["version"] for item in plain["scopes"]["."]["declared"]]


def test_a_member_that_asks_for_npm_12_alone_gets_it_beside_a_shrinkwrap():
    manifests = {".": {}, "packages/new": {"engines": {"npm": "^12"}}, "packages/open": {"engines": {"npm": ">=11"}}}
    plan = node.plan_runtime(list(manifests), {"npm": ["."]}, manifests, None, [], files={"npm-shrinkwrap.json"})
    asked = {folder: [item["version"] for item in scope["declared"] if item["tool"] == "npm"]
             for folder, scope in plan["scopes"].items()}
    assert asked == {".": ["<12"], "packages/new": ["^12"], "packages/open": [">=11", "<12"]}


def test_native_tools_and_apps_agree_and_an_internal_helper_keeps_its_pin():
    for tool, family in [("go", "go"), ("cargo", "rust"), ("dotnet", "dotnet"), ("zig", "zig")]:
        setup, *_ = container_runner.plan(tool, [{"tool": tool}])
        assert f" latest {family}" in setup["argv"][2]
        app = {"family": tool, "runner": tool, "root": ".", "argv": [tool]}
        assert f" latest {family}" in "\n".join(runner.chains({"apps": [app]})["lines"])
    setup, files, *_ = container_runner.plan("daodan-dockerfile", [{"tool": "daodan-dockerfile"}])
    assert preparation.GO in files and "latest go" not in setup["argv"][2]


@pytest.mark.parametrize("manager", ["uv", "poetry"])
def test_python_lock_selects_the_manager_but_only_its_own_scope_can_pin_it(tmp_path, manager):
    (tmp_path / "pyproject.toml").write_text('[project]\nname="sample"\nversion="1"\n')
    (tmp_path / f"{manager}.lock").touch()
    app = {"family": "python", "root": ".", "runner": "python", "argv": ["python", "main.py"]}
    plan = {"apps": [app]}
    sibling = {"tool": manager, "version": "1.0", "declared_in": "other/.tool-versions"}
    record = {"toolchains": [sibling]}
    plan["toolchains"] = runner.stated_toolchains(record, app)
    restore = runner.restored(tmp_path, plan)
    assert restore["project_tools"] == [manager]
    script, _ = runner.build_scripts(plan, [], restore)
    assert script.count(f" latest {manager}") == 1 and f" install {manager}@1.0 " not in script
    record["toolchains"].append({**sibling, "version": "2.0", "declared_in": ".tool-versions"})
    plan["toolchains"] = runner.stated_toolchains(record, app)
    script, _ = runner.build_scripts(plan, [], runner.restored(tmp_path, plan))
    assert f" latest {manager}" not in script and script.count(f" install {manager}@2.0 ") == 1


def test_gradle_wrapper_is_authoritative_even_beside_an_unversioned_maven_build(tmp_path):
    (tmp_path / "pom.xml").touch()
    (tmp_path / "build.gradle").touch()
    wrapper = tmp_path / "gradle/wrapper/gradle-wrapper.properties"
    wrapper.parent.mkdir(parents=True)
    wrapper.write_text("distributionUrl=https://services.gradle.org/distributions/gradle-8.5-bin.zip\n")
    assert jvm.unwrapped(tmp_path) == {"maven"}
    script = "\n".join(jvm.jdks(None, [], jvm.unwrapped(tmp_path))["lines"])
    assert "latest java" in script and "latest maven" in script and "latest gradle" not in script
    assert "default-jdk" in jvm.script("execute", "java -version", java="latest")


def test_constrained_node_keeps_bundled_npm_unless_npm_is_declared():
    stated = [
        {"tool": "node", "version": "18.20.8", "declared_in": "a/.nvmrc"},
        {"tool": "node", "version": "14", "declared_in": "b/Dockerfile"},
        {"tool": "node", "declared_in": "c/package.json"},
        {"tool": "node", "version": "lts/hydrogen", "declared_in": "d/.nvmrc"},
        {"tool": "node", "version": "14", "declared_in": "e/Dockerfile"},
    ]
    manifests = {
        "b": {"packageManager": "npm@6.14.18"},
        "e": {"engines": {"npm": ">=6 <7"}},
    }
    folders = ["a", "b", "c", "d", "e"]
    plan = node.plan_runtime(folders, {"npm": folders}, manifests, None, stated)
    scripts = "\n".join(plan["lines"])
    assert plan["scopes"]["a"]["required"] == ["node"]
    assert plan["scopes"]["d"]["required"] == ["node"]
    assert plan["scopes"]["b"]["required"] == ["node", "npm"]
    assert plan["scopes"]["c"]["required"] == ["node", "npm"]
    assert plan["scopes"]["e"]["required"] == ["node", "npm"]
    assert scripts.count(" latest npm") == 1  # only unconstrained folder `c`
    assert " install node@18.20.8 " in scripts and " install npm@6.14.18 " in scripts
    assert "ls-remote npm" in scripts and ">=6 <7" in scripts


def test_yarn_classic_lockfile_uses_yarn_v1_while_berry_and_yarnrc_use_latest():
    classic_lock = "# THIS IS AN AUTOGENERATED FILE.\n# yarn lockfile v1\n\na@^1:\n  version \"1.0.0\"\n"
    berry_lock = "__metadata:\n  version: 8\n  cacheKey: 10\n"
    assert node.yarn_lock_classic(classic_lock) is True
    assert node.yarn_lock_classic(berry_lock) is False
    assert node.yarn_lock_classic("") is False

    files = [
        "classic/package.json", "classic/yarn.lock",
        "withrc/package.json", "withrc/yarn.lock", "withrc/.yarnrc.yml",
        "berry/package.json", "berry/yarn.lock",
        "pinned/package.json", "pinned/yarn.lock",
        "declared/package.json", "declared/yarn.lock",
    ]
    contents = {
        "classic/package.json": '{"name":"classic"}',
        "classic/yarn.lock": classic_lock,
        "withrc/package.json": '{"name":"withrc"}',
        "withrc/yarn.lock": classic_lock,
        "withrc/.yarnrc.yml": "nodeLinker: node-modules\n",
        "berry/package.json": '{"name":"berry"}',
        "berry/yarn.lock": berry_lock,
        "pinned/package.json": '{"name":"pinned","engines":{"yarn":"1.22.22"}}',
        "pinned/yarn.lock": classic_lock,
        "declared/package.json": '{"name":"declared","packageManager":"yarn@4.5.0"}',
        "declared/yarn.lock": berry_lock,
    }
    read = lambda rel: contents.get(rel, "")
    scoped = node.node_prepare(files, read, runtime_roots=(), toolchains=())
    scopes = scoped["runtime"]["scopes"]
    assert scopes["classic"]["yarn"] == {"version": "1"}
    assert scopes["withrc"]["yarn"] == {"version": "latest"}
    assert scopes["berry"]["yarn"] == {"version": "latest"}
    assert scopes["pinned"]["yarn"] == {"version": "1.22.22", "declared_in": "pinned/package.json#engines.yarn"}
    assert "yarn" not in scopes["declared"]
    assert "COREPACK_HOME=/daodan/state/home/corepack/yarn-1 " in node.prefix(scopes["classic"])
    by_folder = {
        name: next(line for line in scoped["lines"] if scopes[name]["failure"] in line)
        for name in ("classic", "withrc", "berry", "pinned", "declared")
    }
    assert "corepack install -g yarn@1 " in by_folder["classic"]
    assert "corepack install -g yarn@latest " in by_folder["withrc"]
    assert "corepack install -g yarn@latest " in by_folder["berry"]
    assert "corepack install -g yarn@1.22.22 " in by_folder["pinned"]
    assert "corepack install -g " not in by_folder["declared"]

    unscoped = node.node_prepare(files, read)
    assert any("corepack/yarn-1" in line and "corepack install -g yarn@1" in line for line in unscoped["lines"])
    assert any("corepack/yarn-latest" in line and "corepack install -g yarn@latest" in line for line in unscoped["lines"])
    assert any("corepack/yarn-1" in line for line in unscoped["generate"])


def test_nested_corepack_folder_under_different_parent_package_manager_disables_strict_mode():
    classic_lock = "# yarn lockfile v1\n\na@^1:\n  version \"1.0.0\"\n"
    files = [
        "package.json", "pnpm-lock.yaml", "pnpm-workspace.yaml",
        "examples/html/package.json", "examples/html/yarn.lock",
    ]
    contents = {
        "package.json": '{"name":"root","packageManager":"pnpm@12.22.0"}',
        "pnpm-lock.yaml": "lockfileVersion: '9.0'\n",
        "pnpm-workspace.yaml": "packages:\n  - 'apps/*'\n",
        "examples/html/package.json": '{"name":"html-demo"}',
        "examples/html/yarn.lock": classic_lock,
    }
    manifests = {".": {"packageManager": "pnpm@12.22.0"}, "examples/html": {"name": "html-demo"}}
    assert node.corepack_manager("examples/html", manifests) == "pnpm"
    assert node.corepack_names("examples/html", manifests) is True
    assert node.corepack_names("examples/html", manifests, "pnpm") is True
    assert node.corepack_names("examples/html", manifests, "yarn") is False

    read = lambda rel: contents.get(rel, "")
    scoped = node.node_prepare(files, read, runtime_roots=["examples/html"], toolchains=())
    root_scope = scoped["runtime"]["scopes"]["."]
    nested_scope = scoped["runtime"]["scopes"]["examples/html"]
    assert root_scope.get("corepack_strict") is None
    assert "COREPACK_ENABLE_STRICT=0" not in node.prefix(root_scope)
    assert nested_scope["corepack_strict"] is False
    assert nested_scope["yarn"] == {"version": "1"}
    assert "COREPACK_ENABLE_STRICT=0" in node.prefix(nested_scope)
    assert "COREPACK_HOME=/daodan/state/home/corepack/yarn-1 " in node.prefix(nested_scope)

    steps = node.scoped_steps([
        {"cwd": "examples/html", "run": "yarn build"},
        {"cwd": "examples/html", "run": "yarn build", "env": {"COREPACK_ENABLE_STRICT": "1"}},
    ], scoped["runtime"]["scopes"])
    assert "COREPACK_ENABLE_STRICT=0" in steps[0]["run"]
    assert steps[1]["run"] == "yarn build"

    unscoped = node.node_prepare(files, read)
    yarn_restore = next(line for line in unscoped["lines"] if "examples/html" in line)
    yarn_rebuild = next(line for line in unscoped["generate"] if "examples/html" in line)
    pnpm_restore = next(line for line in unscoped["lines"] if "pnpm install" in line)
    assert "COREPACK_ENABLE_STRICT=0" in yarn_restore and "corepack install -g yarn@1" in yarn_restore
    assert "COREPACK_ENABLE_STRICT=0" in yarn_rebuild and "corepack/yarn-1" in yarn_rebuild
    assert "COREPACK_ENABLE_STRICT=0" not in pnpm_restore


def test_go_and_dotnet_ranges_resolve_via_mise_and_compose_with_go_mod_minimum():
    from daodan.core import versions

    assert versions.admits("dotnet", "11.0.x", "11.0.100") is True
    assert versions.admits("dotnet", "11.0.x", "11.0.100-preview.1") is False
    assert versions.admits("go", "1.24.x", "1.24.11") is True
    assert versions.admits("go", "^1", "1.27.4") is True

    dotnet_plan = preparation.toolchains([
        {"tool": "dotnet", "version": "11.0.x", "declared_in": ".github/workflows/build.yml"},
    ])
    assert dotnet_plan["gaps"] == []
    assert "ls-remote dotnet" in "\n".join(dotnet_plan["lines"])
    assert "11.0.x" in "\n".join(dotnet_plan["lines"])

    go_range = preparation.toolchains([
        {"tool": "go", "version": "1.23", "declared_in": "go.mod"},
        {"tool": "go", "version": "1.24.x", "declared_in": ".github/workflows/ci.yml"},
    ])
    go_script = "\n".join(go_range["lines"])
    assert go_range["gaps"] == []
    assert "ls-remote go" in go_script and ">=1.23" in go_script and "1.24.x" in go_script

    go_conflict = preparation.toolchains([
        {"tool": "go", "version": "1.23", "declared_in": "Dockerfile"},
        {"tool": "go", "version": "1.24.x", "declared_in": ".github/workflows/ci.yml"},
    ])
    assert any(gap["kind"] == "toolchain_unavailable" and "incompatible with 1.24.x" in gap["detail"]
               for gap in go_conflict["gaps"])


def test_remote_url_build_context_is_preserved_in_compose_predicted_incomplete_and_rejected(tmp_path):
    from daodan.core import container
    from daodan.core.dynamic import recipe
    from daodan.core.premap import compose

    remote = "https://github.com/example/app.git"
    assert container.remote_context(remote) is True
    assert container.remote_context("git@github.com:example/app.git") is True
    assert container.remote_context("services/api") is False
    assert container.outside(remote) is True

    spec = compose._build_spec("docker-compose.yml", "", "app", {"context": remote}, "/work", {})
    assert spec["context"] == remote and spec["dockerfile"] == "Dockerfile"

    svc = {"build": {"context": remote}, "ports": [{"published": "8080", "target": 8080}]}
    start = compose._build_start("docker-compose.yml", "", "app", svc, {"app": svc}, "/work")
    assert start is not None and start["root"] == "." and start["image"]["context"] == remote

    project, out = tmp_path / "project", tmp_path / "out"
    project.mkdir()
    built = container._build_image_once(project, start["image"], out_dir=out)
    assert built["state"] == "failed" and "escapes the project" in built["cause"] and remote in built["cause"]

    from daodan.core.dynamic import app as dynamic_app
    record = {"starts": [start], "units": [], "gaps": []}
    planned = dynamic_app.plan(record, project=project)
    [attempt] = recipe.recipes(record, planned, project=project)
    assert attempt.row["state"] == recipe.INCOMPLETE
    assert any(reason["kind"] == "image_outside_project" for reason in attempt.row["reasons"])


def test_container_files_lose_to_native_declarations_and_go_dotnet_scope_per_folder():
    from daodan.core.preparation import base, dotnet, go

    # simplenote-electron: docker-compose.yml `node 8.16.1` must yield to native `.nvmrc` + `package.json`.
    node_stated = [
        {"tool": "node", "version": "8.16.1", "declared_in": "docker-compose.yml"},
        {"tool": "node", "version": ">= 12.14.1", "declared_in": "package.json"},
        {"tool": "node", "version": "24.22.3", "declared_in": ".nvmrc"},
    ]
    assert base.imaged(node_stated[0]) is True and base.imaged(node_stated[2]) is False
    picked_node = node.toolchains_at(node_stated, ".")
    assert [item["declared_in"] for item in picked_node] == ["package.json", ".nvmrc"]
    assert preparation.toolchains(picked_node)["gaps"] == []

    # pocket-id / lazydocker: go.toolchains ignores unrelated sibling/vendored/container files and keeps CI root.
    go_record = {"toolchains": [
        {"tool": "go", "version": "1.22", "declared_in": "go.mod"},
        {"tool": "go", "version": "go1.23.6", "declared_in": "go.mod"},
        {"tool": "go", "version": "1.24.x", "declared_in": ".github/workflows/ci.yml#jobs.ci.steps.1", "root": "."},
        {"tool": "go", "version": "1.23", "declared_in": "Dockerfile"},
        {"tool": "go", "version": "bullseye", "declared_in": ".devcontainer/Dockerfile"},
        {"tool": "go", "version": "1.18", "declared_in": "vendor/github.com/samber/lo/docker-compose.yml"},
    ]}
    scoped_go = go.toolchains(go_record, {"root": ".", "family": "go", "runner": "go", "argv": ["go", "run", "."]})
    assert {item["declared_in"] for item in scoped_go} == {"go.mod", ".github/workflows/ci.yml#jobs.ci.steps.1"}
    go_plan = preparation.toolchains(scoped_go)
    assert go_plan["gaps"] == [] and ">=1.23.6" in "\n".join(go_plan["lines"]) and "1.24.x" in "\n".join(go_plan["lines"])

    # pocket-id backend/go.mod ignores sibling `.oss-scanner/Dockerfile` and `docker/Dockerfile`.
    pocket_record = {"toolchains": [
        {"tool": "go", "version": "1.27.4", "declared_in": "backend/go.mod"},
        {"tool": "go", "version": "1.27.3", "declared_in": ".oss-scanner/Dockerfile"},
        {"tool": "go", "version": "1.27.4", "declared_in": "docker/Dockerfile"},
    ]}
    pocket_go = go.toolchains(pocket_record, {"root": "backend", "family": "go", "runner": "go", "argv": ["go", "run", "./cmd"]})
    assert [item["declared_in"] for item in pocket_go] == ["backend/go.mod"]

    # dotnet.toolchains honors `.github/workflows/` (even without explicit `root`) for subfolder `.csproj`.
    dotnet_record = {"toolchains": [
        {"tool": "dotnet", "version": "11.0.x", "declared_in": ".github/workflows/build.yml#jobs.build.steps.1"},
        {"tool": "dotnet", "version": "8.0", "declared_in": "other/Dockerfile"},
    ]}
    scoped_dotnet = dotnet.toolchains(dotnet_record, {"root": "src/Web", "family": "dotnet", "runner": "dotnet", "argv": ["dotnet", "run"]})
    assert [item["version"] for item in scoped_dotnet] == ["11.0.x"]

    # Satisfied second-pin dedup after `go.mod` minimum (apache-answer / pocket-id) and Java `8` == `1.8` (robot-shop).
    assert preparation.toolchains([
        {"tool": "go", "version": "1.25.0", "declared_in": "go.mod"},
        {"tool": "go", "version": "1.23", "declared_in": ".github/workflows/ci.yml"},
        {"tool": "go", "version": "1.25", "declared_in": "Dockerfile"},
    ])["gaps"] == []
    assert preparation.toolchains([
        {"tool": "go", "version": "1.27.4", "declared_in": "backend/go.mod"},
        {"tool": "go", "version": "1.27.3", "declared_in": ".oss-scanner/Dockerfile"},
        {"tool": "go", "version": "1.27.4", "declared_in": "docker/Dockerfile"},
    ])["gaps"] == []
    java_plan = preparation.toolchains([
        {"tool": "java", "version": "8", "declared_in": "pom.xml"},
        {"tool": "java", "version": "1.8", "declared_in": "Dockerfile"},
    ])
    assert java_plan["gaps"] == [] and "java@8" in "\n".join(java_plan["lines"])


def test_maven_app_preparation_installs_reactor_siblings_without_running_tests():
    assert jvm.APP_COMPILE["maven"] == "mvn -B -DskipTests install"
    cmd = jvm.jvm_prepared(".", "maven", {"root": ".", "jdk": None, "toolchains": []}, {"lines": []})
    assert "step compile mvn -B -DskipTests install" in cmd


def test_corpus_uncovered_tests_skips_when_deadline_is_exhausted(tmp_path):
    import sys
    import time
    from pathlib import Path
    from unittest import mock

    bench = str(Path(__file__).resolve().parents[1] / "benchmarks" / "module-runtime")
    if bench not in sys.path:
        sys.path.insert(0, bench)
    import observer_suites
    from daodan.core import dynamic

    fake_adapter = mock.MagicMock()
    fake_adapter.NAME = "fake-observer"
    fake_adapter.LANGUAGES = {"python"}
    fake_adapter.LIMIT = 3600
    fake_adapter.plan.return_value = {"runs": [{"root": ".", "runner": "pytest", "declared_in": "pyproject.toml"}], "gaps": []}

    with mock.patch.object(dynamic, "observers", return_value=[fake_adapter]), \
            mock.patch.object(dynamic, "_observe_tests") as observe_mock:
        rows = observer_suites.uncovered_tests(tmp_path, {}, [], tmp_path / "out", deadline=time.monotonic() + 30)
    assert observe_mock.call_count == 0
    assert rows and rows[0]["state"] == "skipped" and "budget" in rows[0]["cause"]


def test_premap_jvm_tools_default_to_bundled_temurin_17_unless_project_declares_java():
    from daodan.core.premap import clojure

    legacy_java = [
        {"tool": "java", "version": "1.8", "declared_in": "pom.xml#properties.java.version"},
        {"tool": "java", "version": "8", "declared_in": ".github/workflows/build.yml"},
    ]
    for tool in ("ant", "clojure", "maven", "gradle", "sbt"):
        setup, files, *_ = container_runner.plan(tool, [{"tool": tool}])
        script = setup["argv"][2]
        assert container_runner.JDK in files and preparation.UNPACK_JDK in script
        assert "latest java" not in script
        if tool == "clojure":
            assert clojure.DOWNLOAD in files and clojure.SETUP in script
        legacy_setup, legacy_files, _, legacy_gaps, _ = container_runner.plan(tool, [{"tool": tool}], legacy_java)
        legacy_script = legacy_setup["argv"][2]
        assert not legacy_gaps
        assert container_runner.JDK in legacy_files and preparation.UNPACK_JDK in legacy_script
        assert "install java@" not in legacy_script and "latest java" not in legacy_script
        declared_setup, declared_files, *_ = container_runner.plan(
            tool, [{"tool": tool}], [{"tool": "java", "version": "21", "declared_in": ".java-version"}])
        declared_script = declared_setup["argv"][2]
        assert container_runner.JDK not in declared_files and "install java@21" in declared_script
        assert "latest java" not in declared_script


def test_corpus_source_reader_reads_lockfiles_larger_than_one_megabyte(tmp_path):
    import sys
    from pathlib import Path
    from daodan.core.dynamic import python as py_observer

    bench = str(Path(__file__).resolve().parents[1] / "benchmarks" / "module-runtime")
    if bench not in sys.path:
        sys.path.insert(0, bench)
    import observer_suites

    large_lock = 'version = 1\nrequires-python = ">=3.11"\n' + ('# ' + 'x' * 78 + '\n') * 16000
    assert len(large_lock.encode("utf-8")) > 2**20
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "demo"\nversion = "1"\nrequires-python = ">=3.11"\n',
                                             encoding="utf-8")
    (tmp_path / "uv.lock").write_text(large_lock, encoding="utf-8")
    read = observer_suites.source_reader(tmp_path)
    assert read("uv.lock") is not None
    planned = py_observer.plan(
        {"tests": [{"root": ".", "runner": "pytest", "declared_in": "pyproject.toml", "args": []}],
         "toolchains": [{"tool": "python", "version": ">=3.11", "declared_in": "pyproject.toml"}]},
        ["pyproject.toml", "uv.lock"],
        read,
    )
    assert [item["version"] for item in planned["runs"][0]["toolchains"]] == [">=3.11"]


def test_pinned_gradle_wrapper_keeps_bundled_temurin_17_instead_of_java_latest():
    wrapper = [{"tool": "gradle", "version": "7.3", "declared_in": "gradle/wrapper/gradle-wrapper.properties#distributionUrl"}]
    assert jvm.default_java([]) == "latest"
    assert jvm.default_java(wrapper) == "bundled"
    assert "latest java" not in "\n".join(jvm.jdks(None, wrapper)["lines"])
    # A sibling Maven build must not inherit a Gradle wrapper constraint.
    assert jvm.for_tool(wrapper, "maven") == []
    assert jvm.default_java(jvm.for_tool(wrapper, "maven")) == "latest"
    # An explicit Java > 17 declaration still takes precedence via wanted_jdk.
    java21 = [*wrapper, {"tool": "java", "version": "21", "declared_in": ".java-version"}]
    assert jvm.wanted_jdk(java21)["version"] == "21"
    assert "install java@21" in "\n".join(jvm.jdks(jvm.wanted_jdk(java21), java21)["lines"])


def test_ci_expression_toolchains_and_docker_variant_tags_are_filtered_cleanly(tmp_path):
    import json
    from daodan.core.premap import mercury_ci
    from daodan.core.preparation import base

    rel = ".github/workflows/tests.yml"
    steps = [{"uses": "actions/setup-python@v5", "with": {"python-version": value}}
             for value in ("${{ matrix.python-version }}", "3.12")]
    doc = {"jobs": {"test": {"steps": steps}}}
    facts, gaps = mercury_ci._workflows({"returncode": 0, "stdout": f"{rel}\n{json.dumps(doc)}\n", "stderr": ""},
                                        lambda _: None)
    assert facts["toolchains"] == [{"tool": "python", "version": "3.12", "root": ".",
                                    "declared_in": rel + "#jobs.test.steps.1"}]
    assert any(g["kind"] == "model_partial" and g["path"].endswith("steps.0") for g in gaps)

    # Defense-in-depth in preparation._requests: a cached `${{ ... }}` expression must not poison `3.12`.
    plan = preparation.toolchains([
        {"tool": "python", "version": "${{ matrix.python-version }}", "declared_in": ".github/workflows/tests.yml"},
        {"tool": "python", "version": "3.12", "declared_in": ".github/workflows/ci.yml#jobs.test.steps.1"},
    ], required=("python",))
    script = "\n".join(plan["lines"])
    assert "install python@3.12 " in script and "${{" not in script
    assert len(plan["gaps"]) == 1 and "CI expression" in plan["gaps"][0]["detail"]

    # Docker variant tags (including non-standard Dockerfile* filenames like `internal/dockerfile_agent`)
    # must be recognized as container image files and rejected without attempting installation.
    variants = [
        {"tool": "node", "version": "lts-alpine", "declared_in": "docker-compose.yml"},
        {"tool": "go", "version": "bullseye", "declared_in": ".devcontainer/Dockerfile"},
        {"tool": "go", "version": "alpine", "declared_in": "internal/dockerfile_agent"},
        {"tool": "go", "version": "bookworm", "declared_in": "internal/dockerfile_agent_nvidia"},
        {"tool": "node", "version": "alpine", "declared_in": "build/Earthfile"},
    ]
    assert all(base.imaged(item) for item in variants)
    rejected = preparation.toolchains(variants)
    assert not rejected["lines"]
    assert [(gap["tool"], gap["version"]) for gap in rejected["gaps"]] == [
        ("node", "lts-alpine"), ("go", "bullseye"), ("go", "alpine"), ("go", "bookworm"), ("node", "alpine"),
    ]
    assert all("image's tag" in gap["detail"] for gap in rejected["gaps"])
