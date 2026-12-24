"""Plan the W1 native sample. Only the dedicated VM worker calls the real pipeline."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from _meter import load_pins, load_tsv  # noqa: E402


def rows(name):
    return load_tsv(name)


def sample():
    """Only direct and dispatch calls, routes and pages require native evidence."""
    pins = load_pins()
    selected = {}
    for key, file in (("calls", "calls.tsv"), ("entries", "entries.tsv")):
        for row in rows(file):
            if row.get("scenario") == "no-document" or row.get("kind") == "event":
                continue
            case = row["case"]
            selected.setdefault(case, {"case": case, "commit": pins[case], "calls": [], "entries": []})[key].append(row)
    return selected


def select_case(source, *, require_calls=False):
    """Resolve one VM job payload by `(case, commit)` when `case` is present, else unique `commit`."""
    cases = sample()
    if "case" in source:
        item = cases[source["case"]]
        if item["commit"] != source["commit"] or (require_calls and not item["calls"]):
            raise ValueError(f"{source['case']}: payload does not match pinned sample")
        return item
    matches = [r for r in cases.values() if r["commit"] == source["commit"] and (not require_calls or r["calls"])]
    if len(matches) != 1:
        raise ValueError(f"{source['commit']}: expected one matching case, found {len(matches)}")
    return matches[0]


def plan(only=""):
    cases = sample()
    names = only.split(",") if only else sorted(cases)
    if set(names) - cases.keys() or len(set(names)) != len(names):
        raise ValueError("use distinct W1 project names from the native sample")
    for name in names:
        source = json.loads((REPO / "examples" / name / "source.json").read_bytes())
        if source["commit"] != cases[name]["commit"]:
            raise ValueError(f"{name}: reference has moved")
        yield {**cases[name], "repo": source["repo"]}


def measure(source):
    sys.path[:0] = [str(HERE), str(HERE.parent / "module-discovery")]
    import calls
    import discovery
    import entry_measure
    from daodan.core import pipeline, snapshot

    item = select_case(source)
    case = item["case"]
    work = Path("/work")
    project, out = work / "project", work / case
    out.mkdir(parents=True)
    discovery.checkout(project, source)
    manifest = out / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    # Route-only cases need official route discovery, without indexing unrelated languages.
    stop = "find_entry_points" if item["entries"] else "link_calls"
    steps = pipeline.run(manifest, stop=stop, discovery_only=not item["calls"], allow_all_hosts=True)
    failed = [name for name, result in steps.items() if isinstance(result, dict) and "failed" in result]
    data = {"state": "partial" if failed else "ran", "failed_steps": failed, "network": discovery._answers(out)}
    if item["calls"]:
        data["calls"] = list(calls.compare(case, item["commit"], item["calls"], work))
        data["analyzers"] = {lang: result["state"] for lang, result in
                             steps.get("link_calls", {}).get("languages", {}).items()}
    if item["entries"]:
        data["entries"] = entry_measure.measure(case, item["commit"], item["entries"], work)
    return data


if __name__ == "__main__":
    if len(sys.argv) == 1:
        for item in plan():
            print(item["case"], item["commit"], len(item["calls"]), len(item["entries"]))
    elif HERE == Path("/repo/benchmarks/minimum-product") and sys.argv[2:] == ["full"]:
        try:
            result = measure(json.loads(sys.argv[1]))
        except Exception as error:
            result = {"state": "blocked", "cause": type(error).__name__}
        print("RESULT " + json.dumps(result), flush=True)
    else:
        raise SystemExit("use native.py without arguments for the plan")
