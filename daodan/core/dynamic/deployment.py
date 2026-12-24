"""What the project's Kubernetes manifests declare for a start: the port its container answers on and the variables it
gets (ADR of 24 December 2026).

The pre-map states two facts apart, `image_builds` (an image name a project file builds, and from what) and
`workload_containers` (a container of a manifest, `premap/profiles.py`). Here they meet, over one rule: the image's name
in the manifest is exactly the one a project file gives to the build the start runs. Part of a name proves nothing.

Memory and CPU: no process is started here.
"""
from __future__ import annotations

import hashlib
import posixpath

KIND = "kubernetes"


def _repository(image: str) -> str:
    """An image reference without its digest and its tag: a colon before the last `/` is a registry's port."""
    name = image.partition("@")[0]
    return name[:name.rindex(":")] if name.rfind(":") > name.rfind("/") else name


def _place(build: dict) -> tuple:
    """What a build builds: its Dockerfile and stage, or the module of a build with none (Jib)."""
    return ((build["dockerfile"], build.get("target") or "") if build.get("dockerfile")
            else ("", build.get("module") or ""))


def _context(build: dict) -> str:
    return posixpath.normpath(build.get("context") or ".")


JIB = ("mvn", "gradle")  # the runners whose modules Jib builds


def _names(record: dict, start: dict) -> set[str]:
    """The names under which the project's files build what the start runs. None where one is built from two places, or
    where one file gives two names to what it builds here: then a name does not say what runs."""
    from daodan.core.dynamic import compose_build, slot
    image = compose_build(start["image"], record) if start.get("image") else {}
    ours = _place(image) if image else ("", slot(start)[0] if start.get("runner") in JIB else "")
    if not any(ours):
        return set()

    def same(build: dict) -> bool:
        """One Dockerfile over two contexts makes two programs, and so do two services of a Compose file."""
        other_service = image.get("compose_service") and "#services." in build["declared_in"] \
            and build["declared_in"] != start.get("declared_in")
        return _place(build) == ours and (not image or _context(build) == _context(image) and not other_service)

    places: dict[str, set[tuple]] = {}
    by_file: dict[str, set[str]] = {}
    for build in record.get("image_builds") or ():
        name = _repository(build["image"])
        places.setdefault(name, set()).add((*_place(build), _context(build) if build.get("dockerfile") else ""))
        if same(build):
            by_file.setdefault(build["declared_in"].partition("#")[0], set()).add(name)
    if any(len(names) > 1 for names in by_file.values()):
        return set()
    return {name for names in by_file.values() for name in names if len(places[name]) == 1}


def containers(record: dict, start: dict) -> list[dict]:
    """The containers of the manifests that run what the start runs."""
    names = _names(record, start) if record.get("workload_containers") else set()
    return [one for one in record["workload_containers"] if _repository(one["image"]) in names] if names else []


def port(record: dict, start: dict) -> tuple[int, str] | None:
    """The one port on which every linked container answers and the manifest that says it, for an image that declares
    none. A process finds its own (`runner.outcome`)."""
    if start.get("port") or not start.get("image"):
        return None
    linked = [one for one in containers(record, start) if one.get("ports")]
    ports = {number for one in linked for number in one["ports"]}
    return (ports.pop(), linked[0]["declared_in"]) if len(ports) == 1 else None


def _own_environment(start: dict) -> bool:
    """A Compose service has its surroundings in its own file: a cluster's addresses would replace them."""
    return bool((start.get("image") or {}).get("compose_service"))


def options(record: dict, start: dict):
    """`(name, option)` for each value the linked containers give a variable, as a source of variables does
    (`dynamic.VARIABLE_SOURCES`): one option per value, with the first manifest and profile that gives it. `partial`
    marks one that not every linked container gives, which nobody chooses for the person."""
    linked = [] if _own_environment(start) else containers(record, start)
    found: dict[str, dict[str, dict]] = {}  # name -> option id -> option
    for one in linked:
        where = f"{one['declared_in']} ({one['profile']})"
        for name, value in one["env"].items():
            of_name = found.setdefault(name, {})
            if any(option["value"] == value for option in of_name.values()):
                continue
            at = f"{KIND}:{where} {one['workload']}/{one['container']}"
            if at in of_name:  # two namespaces, or two kinds of workload, with the same names
                at += f" {hashlib.sha256(value.encode()).hexdigest()[:8]}"
            of_name[at] = {"id": at, "kind": KIND, "source": where, "value": value, "hidden": False, "other_folder": False,
                           **({} if all(each["env"].get(name) == value for each in linked) else {"partial": True})}
    for name, of_name in found.items():
        for option in of_name.values():
            yield name, option


def manual(record: dict, start: dict) -> dict:
    """What the linked containers get and the start does not: `variables`, the names whose value is left to the person
    with the reason (`premap.profiles.SECRET`, `CLUSTER`), the paths of the mounted `files` (a folder, with a final `/`,
    where nobody names them), the `config_files` among them that no container can take from a Secret and the `unread`
    configurations."""
    linked = [] if _own_environment(start) else containers(record, start)
    config = {path for one in linked for path in one.get("config_files") or ()}
    private = {path for one in linked for path in one["files"] if path not in (one.get("config_files") or ())}
    return {"variables": {name: why for one in reversed(linked) for name, why in one["manual"].items()},
            "files": sorted({path for one in linked for path in one["files"]}),
            "config_files": sorted(path for path in config if not any(
                path == held or held.endswith("/") and path.startswith(held) for held in private)),
            "unread": sorted({name for one in linked for name in one["unread"]})}
