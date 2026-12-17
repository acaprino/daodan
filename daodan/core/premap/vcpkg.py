"""Source: the packages a vcpkg manifest declares, read from `vcpkg.json` as the JSON it is, never run.

Each `dependencies` entry (a port's name, or an object with its `name`) is a `packages` fact of ecosystem `vcpkg`
at the manifest, with `version` the one the manifest writes for it: its `overrides` entry, else its `version>=`
(vcpkg's versioning: learn.microsoft.com/vcpkg/reference/vcpkg-json). The versions vcpkg resolves from the baseline
are its own: `premap.cmake` reads them from the installed tree after `vcpkg install` (`package_graphs`). Renovate,
the extraction of the other manifests (`premap.renovate`), has no vcpkg manager. A manifest that is no JSON is a
`model_failed` gap.
"""
from __future__ import annotations

import json
from pathlib import PurePosixPath

from daodan.core.analysis_services import FactContext, FactResult

NAME, VERSION, RANK = "vcpkg", "daodan/premap/v1", "reader"
FILE = "vcpkg.json"
ECOSYSTEM = "vcpkg"
VERSIONS = ("version", "version-semver", "version-date", "version-string")  # an override's, by vcpkg's schemes


def declared(text: str) -> list[tuple[str, str | None]]:
    """The ports a manifest's text declares, each with the version it writes for it."""
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("a vcpkg manifest is a JSON object")
    overrides = {item["name"]: next((str(item[key]) for key in VERSIONS if item.get(key)), None)
                 for item in data.get("overrides") or () if isinstance(item, dict) and isinstance(item.get("name"), str)}
    found = []
    for item in data.get("dependencies") or ():
        name = item if isinstance(item, str) else item.get("name") if isinstance(item, dict) else None
        if isinstance(name, str) and name:
            written = item.get("version>=") if isinstance(item, dict) else None
            found.append((name, overrides.get(name) or (str(written) if written else None)))
    return found


def run(context: FactContext) -> FactResult | None:
    files = sorted(rel for rel in context.inventory.files if PurePosixPath(rel).name == FILE)
    if not files:
        return None
    packages, gaps = [], []
    for rel in files:
        try:
            ports = declared(context.inventory.text(rel))
        except (ValueError, TypeError) as error:
            gaps.append({"kind": "model_failed", "path": rel, "detail": f"{FILE} is no vcpkg manifest: {error}"})
            continue
        packages += [{"ecosystem": ECOSYSTEM, "name": name, "declared_in": rel, **({"version": version} if version else {})}
                     for name, version in ports]
    return {"facts": {"packages": packages} if packages else {}, "gaps": gaps}
