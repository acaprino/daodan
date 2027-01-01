"""Static addresses in public settings. Never expand a variable or read the process environment."""
from __future__ import annotations

import io
import json
from pathlib import PurePosixPath
from urllib.parse import urlsplit

from daodan import secrets
from daodan.core import egress_proxy, secret_mask, source_files

VERSION = "settings-v1"
DOCUMENTS = {".json": "json", ".yml": "yaml", ".yaml": "yaml"}
PROJECT_FILES = {None: (*secrets.ENV_PATTERNS, *(f"*{suffix}" for suffix in DOCUMENTS))}

# As in the scanner, dependency download locations belong to the package inventory.
LOCKS = {"package-lock.json", "npm-shrinkwrap.json", "packages.lock.json", "pnpm-lock.yaml"}


def format_of(file):
    kind = secrets.classify(file)
    if kind.env:
        return "example" if kind.example else "private"
    path = PurePosixPath(file)
    if path.name.lower() not in LOCKS:
        return DOCUMENTS.get(path.suffix.lower())
    return None


def _examples(text):
    from dotenv.parser import parse_stream

    for binding in parse_stream(io.StringIO(text)):
        if binding.error:
            raise ValueError("invalid environment example")
        if binding.key and binding.value:
            # The parser includes leading blank lines in the assignment's original text.
            raw = binding.original.string
            line = binding.original.line + raw[:len(raw) - len(raw.lstrip())].count("\n")
            yield binding.key, binding.value, line, 0, line + binding.value.count("\n")


def _invalid_constant(_):
    raise ValueError("non-JSON constant")


def _documents(text, kind, *, environment=False):
    import yaml

    # JSON's parser rejects comments and YAML-only syntax. PyYAML supplies the value positions
    # (as the scanner does with its YAML parser), without constructing any tagged objects.
    if kind == "json":
        json.loads(text, parse_constant=_invalid_constant)
    lines = text.splitlines()
    try:
        for doc in yaml.compose_all(text, Loader=yaml.SafeLoader):
            pending, seen = [(doc, ())], set()
            while pending:
                node, key = pending.pop()
                if node in seen:
                    continue
                seen.add(node)  # aliases, including cycles, never expand or multiply a site
                if isinstance(node, yaml.MappingNode):
                    # Traverse withheld subtrees in source order too. A later alias must never
                    # turn a key or a password into a public URL.
                    for name, value in reversed(node.value):
                        field = None
                        if (key is not None and None not in key and isinstance(name, yaml.ScalarNode)
                                and not secret_mask.named_credential(name.value, "x")):
                            field = (*key, name.value) if environment else (name.value,)
                        pending.append((value, field))
                        pending.append((name, None))
                elif isinstance(node, yaml.SequenceNode):
                    seq_key = ((*key, None) if environment and key is not None and len(key) == 3
                               and key[0] == "services" and key[2] == "environment"
                               else (None if environment else key))
                    pending.extend((value, seq_key) for value in reversed(node.value))
                elif key is not None and isinstance(node, yaml.ScalarNode) and node.tag == "tag:yaml.org,2002:str":
                    start = node.start_mark
                    if environment:
                        if len(key) == 4 and key[0] == "services" and key[2] == "environment":
                            if key[3] is not None:
                                yield (key[1], key[3]), node.value, start.line + 1, node.end_mark.line + 1
                            elif "=" in node.value:
                                env_key, _, env_val = node.value.partition("=")
                                if (env_key and env_key == env_key.strip()
                                        and not secret_mask.named_credential(env_key, "x")):
                                    yield (key[1], env_key), env_val, start.line + 1, node.end_mark.line + 1
                            else:
                                env_key = node.value.strip()
                                if env_key and not secret_mask.named_credential(env_key, "x"):
                                    # Bare `KEY` passes the host environment through: never a literal, still marks duplicates.
                                    yield (key[1], env_key), None, start.line + 1, node.end_mark.line + 1
                    elif "://" in node.value:
                        column = len(lines[start.line][:start.column].encode("utf-8"))
                        yield key[-1] if key else "", node.value, start.line + 1, column, node.end_mark.line + 1
    except yaml.YAMLError:
        raise ValueError("invalid configuration") from None


