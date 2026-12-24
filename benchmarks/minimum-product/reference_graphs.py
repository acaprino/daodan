"""D08.2. Compare two graph readers on the same frozen reference maps."""
import hashlib
import json
import sys
from contextlib import closing
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT)]

from _meter import load_tsv  # noqa: E402
from daodan.core import app_view, project_file, project_rows  # noqa: E402


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def measure(case, commit, *, in_scope=True):
    directory = ROOT / "examples" / case
    source = json.loads((directory / "source.json").read_bytes())
    if source["commit"] != commit:
        raise ValueError(f"{case}: changed reference revision")
    path = directory / f"{case}.daodan"
    with closing(project_file.open_project(path)) as db:
        graph = project_rows.to_envelope(db)
    if graph["meta"]["git_commit"] != commit:
        raise ValueError(f"{case}: different revision in project file")
    visible = app_view.view(graph)
    edges = sorted(edge["id"] for edge in visible["edges"])
    shown = set(edges)
    steps, attached, projections = 0, 0, []
    for projection in app_view.flows_all(graph):
        rows = projection["steps"]
        steps += len(rows)
        attached += sum(row["edge"] in shown for row in rows)
        projections.append((projection["flow"], digest(rows)))
    return {
        "case": case, "commit": commit, "in_scope": in_scope,
        "reference": hashlib.sha256(path.read_bytes()).hexdigest(),
        "entities": len(graph["entities"]), "relations": len(graph["relations"]),
        "visible": len(edges), "flows": len(graph["flows"]), "steps": steps, "attached": attached,
        "evidence": digest([graph["relations"], graph["flows"], edges, projections]),
    }


if __name__ == "__main__":
    for row in load_tsv("cases.tsv"):
        print(json.dumps(measure(row["case"], row["commit"], in_scope=row["languages"] != "-"), sort_keys=True),
              flush=True)
