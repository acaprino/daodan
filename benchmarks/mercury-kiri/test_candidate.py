"""The driver of the candidate on invented data: two stand-in revisions, one small shop, no network and no container.

    python -B -m pytest benchmarks/mercury-kiri/test_candidate.py -q

A stand-in revision is the real side process (`side.py`) with a `discovery.measure` that copies the records of a real
fast scan of the shop and then changes what the test says. The real pair waits for the Windows containers workflow.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import candidate  # noqa: E402
import revisions  # noqa: E402
import side  # noqa: E402

from daodan.core.engine_pass import _process_alive  # noqa: E402

REPO = candidate.REPO
SHOP = {
    "package.json": json.dumps(
        {"name": "shop", "version": "1.0.0", "dependencies": {"react": "^18.2.0", "zod": "3.1.0"}}
    ),
    "docker-compose.yml": "services:\n  db:\n    image: postgres:16\n",
    "api/pyproject.toml": '[project]\nname = "api"\nversion = "0.1"\ndependencies = ["fastapi>=0.1"]\n',
    "api/main.py": "import fastapi\n",
}
PINS = {
    "a": {"commit": "a" * 40, "version": "1-daodan.35", "sha256": "0" * 64, "archive": "x"},
    "b": {"commit": "b" * 40, "version": "1-daodan.43", "sha256": "1" * 64, "archive": "x"},
}
BASELINE = """
import json, sys
from contextlib import nullcontext as no_model
sys.path.append({repo!r})
def require_kiri(): pass
def verify_stubs(snap): pass
"""
DISCOVERY = """
import json, os, shutil, sys, time
from pathlib import Path
def measure(project, out, *, fast_scan):
    assert not fast_scan
    from daodan.core import stack_analyser
    stack_analyser.VERSION = {version!r}
    shutil.copytree({canned!r}, out)
    result = json.loads((out / "result.json").read_text())
    sources = result["premap"]["sources"]
    def edit(name, change):
        record = json.loads((out / name).read_text())
        change(record)
        (out / name).write_text(json.dumps(record))
{body}
    return result
