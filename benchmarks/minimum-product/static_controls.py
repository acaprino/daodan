"""W1. Measure the Step 5 omission controls and the Step 6 syntax reader without a native tool."""
import argparse
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from inventory import git, pinned_checkout, put, table  # noqa: E402
from calls import labelled_site  # noqa: E402
from entry_measure import compare, site  # noqa: E402
from daodan.core import code_graph, edge_view, entries, snapshot  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402


def call_control(manifest, row):
    """Locate named calls in the one-file snapshot before any indexer runs. Simulate omissions separately."""
    path, language = row["file"], row["language"]
    with code_graph.Snapshot(manifest) as snap:
        sites = [(identity, span) for identity, rel, kind, _, _, span, parts, _ in snap.references(language)
                 if kind == "call" and labelled_site(row, rel, span, parts)]
        if len(sites) != 1:
            return {"result": "ambiguous-site" if sites else "missing-site"}
        identity, span = sites[0]
        index = code_graph.Index(snap.root)
        _, absent = code_graph.build(index, snap, language, {}, {})
        if row["scenario"] != "no-document":
            ref = absent[identity]
            return {"result": "located", "span": span, "lexical": ref["resolution"],
                    "empty_index": {"reason": ref["hole"], "targets": len(ref["ends"])}}
        index.documents[path] = []
        _, empty = code_graph.build(index, snap, language, {}, {})
        first, second = absent[identity], empty[identity]
        ok = (first["hole"] == "no-document" and second["hole"] == "no-occurrence"
              and not first["ends"] and not second["ends"])
        return {"result": "match" if ok else "mismatch", "absent": first["hole"], "empty": second["hole"]}


def paired_events():
    """Same handler, with and without binding its receiver. These probes are outside the real sample."""
    labels = [{"module": ".", "kind": "event", "site": "view.js:4", "value": "click",
               "method": "-", "handler": "open"}]
    for name, setup in (("direct", ""), ("bound", "this.open = this.open.bind(this);")):
        source = f"""class View {{
  init(button) {{
    {setup}
    button.addEventListener("click", this.open);
  }}
  open() {{}}
}}
"""
        with tempfile.TemporaryDirectory() as work:
            root = Path(work) / "source"
            put(root, "view.js", source.encode())
            manifest = root.parent / "manifest.sqlite"
            snapshot.read_project(root, manifest)
            events = [row for row in entries._stored_rows(manifest) if row.get("event")]
            yield {"kind": "probe", "case": name, **compare(labels, events, events)}


def interface_controls(directory, pins):
    """Classify a declaration and a concrete body separately at the pinned locations."""
    controls = table("interfaces.tsv")
    for label in table("calls.tsv"):
        if label["scenario"] == "direct" and label["language"] in ("csharp", "java", "kotlin"):
            path, line = label["admissible_or_examples"].rsplit(":", 1)
            controls.append({"case": label["case"], "file": path, "line": line,
                             "method": label["call"], "expected": "concrete"})
    for row in controls:
        case, path = row["case"], row["file"]
        checkout = pinned_checkout(directory, case, pins[case])
        with tempfile.TemporaryDirectory() as work:
            root = Path(work) / "source"
            put(root, path, git(checkout, "show", f"{pins[case]}:{path}"))
            manifest = root.parent / "manifest.sqlite"
            snapshot.read_project(root, manifest)
            with open_snapshot(manifest) as store:
                [(identity,)] = store.connection.execute(
                    "SELECT id FROM sem_declarations WHERE file=? AND name=? AND l0=?",
                    (path, row["method"], int(row["line"])))
                result = edge_view.classify_target_kind(store, identity)
            yield {"kind": "interface", **row, "commit": pins[case], "result": result}


def flow_citations(directory, pins):
    """D08.1. Each step of a flow quotes its line exactly at the pinned commit."""
    for row in table("flows.tsv"):
        case, (path, line) = row["case"], site(row["site"])
        source = git(pinned_checkout(directory, case, pins[case]), "show", f"{pins[case]}:{path}").decode()
        if row["has"] not in source.splitlines()[line - 1]:
            raise ValueError(f"{case}: {row['site']} does not hold {row['has']}")
        yield {"kind": "flow", "case": case, "commit": pins[case], "step": row["step"], "turn": row["turn"],
               "file": path, "line": line, "result": "located"}


def measure(directory):
    pins = {row["case"]: row["commit"] for row in table("cases.tsv") if row["languages"] != "-"}
    yield from flow_citations(directory, pins)
    yield from interface_controls(directory, pins)
    for row in table("calls.tsv"):
        kind = "omission" if row["scenario"] == "no-document" else "site"
        case, path = row["case"], row["file"]
        checkout = pinned_checkout(directory, case, pins[case])
        with tempfile.TemporaryDirectory() as work:
            root = Path(work) / "source"
            source = git(checkout, "show", f"{pins[case]}:{path}")
            put(root, path, source)
            manifest = root.parent / "manifest.sqlite"
            snapshot.read_project(root, manifest)
            result = call_control(manifest, row)
            if kind == "site":
                # Shift the site without changing its expression. Use a fresh manifest so that
                # a stale byte position cannot pass by reusing the old store.
                put(root, path, b"\n" + source)
                edited = root.parent / "after.sqlite"
                snapshot.read_project(root, edited)
                result["edited"] = call_control(edited, {**row, "line": int(row["line"]) + 1})
            yield {"kind": kind, **row, "commit": pins[case], **result}

    labels = [r for r in table("entries.tsv") if r["kind"] == "event"]
    for case in sorted({row["case"] for row in labels}):
        checkout = pinned_checkout(directory, case, pins[case])
        with tempfile.TemporaryDirectory() as work:
            manifest = Path(work) / "manifest.sqlite"
            snapshot.read_project(checkout, manifest)
            with open_snapshot(manifest) as store:
                revision = store.get("git") or {}
                if revision.get("commit") != pins[case][:12] or revision.get("dirty") is not False:
                    raise ValueError(f"{case}: need the clean reference at {pins[case]}")
            events = [row for row in entries._stored_rows(manifest) if row.get("event")]
            sample = [row for row in labels if row["case"] == case]
            yield {"kind": "events", "case": case, "commit": pins[case], **compare(sample, events, events)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkouts", type=Path, required=True)
    args = parser.parse_args()
    args.checkouts.mkdir(exist_ok=True, parents=True)
    for record in paired_events():
        print(json.dumps(record))
    for record in measure(args.checkouts):
        print(json.dumps(record))
