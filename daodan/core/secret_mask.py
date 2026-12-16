"""The secrets in a text that leaves this machine or goes to a model, found by Secretlint and Daodan's engine, and masked.

A project's configuration is the project's code. Each of these loads it when the pinned executable (measured with 14.0.1) is
started the naive way, in the project or with the variable set (measured on Linux x64, 20 November 2026,
`test_the_real_secretlint_loads_nothing_of_the_project`):
- the project's `.secretlintrc.js`, found from the working directory up to the root, is run;
- the project's `.secretlintrc.json` that names a rule imports that rule's module from the project's `node_modules`;
- the project's `bunfig.toml`, read by Bun from the working directory, runs the scripts it preloads;
- `BUN_OPTIONS=--preload <script>` runs that script;
- `NODE_PATH` leads a configuration's rule id to a module in the project's `node_modules`.
So it runs in its own folder, outside every project, with Daodan's configuration named (`--secretlintrc`,
`daodan/data/secretlintrc.json`, written from `daodan.secrets.patterns`: only built-in rules, the recommended preset
and the canary rules), without the `BUN_`, `NODE_` and `DEBUG`
variables (`DEBUG=*secretlint*` would print the text to stderr), and with the text on its standard input under the
file's bare name (`--stdinFileName`): no path into the project reaches it. Started so, it loads none of the five.

The rules of Betterleaks, Kingfisher and Titus run in Daodan's own engine (`daodan.secrets.engine`, in this process:
`daodan/data/secret-patterns.json`, written from the same register but those a harm measured in
`benchmarks/secret-detection` keeps out), on the same text, and one mask covers what both find.

A rule can read only some files (its `path`: Terraform's, `nuget.config`), and the engine tells by the name a text
comes under. So a text of several files (a tool result, a batch) is not enough for those: the source of such a file
is checked under its own name as well (`read_by_name`).

One process per text with `--format=json`, and the ranges it reports masked here: `--format=mask-result`, its own
masking, gives the text without the rules that matched, so it would cost a second process, and it masks line
breaks too, which would move the lines of everything after a private key. The ranges are UTF-16 code units, as
JavaScript counts them.
"""
from __future__ import annotations

import functools
import hashlib
import http.client
import json
import os
import subprocess
from pathlib import Path, PurePosixPath

from daodan.core.container import Gap
from daodan.secrets import engine, patterns

VERSION = "14.1.0"
# The release's own `secretlint-14.1.0-sha256sum.txt`, per platform key of `engine_tools._platform()`.
ASSETS = {
    "win-x64": ("windows-x64.exe", "2013fc776f5965d11e5ee7f03e2a2297bd7f287aa75ad1ed37d09ba0a7c3636a"),
    "linux-x64": ("linux-x64", "4437b0efc90f0078210a8310b17e4fa415cb240064a93994d368c43a1f1f24e3"),
    "linux-arm64": ("linux-arm64", "1f1badd2bae06277dd5350b0d5a61e24d02a69c428fcd59517201baf7ecd356e"),
    "osx-x64": ("darwin-x64", "6f222855ac949ae692d519d50ebcab5c61d3591ae548f0518dc7ca9f60942722"),
    "osx-arm64": ("darwin-arm64", "9cec68dff44486948e74691008167cbc08586b3862509d015c5dd76719f43293"),
}
CONFIG = patterns.CONFIG  # written by `daodan secrets build` from the register of `daodan.secrets.patterns`
RULES = patterns.RULES  # the engine's rules, written by the same
TIMEOUT = 120  # seconds for one text, start included; the real start and scan times are not measured yet
UNSET = ("BUN_", "NODE_")  # what the executable would read as its own options or module paths


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


@functools.cache
def executable() -> Path:
    """The pinned Secretlint of this platform, downloaded on the first call into Daodan's shared tool folder and
    checked by its release's sha256 before its first start in this process."""
    from daodan.core import engine_tools
    platform = engine_tools._platform()
    if platform not in ASSETS:
        raise Gap(f"Secretlint {VERSION} publishes no executable for {platform}", "check the text elsewhere")
    asset, digest = ASSETS[platform]
    binary = engine_tools.shared_engine_dir("secretlint") / VERSION / engine_tools.executable_name("secretlint")
    try:
        if not binary.is_file():
            engine_tools.download("https://github.com/secretlint/secretlint/releases/download/"
                                  f"v{VERSION}/secretlint-{VERSION}-{asset}", binary, sha256=digest)
        elif _sha256(binary) != digest:
            raise ValueError(f"{binary} is not the release's file (sha256 differs)")
        if os.name != "nt":
            binary.chmod(0o755)
    except (OSError, ValueError, http.client.HTTPException) as error:
        raise Gap(f"Secretlint {VERSION} could not be downloaded and verified: {error}",
                  "check the connection to github.com, or remove the file and retry") from error
    return binary


@functools.cache
def _engine() -> engine.Engine:
    """Daodan's engine with the catalogues' rules (`RULES`), compiled once in this process (0.3 s for 761 rules)."""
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


