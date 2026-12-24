"""Mask secrets before text leaves the machine or reaches a model.

Daodan's Python engine loads a single offline catalog (daodan/data/secret-patterns.json). Findings identify
credentials by Daodan ID. Project configuration and disable comments cannot suppress a match.
The engine starts no subprocess and sends no credentials to a provider.

A rule can read only some files (its `path`: Terraform's, `nuget.config`, a `.json` key of Google Cloud), and the
engine tells by the name a text comes under. So a text of several files (a tool result, a batch) is not enough for
those: the source of such a file is checked under its own name as well (`read_by_name`).

The mask counts UTF-16 code units, as the JSON a text goes out in and Secretlint did.
"""
from __future__ import annotations

import functools
import hashlib
import json
import re
from configparser import ConfigParser
from pathlib import Path
from urllib.parse import urlsplit

from daodan.core.container import Gap
from daodan.secrets import catalog, engine

RULES = catalog.RULES  # the engine's rules, written by `daodan secrets build` from the register of `daodan.secrets`
VERSION = catalog.SCHEMA


class _Unavailable:
    """The rules that could not be loaded: each check is a `Gap`. The catalog is read once in this process, so a
    damaged one is not compiled again for every text (up to half a second each)."""

    def __init__(self, reason: str) -> None:
        self.reason = reason

    def findings(self, *_args, **_kwargs):
        raise Gap(f"Daodan's secret rules could not be loaded: {self.reason}", "run `daodan secrets build`")

    by_name = findings


@functools.cache
def _engine() -> engine.Engine | _Unavailable:
    """Daodan's engine with its rules (`RULES`), compiled once in this process, or why it could not be."""
    try:
        return catalog.scanner(RULES)
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as error:  # `engine.Refused` is a ValueError
        return _Unavailable(str(error))


CHUNK = 1 << 20  # characters encoded at a time to count a text's UTF-16 units, without a copy of all of it


def _units(text: str, offsets: set[int]) -> dict[int, int]:
    """Each character offset of `offsets` in `text` as an offset in UTF-16 code units, as `_mask` counts."""
    if text.isascii():  # one character, one unit: no copy of the text before each offset (benchmark rule 39)
        return {offset: offset for offset in offsets}
    found, units, last = {}, 0, 0
    for offset in sorted(offsets):
        units += len(text[last:offset].encode("utf-16-le", "surrogatepass")) // 2
        found[offset], last = units, offset
    return found


def _mask(text: str, ranges: list) -> str:
    """`text` with every unit of each range a `*`, line breaks kept. A text whose characters are each one unit is
    masked in its own characters: a UTF-16 copy of it and the copy's edit held five times a large text."""
    # Strict, as `_mask_units` encodes it: a lone surrogate raises, since no UTF-16 holds one.
    size = sum(len(text[at:at + CHUNK].encode("utf-16-le")) for at in range(0, len(text), CHUNK)) // 2
    if not ranges:
        return text
    if size != len(text):  # a character past U+FFFF takes two units
        return _mask_units(text, ranges)
    for start, end in ranges:
        if not (type(start) is int and type(end) is int and 0 <= start < end <= size):
            raise ValueError(f"range {start}..{end} is outside the text")
    pieces, last = [], 0
    for start, end in sorted(ranges):  # ranges that overlap: each character is masked once
        if end > last:
            start = max(start, last)
            pieces += (text[last:start], "\n".join("\r".join("*" * len(part) for part in line.split("\r"))
                                                   for line in text[start:end].split("\n")))
            last = end
    pieces.append(text[last:])
    return "".join(pieces)


def _mask_units(text: str, ranges: list) -> str:
    """`_mask` in UTF-16 code units, for a text with characters past U+FFFF."""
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


def _findings(body: str, name: str) -> list[engine.Finding]:
    """The engine's findings in `body`, also inside its UTF-16 and UTF-32 runs (`engine.wide_runs`). Read as UTF-8, as
    Daodan's readers read every file, such text puts U+0000 beside each ASCII character, and no rule reads through it:
    each run is scanned again without them, as TruffleHog's UTF-16 decoder keeps the characters whose other byte is zero
    (`pkg/decoders/utf16.go`, `utf16ToUTF8`), and each finding masks the characters it spans in `body`."""
    scanner = _engine()
    findings = scanner.findings(body, name)
    for start, end in engine.wide_runs(body):
        kept = [index for index in range(start, end) if body[index] != "\x00"]
        narrow = "".join(body[index] for index in kept)
        findings += [engine.Finding(found.rule, kept[found.start], kept[found.end - 1] + 1)
                     for found in scanner.findings(narrow, name)]
    return findings


