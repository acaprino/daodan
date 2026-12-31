"""The rows of a project file revision from the map's envelope (`daodan/visual@1`) and from the snapshot's
inventory (`docs/specs/project-file.md`, «Project file»). No access to the project file: `project_file` writes
what this module gives.

A row here is a `project_file` row that names itself and the objects it points at by their identity key (`key`, the
envelope's `ref` and the keys derived from it) instead of an object id; `assign` gives the ids.
"""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from pathlib import Path

from daodan.core import edge_view, flow_evidence, node_model
from daodan.core.module_taxonomy import from_legacy_type
from daodan.core.project_file import PRODUCER_FIELDS, REFERENCES

__all__ = ["POLICY", "PRODUCER", "assign", "from_envelope", "inventory", "reconcile", "source", "to_envelope", "tree_sha256"]

PRODUCER = "daodan/visual@1"
POLICY = "daodan/inventory@1"
TECHNOLOGIES = "group:technologies"  # visual.TECHNOLOGIES, not imported: visual reads snapshots and registries
STATUS = {None: "confermato", "confirmed": "confermato", "inferred": "dedotto", "incomplete": "incompleto"}
STATUS_BACK = {"confermato": "confirmed", "dedotto": "inferred", "incompleto": "incomplete"}
POSITION = {None: "interno", "internal": "interno", "external": "esterno"}
POSITION_BACK = {"interno": "internal", "esterno": "external", "non visto": "external"}
GRADE_BACK = {"confermato": "confirmed", "dedotto": "inferred", "incerto": "uncertain", "osservato": "observed", "dichiarato": "declared"}
DESCRIPTIVE = ("gaps", "languages", "technologies", "libraries", "resolved_libraries", "installed_libraries",
               "surface", "ui_kind", "technology", "root")
SOURCES = ("generators",)  # kept with the attributes; `field_provenance` is the row's `sources` (`_field_sources`)
MODULE_CLASSIFICATION = ("module_category", "module_kind", "surfaces", "runnable")
FLOW_FIELDS = ("entry_kind", "site", "column", "event", "shape", "complete", "addresses", *SOURCES)
PROOFS = ("grades", "observed", "handler_confidence")
STEP_FIELDS = ("site", "route", "origin", "generators", "resolver", "conflict", "profile_site", "condition", *PROOFS)
RELATION_ATTRS = (*PROOFS, "counts", "link_type", "key", "origin", *SOURCES, "conflict", "profile_site", "condition",
                  "control_name", "control_role", "event", "opened_by")  # the last four: a press's `attiva` (`visual._ui_nodes`)


def _site(site: str) -> dict:
    """`{kind, locator, start_line}` of a site `path:line` (an identifier, no grammar: split at its last colon, as
    `visual._site`)."""
    path, _, line = site.rpartition(":")
    return {"kind": "source", "locator": path, "start_line": int(line)} if line.isdigit() and int(line) >= 1 \
        else {"kind": "source", "locator": site}


def _evidence(items) -> list[dict]:
    """Keep source sites and symbolic references to a record of the same analysis."""
    out = []
    for item in items:
        if item.get("kind") == "artifact":
            target = "record_key" if "record_key" in item else "record_version"
            out.append({"kind": "artifact", "locator": item["locator"], target: item[target]})
        elif item.get("path"):
            site = {"kind": "source", "locator": item["path"]}
            if isinstance(item.get("line"), int) and item["line"] >= 1:
                site["start_line"] = item["line"]
            out.append(site)
    return out


def _identity(key: str) -> dict:
    return {"producer": PRODUCER, "key": key}


def _field_sources(item: dict) -> dict:
    """The producers the envelope names for the fields of `item` (`field_provenance`), as a row's `sources`. A choice
    made by hand is not one: the project file reads it from its own edits (`project_file.edit_details`)."""
    return {field: {key: info[key] for key in PRODUCER_FIELDS if info.get(key)}
            for field, info in (item.get("field_provenance") or {}).items() if info.get("origin") != "manual"}


def _site_meta_key(item: dict) -> str:
    return f"{item['path']}:{item.get('line') or ''}"


