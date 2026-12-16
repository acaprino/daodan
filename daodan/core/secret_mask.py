"""The secrets in a text that leaves this machine or goes to a model, found by Daodan's engine and masked.

Daodan's engine (`daodan.secrets.engine`, in this process) runs the rules of `daodan/data/secret-patterns.json`:
Secretlint's built-in rules, the recommended preset and the canary rules, read from Secretlint's source with their
checks ported (`daodan.secrets.secretlint`), and the rules of Betterleaks, Kingfisher and Titus but those a harm
measured in `benchmarks/secret-detection` keeps out. Nothing of the project is read but the text, and no program
starts: Secretlint's executable masked until 16 December 2026 (the owner's decision), when its rules moved into the
engine. A project's comments cannot turn a rule off: the engine reads no `secretlint-disable`.

A rule can read only some files (its `path`: Terraform's, `nuget.config`, a `.json` key of Google Cloud), and the
engine tells by the name a text comes under. So a text of several files (a tool result, a batch) is not enough for
those: the source of such a file is checked under its own name as well (`read_by_name`).

The mask counts UTF-16 code units, as the JSON a text goes out in and Secretlint did.
"""
from __future__ import annotations

import functools
import hashlib
import json
from pathlib import Path

from daodan.core.container import Gap
from daodan.secrets import engine, patterns

RULES = patterns.RULES  # the engine's rules, written by `daodan secrets build` from the register of `daodan.secrets`
VERSION = f"Secretlint {patterns.SOURCES['secretlint']['version']}"  # whose rules lead the engine's


@functools.cache
def _engine() -> engine.Engine:
    """Daodan's engine with its rules (`RULES`), compiled once in this process (0.3 s for 818 rules)."""
    try:
        return engine.Engine(patterns.rules(RULES))
    except (OSError, ValueError, KeyError, TypeError) as error:  # `engine.Refused` is a ValueError
        raise Gap(f"Daodan's secret rules could not be loaded: {error}", "run `daodan secrets build`") from error


def _units(text: str, offsets: set[int]) -> dict[int, int]:
    """Each character offset of `offsets` in `text` as an offset in UTF-16 code units, as `_mask` counts."""
    found, units, last = {}, 0, 0
    for offset in sorted(offsets):
        units += len(text[last:offset].encode("utf-16-le", "surrogatepass")) // 2
        found[offset], last = units, offset
    return found


