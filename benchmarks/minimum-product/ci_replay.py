"""Replay the same pinned workflow documents with two revisions of the step 4 reader.

Read data only. Do not execute actions or repository commands. The offline control scores literal
argument vectors separately from the runner's verdict. Non-literal conditions remain unresolved.
"""
import argparse
import json
from pathlib import Path
import sys
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from _meter import load_pins  # noqa: E402


class Workflow(yaml.SafeLoader):
    """Preserve GitHub's 'on' key and GitLab's reference tag in this YAML-only replay."""


Workflow.yaml_implicit_resolvers = {
    key: [pair for pair in rules if pair[0] != "tag:yaml.org,2002:bool"]
    for key, rules in yaml.SafeLoader.yaml_implicit_resolvers.items()}
Workflow.add_constructor("!reference", lambda loader, node: {"!reference": loader.construct_sequence(node)})


class Files:
    def __call__(self, path):
        return None

    def scripts(self, path):
        return {}


def cases(*, include_excluded=False):
    for case, commit in load_pins(include_excluded=include_excluded).items():
        path = REPO / "examples" / case / "commands.json"
        if not path.is_file():
            continue
        doc = json.loads(path.read_bytes())
        if commit != doc["commit"]:
            raise ValueError(f"{path}: wrong revision")
        yield case, commit, [c for c in doc["commands"] if c.get("source") == "ci"]


def read(document, rel, reader):
    doc = yaml.load(document, Loader=Workflow)
    if rel != reader.GITLAB:
        for job in (doc.get("jobs") or {}).values():
            if not isinstance(job, dict):
                continue
            ok = job.get("runs-on") == "ubuntu-latest" and "if" not in job and "container" not in job
            job["daodanUbuntu"] = True if ok else None
            for step in job.get("steps") or ():
                if isinstance(step, dict):
                    step["daodanUbuntu"] = True if ok and "if" not in step else None
    answer = {"returncode": 0, "stdout": f"{rel}\n{json.dumps(doc)}\n", "stderr": ""}
    facts, gaps = reader._workflows(answer, Files())
    # Read each retained script location back from the input. Command sites are evidence
    # of a declaration only, even when a guard would prevent a replay.
    scripts = {}
    if rel == reader.GITLAB:
        for _, _, lines in reader._gitlab_jobs(rel, reader._referenced(doc)):
            scripts.update(lines)
    else:
        for name, job in (doc.get("jobs") or {}).items():
            if isinstance(job, dict):
                for n, step in enumerate(job.get("steps") or ()):
                    if isinstance(step, dict) and isinstance(step.get("run"), str):
                        scripts[f"{rel}#jobs.{name}.steps.{n}"] = step["run"]
    alternatives = set()
    parsed = {}
    for job in facts.get("ci_jobs", ()):
        for site in job.get("alternatives", ()):
            key = site["declared_in"]
            if site.get("computed") or site["cwd"] is None or key not in scripts:
                continue
            if key not in parsed:
                parsed[key] = {(node.start_byte, node.end_byte): tuple(words)
                               for node, (_, words, _, _) in reader.shell.command_sites(scripts[key]) or ()}
            alternatives.add((site["cwd"], parsed[key][tuple(site["bytes"])]))
    return facts, gaps, alternatives


def measure(directory, reader):
    for case, sha, labels in cases():
        sites = {}
        for i, label in enumerate(labels):
            rel = label["declared_in"].rsplit(":", 1)[0]
            sites.setdefault(rel, []).append((i, label))
        if (directory / (case + "-" + sha[:8]) / reader.GITLAB).is_file():
            sites.setdefault(reader.GITLAB, [])
        for rel, group in sites.items():
            item = {"case": case, "path": rel, "expected": [i for i, _ in group]}
            if not reader.ci_file(rel):
                yield {**item, "state": "other-source"}
                continue
            path = directory / (case + "-" + sha[:8]) / rel
            if not path.is_file():
                yield {**item, "state": "missing-document"}
                continue
            try:
                facts, gaps, alternatives = read(path.read_bytes(), rel, reader)
            except (yaml.YAMLError, ValueError, TypeError, AttributeError) as error:
                yield {**item, "state": type(error).__name__}
                continue
            found = {kind: {tuple(r["argv"]) for r in facts.get(facet, ()) if r.get("argv") and not r.get("computed")}
                     for kind, facet in (("tests", "tests"), ("builds", "ci_builds"), ("prepares", "prepares"))}
            matched = [i for i, label in group if tuple(label["argv"]) in found.get(label["kind"], ())]
            item["sites"] = [i for i, label in group if (label["root"], tuple(label["argv"])) in alternatives]
            if rel == reader.GITLAB:
                item.update(includes=[g["include"] for g in gaps if g["kind"] == "include_not_read"],
                            unlabelled_builds=sum(v[:2] in (("docker", "build"), ("docker", "buildx"))
                                                  and not any(tuple(l["argv"]) == v for _, l in group)
                                                  for v in found["builds"]))
            yield {**item, "state": "read", "matched": matched}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("sources", type=Path, help="Pinned files under <case>-<8-character commit>/<relative path>")
    parser.add_argument("--reader", type=Path, default=REPO)
    args = parser.parse_args()
    sys.path.insert(0, str(args.reader.resolve()))
    from daodan.core import premap
    reader = premap.mercury_ci if hasattr(premap, "mercury_ci") else premap.renovate  # older --reader checkout
    for result in measure(args.sources, reader):
        print(json.dumps(result, sort_keys=True), flush=True)
