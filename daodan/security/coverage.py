"""Which producer gaps can hide a dependency. Unrelated gaps in the graph have no bearing on coverage."""

PACKAGE_READERS = {"npm", "npm-files", "npm-installed", "requirements", "uv", "uv-pip", "poetry", "python-build",
                   "cargo", "renovate", "stack-analyser"}
FAILURES = {"source_failed", "source_unavailable", "model_not_run", "model_failed", "model_partial",
            "model_unit_missing", "restore_failed", "toolchain_unavailable", "approval_required", "host_denied"}
INVENTORY_GAPS = {"manifest_unreadable", "malicious_dependency_refused", "dependency_check_unavailable",
                  "local_dependency_refused", "restore_failed", "dependency_unresolved"}


def coverage_gaps(stack, facts):
    for owner in (facts, stack):
        for gap in owner.get("gaps", ()):
            kind = gap.get("kind")
            reader = (gap.get("source") or "").partition("@")[0]
            if kind in INVENTORY_GAPS:
                reason = kind
            elif reader in PACKAGE_READERS and kind in FAILURES:
                reason = "node_installation_unavailable" if reader == "npm-installed" else kind
            else:
                continue
            yield {"kind": reason, **{k: gap[k] for k in ("path", "file", "source") if gap.get(k)}}
