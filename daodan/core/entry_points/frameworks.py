"""The helpers the framework sources of `FRAMEWORK_SOURCES` and `TEMPLATE_SOURCES` share; no framework in it."""
from __future__ import annotations

import json
from pathlib import PurePosixPath

from daodan.core.analysis_services import quoted


def folders(context, names) -> list[str]:
    """The folders whose `package.json` declares any of `names` in `dependencies` or `devDependencies`, in the inventory's order;
    one that is not valid JSON, or not an object, is skipped: `npm-files` reports it."""
    found = []
    for rel in context.inventory.files:
        if PurePosixPath(rel).name != "package.json":
            continue
        try:
            manifest = json.loads(context.inventory.text(rel))
        except ValueError:
            continue
        if isinstance(manifest, dict) and any(isinstance(manifest.get(section), dict) and name in manifest[section]
                                              for section in ("dependencies", "devDependencies") for name in names):
            found.append(PurePosixPath(rel).parent.as_posix())
    return found


def nearest_first(folders: list[str]) -> list[str]:
    """The deepest first, the root last."""
    return sorted(folders, key=lambda folder: (folder == ".", -len(folder), folder))


def folder_of(folders: list[str], file: str) -> str | None:
    """The first of `folders` that holds `file` (the nearest, when they are `nearest_first`)."""
    return next((folder for folder in folders if folder == "." or file.startswith(folder + "/")), None)


def excerpt(result: dict) -> str:
    """What the tool said: both ends when it is long, the cause is first in React Router's and the stack after it, and Remix
    writes its warnings first."""
    text = quoted(result["stderr"] or result["stdout"])
    return text if len(text) <= 600 else f"{text[:300]} [...] {text[-300:]}"


def memory_gb(result: dict, least: int) -> str:
    """The GB of memory the run of `result` had (`container.run_commands`), `least` (the tool's own, in GB) where it does
    not say."""
    return f"{(result.get('memory') or least * 2**30) / 2**30:g}"


def stopped(result: dict, script: str, seconds: str, least: int) -> str:
    """Why a source's script did not give its answer, in the words of the tool: the cause it wrote, or the limit that ended it."""
    if result["returncode"] == 124:  # `timeout` ended the command
        return f"{script} did not end in {seconds} seconds"
    if result["returncode"] == 137:  # `timeout` had to kill it, or the memory of the run did: the signal does not say which
        return f"{script} was killed (exit 137): it did not end in {seconds} seconds, or it ran out of memory ({memory_gb(result, least)} GB)"
    return f"{script} exited with {result['returncode']}: {excerpt(result)}"


def column_bytes(line: str, units: int) -> int:
    """The column in bytes, as the snapshot writes it, of a column the compiler gives in UTF-16 code units."""
    seen = 0
    for index, char in enumerate(line):
        if seen >= units:
            return len(line[:index].encode("utf-8"))
        seen += 2 if ord(char) > 0xFFFF else 1
    return len(line.encode("utf-8"))
