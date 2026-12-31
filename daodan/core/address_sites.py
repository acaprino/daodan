"""Candidate addresses in snapshot strings. A location proves neither a service nor a connection."""
from __future__ import annotations

from collections import defaultdict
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


def path(manifest: Path) -> Path:
    return manifest.with_name("address-sites.json")


def _reader_digest() -> str:
    # A cached gap can become obsolete even when no file in the snapshot changed.
    return _digest(["authority-v3", entries.QUERIES["grammars"], entries.QUERIES["strings"], semantic_store.RESOLVER_VERSION,
                    secret_mask.VERSION, stack_recognition.MAX_RECORD_BYTES, address_settings.VERSION, STACK_SOURCES])


def for_inventory(manifest: Path, digest: str) -> dict:
    """A receipt alone cannot certify a later reading of the same inventory."""
    record = stack_recognition.verified_record(path(manifest), SCHEMA)
    if (digest and record.get("inventory_digest") == digest
            and record.get("snapshot_stamp") == premap._snapshot_stamp(manifest)
            and record.get("reader_digest") == _reader_digest()):
        return record
    return {}


def _names(hole, grammar: str, source: bytes, facts: flows.Facts, file: str) -> list[dict]:
    names = []
    for node in _treesitter.nodes_of_types(grammar, hole, ("identifier", "simple_identifier", "interpolated_identifier",
                                                          "identifier_dollar_escaped", "name")):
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


def _public_pattern(pattern: str, holes: list) -> tuple[str | None, list, bool]:
    """Keep placeholders and their locations together when cutting private components."""
    try:
        url = urlsplit(pattern)
    except ValueError:
        return None, [], False
    user, _, authority = url.netloc.rpartition("@")
    if any(c in pattern for c in "@?#"):
        if "@" in url.path or holes and pattern.count(HOLE) != len(holes):
            return None, [], False
        pattern = url._replace(netloc=authority, query="", fragment="").geturl()
        start = user.count(HOLE)
        holes = holes[start:start + pattern.count(HOLE)]
    # A placeholder removed before @ could supply an authority delimiter. Keep only that fact.
    return (None, [], False) if secret_mask.named_credential("", pattern) else (pattern, holes, HOLE in user)


def _sites(file: str, grammar: str, source: bytes, root, query, facts: flows.Facts):
    seen = set()
    protected = None
    for node, raw, holes in _strings(query, root, source):
        line, column = entries._at(node)
        end = node.end_point[0] + 1
        holder = facts.enclosing(file, line, column=column)
        function = facts.named(holder["id"]) if holder else None
        if not holes:
            key = line, function, raw
            if key in seen:
                continue
            seen.add(key)
        if protected is None:
            # Scan the entire file before cutting out a site. Masking can change UTF-8 byte offsets.
            text = source.decode("utf-8")
            masked = secret_mask.mask_prompt(text, file)
            protected = {i for i, (a, b) in enumerate(zip(text.split("\n"), masked.split("\n")), 1) if a != b}
        hidden = any(i in protected for i in range(line, end + 1))
        pattern, public, computed_user = (None, [], False) if hidden else _public_pattern(raw, holes)
        yield {"file": file, "line": line, "column": column, "end_line": end, "function": function,
               **({"computed_user": True} if computed_user else {}),
               "pattern": pattern, "parts": [_names(h, grammar, source, facts, file) for h in public]}


def _read_file(inventory: _Inventory, facts: flows.Facts, file: str, header: dict, sites: list) -> str | None:
    if kind := address_settings.format_of(file):
        if kind == "private":
            return "no address reader for this file format"
        return address_settings.read(inventory, file, kind, sites)
    language = header.get("language")
    grammar = (header.get("parser_profile") or {}).get("grammar") or entries.QUERIES["grammars"].get(language)
    if not language:
        grammar = STACK_SOURCES.get(PurePosixPath(file).suffix.lower(), grammar)
    if grammar not in entries.QUERIES["strings"]:
        return f"no strings query for {grammar or language}" if language else "no address reader for this file format"
    if header.get("status") == "parse-skipped":
        return "the snapshot skipped parsing this file"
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
    return f"{grammar} syntax errors may hide address candidates" if root.has_error else None


def _scan(inventory: _Inventory, facts: flows.Facts, record: dict) -> None:
    excluded = stack_recognition._left_out(inventory.store)
    for file, header in inventory.store.iter_file_headers_only():
        if service_registry._is_excluded(file, excluded):
            continue
        if reason := _read_file(inventory, facts, file, header, record["sites"]):
            record["gaps"].append({"kind": "address_sites_unread", "path": file, "detail": f"{file}: {reason}"})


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
