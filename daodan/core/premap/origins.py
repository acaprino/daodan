"""Where a source says a project's dependencies come from: the origin of each URL it states (a unit's `registries`,
the hosts the preparation reaches), and the files that state them which the snapshot does not hold."""
from __future__ import annotations

from pathlib import Path
from urllib.parse import urlsplit

from daodan.core import python_manifests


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


def requirement(text) -> str | None:
    """The origin of the URL a requirement names, None for a requirement an index answers."""
    req = python_manifests.requirement(text)
    return origin(req.url) if req and req.url else None


def disk_text(context, rel: str) -> str | None:
    """`rel`'s text, a file the snapshot does not hold (`yarn.lock`, `nuget.config`), read from disk in a folder the
    snapshot holds; None when there is no such file."""
    from daodan.core import confinement
    folder = rel.rsplit("/", 1)[0] if "/" in rel else "."
    path = Path(context.root) / rel
    if folder not in context.inventory.directories or not path.is_file():
        return None
    confinement.reject_link_chain(path)
    return path.read_text(encoding="utf-8", errors="replace")
