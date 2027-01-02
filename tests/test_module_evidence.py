"""F1 of the model-planned start (`docs/plans/avvio-guidato-dal-modello.md`): each module's evidence, computed from what
steps 3 to 6 hold. The CI's jobs and steps with Daodan's verdict, what does not fit named by a gap, a digest of the
text, and a place or a gap for each field of those steps' records. No project code runs: the static steps on a
snapshot, as `test_module_commands.py` builds it."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import dynamic, entry_points, mcp_service, modules, pipeline, premap  # noqa: E402
from daodan.core.delegated_tasks import commands, module_commands  # noqa: E402
from daodan.core.premap import mercury_ci, mercury_ci_files  # noqa: E402
from daodan.core.snapshot_store import resolve_run_snapshot  # noqa: E402
from test_boxes import PACKAGE  # noqa: E402
from test_codebase_map_dynamic_javascript import write  # noqa: E402

WORKFLOW = ".github/workflows/ci.yml"
CI = ("on: push\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n"
      "      - if: matrix.os == 'x'\n        run: apt-get install -y libpq-dev\n      - run: npm test\n"
      "  mac:\n    runs-on: macos-latest\n    steps:\n      - run: brew install vips\n")
JOBS = [{"declared_in": f"{WORKFLOW}#jobs.test", "ubuntu": True, "steps": [True, None, True]},
        {"declared_in": f"{WORKFLOW}#jobs.mac", "ubuntu": False, "steps": [False]}]


def _snapshot(tmp_path: Path, files: dict, *, root: bool = True) -> Path:
    """The records of steps 3, 4 and 6 of a two-module npm workspace with `files`, and its module graph; with `root`
    False, two packages in `apps` and no module at the root."""
    from model_answers import answered, npm_package
    first = ({"package.json": PACKAGE.replace('"name": "shop",', '"name": "shop",\n  "workspaces": ["apps/*"],'),
              "src/main.js": "console.log(1)\n"} if root else
             {"apps/api/package.json": PACKAGE.replace("shop", "api"), "apps/api/src/main.js": "console.log(1)\n"})
    project = write(tmp_path / "shop", {
        **first, "README.md": "# Shop\n",
        "apps/web/package.json": PACKAGE.replace("shop", "web"), "apps/web/src/main.js": "console.log(2)\n", **files})
    service = mcp_service.MapService(project)
    with answered(premap.npm, [npm_package(".", "shop") if root else npm_package("apps/api", "api"),
                               npm_package("apps/web", "web")]):
        service.create_run(".", "r1", engine=False)
        manifest = resolve_run_snapshot(
            project / ".daodan/map/runs/r1",
            json.loads((project / ".daodan/map/runs/r1/state.json").read_text(encoding="utf-8")))
        pipeline.run(manifest, stop="find_entry_points", discovery_only=True, fast_scan=True)
    modules.ensure_graph(manifest)
    return manifest


def test_each_ci_job_has_daodan_s_verdict_on_it_and_on_its_steps():
    doc = {"jobs": {"test": {"daodanUbuntu": True, "steps": [{"daodanUbuntu": True}, {"if": "x", "daodanUbuntu": None}]},
                    "mac": {"daodanUbuntu": False, "steps": [{"daodanUbuntu": False}]},
                    "reuse": {"uses": "./.github/workflows/other.yml", "daodanUbuntu": None}}}
    jobs = [*JOBS[:1], *JOBS[1:]]
    assert mercury_ci._ci_jobs(WORKFLOW, doc) == [
        {**jobs[0], "steps": [True, None]}, jobs[1], {"declared_in": f"{WORKFLOW}#jobs.reuse", "ubuntu": None}]
    facts, _gaps = mercury_ci._workflows({"returncode": 0, "stdout": f"{WORKFLOW}\n{json.dumps(doc)}\n", "stderr": ""},
                                       lambda _: None)
    assert [job["declared_in"] for job in facts["ci_jobs"]] == [f"{WORKFLOW}#jobs.{one}" for one in doc["jobs"]]
    gitlab = {"stages": ["test"], "unit": {"script": ["pytest"]}, "nightly": {"script": ["make"], "rules": [{"if": "$X"}]},
              ".template": {"script": ["x"]}, "notes": {"image": "alpine"}}
    assert mercury_ci._gitlab_ci_jobs(".gitlab-ci.yml", gitlab) == [
        {"declared_in": ".gitlab-ci.yml#unit", "ubuntu": True}, {"declared_in": ".gitlab-ci.yml#nightly", "ubuntu": None}]
    assert [mercury_ci_files.ci_file(rel) for rel in (WORKFLOW, ".github/workflows/a.yaml", ".gitlab-ci.yml",
                                              ".github/workflows/x/a.yml", ".github/ci.yml", "ci.yml")] == [
        True, True, True, False, False, False]


def test_a_job_daodan_runs_with_no_test_it_reads_is_marked_and_the_planner_says_so():
    """A CI step tests with a command no reader knows (`cargo llvm-cov --workspace`): the job is not lost in silence."""
    step = {"daodanUbuntu": True}
    doc = {"jobs": {
        "llvm": {"daodanUbuntu": True, "steps": [{**step, "run": "cargo llvm-cov --workspace"}]},
        "unit": {"daodanUbuntu": True, "steps": [{**step, "run": "pytest"}]},
        "mac": {"daodanUbuntu": False, "steps": [{"daodanUbuntu": False, "run": "cargo llvm-cov --workspace"}]},
        "guarded": {"daodanUbuntu": None, "if": "x", "steps": [{"daodanUbuntu": None, "run": "cargo llvm-cov --workspace"}]},
        "actions": {"daodanUbuntu": True, "steps": [{**step, "uses": "actions/deploy@v1"}]}}}
    facts, gaps = mercury_ci._workflows({"returncode": 0, "stdout": f"{WORKFLOW}\n{json.dumps(doc)}\n", "stderr": ""},
                                      lambda _: None)
    assert {job["declared_in"].rpartition(".")[2]: job.get("tests") for job in facts["ci_jobs"]} == {
        "llvm": False, "unit": None, "mac": None, "guarded": None, "actions": None}
    assert [test["runner"] for test in facts["tests"]] == ["pytest"] and gaps == []  # a fact of the job, no gap
    gitlab = {"llvm": {"script": ["cargo llvm-cov --workspace"]}, "unit": {"script": ["pytest"]},
              "nightly": {"script": ["cargo llvm-cov --workspace"], "rules": [{"if": "$X"}]}}
    facts, _ = mercury_ci._workflows(
        {"returncode": 0, "stdout": f".gitlab-ci.yml\n{json.dumps(gitlab)}\n", "stderr": ""}, lambda _: None)
    assert [job.get("tests") for job in facts["ci_jobs"]] == [False, None, None]
    jobs = [{**JOBS[0], "tests": False}, JOBS[1]]
    assert module_commands._ci({"ci_jobs": jobs}, {}, lambda _rel: None, {})["text"].endswith(
        f" {WORKFLOW}#jobs.test yes steps yes ? yes untested\n {WORKFLOW}#jobs.mac no steps no\n")
    assert "untested: no FOUND test, read its steps." in module_commands.CONTROL


def test_django_test_and_targeted_cargo_test_ci_commands_are_read_without_multiplying_workspace_runs():
    from daodan.core.premap import python_tests

    assert python_tests.runner(["python", "manage.py", "test"]) == ("django test", [])
    assert python_tests.runner(["python3.12", "-Wa", "netbox/manage.py", "test", "netbox/", "--parallel"]) == (
        "django test", ["netbox/", "--parallel"])
    assert python_tests.runner(["uv", "run", "--frozen", "./manage.py", "test", "--parallel", "auto"]) == (
        "django test", ["--parallel", "auto"])
    assert python_tests.runner(["coverage", "run", "--omit=*/tests/*", "--source=hc", "manage.py", "test"]) == (
        "django test", [])
    assert python_tests.runner(["django-admin", "test", "apps"]) == ("django test", ["apps"])
    assert python_tests.runner(["python", "-m", "django", "test", "--noinput"]) == ("django test", ["--noinput"])
    for non_test in (["python", "manage.py", "migrate"], ["python", "manage.py", "runserver"],
                     ["python", "other.py", "test"], ["coverage", "run", "manage.py", "check"]):
        assert python_tests.runner(non_test) == (None, [])

    step = {"daodanUbuntu": True}
    django_doc = {"jobs": {"coverage": {"daodanUbuntu": True, "steps": [
        {**step, "run": "sudo apt-get update -qq && sudo apt-get install -y libcurl4-openssl-dev"},
        {**step, "run": "coverage run --source=hc manage.py test"},
    ]}, "matrix": {"daodanUbuntu": True, "steps": [{**step, "run": "python manage.py test"}]}}}
    django_facts, django_gaps = mercury_ci._workflows(
        {"returncode": 0, "stdout": f"{WORKFLOW}\n{json.dumps(django_doc)}\n", "stderr": ""}, lambda _: None)
    assert django_gaps == []
    assert [(t["runner"], t["argv"]) for t in django_facts["tests"]] == [
        ("django test", ["coverage", "run", "--source=hc", "manage.py", "test"])]
    assert all(job.get("tests") is not False for job in django_facts["ci_jobs"])
    assert [p["name"] for p in django_facts["packages"] if not p.get("optional")] == ["libcurl4-openssl-dev"]

    release_wf = ".github/workflows/release.yml"
    release_doc = {"jobs": {"linux": {"daodanUbuntu": True, "steps": [
        {**step, "run": "cargo test --release"},
        {**step, "run": "cargo test --features sqlite"},
    ]}}}
    ci_doc = {"jobs": {"test": {"daodanUbuntu": None, "steps": [
        {"daodanUbuntu": None, "run": "cargo test"},
        {"daodanUbuntu": None, "run": "cargo test -p alacritty_terminal --no-default-features"},
    ]}}}
    cargo_out = f"{release_wf}\n{json.dumps(release_doc)}\n{WORKFLOW}\n{json.dumps(ci_doc)}\n"
    cargo_facts, _ = mercury_ci._workflows({"returncode": 0, "stdout": cargo_out, "stderr": ""}, lambda _: None)
    assert [t["argv"] for t in cargo_facts["tests"]] == [
        ["cargo", "test", "--release"],
        ["cargo", "test", "-p", "alacritty_terminal", "--no-default-features"],
    ]


def test_the_ci_files_are_whole_with_their_verdicts_and_what_does_not_fit_is_listed_and_named():
    files = {WORKFLOW: CI, ".github/workflows/big.yml": "x: 1\n" * 9_000, "README.md": "# Shop\n"}
    ci = module_commands._ci({"ci_jobs": JOBS}, files, files.get, {rel: len(body) for rel, body in files.items()})
    assert ci["text"].startswith(f"=== {WORKFLOW} ===\n1| on: push\n")
    assert ci["text"].endswith(
        "CI:\n .github/workflows/big.yml 45000\n .github/workflows/big.yml no verdict\n"
        f" {WORKFLOW}#jobs.test yes steps yes ? yes\n {WORKFLOW}#jobs.mac no steps no\n")
    assert ci["whole"] == [WORKFLOW] and ci["left"] == [".github/workflows/big.yml"]
    assert ci["listed"] == {".github/workflows/big.yml": 45_000}  # the answer may ask it
    # a job whose file the snapshot cannot read is still a verdict; the file is named, not silently dropped
    gone = module_commands._ci({"ci_jobs": JOBS}, {}, lambda _rel: None, {})
    assert gone["text"] == (f"CI:\n {WORKFLOW} not readable\n {WORKFLOW}#jobs.test yes steps yes ? yes\n"
                            f" {WORKFLOW}#jobs.mac no steps no\n") and gone["unread"] == [WORKFLOW]
    assert module_commands._ci({}, {"README.md": "x"}, files.get, {})["text"] == ""
    # the verdicts are within the room too: past it a count, and the jobs it leaves are named
    room = len(f"CI:\n {WORKFLOW} not readable\n {WORKFLOW}#jobs.test yes steps yes ? yes\n +99999\n")
    tight = module_commands._ci({"ci_jobs": JOBS}, {}, lambda _rel: None, {}, room)
    assert tight["text"].endswith("? yes\n +1\n") and len(tight["text"]) <= room
    assert tight["left"] == [f"{WORKFLOW}#jobs.mac"]
    none = module_commands._ci({"ci_jobs": JOBS}, {}, lambda _rel: None, {}, 5)  # not even the count fits
    assert none["text"] == "" and none["left"] == [f"{WORKFLOW}#jobs.test", f"{WORKFLOW}#jobs.mac"]


def test_every_unit_reads_the_ci_after_the_root_readme_and_a_cut_fact_is_a_gap_that_names_it(tmp_path):
    manifest = _snapshot(tmp_path, {WORKFLOW: CI})
    record = {**commands._premap(manifest), "ci_jobs": JOBS}
    record["starts"] = [*(record.get("starts") or ()), *({"root": ".", "argv": ["node", f"s{i}.js"],
                                                          "declared_in": f"README.md:{i}"} for i in range(25))]
    with module_commands.prepared(manifest, premap_record=record) as (given, read):
        units = given["modules"]
        head = f"=== README.md ===\n1| # Shop\n=== {WORKFLOW} ===\n1| on: push\n"
        assert len(units) == 2 and all(unit["text"].startswith(head) for unit in units.values())
        assert len({unit["text"][:unit["prefix"]] for unit in units.values()}) == 1  # one prefix, sent once
        assert all(f" {WORKFLOW}#jobs.test yes steps yes ? yes\n" in unit["text"][:unit["prefix"]]
                   for unit in units.values())
        assert module_commands.repeated(given) == next(iter(units.values()))["prefix"]
        assert all(WORKFLOW in unit["whole"] and len(unit["digest"]) == 64 for unit in units.values())
        root = next(unit for unit in units.values() if unit["module"]["root"] == ".")
        found = [key for key in root["found"] if key.startswith("starts:")]
        cut = root["left"][f"past the {commands.HEAD_ITEMS} facts of FOUND"]
        assert len(found) > commands.HEAD_ITEMS and found[commands.HEAD_ITEMS] in cut
        _output, gaps = module_commands.check(given, {"modules": {}}, read)
        named = [gap["detail"] for gap in gaps if gap["kind"] == "box_evidence_partial"]
        assert any(found[-1] in detail for detail in named)
    with module_commands.prepared(manifest, premap_record=record) as (again, _read):
        assert {name: unit["digest"] for name, unit in again["modules"].items()} == {
            name: unit["digest"] for name, unit in units.items()}  # the same evidence, the same digest


def test_the_head_is_within_the_call_and_the_digest_holds_the_files_an_answer_may_read(tmp_path, monkeypatch):
    manifest = _snapshot(tmp_path, {WORKFLOW: CI})
    services = [f"s{number}" for number in range(30)]
    record = {**commands._premap(manifest), "ci_jobs": JOBS, "configured_services": [
        {"name": name, "declared_in": f"compose.yaml#services.{name}"} for name in services]}
    readme = len("=== README.md ===\n1| # Shop\n")
    monkeypatch.setattr(module_commands, "CALL_CHARS", readme + 100)  # the root's README fits, the CI file does not
    with module_commands.prepared(manifest, premap_record=record) as (given, read):
        for unit in given["modules"].values():
            assert unit["prefix"] <= module_commands.CALL_CHARS and WORKFLOW not in unit["whole"]
            assert any(WORKFLOW in names for names in unit["left"].values())
            # the services' names, 20 and a count, take their room before the CI's; a gap names the others
            assert unit["text"][:unit["prefix"]].endswith(f"\nSERVICES: {' '.join(services[:20])} +10\n")
            assert unit["left"]["past the 20 names of SERVICES"] == services[20:]
        assert given["services"] == [{"name": name} for name in services]  # what `check` reads, all of them
    texts = {"a.yml": "runs-on: ubuntu-latest", "b.yml": "runs-on: macos-latest!"}  # the same size
    assert module_commands._digest("x", ["a.yml"], texts.get) != module_commands._digest(
        "x", ["a.yml"], {"a.yml": texts["b.yml"]}.get)


def test_the_text_holds_what_the_records_give_where_evidence_places_it(tmp_path):
    """Real values, not only a place for each field: a pre-map fact in FOUND or as its node's mark, the module's name
    and kind in UNIT, the root README in README, each CI job's verdict in CI; a Noir route is in no section."""
    manifest = _snapshot(tmp_path, {WORKFLOW: CI})
    record = {**commands._premap(manifest), "ci_jobs": JOBS}
    graph = json.loads(manifest.with_name("modules.json").read_text(encoding="utf-8"))
    with module_commands.prepared(manifest, premap_record=record) as (given, _read):
        for unit in given["modules"].values():
            text = unit["text"]
            module = next(one for one in graph["modules"] if one["name"] == text.split("UNIT: ", 1)[1].split("\n")[0])
            assert f"\nUNIT: {module['name']}\n" in text and f'"kind":"{module["kind"]}"' in text
            assert text.startswith("=== README.md ===\n1| # Shop\n")
            assert all(f" {job['declared_in']} " in text for job in JOBS)
            assert all(key in text for key in list(unit["found"])[:commands.HEAD_ITEMS])
    assert module_commands.EVIDENCE["entry-points.json noir_entries"].startswith("gap: ")
    route = {"name": "GET /x", "method": "GET", "site": "app.py:3", "module": "web"}
    assert commands.entries(manifest, graph, rows=[route]) == {}


