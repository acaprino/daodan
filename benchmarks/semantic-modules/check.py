"""Whether a written list of modules (RULES.md) gives every file of the project one place, and which entries are wrong.

    python3 -I check.py <list.json> <project folder>

It stands alone: whoever writes a list opens nothing else of this folder.
"""
import json
import sys
from collections import Counter
from pathlib import Path

KEYS = {"name", "kind", "does", "inside", "files", "may", "seen_at"}


def covers(path: str, file: str) -> bool:
    return file == path or path.endswith("/") and file.startswith(path)


def wrong_entries(modules: list[dict]) -> list[str]:
    names = [module.get("name") for module in modules]
    bad = [f"{name}: two modules with this name" for name, times in Counter(names).items() if times > 1]
    for module in modules:
        if set(module) != KEYS:
            bad.append(f"{module.get('name')}: the keys must be {sorted(KEYS)}")
            continue
        if module["kind"] not in ("feature", "component"):
            bad.append(f"{module['name']}: kind")
        if module["inside"] is not None and module["inside"] not in names:
            bad.append(f"{module['name']}: `inside` names no module")
        bad += [f"{module['name']}: `{key}` is empty" for key in ("files", "seen_at") if not module[key]]
    return bad


def main(listed: Path, project: Path) -> bool:
    data = json.loads(listed.read_text(encoding="utf-8"))
    files = sorted(str(at.relative_to(project)) for at in project.rglob("*") if at.is_file() and ".git" not in at.relative_to(project).parts)
    bad, claims = wrong_entries(data["modules"]), {}
    owners = [*((module["name"], module["files"]) for module in data["modules"]), ("(shared)", data["shared"]), ("(other)", data["other"])]
    for owner, paths in owners:
        for path in paths:
            if path in claims:
                bad.append(f"{path}: in {claims[path]} and in {owner}")
            claims[path] = owner
    named = [*claims, *(path for module in data["modules"] for path in module["may"])]
    bad += [f"{path}: no such file" for path in named if not any(covers(path, file) for file in files)]
    place = {file: max((path for path in claims if covers(path, file)), key=len, default=None) for file in files}
    count = Counter(claims[path] for path in place.values() if path)
    for owner, _ in owners:
        print(f"{count[owner]:5} files  {owner}")
    left = [file for file, path in place.items() if path is None]
    print(f"{len(left):5} files  not placed yet", *left[:60], sep="\n  ")
    print("\n".join(f"WRONG {one}" for one in bad) or "ok: every entry stands")
    return not bad and not left


if __name__ == "__main__":
    sys.exit(not main(Path(sys.argv[1]), Path(sys.argv[2]).resolve()))
