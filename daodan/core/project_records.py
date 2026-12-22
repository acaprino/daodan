"""What a run keeps beside the map, as rows of the project file: the cards of the symbols, the cards of the flows,
the system map and the decisions on the entries.

Each lives in a store of its own beside the run (`card_store`, `flow-cards.json`, `system_map.FILE`,
`entry-reviews.sqlite`), where the analysis and MCP read and write it. `rows` reads those stores as they are and gives
one row `record` for each item (`technical_records`: a `kind` of `KINDS` and the item as `payload`), which the writer
adds to the graph at each recording. In the project file a record is an object as a node is: it
has versions and revisions, its producer, the edits and confirmations made by hand, its conflicts and the history of
each field (`project_file.field_history`), with no table and no mechanism of its own. `kept` reads them back.

A record is recognised from one analysis to the next by its key (`<kind>:<id>`, in `payload.identity.key`), as a
node is. Its producer is who writes the store: an assistant over MCP (`model`), whose model Daodan is not told, so
none is recorded. A store that is not there, or cannot be read, gives no row and a gap that says why: nothing is
deduced.

Limit: later writes to the run's stores reach the file at the next recording.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path

from daodan.core import card_store

PRODUCER = "daodan/records@1"
KINDS = ("card", "flow_card", "map_node", "map_flow", "map_area", "entry_review", "zap", "reference")
FLOW_CARDS, SYSTEM_MAP, ENTRY_REVIEWS = "flow-cards.json", "system-map.json", "entry-reviews.sqlite"
# Who writes each kind: the MCP tool that keeps it, asked by an assistant.
WRITERS = {"card": "meta_code", "flow_card": "flow_card", "map_node": "system_map", "map_flow": "system_map",
           "map_area": "system_map", "entry_review": "trace_decision"}
_CARD_DIGESTS = ("body_hash", "interface_hash", "effects_hash", "callee_digest")
# The fields of each kind a person changes by hand in the App (`checked`): what the assistant wrote in words, and what it chose
# from a closed list (`choices`). Not the key, the files, the digests, the evidence, nor a node's position, which its members
# and evidence follow.
EDITABLE = {"card": (*card_store.CARD_TEXT_KEYS, *card_store.CARD_LIST_KEYS), "flow_card": ("name", "type", "text"),
            "map_node": ("name", "type"), "map_flow": ("name", "types", "intent", "outcome"), "map_area": (),
            "entry_review": ("disposition", "reason"), "zap": (), "reference": ()}


def zap(report: dict) -> dict:
    """One immutable tool result per app. The transient HTTP port is never an identity."""
    from daodan.core import passive
    root = report["root"]
    if not isinstance(root, str) or not root or not root.isprintable():
        raise ValueError("invalid application root")
    key = "zap:" + root
    payload = passive.checked(report)
    missing = report.get("alert_without_entry", 0)
    if type(missing) is not int or not 0 <= missing <= len(payload["alerts"]):
        raise ValueError("invalid unmatched alert count")
    payload.update(root=report["root"], alert_without_entry=missing)
    return {"key": key, "kind": "record", "provenance": "tool",
            "sources": {"payload": {"origin": "tool", "producer": "ZAP", "version": report["version"]}},
            "fields": {"kind": "zap", "payload": {**payload, "identity": {"producer": PRODUCER, "key": key}}}}


def saved_zap(payload: dict) -> dict | None:
    """Rebuild the reduced fields on read. A received SQLite file can bypass the writer."""
    try:
        clean = zap(payload)["fields"]["payload"]
        if clean.pop("identity") == payload.get("identity"):
            return clean
    except (ValueError, KeyError, TypeError, AttributeError):
        pass
    return None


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
    for symbol_id, file, symbol, *digests, updated in found:
        card = payloads.get(symbol_id)
        if card is not None:
            card.pop("updated_at", None)  # the store's bookkeeping: a rewrite of the same card is no change of it
            payload = {"symbol_id": symbol_id, "file": file, "symbol": symbol,
                       "digests": dict(zip(_CARD_DIGESTS, digests)), **card}
            row = _row("card", symbol_id, payload, [{"kind": "source", "locator": file}])
            rows.append({**row, "updated_at": updated})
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
    from daodan.core import secret_mask

    manifest = Path(manifest)
    out: list[dict] = []
    for kind, read in _READERS:
        try:
            batch = read(manifest, root)
            if not batch:
                continue
            # Check the store once before reconciliation. A masked key cannot identify a previous object.
            checked = secret_mask.tool_result({"records": batch}).get("records")
            if checked is None or any(a["key"] != b["key"] for a, b in zip(batch, checked, strict=True)):
                raise ValueError("unverifiable record identity")
            out.extend(checked)
        except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as error:
            # An error message can quote the private value it could not parse.
            reason = f"{WRITERS[kind]}: lo store non si legge ({type(error).__name__})"
            out.append({"key": f"gap:records:{kind}", "kind": "gap", "provenance": "analysis",
                        "fields": {"subject_id": None, "description": reason, "cause": "store non leggibile",
                                   "remedy": None}})
    seen: set[str] = set()
    return [row for row in out if not (row["key"] in seen or seen.add(row["key"]))]


def kept(db, rev: int | None = None, kind: str | None = None) -> list[dict]:
    """The records of the project file at `rev` (the head if None), of `kind` or of every kind of `KINDS`, in the
    order of their keys. A card carries its store date as of this analysis when it was recorded."""
    from daodan.core import project_file
    dates = {}
    if kind in (None, "card"):
        dates = dict(db.execute(
            "SELECT d.key, d.value FROM revisions JOIN analyses USING (analysis_id),"
            " json_each(config_json, '$.card_updated_at') AS d WHERE rev = ? AND d.type = 'text'",
            (project_file.head(db) if rev is None else rev,)))
    found = []
    for row in project_file.state(db, rev).values():
        fields = row["fields"]
        if row["kind"] != "record" or fields["kind"] not in KINDS or kind not in (None, fields["kind"]):
            continue
        if fields["kind"] == "zap":
            payload = saved_zap(fields["payload"])
            if payload is None:
                continue
            key = fields["payload"]["identity"]["key"]
        else:
            payload = dict(fields["payload"])
            key = (payload.pop("identity", None) or {}).get("key")
        found.append({"id": row["id"], "kind": fields["kind"], "key": key, "payload": payload,
                      "provenance": row["provenance"], "sources": row["sources"],
                      **({"updated_at": dates[key]} if fields["kind"] == "card" and isinstance(key, str) and key in dates else {})})
    return sorted(found, key=lambda item: str(item["key"]))


def choices(kind: str) -> dict[str, list[str]]:
    """The closed lists a field of `kind` is chosen from, as the store's own module names them: a flow card's type
    (`flows.CARD_TYPES`), a node's type (`system_map.NODE_TYPES`), a flow's types (`system_map.FLOW_TYPES`, one or more),
    a decision's disposition (`flow_paths.DISPOSITIONS`)."""
    from daodan.core import flow_paths, flows, system_map
    return {"flow_card": {"type": list(flows.CARD_TYPES)}, "map_node": {"type": list(system_map.NODE_TYPES)},
            "map_flow": {"types": list(system_map.FLOW_TYPES)},
            "entry_review": {"disposition": list(flow_paths.DISPOSITIONS)}}.get(kind, {})