def test_what_no_module_holds_is_the_whole_system_s_text_which_all_units_have_only_where_it_holds_something(tmp_path):
    """F2, step 1: the files and the pre-map commands whose folder no module holds are the system unit's, "", with
    its own unit line, which its gaps name too; None selects it where it holds something, a list of units where it is
    named, and with no module in the graph it holds every file, as the per-unit task asks it."""
    from test_module_commands import _item, _reply
    files = {"Makefile": "up:\n\tcd apps/web && npm run dev\n", "ops/justfile": "deploy:\n    echo deploy\n"}
    manifest = _snapshot(tmp_path, {WORKFLOW: CI, **files}, root=False)
    record = commands._premap(manifest)
    held = {kind: len(record.get(kind) or ()) for kind in ("starts", "tests")}
    record = {**record, "starts": [*(record.get("starts") or ()), {"root": "ops", "argv": ["./deploy.sh"],
                                                                   "declared_in": "ops/justfile:2"}],
              "tests": [*(record.get("tests") or ()), {"root": ".", "argv": ["npm", "test", "--workspaces"],
                                                       "declared_in": f"{WORKFLOW}#jobs.test"}]}
    deploy, workspaces = f"starts:{held['starts']}", f"tests:{held['tests']}"
    with module_commands.prepared(manifest, premap_record=record) as (given, read):
        units = given["modules"]
        assert sorted(units) == ["", "api", "web"]
        system = units[""]["text"]
        assert "\nUNIT: the whole system\n" in system and "\nUNIT: \n" not in system
        assert '\n{"root":".","modules":["api @apps/api","web @apps/web"]}\n' in system
        # a file outside every module's folders is the system's own, in its text alone; the CI is every unit's
        assert "== ops/justfile | just <name> | root ops | static | in UNIT" in system
        assert all("ops/justfile" not in unit["text"] and WORKFLOW in unit["text"] for name, unit in units.items()
                   if name)
        assert "== Makefile | make <name> | root . | static | in UNIT" in system  # a module reads it from above
        # FOUND: the pre-map's commands whose folder no module holds; a module reads those of the folders above it
        assert set(units[""]["found"]) == {deploy, workspaces}
        assert f"\n {deploy} | ./deploy.sh | root ops | ops/justfile:2\n" in system
        assert all(deploy not in unit["found"] and workspaces in unit["found"] for name, unit in units.items() if name)
        assert module_commands.check(given, {"modules": {}}, read)[0] == {
            "modules": {}, "revision": module_commands.identity({}), "base": None}
        # the system unit runs at the root or in a folder no module holds, never in a module's
        assert {".", "ops"} <= set(units[""]["roots"]) and not {"apps/web", "apps/api"} & set(units[""]["roots"])
        nowhere = _reply(_item(node="nope"), _item(type="command", root="apps/web", argv=["true"],
                                                  rests_on=["Makefile"], why="so"),
                         read=[{"path": "nope", "from": None, "to": None}])
        _output, gaps = module_commands.check(given, module_commands.asked(given, lambda *_: nowhere, read), read)
        details = [gap["detail"] for gap in gaps]
        assert {f"{commands.WHOLE}: 'nope' is no node of this module's text",
                f"{commands.WHOLE}: root 'apps/web' is none of the folders this unit runs in",
                f"{commands.WHOLE}: 'nope' is no file this module's text offers to read"} <= set(details)
        assert not any(detail.startswith(":") for detail in details)
    with module_commands.prepared(manifest, premap_record=record, units=["web"]) as (given, _read):
        assert list(given["modules"]) == ["web"]
    with module_commands.prepared(manifest, premap_record=record, units=[""]) as (given, _read):
        assert list(given["modules"]) == [""] and given["modules"][""]["text"] == system
    # no module in the graph, or no graph: the system unit holds every file
    for graph in ({"modules": []}, {}):
        for units in (None, [""]):
            with module_commands.prepared(manifest, graph=graph, premap_record=record, units=units) as (given, _read):
                assert list(given["modules"]) == [""] and "== apps/web/package.json" in given["modules"][""]["text"]
    # every file in a module, no command outside them: no system unit
    with module_commands.prepared(_snapshot(tmp_path / "held", {WORKFLOW: CI})) as (given, _read):
        assert len(given["modules"]) == 2 and "" not in given["modules"]


