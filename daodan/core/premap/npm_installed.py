"""Observe the packages of Kiri's Node restore. Keep mutable dist-tags separate from installed releases."""
from __future__ import annotations

import json
import time
from pathlib import PurePosixPath, PureWindowsPath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand

from daodan.core import preparation, versions
from daodan.core.premap import npm_lock

NAME, VERSION, RANK = "npm-installed", "daodan/premap/v4", "model"
SCRIPT = "npm_installed.cjs"
ROOTS = "npm_roots.json"
REFRESH_SECONDS = 900


def commands(context: FactContext) -> list[NativeCommand] | None:
    manifests = npm_lock.manifests(context)
    if not any(dep for pkg in manifests.values() for dep in npm_lock.dependencies(pkg)):
        return None
    # Parents first, including workspace roots that declare no dependencies themselves.
    roots = sorted(manifests, key=lambda root: (len(PurePosixPath(root).parts), root))
    return [{"tool": NAME, "cwd": ".", "env": {}, "phase": "execute",
             "argv": [f"{preparation.T}/node/bin/node", f"{preparation.IN}/{SCRIPT}",
                      f"{preparation.T}/node/lib/node_modules/npm", f"{preparation.IN}/{ROOTS}"],
             "inputs": {ROOTS: json.dumps(roots)}}]


def _word(value):
    return isinstance(value, str) and 0 < len(value) <= 256 and value.isprintable() and not any(
        c in value for c in (":", "\\", " ", "?", "#"))


def _package(item):
    if not isinstance(item, dict) or not _word(item.get("name")) or type(item.get("direct")) is not bool:
        raise ValueError("invalid package")
    location = item.get("location")
    if (not isinstance(location, str) or not location.isprintable() or PureWindowsPath(location).anchor
            or "\\" in location or ".." in PurePosixPath(location).parts or "node_modules" not in PurePosixPath(location).parts):
        raise ValueError("invalid installation path")
    versions.parse_version("npm", item.get("version"))
    row = {key: item[key] for key in ("name", "version", "location", "direct")}
    for key in ("alias", "tag"):
        if key in item:
            if not _word(item[key]):
                raise ValueError("invalid package metadata")
            row[key] = item[key]
    if "tag" in row and "available" in item:
        try:
            versions.parse_version("npm", item["available"])
            row["available"] = item["available"]
        except ValueError:
            pass
    return row


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    answer, = results
    roots = json.loads(commands[0]["inputs"][ROOTS])
    try:
        data = json.loads(answer["stdout"]) if answer["returncode"] == 0 else None
    except (ValueError, RecursionError):
        data = None
    received = {r["root"]: r for r in (data if isinstance(data, list) else ())
                if isinstance(r, dict) and isinstance(r.get("root"), str)}
    facts, gaps = [], []
    now = int(time.time())
    for root in roots:
        path = str(PurePosixPath(root) / "package.json")
        raw = received.get(root, {})
        if not isinstance(raw.get("installed"), list):
            gaps.append({"kind": "model_failed", "path": path, "detail": "Kiri could not read the restored Node tree."})
            continue
        installed = []
        partial = bool(raw.get("missing"))
        for item in raw["installed"]:
            try:
                installed.append(_package(item))
            except ValueError:
                partial = True
        if partial:
            gaps.append({"kind": "model_partial", "path": path, "detail": "Some Node packages could not be verified."})
        if any("tag" in item and "available" not in item for item in installed):
            gaps.append({"kind": "model_partial", "path": path, "detail": "Some npm dist-tags could not be verified."})
        if installed or partial:
            facts.append({"root": root, "installed": installed, "observed_at": now, "partial": partial})
    return {"facts": {"node_installations": facts}, "gaps": gaps}