def checked(fields: dict | None, pointer: str, value, *, siblings=(), flow_card=None):
    """The value a person writes in the field `pointer` (`/payload/<name>`) of the record whose fields are `fields`
    (`project_file.read`), as the record's store would take it, or ValueError. Only the fields of `EDITABLE`, each by
    the rule of the module that writes the store:

    - a card whole, with the value in place, by `card_store.validate_card`;
    - a node of the system map whole by `system_map._node`, its name by `registry_name_problem` and, among the other
      nodes (`siblings`, their payloads), by the rule that no two share a name (`system_map.key`);
    - a flow's name by `system_map._text`, `flow_name_problem` and the same rule among the other flows; its intent and
      outcome as short texts, its types as one or more of `system_map.FLOW_TYPES`;
    - a flow card's name as a short text and its type as one of `flows.CARD_TYPES`; its text by `flow_card` (the
      card in, the card out or ValueError: `MapService.check_flow_card`, which checks each line against the flow's
      steps), since the project file keeps no flow's steps. Without it the text is refused with the cause;
    - a decision on an entry by `flow_paths.review_reason` and `flow_paths.DISPOSITIONS`."""
    from jsonpointer import JsonPointer
    if not isinstance(fields, dict) or fields.get("kind") not in EDITABLE:
        raise ValueError("the object is not an active record")
    kind, parts = fields["kind"], JsonPointer(pointer).parts
    if len(parts) != 2 or parts[0] != "payload" or parts[1] not in EDITABLE[kind]:
        raise ValueError(f"{pointer} of a {kind} is not changed by hand: {', '.join(EDITABLE[kind]) or 'none'} are")
    name, payload = parts[1], fields["payload"]
    if kind == "card":
        card = {key: item for key, item in {**payload, name: value}.items() if key in EDITABLE["card"]}
        return card_store.validate_card(card)[name]
    if kind == "entry_review":
        from daodan.core import flow_paths
        if name == "reason":
            return flow_paths.review_reason(value)
        if value not in flow_paths.DISPOSITIONS:
            raise ValueError(f"a disposition is one of {', '.join(flow_paths.DISPOSITIONS)}")
        return value
    from daodan.core import system_map
    where = f"a {kind}"
    if kind == "flow_card":
        if name == "type":
            if value not in choices(kind)["type"]:
                raise ValueError(f"a flow card's type is one of {', '.join(choices(kind)['type'])}")
            return value
        if name == "name":
            return system_map._text({name: value}, name, where)
        if flow_card is None:
            raise ValueError("a flow card's text is checked against the flow's steps: open the analysis of the project")
        card = {key: payload.get(key) for key in ("name", "type", "text")}
        return flow_card({**card, "text": value})["text"]
    if kind == "map_node":
        node = system_map._node({key: item for key, item in {**payload, name: value}.items() if key in system_map._NODE_FIELDS})
        problem = system_map.registry_name_problem(node["name"], node.get("registry"))
        if problem:
            raise ValueError(f"node {node['name']}: {problem}")
        _unique(node["name"], siblings, "node")
        return node[name]
    if name == "types":
        types = system_map._texts({name: value}, name, where)
        if not types or any(item not in system_map.FLOW_TYPES for item in types):
            raise ValueError(f"{where}: types are one or more of {', '.join(system_map.FLOW_TYPES)}")
        return types
    text = system_map._text({name: value}, name, where)
    if name == "name":
        if problem := system_map.flow_name_problem(text):
            raise ValueError(f"flow {text}: {problem}")
        _unique(text, siblings, "flow")
    return text


def _unique(name: str, siblings, what: str) -> None:
    """No two nodes, or two flows, of the system map share a name as compared (`system_map.key`), as the map refuses."""
    from daodan.core import system_map
    if any(system_map.key(other.get("name", "")) == system_map.key(name) for other in siblings):
        raise ValueError(f"{what} name {name} repeats another {what} of the system map")