def environment_lines(inventory, file, requested):
    """Anchor a Compose model's literal assignments. Ignore overrides, aliases and substituted values."""
    if (format_of(file) != "yaml" or file not in inventory.headers
            or inventory.headers[file]["size"] > source_files.MAX_PARSE_BYTES):
        return {}
    try:
        text = inventory.text(file, cache=False)
        masked = secret_mask.mask_prompt(text, file)
        public = {i for i, (a, b) in enumerate(zip(text.splitlines(), masked.splitlines()), 1) if a == b}
        lines, seen = {}, set()
        for pair, value, line, end in _documents(text, "yaml", environment=True):
            if pair in seen:
                lines.pop(pair, None)
            elif line == end and line in public and requested.get(pair) == value:
                lines[pair] = line
            seen.add(pair)
        return lines
    except (ImportError, ValueError, RecursionError, OverflowError):
        return {}


def _origin(url, file, protected):
    """Keep only a public, complete literal authority. User info, paths, query and fragment never leave here."""
    try:
        if not url.hostname or url.port == 0 or url.netloc.count("@") > 1 or any(c in url.netloc for c in "$%{}"):
            return None
        # Basic-auth detection masks the whole URL. Only a parsed user:password pair can be
        # removed unambiguously here. Recheck the origin on its own under the original filename.
        if protected and not (url.username and url.password and url.scheme in {"http", "https"}):
            return None
        _, host, valid = egress_proxy._parse_host_entry(url.hostname)
        if not valid or len(host) > 253 or host.startswith(".") or ".." in host:
            return None
        origin = f"{url.scheme}://{host}" + (f":{url.port}" if url.port else "")
    except ValueError:
        return None
    return origin if secret_mask.mask_prompt(origin, file) == origin and secret_mask.mask_prompt(host) == host else None


def read(inventory, file, kind, sites):
    if inventory.headers[file]["size"] > source_files.MAX_PARSE_BYTES:
        return "configuration exceeds the source size limit"
    example = kind == "example"
    if example:
        digest = inventory.hash(file)
        text = secret_mask.example_text(inventory.root, file, digest) if digest else None
        if text is None:
            return "the environment example is unavailable, changed or withheld"
    else:
        try:
            text = inventory.text(file, cache=False)
        except ValueError:
            return "source missing or different from the snapshot"
    if "://" not in text:
        return None
    found = []
    try:
        masked = secret_mask.mask_prompt(text, file)
        hidden = {i for i, (a, b) in enumerate(zip(text.splitlines(), masked.splitlines()), 1) if a != b}
        values = _examples(text) if example else _documents(text, kind)
        for key, value, line, column, end in values:
            if "://" not in value or secret_mask.named_credential(key, "x"):
                continue
            if "\\" in value or any(char.isspace() or ord(char) < 32 for char in value):
                continue
            try:
                url = urlsplit(value)
            except ValueError:
                continue
            if not url.scheme or not url.netloc:
                continue
            protected = any(i in hidden for i in range(line, end + 1))
            pattern = _origin(url, file, protected)
            if pattern is None and (protected or "$" not in url.netloc or "@" in url.netloc):
                continue
            setting = {"file": file, "line": line}
            if not protected and key.isascii() and key.isidentifier() and len(key) <= 128 and secret_mask.mask_prompt(key) == key:
                setting["key"] = key
            if example:
                setting["example"] = True
            found.append({"file": file, "line": line, "column": column, "end_line": end,
                          "function": None, "pattern": pattern, "parts": [], "configuration": setting})
    except ImportError:
        return f"the {kind} address reader is unavailable"
    except (ValueError, RecursionError, OverflowError):
        return "invalid configuration or failed secret check"
    sites.extend(found)
    return None