def _mask(text: str, ranges: list) -> str:
    """`text` with every unit of each range a `*`, line breaks kept."""
    original = text.encode("utf-16-le")
    units = bytearray(original)
    for start, end in ranges:
        if not (type(start) is int and type(end) is int and 0 <= start < end <= len(units) // 2):
            raise ValueError(f"range {start}..{end} is outside the text")
        if any(0xdc <= original[2 * edge + 1] <= 0xdf for edge in (start, end) if 2 * edge < len(units)):
            raise ValueError("range splits a UTF-16 surrogate pair")
        for unit in range(start, end):
            if units[2 * unit:2 * unit + 2] not in (b"\n\x00", b"\r\x00"):
                units[2 * unit:2 * unit + 2] = b"*\x00"
    return units.decode("utf-16-le")


def masked(text: str, name: str) -> dict:
    """`{text, found, kinds}`: the text with each secret the engine finds masked, how many ranges it masked, the
    rules that found them. Without the engine's rules, or on a text that cannot be read: `Gap`, and no text."""
    if not text.strip():
        return {"text": text, "found": 0, "kinds": []}
    bom = "\ufeff" if text.startswith("\ufeff") else ""  # not part of the text, as a reader of the file sees it
    body = text[len(bom):]
    try:
        findings = _engine().findings(body, name.replace("\\", "/"))
        units = _units(body, {offset for finding in findings for offset in (finding.start, finding.end)})
        text = bom + _mask(body, [(units[finding.start], units[finding.end]) for finding in findings])
    except (UnicodeError, ValueError) as error:
        raise Gap(f"The secret check failed on {name}: {error}", "check the source encoding") from error
    found = len({(finding.start, finding.end) for finding in findings})  # two rules on one secret: one secret
    return {"text": text, "found": found, "kinds": sorted({finding.rule for finding in findings})}


def read_by_name(name: str) -> bool:
    """Whether a rule reads `name` for what it is called (`hashicorp-tf-password` reads `.tf`). The engine tells by
    the name a text is given under, so such a text is checked alone under its own: a batch and a tool result go
    under one name for several files."""
    return _engine().by_name(name.replace("\\", "/"))


UNAVAILABLE = "Project content withheld: the secret check could not verify the response."


def _source_field(block):
    """Strip only source_reader's verified display prefixes. Restore them after scanning the actual lines."""
    start, end = block["start"], block["end"]
    lines = block["source"].split("\n")
    if (type(start) is not int or type(end) is not int or start < 1 or end < start
            or len(lines) != end - start + 2 or lines[-1] != ""):
        raise ValueError("invalid numbered source block")
    raw = []
    for number, line in enumerate(lines[:-1], start):
        prefix = f"{number}: "
        if not line.startswith(prefix):
            raise ValueError("invalid source line number")
        raw.append(line[len(prefix):])

    def serialize(text):
        return json.dumps("".join(f"{number}: {line}\n" for number, line in enumerate(text.split("\n")[:-1], start)))

    return "\n".join(raw) + "\n", serialize


def _tool_parts(item):
    """Pairs of scanner text and its JSON output. Only string contents have an editable serializer.

    json.dumps alone escapes newlines and quotes inside source. Give the text scanner decoded values,
    keeping key/value punctuation and consecutive lines, and let json.dumps quote the result for output.
    """
    if isinstance(item, dict):
        yield "{", "{"
        for index, (key, child) in enumerate(item.items()):
            name = key
            if not isinstance(key, str):
                if key is not None and not isinstance(key, (int, float)):
                    raise ValueError("invalid JSON key")
                name = json.dumps(key, allow_nan=False)
                if name in item:
                    raise ValueError("ambiguous JSON key")
            if index:
                yield ",\n", ","
            yield '"', '"'
            yield name, json.dumps(name)[1:-1]
            yield '": ', '": '
            if key == "source" and "start" in item and "end" in item and isinstance(child, str):
                yield '"\n', ""
                yield _source_field(item)
                yield '"', ""
            else:
                yield from _tool_parts(child)
        yield "}", "}"
    elif isinstance(item, (list, tuple)):
        yield "[\n", "["
        for index, child in enumerate(item):
            if index:
                yield "\n", ","
            if isinstance(child, str):
                yield child, json.dumps
            else:
                yield from _tool_parts(child)
        yield "\n]", "]"
    elif isinstance(item, str):
        yield '"\n' if "\n" in item else '"', ""
        yield item, json.dumps
        yield '\n"' if "\n" in item else '"', ""
    else:
        literal = json.dumps(item, allow_nan=False)
        yield literal, literal


def scan_env(data: bytes, name: str) -> bool:
    """Scan one complete environment file before any selection, parsing or display."""
    try:
        return bool(masked(data.decode("utf-8"), name)["found"])
    except (Gap, UnicodeError, OSError):
        # A scanner diagnostic may quote its input.
        raise Gap(f"The secret check could not read {name}", "Check its UTF-8 encoding.") from None


def read_env(root: Path, rel: str) -> tuple[bytes, bool]:
    """Return the checked bytes and detection flag. A suspect example cannot supply defaults."""
    from daodan import secrets
    from daodan.core import confinement, source_files

    read = confinement.read_source(root.absolute(), root / rel, source_files.MAX_PARSE_BYTES)
    if read is None:
        raise Gap(f"The secret check could not read all of {rel}", "The environment file exceeds the source size limit.")
    data = read[1]
    flagged = scan_env(data, rel)
    if flagged and secrets.is_env_example(rel):
        raise Gap(f"The secret check found a secret in {rel}", "Remove the secret before using this example.")
    return data, flagged


def example_text(root: Path, rel: str, expected: str | None = None) -> str | None:
    """Only a clean example may be offered automatically or read by a delegated command task."""
    from daodan import secrets

    if not secrets.is_env_example(rel):
        return None
    try:
        data, _ = read_env(root, rel)
    except (Gap, OSError, ValueError):
        return None
    if expected is not None and hashlib.sha256(data).hexdigest() != expected:
        return None
    return data.decode("utf-8-sig")


def _sources_by_name(item, found: list):
    """`item` with the numbered source blocks of each file a rule reads by its name (a `path` beside its `blocks`)
    checked under that name, and how many secrets that found added to `found`."""
    if isinstance(item, (list, tuple)):
        return [_sources_by_name(child, found) for child in item]
    if not isinstance(item, dict):
        return item
    path, blocks = item.get("path"), item.get("blocks")
    if not (isinstance(path, str) and isinstance(blocks, list) and read_by_name(path)):
        return {key: _sources_by_name(child, found) for key, child in item.items()}
    checked_blocks = []
    for block in blocks:
        if isinstance(block, dict) and isinstance(block.get("source"), str) and "start" in block and "end" in block:
            raw, serialize = _source_field(block)
            checked = masked(raw, path)
            if checked["found"]:
                found.append(checked["found"])
                block = {**block, "source": json.loads(serialize(checked["text"]))}
        checked_blocks.append(block)
    return {**item, "blocks": checked_blocks}


def tool_result(value: dict) -> dict:
    """Check the whole local response once, and before that the source of each file a rule reads by its name under
    that name. Keep its JSON shape, or withhold it if redaction would change it."""
    try:
        by_name: list[int] = []
        named = _sources_by_name(value, by_name)
        if by_name:
            value = named
        parts = list(_tool_parts(value))
        source = "".join(raw for raw, _output in parts)
        checked = masked(source, "tool-output.txt")
        if not checked["found"]:
            if checked["text"] != source or (by_name and "masked_secrets" in value):
                raise ValueError("unexpected clean scan")
            return {**value, "masked_secrets": sum(by_name)} if by_name else value
        encoded = checked["text"].encode("utf-16-le")
        offset, redactions = 0, {}
        for raw, output in parts:
            raw_u16 = raw.encode("utf-16-le")
            end = offset + len(raw_u16)
            masked_u16 = encoded[offset:end]
            if masked_u16 != raw_u16:
                replacement = masked_u16.decode("utf-16-le")
                if not callable(output) or replacement != redactions.setdefault(raw, replacement):
                    raise ValueError("ambiguous redaction")
            offset = end
        if offset != len(encoded) or "masked_secrets" in value:
            raise ValueError("invalid masked response")
        wire = []
        for raw, output in parts:
            if callable(output):
                wire.append(output(redactions.get(raw, raw)))
            elif raw in redactions:
                raise ValueError("a protected JSON token also contains a redacted value")
            else:
                wire.append(output)
        return {**json.loads("".join(wire)), "masked_secrets": checked["found"] + sum(by_name)}
    except Exception:
        # A diagnostic can quote its input.
        return {"status": "withheld", "error": UNAVAILABLE}


def scan_texts(items: list[tuple[str, str]]) -> dict[str, list[str]]:
    """`{label: kinds}` for the named texts that hold secrets, each checked alone under its own name (the engine runs
    in this process, so a batch saves nothing). Propagates `Gap` if the engine's rules cannot be loaded."""
    hits: dict[str, list[str]] = {}
    for label, raw in items:
        if raw.strip():
            checked = masked(raw, label)
            if checked["found"]:
                hits[label] = checked["kinds"]
    return hits
