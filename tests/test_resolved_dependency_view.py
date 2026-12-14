"""Project declarations and Cargo's resolved package versions in the pre-map view."""
import pytest

from daodan.core import app_view  # noqa: E402


def _view(resolved):
    module = {"id": "app", "name": "app", "paths": ["app"], "libraries": [
        {"name": "shared", "ecosystem": "crates", "version": "^2", "path": "app/Cargo.toml", "line": 7},
        {"name": "shared", "ecosystem": "npm", "version": "*", "path": "app/package.json"}],
        "resolved_libraries": [{"name": name, "ecosystem": "crates", "version": version, "direct": direct,
                                "path": "Cargo.toml"} for name, version, direct in resolved]}
    stack = {"technologies": [], "modules": [module]}
    return app_view.premap(stack, {}, {})["units"][0]["dependencies"]


def test_direct_resolution_joins_the_declaration_while_a_transitive_version_keeps_its_own_evidence():
    rows = _view([("shared", "2.1", True), ("shared", "1.3", False)])
    assert rows == [
        {"name": "shared", "scope": "crates", "state": "declared_resolved", "version": "^2",
         "source": "app/Cargo.toml:7", "resolution_source": "Cargo.toml", "resolved_version": "2.1", "direct": True},
        {"name": "shared", "scope": "npm", "state": "declared", "version": "*", "source": "app/package.json"},
        {"name": "shared", "scope": "crates", "state": "resolved", "resolved_version": "1.3",
         "source": "Cargo.toml", "direct": False}]


def test_a_declaration_with_multiple_direct_versions_keeps_its_own_row():
    rows = _view([("shared", "2.1", True), ("shared", "2.2", True)])
    assert [row["state"] for row in rows] == ["declared", "declared", "resolved", "resolved"]
    assert [row["resolved_version"] for row in rows[2:]] == ["2.1", "2.2"]


def test_runtime_preserves_requested_resolved_installed_and_registry_versions():
    module = {"id": "app", "name": "app", "paths": ["app"], "technologies": ["react"], "libraries": [
        {"id": "react", "name": "react", "ecosystem": "npm", "version": "latest", "path": "app/package.json", "line": 2},
        {"name": "other_lib", "ecosystem": "pypi", "version": ">=1", "path": "app/pyproject.toml"}],
        "resolved_libraries": [{"ecosystem": "pypi", "name": "other-lib", "version": "1.1", "direct": True,
                                "path": "app/uv.lock"}],
        "installed_libraries": [
            {"ecosystem": "npm", "name": "react", "version": "18.3.1", "direct": True, "location": "node_modules/react",
             "path": "app/package.json", "tag": "latest", "available": "19.0.0", "observed_at": 123},
            {"ecosystem": "npm", "name": "react", "version": "17.0.2", "direct": False,
             "location": "node_modules/a/node_modules/react"},
            {"ecosystem": "pypi", "name": "other-lib", "version": "1.2", "source": "indexer"}]}
    view = app_view.premap({"modules": [module], "technologies": [{"name": "React", "id": "react"}]}, {}, {})
    direct, python, transitive = view["units"][0]["dependencies"]
    assert (direct["version"], direct["installed_version"], direct["available_version"]) == ("latest", "18.3.1", "19.0.0")
    assert view["technologies"][0]["version"] == "18.3.1"
    assert (python["version"], python["resolved_version"], python["installed_version"]) == (">=1", "1.1", "1.2")
    assert transitive["installed_version"] == "17.0.2" and transitive["direct"] is False


def test_python_transitive_uses_normalized_release_identity():
    module = {"resolved_libraries": [{"ecosystem": "pypi", "name": "other-lib", "version": "1.2", "direct": False,
                                      "path": "app/uv.lock"}],
              "installed_libraries": [{"ecosystem": "pypi", "name": "other_lib", "version": "1.2.0", "source": "indexer"}]}
    row, = app_view._dependencies(module)
    assert (row["resolved_version"], row["installed_version"]) == ("1.2", "1.2.0")


def test_equal_releases_do_not_bridge_distinct_targets():
    package = {"ecosystem": "pypi", "name": "other-lib", "version": "1.2"}
    module = {"resolved_libraries": [{**package, "direct": False, "path": "app/uv.lock", "target": "other"}],
              "installed_libraries": [{**package, "root": "app", "source": "indexer"}]}
    assert [row["state"] for row in app_view._dependencies(module)] == ["resolved", "installed"]


@pytest.mark.parametrize("mismatch", [{"root": "cli"}, {"marker": "other"}])
def test_python_installation_cannot_rejoin_another_environment_by_version(mismatch):
    package = {"ecosystem": "pypi", "name": "demo"}
    module = {"libraries": [{**package, "version": ">=1", "path": "api/pyproject.toml"}],
              "resolved_libraries": [{**package, "version": "1.2", "direct": True,
                                      "path": "uv.lock", "declared_in": "api/pyproject.toml"}],
              "installed_libraries": [{**package, "version": "1.2.0", "root": "api", "source": "indexer", **mismatch}]}
    declared, installed = app_view._dependencies(module)
    assert declared["state"] == "declared_resolved" and "installed_version" not in declared
    assert installed["state"] == "installed" and installed["installed_version"] == "1.2.0"


@pytest.mark.parametrize("legacy", [False, True])
def test_incompatible_lock_and_installation_cannot_satisfy_the_request(legacy):
    request = {"ecosystem": "npm", "name": "demo", "path": "web/package.json", "version": "^3"}
    lock = {"ecosystem": "npm", "name": "demo", "path": "web/package-lock.json", "version": "2.1.0", "direct": True}
    module = {"libraries": [request], "installed_libraries": [
        {**request, "version": "1.0.0", "location": "node_modules/demo", "direct": True}]}
    if legacy:
        request.update(locked_version=lock["version"], lock_path=lock["path"])
    else:
        module["resolved_libraries"] = [lock]

    declared, resolved, installed = app_view._dependencies(module)
    assert declared["state"] == "declared" and declared["version"] == "^3"
    assert resolved["state"] == "resolved" and resolved["resolved_version"] == "2.1.0"
    assert installed["state"] == "installed" and installed["installed_version"] == "1.0.0"


@pytest.mark.parametrize("other", [{"target": "cfg(windows)"}, {"declared_in": "other/Cargo.toml"}])
def test_another_target_or_workspace_member_keeps_its_own_selection(other):
    dependency = {"ecosystem": "crates", "name": "lib", "target": "cfg(unix)"}
    module = {"libraries": [{**dependency, "version": "^1", "path": "app/Cargo.toml"}],
              "resolved_libraries": [{**dependency, "version": "1.4.0", "direct": True, "path": "Cargo.lock",
                                      "declared_in": "app/Cargo.toml", **other}]}
    declared, resolved = app_view._dependencies(module)
    assert declared["state"] == "declared" and declared["target"] == "cfg(unix)"
    assert resolved["state"] == "resolved" and resolved["target"] == other.get("target", "cfg(unix)")
