"""Project the pinned GitHub workflow data for the matrix comparison. Never run project steps."""
import argparse
import json
from pathlib import Path
import sys

import yaml

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from ci_replay import REPO, Workflow, cases


def candidate(script, matrix, reader):
    """Include adjacent expressions and foreign runners too, as controls."""
    for node, (_, _, _, whole) in reader.shell.command_sites(script) or ():
        tail = node.next_named_sibling
        if (whole and node.parent.type == "program" and node.parent.named_child_count == 2
                and tail and tail.type == "ERROR"
                and any(tail.text == ("${{ matrix." + key + " }}").encode() for key in matrix if isinstance(key, str))):
            return True
    return False


def inputs(directory, reader):
    for case, sha, labels in cases():
        for rel in sorted({label["declared_in"].rsplit(":", 1)[0] for label in labels}):
            if not reader.ci_file(rel) or rel == reader.GITLAB:
                continue
            path = directory / f"{case}-{sha[:8]}" / rel
            doc = yaml.load(path.read_bytes(), Loader=Workflow)
            for name, job in (doc.get("jobs") or {}).items():
                if not isinstance(job, dict):
                    continue
                matrix = (job.get("strategy") or {}).get("matrix")
                if not isinstance(matrix, dict):
                    continue
                for index, step in enumerate(job.get("steps") or ()):
                    if not isinstance(step, dict) or not isinstance(step.get("run"), str):
                        continue
                    if not candidate(step["run"], matrix, reader):
                        continue
                    # Keep just the fields needed for runner, guard, shell and directory resolution.
                    keys = ("run", "if", "working-directory", "shell")
                    command = {k: step[k] for k in keys if k in step}
                    fields = {k: job[k] for k in ("runs-on", "if", "defaults") if k in job}
                    if job.get("container"):
                        fields["container"] = True
                    workflow = {"jobs": {name: {**fields, "strategy": {"matrix": matrix}, "steps": [command]}}}
                    if "defaults" in doc:
                        workflow["defaults"] = doc["defaults"]
                    events = doc.get("on", [])
                    workflow["on"] = list(events) if isinstance(events, dict) else events
                    yield {"case": case, "commit": sha, "path": rel, "step": index, "workflow": workflow}


def matches(sample, labels, evaluate, reader):
    """Demand the same file, working directory and complete argument vector for each match."""
    doc = evaluate(sample["workflow"])
    [job] = doc["jobs"].values()
    answer = {"returncode": 0, "stdout": f"{sample['path']}\n{json.dumps(doc)}\n", "stderr": ""}
    facts, _ = reader._workflows(answer, lambda _: None)
    [summary] = facts["ci_jobs"]
    vectors = set()
    for site in summary.get("alternatives", []):
        if not (proof := site.get("matrix")):
            continue
        [(node, (_, words, _, _))] = reader.shell.command_sites(job["steps"][0]["run"])
        assert site["computed"] and site["bytes"] == [node.start_byte, node.end_byte]
        for index in proof["rows"]:
            value = job["daodanMatrix"][str(index)][proof["axis"]]
            assert (index in proof["empty"]) == (value == "")
            vectors.add((site["cwd"], tuple(words + ([value] if value else []))))
    return [i for i, label in enumerate(labels) if label["declared_in"].rsplit(":", 1)[0] == sample["path"]
            and (label["root"], tuple(label["argv"])) in vectors]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("sources", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(REPO))
    from daodan.core.premap import mercury_ci
    for item in inputs(args.sources, mercury_ci):
        # Preserve declaration order because it determines expanded row positions.
        print(json.dumps(item))
