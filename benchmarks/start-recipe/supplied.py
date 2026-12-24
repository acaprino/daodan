"""Start one image of a pinned project as a person does in the App: with the file its manifests take from a Secret, the
values they leave to choose, then the variables of `--set`. The first try whose page answers ends the measure.

    uv run --with 'modal[api-proxy-support]' modal run tests/modal_engine_pytest.py \
        --command "python -B benchmarks/start-recipe/supplied.py bank-of-anthos src/frontend publickey \
                   extras/jwt/jwt-secret.yaml jwtRS256.key.pub --set ENABLE_TRACING=false" --fetch receipt.json

`publickey` is the name of the file in the container, `extras/jwt/jwt-secret.yaml` the project's demo Secret and
`jwtRS256.key.pub` its key. The project is fetched at the commit of its reference and read as in `kubernetes-starts`. The
receipt holds names, states and the masked end of each log. Keep it private: a log can hold what no mask knows.
"""
from __future__ import annotations

import argparse
import base64
import json
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[1] / "tests")]

from daodan.core import commands, dynamic, vault  # noqa: E402
from daodan.core.dynamic import app, deployment, module_runtime, recipe  # noqa: E402


def choice_of(record: dict, project: Path, start: dict, path: str, given: dict[str, str]) -> dict:
    """The person's choice: for each name the manifests give several values, the value that names the file, else the
    first; `given` in their own words."""
    root = dynamic.slot(start)[0]
    env = {}
    for one in dynamic.variables_of(record, project, "starts", root)["items"]:
        offered = [option for option in one["options"] if option["kind"] == deployment.KIND]
        if one["chosen"] is None and offered:
            env[one["name"]] = next((option for option in offered if option.get("value") == path), offered[0])["id"]
    commands.set_env_values(str(project), [{"kind": "starts", "root": root, "values": given}] if given else [])
    return {"kind": "starts", "root": root, "source": dynamic.source(start), "declared_in": start["declared_in"],
            "argv": start.get("argv"), "by": "flag", "env": {**env, **dict.fromkeys(given, dynamic.USER_ENV)}}


def state(record: dict, start: dict, choices: list[dict] | None, project: Path) -> dict:
    [one] = [one for one in dynamic.offered(None, record) if one["declared_in"] == start["declared_in"]
             and one["root"] == dynamic.slot(start)[0]]
    return next(iter(recipe.foreseen(record, [one], choices, project=project).values()), {})


def tried(record: dict, project: Path, start: dict, choice: dict, out: Path) -> dict:
    picked = dynamic.picked(dynamic.offered(None, record), [choice])
    # As the App asks it (`app.explore`): a page must answer and is visited. An open port alone proves less: gunicorn opens
    # it before it loads the program.
    planned = app.plan(record, explore=True, verify=True, checks=[], project=project, picked=picked, choices=[choice])
    attempts = recipe.predict(out, record, planned, project, picked, [choice])
    from daodan.core import egress
    with egress.asking("app"):
        seen = recipe.recorded(out, attempts, planned, lambda: app.observe(project, planned, out))
    logs = {file.relative_to(out).as_posix(): file.read_text(encoding="utf-8", errors="replace")[-4000:]
            for file in sorted(one for one in out.rglob("*") if one.suffix in (".log", ".json"))[:20] if file.is_file() and not file.is_symlink()}
    return {"chosen": choice["env"], "state": seen["state"], "cause": seen.get("cause"), "apps": seen.get("apps", []),
            "gaps": seen.get("gaps", []), "attempts": recipe.read(out), "logs": logs}


def started(one: dict) -> bool:
    return any(row["state"] in module_runtime.STARTED for row in one["apps"])


def measured(record: dict, project: Path, root: str, name: str, data: bytes, given: dict[str, str], work: Path) -> dict:
    [start] = [one for one in record.get("starts") or () if one["root"] == root and one.get("image")]
    named = deployment.manual(record, start)
    found = {"start": start["declared_in"], "port": deployment.port(record, start), "named_files": named["files"],
             "before": state(record, start, None, project), "tries": []}
    [path] = [path for path in named["files"] if path.rpartition("/")[2] == name]
    commands.set_start_file(str(project), root, path, data)
    for number, values in enumerate(({}, given) if given else ({},)):
        choice = choice_of(record, project, start, path, values)
        predicted = state(record, start, [choice], project)
        found["tries"].append({"file": path, "predicted": predicted,
                               **tried(record, project, start, choice, work / str(number))})
        if started(found["tries"][-1]):
            break
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("case", "root", "name", "secret", "key"):
        parser.add_argument(name)
    parser.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
    args = parser.parse_args()
    vault.only_here()  # what the benchmark gives needs no password
    import yaml

    from daodan.core import container_runner, egress, node_preparation, premap, snapshot
    from daodan.core.premap import compose, dockerfile, profiles, renovate
    from real_build_tools import checkout_source

    pin = json.loads((HERE.parents[1] / "examples" / args.case / "source.json").read_text(encoding="utf-8"))
    began = time.monotonic()
    report = {"case": args.case, "commit": pin["commit"]}
    with tempfile.TemporaryDirectory() as folder:
        project, manifest = Path(folder) / "project", Path(folder) / "map" / "manifest.sqlite"
        checkout_source(project, pin)
        snapshot.read_project(project, manifest)
        [data] = [base64.b64decode(doc["data"][args.key])
                  for doc in yaml.safe_load_all((project / args.secret).read_text(encoding="utf-8"))
                  if doc and doc.get("kind") == "Secret"]
        try:
            with node_preparation.analysis(), egress.analysis(str(project), allow_all_hosts=True):
                record = premap.write(manifest, runner=container_runner.runner(manifest),
                                      sources=(profiles.FILES_READER, renovate, compose, profiles, dockerfile))
                report.update(measured(record, project, args.root, args.name, data,
                                       dict(one.split("=", 1) for one in args.set), Path(folder) / "tries"))
                report["network"] = egress.answered(str(project))
        except Exception as error:  # noqa: BLE001 - what was measured before it stays readable
            import traceback
            report["failed"] = traceback.format_exc()[-3000:] or type(error).__name__
    report["seconds"] = round(time.monotonic() - began)
    Path("receipt.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
