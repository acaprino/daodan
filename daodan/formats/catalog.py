"""Write what Linguist calls the files Daodan accepts, from Linguist's own `languages.yml`. A development tool.

The source is the `github-linguist` gem at a fixed version, checked by sha256 and read as an archive: nothing of it
is installed or run. The catalogue (`data/linguist-catalog.json`) holds, for each extension and file name of
Daodan's register of file formats (`data/file-formats.json`) and for no other, the names of the Linguist languages
that list it; an empty list is a format Linguist does not know. It names no language of Daodan's: the register joins
the two (`languages[*].linguist`), and `check` says where they disagree. An extension is compared in lower case, as
the snapshot reads a suffix. For the files Daodan does not read it holds the rest of Linguist's extensions and file
names (`unread_extensions`, `unread_filenames`) and the `type` of every language (`types`), so a file nothing reads
still has a name and a type. From the same gem, `vendor.yml` and `documentation.yml`: the expressions Linguist
matches a path against to call a file vendored or documentation (`vendor`, `documentation`), which `list_files` reads.

    daodan formats build [--gem FILE]     # FILE: the gem already fetched; else it is downloaded
    daodan formats check
    daodan formats scanner [--catalogue FILE] [--check]   # the files Stack Analyzer names (`scanner.py`)
"""
from __future__ import annotations

import argparse
from collections.abc import Callable, Iterable
import hashlib
import http.client
import io
import json
import os
from pathlib import Path
import re
import sys
import tarfile
import tempfile
import time
import urllib.parse
import urllib.request

from . import register

SCHEMA = "daodan/linguist-catalog/v1"
PATH = register.DATA_DIR / "linguist-catalog.json"
PACKAGE, VERSION = "github-linguist", "9.7.0"
URL = f"https://rubygems.org/downloads/{PACKAGE}-{VERSION}.gem"
SHA256 = "39a5e077e946029ef0ddbdc1344a53802455f4920f8c758d2a6b114d963d7734"
MEMBER = "lib/linguist/languages.yml"
PATHS = {"vendor": "lib/linguist/vendor.yml", "documentation": "lib/linguist/documentation.yml"}  # lists of expressions
TABLES = ("extensions", "filenames", "unread_extensions", "unread_filenames", "types")
KINDS = ("SOURCES", "DOCUMENTS", "PRESENTATION", "STACK_SOURCES")  # the register's lists of extensions
USER_AGENT = "daodan"
MAX_GEM_BYTES = 64 * 1024 * 1024  # upper bound on the downloaded gem archive before hashing
_CHUNK_BYTES = 1024 * 1024


class _HttpsOnlyRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Reject redirects that downgrade out of HTTPS."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urllib.parse.urlparse(newurl).scheme != "https":
            raise ValueError(f"refusing non-https redirect to {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _download(url: str, target: Path, *, sha256: str, max_bytes: int = MAX_GEM_BYTES) -> Path:
    """Download an HTTPS archive into `target` through a temp file, streaming with a byte cap, retries, and SHA-256 check."""
    if urllib.parse.urlparse(url).scheme != "https":
        raise ValueError(f"refusing non-https url: {url}")
    target.parent.mkdir(parents=True, exist_ok=True)
    opener = urllib.request.build_opener(_HttpsOnlyRedirectHandler)
    last: Exception | None = None
    for attempt in range(3):
        descriptor, name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".partial", dir=target.parent)
        os.close(descriptor)
        partial = Path(name)
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            digest = hashlib.sha256()
            written = 0
            with opener.open(request, timeout=60) as response, partial.open("wb") as handle:
                for chunk in iter(lambda: response.read(_CHUNK_BYTES), b""):
                    written += len(chunk)
                    if written > max_bytes:
                        raise ValueError(f"{url}: response exceeds {max_bytes} bytes")
                    digest.update(chunk)
                    handle.write(chunk)
            if digest.hexdigest() != sha256:
                raise ValueError(f"sha256 mismatch downloading {url}")
            os.replace(partial, target)
            return target
        except ValueError:
            partial.unlink(missing_ok=True)
            raise
        except (OSError, http.client.HTTPException) as error:
            last = error
            partial.unlink(missing_ok=True)
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
    assert last is not None
    raise last


def _extract_bytes(archive: tarfile.TarFile, member: str) -> bytes:
    try:
        stream = archive.extractfile(member)
    except KeyError as error:
        raise ValueError(f"{member}: missing from archive") from error
    if stream is None:
        raise ValueError(f"{member}: not a regular file in archive")
    with stream:
        return stream.read()


