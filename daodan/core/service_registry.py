#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# ///
"""The registry of technologies, frameworks, tools and external services, and what the stack reads of the pre-map's facts.

`load` the registry and `mark_file` the SVG of an entry, `entry_category` its category; `step1_packages` the declared
packages and images of the pre-map's `packages`, `services` and `docker_builds` (or `premap.module_graph.package_facts`
only when a caller passes a partial `facts` stub in tests), `package_key` the identity a package is compared by. What a
project shows of the registry's technologies is recognized by `stack_recognition`.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import functools
import json
import re
import threading
from pathlib import Path, PurePosixPath

SCRIPT_DIR = Path(__file__).resolve().parent

from daodan.core import premap  # noqa: E402
from daodan.core.premap.module_graph import declared_image, package_facts  # noqa: E402
from daodan.core.mark_svg import MAX_MARK, clean_svg, safe_member  # noqa: E402

REGISTRY = SCRIPT_DIR.parent / "data" / "service-registry.json"
_CACHE_LOCK = threading.Lock()
_LOAD_CACHE: dict[Path, tuple[int, int, dict]] = {}


def load(path: Path | None = None) -> dict:
    resolved = Path(path or REGISTRY).resolve()
    stat = resolved.stat()
    key = (stat.st_mtime_ns, stat.st_size)
    with _CACHE_LOCK:
        cached = _LOAD_CACHE.get(resolved)
        if cached is not None and (cached[0], cached[1]) == key:
            return cached[2]
    data = json.loads(resolved.read_text(encoding="utf-8"))
    with _CACHE_LOCK:
        _LOAD_CACHE[resolved] = (key[0], key[1], data)
    return data


def surfaces(path: Path | None = None) -> dict[str, list[str]]:
    """The surfaces of each technology whose entry declares some (`registry_build.SURFACES`), a single one as a list."""
    return {
        entry["id"]: [entry["surface"]] if isinstance(entry["surface"], str) else list(entry["surface"])
        for entry in load(path)["entries"] if entry.get("surface")
    }


def mark_file(entry: dict, data: Path | None = None) -> Path | None:
    """The SVG a page shows for an entry's mark, or None: the file shipped in `marks/`, or the one the owner's package
    holds (`mark_source`), taken out on first use into the folder of the shared download, clean (`clean_svg`).

    The package comes through `preparation.fetched`, which checks its sha256; only the member named is read, never
    extracted. Any failure (no network, a package that changed, a member that is missing, too large or not safe) is
    None: the graph then draws the generic icon of the entry's type."""
    data = data or REGISTRY.parent
    if entry.get("mark"):
        path = data / entry["mark"]
        return path if path.is_file() else None
    source = entry.get("mark_source")
    try:
        import hashlib
        import zipfile
        from urllib.parse import urlparse
        from daodan.core import preparation
        member = source["member"]
        if not safe_member(member):
            return None
        package = preparation.fetched(source["url"], source["sha256"], PurePosixPath(urlparse(source["url"]).path).name)
        out = package.parent / "marks" / re.sub(r"[^\w.-]+", "_", member)
        if out.is_file() and clean_svg(out.read_bytes()) == out.read_text(encoding="utf-8"):
            return out
        if hashlib.sha256(package.read_bytes()).hexdigest() != source["sha256"]:
            return None
        with zipfile.ZipFile(package) as archive, archive.open(member) as file:
            svg = clean_svg(file.read(MAX_MARK + 1))
        out.parent.mkdir(exist_ok=True)
        out.write_text(svg, encoding="utf-8", newline="\n")
        return out
    except Exception:  # noqa: BLE001 - whatever the download, the archive or the file does, the answer is no mark
        return None


def marked() -> set[str]:
    """The ids of the entries with a mark (`mark_file`): what a page may ask the image of."""
    return {entry["id"] for entry in load()["entries"] if entry.get("mark") or entry.get("mark_source")}


class Marks:
    """The marks of the registry's entries, for the servers of the pages. An id is only looked up among the entries,
    so none is a path; without a registry no id is known."""

    def __init__(self):
        self.entries = {entry["id"]: entry for entry in load()["entries"]} if REGISTRY.is_file() else {}
        self._fetched, self._fetch = {}, ThreadPoolExecutor(max_workers=1)  # the packages' marks, one at a time
        self._lock = threading.Lock()

    def file(self, ident: str | None) -> Path | None:
        """The mark of the entry `ident` (`mark_file`), or None: the page draws the icon of the node's type. A mark
        taken out of its owner's package on first use is fetched off the request: until it is there, and after it
        failed, the answer is None, so that no page or graph waits on a download."""
        entry = self.entries.get(ident)
        if entry is None:
            return None
        if entry.get("mark") or not entry.get("mark_source"):
            return mark_file(entry)
        with self._lock:
            if ident not in self._fetched:
                self._fetched[ident] = self._fetch.submit(mark_file, entry)
            fetched = self._fetched[ident]
        return fetched.result() if fetched.done() else None

    def close(self) -> None:
        self._fetch.shutdown(wait=False, cancel_futures=True)


@functools.lru_cache(maxsize=64)
def _excluded_set(left_out: tuple[str, ...]) -> frozenset[str]:
    return frozenset(path.rstrip("/") for path in left_out if path)


def _is_excluded(rel: str | None, left_out: tuple[str, ...]) -> bool:
    if not rel or not left_out:
        return False
    exact = _excluded_set(left_out if isinstance(left_out, tuple) else tuple(left_out))
    if rel in exact:
        return True
    pos = rel.find("/")
    while pos != -1:
        if rel[:pos] in exact:
            return True
        pos = rel.find("/", pos + 1)
    return False


