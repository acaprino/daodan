"""Write the App's graph and the run's other records together, once per analysis or successful publication."""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import tomllib
from contextlib import closing
from pathlib import Path

from daodan.core import confinement, project_file, project_records, project_rows, repository
from daodan.core.snapshot_store import open_snapshot, resolve_run_snapshot


def _version() -> str:
    """The version of Daodan an analysis records: the installed package's, else `pyproject.toml`'s, else `unknown`."""
    try:
        return importlib.metadata.version("daodan")
    except importlib.metadata.PackageNotFoundError:
        pass
    try:
        metadata = Path(__file__).resolve().parents[2] / "pyproject.toml"
        return tomllib.loads(metadata.read_text(encoding="utf-8"))["project"]["version"]
    except (OSError, KeyError, tomllib.TOMLDecodeError):
        return "unknown"


def record(run_dir: Path, envelope: dict, *, path: Path, name: str, via: str, initiated_by: str | None,
           commit=None, committed_at=None, repository_uri=None) -> int:
    """One analysis revision, with the snapshot's inventory and the choices made by hand reconciled by project_file."""
    from daodan.core.pipeline import plan
    state = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    manifest = resolve_run_snapshot(run_dir, state)
    hashes = project_rows.inventory(manifest)
    source = project_rows.source(manifest, commit, committed_at, repository_uri)
    config = {"run_id": run_dir.name, "via": via, "pipeline": plan.current(manifest, history=True),
              **{key: envelope["meta"].get(key) for key in ("snapshot_digest", "modules_digest", "cards_digest")}}
    if isinstance(initiated_by, str) and initiated_by:
        config["initiated_by"] = initiated_by
    with open_snapshot(manifest) as store:
        root = store["root"]
    rows = project_rows.from_envelope(envelope, hashes)
    records = project_records.rows(manifest, root)
    # A store can rewrite the same card. Its date belongs to this observation, outside the versioned content.
    dates = {row["key"]: row["updated_at"] for row in records if "updated_at" in row}
    if dates:
        config["card_updated_at"] = dates
    rows.extend(records)
    analysis = {"daodan_version": _version(), "config": config}
    confinement.reject_link_chain(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with confinement.project_lock(path.parent):
        if project_file.started(path):
            with closing(project_file.open_project(path, write=True)) as db:
                return project_file.analyse(db, rows=rows, hashes=hashes, source=source, analysis=analysis,
                                            author="daodan", summary=f"analisi di {run_dir.name}")
        project_file.create(path, name=name, source=source, analysis=analysis,
                            rows=project_rows.assign(rows, {}), author="daodan")
        return 1


def _destination(project: Path, root: Path, target: Path) -> Path:
    """Only a checkout in the App's own workspace shares its repository's file. A local target has its own history."""
    from daodan.core import egress
    work = repository.default_work()
    if root == target and project == target.parent and target.is_relative_to(work / "repositories"):
        path = egress.project_file_of(str(target))
        if path is not None and path.parents[3] == work:
            return path
    key = hashlib.sha256(os.fsencode(os.path.normcase(str(target)))).hexdigest()
    path = work / "local" / key / repository.PROJECT
    if path.is_relative_to(project) or path.is_relative_to(root):
        raise ValueError("the project file would be inside the analysed project")
    return path


def published(run_dir: Path, project: Path, header: dict, state: dict, via: str) -> dict:
    """The snapshot header is bound to the project and checked for freshness by snapshot.publish_run."""
    from daodan.core import visual
    root = Path(header["root"]).resolve()
    target = (root / header["target"]).resolve()
    path = _destination(project, root, target)
    rev = record(run_dir, visual.build_envelope(run_dir, symbols=False), path=path, name=target.name, via=via,
                 initiated_by=state.get("initiated_by"), commit=(header.get("git") or {}).get("commit"))
    return {"state": "done", "rev": rev, "path": path.as_posix(), "cause": None}
