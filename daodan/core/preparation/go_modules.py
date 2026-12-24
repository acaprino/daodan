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

import base64
import hashlib
import http.client
import os
import tarfile
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PROXY = "https://proxy.golang.org"
NAME = "go-modules.tar"  # what the container is given, beside the helper's `go.mod` and `go.sum`


def _escaped(text: str) -> str:
    return "".join(f"!{letter.lower()}" if letter.isupper() else letter for letter in text)


def _entries(lock: str) -> list[tuple[str, str]]:
    out = []
    for module, version, digest in (line.split() for line in lock.splitlines() if line.strip()):
        bare = version.removesuffix("/go.mod")
        out.append((f"{_escaped(module)}/@v/{_escaped(bare)}.{'zip' if bare == version else 'mod'}", digest))
    return out


def files(lock: str) -> list[str]:
    """The files `go.sum` names, as paths of the module proxy: a `.mod` for a `/go.mod` line, a `.zip` for the other."""
    return [relative for relative, _digest in _entries(lock)]


def verify_h1(path: Path, digest: str) -> None:
    """Verify a real 32-byte Go `h1:` dirhash (`sumdb/dirhash.Hash1`) on a downloaded `.mod` or `.zip` file."""
    if not digest.startswith("h1:"):
        return
    try:
        expected = base64.b64decode(digest[3:], validate=True)
    except ValueError:
        return
    if len(expected) != 32:
        return
    if path.suffix == ".mod":
        summary = f"{hashlib.sha256(path.read_bytes()).hexdigest()}  go.mod\n".encode("utf-8")
    else:
        with zipfile.ZipFile(path) as zf:
            lines = []
            for name in sorted(zf.namelist()):
                if name.endswith("/"):
                    continue
                lines.append(f"{hashlib.sha256(zf.read(name)).hexdigest()}  {name}\n")
        summary = "".join(lines).encode("utf-8")
    actual = "h1:" + base64.b64encode(hashlib.sha256(summary).digest()).decode("ascii")
    if actual != digest:
        raise ValueError(f"go.sum checksum mismatch for {path.name}: expected {digest}, got {actual}")


def _valid_cached_tar(target: Path, wanted: list[str]) -> bool:
    if not target.is_file():
        return False
    try:
        with tarfile.open(target, "r") as bundle:
            return set(wanted).issubset(bundle.getnames())
    except (OSError, tarfile.TarError):
        return False


def archive(lock: Path) -> Path:
    """One tar of the files `lock` (a `go.sum`) names, in the proxy's layout, made once in the shared directory.
    A Gap when a file cannot be downloaded or fails its `go.sum` `h1:` digest."""
    from daodan.core import container
    from daodan.core.engine_tools import download, shared_engine_dir
    text = lock.read_text(encoding="utf-8")
    entries = _entries(text)
    wanted = [relative for relative, _ in entries]
    home = shared_engine_dir("preparation") / f"go-modules-{hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]}"
    target = home / NAME
    if _valid_cached_tar(target, wanted):
        return target
    if target.is_file():
        target.unlink(missing_ok=True)
    home.mkdir(parents=True, exist_ok=True)
    try:  # a folder of its own: another process may make the same archive at once
        with tempfile.TemporaryDirectory(prefix=".modules-", dir=home) as scratch:
            def _fetch(item: tuple[str, str]) -> None:
                relative, digest = item
                dest = Path(scratch) / relative
                download(f"{PROXY}/{relative}", dest)
                verify_h1(dest, digest)

            with ThreadPoolExecutor(8) as pool:
                list(pool.map(_fetch, entries))
            with tarfile.open(Path(scratch) / NAME, "w") as bundle:
                for relative in wanted:
                    bundle.add(Path(scratch) / relative, arcname=relative)
            os.replace(Path(scratch) / NAME, target)
    except (OSError, ValueError, zipfile.BadZipFile, http.client.HTTPException) as error:
        raise container.Gap(f"the Go modules of Daodan's helper could not be downloaded from {PROXY}: {error}",
                            "check the network") from error
    return target
