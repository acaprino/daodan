"""Audit potential collisions in uv path declarations without executing a checkout."""
from collections import defaultdict
import json
from pathlib import Path
import posixpath
import subprocess
import sys
import tomllib

from packaging.utils import canonicalize_name


def audit(repo, sha):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo)

    files = git("ls-tree", "-r", "--name-only", "-z", sha).decode().split("\0")
    manifests, skipped = {}, []
    names = defaultdict(set)
    for path in files:
        if Path(path).name != "pyproject.toml":
            continue
        try:
            doc = tomllib.loads(git("cat-file", "blob", f"{sha}:{path}").decode())
        except (UnicodeError, tomllib.TOMLDecodeError):
            skipped.append(path)
            continue
        root = posixpath.dirname(path) or "."
        manifests[root] = doc
        name = doc.get("project", {}).get("name")
        if isinstance(name, str):
            names[canonicalize_name(name)].add(root)
    paths, collisions = 0, []
    for root, doc in manifests.items():
        for key, sources in doc.get("tool", {}).get("uv", {}).get("sources", {}).items():
            for item in (sources if isinstance(sources, list) else [sources]):
                if not isinstance(item, dict) or not isinstance(item.get("path"), str):
                    continue
                paths += 1
                target = posixpath.normpath(posixpath.join(root, item["path"]))
                candidates = names[canonicalize_name(key)]
                if target in candidates and len(candidates) > 1:
                    collisions.append({"source": root, "target": target, "candidates": sorted(candidates)})
    return {"manifests": len(manifests), "skipped": skipped, "paths": paths, "collisions": collisions}


if __name__ == "__main__":
    pins = {json.loads(p.read_bytes())["commit"]: p.parent.name for p in
            (Path(__file__).resolve().parents[2] / "examples").glob("*/source.json")}
    found = {}
    for directory in sys.argv[1:]:
        for git in sorted(Path(directory).glob("*/.git")):
            sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=git.parent, text=True).strip()
            if sha in pins:
                found[sha] = git.parent
    for sha, repo in sorted(found.items()):
        print(json.dumps({"case": pins[sha], "commit": sha, **audit(repo, sha)}, sort_keys=True))