def from_envelope(envelope: dict, hashes: dict[str, str] | None = None) -> list[dict]:
    """The rows of one revision from an envelope built with `symbols=False`: a node per entity, an edge per
    relation, per logical membership (`member`) and per step of a flow, a flow with its profile variants (or one
    default variant when unprofiled), and a gap per entity a gap of the envelope names. `hashes` (path -> SHA-256 of
    the inventory) puts each file's digest in its identity, which recognises it after a rename."""
    hashes = hashes or {}
    entities = {item["ref"]: item for item in envelope["entities"]}
    rows: list[dict] = []
    # Gap text remains editable in its own columns. Share typed context across the map, traces and profiles
    # using the project's existing versioned artifact references, including on files with the original DDL.
    contexts = set()

    def add_gap(key, subject, gap):
        reason = gap["reason"]
        evidence = [_site(gap["site"])] if gap.get("site") else []
        detail = flow_evidence.details(gap)
        if len(gap.get("refs") or ()) > 1:
            detail["subjects"] = gap["refs"]
        if detail:
            record = "gap_context:" + hashlib.sha256(json.dumps(detail, sort_keys=True).encode()).hexdigest()
            if record not in contexts:
                contexts.add(record)
                rows.append({"key": record, "kind": "record", "provenance": "analysis",
                             "fields": {"kind": "gap_context", "payload": {"identity": _identity(record), "gap": detail}}})
            evidence.append({"kind": "artifact", "locator": "/gap", "record_key": record})
        rows.append({"key": key, "kind": "gap", "provenance": "analysis", "evidence": evidence,
                     "fields": {"subject_id": subject, "description": reason,
                                "cause": gap.get("cause") or reason, "remedy": gap.get("remedy")}})

    # The parent is the physical membership: the folder that holds an entity, or the group «Tecnologie»; every other
    # membership (a logical module, a build unit) is a `member` edge from the member to its group.
    parents: dict[str, str] = {}
    members = {}  # (member, group) once: two units with one ref, or a file a unit lists twice, are one membership
    for item in envelope["memberships"]:
        member, group = item["member"], item["group"]
        if member not in parents and (group == TECHNOLOGIES or (item["view"] == "physical" and group.startswith("directory:"))):
            parents[member] = group
        elif parents.get(member) != group:
            members[member, group] = None
    for ref, entity in entities.items():
        identity = _identity(ref)
        if entity["type"] == "file":
            identity["path"] = entity["path"]
            if entity["path"] in hashes:
                identity["sha256"] = hashes[entity["path"]]
        provenance = entity.get("provenance") or "analysis"
        status = entity.get("status")
        if provenance == "proposed" and status is None:
            status = "inferred"
        if status not in STATUS:
            raise ValueError(f"{ref}: stato sconosciuto {status!r}")
        catalog = entity.get("mark") or (ref.split(":", 1)[1] if entity["type"] in ("external", "technology") else None)
        rows.append({"key": ref, "kind": "node", "provenance": provenance, "evidence": _evidence(entity.get("evidence", ())),
                     **({"version_producer": entity["version_producer"]} if entity.get("version_producer") else {}),
                     "sources": _field_sources(entity),
                     "fields": {"parent_id": parents.get(ref), "name": entity["name"], "species": entity["species"],
                                "position": POSITION[entity.get("location")], "status": STATUS[status],
                                "abstraction": "concreto" if entity.get("concrete", True) else "astratto",
                                "catalog_id": catalog,
                                "attributes": {"identity": identity,
                                               **{key: entity[key] for key in ("description", *DESCRIPTIVE, *SOURCES)
                                                  if entity.get(key) not in (None, "", [])},
                                               **{key: entity[key] for key in MODULE_CLASSIFICATION
                                                  if key in entity and entity[key] is not None}}}})
    for relation in envelope["relations"]:
        if relation["kind"] == "contains" and parents.get(relation["target"]) == relation["source"]:
            continue  # the parent says it
        site_meta = {
            _site_meta_key(ev): {k: ev[k] for k in ("resolver", "conflict") if k in ev}
            for ev in relation.get("evidence", ())
            if ev.get("path") and ("resolver" in ev or "conflict" in ev)
        }
        attributes = {"identity": _identity(relation["ref"]),
                      **{key: relation[key] for key in RELATION_ATTRS if key in relation},
                      **({"site_meta": site_meta} if site_meta else {})}
        rows.append({"key": relation["ref"], "kind": "edge", "provenance": relation.get("provenance") or "analysis",
                     "evidence": _evidence(relation.get("evidence", ())), "sources": _field_sources(relation),
                     "fields": {"source_id": relation["source"], "target_id": relation["target"], "kind": relation["kind"],
                                "grade": relation.get("status") or "confirmed", "profile": relation.get("profile"),
                                "attributes": attributes}})
    for member, group in members:
        key = f"member:{member}->{group}"
        rows.append({"key": key, "kind": "edge", "provenance": "analysis",
                     "fields": {"source_id": member, "target_id": group, "kind": "member", "grade": "confirmed",
                                "profile": None, "attributes": {"identity": _identity(key)}}})
    step_edges: set[str] = set()
    for flow in envelope["flows"]:
        ref = flow["ref"]
        coverage = {v["profile"]: v["complete"] for v in flow.get("variants", ())
                    if v.get("profile") and "complete" in v}
        rows.append({"key": ref, "kind": "flow", "provenance": flow.get("provenance") or "analysis",
                     "sources": _field_sources(flow),
                     "fields": {"name": flow.get("label") or entities[flow["entry"]]["name"], "feature_id": None,
                                "attributes": {"identity": _identity(ref),
                                               **({"profile_coverage": coverage} if coverage else {}),
                                               **{key: flow[key] for key in FLOW_FIELDS if key in flow}}}})
        variant_specs = flow.get("variants") or [
            {"name": "predefinita", "profile": None, "condition": None, "steps": flow["steps"]}
        ]
        for vspec in variant_specs:
            v_profile = vspec.get("profile")
            variant = f"{ref}#variant:{v_profile}" if v_profile else f"{ref}#variant"
            step_prefix = variant if v_profile else ref
            v_steps = vspec.get("steps") or ()
            rows.append({"key": variant, "kind": "variant", "provenance": "analysis",
                         "fields": {"flow_id": ref, "name": vspec.get("name") or (v_profile or "predefinita"),
                                    "profile": v_profile, "condition": vspec.get("condition")},
                         "endpoints": [{"role": "entry", "node_id": flow["entry"]}]})
            for number, gap in enumerate(vspec.get("gaps", ())):
                add_gap(f"{variant}#gap:{number}", variant, gap)
            for order, step in enumerate(v_steps):
                if step["type"] == "stessa informazione":  # an arrow of the map, never the verb of a step
                    raise ValueError(f"{ref}: a step does not walk a stessa informazione arrow")
                grade = node_model.step_status(step)
                s_profile = step.get("profile")
                edge = (f"step:{step['type']}:{grade}:{step['source']}->{step['target']}@{step.get('site')}"
                        + (f"#{s_profile}" if s_profile else "") + (" conflict" if step.get("conflict") else ""))
                if edge not in step_edges:  # two steps may walk the same edge
                    step_edges.add(edge)
                    ev = []
                    if step.get("site"):
                        ev.append(_site(step["site"]))
                    if step.get("profile_site"):
                        psite = _site(step["profile_site"])
                        if psite not in ev:
                            ev.append(psite)
                    rows.append({"key": edge, "kind": "edge", "provenance": "analysis",
                                 "evidence": ev,
                                 "fields": {"source_id": step["source"], "target_id": step["target"], "kind": step["type"],
                                            "grade": grade, "profile": s_profile,
                                            "attributes": {"identity": _identity(edge),
                                                           **{key: step[key] for key in STEP_FIELDS if key in step}}}})
                following = order + 1 < len(v_steps)
                rows.append({"key": f"{step_prefix}#step:{order}", "kind": "step", "provenance": "analysis",
                             "fields": {"variant_id": variant, "display_order": order, "label": step["type"]},
                             "edges": [edge], "transitions": [{"to_step_id": f"{step_prefix}#step:{order + 1}"}] if following else []})
        for number, gap in enumerate(flow.get("gaps", ())):
            add_gap(f"{ref}#gap:{number}", ref, gap)
    number = 0
    for gap in envelope["gaps"]:
        for subject in dict.fromkeys(gap.get("refs") or [None]):
            if subject is not None and subject not in entities:
                item = {**gap, "reason": f"{gap['reason']} ({subject})", "cause": gap.get("cause") or gap["reason"]}
                add_gap(f"gap:{number}", None, item)
            else:
                add_gap(f"gap:{number}", subject, gap)
            number += 1
    if envelope.get("passive"):
        from daodan.core import project_records
        rows.extend(project_records.zap(report) for report in envelope["passive"])
    return rows


