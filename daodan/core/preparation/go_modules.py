"""The Go modules of a helper of Daodan's own: Daodan downloads them and carries them into the container.

A helper Daodan builds in the container with its own Go (`daodan-dockerfile`) keeps Go's lock beside its source:
`go.mod` and `go.sum`, as `go mod tidy` writes them. What is Daodan's the container never downloads (the owner's
rule of 28 November 2026): `archive` fetches on the host, once, every file `go.sum` names from Go's module proxy
(the GOPROXY protocol: `<module>/@v/<version>.mod` and `.zip`, a capital written `!` and its small letter) and packs
them, in that layout, in one tar of the shared directory. The container unpacks it and builds with
`GOPROXY=file://…` and no network; Go itself checks every file against `go.sum`.

`go.sum` is read here by its lines (`module version[/go.mod] hash`, fields parted by blanks: no grammar to parse).
Evaluated: `go mod download`, Go's own reader of the lock, needs a Go on the host, and Daodan carries Go for its
Linux container alone.
"""
from __future__ import annotations

import hashlib
import http.client
import os
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PROXY = "https://proxy.golang.org"
NAME = "go-modules.tar"  # what the container is given, beside the helper's `go.mod` and `go.sum`


def _escaped(text: str) -> str:
    return "".join(f"!{letter.lower()}" if letter.isupper() else letter for letter in text)


def files(lock: str) -> list[str]:
    """The files `go.sum` names, as paths of the module proxy: a `.mod` for a `/go.mod` line, a `.zip` for the other."""
    out = []
    for module, version, _digest in (line.split() for line in lock.splitlines() if line.strip()):
        bare = version.removesuffix("/go.mod")
        out.append(f"{_escaped(module)}/@v/{_escaped(bare)}.{'zip' if bare == version else 'mod'}")
    return out


def archive(lock: Path) -> Path:
    """One tar of the files `lock` (a `go.sum`) names, in the proxy's layout, made once in the shared directory.
    A Gap when a file cannot be downloaded: each has three attempts (`engine_tools.download`)."""
    from daodan.core import container
    from daodan.core.engine_tools import download, shared_engine_dir
    text = lock.read_text(encoding="utf-8")
    home = shared_engine_dir("preparation") / f"go-modules-{hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]}"
    target = home / NAME
    if target.is_file():
        return target
    wanted = files(text)
    home.mkdir(parents=True, exist_ok=True)
    try:  # a folder of its own: another process may make the same archive at once
        with tempfile.TemporaryDirectory(prefix=".modules-", dir=home) as scratch:
            with ThreadPoolExecutor(8) as pool:
                list(pool.map(lambda relative: download(f"{PROXY}/{relative}", Path(scratch) / relative), wanted))
            with tarfile.open(Path(scratch) / NAME, "w") as bundle:
                for relative in wanted:
                    bundle.add(Path(scratch) / relative, arcname=relative)
            os.replace(Path(scratch) / NAME, target)
    except (OSError, ValueError, http.client.HTTPException) as error:
        raise container.Gap(f"the Go modules of Daodan's helper could not be downloaded from {PROXY}: {error}",
                            "check the network") from error
    return target
