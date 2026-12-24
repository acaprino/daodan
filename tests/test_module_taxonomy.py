"""Canonical module taxonomy, identity keys, and validation (`daodan.core.module_taxonomy`)."""
from __future__ import annotations

from daodan.core import module_taxonomy as mt
from daodan.core.registry_build import SURFACES


def test_taxonomy_constants_and_expected_runnable():
    assert mt.CATEGORIES == ("module", "support")
    assert mt.MODULE_KINDS == ("app", "service", "worker", "cli", "library", "plugin")
    assert mt.SUPPORT_KINDS == ("workspace", "config", "tooling", "test", "benchmark", "example", "docs")
    assert mt.RUNNABLE_KINDS == frozenset({"app", "service", "worker", "cli"})
    assert mt.SURFACES == SURFACES
    assert "engine" not in mt.MODULE_KINDS
    assert "engine" not in mt.SUPPORT_KINDS
    assert len(set(mt.MODULE_EDGE_KINDS)) == len(mt.MODULE_EDGE_KINDS) == 18

    for kind in ("app", "service", "worker", "cli"):
        assert mt.expected_runnable("module", kind) is True
    for kind in ("library", "plugin"):
        assert mt.expected_runnable("module", kind) is False
    for kind in mt.SUPPORT_KINDS:
        assert mt.expected_runnable("support", kind) is False


def test_valid_and_invalid_classifications():
    assert mt.validate_module_classification(
        {"category": "module", "kind": "app", "surfaces": ["android", "ios", "web"], "runnable": True}
    ) == []
    assert mt.validate_module_classification(
        {"category": "module", "kind": "service", "surfaces": [], "runnable": True}
    ) == []
    assert mt.validate_module_classification(
        {"category": "module", "kind": "library", "surfaces": [], "runnable": False}
    ) == []
    assert mt.validate_module_classification(
        {"category": "module", "kind": "plugin", "surfaces": [], "runnable": False}
    ) == []
    assert mt.validate_module_classification(
        {"category": "support", "kind": "workspace", "surfaces": [], "runnable": False}
    ) == []

    # Removed kind `engine`
    assert mt.validate_module_classification(
        {"category": "module", "kind": "engine", "surfaces": [], "runnable": True}
    )
    # `app` requires at least one surface
    assert mt.validate_module_classification(
        {"category": "module", "kind": "app", "surfaces": [], "runnable": True}
    )
    # Non-app module cannot declare surfaces
    assert mt.validate_module_classification(
        {"category": "module", "kind": "service", "surfaces": ["web"], "runnable": True}
    )
    # Duplicate or unknown surfaces are rejected
    assert mt.validate_module_classification(
        {"category": "module", "kind": "app", "surfaces": ["web", "web"], "runnable": True}
    )
    assert mt.validate_module_classification(
        {"category": "module", "kind": "app", "surfaces": ["mobile"], "runnable": True}
    )
    # Support never has surfaces and is never runnable
    assert mt.validate_module_classification(
        {"category": "support", "kind": "docs", "surfaces": ["web"], "runnable": False}
    )
    assert mt.validate_module_classification(
        {"category": "support", "kind": "workspace", "surfaces": [], "runnable": True}
    )
    # Passive module cannot be runnable; active module cannot be non-runnable
    assert mt.validate_module_classification(
        {"category": "module", "kind": "library", "surfaces": [], "runnable": True}
    )
    assert mt.validate_module_classification(
        {"category": "module", "kind": "cli", "surfaces": [], "runnable": False}
    )
    # Cross-category kind mismatch
    assert mt.validate_module_classification(
        {"category": "module", "kind": "workspace", "surfaces": [], "runnable": False}
    )
    assert mt.validate_module_classification(
        {"category": "support", "kind": "library", "surfaces": [], "runnable": False}
    )