def assign(rows: list[dict], ids: dict[str, str]) -> list[dict]:
    """The rows with their object `id` and object ids in place of the keys they point at: the id `ids` gives a key,
    else a new UUID. A key no row has and `ids` does not give is an error."""
    ids = dict(ids)
    for row in rows:
        ids.setdefault(row["key"], str(uuid.uuid4()))

    def ref(key):
        if key is None:
            return None
        if key not in ids:
            raise ValueError(f"riferimento a un oggetto sconosciuto: {key}")
        return ids[key]

    out = []
    for row in rows:
        new = {**row, "id": ids[row["key"]],
               "fields": {**row["fields"], **{name: ref(row["fields"].get(name)) for name in REFERENCES[row["kind"]]}}}
        if row.get("evidence"):
            new["evidence"] = [{**item, "record_id": ref(item["record_key"])} if "record_key" in item else item
                               for item in row["evidence"]]
        if "endpoints" in row:
            new["endpoints"] = [{**item, "node_id": ref(item["node_id"])} for item in row["endpoints"]]
        if "edges" in row:
            new["edges"] = [ref(item) for item in row["edges"]]
        if "transitions" in row:
            new["transitions"] = [{**item, "to_step_id": ref(item["to_step_id"])} for item in row["transitions"]]
        out.append(new)
    return out


def tree_sha256(hashes: dict[str, str]) -> str:
    """The perimeter's digest of `docs/specs/project-file.md`, «`source_snapshots`»: in binary order of the UTF-8 relative paths, for each file the
    path's length in bytes (unsigned 64-bit big endian), the path and the binary SHA-256 of its bytes; the lowercase
    hexadecimal SHA-256 of the whole."""
    digest = hashlib.sha256()
    for encoded, path in sorted((path.encode("utf-8"), path) for path in hashes):
        digest.update(len(encoded).to_bytes(8, "big"))
        digest.update(encoded)
        digest.update(bytes.fromhex(hashes[path]))
    return digest.hexdigest()


def _listed(manifest: Path) -> tuple[dict[str, str], object]:
    from daodan.core.snapshot_store import open_snapshot
    with open_snapshot(Path(manifest)) as store:
        return {path: row["raw_hash"] for path, row in store.iter_listed()}, store.get("scope")


def inventory(manifest: Path) -> dict[str, str]:
    """Path -> SHA-256 of the bytes read, for every file the snapshot's inventory lists."""
    return _listed(manifest)[0]


def source(manifest: Path, commit: str | None = None, committed_at: str | None = None,
           repository_uri: str | None = None) -> dict:
    """The `source_snapshots` row of the snapshot at `manifest`: the commit and its date when the checkout has them,
    and always the perimeter's digest with the inventory policy and the header's `scope`."""
    hashes, scope = _listed(manifest)
    return {"repository_uri": repository_uri, "git_commit": commit, "git_committed_at": committed_at if commit else None,
            "tree_sha256": tree_sha256(hashes),
            "inventory_policy": json.dumps({"policy": POLICY, "scope": scope}, sort_keys=True)}


# ---------------------------------------------------------------------------------------------------------------
# The same node at the next analysis (`docs/specs/project-file.md`, «Recognising the same node at re-analysis»)


KEYED = {"node": ("nodes", "attributes_json"), "flow": ("flows", "attributes_json"),
         "record": ("technical_records", "payload_json")}  # the kinds recognised by key, and where the key is kept


def _key(row: dict) -> str | None:
    """The identity key of a node, a flow or a record (`project_records`); None for a row that has none."""
    held = row["fields"].get("payload" if row["kind"] == "record" else "attributes")
    identity = held.get("identity") if isinstance(held, dict) else None
    return identity.get("key") if isinstance(identity, dict) else None


def _unplaced(key: str) -> tuple[str, list[int]] | None:
    """The key of a symbol without the lines its name holds, and those lines: a function with no name of its own is
    called after its place, `function@<line>:<column>` (`languages/semantic.py`; an identifier, no grammar). None when
    it holds none."""
    path, _, name = key.partition("::")
    lines: list[int] = []
    unplaced = re.sub(r"@(\d+):", lambda found: lines.append(int(found[1])) or "@:", name)
    return (f"{path}::{unplaced}", lines) if lines else None


def _signature(row: dict) -> tuple:
    """What identifies an object that is no node or flow once the objects it points at are reconciled: an edge by
    its ends, kind, profile and the attributes its key carries (a press's control name and event, which set apart
    two controls between the same two screens), never by its grade: an edge that goes from deduced to confirmed is
    the same edge, with a new version; a variant by flow and profile; a step by variant, first edge and
    order among the steps of that variant on that edge; a gap by subject and text."""
    fields = row["fields"]
    if row["kind"] == "edge":
        attributes = fields.get("attributes") or {}
        return ("edge", fields["source_id"], fields["target_id"], fields["kind"], fields.get("profile"),
                *(json.dumps(attributes.get(key), sort_keys=True)
                  for key in ("link_type", "key", "conflict", "site",
                              *(("control_name", "event") if fields["kind"] == "attiva" else ()))))
    if row["kind"] == "variant":
        return ("variant", fields["flow_id"], fields.get("profile"))
    if row["kind"] == "gap":
        return ("gap", fields.get("subject_id"), fields["description"], fields["cause"])
    raise ValueError(row["kind"])


def _step_signatures(rows: list[dict], ids) -> dict:
    """Signature -> row for the steps of `rows`, their variant and edges read through `ids` (key -> id, or the
    identity for rows that already have ids)."""
    out, seen = {}, {}
    for row in sorted((row for row in rows if row["kind"] == "step"), key=lambda row: row["fields"]["display_order"]):
        variant, edge = ids(row["fields"]["variant_id"]), ids(row["edges"][0]) if row["edges"] else None
        occurrence = seen[variant, edge] = seen.get((variant, edge), -1) + 1
        out[("step", variant, edge, occurrence)] = row
    return out


