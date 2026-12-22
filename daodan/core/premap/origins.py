"""Where a source says a project's dependencies come from: the origin of each URL it states (a unit's `registries`,
the hosts the preparation reaches), the packages each one gives (`package_origins`), and the files that state them
which the snapshot does not hold."""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlsplit

from daodan.core import ecosystems, python_manifests

EVERY = "*"  # in `package_origins`, every package that no other key names
PYPI = "https://pypi.org"
LOCAL = "file:"  # in `package_origins`, a package taken from a path: no registry gives it
CRATES_INDEX = "https://github.com/rust-lang/crates.io-index"  # what Cargo calls crates.io, whatever protocol it uses
_PUBLIC: dict[str, set[str]] = {}
for _manager, _hosts in json.loads((Path(__file__).resolve().parents[2] / "data/package-managers.json").read_text(
        encoding="utf-8"))["managers"].items():
    _PUBLIC.setdefault(ecosystems.canonical(_manager), set()).update(_hosts)


def origin(url) -> str | None:
    """`scheme://host[:port]` of `url` without its credentials, a VCS URL's without its `git+`; None for none."""
    try:
        parts = urlsplit(str(url).strip())
        host, port = parts.hostname, parts.port
    except ValueError:
        return None
    prefix, _, transport = parts.scheme.partition("+")
    scheme = transport if prefix in {"git", "hg", "svn", "bzr"} and transport else parts.scheme
    if host and ":" in host:
        host = f"[{host}]"
    return f"{scheme}://{host}{f':{port}' if port is not None else ''}" if scheme and host else None


def public(ecosystem: str, url: str) -> bool:
    """Is `url` the public registry, the one whose package names the ecosystem's advisories speak of?"""
    parts = urlsplit(url)
    return (ecosystem == "crates" and url.rstrip("/") == CRATES_INDEX) or (
        parts.scheme == "https" and parts.port in (None, 443) and parts.hostname in _PUBLIC.get(ecosystem, ()))


def stated(ecosystem: str, pairs) -> dict:
    """The fields of a unit or a declaration for `pairs` of a package (or an npm scope `@name/`, `EVERY`, None where the
    source does not say) and the origin it comes from. Only what does not come from the public registry is named. Of two
    origins for one package the last is kept."""
    pairs = [(name, url) for name, url in pairs if url]
    named = {name: url for name, url in pairs if isinstance(name, str) and name and not public(ecosystem, url)}
    registries = sorted({url for _, url in pairs} - {LOCAL})
    return {**({"registries": registries} if registries else {}),
            **({"package_origins": dict(sorted(named.items()))} if named else {})}


def requirement(text) -> tuple[str, str | None] | None:
    """The package and the origin of the URL a requirement names, None for a requirement an index answers."""
    req = python_manifests.requirement(text)
    return (ecosystems.key("pypi", req.name),
            LOCAL if req.url.startswith("file:") else origin(req.url)) if req and req.url else None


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