def test_same_root_module_identity_and_merging():
    # Review Focus #1: same-ecosystem dual manifest vs multi-ecosystem same root
    assert mt.same_ecosystem("npm", "angular") is True
    assert mt.same_ecosystem("pnpm", "npm") is True
    assert mt.same_ecosystem("uv", "pip") is True
    assert mt.same_ecosystem("composer", "npm") is False
    assert mt.same_ecosystem("cargo", "npm") is False
    assert mt.same_ecosystem(None, "npm") is False

    units = [
        {"name": "bookstack", "root": ".", "tool": "composer"},
        {"name": None, "root": ".", "tool": "pip"},
        {"name": "codex-monitor", "root": ".", "tool": "npm"},
        {"name": "codex-monitor", "root": "src-tauri", "tool": "cargo"},
    ]
    assert mt.unit_key("bookstack", ".", "composer", all_units=units) == "bookstack"
    assert mt.unit_key("codex-monitor", ".", "npm", all_units=units) == "codex-monitor@."
    assert mt.unit_key("codex-monitor", "src-tauri", "cargo", all_units=units) == "codex-monitor@src-tauri"
    assert mt.unit_key(None, ".", "pip", all_units=units) == ".@pip"
    assert mt.duplicate_unit_identities(units) == []

    # Unnamed overlay alongside named manifest in the same ecosystem and root must be flagged
    unnamed_overlay = [
        {"name": None, "root": ".", "tool": "npm"},
        {"name": "web", "root": ".", "tool": "pnpm"},
    ]
    assert any("unnamed overlay" in err for err in mt.duplicate_unit_identities(unnamed_overlay))
    assert any("unnamed overlay" in err for err in mt.duplicate_unit_identities(list(reversed(unnamed_overlay))))

    # norm_root simplifies leading ./ and backslashes cleanly
    assert mt.norm_root("./apps\\web/") == "apps/web"
    assert mt.norm_root("./") == "."

    # Same-root, same-ecosystem duplicate (jhipster-sample package.json + angular.json) must be flagged
    jhipster_dup = [
        {"name": "jhipster-sample-application", "root": ".", "tool": "npm"},
        {"name": "jhipster-sample-application", "root": ".", "tool": "angular"},
        {"name": "io.github.jhipster.sample:jhipster-sample-application", "root": ".", "tool": "maven"},
    ]
    assert len(mt.duplicate_unit_identities(jhipster_dup)) == 1

    # Same-root, same-ecosystem distinct targets (Xcode / CMake / Meson multi-target) are valid
    xcode_multi = [
        {"name": "IceCubesApp", "root": ".", "tool": "xcodebuild"},
        {"name": "IceCubesNotifications", "root": ".", "tool": "xcodebuild"},
    ]
    assert mt.duplicate_unit_identities(xcode_multi) == []

    # Same-root, different ecosystems that happen to share the same name get disambiguated by tool
    same_name_diff_eco = [
        {"name": "demo", "root": ".", "tool": "composer"},
        {"name": "demo", "root": ".", "tool": "npm"},
    ]
    assert mt.unit_key("demo", ".", "composer", all_units=same_name_diff_eco) == "demo@.@composer"
    assert mt.unit_key("demo", ".", "npm", all_units=same_name_diff_eco) == "demo@.@npm"
    assert mt.duplicate_unit_identities(same_name_diff_eco) == []

    # Single unnamed module at root keeps plain "."
    single = [{"name": None, "root": ".", "tool": "go"}]
    assert mt.unit_key(None, ".", "go", all_units=single) == "."


def test_from_legacy_type_mapping():
    assert mt.from_legacy_type("web") == {
        "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True
    }
    assert mt.from_legacy_type("service") == {
        "category": "module", "kind": "service", "surfaces": [], "runnable": True
    }
    assert mt.from_legacy_type("library") == {
        "category": "module", "kind": "library", "surfaces": [], "runnable": False
    }
    assert mt.from_legacy_type("workspace") == {
        "category": "support", "kind": "workspace", "surfaces": [], "runnable": False
    }
    assert mt.from_legacy_type("engine") is None
    assert mt.from_legacy_type("unknown") is None


def test_box_context_benchmark_needed_and_scoped_npm_unit_keys(monkeypatch, tmp_path):
    """`benchmarks/box-context/needed/*.json` uses canonical `name@root` (no `' @'`), `score` normalizes legacy `' @'`,
    and `selection._types()` preserves leading `@` on scoped npm packages."""
    import importlib.util
    import json
    from pathlib import Path

    bench_dir = Path(__file__).resolve().parents[1] / "benchmarks" / "box-context"
    for needed_file in sorted((bench_dir / "needed").glob("*.json")):
        data = json.loads(needed_file.read_text(encoding="utf-8"))
        for bucket in ("needs", "gaps"):
            for entry in data.get(bucket, ()):
                for unit in entry.get("units", ()):
                    assert " @" not in unit, f"{needed_file.name}: legacy unit key {unit!r}"

    def load_mod(name: str):
        spec = importlib.util.spec_from_file_location(f"_bench_{name}", bench_dir / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    import sys
    sys.path.insert(0, str(bench_dir))
    try:
        score_mod = load_mod("score")
        sel_mod = load_mod("selection")
    finally:
        sys.path.remove(str(bench_dir))

    truth = {"needs": [{"units": ["mealie@frontend"], "kind": "starts", "surface": "web"}], "gaps": []}
    assert score_mod.selection(truth, {"mealie @frontend": "frontend"}, ["mealie @frontend"]) == {
        "relevant": 1, "relevant_passed": 1, "irrelevant": 0, "irrelevant_passed": 0,
    }
    assert score_mod.covered_units({"unit": "mealie @frontend", "surface": "web"}, truth["needs"][0]) == {"mealie@frontend"}

    fake_examples = tmp_path / "examples"
    (fake_examples / "demo").mkdir(parents=True)
    (fake_examples / "demo" / "graph.json").write_text(json.dumps({
        "modules": [
            {"name": "@scope/web", "root": "packages/web", "tool": "npm",
             "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True},
        ],
    }), encoding="utf-8")
    monkeypatch.setattr(sel_mod.cases, "EXAMPLES", fake_examples)
    known, right = sel_mod._types(
        "demo",
        [{"unit": "@scope/web@packages/web", "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True}],
        [{"unit": "@scope/web@packages/web", "root": "packages/web"}],
    )
    assert (known, right) == (1, 1)


def test_msbuild_family_alignment_and_indexed_duplicate_checks():
    from daodan.core import build_units

    assert mt.ecosystem_family("msbuild") == build_units._family("msbuild") == "dotnet"
    mixed = [
        {"name": None, "root": "foo", "tool": "go"},
        {"name": "foo", "root": "bar", "tool": "cargo"},
        {"name": "dup", "root": "x", "tool": "npm"},
        {"name": "dup", "root": "x", "tool": "pnpm"},
    ]
    assert mt.unit_key(None, "foo", "go", all_units=mixed) == "foo@go"
    assert mt.unit_key("foo", "bar", "cargo", all_units=mixed) == "foo@bar"
    errors = mt.duplicate_unit_identities(mixed)
    assert any("duplicate same-ecosystem unit" in err for err in errors)