def _returned(db, head: int, wanted: list[tuple[str, str]]) -> dict[tuple[str, str], str]:
    """(kind, key) -> the id of the node, flow or record that had that key and is not active at `head`, for the keys
    of `wanted`: an object the analysis took away and brings again is the same object, so it takes its id back and its
    history goes on. Of several that had the key, the one that ended last; an object that had several of the keys, as a
    line moved, takes the last. One read of each table, whatever the number of keys."""
    wanted = set(wanted)
    last: dict[str, tuple[int, str, str]] = {}  # id -> (ended, kind, key)
    for kind, (table, column) in KEYED.items() if wanted else ():
        for object_id, key, ended in db.execute(
                f"SELECT v.object_id, json_extract(t.{column}, '$.identity.key'), max(v.until_rev)"
                f" FROM versions AS v JOIN {table} AS t USING (version_id)"
                f" WHERE v.until_rev IS NOT NULL AND v.until_rev <= ? AND NOT EXISTS (SELECT 1 FROM versions AS w"
                f" WHERE w.object_id = v.object_id AND w.from_rev <= ? AND (w.until_rev IS NULL OR ? < w.until_rev))"
                f" GROUP BY v.object_id, 2", (head, head, head)):
            if (kind, key) in wanted:
                last[object_id] = max(last.get(object_id, (0, "", "")), (ended, kind, key))
    return {(kind, key): object_id for object_id, (_, kind, key) in sorted(last.items(), key=lambda item: (item[1][0], item[0]))}


def reconcile(db, head: int, rows: list[dict], hashes: dict[str, str], unread=()) -> list[dict]:
    """The rows of a new analysis (`from_envelope`, by key) with the object ids of revision `head` they continue,
    before any diff: the same key and kind keep the id (a node, a flow, a record of `project_records`), also when the object was taken away by an earlier analysis and
    comes again (`_returned`); a file gone and one come with a digest equal and unique in
    both inventories (the head's files and `hashes`, path -> SHA-256 of the new inventory) keep it, with or without
    Git, and the symbols of a reconciled file follow it; a copy, whose original is still there, gets a new id; several
    candidates get no automatic match but a `technical_records` `identity_match` (new id, candidates, digest, keys)
    and a gap that names it. An edge, a variant, a step or a gap keeps its id only when its reconciled ends and the
    rest of its signature are the same (Git's similarity has no part). Grade is outside the signature. What the exact
    comparison leaves unmatched and is identified by a line (a symbol named after its place, the binding of a flow, the
    site of a call) follows a line shift in its file when it has one possible correspondence (`follow`). The nodes of
    the files of `unread` (paths a partial analysis did not read) stay as they are, with a gap, and so does what they
    need; so do the open identity proposals. A new observation gets a new UUID."""
    from daodan.core import project_file
    old = project_file.state(db, head)
    old_nodes = {row["id"]: row for row in old.values() if row["kind"] == "node"}
    old_files = {}  # path -> (id, digest)
    for object_id, row in old_nodes.items():
        identity = row["fields"]["attributes"].get("identity") or {}
        if identity.get("path") and _key(row) == f"file:{identity['path']}":
            old_files[identity["path"]] = (object_id, identity.get("sha256"))
    new_files = {row["fields"]["attributes"]["identity"]["path"]: row for row in rows
                 if row["kind"] == "node" and "path" in row["fields"]["attributes"].get("identity", {})}
    old_count, new_count = {}, {}
    for _, digest in old_files.values():
        old_count[digest] = old_count.get(digest, 0) + 1
    for digest in hashes.values():
        new_count[digest] = new_count.get(digest, 0) + 1
    vanished = {path: digest for path, (_, digest) in old_files.items() if path not in hashes and path not in new_files}
    renamed, proposals = {}, []  # old path -> new path; (new path, candidate old paths)
    for path in sorted(new_files):
        digest = hashes.get(path)
        if path in old_files or digest is None:
            continue
        candidates = sorted(old for old, found in vanished.items() if found == digest)
        if len(candidates) == 1 and old_count.get(digest) == 1 and new_count.get(digest) == 1:
            renamed[candidates[0]] = path
        elif candidates:
            proposals.append((path, candidates))
    keyed: dict[tuple, str] = {}  # (kind, key) -> old id, the keys of renamed files and their symbols translated
    for object_id, row in old.items():
        key = _key(row)
        if key is None or row["kind"] not in KEYED:
            continue
        for before, after in renamed.items():
            if key == f"file:{before}":
                key = f"file:{after}"
            elif key.startswith(f"symbol:{before}::"):
                key = f"symbol:{after}::{key[len(f'symbol:{before}::'):]}"
        keyed[row["kind"], key] = object_id
    returned = _returned(db, head, [(row["kind"], row["key"]) for row in rows
                                    if row["kind"] in KEYED and (row["kind"], row["key"]) not in keyed])
    ids: dict[str, str] = {}
    for row in rows:
        if row["kind"] in KEYED:
            slot = row["kind"], row["key"]
            if found := keyed.get(slot) or returned.get(slot):
                ids[row["key"]] = found

    def itself(value):
        return value

    def through(key):
        return ids.get(key, key)

    gone = project_file.taken_away(db)  # in the file for a person's choices alone: no analysis finds them any more

    def follow(kind, place):
        """A row that differs from an old one by its line alone keeps the id. `place` gives all the rest that identifies
        a row, and the line. A second candidate on either side makes the correspondence ambiguous, and nothing is
        matched; nor is a pair with an exact match of the same group between its two lines, as a shift equal to the
        distance between two rows leaves the first and the last."""
        settled = {*ids.values(), *gone}
        groups: dict = {}  # the rest -> (old rows left, new rows left, the lines of the exact matches), rows as (line, id)
        for row in old.values():
            if row["kind"] == kind and row["id"] not in settled and (found := place(row, itself)):
                groups.setdefault(found[0], ([], [], []))[0].append((found[1], row["id"]))
        for row in rows:
            if row["kind"] == kind and (found := place(row, through)):
                exact = row["key"] in ids
                groups.setdefault(found[0], ([], [], []))[2 if exact else 1].append(found[1] if exact else (found[1], row["key"]))
        for left, come, exact in groups.values():
            if len(left) == len(come) == 1:
                (was, object_id), (now, key) = left[0], come[0]
                if not any(min(was, now) < line < max(was, now) for line in exact):
                    ids[key] = object_id

    names = {object_id: key for (_, key), object_id in keyed.items()}
    entered = {row["fields"]["flow_id"]: end["node_id"] for row in (*old.values(), *rows) if row["kind"] == "variant"
               for end in row.get("endpoints") or () if end["role"] == "entry"}

    def placed(row, read):
        return _unplaced(names.get(row.get("id")) or row.get("key") or "")

    def bound(row, read):
        """A flow: the function it enters and the file, column, event and shape of its binding. Its name and its entry
        kind stay out, because a person can write them."""
        attrs = row["fields"].get("attributes") or {}
        place = _site(attrs.get("site") or "")
        if "start_line" not in place:
            return None
        return (read(entered.get(row.get("id") or row["key"])), place["locator"],
                *(attrs.get(key) for key in ("column", "event", "shape"))), place["start_line"]

    follow("node", placed)  # a flow enters a node: the nodes first
    follow("flow", bound)
    for row in rows:
        if row["kind"] in KEYED and row["key"] not in ids:
            ids[row["key"]] = str(uuid.uuid4())

    def mapped(row, read):
        fields = {**row["fields"], **{name: read(row["fields"].get(name)) for name in REFERENCES[row["kind"]]}}
        return _signature({**row, "fields": fields})

    def called(edge, read):
        """What identifies a call but the line of its site, which stays in the version."""
        fields = edge["fields"]
        attrs = fields.get("attributes") or {}
        site = attrs.get("site")
        place = _site(site) if isinstance(site, str) else {}
        if "start_line" not in place or not place["locator"]:
            return None
        at_file = {**fields, "attributes": {**attrs, "site": place["locator"]}}
        return (mapped({**edge, "fields": at_file}, read),
                json.dumps([attrs.get("route"), attrs.get("condition")], sort_keys=True)), place["start_line"]

    def match(kind):
        """Match exact signatures first, preferring the same grade when several edges share a signature."""
        olds, left = {}, []
        for row in old.values():
            if row["kind"] == kind:
                olds.setdefault(mapped(row, itself), []).append(row)
        for row in rows:
            if row["kind"] != kind:
                continue
            found = olds.get(mapped(row, through))
            if not found:
                left.append(row)
                continue
            same = next((index for index, one in enumerate(found)
                         if one["fields"].get("grade") == row["fields"].get("grade")), 0)
            ids[row["key"]] = found.pop(same)["id"]
        if kind == "edge" and left:
            follow(kind, called)
        for row in left:
            if row["key"] not in ids:
                ids[row["key"]] = str(uuid.uuid4())

    match("edge")
    match("variant")
    olds = _step_signatures(list(old.values()), itself)
    for signature, row in _step_signatures(rows, through).items():
        ids[row["key"]] = olds[signature]["id"] if signature in olds else str(uuid.uuid4())
    match("gap")
    for path, candidates in proposals:
        record = f"identity_match:{path}"
        rows = rows + [
            {"key": record, "kind": "record", "provenance": "identity", "evidence": [{"kind": "source", "locator": path}],
             "fields": {"kind": "identity_match",
                        "payload": {"new": ids[f"file:{path}"], "candidates": [old_files[item][0] for item in candidates],
                                    "keys": {"new": f"file:{path}", "candidates": [f"file:{item}" for item in candidates]},
                                    "sha256": hashes[path]}}},
            {"key": f"{record}#gap", "kind": "gap", "provenance": "identity",
             "fields": {"subject_id": record, "cause": "identity_match", "remedy": "confermare la corrispondenza",
                        "description": f"{path} può essere {' o '.join(candidates)}: serve una conferma"}}]
    out = assign(rows, ids)
    present = {row["id"] for row in out}
    kept = [row for row in old.values() if row["provenance"] == "identity" and row["id"] not in present]
    unread = set(unread)
    for object_id, row in old_nodes.items():
        path = (row["fields"]["attributes"].get("identity") or {}).get("path")
        if object_id not in present and path in unread:
            kept.append(row)
            out.append({"id": str(uuid.uuid4()), "kind": "gap", "provenance": "analysis",
                        "fields": {"subject_id": object_id, "description": f"{path} non è stato letto in questa analisi",
                                   "cause": "analisi parziale", "remedy": None}})
    return project_file.keep_needed(old, out, kept)