"""
READERS = {
    "a": 'sources["renovate@1"] = {"state": "ran", "seconds": 1.5}\n',
    "b": 'sources["mercury-manifests@1"] = {"state": "ran", "seconds": 0.2}\n',
}


def git(folder, *words):
    identity = ("-c", "user.name=shop", "-c", "user.email=shop@example.com", "-c", "commit.gpgsign=false")
    subprocess.run(["git", *identity, *words], cwd=folder, check=True, capture_output=True)


def repository(folder, files):
    for name, text in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text)
    git(folder, "init", "-q")
    git(folder, "add", "-A")
    git(folder, "commit", "-q", "-m", "shop")
    return revisions.git(folder, "rev-parse", "HEAD")


@pytest.fixture(scope="session")
def scanned(tmp_path_factory):
    """Steps 1 to 4 without model commands on the shop: `plain`, with one file more, and with one file changed."""
    root = tmp_path_factory.mktemp("scanned")
    project = root / "project"
    project.mkdir()
    commit = repository(project, SHOP)
    script = (
        "import json, sys; from pathlib import Path; "
        f"sys.path[:0] = [{str(REPO)!r}, {str(REPO / 'benchmarks/module-discovery')!r}]; import discovery; "
        "out = Path(sys.argv[2]); answer = discovery.measure(Path(sys.argv[1]), out, fast_scan=True); "
        "answer['network'] = [{'host': 'registry.npmjs.org', 'port': '443', 'tool': 'npm', 'answer': 'once'}]; "
        "sources = answer['premap']['sources']; "
        "answer['premap']['sources'] = {k: v for k, v in sources.items() "
        "if v['state'] != 'not_run' and not k.startswith('mercury')}; "
        "(out / 'result.json').write_text(json.dumps(answer))"
    )

    def scan(name):
        command = [sys.executable, "-B", "-c", script, str(project), str(root / name)]
        subprocess.run(command, check=True, capture_output=True)

    scan("plain")
    (project / "main.tf").write_text('resource "aws_s3_bucket" "shop" {}\n')
    scan("more")
    (project / "main.tf").unlink()
    (project / "package.json").write_text(SHOP["package.json"].replace("3.1.0", "3.2.0"))
    scan("changed")
    (project / "package.json").write_text(SHOP["package.json"])
    return root, commit


@pytest.fixture
def measured(scanned, tmp_path, monkeypatch):
    """`run(a=..., b=..., order=...)` measures the shop with two stand-in revisions and gives the record it leaves."""
    root, commit = scanned
    source = json.dumps({"repo": "https://github.com/acme/shop", "commit": commit})
    monkeypatch.setattr(candidate, "checkout_source", lambda target, _: shutil.copytree(root / "project", target))
    session = candidate.Session(tmp_path / "work", {"name": "invented", "slot": "7"})
    session.base["pins"] = PINS
    logs = tmp_path / "logs"
    logs.mkdir()

    def revisions(a="", b="", canned=None):
        shutil.rmtree(session.root, ignore_errors=True)
        for key, body in (("a", a), ("b", b)):
            body = "".join(f"    {line}\n" for line in (READERS[key] + body).splitlines())
            discovery = DISCOVERY.format(
                version=PINS[key]["version"], canned=str(root / (canned or {}).get(key, "plain")), body=body
            )
            files = {
                "benchmarks/step4-baseline/baseline.py": BASELINE.format(repo=str(REPO)),
                "benchmarks/module-discovery/discovery.py": discovery,
                "examples/shop/source.json": source,
                "examples/market/source.json": source,
            }
            for name, text in files.items():
                (session.root / key / name).parent.mkdir(parents=True, exist_ok=True)
                (session.root / key / name).write_text(text)

    def run(order="ab", **changes):
        revisions(**changes)
        record = session.pair("shop", order, logs)
        published = json.loads((logs / "shop.log").read_bytes())
        assert published == json.loads(json.dumps(record))
        return published

    run.session, run.logs, run.revisions = session, logs, revisions
    return run


# The two revisions ----------------------------------------------------------------------------------------------------


@pytest.fixture
def revision(tmp_path):
    """An invented Daodan whose recogniser and archive agree, and the pin that names it."""
    origin = tmp_path / "origin"
    origin.mkdir()
    archive = "a shipped recogniser"
    digest = revisions.hashlib.sha256(archive.encode()).hexdigest()
    files = {
        "daodan/core/stack_analyser.py": f'import nowhere\nVERSION = "1-daodan.44"\nSHA256 = "{digest}"\n',
        revisions.ARCHIVE: archive,
        "viewer/src/page.ts": "the sparse checkout leaves this out",
    }
    commit = repository(origin, files)
    return origin, {"commit": commit, "version": "1-daodan.44", "sha256": digest}


def test_the_committed_candidate_is_a_full_pin():
    chosen = revisions.pins()
    assert chosen["a"] == revisions.REFERENCE and len(chosen["b"]["commit"]) == 40


@pytest.mark.parametrize(
    "change, cause",
    [
        ({"commit": "10cd33a70"}, "commit is not 40"),
        ({"commit": "B" * 40}, "commit is not 40"),
        ({"commit": "develop"}, "commit is not 40"),
        ({"sha256": "3f4d"}, "sha256 is not 64"),
        ({"ref": "develop"}, "must hold commit, version and sha256"),
        ({"commit": revisions.REFERENCE["commit"]}, "names the reference itself"),
    ],
)
def test_an_incomplete_pin_is_refused_before_anything_is_fetched(tmp_path, change, cause):
    chosen = tmp_path / "candidate.json"
    chosen.write_text(json.dumps({"commit": "b" * 40, "version": "1-daodan.43", "sha256": "1" * 64, **change}))
    with pytest.raises(revisions.Refused, match=cause):
        revisions.pins(chosen)


def test_a_checkout_is_verified_against_its_commit_its_declaration_and_its_archive(tmp_path, revision):
    origin, pin = revision
    folder = tmp_path / "b"
    side.checkout(folder, pin["commit"], origin.as_uri())
    pin = {**pin, "archive": revisions.ARCHIVE}
    assert revisions.verify(folder, pin) == {
        **{k: pin[k] for k in ("commit", "version", "sha256")},
        "archive_sha256": pin["sha256"],
    }
    assert not (folder / "viewer").exists()
    for name, value in (("commit", "c" * 40), ("version", "1-daodan.45"), ("sha256", "2" * 64)):
        with pytest.raises(revisions.Refused, match=f"{name} "):
            revisions.verify(folder, {**pin, name: value})
    (folder / revisions.ARCHIVE).write_text("another recogniser")
    with pytest.raises(revisions.Refused, match="archive_sha256 "):
        revisions.verify(folder, pin)


def test_a_wrong_pin_leaves_a_record_for_every_pair_asked_for(tmp_path, revision, monkeypatch):
    """A later commit than the reviewed one, with the reviewed digest: nothing is measured and nothing disappears."""
    origin, pin = revision
    monkeypatch.setattr(revisions, "REFERENCE", {**pin, "archive": revisions.ARCHIVE})
    monkeypatch.setattr(candidate, "checkout", lambda folder, commit: side.checkout(folder, commit, origin.as_uri()))
    (origin / revisions.ARCHIVE).write_text("a recogniser nobody reviewed")
    git(origin, "commit", "-q", "-am", "later")
    later = revisions.git(origin, "rev-parse", "HEAD")
    (tmp_path / "candidate.json").write_text(json.dumps({**pin, "commit": later}))
    work, logs = tmp_path / "work", tmp_path / "logs"
    work.mkdir(), logs.mkdir()
    session = candidate.Session(work, {"name": "invented", "slot": None}).open(tmp_path / "candidate.json")
    for case in ("shop", "market"):
        record = session.pair(case, "ab", logs)
        assert (record["state"], record["class"]) == ("not_started", "incomplete")
        assert "archive_sha256" in record["cause"]
        assert json.loads((logs / f"{case}.log").read_bytes())["state"] == "not_started"
    assert session.base["verified"].keys() == {"a"}


# A pair ---------------------------------------------------------------------------------------------------------------


def test_a_complete_pair_holds_what_the_comparison_needs(measured):
    record = measured()
    assert (record["state"], record["class"], record["reasons"], record["cause"]) == (
        "complete",
        "comparable",
        [],
        None,
    )
    assert record["pins"] == PINS and record["runner"]["slot"] == "7"
    for key in "ab":
        arm = record["arms"][key]
        assert arm["state"] == "ran" and arm["seconds"] >= 0 and arm["analyzer"] == PINS[key]["version"]
        assert {"recognize_stack", "find_modules"} <= arm["steps"].keys()
        assert arm["inventory_digest"] == record["digest"] and arm["perimeter"]["files"] == len(SHOP)
        assert arm["recogniser"] == [{"checker": "stack-analyser", "state": "ran"}]
        assert arm["decisions"][0]["answer"] == "once" and arm["decisions"][0]["port"] == "443"
    assert record["before"]["ran"] == ["renovate"] and record["after"]["ran"] == ["mercury-manifests"]
    assert record["totals"]["identity"][2:] == [0, 0]


@pytest.mark.parametrize("order", ["ab", "ba"])
def test_the_order_is_the_one_asked_for_and_a_is_always_the_reference(measured, order):
    record = measured(order=order, b='edit("premap.json", lambda d: d["packages"].pop())')
    first, second = (record["arms"][key]["monotonic"] for key in order)
    assert list(record["arms"]) == list(order) and first[1] <= second[0]
    assert record["before"]["ran"] == ["renovate"]
    assert [row[:3] for row in record["traced"]["premap.packages"]["lost"]] == [["npm", "zod", "package.json"]]


def test_an_entry_lost_while_another_arrives_is_seen_at_the_same_count(measured):
    change = 'edit("premap.json", lambda d: d["packages"][-1].update(name="yup"))'
    record = measured(b=change)
    assert record["totals"]["identity"] == [4, 4, 1, 1]  # react, zod, postgres and fastapi
    assert record["changes"]["identity"] == {"lost": [["npm", "zod"]], "added": [["npm", "yup"]]}
    packages = record["traced"]["premap.packages"]
    assert packages["rows"] == [4, 4]
    assert packages["lost"][0][:3] == ["npm", "zod", "package.json"] and "stack-analyser" in packages["lost"][0][3]


def test_a_library_no_longer_given_to_its_module_is_a_loss_with_the_same_packages(measured):
    drop = 'edit("technologies.json", lambda d: next(m for m in d["modules"] if m["id"] == "api")["libraries"].clear())'
    record = measured(b=drop)
    assert record["totals"]["identity"][2:] == [0, 0]
    libraries = record["traced"]["technologies.libraries"]
    assert [row[:4] for row in libraries["lost"]] == [["api", "pypi", "fastapi", "api/pyproject.toml"]]


def test_a_fact_without_its_source_and_a_fact_from_another_source_are_told_apart(measured):
    a = 'edit("premap.json", lambda d: [p.update(sources=["renovate@44"]) for p in d["packages"]])'
    b = (
        'edit("premap.json", lambda d: [p.update(sources=["mercury-manifests@1"] if p["name"] != "zod" else []) '
        'for p in d["packages"]])'
    )
    packages = measured(a=a, b=b)["traced"]["premap.packages"]
    assert packages["lost"] == packages["added"] == []
    assert packages["moved"] == {"renovate > ": 1, "renovate > mercury-manifests": 3}
    assert packages["unattributed"] == [["npm", "zod", "package.json"]]


def test_a_gap_that_another_reader_states_is_the_same_gap(measured):
    """The reader that replaces another one says in its place what neither could read."""
    gap = 'edit("premap.json", lambda d: d["gaps"].append(dict(kind="model_partial", source="{}", path="ci.yml#L3")))'
    gaps = measured(a=gap.format("renovate"), b=gap.format("mercury-ci"))["traced"]["premap.gaps"]
    assert gaps["lost"] == gaps["added"] == [] and gaps["moved"] == {"renovate > mercury-ci": 1}


def test_a_new_kind_of_file_is_allowed_and_another_content_is_not(measured):
    record = measured(canned={"b": "more"})
    assert record["class"] == "comparable"
    assert record["inventory_changes"]["added"] == ["main.tf"] and record["inventory_changes"]["lost"] == []
    record = measured(canned={"b": "changed"})
    assert (record["state"], record["class"]) == ("complete", "invalid")
    assert record["reasons"] == ["changed contents"]


@pytest.mark.parametrize(
    "change, reason",
    [
        ({"a": 'sources["renovate@1"]["state"] = "failed"'}, "a: renovate failed"),
        ({"a": 'sources["renovate@1"]["state"] = "not_run"'}, "a: renovate not_run"),
        ({"a": 'del sources["renovate@1"]'}, "a: renovate absent"),
        ({"b": 'sources["mercury-manifests@1"]["state"] = "unavailable"'}, "b: mercury-manifests unavailable"),
        ({"b": 'del sources["mercury-manifests@1"]'}, "b: no dependency reader among the sources"),
        (
            {"b": 'sources["renovate@1"] = {"state": "ran", "seconds": 1}'},
            "b: renovate is among the candidate's sources",
        ),
        (
            {"b": 'edit("stack.json", lambda d: d["checkers"][0].update(state="failed"))'},
            "b: the recogniser did not run",
        ),
    ],
)
def test_a_reader_that_failed_or_is_missing_classifies_the_pair_and_keeps_its_evidence(measured, change, reason):
    record = measured(**change)
    expected = "invalid" if "renovate is among" in reason else "source_missing"
    assert (record["state"], record["class"]) == ("complete", expected)
    assert record["reasons"][0] == reason
    assert record["before"]["s"] >= 0 and record["totals"]["identity"] and record["arms"]["b"]["sources"]


def test_a_reader_that_was_not_needed_does_not_make_the_pair_incomparable(measured):
    record = measured(b='sources["mercury-manifests@1"]["state"] = "not_needed"')
    assert record["class"] == "comparable" and record["after"]["ran"] == []


@pytest.mark.parametrize(
    "order, body, state, cause",
    [
        (
            "ab",
            'return {"state": "failed", "failed": {"find_modules": {"failed": "no engine"}}, "network": []}',
            "failed",
            "find_modules: no engine",
        ),
        ("ba", 'raise ValueError("token=hunter2 at https://user:hunter2@shop.example/api")', "failed", "ValueError"),
        ("ab", 'raise type("Blocked", (RuntimeError,), {})("cgroup v2 is missing")', "blocked", "cgroup v2 is missing"),
        ("ba", "os._exit(3)", "crashed", "code 3"),
    ],
)
def test_a_side_that_fails_leaves_the_pair_in_the_count_with_its_cause(measured, order, body, state, cause):
    record = measured(a=body, order=order)
    assert (record["state"], record["class"]) == ("incomplete", "incomplete")
    assert record["arms"]["a"]["state"] == state and cause in record["cause"]
    # the evidence of the other side is not thrown away
    assert record["arms"]["b"]["state"] == "ran" and record["after"]["ran"] == ["mercury-manifests"]
    assert "hunter2" not in "".join(log.read_text() for log in measured.logs.glob("*.log"))


def test_a_side_out_of_time_is_ended_with_what_it_started(measured, monkeypatch, tmp_path):
    monkeypatch.setattr(candidate, "SIDE", 10)  # the other side ends within it on a slow runner too
    alive = tmp_path / "alive"
    child = (
        f"import time, pathlib; [(pathlib.Path({str(alive)!r}).write_text(str(n)), time.sleep(.2)) for n in range(999)]"
    )
    record = measured(b=f"import subprocess; subprocess.Popen([sys.executable, '-c', {child!r}]); time.sleep(60)")
    assert record["arms"]["b"]["state"] == "timeout" and record["cause"] == "b timeout: not ended within 10 s"
    assert record["arms"]["a"]["state"] == "ran" and record["state"] == "incomplete"
    last = alive.read_text()
    time.sleep(1)
    assert alive.read_text() == last  # the program the side had started is gone too


def test_a_runner_without_time_left_records_both_sides(measured):
    measured.session.deadline = time.monotonic()
    record = measured()
    assert {arm["state"] for arm in record["arms"].values()} == {"not_run"}
    assert record["cause"] == "a not_run: the runner's time ended before this side"


def test_a_stopped_list_ends_the_side_at_work(measured, monkeypatch, tmp_path):
    """What `kill` does to the list: the driver ends the side it was waiting for, and its record says where it was."""
    seen = tmp_path / "pid"
    measured.revisions(a=f"Path({str(seen)!r}).write_text(str(os.getpid())); time.sleep(60)")

    class Stopped(subprocess.Popen):
        def wait(self, timeout=None):
            while timeout == candidate.SIDE:
                if seen.is_file():
                    raise SystemExit(143)
                time.sleep(0.05)
            return super().wait(timeout)

    monkeypatch.setattr(subprocess, "Popen", Stopped)
    with pytest.raises(SystemExit):
        measured.session.pair("shop", "ab", measured.logs)
    assert not _process_alive(int(seen.read_text()))
    assert json.loads((measured.logs / "shop.log").read_bytes())["phase"] == "side a"


def test_no_host_address_or_command_reaches_the_logs(measured):
    phase = {"phase": "execute", "command": ["sh", "-c", "mvn -Dpassword=hunter2"], "outcome": "exited", "exit_code": 0}
    body = (
        'folder = out / "premap-runs/maven/results/0"; folder.mkdir(parents=True)\n'
        'said = "DAODAN-RESOLVED java@21.0.2\\nmise maven@3.9.9 installed\\nDAODAN-MISSING node@99 no release\\n"\n'
        '(folder / "stderr").write_text(said + "https://user:hunter2@repo.example\\n")\n'
        f"rows = json.dumps({phase!r}) + '\\n' + '{{\"phase\": \"exec'\n"
        '(out / "premap-runs/maven/container-runs.jsonl").write_text(rows)'
    )
    maven = measured(b=body)["arms"]["b"]["containers"]["maven"]
    assert maven["installed"] == ["java@21.0.2", "maven@3.9.9"] and maven["missing"] == ["node@99"]
    assert [(row["phase"], row["outcome"], row["exit_code"]) for row in maven["phases"]] == [("execute", "exited", 0)]
    published = "".join(log.read_text() for log in measured.logs.glob("*.log"))
    assert "hunter2" not in published and "registry.npmjs.org" not in published


# Step 9 ---------------------------------------------------------------------------------------------------------------

STEP9 = """
def inputs(manifest):
    from daodan.core import stack_analyser
    assert manifest.name == "manifest.sqlite" and manifest.is_file()
    return {"stack": {"analyser": stack_analyser.VERSION}, "facts": {}, "environment": [], "references": []}
