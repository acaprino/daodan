"""Where a source says a project's dependencies come from: the origin of each URL it states (a unit's `registries`,
the hosts the preparation reaches), the packages each one gives (`package_origins`), and the files that state them
which the snapshot does not hold."""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlsplit

from daodan.core import ecosystems, python_manifests

EVERY = "*"  # in `package_origins`, every package that no other key names
REQUIREMENTS = "-r"  # in `package_origins`, every package a requirements file selects that no other key names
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


def stated(ecosystem: str, pairs) -> dict:
    """The fields of a unit or a declaration for `pairs` of a name and the origin it comes from. The name is a package,
    an npm scope `@name/`, EVERY, REQUIREMENTS, or None for a source that gives only the packages naming it. A package
    of the public registry is not listed. Of two origins for one name, the first that is not public is kept."""
    pairs, named = [(name, url) for name, url in pairs if url], {}
    for name, url in pairs:
        many = name and (name in (EVERY, REQUIREMENTS) or name.endswith("/"))
        if name and (many or not public(ecosystem, url)) and (name not in named or public(ecosystem, named[name])):
            named[name] = url
    registries = sorted({url for _, url in pairs} - {LOCAL})
    return {**({"registries": registries} if registries else {}),
            **({"package_origins": dict(sorted(named.items()))} if named else {})}


def whole(ecosystem: str, pairs: list) -> list:
    """`pairs` of a lockfile that writes where each package comes from: what it does not name is public."""
    return [*pairs, (EVERY, next((url for _, url in pairs if url and public(ecosystem, url)), None))]


def requirement(text) -> tuple[str, str | None] | None:
    """The package and the origin of the URL a requirement names, None for a requirement an index answers."""
    req = python_manifests.requirement(text)
    return (ecosystems.key("pypi", req.name), source(req.url)) if req and req.url else None


def disk_text(context, rel: str) -> str | None:
    """`rel`'s text, a file the snapshot does not hold (a `.in` requirements file), read from disk in a folder the
    snapshot holds; None when there is no such file."""
    from daodan.core import confinement
    folder = rel.rsplit("/", 1)[0] if "/" in rel else "."
    path = Path(context.root) / rel
    if folder not in context.inventory.directories or not path.is_file():
        return None
    confinement.reject_link_chain(path)
    return path.read_text(encoding="utf-8", errors="replace")
