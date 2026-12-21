"""D03.2c. Join the seven fixed Compose sites to the saved preparation service records."""
import argparse
import json
from pathlib import Path


CASES = (
    ("linkding", "scripts/test-environments/postgres/compose.yml", 7, "docker.io", "default"),
    ("ctfd", "docker-compose.yml", 67, "docker.io", "default"),
    ("kuvasz", "localdev/docker-compose.yml", 84, "ghcr.io", "explicit"),
    ("paperless-ngx", "docker/compose/docker-compose.mariadb-tika.yml", 48, "ghcr.io", "explicit"),
    ("paperless-ngx", "docker/compose/docker-compose.mariadb-tika.yml", 33, "docker.io", "explicit"),
    ("geolibre", "docker-compose.yml", 8, None, None),
    ("geolibre", "docker-compose.yml", 119, "docker.io", "default"),
)


def read(path):
    return json.loads(path.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, nargs="+", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    pins = read(Path(__file__).with_name("module-comparison.json"))["projects"]
    inputs = {name: (report.parent, run["daodan"], data.get("commit"))
              for report in args.reports for run in [read(report)] for name, data in run["projects"].items()}
    rows = []
    for name, path, line, host, basis in CASES:
        work, revision, commit = inputs[name]
        if commit != pins[name]["commit"]:
            raise ValueError(f"{name}: wrong project revision")
        folder = work / "snapshots" / name / "run-1"
        facts, stack = read(folder / "premap.json"), read(folder / "technologies.json")
        declarations = [s for s in facts["configured_services"]
                        if s["declared_in"].partition("#")[0] == path and s.get("image_line") == line]
        found = [s for s in stack["image_registries"] if s["path"] == path and s.get("line") == line]
        expected = [{"host": host, "basis": basis}] if host else []
        actual = [{k: s[k] for k in ("host", "basis")} for s in found]
        rows.append({"project": name, "commit": commit, "daodan": revision, "path": path, "line": line,
                     "images": [s["image"] for s in declarations], "expected": expected, "observed": actual,
                     "status": "pending" if not declarations else "confirmed" if actual == expected else "contradicted"})
    args.out.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
