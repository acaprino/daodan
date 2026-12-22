"""Guided W4 controls. Run only through tests/modal_engine_pytest.py, each checkout in Kiri."""
from __future__ import annotations

import csv
import json
import os
import re
from pathlib import Path
import sys
from time import monotonic

from daodan.core import container, egress, preparation
from daodan.core.dynamic import app

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tests"))
from real_build_tools import checkout_source  # noqa: E402

IN = preparation.IN
LINKDING = [
    preparation.UNPACK_UV,
    "export UV_PYTHON=3.13 UV_NO_PROGRESS=1 UWSGI_BUILD_CORES=4",
    "uv python install 3.13",
    "make init",
    "npm run build",
    f".venv/bin/python {IN}/python_record.py site {IN}/site",
]
SHOP = [
    {"name": "mongodb", "host": "mongodb", "image": "mongo:5", "wait": "ports",
     "files": [["mongo/catalogue.js", "/docker-entrypoint-initdb.d/catalogue.js"]]},
    {"name": "redis", "host": "redis", "image": "redis:6.2-alpine", "wait": "ports"},
]


def run(case, work):
    start = monotonic()
    if case not in {"linkding", "robot-shop"}:
        raise ValueError(case)
    source = json.loads((REPO / "examples" / case / "source.json").read_bytes())
    project, out = work / "project", work / "run"
    with (HERE / "cases.tsv").open(encoding="utf-8") as file:
        [pin] = [row["commit"] for row in csv.DictReader(file, delimiter="\t") if row["case"] == case]
    if pin != source["commit"]:
        raise ValueError("the flow and the example have different pins")
    checkout_source(project, source)
    with (HERE / "flows.tsv").open(encoding="utf-8") as file:
        for row in csv.DictReader(file, delimiter="\t"):
            if row["case"] == case:
                path, line = row["site"].rsplit(":", 1)
                if row["has"] not in (project / path).read_text(encoding="utf-8").splitlines()[int(line) - 1]:
                    raise ValueError(row["site"])
    files = [*app.DRIVERS, HERE / "flow_browser.cjs"]
    assets = [app.BROWSER, preparation.NODE]
    if case == "linkding":
        files.append(app.DRIVER.with_name("python_record.py"))
        assets.append(preparation.UV)
        services, commands = [], LINKDING
    else:
        files.extend([HERE / "shop_setup.sh", HERE / "shop.cjs"])
        services, commands = SHOP, [f"sh {IN}/shop_setup.sh"]
    inputs = {f"{IN}/{file.name}": file for file in files}
    inputs.update({f"{IN}/{asset[2]}": preparation.fetched(*asset) for asset in assets})
    setup = [
        "set -e", f'mkdir -p "$HOME" {preparation.T}', *preparation.node.NEED["setup"],
        *app._browser_prepare(set()), *commands,
    ]
    env = {
        **preparation.ENV, "DAODAN_VERIFY_HTTP": "1", "PLAYWRIGHT_BROWSERS_PATH": app.BROWSERS,
        "DAODAN_PLAYWRIGHT": f"{preparation.T}/npm/lib/node_modules/playwright-core",
    }
    if os.getenv("W4_CONTROL_ONLY") == "1":
        env["W4_CONTROL_ONLY"] = "1"
    with egress.analysis(str(project), allow_all_hosts=True), egress.asking("app"), container.beside(services, {}):
        result = container.run_in_container(
            project, ["node", f"{IN}/flow_browser.cjs", case], image=preparation.IMAGE,
            inputs=inputs, env=env, prepare=["sh", "-c", "\n".join(setup)], keep_root=True,
            out_dir=out, outputs={"/tmp/out": ["proof.json"]}, prepare_timeout=600, timeout=180,
        )
        decisions = [{"host": r["host"], "answer": r["answer"]} for r in egress.answered(str(project))]
    if result["state"] != "done" or result.get("exit_code") != 0:
        log = out / "execute.log"
        # No stderr, cookies, application log or page text leaves Kiri in a failure report.
        text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
        marks = re.findall(r"^W4_STEP [a-z ]+(?:(?:shop|flow_browser)\.cjs:\d+)?$", text, re.M)
        raise RuntimeError((result["state"], result.get("exit_code"), marks))
    return {"case": case, "commit": pin, "seconds": round(monotonic() - start), "network": decisions,
            "trials": json.loads((out / "out/proof.json").read_bytes())}
