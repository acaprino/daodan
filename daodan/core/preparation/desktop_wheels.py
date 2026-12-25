"""Resolve native runtime dependencies of desktop wheels inside the Ubuntu preparation.

ldd only sees linked objects. Ubuntu's Python APT API supplies structured Depends for its own build of a
distribution. Use it only for matching projects and only for library providers already known to Daodan.
Run once with the isolated system interpreter, never importing a wheel or processing a project's site hooks.
No worker pool. APT uses the preparation's memory limit and the caller bounds the lookup time.
"""
from __future__ import annotations

from importlib import metadata
from pathlib import Path
import sys
from urllib.parse import urlsplit


def homepage(url):
    """Require a project URL. An upgrade from HTTP to HTTPS preserves its host and path."""
    try:
        parsed = urlsplit(url or "")
    except ValueError:
        return None
    if (parsed.scheme in ("http", "https") and parsed.hostname and parsed.username is None
            and not parsed.query and not parsed.fragment and parsed.path.strip("/")):
        return parsed.netloc.lower(), parsed.path.rstrip("/")
    return None


def providers(dist, cache, libraries):
    info = dist.metadata
    name = (info.get("Name") or "").lower()
    origin = homepage(info.get("Home-page"))
    if not name or not origin:
        return set()
    # Python packaging prefixes vary between PyPI and Debian. The binary name is only a lookup hint.
    names = {name, name.removeprefix("python-"), name.removeprefix("py")}
    result = set()
    for suffix in names:
        key = "python3-" + suffix
        candidate = cache[key].candidate if key in cache else None
        if not candidate or candidate.source_name != name or homepage(candidate.homepage) != origin:
            continue
        for group in candidate.get_dependencies("Depends"):
            alternatives = group.or_dependencies
            if len(alternatives) == 1 and (package := alternatives[0].name) in libraries:
                if package in cache and not cache[package].is_installed:
                    result.add(package)
    return result


def main(table, interpreters):
    import apt  # Ubuntu's python3-apt, present in the Kiri image only

    libraries = set()
    with Path(table).open(encoding="utf-8") as data:
        for row in data:
            soname, _, package = row.rstrip().partition("\t")
            if ".so." in soname and package.startswith("lib") and " " not in package:
                libraries.add(package)
    paths = [str(site) for python in interpreters
             for site in Path(python).parent.parent.glob("lib/python*/site-packages")]
    cache = apt.Cache()
    selected = set()
    for dist in metadata.distributions(path=paths):
        packages = providers(dist, cache, libraries)
        if packages:
            print("DAODAN-LIBRARIES", dist.name, "Ubuntu Depends", *sorted(packages), file=sys.stderr)
            selected.update(packages)
    for name in sorted(selected):
        print(name)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
