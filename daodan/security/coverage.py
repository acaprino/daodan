"""Which producer gaps can hide a dependency. Unrelated gaps in the graph have no bearing on coverage."""

from daodan.core.ecosystems import REGISTRY
from daodan.core.paths import inside
from daodan.core.premap import mercury_ci, mercury_ci_files, mercury_manifests, mercury_yarn

PACKAGE_READERS = {"modules.py", mercury_ci.NAME, mercury_yarn.NAME, mercury_manifests.NAME, "stack-analyser"} | {
    reader for spec in REGISTRY.values() for reader in spec.readers
}
FAILURES = {"source_failed", "source_unavailable", "model_not_run", "model_failed", "model_partial",
            "model_unit_missing", "restore_failed", "toolchain_unavailable", "approval_required", "host_denied"}
INVENTORY_GAPS = {"manifest_unreadable", "compose_not_read", "malicious_dependency_refused", "dependency_check_unavailable",
                  "local_dependency_refused", "restore_failed", "dependency_unresolved", "lockfile_unreadable"}
DECLARE_NONE = {"nextest"}  # readers of files that can declare no dependency


def _ci_partial(reader: str, kind: str, path: str) -> bool:
    """A part of a CI file the workflow reader leaves unread (`model_partial`: a job's services, its tests, an
    installation): what the jobs run, never a dependency it hides."""
    file = path.partition("#")[0]
    return reader == mercury_ci.NAME and kind == "model_partial" and mercury_ci_files.ci_file(file)


def coverage_gaps(stack, facts):
    for owner in (facts, stack):
        for gap in owner.get("gaps", ()):
            kind = gap.get("kind")
            reader = (gap.get("source") or "").partition("@")[0]
            if reader in DECLARE_NONE:
                continue
            if kind in INVENTORY_GAPS:
                reason = kind
            elif reader in PACKAGE_READERS and kind in FAILURES and not _ci_partial(reader, kind, gap.get("path") or ""):
                reason = "node_installation_unavailable" if reader == "npm-installed" else kind
            else:
                continue
            yield {"kind": reason, **{k: gap[k] for k in ("path", "file", "source") if gap.get(k)}}


def summarize(components):
    """The first four buckets partition the inventory. Advisory counts are independent of freshness."""
    counts = dict(checked=0, uncertain=0, unsupported=0, incomplete=0, affected=0, malware=0)
    buckets = {"checked": "checked", "unresolved_version": "uncertain", "unsupported_ecosystem": "unsupported"}
    for row in components:
        counts[buckets.get(row["state"], "incomplete")] += 1
        counts["affected"] += bool(row.get("affected"))
        counts["malware"] += bool(row.get("malware"))
    return {"total": len(components), **counts}
