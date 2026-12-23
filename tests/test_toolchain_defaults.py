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