"""


@pytest.mark.parametrize(
    "text, state, cause",
    [
        (STEP9, "ran", None),
        (None, "missing", "FileNotFoundError"),
        ("def inputs(manifest): return {1, 2}", "failed", "TypeError"),
    ],
)
def test_the_input_of_step_9_is_kept_for_each_side_and_never_costs_the_pair(measured, monkeypatch, text, state, cause):
    """`step9.py` is the file beside the driver, whatever revision is measured, and it imports that revision."""
    driver = measured.session.root.parent / "driver"
    driver.mkdir()
    shutil.copy(candidate.HERE / "side.py", driver)
    if text:
        (driver / "step9.py").write_text(text)
    monkeypatch.setattr(candidate, "HERE", driver)
    record = measured()
    assert (record["state"], record["class"]) == ("complete", "comparable")
    for key in "ab":
        kept = json.loads((measured.logs / f"shop.step9-{key}.log").read_bytes())
        assert (kept["arm"], kept["state"], kept["pin"]) == (key, state, PINS[key])
        assert record["arms"][key]["step9"]["state"] == state
        if cause:
            assert cause in kept["cause"]
        else:
            assert kept["inputs"]["stack"]["analyser"] == PINS[key]["version"]


def test_every_row_is_kept_for_a_comparison_made_later(measured):
    measured()
    kept = json.loads((measured.logs / "shop.rows-b.log").read_bytes())
    assert kept["project"]["repo"] == "https://github.com/acme/shop"
    assert ["api", "pypi", "fastapi", "api/pyproject.toml"] in [
        row[:4] for row in kept["rows"]["technologies.libraries"]
    ]


# One case again -------------------------------------------------------------------------------------------------------


def test_a_list_started_again_measures_only_what_has_no_complete_record(measured, monkeypatch, tmp_path):
    """The first start of the list, from a file, loses `market`. The second measures it alone, and its record keeps the
    first attempt. Another candidate starts from nothing, and leaves the records of the first where they are."""
    asked, real, chosen = [], candidate.Session.pair, {**PINS}

    def opened(self):
        self.base["pins"] = chosen
        return self

    def pair(self, case, order, folder, earlier):
        asked.append(f"{order}-{case}")
        return real(self, case, order, folder, earlier)

    monkeypatch.setattr(candidate, "CASES", ["market", "shop"])
    monkeypatch.setattr(candidate, "pins", lambda: chosen)
    monkeypatch.setattr(candidate.Session, "open", opened)
    monkeypatch.setattr(candidate.Session, "pair", pair)
    out, names = tmp_path / "out" / ("b" * 12), tmp_path / "pairs.txt"
    names.write_text("ab-shop ba-market\n\n")

    def start():
        asked.clear()
        code = candidate.main(["--work", str(measured.session.root), "--out", str(out.parent), f"@{names}"])
        return code, [*asked]

    measured.revisions(b='if "market" in str(project): raise OSError("the disk is full")')
    assert start() == (1, ["ab-shop", "ba-market"])
    first = (out / "shop.log").read_bytes()
    assert json.loads((out / "market.log").read_bytes())["cause"] == "b failed: OSError: the disk is full"
    measured.revisions()
    assert start() == (0, ["ba-market"])
    assert (out / "shop.log").read_bytes() == first
    again = json.loads((out / "market.log").read_bytes())
    assert (again["state"], again["cause"]) == ("complete", None)
    assert [(one["state"], one["cause"]) for one in again["earlier"]] == [
        ("incomplete", "b failed: OSError: the disk is full")
    ]
    assert start() == (0, [])
    chosen["b"] = {**PINS["b"], "commit": "c" * 40}
    assert start() == (0, ["ab-shop", "ba-market"])
    assert (out / "shop.log").read_bytes() == first and (out.parent / ("c" * 12) / "shop.log").is_file()


@pytest.mark.parametrize("names", [["ab-nowhere"], ["xy-shop"], ["shop"], ["ab-shop", "ba-shop"]])
def test_a_list_with_a_name_that_is_no_pair_starts_nothing(tmp_path, monkeypatch, names):
    monkeypatch.setattr(candidate, "CASES", ["shop"])
    with pytest.raises(SystemExit):
        candidate.main(["--work", str(tmp_path / "work"), "--out", str(tmp_path / "out"), *names])
    assert not (tmp_path / "work").exists()


def test_a_record_interrupted_in_the_middle_says_where(measured, monkeypatch):
    """What the runner's own time limit leaves: the record of the last finished phase."""

    def stop(self, case, arm, work):
        raise KeyboardInterrupt

    monkeypatch.setattr(candidate.Session, "_side", stop)
    with pytest.raises(KeyboardInterrupt):
        measured()
    left = json.loads((measured.logs / "shop.log").read_bytes())
    assert (left["state"], left["phase"], left["class"]) == ("running", "side a", "incomplete")


