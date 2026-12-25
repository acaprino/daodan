"""Count direct membership and modules that are also parents in the original W2 observations."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compare  # noqa: E402


def inner(pairs):
    return sorted({parent for parent, _ in pairs} & {child for _, child in pairs})


def measure(directory):
    cases = compare._rows(directory)["full"]
    for line in (HERE / "w2/comparison.jsonl").read_text().splitlines():
        saved = json.loads(line)
        case = saved["case"]
        units, links, _ = compare.reference(json.loads((compare.REPO / "examples" / case / "graph.json").read_bytes()))
        expected = {(a, b) for a, b, kind in links if kind == "member"}
        dependencies = {(a, b) for a, b, kind in links if kind == "depends"}
        observations = []
        for record, run in zip(cases[case], saved["runs"], strict=True):
            if (record["state"] != "ran" or record["commit"] != saved["commit"] or record["run"] != run["run"]
                    or record["daodan"] != run["daodan"] or compare.signature(record) != run["signature"]):
                raise ValueError(f"{case}: use the original W2 observations")
            modules, edges = compare.detected(record)
            matched, _, _ = compare.match(units, modules)
            back = {ident: key for key, ident in matched.items()}
            pairs = {(a, b) for kind, a, b in edges if kind == "contains"}
            known = {(back[a], back[b]) for a, b in pairs if a in back and b in back}
            observations.append({"matched": len(expected & known), "nested": inner(expected & known),
                                 "missing": sorted(expected - known), "extra": sorted(known - expected),
                                 "extra_labelled_as_dependency": len((known - expected) & dependencies),
                                 "unmatched": sorted((a, b) for a, b in pairs if a not in back or b not in back)})
        yield {"case": case, "expected": len(expected), "nested_expected": inner(expected),
               "observations": observations[:1] if all(o == observations[0] for o in observations) else observations,
               "runs": len(observations)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    for result in measure(parser.parse_args().directory):
        print(json.dumps(result, sort_keys=True))
