"""Which module of the project does each Compose service start, or is it somebody else's product: a model against two rules without one.

    python benchmarks/service-modules/measure.py ask <calls at once> <repeat>,... <development|test|variables>
    python benchmarks/service-modules/measure.py score <development|test|variables>
    pytest --noconftest benchmarks/service-modules/test_services.py

One question for each project with services, the one of the product's task `compose_services`, and one answer for each service. `cases.json`
holds the modules Daodan's container run found, the services of the Compose files and what the source says (`wanted`).
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "semantic-modules"), str(HERE.parents[1])]

from asked import Asked, digest  # noqa: E402

from daodan.core.delegated_tasks import compose_services as task  # noqa: E402
from daodan.core.premap.module_graph import normalize_image  # noqa: E402
from daodan.core.retrieval import subtokens  # noqa: E402

ANSWERS, REPEATS, STEP = HERE / "results" / "answers.jsonl", (1, 2, 3), "services"


def cases(which: str) -> list[dict]:
    return [case for case in json.loads((HERE / "cases.json").read_text(encoding="utf-8")) if case["set"] == which]


def text(case: dict) -> str:
    """The product's text on the facts of the case. One call holds every project here."""
    said, = task.texts({**case, "project": "/".join(case["repository"].rstrip("/").removesuffix(".git").split("/")[-2:])})
    return said


def right(service: dict, whose: str, module: int) -> bool:
    """`wanted` holds every answer the source allows. A module that is not in the list is 0."""
    return whose in service["wanted"]["whose"] and module in service["wanted"]["module"]


def by_rule(case: dict, service: dict) -> tuple[str, int]:
    """Without a model: a service built here starts the nearest module above its Dockerfile, an image is somebody else's."""
    if not service["build"]:
        return "others", 0
    folders = {one["folder"]: one["at"] for one in reversed(case["modules"])}  # of two modules in a folder, the first
    above = PurePosixPath(service["build"]["dockerfile"]).parent
    return "project", next((folders[str(one)] for one in (above, *above.parents) if str(one) in folders), 0)


def by_names(case: dict, service: dict) -> tuple[str, int]:
    """Without a model, and with the names: an image that bears the name of the project, of its owner or of a module is the project's. It
    starts the module of its own name, or the largest one that starts a program."""
    if service["build"] or not service["image"]:
        return by_rule(case, service)
    image, modules = normalize_image(service["image"]), case["modules"]
    same = [one for one in modules if _whole(one["name"].rpartition("/")[2]) == _whole(image.rpartition("/")[2])]
    if not same and not any(_whole(name) in _whole(image) for name in case["repository"].rstrip("/").removesuffix(".git").split("/")[-2:]):
        return "others", 0
    pool = same or [one for one in modules if one["starts"]] or modules
    return "project", max(pool, key=lambda one: one["files"])["at"] if pool else 0


def by_later(case: dict, service: dict) -> tuple[str, int]:
    """Written after the answers, so it decides nothing: as `by_names`, but a service built from a folder that only the root module holds
    starts no module of the list."""
    whose, module = by_names(case, service)
    folder, root = (service["build"] or {}).get("folder", "."), {one["at"] for one in case["modules"] if one["folder"] == "."}
    return whose, 0 if module in root and folder != "." and "://" not in folder else module


def _whole(name: str) -> str:
    return "".join(subtokens(name))


def ask(width: int, repeats: list[int], which: str) -> None:
    """Asks what has no answer yet. One already given stays, even where the product's question has changed since: `score` says so."""
    asked = Asked(ANSWERS)
    left = [(repeat, case) for repeat in repeats for case in cases(which) if (case["case"], STEP, repeat) not in asked.kept]
    with ThreadPoolExecutor(width) as pool:
        for _ in pool.map(lambda job: asked.ask(job[1]["case"], STEP, job[0], task.SYSTEM, task.OUTPUT, text(job[1])), left):
            pass


def score(which: str) -> None:
    kept = Asked(ANSWERS).kept
    for repeat in REPEATS:
        count, wrong = Counter(), []
        for case in cases(which):
            if (row := kept.get((case["case"], STEP, repeat))) is None:
                continue
            said = {one["service"]: one for one in (row["answer"] or {}).get("services") or []}
            count.update(projects=1, lost=row["answer"] is None, seconds=row["seconds"], tokens=row["input"] + row["output"],
                         other=row["question"] != digest(task.SYSTEM, task.OUTPUT, text(case)))
            for service in case["services"]:
                got, wanted = said.get(service["at"]), service["wanted"]
                mine, group = (got["whose"], got["module"]) if got else ("no answer", 0), "/".join(wanted["whose"])
                for who, answer in (("model", mine), ("folders", by_rule(case, service)), ("names", by_names(case, service)), ("later", by_later(case, service))):
                    good, module = right(service, *answer), answer[1]
                    count.update({who: good, f"{who} on {group}": good, f"{who} drawn": bool(module),
                                  f"{who} wrong": bool(module) and module not in wanted["module"],
                                  f"{who} missing": not module and 0 not in wanted["module"]})
                count.update({"services": 1, group: 1, "relations": 0 not in wanted["module"]})
                if not right(service, *mine):
                    wrong.append(f"    {case['case']} {service['name']}: said {mine}, wanted {wanted['whose']} {wanted['module']}")
        if count["services"]:
            print(f"{which} {repeat}: {count['projects']} projects, {count['services']} services, {count['lost']:d} answers lost, "
                  f"{count['other']:d} to another question than the product's, "
                  f"{count['seconds'] / count['projects']:.0f} s and {count['tokens'] / count['projects']:.0f} tokens a project")
            for who in ("model", "folders", "names", "later"):
                print(f"  {who:8} {count[who]} ({count[who] / count['services']:.0%}) | "
                      + ", ".join(f"{group} {count[f'{who} on {group}']} of {count[group]}" for group in ("others", "project", "others/project") if count[group])
                      + f" | relations: {count[f'{who} drawn']} drawn, {count[f'{who} wrong']} wrong, {count[f'{who} missing']} missing of {count['relations']}")
            print(*wrong, sep="\n")


if __name__ == "__main__":
    if sys.argv[1] == "score":
        score(sys.argv[2])
    else:
        ask(int(sys.argv[2]), [int(one) for one in sys.argv[3].split(",")], sys.argv[4])
