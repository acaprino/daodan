"""Where a source says a project's dependencies come from: the origin of each URL it states (a unit's `registries`,
the hosts the preparation reaches), the packages each one gives (the facts `package_origins`, by folder or requirements
file), and the text of a file that states them, read from disk."""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlsplit

from daodan.core import ecosystems, python_manifests
from daodan.core.module_inventory import _decoded

EVERY = "*"  # in `package_origins`, every package that no other key names: a registry a configuration sets
LOCKED = "=="  # in `package_origins`, every package that no other key names: a lockfile takes it from the public registry
# In `package_origins`, a package that a lockfile holds without its registry, beside some of the public one or where the
# settings always say it. Another lockfile of the folder answers for it only when it holds the package too.
UNSAID = "?"
PYPI = "https://pypi.org"
LOCAL = "file:"  # in `package_origins`, a package taken from a path: no registry gives it
CRATES_INDEX = "https://github.com/rust-lang/crates.io-index"  # what Cargo calls crates.io, whatever protocol it uses
_PUBLIC: dict[str, set[str]] = {}
for _manager, _hosts in json.loads((Path(__file__).resolve().parents[2] / "data/package-managers.json").read_text(
        encoding="utf-8"))["managers"].items():
    _PUBLIC.setdefault(ecosystems.canonical(_manager), set()).update(_hosts)
_PUBLIC["pypi"].add("pypi.python.org")  # PyPI's address until 2018, which sends to pypi.org


def origin(url) -> str | None:
    """`scheme://host[:port]` of `url` without its credentials, a VCS URL's without its `git+`; None for none. Git's
    `user@host:path`, also as npm writes it (`git+ssh://user@host:path`), has the scheme `ssh` and no port."""
    text = str(url).strip()
    head = text.partition(":")[0]
    if "@" in head[1:] and "/" not in head:
        text = f"ssh://{text}"
    try:
        parts = urlsplit(text)
        host = parts.hostname
        port = parts.port if not parts.scheme.endswith("ssh") or parts.netloc.rpartition(":")[2].isdecimal() else None
    except ValueError:
        return None
    prefix, _, transport = parts.scheme.partition("+")
    scheme = transport if prefix in {"git", "hg", "svn", "bzr"} and transport else parts.scheme
    if host and ":" in host:
        host = f"[{host}]"
    return f"{scheme}://{host}{f':{port}' if port is not None else ''}" if scheme and host else None


def source(url) -> str | None:
    """The origin of `url`, or LOCAL for a path and a `file:` URL."""
    return (origin(url) or LOCAL) if url else None


def public(ecosystem: str, url: str) -> bool:
    """Is `url` the public registry, the one whose package names the ecosystem's advisories speak of?"""
    parts = urlsplit(url)
    return (ecosystem == "crates" and url.rstrip("/") == CRATES_INDEX) or (
        (parts.scheme, parts.port) in (("https", None), ("https", 443), ("http", None), ("http", 80))
        and parts.hostname in _PUBLIC.get(ecosystem, ()))


def registries(pairs) -> dict:
    """A unit's or a declaration's `registries`: every origin of `pairs` that is no path."""
    urls = sorted({url for _, url in pairs if url} - {LOCAL, UNSAID})
    return {"registries": urls} if urls else {}


def joined(ecosystem: str, pairs) -> dict[str, str]:
    """The origin of each name of `pairs`. Of two for one name, the first that is not the public registry is kept, and
    any before UNSAID. A URL in the place of a name (a Yarn 1 key) names no package, and can hold a credential."""
    named: dict[str, str] = {}
    for name, url in pairs:
        if url and isinstance(name, str) and ":" not in name and (
                named.get(name, UNSAID) == UNSAID or url != UNSAID and public(ecosystem, named[name])):
            named[name] = url
    return named


def stated(ecosystem: str, path: str, pairs) -> list[dict]:
    """The `package_origins` entry of what a folder, or a requirements file, says: `pairs` of a name and the origin it
    comes from. The name is a package, an npm scope `@name/`, EVERY, LOCKED, or None for a source that names no
    package. No entry when it names none."""
    named = joined(ecosystem, pairs)
    return [{"ecosystem": ecosystem, "path": path, "origins": dict(sorted(named.items()))}] if named else []


def whole(ecosystem: str, pairs: list, registry: str | None = None) -> list:
    """`pairs` of a lockfile that writes where each package comes from. LOCKED stands for the packages the public
    registry gives: `registry` where the lock writes only the others. Else a package that it holds beside them without
    an origin is UNSAID."""
    given = {url for _, url in pairs if url and public(ecosystem, url)}
    unsaid = UNSAID if given and not registry else None
    return [*((None if url in given else name, url or unsaid) for name, url in pairs),
            (LOCKED, registry or min(given, default=None))]


def published(pairs: list, locked: list) -> list:
    """`pairs` without the folder of a crate whose name `locked`, what a Cargo.lock resolves, also takes from elsewhere.
    Cargo tells packages of one name apart by their source, and only one that has a source is in the inventory."""
    elsewhere = {name for name, url in locked if url != LOCAL}
    return [(name, url) for name, url in pairs if url != LOCAL or name not in elsewhere]


def requirement(text) -> tuple[str, str | None] | None:
    """The package and the origin of the URL a requirement names, None for a requirement an index answers."""
    req = python_manifests.requirement(text)
    return (ecosystems.key("pypi", req.name), source(req.url)) if req and req.url else None


def disk_data(context, rel: str) -> bytes | None:
    """`rel`'s bytes, read from disk in a folder the snapshot holds: the snapshot can lack the file (a `.in` requirements
    file with a name of its own, which another one includes). None when there is no such file."""
    from daodan.core import confinement
    folder = rel.rsplit("/", 1)[0] if "/" in rel else "."
    path = Path(context.root) / rel
    if folder not in context.inventory.directories or not path.is_file():
        return None
    confinement.reject_link_chain(path)
    return path.read_bytes()


def disk_text(context, rel: str) -> str | None:
    """The text of `disk_data`."""
    data = disk_data(context, rel)
    return None if data is None else _decoded(data)
