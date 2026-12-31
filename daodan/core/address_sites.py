"""Candidate addresses in snapshot strings. A location proves neither a service nor a connection."""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from contextlib import ExitStack
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

from daodan.core import address_settings, container, entries, flows, premap, secret_mask, semantic_store, service_registry, stack_recognition
from daodan.core.languages import _treesitter, get_adapter
from daodan.core.module_inventory import _Inventory, _digest
from daodan.core.snapshot_store import _unpack, open_snapshot
from daodan.formats import STACK_SOURCES

SCHEMA = "daodan/address-sites/v1"
HOLE = "${}"
# Both readers consume the same registered sources without symbol extraction.
PROJECT_FILES = stack_recognition.PROJECT_FILES
# An address inside the text of a string, which has no grammar. RFC 3986 spells its scheme and, in appendix C, closes it
# at a blank, a double quote or an angle bracket. Evaluated: the `uri` of tree-sitter-comment reads `http` and `https`
# alone and breaks at a placeholder.
ADDRESS = re.compile(r"""
    (?:(?<=\\.) | (?<![A-Za-z0-9+.\\-]) (?<!\$\{\}))      # after an escape, or where a word of letters and holes starts
    [0-9+.-]*                                             # a scheme starts with a letter: `(+https://shop.example)`
    ((?:(?:\$\{\}|[A-Za-z]) (?:\$\{\}|[A-Za-z0-9+.-])*)?  # a placeholder can fill the scheme
     ://(?:[^\s"<>`\\] | \\(?![nrt"'`]))*                 # any other escape stays: `address_links._host` refuses it
     (?<![.,;:!?')]))                                     # the punctuation of the sentence is not the address's
""", re.VERBOSE)
# A host and its port: up to five digits, or a value filled in later (`${}`, `{port}`, `%d`, `*`).
AUTHORITY = re.compile(r"(?:\[[^\]]*\]|[^:]*)(?::\d{0,5}(?:\$?\{\w*\}|%[a-z]|\*)*)?")
NO_READER = "no address reader for the format"
SHOWN = 5  # how many files, or formats, a gap names


def path(manifest: Path) -> Path:
    return manifest.with_name("address-sites.json")


def _reader_digest() -> str:
    # A cached gap can become obsolete even when no file in the snapshot changed.
    return _digest(["authority-v5", entries.QUERIES["grammars"], entries.QUERIES["strings"], semantic_store.RESOLVER_VERSION,
                    secret_mask.VERSION, stack_recognition.MAX_RECORD_BYTES, address_settings.VERSION, STACK_SOURCES])


def for_inventory(manifest: Path, digest: str) -> dict:
    """A receipt alone cannot certify a later reading of the same inventory."""
    record = stack_recognition.verified_record(path(manifest), SCHEMA)
    if (digest and record.get("inventory_digest") == digest
            and record.get("snapshot_stamp") == premap._snapshot_stamp(manifest)
            and record.get("reader_digest") == _reader_digest()):
        return record
    return {}


# A variable, and a property by the names JavaScript's grammars give one: `process.env.API_HOST` is three names.
NAMES = (*flows.NAMES, "simple_identifier", "interpolated_identifier", "identifier_dollar_escaped", "name",
         "property_identifier", "private_property_identifier")


def _names(hole, grammar: str, source: bytes, facts: flows.Facts, file: str) -> list[dict]:
    names = []
    for node in _treesitter.nodes_of_types(grammar, hole, NAMES):
        name = entries._text(source, node)
        # A same-named constant is no evidence for a property such as settings.host.
        reads = facts.reads.get((file, *entries._at(node)), ())
        item = {"name": name}
        if len(reads) == 1 and reads[0]["parts"] == [name]:
            ref = reads[0]
            declaration = facts.declarations.get(ref.get("binding_id") or ref.get("target_id"))
            if declaration:
                item.update(file=declaration["file"], line=declaration["line"])
        names.append(item)
    return names