def _split_declared_in(declared_in: str | None) -> tuple[str | None, int | None]:
    if not declared_in:
        return None, None
    file, sep, frag = str(declared_in).partition("#")
    if sep and frag.startswith("L") and frag[1:].isdigit():
        return file, int(frag[1:])
    return file, None


def service_site(service: dict) -> tuple[str | None, int | None]:
    """The source file even for a Compose invocation identified by its numbered step inside a shell script."""
    location = service["declared_in"].removesuffix(f".services.{service.get('name')}")
    return _split_declared_in(service.get("source_path") or location)


def step1_packages(manifest: Path, facts: dict) -> list[tuple[str, str, str | None, int | None, str | None]]:
    """(ecosystem, name, path, line, version) from the pre-map's `packages`, `services` and `docker_builds`; `version`,
    the package fact's (as its manifest writes it), None for none and for an image. A package a central file
    declares is also at each file that uses it (`used_in`), with the central version: the module's link to it."""
    return [(eco, name, path, line, item.get("version")) for eco, name, path, line, item in package_sites(manifest, facts)]


def package_declarations(raw) -> list[tuple[str, str, str | None, int | None, dict]]:
    """Expand only recorded declarations and their central use sites. No snapshot or project access."""
    out: list[tuple[str, str, str | None, int | None, dict]] = []
    for item in raw or ():
        emitted_sites: set[str | None] = set()
        emitted_plain: set[tuple[str | None, int | None]] = set()
        for place in dict.fromkeys((item.get("declared_in"), *(item.get("used_in") or ()))):  # a catalog's file can use it too
            path, line = _split_declared_in(place)
            sites = (item.get("use_sites") or {}).get(path)
            if sites:
                if path in emitted_sites:
                    continue
                emitted_sites.add(path)
                for site in sites:
                    use_path, use_line = _split_declared_in(site["declared_in"])
                    out.append((item["ecosystem"], item["name"], use_path, use_line,
                                {**item, **site, "version_from": item["declared_in"]}))
            elif (path, line) not in emitted_plain:
                emitted_plain.add((path, line))
                out.append((item["ecosystem"], item["name"], path, line, item))
    return out


def package_sites(manifest: Path, facts: dict) -> list[tuple[str, str, str | None, int | None, dict]]:
    """Each declaration site with the package fact that supplied its version, conditions and sources."""
    raw = facts.get("packages")
    if raw is None and "sources" not in facts:
        raw = package_facts(manifest)
    out = package_declarations(raw)
    seen = {("docker", declared_image(name), path) for eco, name, path, *_ in out if eco == "docker"}
    for image, path, line, _ in image_sites(facts):
        if ("docker", image, path) not in seen:
            seen.add(("docker", image, path))
            out.append(("docker", image, path, line, {}))
    return out


def image_sites(facts: dict):
    """External image references from recorded service declarations and BuildKit stages."""
    for service in facts.get("services") or ():
        if (reference := service.get("image")) and (image := declared_image(reference)):
            path, _ = service_site(service)
            yield image, path, None, reference
    for build in facts.get("docker_builds") or ():
        dockerfile = build.get("dockerfile")
        for stage in premap.dockerfile.external_stages(build):
            if dockerfile and (base := stage.get("base")) and (image := declared_image(base)):
                yield image, dockerfile, stage.get("line"), base


def image_registries(facts: dict, excluded: tuple[str, ...]) -> list[dict]:
    """Preparation services in a clean environment. A registry reference never attests to a connection.

    Reuse the engine's qualification of short names and the pre-map's literal image identity.
    BuildKit already excludes stage aliases and scratch. A Compose build can tag its own output.
    """
    from daodan.core import container
    from daodan.core.premap.origins import origin

    def references():
        for service in [*(facts.get("configured_services") or ()), *(facts.get("services") or ())]:
            policy = service.get("pull_policy")
            if policy in ("never", "build") or (policy and (not isinstance(policy, str) or "$" in policy)):
                continue
            if (service.get("has_build") or bool(service.get("build"))) and policy != "always":
                continue
            path, line = service_site(service)
            yield service.get("image"), path, service.get("image_line") or line, service
        for _, path, line, image in image_sites({"docker_builds": facts.get("docker_builds", ())}):
            yield image, path, line, None

    sites = {}
    for image, path, line, service in references():
        if not path or _is_excluded(path, excluded) or not image or not declared_image(image):
            continue
        if (any(c.isspace() for c in image) or "://" in image or image.startswith(("/", "sha256:"))
                or image.endswith("/") or "//" in image):
            continue
        reference = container.qualified(image)
        host = reference.partition("/")[0].lower()
        # Parse only the authority. Never project credentials, query strings or invalid ports as contacts.
        if any(c in host for c in "@?#$\\") or host.endswith(":0") or origin(f"https://{host}") != f"https://{host}":
            continue
        basis = "explicit" if reference == image else "default"
        site = service["declared_in"] if service else path
        key = (host, path, service["name"]) if service else (host, path, line, None)
        entry = {
            "host": host, "basis": basis, "path": path, **({"line": line} if line else {}),
            **({"service": service["name"], "declared_in": site} if service else {})}
        if key not in sites or (line and not sites[key].get("line")):
            sites[key] = entry
    return list(sites.values())


def entry_category(entry: dict) -> str:
    """The entry's `category`; without one, a service when its kind is, else a framework."""
    return entry.get("category") or ("service" if entry.get("kind") == "service" else "framework")


def package_key(ecosystem: str, name: str) -> str:
    """Compare PyPI distribution names by PEP 503 and Docker images by repository identity."""
    if ecosystem == "docker":
        return declared_image(name)
    return premap.normalize_pypi_name(name) if ecosystem == "pypi" else name.lower()
