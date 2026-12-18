"""Measure SQLite revisions with line shifts. Run from the repository root with PYTHONPATH=."""
from contextlib import closing
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from daodan.core import card_store, project_file, project_records, project_rows

ROOT = Path(__file__).resolve().parents[2]
COUNT = 2000


def flows(case, offset):
    """Feed the system map's cited arrows to the writer as flow steps, moving only their line numbers."""
    system = json.loads((ROOT / "examples" / case / "system.json").read_text(encoding="utf-8"))
    nodes, paths = {}, []
    for index, flow in enumerate(system["flows"]):
        steps = []
        for arrow in flow["arrows"]:
            cite = arrow.get("cite")
            if arrow["kind"] == "stessa informazione" or not isinstance(cite, str):
                continue
            site = project_rows._site(cite)
            if "start_line" not in site:
                continue
            for name in (arrow["from"], arrow["to"]):
                nodes[name] = {"ref": "module:" + name, "name": name, "type": "module", "species": "modulo"}
            steps.append({"source": nodes[arrow["from"]]["ref"], "target": nodes[arrow["to"]]["ref"],
                          "type": arrow["kind"], "origin": "statico",
                          "site": f"{site['locator']}:{site['start_line'] + offset}"})
        if steps:
            paths.append({"ref": f"flow:{index}", "label": flow["name"], "entry": steps[0]["source"], "steps": steps})
    if not paths:
        raise ValueError(f"{case} has no cited step")
    return project_rows.from_envelope({"entities": list(nodes.values()), "flows": paths,
                                       "memberships": [], "relations": [], "gaps": []})


def cards(folder):
    """Use the card store's real rows. Each symbol has one moving and three stationary citations."""
    manifest = folder / "manifest.sqlite"
    card_store.write_cards(card_store.default_cards_path(manifest), "root", [
        {"symbol_id": f"s{i}", "file": f"src/m{i // 20}.py", "symbol": f"f{i}", "kind": "function",
         "body_hash": "b", "interface_hash": "i", "effects_hash": "e", "callee_digest": "c",
         "payload": {"purpose": f"Function {i}"}} for i in range(COUNT)])
    records = project_records.rows(manifest, "root")
    if len(records) != COUNT:
        raise ValueError("incomplete card store")

    def rows(offset):
        entities = [{"ref": f"symbol:src/m{i // 20}.py::f{i}", "type": "symbol", "species": "simbolo",
                     "name": f"f{i}", "evidence": [{"path": f"src/m{i // 20}.py", "line": 10 * (i % 20 + 1) + offset},
                                                   *[{"path": f"shared/{j}.py", "line": i + 1} for j in range(3)]]}
                    for i in range(COUNT)]
        return records + project_rows.from_envelope({"entities": entities, "flows": [], "memberships": [], "relations": [], "gaps": []})

    return rows


def measure(path, rows):
    first = rows(0)
    dates = {row["key"]: row["updated_at"] for row in first if "updated_at" in row}
    config = {"card_updated_at": dates} if dates else {}
    analysis = {"daodan_version": "benchmark", "config": config}
    source = {"git_commit": "a" * 40}
    project_file.create(path, name="history", source=source, analysis=analysis, rows=project_rows.assign(first, {}))
    with closing(project_file.open_project(path, write=True)) as db:
        initial = project_file.state(db)
        for offset in (0, 1000):
            before = path.stat().st_size
            rev = project_file.analyse(db, rows=rows(offset), hashes={}, source=source, analysis=analysis, author="daodan")
            active = project_file.state(db)
            result = {"case": path.stem, "shift": offset, "growth": path.stat().st_size - before,
                      "citations": db.execute("SELECT count(*) FROM evidence WHERE analysis_id = ?", (rev,)).fetchone()[0],
                      **{key: len(ids) for key, ids in project_file.changes(db, rev - 1, rev).items()}}
            for kind in ("edge", "step", "record", "node"):
                ids = {key for key, row in initial.items() if row["kind"] == kind}
                if ids:
                    result[kind] = [len(ids & active.keys()), len(ids)]
            print("PROJECT_HISTORY", json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    with TemporaryDirectory() as work:
        folder = Path(work)
        for case in ("actual", "linkding"):
            measure(folder / f"{case}.daodan", lambda offset: flows(case, offset))
        measure(folder / "cards.daodan", cards(folder))
