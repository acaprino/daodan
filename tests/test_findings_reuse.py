"""When Daodan reuses what it already has instead of asking again: a finished run on the same snapshot, a pre-map
bound to an inventory, a model's answer marked by its files, and a host the run's proxy refused. A test marked `xfail`
asserts the correct behaviour of a defect still open (its reason says which); once the defect is fixed it passes, the
strict marker fails the run, and the marker goes. A test whose name says `documents` pins today's behaviour where the
correct one waits for a decision, named beside it."""
from __future__ import annotations

import json
from pathlib import PurePath
from types import SimpleNamespace

import pytest

from daodan.core import egress, premap, snapshot, source_files
from daodan.core.delegated_tasks import commands as box
from daodan.core.dynamic import execution_cache
from daodan.core.snapshot_store import inventory_digest, open_snapshot


# --------------------------------------------------------------------------- a finished run on the same snapshot

@pytest.mark.parametrize("kind", ["service_unavailable", "ci_step_failed", "ci_step_not_run", "approval_required"])
def test_a_run_the_environment_stopped_is_run_again(kind):
    """A run whose gap says a service, a CI step or an unanswered host request stopped it is not reused."""
    assert kind in execution_cache.RETRIED
    assert execution_cache.reusable([{"kind": kind}]) is False


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A run that failed for the machine or the network (a host unreachable or refused, a toolchain not downloaded, the "
    "memory limit) is reused on the same snapshot, so «analyze again» returns the same failure without trying (C12.2, "
    "R3-B.6, R3-E.7, R4-H2.5)"))
@pytest.mark.parametrize("kind", ["host_unreachable", "host_denied", "toolchain_unavailable", "memory_limit_reached"])
def test_a_run_the_machine_or_the_network_stopped_is_run_again(kind):
    """Correct: a run with that gap is not reused."""
    assert execution_cache.reusable([{"kind": kind}]) is False


@pytest.mark.parametrize("kind", ["restore_failed", "module_environment_failed"])
def test_documents_that_a_failed_restore_or_environment_check_is_reused(kind):
    """A run whose restore or environment check failed is reused on the same snapshot."""
    # Open (C12.2): such a failure comes from the code (a lockfile, a declared range) or from the machine and the
    # network; whether it is retried needs the two told apart, which the report does not settle.
    assert execution_cache.reusable([{"kind": kind}]) is True


# ------------------------------------------------------------------------------ the pre-map's binding

def seen(project, out):
    manifest = out / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        return manifest, {"inventory_digest": inventory_digest(store), "root": store["root"],
                          "unread": store.get("unread") or {}, "excluded": store.get("excluded") or []}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The pre-map's binding reads the inventory's digest only, and `.nvmrc` is not in the inventory: changing it leaves "
    "the pre-map fresh, with the Node version it read before (C12.1, R3-A.1)"))
def test_a_change_of_a_toolchain_file_makes_the_pre_map_stale(tmp_path):
    """A Node project with `.nvmrc` 18, snapshotted; `.nvmrc` then says 22. Correct: the old binding no longer
    matches."""
    project = tmp_path / "project"
    project.mkdir()
    (project / "package.json").write_text('{"name": "demo", "version": "1.0.0"}\n', encoding="utf-8")
    (project / ".nvmrc").write_text("18\n", encoding="utf-8")
    _, before = seen(project, tmp_path / "before")
    (project / ".nvmrc").write_text("22\n", encoding="utf-8")
    second, _ = seen(project, tmp_path / "after")
    assert premap.binding_matches(second, before) is False


def test_documents_that_toolchain_files_are_outside_the_inventory():
    """`.nvmrc`, `.python-version`, `.tool-versions`, `rust-toolchain` and `Pipfile`, which Renovate reads for the
    toolchains, are not inventory paths."""
    # Open decision D8: whether the inventory records every file visited, and what Linguist takes out of it.
    for name in (".nvmrc", ".python-version", ".tool-versions", "rust-toolchain", "Pipfile"):
        assert source_files.is_inventory_path(PurePath(name)) is False, name


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A file outside the inventory that the commands task reads is marked by its size only, so an edit of the same "
    "length leaves the model's old answer fresh (C12.1, R4-H2.7)"))
def test_an_edit_of_the_same_length_of_a_file_the_model_read_is_seen(tmp_path, monkeypatch):
    """`Procfile` binds port 8000, then 8080 (same length). Correct: its mark changes."""
    (tmp_path / "Procfile").write_text("web: gunicorn app:app -b 0.0.0.0:8000\n")
    monkeypatch.setattr(source_files, "git_tracked", lambda root: (["Procfile"], None))
    monkeypatch.setattr(source_files, "git_binary", lambda root, names: (set(), None))
    inventory = SimpleNamespace(root=tmp_path, headers={}, hash=lambda rel: "x")
    _, before, _ = box._evidence(inventory, {})
    (tmp_path / "Procfile").write_text("web: gunicorn app:app -b 0.0.0.0:8080\n")
    _, after, _ = box._evidence(inventory, {})
    if "Procfile" not in before:
        pytest.fail(f"setup: the Procfile is not among the files the task reads: {before}")
    assert before["Procfile"] != after["Procfile"], (before, after)


# --------------------------------------------------------------------------------- a host the proxy refused

@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A canonical host that the run's proxy refused (not in that run's registries) gives neither a request nor a gap, "
    "so the CI step fails with no network cause and no remedy (C12.3, R4-H3.2)"))
def test_a_canonical_host_the_proxy_refused_is_asked_or_told():
    """`index.crates.io`, which Daodan allows as canonical, refused by the run's proxy. Correct: a request for it, or a
    gap that names it."""
    state, session = {"always": [], "block": []}, egress.new_session()
    if egress.decide("index.crates.io", "project", state, session) != "allow":
        pytest.fail("setup: index.crates.io is not a canonical host any more")
    asked, gaps = egress.requests([{"host": "index.crates.io", "port": "443"}], "project", state, session)
    assert asked or "index.crates.io" in json.dumps(gaps), (asked, gaps)
