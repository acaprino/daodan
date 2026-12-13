"""Project declarations and Cargo's resolved package versions in the pre-map view."""
from pathlib import Path
import sys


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
