"""Verification test for T2.F.1: corpus profile-mechanism counts and adoption rule.

Verifies the committed measurement in `benchmarks/project-model/results/profile-mechanisms.json` (produced by
`modal run benchmarks/project-model/modal_profiles.py --mode corpus`):
- All 66 real projects in `examples/` scanned with zero clone/parse errors.
- Adoption rule (`T1.C.14` + `architettura.md`, «Seguire un flusso attraverso i gruppi»):
  - Mandatory from spec: `kustomize`, `skaffold` (and Kubernetes manifests).
  - Adopted by corpus threshold (`>= 3` real projects among deployment/runtime profile mechanisms):
    `compose_profiles` (4), `compose_multi_files` (13), `k8s_multi_dir_manifests` (4), `helm_chart` (4).
  - Below threshold or build/app-internal mechanisms recorded as explicit gaps with counts (`terraform_tfvars` 1,
    `cmake_presets` 0, `spring_profiles` 5, `maven_profiles` 4, `cargo_features` 7).
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "profile-mechanisms.json"
THRESHOLD = 3
SPEC_MANDATORY = frozenset({"kustomize", "skaffold", "k8s_any_manifests"})
DEPLOYMENT_MECHANISMS = frozenset({
    "compose_multi_files",
    "compose_profiles",
    "helm_chart",
    "helm_overlay_values",
    "k8s_any_manifests",
    "k8s_multi_dir_manifests",
    "kustomize",
    "skaffold",
    "skaffold_profiles",
    "terraform_tfvars",
})


def _load() -> dict:
    assert RESULT.is_file(), f"Missing T2.F.1 measurement artifact: {RESULT}"
    return json.loads(RESULT.read_text(encoding="utf-8"))


def test_t2f1_corpus_scanned_completely_with_zero_errors():
    data = _load()
    summary = data["corpus_examples"]
    assert summary["total"] == 66
    assert summary["ok"] == 66
    assert summary["errors"] == []
    assert data["corpus_fixtures"]["ok"] == data["corpus_fixtures"]["total"] > 0


def test_t2f1_counts_match_per_project_rows():
    data = _load()
    rows = data["examples"]
    counts = data["corpus_examples"]["counts"]
    for mechanism, info in counts.items():
        actual = sorted(r["name"] for r in rows if r["mechanisms"].get(mechanism))
        assert info["projects"] == actual, f"Mismatch for {mechanism}"
        assert info["count"] == len(actual)


def test_t2f1_adoption_rule_selects_compose_k8s_kustomize_skaffold_and_helm():
    data = _load()
    counts = data["corpus_examples"]["counts"]
    adopted = {
        mech
        for mech in DEPLOYMENT_MECHANISMS
        if mech in SPEC_MANDATORY or counts.get(mech, {}).get("count", 0) >= THRESHOLD
    }
    assert {
        "compose_multi_files",
        "compose_profiles",
        "k8s_any_manifests",
        "k8s_multi_dir_manifests",
        "helm_chart",
        "kustomize",
        "skaffold",
    } <= adopted
    assert "terraform_tfvars" not in adopted
    assert counts["bank-of-anthos" if "bank-of-anthos" in counts else "skaffold"]["projects"] == ["bank-of-anthos"]
    assert "bank-of-anthos" in counts["kustomize"]["projects"]
    assert "bank-of-anthos" in counts["k8s_multi_dir_manifests"]["projects"]
    assert counts["compose_profiles"]["count"] == 4
