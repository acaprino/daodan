"""List today's declarations or resolve the frozen pilot labels without importing the runner."""
import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PROJECTS = ("normcap", "healthchecks", "paperless-ngx", "alacritty", "lldap")


def frozen(case, pin):
    with (HERE / "pilot-targets.tsv").open(encoding="utf-8") as table:
        rows = [r for r in csv.DictReader(table, delimiter="\t") if r["case"] == case and r["command"] != "-"]
    if not rows or any(r["commit"] != pin for r in rows):
        raise ValueError(f"{case}: no pilot labels for this revision")
    return rows


def resolve(case, pin, records):
    """Map original labels to current positions. Only a unique, one-to-one match is safe."""
    if records["case"] != case or records["commit"] != pin:
        raise ValueError(f"{case}: different case or revision")
    positions = defaultdict(list)
    for position, cmd in enumerate(records["commands"], 1):
        root = cmd.get("root") or "."
        key = (cmd["kind"], cmd.get("unit") or root, root, cmd.get("declared_in") or "-",
               cmd.get("grade") or "-", tuple(cmd.get("argv") or ()))
        positions[key].append((position, cmd))

    resolved = {}
    used = set()
    for row in frozen(case, pin):
        label = int(row["command"])
        argv = tuple(json.loads(row["argv"]))
        key = (row["kind"], row["module"], row["root"], row["source"], row["grade"], argv)
        # A later review may fill an unknown port or name. Never drop a known distinction.
        matches = [pos for pos, cmd in positions.get(key, ())
                   if all(row[k] == "-" or row[k] == str(cmd.get(k)) for k in ("surface", "port", "interface"))]
        if len(matches) != 1:
            raise ValueError(f"{case} pilot {label}: expected one match, found {len(matches)}")
        if label in resolved or matches[0] in used:
            raise ValueError(f"{case} pilot {label}: duplicate label or reused declaration")
        resolved[label] = matches[0]
        used.add(matches[0])
    return resolved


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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resolve", action="store_true", help="map frozen pilot labels to current command positions")
    args = parser.parse_args()
    with (HERE.parent / "minimum-product" / "cases.tsv").open(encoding="utf-8") as file:
        pins = {r["case"]: r["commit"] for r in csv.DictReader(file, delimiter="\t")}
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    if args.resolve:
        writer.writerow(("case", "commit", "command", "position"))
        for project in PROJECTS:
            path = HERE.parents[1] / "examples" / project
            pin = json.loads((path / "source.json").read_bytes())["commit"]
            if pin != pins[project]:
                raise ValueError(f"{project}: changed revision")
            mapping = resolve(project, pin, json.loads((path / "commands.json").read_bytes()))
            writer.writerows((project, pin, label, position) for label, position in mapping.items())
    else:
        writer.writerow(("case", "commit", "module", "root", "kind", "command", "program", "source", "grade"))
        for project in PROJECTS:
            writer.writerows(targets(project, pins[project]))