def _write_atomic(target: Path, content: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent)
    os.close(descriptor)
    temp = Path(name)
    try:
        temp.write_text(content, encoding="utf-8", newline="\n")
        os.replace(temp, target)
    except BaseException:
        temp.unlink(missing_ok=True)
        raise


def linguist_data(gem: Path) -> tuple[dict, dict]:
    """`languages.yml` of a Linguist gem and its path expressions (`PATHS`), read from the archive without unpacking
    it."""
    import yaml
    raw = gem.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError(f"{gem.name} is not {PACKAGE} {VERSION}: its sha256 differs")
    with tarfile.open(fileobj=io.BytesIO(raw)) as outer:
        data = _extract_bytes(outer, "data.tar.gz")
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as inner:
        languages = yaml.safe_load(_extract_bytes(inner, MEMBER))
        if not isinstance(languages, dict):
            raise ValueError(f"{MEMBER}: expected mapping, got {type(languages).__name__}")
        paths: dict[str, list] = {}
        for name, member in PATHS.items():
            loaded = yaml.safe_load(_extract_bytes(inner, member))
            if not isinstance(loaded, list):
                raise ValueError(f"{member}: expected list, got {type(loaded).__name__}")
            paths[name] = loaded
        return languages, paths


def accepted() -> tuple[set[str], set[str]]:
    """The extensions and the file names of Daodan's register."""
    return {extension for kind in KINDS for extension in getattr(register, kind)}, set(register.MANIFESTS)


def catalog(languages: dict, paths: dict) -> dict:
    """The catalogue of Daodan's accepted formats, from Linguist's languages, then the rest of Linguist's formats, the
    type of every language and Linguist's path expressions (`paths`, by `PATHS`)."""
    extensions, filenames = ({name: set() for name in names} for names in accepted())
    unread_extensions, unread_filenames = {}, {}
    for language, entry in languages.items():
        for extension in entry.get("extensions") or ():
            where = extensions if extension.lower() in extensions else unread_extensions
            where.setdefault(extension.lower(), set()).add(language)
        for filename in entry.get("filenames") or ():
            where = filenames if filename in filenames else unread_filenames
            where.setdefault(filename, set()).add(language)
    return {"schema": SCHEMA, "source": {"package": PACKAGE, "version": VERSION, "url": URL, "sha256": SHA256,
                                         "file": MEMBER},
            "extensions": {name: sorted(found) for name, found in sorted(extensions.items())},
            "filenames": {name: sorted(found) for name, found in sorted(filenames.items())},
            "unread_extensions": {name: sorted(found) for name, found in sorted(unread_extensions.items())},
            "unread_filenames": {name: sorted(found) for name, found in sorted(unread_filenames.items())},
            "types": {name: entry.get("type") for name, entry in sorted(languages.items())},
            **{name: list(paths.get(name) or ()) for name in PATHS}}


def text(value: dict) -> str:
    """The catalogue as it is written: one format per line."""
    def table(rows: dict) -> str:
        return "{\n" + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}"
                                  for k, v in rows.items()) + "\n }"
    def rows(items: list) -> str:
        return "[\n" + ",\n".join(f"  {json.dumps(item, ensure_ascii=False)}" for item in items) + "\n ]"
    return ("{\n" + f' "schema": {json.dumps(value["schema"])},\n "source": {json.dumps(value["source"])},\n'
            + ",\n".join([*(f' "{name}": {table(value[name])}' for name in TABLES),
                           *(f' "{name}": {rows(value[name])}' for name in PATHS)]) + "\n}\n")