# ---------------------------------------------------------------------------------------------------------------
# Reading a project file back into the envelope (`daodan/visual@1`) so the app and explorer show it without a run


def _evidence_back(items, records) -> list[dict]:
    out = []
    for item in items:
        if item["kind"] == "artifact":
            version = item["record_version"]
            if version in records and records[version] is None:
                continue  # the associated tool record failed validation
            out.append({"kind": "artifact", "locator": item["locator"], "record_version": version,
                        **({"record_key": records[version]} if version in records else {})})
        elif item.get("locator"):
            out.append({"path": item["locator"], **({"line": item["start_line"]} if item.get("start_line") else {})})
    return out


def _site_back(items) -> str:
    for item in items:
        if item.get("kind") == "source" and item.get("locator"):
            return f"{item['locator']}:{item['start_line']}" if item.get("start_line") else item["locator"]
    return ""


def _entity_kind(species: str, ref: str, location: str, attrs: dict) -> tuple[str, str | None]:
    if species == "file":
        return "file", None
    if species == "cartella":
        return "directory", None
    if species == "simbolo":
        return "symbol", None
    if species == "tecnologia":
        return "technology", None
    if species == "gruppo":
        return "group", None
    if species == "store":
        return "store", attrs.get("node_type") or "store"
    if species == "dispositivo" and ref.startswith("dispositivo:"):
        return species, species  # UI devices live outside the project but belong in the UI view
    if location == "external":
        return "external", species
    if species == "modulo":
        prefix = ref.split(":", 1)[0]
        return ("build" if prefix == "build" else "component"), None
    if species == "funzionalità" and ref.startswith("feature:"):
        return "feature", species
    return species, species


def _sources(row: dict) -> dict:
    """The optional sources of a node, a relation or a flow of a project file: its `generators` and the producers of
    its fields, as the envelope's `field_provenance`."""
    result = {}
    generators = (row["fields"].get("attributes") or {}).get("generators")
    if isinstance(generators, list) and generators and all(isinstance(item, str) for item in generators):
        result["generators"] = generators
    if row.get("sources"):
        result["field_provenance"] = {field: dict(producer) for field, producer in row["sources"].items()}
    return result


def _reached_ends(step: dict) -> tuple:
    """A forward trace shows its barriers but never reaches their targets through them."""
    return (step["source"],) if edge_view.uncertainty(step) else (step["source"], step["target"])