def masked(text: str, name: str, *also: str, secrets: set[str] | None = None) -> dict:
    """`{text, found, kinds}`: the text with each secret the engine finds masked, how many ranges it masked, the
    rules that found them. Without the engine's rules, or on a text that cannot be read: `Gap`, and no text. A file
    known by other names too (`also`: a link and the file it names) is read under each, and what each finds is masked,
    so a rule that reads a file for its name (`read_by_name`) reads it under any of them. `secrets` receives each
    secret masked, as the text holds it, for a page that shows the text masked and must mask the same secret where
    another text quotes it (`review_html.render`); it is never recorded."""
    if not text.strip():
        return {"text": text, "found": 0, "kinds": []}
    bom = "\ufeff" if text.startswith("\ufeff") else ""  # not part of the text, as a reader of the file sees it
    body = text[len(bom):]
    try:
        names = []
        for each in (name, *also):
            if not any(_read_alike(each.replace("\\", "/"), kept) for kept in names):
                names.append(each.replace("\\", "/"))
        findings = [finding for each in names for finding in _findings(body, each)]
        units = _units(body, {offset for finding in findings for offset in (finding.start, finding.end)})
        text = bom + _mask(body, [(units[finding.start], units[finding.end]) for finding in findings])
        if secrets is not None:
            secrets.update(body[finding.start:finding.end] for finding in findings)
    except Gap:
        raise
    except Exception:  # noqa: BLE001 - any failure is a Gap: a caller that handles Gap never lets the text out
        # A scanner diagnostic can quote the source in a shared review.
        raise Gap(f"The secret check failed on {name}", "check the source encoding and match ranges") from None
    found, reach = 0, -1  # ranges that overlap are one secret: two rules, or a secret and the base64 that holds it
    for start, end in sorted((finding.start, finding.end) for finding in findings):
        found, reach = found + (start >= reach), max(reach, end)
    return {"text": text, "found": found, "kinds": sorted({finding.rule for finding in findings})}


# The last word of a variable's name that says its value is a credential, whole or as the end of a joined word
# (`PGPASSWORD`). Measured on the reference corpus in the ADR of 24 December 2026 on Kubernetes manifests.
CREDENTIAL_WORDS = ("password", "passwd", "passphrase", "secret", "token", "apikey")
CREDENTIAL_SHORT = {"pass", "pw", "pwd", "key", "pat", "dsn", "credential", "credentials"}
WORDS = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+")  # a variable's name, without its numbers: no grammar gives its words
# A setting inside a value (a JDBC address, `host=db password=...`, `-Dspring.datasource.password=...`): each driver has
# its own form, and none is said beside the value.
SETTING = re.compile(r"([\w.-]+)\s*=\s*([^;&\s]+)")


@functools.lru_cache(maxsize=4096)
def credential(name: str, value: str) -> bool:
    """Whether the value a project writes in clear for the variable `name` is left to the person. The engine knows the
    shape of a credential and leaves short words out, which a manifest often holds, so what `named_credential` reads
    counts too. A value that could not be checked is one."""
    if named_credential(name, value) or any(credential(*setting) for setting in SETTING.findall(value)):
        return True
    if not value or value.lower() in ConfigParser.BOOLEAN_STATES and not value.isdigit():
        return False
    try:
        return bool(masked(f"{name}={value}\n", ".env")["found"])
    except Gap:
        return True


def named_credential(name: str, value: str) -> bool:
    """Whether a name says that its value is a credential, the name of the setting or of one its value holds, or an
    address in it has a password: what the engine does not read."""
    if not value or value.lower() in ConfigParser.BOOLEAN_STATES and not value.isdigit():
        return False
    last = ([word.lower() for word in WORDS.findall(name)] or [""])[-1]
    if last in CREDENTIAL_SHORT or last.endswith(CREDENTIAL_WORDS):
        return True
    try:
        if urlsplit(value.removeprefix("jdbc:")).password:
            return True
    except ValueError:  # no address
        pass
    return any(named_credential(*setting) for setting in SETTING.findall(value))


def read_by_name(name: str) -> bool:
    """Whether a rule reads `name` for what it is called (`hashicorp-tf-password` reads `.tf`). The engine tells by
    the name a text is given under, so such a text is checked alone under its own: a batch and a tool result go
    under one name for several files."""
    return _engine().by_name(name.replace("\\", "/"))