def _strings(query, root, source: bytes):
    """Group captures by their immediate string. A nested literal belongs only to itself."""
    from tree_sitter import QueryCursor

    captures = QueryCursor(query).captures(root)
    pieces = defaultdict(set)
    for kind in ("text", "fragment", "hole"):
        for node in captures.get(kind, ()):
            pieces[node.parent].add(node)
    holes = set(captures.get("hole", ())) - set(captures.get("fragment", ()))
    # Dart has delimiter tokens and substitutions but no content nodes. Only text between those
    # tokens can contribute the scheme. Adjacent literals are distinct pairs of delimiters.
    delimited = set(captures.get("delimited", ()))
    for string in sorted(delimited, key=lambda n: n.start_byte):
        children = string.children
        if len(children) < 2 or any(not child.is_named for child in children[1:-1]):
            continue
        start = children[0].end_byte
        chunks, missing = [], []
        for child in children[1:-1]:
            if child in holes:
                chunks.append(source[start:child.start_byte])
                missing.append(child)
                start = child.end_byte
        chunks.append(source[start:children[-1].start_byte])
        if any(b"://" in chunk for chunk in chunks):
            yield string, HOLE.join(chunk.decode("utf-8") for chunk in chunks), missing
    segmented = set(captures.get("segmented", ()))
    for string in sorted(pieces, key=lambda n: n.start_byte):
        if string in delimited:
            continue
        parts = sorted(pieces[string], key=lambda n: n.start_byte)
        if not any(b"://" in source[n.start_byte:n.end_byte] for n in parts if n not in holes):
            continue
        if string in segmented:
            # Swift holds the interpolation delimiters outside the expression.
            if all(child in pieces[string] for child in string.named_children):
                yield string, "".join(HOLE if n in holes else entries._text(source, n) for n in parts), [
                    n for n in parts if n in holes]
            continue
        # Preserve escapes between fragments, without folding any part of an expression.
        start, chunks, missing = parts[0].start_byte, [], []
        for node in parts:
            if node in holes:
                chunks.extend((source[start:node.start_byte], HOLE.encode()))
                start = node.end_byte
                missing.append(node)
        chunks.append(source[start:parts[-1].end_byte])
        yield string, b"".join(chunks).decode("utf-8"), missing


def addresses(raw: str, holes: list):
    """Every address a string writes, without the text around it, and the holes it has."""
    # A `${}` the source writes beside its holes leaves unknown which is whose.
    known = holes and raw.count(HOLE) == len(holes)
    for found in ADDRESS.finditer(raw):
        first = raw.count(HOLE, 0, found.start(1)) if known else 0
        yield found[1], holes[first:first + found[1].count(HOLE)] if known else []


def _public_pattern(address: str, holes: list) -> tuple[str | None, list, bool]:
    """Keep placeholders and their locations together when cutting private components."""
    scheme, _, rest = address.partition("://")
    try:
        url = urlsplit("//" + rest)
    except ValueError:
        return None, [], False
    user, _, authority = url.netloc.rpartition("@")
    pattern = f"{scheme}://{authority}{url.path}"
    # A string can end inside a password, which then reads as a port. A password can hold a slash, and its `@` then comes
    # in the path. The `@` of a package's version (`cdn.example.org/cart@2`) comes after the name of a host.
    if (not user and not AUTHORITY.fullmatch(authority) or "@" in url.path and (":" in url.netloc or "." not in url.netloc)
            or secret_mask.named_credential("", pattern)):
        return None, [], False
    before = scheme.count(HOLE)
    after = before + user.count(HOLE)
    # A placeholder removed before @ could supply an authority delimiter. Keep only that fact.
    return pattern, holes[:before] + holes[after:after + pattern.count(HOLE) - before], HOLE in user


def _sites(file: str, grammar: str, source: bytes, root, query, facts: flows.Facts):
    seen = set()
    protected = None
    for node, raw, holes in _strings(query, root, source):
        line, column = entries._at(node)
        end = node.end_point[0] + 1
        holder = facts.enclosing(file, line, column=column)
        function = facts.named(holder["id"]) if holder else None
        if protected is None:
            # Scan the entire file before cutting out a site. Masking can change UTF-8 byte offsets.
            text = source.decode("utf-8")
            masked = secret_mask.mask_prompt(text, file)
            protected = {i for i, (a, b) in enumerate(zip(text.split("\n"), masked.split("\n")), 1) if a != b}
        hidden = any(i in protected for i in range(line, end + 1))
        for nth, (address, inside) in enumerate(addresses(raw, holes)):
            if not inside:
                key = line, function, address
                if key in seen:
                    continue
                seen.add(key)
            pattern, public, computed_user = (None, [], False) if hidden else _public_pattern(address, inside)
            yield {"file": file, "line": line, "column": column, "end_line": end, "function": function,
                   **({"nth": nth} if nth else {}), **({"computed_user": True} if computed_user else {}),
                   "pattern": pattern, "parts": [_names(h, grammar, source, facts, file) for h in public]}