@pytest.mark.skipif(sys.platform != "linux", reason="Linux only")
def test_the_list_in_wsl_is_one_at_a_time_and_stops_when_asked(tmp_path):
    """`wsl.sh` with a program in the place of the driver. The side of a driver that was killed is ended first."""
    home, names = tmp_path / "home", tmp_path / "pairs.txt"
    python, here = home / "venv/bin/python", home / "driver/benchmarks/mercury-kiri"
    python.parent.mkdir(parents=True)
    python.write_text('#!/bin/bash\necho "asked: $*"\nexec sleep 60\n')
    python.chmod(0o755)
    names.write_text("ab-shop\n")

    def command(*words):
        return ["bash", str(candidate.HERE / "wsl.sh"), *map(str, words)]

    def say(*words):
        answer = subprocess.run(
            command(*words), env={"MERCURY_KIRI_HOME": str(home)}, capture_output=True, text=True, timeout=30
        )
        return answer.returncode, answer.stdout + answer.stderr

    assert say("run", tmp_path / "nothing")[0] == say("prepare", "a" * 39)[0] == say("other")[0] == 2
    left = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)", str(here / "side.py")])
    at_work = subprocess.Popen(command("run", names), env={"MERCURY_KIRI_HOME": str(home)})
    try:
        assert left.wait(30) < 0
        until = time.monotonic() + 30
        while "asked" not in say("status")[1] and time.monotonic() < until:
            time.sleep(0.05)
        code, said = say("status")
        assert code == 0 and f"at work, process {at_work.pid}" in said
        assert f"asked: -B {here}/candidate.py --work {home}/work --out {home}/out --runner aws-serial @{names}" in said
        assert say("run", names) == (3, "a list is already at work\n")
        assert say("stop")[0] == 0 and at_work.wait(30) < 0
        assert "no list at work" in say("status")[1] and say("stop")[0] == 0
    finally:
        for one in (left, at_work):
            one.kill()