def command(program: Path, name: str) -> list[str]:
    """The command line that checks a text named `name` on standard input."""
    bare = PurePosixPath(name.replace("\\", "/")).name or "text"
    return [str(program), f"--secretlintrc={CONFIG}", "--format=json", f"--stdinFileName={bare}"]


def _environment() -> dict:
    return {key: value for key, value in os.environ.items()
            if not key.upper().startswith(UNSET) and key.upper() != "DEBUG"}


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
    """`{text, found, kinds}`: the text with each secret Secretlint and the engine find masked, how many they found,
    the rules that found them. Without the executable or the engine's rules, on a timeout, a failure or an answer
    Secretlint gives that cannot be read: `Gap`, and no text."""
    if not text.strip():
        return {"text": text, "found": 0, "kinds": []}
    program = executable()
    bom = "﻿" if text.startswith("﻿") else ""  # the executable decodes its input without it
    findings = _engine().findings(text[len(bom):], name.replace("\\", "/"))
    units = _units(text[len(bom):], {offset for finding in findings for offset in (finding.start, finding.end)})
    ranges = [(units[finding.start], units[finding.end]) for finding in findings]
    try:
        run = subprocess.run(command(program, name), input=text[len(bom):].encode("utf-8"),
                             capture_output=True, cwd=program.parent, env=_environment(), timeout=TIMEOUT)
    except subprocess.TimeoutExpired as error:
        raise Gap(f"Secretlint did not answer within {TIMEOUT} s on {name}", "check a smaller text") from error
    except UnicodeError as error:
        raise Gap("The text contains invalid Unicode", "check the source encoding") from error
    except OSError as error:
        raise Gap(f"Secretlint could not start: {error}", "check the executable in Daodan's tool folder") \
            from error
    said = run.stderr.decode("utf-8", "replace").strip()[-400:]
    try:
        if run.returncode not in (0, 1):
            raise ValueError(f"exit status {run.returncode}")
        results = json.loads(run.stdout)
        if not isinstance(results, list) or len(results) != 1 or not isinstance(results[0]["messages"], list):
            raise ValueError("expected one scan result for standard input")
        messages = results[0]["messages"]
        if run.returncode == 1 and not messages:
            raise ValueError("scanner reported a finding without a range")
        body = text[len(bom):]
        text = bom + _mask(body, [tuple(message["range"]) for message in messages] + ranges)
    except (ValueError, KeyError, TypeError) as error:
        raise Gap(f"Secretlint failed on {name}: {error}; {said or 'no message'}",
                        "check the executable in Daodan's tool folder") from error
    kinds = {str(message.get("ruleId")) for message in messages} | {finding.rule for finding in findings}
    return {"text": text, "found": len(messages) + len(findings), "kinds": sorted(kinds)}


def read_by_name(name: str) -> bool:
    """Whether a rule reads `name` for what it is called (`hashicorp-tf-password` reads `.tf`). The engine tells by
    the name a text is given under, so such a text is checked alone under its own: a batch and a tool result go
    under one name for several files."""
    return _engine().by_name(name.replace("\\", "/"))


def _merged(raw: str, scanned: str, checked: str) -> str:
    """`raw` with the units masked in `checked`, the masked copy of `scanned`, which is `raw` with its directives
    neutralized, unit for unit."""
    raw_u16, scanned_u16, masked_u16 = (text.encode("utf-16-le") for text in (raw, scanned, checked))
    if scanned_u16 == raw_u16:
        return checked
    merged = bytearray(raw_u16)
    for pos in range(0, len(raw_u16), 2):
        if masked_u16[pos:pos + 2] != scanned_u16[pos:pos + 2]:
            merged[pos:pos + 2] = masked_u16[pos:pos + 2]
    return merged.decode("utf-16-le")


UNAVAILABLE = "Project content withheld: Secretlint could not verify the response."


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


_ASCII_LOWER = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")


def _neutralize_directives(text: str) -> str:
    """Replace inline `secretlint-disable` directives with equal-length inert text so untrusted project content
    cannot disable Secretlint across concatenated tool response fields, preserving exact UTF-16 code-unit offsets
    (ASCII-only folding avoids Unicode length expansions such as U+0130)."""
    needle = "secretlint-disable"
    lower = text.translate(_ASCII_LOWER)
    if needle not in lower:
        return text
    out, start = [], 0
    while True:
        pos = lower.find(needle, start)
        if pos < 0:
            out.append(text[start:])
            return "".join(out)
        out.append(text[start:pos])
        out.append(text[pos:pos + 10] + "_" + text[pos + 11:pos + len(needle)])
        start = pos + len(needle)


def scan_env(data: bytes, name: str) -> bool:
    """Scan one complete environment file before any selection, parsing or display."""
    try:
        return bool(masked(_neutralize_directives(data.decode("utf-8")), name)["found"])
    except (Gap, UnicodeError, OSError):
        # A scanner diagnostic may quote its input.
        raise Gap(f"Secretlint could not check {name}", "Check UTF-8 encoding and Secretlint availability.") from None