def to_envelope(db) -> dict:
    """The `daodan/visual@1` envelope reconstructed from the head revision of a `.daodan` project file, so the app
    and explorer can view, search and edit a saved project file without a live checkout or analysis run."""
    from daodan.core import project_file, project_records
    head_rev = project_file.head(db)
    project_uuid, project_name = db.execute("SELECT project_uuid, name FROM project").fetchone()
    source = project_file.source_of(db)
    daodan_version, config_json, started_at = db.execute(
        "SELECT a.daodan_version, a.config_json, a.started_at FROM revisions AS r JOIN analyses AS a USING (analysis_id) WHERE r.rev = ?",
        (head_rev,),
    ).fetchone()
    config = json.loads(config_json) if config_json else {}
    rows = project_file.state(db, head_rev)
    records = {row["version_id"]: _key(row) for row in rows.values() if row["kind"] == "record" and _key(row)}
    passive, gaps = [], []
    for row in rows.values():
        if row["kind"] != "record" or row["fields"]["kind"] != "zap":
            continue
        report = project_records.saved_zap(row["fields"]["payload"])
        if report is None:
            records[row["version_id"]] = None
            gaps.append({"refs": [], **flow_evidence.gap({"reason": "passive_scan_not_finished"}, "link")})
        else:
            passive.append(report)
    opened_conflicts = {item["object_id"] for item in project_file.conflicts(db, head_rev) if item["open"]}
    edits = project_file.edit_details(db, head_rev)

    ref_of: dict[str, str] = {}
    used_refs: dict[str, set[str]] = {"node": set(), "flow": set()}
    for oid, row in rows.items():
        if row["kind"] not in used_refs:
            continue
        key = _key(row)
        ref = key if key and key not in used_refs[row["kind"]] else f"{row['kind']}:{oid}"
        used_refs[row["kind"]].add(ref)
        ref_of[oid] = ref

    entities: list[dict] = []
    known: set[str] = set()
    dir_files: dict[str, list[str]] = {}
    catalog_by_ref: dict[str, str] = {}
    marked: set[str] | None = None
    for oid, row in rows.items():
        if row["kind"] != "node":
            continue
        f = row["fields"]
        attrs = f.get("attributes") or {}
        identity = attrs.get("identity") or {}
        ref = ref_of[oid]
        species = f["species"]
        location = POSITION_BACK.get(f["position"], "internal")
        kind, node_type = _entity_kind(species, ref, location, attrs)
        entity: dict = {
            "ref": ref,
            "type": kind,
            "name": f["name"],
            "technical": f["name"],
            "description": attrs.get("description") or attrs.get("what") or "",
            "species": species,
            "location": location,
            "status": STATUS_BACK.get(f["status"], f["status"]),
            "concrete": f["abstraction"] == "concreto",
            "provenance": row["provenance"],
            "evidence": _evidence_back(row.get("evidence", ()), records),
            "gaps": [],
        }
        if "version_producer" in row:
            entity["version_producer"] = dict(row["version_producer"])
        if node_type is not None:
            entity["node_type"] = node_type
        if f.get("catalog_id"):
            catalog_by_ref[ref] = f["catalog_id"]
            if marked is None:
                from daodan.core import service_registry
                marked = service_registry.marked()
            if f["catalog_id"] in marked:
                entity["mark"] = f["catalog_id"]
        if kind == "file":
            entity["path"] = identity.get("path") or ref.removeprefix("file:")
        elif kind == "directory":
            entity["path"] = ref.removeprefix("directory:")
        for extra in DESCRIPTIVE:
            if attrs.get(extra):
                entity[extra] = attrs[extra]
        entity.update(_sources(row))
        if species == "modulo" or any(key in attrs for key in MODULE_CLASSIFICATION):
            cat = attrs.get("module_category") if attrs.get("module_category") is not None else attrs.get("category")
            mkind = attrs.get("module_kind") if attrs.get("module_kind") is not None else attrs.get("kind")
            surfs = attrs.get("surfaces")
            run = attrs.get("runnable")
            if cat is None and mkind is None and isinstance(attrs.get("type"), str):
                legacy = from_legacy_type(attrs["type"])
                if legacy is not None:
                    cat, mkind = legacy["category"], legacy["kind"]
                    if surfs is None:
                        surfs = legacy["surfaces"]
                    if not isinstance(run, bool):
                        run = legacy["runnable"]
            if cat is not None:
                entity["module_category"] = cat
            if mkind is not None:
                entity["module_kind"] = mkind
            if isinstance(surfs, list):
                entity["surfaces"] = list(surfs)
            if isinstance(run, bool):
                entity["runnable"] = run
        if oid in edits:
            project_file.mark_edits(entity, edits[oid], "name")
        if oid in opened_conflicts:
            entity["conflict"] = True
        entities.append(entity)
        known.add(ref)

        if species == "file":
            anc = f.get("parent_id")
            seen_anc: set[str] = set()
            while anc and anc in rows and anc not in seen_anc:
                seen_anc.add(anc)
                parent_row = rows[anc]
                if parent_row["kind"] != "node" or parent_row["fields"]["species"] != "cartella":
                    break
                dir_files.setdefault(anc, []).append(ref)
                anc = parent_row["fields"].get("parent_id")

    memberships: list[dict] = []
    seen_members: set[tuple[str, str, str]] = set()

    def add_membership(member: str, group: str, view: str) -> None:
        pair = (member, group, view)
        if member in known and group in known and pair not in seen_members:
            seen_members.add(pair)
            memberships.append({"member": member, "group": group, "view": view})

    relations: list[dict] = []
    for oid, row in rows.items():
        if row["kind"] != "node":
            continue
        parent_id = row["fields"].get("parent_id")
        if not parent_id or parent_id not in rows or parent_id not in ref_of:
            continue
        parent_species = rows[parent_id]["fields"]["species"]
        ref, parent_ref = ref_of[oid], ref_of[parent_id]
        if parent_species == "cartella":
            add_membership(ref, parent_ref, "physical")
            relations.append({"ref": f"contains:{parent_ref}->{ref}", "kind": "contains",
                              "source": parent_ref, "target": ref, "status": "confirmed", "evidence": []})
        else:
            add_membership(ref, parent_ref, "logical")

    for oid, row in rows.items():
        if row["kind"] != "edge":
            continue
        f = row["fields"]
        src, dst = ref_of.get(f["source_id"]), ref_of.get(f["target_id"])
        if not src or not dst or src not in known or dst not in known:
            continue
        if f["kind"] == "member":
            descendants = dir_files.get(f["source_id"])
            if descendants:
                for file_ref in descendants:
                    add_membership(file_ref, dst, "logical")
            else:
                add_membership(src, dst, "logical")
            continue
        edge_key = _key(row) or f"edge:{oid}"
        if edge_key.startswith("step:"):
            continue
        attrs = f.get("attributes") or {}
        ev_list = _evidence_back(row.get("evidence", ()), records)
        site_meta = attrs.get("site_meta") if isinstance(attrs.get("site_meta"), dict) else None
        if site_meta:
            ev_list = [{**ev, **site_meta.get(_site_meta_key(ev), {})} if ev.get("path") else ev for ev in ev_list]
        rel: dict = {
            "ref": edge_key,
            "kind": f["kind"],
            "provenance": row["provenance"],
            "source": src,
            "target": dst,
            "status": GRADE_BACK.get(f["grade"], f["grade"]),
            "evidence": ev_list,
        }
        if f.get("profile") is not None:
            rel["profile"] = f["profile"]
        for extra in RELATION_ATTRS:
            if extra in attrs and extra not in SOURCES:
                rel[extra] = attrs[extra]
        rel.update(_sources(row))
        if oid in edits:
            project_file.mark_edits(rel, edits[oid], "kind")
        relations.append(rel)

    variants_by_flow: dict[str, list[dict]] = {}
    steps_by_variant: dict[str, list[dict]] = {}
    flow_gaps: dict[str, list[dict]] = {}
    contexts = {row["version_id"]: row["fields"]["payload"] for row in rows.values()
                if row["kind"] == "record" and row["fields"]["kind"] == "gap_context"}
    grouped = {}
    for row in rows.values():
        if row["kind"] == "variant":
            variants_by_flow.setdefault(row["fields"]["flow_id"], []).append(row)
        elif row["kind"] == "step":
            steps_by_variant.setdefault(row["fields"]["variant_id"], []).append(row)
        elif row["kind"] == "gap":
            fields = row["fields"]
            subject = fields.get("subject_id")
            evidence = row.get("evidence", ())
            version = next((ev.get("record_version") for ev in evidence
                            if ev["kind"] == "artifact" and ev["locator"] == "/gap"), None)
            payload = contexts.get(version)
            context = payload.get("gap") if isinstance(payload, dict) else None
            item = flow_evidence.details(context) if isinstance(context, dict) else {}
            item["reason"] = fields["description"]
            if fields.get("cause") and fields["cause"] != item["reason"]:
                item["cause"] = fields["cause"]
            if fields.get("remedy"):
                item["remedy"] = fields["remedy"]
            site = _site_back(evidence)
            if rows.get(subject, {}).get("kind") in ("flow", "variant"):
                flow_gaps.setdefault(subject, []).append({"site": site, **item})
                continue
            if site:
                item["site"] = site
            refs = [ref_of[subject]] if subject in ref_of and ref_of[subject] in known else []
            # Reassemble multi-subject diagnostics only from live references with matching editable text.
            if refs and isinstance(context, dict) and context.get("subjects"):
                key = version, site, item["reason"], item.get("cause"), item.get("remedy")
                if key in grouped and refs[0] not in grouped[key]:
                    grouped[key].extend(refs)
                    continue
                grouped[key] = refs
            gaps.append({"refs": refs, **item})

    def _variant_steps(variant_row: dict, places: dict[int, int] | None = None) -> list[dict]:
        """The steps the envelope can show; `places` takes the place, from 1, of each step's `display_order`."""
        out_steps: list[dict] = []
        ordered = sorted(steps_by_variant.get(variant_row["id"], ()), key=lambda s: s["fields"]["display_order"])
        for step in ordered:
            edge_ids = step.get("edges") or ()
            if not edge_ids or edge_ids[0] not in rows:
                continue
            edge = rows[edge_ids[0]]
            ef = edge["fields"]
            esrc, edst = ref_of.get(ef["source_id"]), ref_of.get(ef["target_id"])
            if not esrc or not edst or esrc not in known or edst not in known:
                continue
            eattrs = ef.get("attributes") or {}
            step_label = eattrs.get("data") or step["fields"].get("label")
            item: dict = {
                "source": esrc,
                "target": edst,
                "type": ef["kind"],
                "origin": eattrs.get("origin") or edge["provenance"],
                "site": eattrs.get("site") or _site_back(edge.get("evidence", ())),
                "confidence": GRADE_BACK.get(ef["grade"], ef["grade"]),
                **({"label": step_label} if step_label and step_label != ef["kind"] else {}),
                **({"profile": ef["profile"]} if ef.get("profile") is not None else {}),
            }
            for extra in ("route", "generators", "resolver", "conflict", "profile_site", "condition", *PROOFS):
                if extra in eattrs:
                    item[extra] = eattrs[extra]
            out_steps.append(item)
            if places is not None:
                places[step["fields"]["display_order"]] = len(out_steps)
        return out_steps

    def _succession(declared: object, places: dict[int, int]) -> list[dict]:
        """The declared succession by place; a step that leads to one the envelope lacks is again to verify."""
        out = []
        try:
            for item in declared:
                if item["step"] not in places:
                    continue
                here = {"step": places[item["step"]]}
                followers = item.get("next")
                if followers is not None and all(follower["to"] in places for follower in followers):
                    here["next"] = [{"to": places[follower["to"]],
                                     **{key: follower[key] for key in ("when", "else", "gap") if key in follower},
                                     "site": follower["cite"]} for follower in followers]
                out.append(here)
        except (AttributeError, KeyError, TypeError):
            return []  # another program's attribute of the same name declares nothing here
        return out

    from daodan.core import profile_flows
    flows: list[dict] = []
    for oid, row in rows.items():
        if row["kind"] != "flow":
            continue
        f = row["fields"]
        attrs = f.get("attributes") or {}
        ref = ref_of[oid]
        variants = sorted(
            variants_by_flow.get(oid, ()),
            key=lambda v: (v["fields"].get("profile") is not None, v["fields"].get("profile") or "", v["fields"]["name"]),
        )
        profile_variants = [v for v in variants if v["fields"].get("profile") is not None]
        default_variant = next((v for v in variants if v["fields"].get("profile") is None), variants[0] if variants else None)
        entry_ref = None
        if default_variant is not None:
            for ep in default_variant.get("endpoints", ()):
                if ep.get("role") == "entry" and ep.get("node_id") in ref_of:
                    entry_ref = ref_of[ep["node_id"]]
                    break
        rebuilt_variants: list[dict] = []
        places: dict[int, int] = {}
        if profile_variants:
            flow_steps = []
            seen_step_keys: set[tuple] = set()
            for vrow in profile_variants:
                vf = vrow["fields"]
                v_steps = _variant_steps(vrow)
                v_nodes: list[str] = [entry_ref] if entry_ref else []
                for st in v_steps:
                    for end in _reached_ends(st):
                        if end not in v_nodes:
                            v_nodes.append(end)
                    skey = (st["source"], st["target"], st["type"], st["site"], st.get("profile"))
                    if skey not in seen_step_keys:
                        seen_step_keys.add(skey)
                        flow_steps.append(st)
                coverage = attrs.get("profile_coverage")
                state = coverage.get(vf["profile"]) if isinstance(coverage, dict) else None
                local_gaps = flow_gaps.get(vrow["id"], [])
                rebuilt_variants.append({
                    **({"complete": state is True and not local_gaps, "gaps": local_gaps}
                       if isinstance(state, bool) or local_gaps else {}),
                    "name": vf["name"],
                    "profile": vf["profile"],
                    "condition": vf.get("condition"),
                    "nodes": v_nodes,
                    "steps": v_steps,
                })
        else:
            flow_steps = _variant_steps(default_variant, places) if default_variant is not None else []
        if entry_ref is None and flow_steps:
            entry_ref = flow_steps[0]["source"]
        if entry_ref is None or entry_ref not in known:
            continue
        nodes_seen: list[str] = [entry_ref]
        for st in flow_steps:
            for end in _reached_ends(st):
                if end not in nodes_seen:
                    nodes_seen.append(end)
        divs = profile_flows.divergences(flow_steps) if rebuilt_variants else []
        # Only a flow whose succession was read in the source says it: the transitions of an analysis are its order.
        succession = _succession(attrs["succession"], places) if attrs.get("succession") else []
        flow_dict: dict = {
            "ref": ref,
            "provenance": row["provenance"],
            "entry": entry_ref,
            "entry_kind": attrs.get("entry_kind") or "azione",
            "complete": attrs.get("complete") is True and not flow_gaps.get(oid),
            "label": f["name"],
            "nodes": nodes_seen,
            "steps": flow_steps,
            **({"variants": rebuilt_variants} if rebuilt_variants else {}),
            **({"divergences": divs} if divs else {}),
            **({"succession": succession} if succession else {}),
            "gaps": flow_gaps.get(oid, []),
        }
        for extra in ("site", "column", "event", "shape", "addresses"):
            if extra in attrs:
                flow_dict[extra] = attrs[extra]
        flow_dict.update(_sources(row))
        if oid in edits:
            project_file.mark_edits(flow_dict, edits[oid], "label")
        if oid in opened_conflicts:
            flow_dict["conflict"] = True
        flows.append(flow_dict)

    profile_names = sorted(
        {rel["profile"] for rel in relations if rel.get("profile")}
        | {v["profile"] for fl in flows for v in (fl.get("variants") or ()) if v.get("profile")}
    )
    return {
        "schema": "daodan/visual@1",
        "meta": {
            "project_name": project_name,
            "project_uuid": project_uuid,
            "head_rev": head_rev,
            "created_at": started_at,
            "daodan_version": daodan_version,
            "repository_uri": source.get("repository_uri"),
            "git_commit": source.get("git_commit"),
            "git_committed_at": source.get("git_committed_at"),
            "snapshot_digest": source.get("tree_sha256") or (config.get("snapshot_digest") if isinstance(config, dict) else None),
            **({"pipeline": config["pipeline"]} if isinstance(config.get("pipeline"), dict) else {}),
        },
        "entities": entities,
        **({"passive": passive} if passive else {}),
        "relations": relations,
        "memberships": memberships,
        "flows": flows,
        **({"profiles": [{"profile": name, "tool": "", "declared_in": "", "units": []} for name in profile_names]}
           if profile_names else {}),
        "gaps": gaps,
        "technologies": _technologies(entities, relations, catalog_by_ref),
    }


