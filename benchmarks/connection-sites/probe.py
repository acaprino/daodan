"""Each case is a fresh project and process behind Kiri. This file never imports a probe."""
import json
import os
from pathlib import Path
import shutil

import pytest

from daodan.core import container, egress, preparation

HERE = Path(__file__).resolve().parent
HOST = "registry.npmjs.org"
CASES = ("direct", "callback", "library", "tls")
LINES = {"python": (13, 20, 44, 46), "node": (13, 17, 21, 24)}


@pytest.fixture(scope="module")
def engine():
    if os.environ.get("DAODAN_CONNECTION_SITES_SMOKE") != "1":
        pytest.skip("explicit Kiri run only")
    with container.lease() as found:
        assert found.name.startswith("daodan-kiri@")
        yield found


def run(tmp_path, engine, runtime, argv, *, prepare="", **options):
    project, out = tmp_path / "input", tmp_path / "result"
    project.mkdir()
    source, preload = ("shop.py", "audit.py") if runtime == "python" else ("shop.cjs", "channels.cjs")
    shutil.copyfile(HERE / source, project / source)
    setup = preparation.setup([runtime])
    script = [f'mkdir -p {preparation.T}/bin "$HOME"', *setup["lines"], prepare, "exit 0"]
    inputs = {f"{preparation.IN}/{name}": preparation.fetched(url, digest, name)
              for url, digest, name in setup["files"]}
    inputs[f"{preparation.IN}/{preload}"] = HERE / preload
    with egress.analysis(str(project), allow_all_hosts=True):
        result = container.run_in_container(
            project, argv, out_dir=out, engine=engine, keep_engine=True, image=preparation.IMAGE,
            prepare=["sh", "-ec", "\n".join(script)], inputs=inputs, timeout=120,
            **preparation.resources(preparation.TECHNOLOGIES[runtime], project=project, max_cpus=2), **options)
        for answer in egress.answered(str(project)):
            print("KIRI", answer["host"], answer["answer"])
    if result["state"] != "done" or result["exit_code"] != 0:
        pytest.fail(f"Kiri {result['state']} exit {result['exit_code']} (see phase logs)", pytrace=False)
    return result, (out / "execute.log").read_text(encoding="utf-8").splitlines()


@pytest.mark.parametrize("runtime", LINES)
@pytest.mark.parametrize("case", CASES)
def test_event(tmp_path, engine, runtime, case):
    argv = (["python3", f"{preparation.IN}/audit.py", case] if runtime == "python" else
            ["node", "--require", f"{preparation.IN}/channels.cjs", "/work/shop.cjs", case])
    result, log = run(tmp_path, engine, runtime, argv)
    version, = [line.removeprefix("VERSION ") for line in log if line.startswith("VERSION ")]
    events = [json.loads(line[6:]) for line in log if line.startswith("EVENT ")]
    contacts = result.get("contacts", [])
    line = LINES[runtime][CASES.index(case)]
    assert [(row["host"], row["port"]) for row in contacts] == [(HOST, 443)]
    together = any(kind == "requested" and port == 443 and at == line for _, kind, port, at in events)
    conflict = any(at is not None and at != line for _, _, _, at in events)
    print("PROBE", json.dumps(dict(runtime=runtime, version=version, case=case, expected=line,
                                   contacts=contacts, events=events, eligible=together and not conflict)), flush=True)


def test_phases(tmp_path, engine):
    """Use the production command builder, test loop, app driver and a minimal local HTTP visitor."""
    from daodan.core.dynamic import runner

    project = tmp_path / "input"
    project.mkdir()
    for file in ("shop.cjs", "server.cjs"):
        shutil.copyfile(HERE / file, project / file)
    call = {"runner": "node", "root": ".", "argv": ["node", "shop.cjs", "direct"], "declared_in": "shop.cjs"}
    app = {**call, "family": "node", "mode": "start", "argv": ["node", "server.cjs"], "declared_in": "server.cjs",
           "port": 3210, "surface": "web", "build": call, "verify": [{**call, "path": "shop.cjs"}]}

    def scripts(plan, restores, own):
        return runner.build_scripts(plan, restores, own, extra_after_prepare=["node /work/shop.cjs direct || exit 1"],
                                    per_process=lambda *_: {"driver": HERE / "visit.cjs"})

    def options(plan):
        return {"inputs": {f"{preparation.IN}/visit.cjs": HERE / "visit.cjs"}}

    with egress.analysis(str(project), allow_all_hosts=True):
        result = runner.run_processes(project, {"apps": [app], "roots": [], "gaps": []}, tmp_path / "result",
                                      engine=engine, script_builder=scripts, run_options=options)
        for answer in egress.answered(str(project)):
            print("KIRI", answer["host"], answer["answer"])
    phases = ("install", "build", "test", "start", "explore")
    contacts = result.get("contacts", [])
    gaps = [g["kind"] for g in result.get("contact_gaps", [])]
    visited = (tmp_path / "result" / Path(preparation.OUT).name / "visited.json").is_file()
    print("RESULT", json.dumps(dict(contacts=contacts, gaps=gaps, state=result["state"], visited=visited,
                                    issues=[g["kind"] for g in result["gaps"]])))
    assert result["state"] == "ran" and [a["state"] for a in result["apps"]] == ["ready"]
    assert visited
    # Tool resolution can contact its own hosts during setup. Keep those rows and check their phase too.
    assert all(row["phase"] == "install" for row in contacts if row["host"] != HOST)
    assert [row for row in contacts if row["host"] == HOST] == [
        {"host": HOST, "port": 443, "phase": phase} for phase in phases]
    assert gaps == ["contact_origin_unknown"]