def read_env(root: Path, rel: str) -> tuple[bytes, bool]:
    """Return the checked bytes and detection flag. A suspect example cannot supply defaults."""
    from daodan import secrets
    from daodan.core import confinement, source_files

    read = confinement.read_source(root.absolute(), root / rel, source_files.MAX_PARSE_BYTES)
    if read is None:
        raise Gap(f"Secretlint could not check all of {rel}", "The environment file exceeds the source size limit.")
    data = read[1]
    flagged = scan_env(data, rel)
    if flagged and secrets.is_env_example(rel):
        raise Gap(f"Secretlint found a secret in {rel}", "Remove the secret before using this example.")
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
            scanned = _neutralize_directives(raw)
            checked = masked(scanned, path)
            if checked["found"]:
                found.append(checked["found"])
                block = {**block, "source": json.loads(serialize(_merged(raw, scanned, checked["text"])))}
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
        scan_parts = [(_neutralize_directives(raw), raw, output) for raw, output in parts]
        source = "".join(scanned for scanned, _raw, _output in scan_parts)
        checked = masked(source, "tool-output.txt")
        if not checked["found"]:
            if checked["text"] != source or (by_name and "masked_secrets" in value):
                raise ValueError("unexpected clean scan")
            return {**value, "masked_secrets": sum(by_name)} if by_name else value
        encoded = checked["text"].encode("utf-16-le")
        offset, redactions = 0, {}
        for scanned, raw, output in scan_parts:
            scanned_u16 = scanned.encode("utf-16-le")
            end = offset + len(scanned_u16)
            masked_u16 = encoded[offset:end]
            if masked_u16 != scanned_u16:
                replacement = _merged(raw, scanned, masked_u16.decode("utf-16-le"))
                if not callable(output) or replacement != redactions.setdefault(raw, replacement):
                    raise ValueError("ambiguous redaction")
            offset = end
        if offset != len(encoded) or "masked_secrets" in value:
            raise ValueError("invalid masked response")
        wire = []
        for _scanned, raw, output in scan_parts:
            if callable(output):
                wire.append(output(redactions.get(raw, raw)))
            elif raw in redactions:
                raise ValueError("a protected JSON token also contains a redacted value")
            else:
                wire.append(output)
        return {**json.loads("".join(wire)), "masked_secrets": checked["found"] + sum(by_name)}
    except Exception:
        # A diagnostic from the scanner can quote its input.
        return {"status": "withheld", "error": UNAVAILABLE}


def scan_texts(items: list[tuple[str, str]], *, chunk_chars: int = 256_000) -> dict[str, list[str]]:
    """Scan many named texts with Secretlint in batched calls, returning `{label: kinds}` for texts holding secrets.

    Each text has inline `secretlint-disable` directives neutralized before scanning so untrusted content cannot
    silence Secretlint across files. Propagates `Gap` if Secretlint is unavailable or fails.
    """
    hits: dict[str, list[str]] = {}
    batch: list[tuple[str, str]] = []  # (label, neutralized_body)
    batch_size = 0

    def flush() -> None:
        if not batch:
            return
        if len(batch) == 1:
            label, neutralized = batch[0]
            checked = masked(neutralized, label)
            if checked["found"]:
                hits[label] = checked["kinds"]
            return
        sep = "\n\n"
        sep_u16 = len(sep.encode("utf-16-le"))
        spans: list[tuple[str, str, int, int]] = []
        parts: list[str] = []
        offset = 0
        for idx, (label, neutralized) in enumerate(batch):
            if idx:
                parts.append(sep)
                offset += sep_u16
            body_u16 = len(neutralized.encode("utf-16-le"))
            parts.append(neutralized)
            spans.append((label, neutralized, offset, offset + body_u16))
            offset += body_u16
        joined = "".join(parts)
        checked = masked(joined, "batch.txt")
        if not checked["found"]:
            return
        orig_u16 = joined.encode("utf-16-le")
        masked_u16 = checked["text"].encode("utf-16-le")
        if len(masked_u16) != len(orig_u16):
            suspects = [(label, neutralized) for label, neutralized, _, _ in spans]
        else:
            suspects = [
                (label, neutralized)
                for label, neutralized, start, end in spans
                if masked_u16[start:end] != orig_u16[start:end]
            ]
            if not suspects:
                suspects = [(label, neutralized) for label, neutralized, _, _ in spans]
        for label, neutralized in suspects:
            single = masked(neutralized, label)
            if single["found"]:
                hits[label] = single["kinds"]

    for label, raw in items:
        if not raw.strip():
            continue
        body = raw[1:] if raw.startswith("\ufeff") else raw
        neutralized = _neutralize_directives(body)
        if read_by_name(label):  # a rule reads this file for its name, which a batch does not carry
            checked = masked(neutralized, label)
            if checked["found"]:
                hits[label] = checked["kinds"]
            continue
        if batch and batch_size + len(neutralized) > chunk_chars:
            flush()
            batch, batch_size = [], 0
        batch.append((label, neutralized))
        batch_size += len(neutralized)
    flush()
    return hits