def _read_alike(name: str, other: str) -> bool:
    """Whether the rules read a text the same under both names, so that one scan does for both. The engine reads a name
    through the rules that read a file for its name (`read_by_name`) and through the file name's ending (the checks of
    the rule `npm`): two names of one file name that no such rule reads, a path through `..` or a linked folder, are
    read alike."""
    return name == other or (name.rsplit("/", 1)[-1] == other.rsplit("/", 1)[-1]
                             and not read_by_name(name) and not read_by_name(other))


KEY_STORE = "private-key.pkcs12"  # the kind of a file `key_store` tells, beside the IDs of the engine's rules

# How a PKCS#12 store opens (RFC 7292, section 4, `PFX`): a SEQUENCE that holds version 3 and a ContentInfo of PKCS#7
# `data` or `signedData`, each length in DER or BER. Evaluated: Betterleaks's `pkcs12-file`, in the pinned catalogue,
# reads the path alone (no file is judged by its name, and Java writes PKCS#12 under any); Secretlint's `gcp` check of a
# `.p12` tells only Google's own stores, by their password `notasecret`; cryptography's `load_pkcs12` runs the key
# derivation with the iteration count the file itself gives before it says that a password is wrong, so a file could
# hold the review guard for minutes; its `asn1` module reads DER alone and is newer than the cryptography 43 that
# `pyproject.toml` takes.
_PKCS7 = bytes.fromhex("06092a864886f70d0107")
_OPENS = ((b"\x02\x01\x03",), (_PKCS7 + b"\x01", _PKCS7 + b"\x02"))  # what each of the two SEQUENCEs starts with


def key_store(data: bytes) -> bool:
    """Whether `data`, the bytes of a file, is a PKCS#12 key store (`.p12`, `.pfx`), told by how it opens and never by
    its name. Its private key is encrypted, often under a password the project states, so no rule reads it: the review
    guard and the review page withhold the whole of such a file. The compressed or encrypted parts of any other binary
    stay unread too, and nothing says so: `secrets-and-masking.md`, «Known secret holes»."""
    at = 0
    for starts in _OPENS:
        if data[at:at + 1] != b"\x30" or len(data) < at + 2 or data[at + 1] > 0x84:
            return False
        at += 2 + max(0, data[at + 1] - 0x80)  # a length above 0x7f says in how many bytes it goes on; 0x80, none
        if not data.startswith(starts, at):
            return False
        at += len(starts[0])
    return True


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


def _tool_parts(item, by_name: list[int], block_path: str | None = None):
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
                raw, serialize = _source_field(item)
                if block_path is not None:
                    checked = masked(raw, block_path)
                    if checked["found"]:
                        by_name.append(checked["found"])
                        raw = checked["text"]
                yield raw, serialize
                yield '"', ""
            else:
                path = item.get("path") if key == "blocks" and isinstance(child, (list, tuple)) else None
                yield from _tool_parts(child, by_name, path if isinstance(path, str) and read_by_name(path) else None)
        yield "}", "}"
    elif isinstance(item, (list, tuple)):
        yield "[\n", "["
        for index, child in enumerate(item):
            if index:
                yield "\n", ","
            if isinstance(child, str):
                yield child, json.dumps
            else:
                yield from _tool_parts(child, by_name, block_path)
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


def tool_result(value: dict) -> dict:
    """Check the whole local response once, and before that the source of each file a rule reads by its name under
    that name. Keep its JSON shape, or withhold it if redaction would change it."""
    try:
        by_name: list[int] = []
        parts = list(_tool_parts(value, by_name))
        source = "".join(raw for raw, _output in parts)
        checked = masked(source, "tool-output.txt")
        if not checked["found"]:
            if checked["text"] != source:
                raise ValueError("unexpected clean scan")
            if not by_name:
                return value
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


def mask_prompt(prompt: str, name: str | None = None) -> str:
    """Mask the prompt or raise `ValueError` if secret masking is unavailable. With `name`,
    `prompt` is the text of that project file, checked under it: a rule scoped to a path reads a text only so."""
    if name is not None:
        try:
            return masked(prompt, name)["text"]
        except Exception:  # noqa: BLE001 - a diagnostic can quote its input
            raise ValueError(UNAVAILABLE) from None
    scanned = tool_result({"prompt": prompt})
    if "prompt" not in scanned:
        raise ValueError(UNAVAILABLE)
    return scanned["prompt"]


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