def _read_file(inventory: _Inventory, facts: flows.Facts, file: str, header: dict, sites: list) -> str | None:
    if kind := address_settings.format_of(file):
        if kind == "private":
            return NO_READER
        return address_settings.read(inventory, file, kind, sites)
    language = header.get("language")
    grammar = (header.get("parser_profile") or {}).get("grammar") or entries.QUERIES["grammars"].get(language)
    if not language:
        grammar = STACK_SOURCES.get(PurePosixPath(file).suffix.lower(), grammar)
    if grammar not in entries.QUERIES["strings"]:
        return NO_READER
    if header.get("status") == "parse-skipped":
        return "the snapshot skipped parsing"
    query = entries._query(grammar, "strings")
    if query is None:
        return f"the {grammar} grammar or strings query is unavailable"
    try:
        text = inventory.text(file, cache=False)
    except ValueError:
        return "source missing or different from the snapshot"
    source = (get_adapter(language).script_text(text) if language else text).encode("utf-8")
    root = entries._parse(source, grammar)
    if root is None:
        return f"the {grammar} grammar is unavailable"
    try:
        found = list(_sites(file, grammar, source, root, query, facts))
        if language == "vue":
            # Script text has already been read in its JS/TS grammar. Inspect literal markup attributes
            # on the original SFC, preserving its byte positions and ignoring comments and raw script.
            markup = text.encode("utf-8")
            page = entries._parse(markup, "vue")
            attributes = entries._query("vue", "strings")
            if page is None or attributes is None:
                sites.extend(found)
                return "the Vue attribute reader is unavailable"
            found.extend(_sites(file, "vue", markup, page, attributes, facts))
            found.sort(key=lambda row: (row["line"], row["column"]))
            if page.has_error:
                sites.extend(found)
                return "syntax errors may hide address candidates"
    except ValueError:
        return "could not protect the source of address candidates"
    sites.extend(found)
    return "syntax errors may hide address candidates" if root.has_error else None


def _unread(reason: str, files: list[str]) -> dict:
    """One gap for all the files a reason leaves unread: a project has hundreds in formats without a reader."""
    names = files = sorted(files)
    if reason == NO_READER:  # the most frequent formats first; a file with no suffix is a format of its own
        formats = Counter(PurePosixPath(file).suffix or PurePosixPath(file).name for file in files)
        names = [name for name, _ in formats.most_common()]
    more = f" and {len(names) - SHOWN} more" if len(names) > SHOWN else ""
    return {"kind": "address_sites_unread", "count": len(files), "paths": files[:SHOWN],
            "detail": f"{reason}: {len(files)} file{'s' if len(files) > 1 else ''} ({', '.join(names[:SHOWN])}{more})"}


def _scan(inventory: _Inventory, facts: flows.Facts, record: dict) -> None:
    excluded = stack_recognition._left_out(inventory.store)
    unread = defaultdict(list)
    for file, header in inventory.store.iter_file_headers_only():
        if service_registry._is_excluded(file, excluded):
            continue
        if reason := _read_file(inventory, facts, file, header, record["sites"]):
            unread[reason].append(file)
    record["gaps"].extend(_unread(reason, files) for reason, files in unread.items())


def write(manifest: Path, digest: str) -> dict:
    stamp = premap._snapshot_stamp(manifest)
    record = {"schema": SCHEMA, "inventory_digest": digest, "snapshot_stamp": stamp,
              "reader_digest": _reader_digest(), "sites": [], "gaps": []}
    with open_snapshot(manifest) as store, ExitStack() as stack:
        inventory = _Inventory(store)
        if inventory.digest != digest:
            raise ValueError("inventory changed before reading addresses")
        unread = {"file_unreadable", "file_too_large", "file_name_not_utf8", "directory_unreadable"}
        record["gaps"].extend(g for g in store.get("gaps", ()) if g["kind"] in unread)
        if store.get("reading") == "not-started":
            record["gaps"].append({"kind": "address_snapshot_missing", "detail": "read the snapshot for address sites"})
        else:
            try:
                db = stack.enter_context(semantic_store.semantic_reader(store))
            except ValueError:
                record["gaps"].append({"kind": "address_snapshot_missing", "detail": "refresh the snapshot for the current resolver"})
            else:
                # Only lexical reads in this snapshot can supply declarations. No index or runtime evidence.
                reads = db.execute("SELECT payload FROM sem_references WHERE kind='read'")
                facts = flows.Facts(store, db, {"references": (), "reads": (_unpack(row[0]) for row in reads)})
                _scan(inventory, facts, record)
    if stamp != premap._snapshot_stamp(manifest):
        raise ValueError("snapshot changed while reading addresses")
    try:
        stack_recognition.publish_record(path(manifest), record)
    except container.Gap:
        record.update(sites=[], gaps=[{"kind": "address_record_too_large",
                                       "detail": f"address sites exceed {stack_recognition.MAX_RECORD_BYTES} bytes"}])
        stack_recognition.publish_record(path(manifest), record)
    return record