def _technologies(entities: list[dict], relations: list[dict], catalog_by_ref: dict[str, str]) -> list[dict]:
    """Reconstruct the envelope's `technologies` stack list from technology/external nodes and module attributes."""
    sites_by_id: dict[str, list[dict]] = {}
    has_direct_site: set[tuple[str, str]] = set()
    for rel in relations:
        if rel["kind"] == "uses":
            if rel["target"].startswith("technology:"):
                ident = catalog_by_ref.get(rel["target"]) or rel["target"].removeprefix("technology:")
                sites_by_id.setdefault(ident, []).extend(rel.get("evidence") or ())
                if rel.get("evidence"):
                    has_direct_site.add((rel["source"], ident))
            elif rel["target"].startswith("external:"):
                ident = catalog_by_ref.get(rel["target"]) or rel["target"].removeprefix("external:")
                sites_by_id.setdefault(ident, []).extend(rel.get("evidence") or ())
                if rel.get("evidence"):
                    has_direct_site.add((rel["source"], ident))
    for entity in entities:
        ref = entity["ref"]
        if entity["type"] == "technology":
            ident = catalog_by_ref.get(ref) or ref.removeprefix("technology:")
            sites_by_id.setdefault(ident, []).extend(entity.get("evidence") or ())
        elif entity["type"] == "external" and ref in catalog_by_ref:
            sites_by_id.setdefault(catalog_by_ref[ref], []).extend(entity.get("evidence") or ())
        for lib in entity.get("libraries") or ():
            if isinstance(lib, dict) and lib.get("id") and lib.get("path"):
                site = {"path": lib["path"], **({"line": lib["line"]} if isinstance(lib.get("line"), int) else {})}
                sites_by_id.setdefault(lib["id"], []).append(site)
                has_direct_site.add((ref, lib["id"]))
        for ident in entity.get("technologies") or ():
            if isinstance(ident, str) and ident:
                bucket = sites_by_id.setdefault(ident, [])
                if (ref, ident) not in has_direct_site:
                    bucket.extend(entity.get("evidence") or ())
    if not sites_by_id:
        return []
    from daodan.core import service_registry
    registry = {entry["id"]: entry for entry in service_registry.load()["entries"]}
    marked = service_registry.marked()
    out: list[dict] = []
    for ident in sorted(sites_by_id):
        entry = registry.get(ident)
        if entry is None:
            continue
        category = entry.get("category") or ("service" if entry.get("kind") == "service" else "tool")
        seen: dict[tuple[str, int | None], dict] = {}
        for site in sites_by_id[ident]:
            path = site.get("path") if isinstance(site, dict) else None
            if path:
                line = site.get("line") if isinstance(site.get("line"), int) else None
                seen[(path, line)] = {"path": path, **({"line": line} if line else {})}
        evidence = list(seen.values())
        out.append({
            "id": ident,
            "name": entry["name"],
            "type": entry.get("type") or "altro",
            "category": category,
            **({"mark": ident} if ident in marked else {}),
            "paths": sorted({item["path"] for item in evidence}),
            "evidence": evidence,
        })
    return out
