"""Two consecutive native actions in Kiri, with the step 7 recorder and readers."""
import json
import os
from pathlib import Path
import shlex
import shutil

import pytest

from daodan.core import container, egress, preparation
from daodan.core.dynamic import app
from daodan.core.preparation import display, system_packages

HERE = Path(__file__).parent
EXTRA = {"tk": [], "qt": ["python3-pyqt6", "qt6-qpa-plugins"], "gtk": ["gir1.2-gtk-4.0"]}
OUTPUTS = ["app-0.json", "window-0.json", "startup-0.json", "explore-0.json", "state.json", "views.json"]


def measure(home, toolkit):
    project = home / "driver"
    project.mkdir()
    for path in (HERE / "sequence.cjs", HERE / "apps/sequence.py"):
        shutil.copyfile(path, project / path.name)
    for name in ("app.cjs", "ui_window.cjs", "window_tk.py", "window_reader.py", "window_probe.py", "python_record.py"):
        shutil.copyfile(app.DRIVER.parent / name, project / name)
    install = system_packages.install(["xvfb", *display.WINDOW, *EXTRA[toolkit]])
    setup = ["set -e", "export DEBIAN_FRONTEND=noninteractive", system_packages.UPDATE,
             install, f"mkdir -p {preparation.T}", preparation.node.UNPACK]
    modes = ["batch", "guided", "remaining", "pair", "same"]
    runs = [shlex.join([*shlex.split(display.PRIVATE_SCREEN), "node", "sequence.cjs", toolkit, mode]) for mode in modes]
    out = home / "execution"
    with egress.analysis(str(project), allow_all_hosts=True):
        result = container.run_in_container(
            project, ["sh", "-ec", "\n".join(runs)], image=preparation.IMAGE,
            env={"PATH": preparation.PATH, "HOME": "/tmp", "TMPDIR": "/tmp"},
            prepare=["sh", "-c", "\n".join(setup)], keep_root=True,
            registries=system_packages.ARCHIVES, out_dir=out,
            inputs={f"{preparation.IN}/node.tar.gz": preparation.fetched(*preparation.NODE)},
            outputs={f"/tmp/{mode}": OUTPUTS for mode in modes}, timeout=200)
        print("DECISIONS", toolkit, json.dumps(egress.answered(str(project))), flush=True)
    assert result.get("state") == "done" and result.get("exit_code") == 0, result
    return out


def evidence(folder):
    def read(name):
        return json.loads((folder / f"{name}.json").read_bytes())

    ready = read("app-0")
    assert ready["state"] == "ready" and not ready["left"], ready
    reading = read("window-0")
    report = app._exploration(folder, 0)
    assert report, reading
    [page] = report["pages"]
    actions = [{"button": c["name"], "state": c["state"], "reason": c.get("reason"),
                "calls": sorted({site["name"] for site in c.get("server_sites", []) if site["file"] == "sequence.py"})}
               for c in page["controls"]]
    state = read("state")
    return {"reader": reading.get("by", "atspi"), "events": state["events"], "heading": state["heading"],
            "actions": actions, "gaps": [g["kind"] for g in report["gaps"]], **read("views")}


@pytest.mark.skipif(os.environ.get("DAODAN_SEQUENCE_SMOKE") != "1", reason="set DAODAN_SEQUENCE_SMOKE=1 to run a real container")
@pytest.mark.parametrize("toolkit", EXTRA)
def test_real_kiri_a_changed_window_has_fresh_native_controls(tmp_path, toolkit):
    out = measure(tmp_path, toolkit)
    batch, guided = evidence(out / "batch"), evidence(out / "guided")
    print("SEQUENCE", toolkit, json.dumps({"batch": batch, "guided": guided}), flush=True)
    assert batch["reader"] == guided["reader"] == ("tk" if toolkit == "tk" else "atspi")
    assert batch["events"] == ["Open"]
    assert guided["attempts"] == ["executed", "stale", "executed"]
    assert guided["events"] == ["Open", "Save"]
    first, second, saved = guided["views"]
    assert (first["heading"], second["heading"], saved["heading"]) == ("Home", "Details", "Saved")
    assert first["id"] != second["id"] == saved["id"]
    assert first["buttons"] == ["Open"] and "Save" in second["buttons"]
    opened, confirmed = guided["actions"]
    assert opened["state"] == confirmed["state"] == "pressed"
    assert "show_details" in opened["calls"] and "rename" in confirmed["calls"]
    visits = {mode: evidence(out / mode) for mode in ("remaining", "pair", "same")}
    print("REMAINING", toolkit, json.dumps(visits), flush=True)
    assert visits["same"]["events"] == ["Open", "Discard"]
    for mode, reason in (("remaining", "window_changed"), ("pair", "multiple_windows")):
        visit = visits[mode]
        assert visit["events"] == ["Open"]
        first, old = visit["actions"]
        assert first["button"] == "Open" and first["state"] == "pressed"
        assert old["button"] == "Discard" and old["state"] == "skipped" and old["reason"] == reason
        assert "window_not_explored" in visit["gaps"]
