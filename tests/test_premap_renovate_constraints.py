"""Renovate can infer constraints that have no matching declaration in a manifest."""
import json
from types import SimpleNamespace

from daodan.core.premap import renovate


def context_for(path, text):
    return SimpleNamespace(inventory=SimpleNamespace(files=[path], headers={path: {}}, text=lambda _: text))


def test_only_constraint_fields_count_even_when_another_value_matches():
    def verify(path, text, constraints):
        return renovate._constraints(context_for(path, text), path, constraints)

    assert not verify("package.json", '{"description": ">=7"}', {"npm": ">=7"})
    assert not verify("pyproject.toml", '# python = "^3.10"\n', {"python": "^3.10"})
    assert not verify("pubspec.yaml", "description: '>=3'\n", {"dart": ">=3"})
    assert verify("package.json", r'{"engines":{"node":"\u003e=18"}}', {"node": ">=18"}) == [
        {"tool": "node", "version": ">=18", "declared_in": "package.json"}]
    assert verify("pubspec.yaml", "environment:\n  sdk: '>=3'\n", {"dart": ">=3"}) == [
        {"tool": "dart", "version": ">=3", "declared_in": "pubspec.yaml"}]


def test_a_manifest_the_format_parser_cannot_read_has_a_cause():
    context = context_for("package.json", "{")
    files = {"npm": [{"packageFile": "package.json", "extractedConstraints": {"node": ">=20"}}]}
    report = {"repositories": {"local": {"packageFiles": files}}}
    out = renovate.read(context, [], [{"returncode": 0, "stdout": json.dumps(report)}])
    assert not out["facts"]["toolchains"]
    [gap] = out["gaps"]
    assert gap["kind"] == "toolchain_undeclared" and "format parser" in gap["detail"] and gap["remedy"]
