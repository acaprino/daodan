"""Map both commits of a case with the container's analyzers, each in a Modal VM of its own (Kiri needs cgroup v2), and
write the record `revisions.py measure` reads. Started from a cloud session or the owner's computer, never from GitHub
Actions, and only when the owner asks for it (AGENTS.md, «Modal si lancia da qui»):

    uv run --with 'modal[api-proxy-support]' modal run benchmarks/project-history/modal_revisions.py \\
        --case linkding --clone <clone with both commits> --out <folder>
"""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys

import modal

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(REPO), str(HERE), str(HERE.parent / "module-discovery")]

import modal_discovery  # noqa: E402

REMOTE = "/repo/benchmarks/project-history"
LIMIT = 3480
image = modal_discovery.image
for name in ("revisions.py", "cases.json"):
    image = image.add_local_file(HERE / name, f"{REMOTE}/{name}", copy=True)
app = modal.App("daodan-project-revisions", image=image)


@app.local_entrypoint()
def main(case: str, clone: str, out: str):
    import revisions
    commits = revisions.cases()[case]["commits"]
    repo = json.loads((REPO / "examples" / case / "source.json").read_text(encoding="utf-8"))["repo"]
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    boxes = modal.App.lookup("daodan-project-revisions-vms", create_if_missing=True)

    def run(commit):
        target = folder / f"{case}-{commit}.json"
        if not target.is_file():  # a lost run is redone alone
            result = modal_discovery._run(boxes, {"repo": repo, "commit": commit}, vm_image=image,
                                          driver=f"{REMOTE}/revisions.py", limit=LIMIT)
            print(case, commit, result["state"], result.get("cause"), result["vm_seconds"], flush=True)
            if result["state"] != "ran":
                return None
            target.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
        return json.loads(target.read_text(encoding="utf-8"))["revision"]

    with ThreadPoolExecutor(max_workers=2) as pool:
        mapped = list(pool.map(run, commits))
    if None in mapped:
        raise SystemExit("a revision was not mapped: run the command again for that one alone")
    record = revisions.finished(case, Path(clone), mapped)
    (folder / f"{case}.json").write_text(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("PROJECT_REVISIONS", json.dumps(revisions.measure(record)))
