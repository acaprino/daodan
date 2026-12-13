"""What a run keeps beside the map, as rows of the project file: the cards of the symbols, the cards of the flows,
the system map and the decisions on the entries.

Each lives in a store of its own beside the run (`card_store`, `flow-cards.json`, `system_map.FILE`,
`entry-reviews.sqlite`), where the analysis and MCP read and write it. `rows` reads those stores as they are and gives
one row `record` for each item (`technical_records`: a `kind` of `KINDS` and the item as `payload`), which the App
adds to the rows of the map when it records an analysis. In the project file a record is an object as a node is: it
has versions and revisions, its producer, the edits and confirmations made by hand, its conflicts and the history of
each field (`project_file.field_history`), with no table and no mechanism of its own. `kept` reads them back.

A record is recognised from one analysis to the next by its key (`<kind>:<id>`, in `payload.identity.key`), as a
node is. Its producer is who writes the store: an assistant over MCP (`model`), whose model Daodan is not told, so
none is recorded. A store that is not there, or cannot be read, gives no row and a gap that says why: nothing is
deduced.

Limit: an item written to its store after the App recorded the analysis enters the file at the next recording.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path

from daodan.core import card_store

PRODUCER = "daodan/records@1"
KINDS = ("card", "flow_card", "map_node", "map_flow", "map_area", "entry_review")
FLOW_CARDS, SYSTEM_MAP, ENTRY_REVIEWS = "flow-cards.json", "system-map.json", "entry-reviews.sqlite"
# Who writes each kind: the MCP tool that keeps it, asked by an assistant.
WRITERS = {"card": "meta_code", "flow_card": "flow_card", "map_node": "system_map", "map_flow": "system_map",
           "map_area": "system_map", "entry_review": "trace_decision"}
_CARD_DIGESTS = ("body_hash", "interface_hash", "effects_hash", "callee_digest")
# The fields of each kind a person changes by hand in the App (`checked`): what the assistant wrote in words. Not the
# key, the files, the digests, the evidence, nor a value chosen from a closed list (a type, a disposition).
EDITABLE = {"card": (*card_store.CARD_TEXT_KEYS, *card_store.CARD_LIST_KEYS), "flow_card": ("name",),
            "map_node": ("name",), "map_flow": ("name", "intent", "outcome"), "map_area": (), "entry_review": ("reason",)}


def _row(kind: str, ident: str, payload: dict, evidence=()) -> dict:
    key = f"{kind}:{ident}"
    return {"key": key, "kind": "record", "provenance": "model", "evidence": list(evidence),
            "sources": {"payload": {"origin": "model", "producer": WRITERS[kind]}},
            "fields": {"kind": kind, "payload": {"identity": {"producer": PRODUCER, "key": key}, **payload}}}


def _cards(manifest: Path, root: str) -> list[dict]:
    path = card_store.default_cards_path(manifest)
    found = card_store.digests(path, root)
    payloads = card_store.read_cards(path, root, [row[0] for row in found])
    rows = []
    for symbol_id, file, symbol, *digests, _updated in found:
        card = payloads.get(symbol_id)
        if card is not None:
            card.pop("updated_at", None)  # the store's bookkeeping: a rewrite of the same card is no change of it
            rows.append(_row("card", symbol_id, {"symbol_id": symbol_id, "file": file, "symbol": symbol,
                                                 "digests": dict(zip(_CARD_DIGESTS, digests)), **card},
                             [{"kind": "source", "locator": file}]))
    return rows


def _json(path: Path) -> dict:
    held = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(held, dict):
        raise ValueError("not a JSON object")
    return held


def _flow_cards(manifest: Path, root: str) -> list[dict]:
    path = manifest.with_name(FLOW_CARDS)
    if not path.is_file():
        return []
    cards = _json(path).get("cards")
    if not isinstance(cards, dict):
        raise ValueError("no cards")
    return [_row("flow_card", start, {"start": start, **card}) for start, card in sorted(cards.items())
            if isinstance(card, dict)]


def _system_map(manifest: Path, root: str) -> list[dict]:
    path = manifest.with_name(SYSTEM_MAP)
    if not path.is_file():
        return []
    from daodan.core import system_map
    held = _json(path)
    rows = [_row(kind, str(item["id"]), item) for kind, name in (("map_node", "nodes"), ("map_flow", "flows"))
            for item in held.get(name) or () if isinstance(item, dict) and item.get("id")]
    return rows + [_row("map_area", system_map.key(item["name"]), item) for item in held.get("areas") or ()
                   if isinstance(item, dict) and item.get("name")]


def _entry_reviews(manifest: Path, root: str) -> list[dict]:
    path = manifest.with_name(ENTRY_REVIEWS)
    if not path.is_file():
        return []
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        return [_row("entry_review", ident, {"entry": ident, "disposition": disposition, "reason": reason})
                for ident, disposition, reason in db.execute("SELECT id, disposition, reason FROM reviews ORDER BY id")]


_READERS = (("card", _cards), ("flow_card", _flow_cards), ("map_node", _system_map), ("entry_review", _entry_reviews))


def rows(manifest: Path | str, root: str) -> list[dict]:
    """The rows `record` of what the run of `manifest` keeps beside the map, for the project at `root` (the
    snapshot's root, by which the card store is read), with a gap for each store that cannot be read."""
    manifest = Path(manifest)
    out: list[dict] = []
    for kind, read in _READERS:
        try:
            out += read(manifest, root)
        except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as error:
            reason = f"{WRITERS[kind]}: lo store non si legge ({type(error).__name__}: {error})"[:300]
            out.append({"key": f"gap:records:{kind}", "kind": "gap", "provenance": "analysis",
                        "fields": {"subject_id": None, "description": reason, "cause": "store non leggibile",
                                   "remedy": None}})
    seen: set[str] = set()
    return [row for row in out if not (row["key"] in seen or seen.add(row["key"]))]


def kept(db, rev: int | None = None, kind: str | None = None) -> list[dict]:
    """The records of the project file at `rev` (the head if None), of `kind` or of every kind of `KINDS`, in the
    order of their keys: `{id, kind, key, payload, provenance, sources}`, the payload without its identity."""
    from daodan.core import project_file
    found = []
    for row in project_file.state(db, rev).values():
        fields = row["fields"]
        if row["kind"] != "record" or fields["kind"] not in KINDS or kind not in (None, fields["kind"]):
            continue
        payload = dict(fields["payload"])
        key = (payload.pop("identity", None) or {}).get("key")
        found.append({"id": row["id"], "kind": fields["kind"], "key": key, "payload": payload,
                      "provenance": row["provenance"], "sources": row["sources"]})
    return sorted(found, key=lambda item: str(item["key"]))


def checked(fields: dict | None, pointer: str, value):
    """The value a person writes in the field `pointer` (`/payload/<name>`) of the record whose fields are `fields`
    (`project_file.read`), as the record's store would take it, or ValueError. Only the fields of `EDITABLE`. A card
    is checked whole, with the value in place, by `card_store.validate_card`; a reason of a decision on an entry by
    `flow_paths.review_reason`; a name, an intent or an outcome of the system map, or a flow card's name, as the
    system map's short text (`system_map._text`). `flows.check_card` is not used for a flow card: it checks the text
    against the steps of the flow, which the project file does not keep, so the text is not changed by hand."""
    from jsonpointer import JsonPointer
    if not isinstance(fields, dict) or fields.get("kind") not in EDITABLE:
        raise ValueError("the object is not an active record")
    kind, parts = fields["kind"], JsonPointer(pointer).parts
    if len(parts) != 2 or parts[0] != "payload" or parts[1] not in EDITABLE[kind]:
        raise ValueError(f"{pointer} of a {kind} is not changed by hand: {', '.join(EDITABLE[kind]) or 'none'} are")
    name = parts[1]
    if kind == "card":
        card = {key: item for key, item in {**fields["payload"], name: value}.items() if key in EDITABLE["card"]}
        return card_store.validate_card(card)[name]
    if kind == "entry_review":
        from daodan.core import flow_paths
        return flow_paths.review_reason(value)
    from daodan.core import system_map
    return system_map._text({name: value}, name, f"a {kind}")