def check(value: object | None = None, *, supported: Iterable[str] | None = None) -> list[str]:
    """What breaks the rules of register, catalogue and language rules, one line each; empty when they hold."""
    from . import detection

    if value is None:
        value = json.loads(PATH.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("schema") != SCHEMA:
        return [f"{PATH.name}: schema is not {SCHEMA}"]
    problems = []
    if (value.get("source") or {}).get("version") != VERSION:
        problems.append(f"{PATH.name}: not written from {PACKAGE} {VERSION}; run `daodan formats build`")
    kinds = [kind for kind in KINDS for _ in getattr(register, kind)]
    listed = [extension for kind in KINDS for extension in getattr(register, kind)]
    for extension in sorted({e for e in listed if listed.count(e) > 1}):
        problems.append(f"{extension}: in more than one list of the register ("
                        + ", ".join(k for k, e in zip(kinds, listed) if e == extension) + ")")
    for extension in sorted(e for e in listed if e != e.lower() or not e.startswith(".")):
        problems.append(f"{extension}: an extension is written in lower case, with its dot")
    for name, wanted, found in zip(("extensions", "filenames"), accepted(),
                                   (value.get("extensions"), value.get("filenames"))):
        found = found if isinstance(found, dict) else {}
        for key in sorted(wanted ^ set(found)):
            problems.append(f"{name}: {key} is in the {'register' if key in wanted else 'catalogue'} only; "
                            "run `daodan formats build`")
    types = value.get("types") if isinstance(value.get("types"), dict) else {}
    for name in TABLES[:4]:
        rows = value.get(name) if isinstance(value.get(name), dict) else {}
        for key, names in sorted(rows.items()):
            for language in names:
                if language not in types:
                    problems.append(f"{name}: {key} names {language}, which has no type in `types`")
    for name in PATHS:  # Linguist's expressions are Onigmo's; each is read with `re`, so each must compile there
        expressions = value.get(name)
        if not isinstance(expressions, list) or not expressions:
            problems.append(f"{name}: no expressions; run `daodan formats build`")
            continue
        for expression in expressions:
            try:
                re.compile(expression)
            except (re.error, TypeError) as error:
                problems.append(f"{name}: {expression!r} does not compile with `re` ({error})")
    for name in ("extensions", "filenames"):
        for key in sorted(set(value.get(name) or ()) & set(value.get("unread_" + name) or ())):
            problems.append(f"unread_{name}: {key} is also in {name}")
    if supported is not None:
        wanted_langs = set(supported)
        if set(register.LINGUIST_NAMES) != wanted_langs:
            problems.append("languages: the register and supported languages differ on "
                            + ", ".join(sorted(set(register.LINGUIST_NAMES) ^ wanted_langs)))
    for extension, language in register.SOURCES.items():
        names = (value.get("extensions") or {}).get(extension) or []
        if names and not set(names) & set(register.LINGUIST_NAMES[language]):
            problems.append(f"{extension}: read as {language}, which the register does not join to any of "
                            f"Linguist's names for it ({', '.join(names)})")
    return problems + detection.problems(catalogue=value.get("extensions"))


def main(argv: list[str] | None = None, *, supported: Iterable[str] | None = None,
         prog: str = "python -m daodan.formats", rules: Callable[[], dict] | None = None) -> int:
    """`rules` gives the catalogue of the Stack Analyzer release when `scanner` is not handed its file."""
    from . import scanner as stack

    parser = argparse.ArgumentParser(prog=prog, description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="Rebuild data/linguist-catalog.json from the pinned github-linguist gem")
    build.add_argument("--gem", type=Path, help="Local github-linguist .gem archive (verified by sha256)")
    commands.add_parser("check", help="Check consistency of file-formats.json, linguist-catalog.json and language rules")
    scanner = commands.add_parser("scanner", help="Rewrite data/stack-analyzer-files.json from Stack Analyzer's catalogue")
    scanner.add_argument("--catalogue", type=Path, help="The file the release wrote with `--inventory`")
    scanner.add_argument("--check", action="store_true", help="Compare the data with the catalogue and write nothing")
    args = parser.parse_args(argv)
    if args.command == "scanner":
        if args.catalogue is None and rules is None:
            parser.error("scanner needs --catalogue FILE, the file the release wrote with `--inventory`")
        try:
            catalogue = json.loads(args.catalogue.read_text(encoding="utf-8")) if args.catalogue else rules()
            selectors = stack.selectors(catalogue)
            if args.check:
                problems = stack.check(rules=selectors)
            else:
                data = stack.names(selectors)
                problems = stack.check(data)
                if not problems:
                    _write_atomic(stack.PATH, stack.text(data))
        except (OSError, ValueError) as error:  # an unreadable file, a catalogue that is not one, no release to ask
            problems = [f"{stack.PATH.name}: {error}"]
        print("\n".join(problems) or f"{stack.PATH.name}: holds", file=sys.stderr if problems else sys.stdout)
        return 1 if problems else 0
    if args.command == "build":
        with tempfile.TemporaryDirectory() as folder:
            gem = args.gem if args.gem is not None else _download(URL, Path(folder) / "linguist.gem", sha256=SHA256)
            _write_atomic(PATH, text(catalog(*linguist_data(gem))))
        from . import detection
        detection.clear_catalogue_cache()
    problems = check(supported=supported) + stack.check()
    print("\n".join(problems) or f"{PATH.name}: holds", file=sys.stderr if problems else sys.stdout)
    return 1 if problems else 0