def test_a_desktop_toolkit_import_is_a_fact_of_the_unit_that_holds_the_importing_file(tmp_path):
    """The imports the stack step read (`commands._gui`), as the per-unit task gives them (`GUI_IMPORT`): in the
    UNIT line of the unit whose file imports, the first `HEAD_ITEMS`, the others named by a gap; the importing file
    may be asked, as a source file."""
    from daodan.core import stack_recognition
    window = "apps/web/src/window.py"
    manifest = _snapshot(tmp_path, {window: "import tkinter\n" * 21})
    record = commands._premap(manifest)
    signs = [{"sign": "source", "source": "stack-analyser", "path": window, "value": "tkinter", "line": line}
             for line in range(1, 22)]
    stack_recognition._publish(manifest, {"schema": stack_recognition.SCHEMA, "found": [{"id": "tkinter",
                                                                                          "signs": signs}],
                                          "inventory_digest": record["binding"]["inventory_digest"]})
    with module_commands.prepared(manifest, premap_record=record) as (given, read):
        web = next(unit for unit in given["modules"].values() if unit["module"]["root"] == "apps/web")
        meta = json.loads(web["text"].split("\nUNIT: ", 1)[1].splitlines()[1])
        assert meta["gui_imports"] == [{"path": window, "tech": "tkinter", "import": "tkinter", "line": line}
                                       for line in range(1, commands.HEAD_ITEMS + 1)]
        assert web["left"][f"past the {commands.HEAD_ITEMS} desktop toolkit imports"] == [f"{window}:21"]
        assert all("gui_imports" not in unit["text"] for unit in given["modules"].values() if unit is not web)
        assert web["readable"][window] is False
        _output, gaps = module_commands.check(given, {"modules": {}}, read)
        assert any(f"{window}:21" in gap["detail"] for gap in gaps if gap["kind"] == "box_evidence_partial")


