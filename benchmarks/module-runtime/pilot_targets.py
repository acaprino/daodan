"""List the test and start declarations for the W1 base pilot without importing the runner."""
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PROJECTS = ("normcap", "healthchecks", "paperless-ngx", "alacritty", "lldap")


def targets(case, pin):
    path = HERE.parents[1] / "examples" / case
    records = json.loads((path / "commands.json").read_bytes())
    graph = json.loads((path / "graph.json").read_bytes())
    if records["commit"] != pin or json.loads((path / "source.json").read_bytes())["commit"] != pin:
        raise ValueError(f"{case}: changed revision")
    labelled = set()
    for n, command in enumerate(records["commands"], 1):
        if command["kind"] not in ("starts", "tests"):
            continue
        root = command.get("root") or "."
        module = command.get("unit") or root
        labelled.add((module, command["kind"]))
        yield (case, pin, module, root, command["kind"], n, (command.get("argv") or ["-"])[0],
               command.get("declared_in") or "-", command.get("grade") or "-")
    for item in graph["modules"]:
        module = item["name"] or item["root"]
        for kind in ("tests", "starts"):
            if (module, kind) not in labelled:
                yield (case, pin, module, item["root"], kind, "-", "-", item.get("manifest") or "-", "unlabelled")


if __name__ == "__main__":
    with (HERE.parent / "minimum-product" / "cases.tsv").open(encoding="utf-8") as file:
        pins = {r["case"]: r["commit"] for r in csv.DictReader(file, delimiter="\t")}
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(("case", "commit", "module", "root", "kind", "command", "program", "source", "grade"))
    for project in PROJECTS:
        writer.writerows(targets(project, pins[project]))