def test_every_field_of_the_records_of_steps_3_to_6_has_a_place_in_the_text_or_a_gap(tmp_path):
    """The plan's check of F1: the fields of the records of steps 3 to 6 (each facet of the pre-map and of the entry
    points, the fields of the records a snapshot writes and of their modules, the tables of the calls) each have a
    section of the unit's text or a gap with why (`module_commands.EVIDENCE`)."""
    from daodan.core import edge_store
    manifest = _snapshot(tmp_path, {WORKFLOW: CI})
    fields = {f"premap.json {facet}" for facet in premap.IDENTITY}
    fields |= {f"entry-points.json {facet}" for facet in entry_points.IDENTITY}
    for name in ("stack.json", "premap.json", "modules.json", "technologies.json", "entry-points.json"):
        record = json.loads(manifest.with_name(name).read_text(encoding="utf-8"))
        fields |= {f"{name} {field}" for field in record}
        fields |= {f"{name} modules[].{field}" for one in record.get("modules") or () if isinstance(one, dict)
                   for field in one}
    written = edge_store.write_edge_store(tmp_path / "engine-edges.sqlite", [], {})
    with sqlite3.connect(written) as connection:
        tables = [row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
    assert {"edges", "holes", "externals"} <= set(tables)
    fields |= {f"engine-edges {table}" for table in tables}
    fields |= {f"{dynamic.BASE} {field}" for field in dynamic.base({}, {})}  # step 7's, which `prepared` is given
    assert fields - module_commands.EVIDENCE.keys() == set()
    assert {"BASE", "SERVICES"} <= set(module_commands.SECTIONS)
    assert module_commands.EVIDENCE["base.json plan"] == "BASE"
    assert all("SERVICES" in module_commands.EVIDENCE[field] for field in (
        "premap.json services", "premap.json configured_services", "technologies.json configured_services",
        "technologies.json modules[].configured_services"))  # their names, not what else they hold
    assert all(place in module_commands.SECTIONS or place.startswith("gap: ")
               for place in module_commands.EVIDENCE.values())


def test_each_base_item_is_in_its_own_unit_s_text_a_fact_s_mark_where_found_has_it(tmp_path):
    """F2, step 4: an item of the base plan is the unit's that holds its folder, "" where none does, as an entry is;
    one that is a FOUND fact of its unit is that fact's mark `base` (in its line, or in its node's head), any other a
    line of BASE between FOUND and NODES, which only its unit's answer may name (`base:<i>`); the base's revision is
    of the input and its output, and of each unit's digest. Without a base, nothing of the text changes."""
    from test_module_commands import _item
    manifest = _snapshot(tmp_path, {WORKFLOW: CI}, root=False)
    step = {"declared_in": f"{WORKFLOW}#jobs.test.steps.2", "tests": "apps/api/package.json#scripts.test",
            "cwd": "apps/api", "run": "npm ci\n  npm run lint"}
    record = {**commands._premap(manifest), "ci_steps": [step]}
    item = module_commands.item
    plan = [item("test", "apps/api", argv=["vitest"], runner="vitest", declared_in=step["tests"]),
            item("ci_step", "apps/api", declared_in=step["declared_in"], has=step["run"]),
            item("start", "apps/web", declared_in="apps/web/Dockerfile", port=80, mode="image"),
            item("start", "apps/web", argv=["npm", "run", "dev"], port=5173, mode="dev",
                 declared_in="apps/web/package.json#scripts.dev"),
            item("test", ".", runner="pytest", why="the pytest convention")]
    base = {"revision": module_commands.identity(plan), "plan": plan}
    with module_commands.prepared(manifest, premap_record=record) as (bare, _read):
        assert bare["base"] is None and not any("\nBASE:" in unit["text"] or " base" in unit["text"]
                                                for unit in bare["modules"].values())
    with module_commands.prepared(manifest, premap_record=record, base={**base, "plan": []}) as (empty, _read):
        assert {name: unit["text"] for name, unit in empty["modules"].items()} == {
            name: unit["text"] for name, unit in bare["modules"].items()}
    # the evidence alone: by default the guidance follows it in the text
    with module_commands.prepared(manifest, premap_record=record, base=base, skills="off") as (given, read):
        units = given["modules"]
        assert given["base"] == {"revision": base["revision"]}
        assert {name: list(unit["base"]) for name, unit in units.items()} == {
            "": ["base:4"], "api": ["base:1"], "web": ["base:2"]}
        api, web, system = units["api"]["text"], units["web"]["text"], units[""]["text"]
        assert ("\n tests:0 | vitest | root apps/api | apps/api/package.json#scripts.test base"
                " via apps/api/package.json:test\n") in api
        assert (f'\nBASE:\n base:1 ci_step | "npm ci\\n  npm run lint" | root apps/api | {WORKFLOW}#jobs.test.steps.2\n'
                "NODES:\n") in api  # a quote's line breaks as written: two commands, not one with more words
        assert "\n dev @4 [starts:1 port 5173 base]\n" in web and "base:3" not in web
        assert "\nBASE:\n base:2 start | (image) | root apps/web | apps/web/Dockerfile port 80\nNODES:\n" in web
        assert system.endswith("\nBASE:\n base:4 test | (the pytest convention) | root .")  # no node of its own
        assert all("base:0" not in unit["text"] for unit in units.values())
        assert "base:2" not in api and "base:1" not in web  # each unit its own
        # the FOUND id the base marks and the base line are kept as the base's own items
        output, gaps = module_commands.check(given, {"modules": {
            "api": {"plan": [_item(type="test", node="tests:0"), _item(type="ci_step", node="base:1")],
                    "set_aside": []},
            "web": {"plan": [_item(node="base:1")], "set_aside": [
                {"what": "starts:1", "why": "an image"}, {"what": "apps/web/package.json:dev", "why": "an image"}]}}},
            read)
        assert output["modules"]["api"]["plan"] == plan[:2] and output["base"] == base["revision"]
        # the FOUND fact, by its id or by the node it is (whose head has its mark), is the base's item
        assert output["modules"]["web"]["set_aside"] == [{"what": plan[3]["id"], "said": said, "why": "an image"}
                                                         for said in ("starts:1", "apps/web/package.json:dev")]
        assert [gap["detail"] for gap in gaps if gap["kind"] == "box_commands_dropped"] == [
            "web: 'base:1' is no node of this module's text"]
    with module_commands.prepared(manifest, premap_record=record, base={**base, "revision": "another"},
                                  skills="off") as (again, _):
        for name, unit in again["modules"].items():  # the same text, another base: another digest
            assert unit["text"] == units[name]["text"] and unit["digest"] != units[name]["digest"]


def test_what_of_the_base_plan_no_text_gives_is_named_and_a_plan_of_another_form_is_not_read(tmp_path):
    """F2, step 4: a unit's BASE has `HEAD_ITEMS` lines, each quote `TEXT_CHARS` at most, and a count of the others,
    which no answer may name and a gap names; the items of a unit not asked are named in a gap, and a plan that is no
    list of items as `item` makes them is not read."""
    from test_module_commands import _item, answer
    manifest = _snapshot(tmp_path, {WORKFLOW: CI}, root=False)
    record = commands._premap(manifest)
    item, long = module_commands.item, "make " + "x" * commands.TEXT_CHARS
    plan = [item("ci_step", "apps/api", declared_in=f"{WORKFLOW}#jobs.lint.steps.0", has=long),
            *(item("ci_step", "apps/api", declared_in=f"{WORKFLOW}#jobs.test.steps.{number}", has=f"make {number}")
              for number in range(24)),
            item("test", ".", runner="pytest", why="the pytest convention"),
            item("start", "apps/web", declared_in="apps/web/Dockerfile", port=80, mode="image")]
    base = {"revision": module_commands.identity(plan), "plan": plan}
    with module_commands.prepared(manifest, premap_record=record, base=base) as (given, read):
        api = given["modules"]["api"]
        lines = api["text"].partition("\nBASE:\n")[2].partition("\nNODES:\n")[0].splitlines()
        assert lines[0] == f" base:0 ci_step | {json.dumps(long[:commands.TEXT_CHARS])} | root apps/api | " \
                           f"{WORKFLOW}#jobs.lint.steps.0"
        assert len(lines) == commands.HEAD_ITEMS + 1 and lines[-2].startswith(" base:19 ") and lines[-1] == " +5"
        assert list(api["base"]) == [f"base:{number}" for number in range(commands.HEAD_ITEMS)]
        _output, gaps = module_commands.check(given, {"modules": {"api": answer(
            _item(type="ci_step", node="base:20"))}}, read)
        details = [gap["detail"] for gap in gaps]
        assert "api: 'base:20' is no node of this module's text" in details
        assert "api: not in its text, past the 20 items of BASE: base:20, base:21, base:22, base:23, base:24" in details
    with module_commands.prepared(manifest, premap_record=record, units=["api"], base=base) as (given, read):
        assert "base items of units not asked: base:25, base:26" in given["evidence_partial"]
    with module_commands.prepared(manifest, premap_record=record, units=["nope"], base=base) as (given, read):
        assert given["base"] == {"revision": base["revision"]} and read is None
        assert given["evidence_partial"] == "base items of units not asked: " + ", ".join(
            f"base:{number}" for number in range(len(plan)))
    for wrong in ([{"root": "apps/web"}], ["oops"], {"a": 1}, [{**plan[-1], "port": 81}]):  # the last: not its id
        with module_commands.prepared(manifest, premap_record=record, units=["nope"],
                                      base={"revision": "r", "plan": wrong}) as (given, _read):
            assert given["base"] is None
            assert given["evidence_partial"] == "the base plan is no list of plan items, not given"


def test_bazel_mod_graph_schema_cycle_safety_canonical_labels_and_confinement():
    from types import SimpleNamespace
    from daodan.core.premap import bazel

    cyclic_leaf: dict = {"key": "leaf@1.0", "name": "leaf", "version": "1.0", "dependencies": []}
    mid = {"key": "mid@2.0", "name": "mid", "version": "2.0", "dependencies": [cyclic_leaf]}
    cyclic_leaf["dependencies"].append(mid)
    root_mod = {
        "key": "<root>", "name": "demo", "version": "0.1",
        "dependencies": [
            {"key": "mid@2.0", "name": "mid", "unexpanded": True},
            {"key": "helper@3.0", "name": "helper", "version": "3.0", "dependencies": [mid]},
        ],
    }
    nodes = bazel._mod_graph_nodes(root_mod, "MODULE.bazel")
    assert nodes[0]["name"] == "demo" and nodes[0]["manifest"] == "MODULE.bazel"
    assert all(isinstance(edge, dict) and isinstance(edge.get("to"), int)
               for node in nodes for edge in node["dependencies"])
    by_name = {node["name"]: node for node in nodes}
    assert by_name["mid"]["dependencies"] and by_name["leaf"]["dependencies"]

    assert bazel._label_path("@@//lib:greet.cc", ".") == "lib/greet.cc"
    assert bazel._label_path("@@rules_cc+//cc:defs.bzl", ".") is None
    assert bazel._rule_location("/work/lib/BUILD:3:1", "/work") == ("lib/BUILD", 3)
    assert bazel._rule_location("/outside/BUILD:3:1", "/work") == (None, 3)
    assert bazel._rule_location("../../outside/BUILD:1:1", None) == (None, 1)

    ctx = SimpleNamespace(inventory=SimpleNamespace(files=["MODULE.bazel", "lib/BUILD", "app/BUILD"], headers={}))
    cmds = bazel.commands(ctx)
    query_out = "\n".join(json.dumps({"rule": rule}) for rule in (
        {"name": "@@//lib:greet", "ruleClass": "cc_library", "location": "/work/lib/BUILD:1:1", "attribute": []},
        {"name": "@@//app:app", "ruleClass": "cc_binary", "location": "/work/app/BUILD:2:1",
         "attribute": [{"name": "deps", "explicitlySpecified": True, "stringListValue": ["@@//lib:greet"]}]},
    ))
    mod_out = json.dumps({"key": "<root>", "name": "demo", "version": "0.1", "dependencies": []})
    out = bazel.read(ctx, cmds, [
        {"returncode": 0, "root": "/work", "stdout": query_out, "stderr": ""},
        {"returncode": 0, "root": "/work", "stdout": mod_out, "stderr": ""},
    ])
    targets = {u["name"]: u for u in out["facts"]["units"] if u["kind"] == "bazel-target"}
    assert targets["//app:app"]["depends_on"] == ["//lib:greet"]
    assert out["facts"]["package_graphs"][0]["nodes"][0]["manifest"] == "MODULE.bazel"


def test_native_build_multi_executable_starts_have_unique_declared_in(tmp_path):
    from types import SimpleNamespace
    from daodan.core.premap import autotools, cmake, meson

    files = {
        "t1.json": {"name": "app1", "type": "EXECUTABLE", "artifacts": [{"path": "app1"}]},
        "t2.json": {"name": "app2", "type": "EXECUTABLE", "artifacts": [{"path": "app2"}]},
    }
    cfg = {"targets": [{"jsonFile": "t1.json", "directoryIndex": 0}, {"jsonFile": "t2.json", "directoryIndex": 0}]}
    cm_facts, _ = cmake._declared(".", files, cfg, ["."], {".": "."}, lambda p, _b: p)
    assert [s["declared_in"] for s in cm_facts["starts"]] == ["CMakeLists.txt#app1", "CMakeLists.txt#app2"]
    assert len(dynamic.offered(None, {"starts": cm_facts["starts"]})) == 2
    single_facts, _ = cmake._declared(".", files, {"targets": cfg["targets"][:1]}, ["."], {".": "."}, lambda p, _b: p)
    assert [s["declared_in"] for s in single_facts["starts"]] == ["CMakeLists.txt"]

    m_data = {"targets": [
        {"name": "cli1", "id": "cli1@exe", "type": "executable", "defined_in": "meson.build", "filename": ["cli1"]},
        {"name": "cli2", "id": "cli2@exe", "type": "executable", "defined_in": "meson.build", "filename": ["cli2"]},
    ], "tests": []}
    m_facts, _ = meson._declared(".", m_data, lambda p, _b: p, True)
    assert [s["declared_in"] for s in m_facts["starts"]] == ["meson.build#cli1", "meson.build#cli2"]
    assert meson._key(".") == "root" and meson._key("a/b") != meson._key("a__b")

    (tmp_path / "configure.ac").write_text("", encoding="utf-8")
    auto_ctx = SimpleNamespace(root=tmp_path, inventory=SimpleNamespace(
        files=["configure.ac", "Makefile.am"], directories=["."], headers={"configure.ac": {}, "Makefile.am": {}}))
    auto_cmds = autotools.MODEL.commands(auto_ctx)
    auto_out = autotools.MODEL.read(auto_ctx, auto_cmds, [{"returncode": 0, "stderr": "", "stdout": (
        "===DAODAN-INIT===\ndemo|1.0\n===DAODAN-SUBDIRS===\n===DAODAN-CONFIGURE===\n"
        "===DAODAN-MAKE===\nall:\n===DAODAN-SOURCES===\n.\t\n===DAODAN-PROGRAMS===\n.\tbin1 bin2\n")}])
    assert [s["declared_in"] for s in auto_out["facts"]["starts"]] == ["configure.ac#bin1", "configure.ac#bin2"]
    assert autotools._key(".") == "root" and autotools._key("a/b") != autotools._key("a__b")


def test_go_goproxy_sanitization_remote_replace_and_single_failure_gap():
    from types import SimpleNamespace
    from daodan.core.premap import go

    ctx = SimpleNamespace(inventory=SimpleNamespace(files=["go.mod"]))
    cmds = go.commands(ctx)
    ok = go.read(ctx, cmds, [
        {"returncode": 0, "root": "/work", "stderr": "",
         "stdout": json.dumps({"GOPROXY": "https://user:secret@proxy.corp.example:8443/go,https://proxy.golang.org,direct,off"})},
        {"returncode": 0, "root": "/work", "stderr": "", "stdout": json.dumps({
            "Module": {"Path": "example.com/app"},
            "Require": [{"Path": "old.example/a", "Version": "v1.0.0"}],
            "Replace": [{"Old": {"Path": "old.example/a", "Version": "v1.0.0"},
                         "New": {"Path": "fork.example/a", "Version": "v1.2.3"}}],
        })},
        {"returncode": 0, "root": "/work", "stderr": "",
         "stdout": json.dumps({"Path": "example.com/app", "Dir": "/work", "GoMod": "/work/go.mod", "GoVersion": "1.22"})},
        {"returncode": 0, "root": "/work", "stderr": "", "stdout": ""},
    ])
    assert ok["facts"]["units"][0]["registries"] == ["https://proxy.corp.example:8443", "https://proxy.golang.org"]
    assert ok["facts"]["packages"] == [  # the alias is the path that go.mod requires, which proves the fork's technology
        {"ecosystem": "go", "name": "fork.example/a", "declared_in": "go.mod", "version": "v1.2.3", "alias": "old.example/a"}]

    failed = go.read(ctx, cmds, [
        {"returncode": 0, "root": "/work", "stderr": "", "stdout": json.dumps({"GOPROXY": "https://proxy.golang.org"})},
        {"returncode": 0, "root": "/work", "stderr": "", "stdout": json.dumps({"Module": {"Path": "example.com/app"}})},
        {"returncode": 1, "root": "/work", "stderr": "broken go.mod", "stdout": ""},
        {"returncode": 1, "root": "/work", "stderr": "broken go.mod", "stdout": ""},
    ])
    assert len([g for g in failed["gaps"] if g["kind"] == "model_failed"]) == 1


def test_w2_premap_readers_hardening_regressions(tmp_path, monkeypatch):
    from types import SimpleNamespace
    import pytest
    from daodan.core import source_files
    from daodan.core.premap import cargo, command_nodes, compose, dockerfile, dotnet, gitmodules, task_commands, vcpkg, zig

    # vcpkg: reject string dependencies, preserve port-version, read features.*.dependencies
    with pytest.raises(ValueError):
        vcpkg.declared(json.dumps({"dependencies": "fmt"}))
    ports = vcpkg.declared(json.dumps({
        "dependencies": ["fmt"],
        "overrides": [{"name": "fmt", "version": "10.2.1", "port-version": 2}],
        "features": {"tls": {"dependencies": [{"name": "openssl", "version>=": "3.2.0"}]}},
    }))
    assert ports == [("fmt", "10.2.1#2"), ("openssl", "3.2.0")]

    # compose: --file / --directory forms in _made and standalone secondary files
    make_files = {"deploy.mk": "up:\n\tdocker compose up -d\n", "ops/deploy.mk": "up:\n\tdocker compose up -d\n"}
    assert compose._made(["make", "--file", "deploy.mk", "up"], ".", make_files.get, [])[:2] == ("up", "deploy.mk")
    assert compose._made(["make", "--directory=ops", "--file=deploy.mk", "up"], ".", make_files.get, [])[:2] == (
        "up", "ops/deploy.mk")
    sec_ctx = SimpleNamespace(inventory=SimpleNamespace(
        files=["deploy/docker-compose.dev.yml", "tools/docker-compose.override.yml"]))
    assert compose._secondaries(sec_ctx) == {"deploy/docker-compose.dev.yml": None}
    assert [c["argv"] for c in compose._secondary_commands(sec_ctx)] == [
        ["docker-compose", "-f", "docker-compose.dev.yml", "config", "--format", "json"]]

    # command_nodes: compose build.args masking, turbo.jsonc errors, just_imports comment
    comp_yaml = "services:\n  api:\n    build:\n      context: .\n      args:\n        SECRET_TOKEN: topsecret123\n"
    comp_nodes, _, _ = command_nodes.read("compose.yml", comp_yaml)
    assert "topsecret123" not in json.dumps(comp_nodes) and "SECRET_TOKEN" in json.dumps(comp_nodes)
    _, _, broken_gaps = command_nodes.read("turbo.jsonc", '{"tasks": {"build": {}}\n  broken')
    assert broken_gaps
    assert command_nodes.just_imports("justfile", 'import "extra.just" # trailing comment\n') == ["extra.just"]

    # dockerfile: empty dockerfile default and distinct --target dedup
    df_ctx = SimpleNamespace(inventory=SimpleNamespace(files=[]), stated={})
    df_out = dockerfile.read(df_ctx, [
        {"tool": dockerfile.TOOL, "argv": ["sh", "-c", "true", "app/compose.yml"], "cwd": ".", "env": {}, "phase": "execute"},
        {"tool": dockerfile.TOOL, "argv": [dockerfile.TOOL, "--cli", "docker", "build", "--target", "api", "."],
         "cwd": ".", "env": {}, "phase": "execute", "declared_in": ".github/workflows/ci.yml#jobs.b.steps.0"},
        {"tool": dockerfile.TOOL, "argv": [dockerfile.TOOL, "--cli", "docker", "build", "--target", "worker", "."],
         "cwd": ".", "env": {}, "phase": "execute", "declared_in": ".github/workflows/ci.yml#jobs.b.steps.1"},
    ], [
        {"returncode": 0, "stdout": json.dumps({"builds": [], "errors": [{"service": "web", "dockerfile": "", "error": "bad"}]}), "stderr": ""},
        {"returncode": 0, "stdout": json.dumps({"dockerfile": "Dockerfile", "context": ".", "args": {}, "target": "api", "stages": []}), "stderr": ""},
        {"returncode": 0, "stdout": json.dumps({"dockerfile": "Dockerfile", "context": ".", "args": {}, "target": "worker", "stages": []}), "stderr": ""},
    ])
    assert any(g["path"] == "app/Dockerfile" for g in df_out["gaps"])
    assert {b["target"] for b in df_out["facts"]["docker_builds"]} == {"api", "worker"}

    # cargo: invalid JSON emits model_failed
    cargo_ctx = SimpleNamespace(inventory=SimpleNamespace(files=["Cargo.toml"], headers={"Cargo.toml": {}}))
    cargo_cmds = cargo.commands(cargo_ctx)
    cargo_out = cargo.read(cargo_ctx, cargo_cmds, [
        {"returncode": 0, "root": "/work", "stdout": "{bad", "stderr": ""},
        {"returncode": 1, "root": "/work", "stdout": "", "stderr": "err"},
    ])
    assert any(g["kind"] == "model_failed" and "invalid JSON" in g["detail"] for g in cargo_out["gaps"])

    # dotnet: multi-test csproj in same folder + .sln path confinement
    dn_ctx = SimpleNamespace(inventory=SimpleNamespace(files=["tests/A.csproj", "tests/B.csproj"]))
    dn_cmds = dotnet.commands(dn_ctx)
    test_eval = lambda name: {"returncode": 0, "root": "/work", "stderr": "", "stdout": json.dumps({
        "Properties": {"AssemblyName": name, "OutputType": "Library", "TargetFramework": "net8.0"},
        "Items": {"PackageReference": [{"Identity": "Microsoft.NET.Test.Sdk"}]},
    })}
    dn_out = dotnet.read(dn_ctx, dn_cmds, [test_eval("A"), test_eval("B"), {"returncode": 0, "root": "/work", "stdout": "", "stderr": ""}])
    assert [t["declared_in"] for t in dn_out["facts"]["tests"]] == ["tests/A.csproj", "tests/B.csproj"]
    sln_ctx = SimpleNamespace(inventory=SimpleNamespace(files=["sub/App.sln"]))
    sln_cmds = dotnet.commands(sln_ctx)
    sln_out = dotnet.read(sln_ctx, sln_cmds, [{"returncode": 0, "root": "/work", "stderr": "",
                                              "stdout": "Project(s)\n----------\n../../outside/Evil.csproj\nOk/Ok.csproj\n"}])
    assert sln_out["facts"]["workspace"][0]["projects"] == ["sub/Ok/Ok.csproj"]

    # task_commands: None when inapplicable, null tasks, stderr included on failure
    empty_ctx = SimpleNamespace(inventory=SimpleNamespace(files=[], headers={}))
    assert task_commands.just.commands(empty_ctx) is None
    assert list(task_commands._task({"tasks": None})) == []
    tc_ctx = SimpleNamespace(inventory=SimpleNamespace(files=["Taskfile.yml"], headers={"Taskfile.yml": {}}))
    tc_cmds = task_commands.task.commands(tc_ctx)
    tc_out = task_commands.task.read(tc_ctx, tc_cmds, [{"returncode": 1, "stdout": "", "stderr": "bad taskfile"}])
    assert "bad taskfile" in tc_out["gaps"][0]["detail"]

    # zig: None when inapplicable, empty descriptions and long step names without breaking single-space overflow rejection
    assert zig.commands(empty_ctx) is None
    steps, partial = zig._steps(
        "  install (default)            Install\n"
        "  uninstall                    Uninstall\n"
        "  build\n"
        "  very-long-single-token-step-name-over-28-chars\n"
        "  very-long-step-name-with-wide-padding  Run integration tests\n"
    )
    assert not partial
    assert steps["build"] == ""
    assert steps["very-long-single-token-step-name-over-28-chars"] == ""
    assert steps["very-long-step-name-with-wide-padding"] == "Run integration tests"

    # gitmodules: respects MAX_FILE_BYTES via confinement.read_source
    gm_dir = tmp_path / "gm"
    gm_dir.mkdir()
    (gm_dir / ".gitmodules").write_text('[submodule "big"]\n\tpath = vendor/big\n' * 5, encoding="utf-8")
    monkeypatch.setattr(source_files, "MAX_FILE_BYTES", 32)
    gm_out = gitmodules.run(SimpleNamespace(root=gm_dir))
    assert not gm_out["facts"]["excluded"]
    assert gm_out["gaps"][0]["kind"] == "manifest_unreadable"
