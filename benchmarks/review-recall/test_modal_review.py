"""The launcher's validity check (`map_use`, `as_claimed`) on a hand-made prepared review and stream, without Modal.

    python -m pytest benchmarks/review-recall -q
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import types
from pathlib import Path


class Anything(types.ModuleType):
    """Stands for `modal`: the launcher builds its image and app at import, and this test calls neither."""

    def __getattr__(self, name):
        return self

    def __call__(self, *args, **kwargs):
        return self


sys.modules.setdefault("modal", Anything("modal"))
SPEC = importlib.util.spec_from_file_location("review_recall_launcher", Path(__file__).with_name("modal_review.py"))
launcher = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(launcher)

DOCUMENTS = [".daodan/map/runs/review/02-interfaces.md", ".daodan/map/runs/review/05-risks.md"]


def prepared(root: Path, bound: bool) -> dict:
    listed = [{"path": path, "sha256": "0" * 64, "bytes": 64} for path in DOCUMENTS]
    jobs = [{"job_id": f"job-0{n}", "input_mode": "independent", "paths": [f"app/{n}.py"],
             "output_path": f".team-review/jobs/job-0{n}.json", **({"map": listed} if bound else {})} for n in (1, 2)]
    jobs.append({"job_id": "job-03", "input_mode": "verification", "output_path": ".team-review/jobs/job-03.md"})
    return {"schema": launcher.PREPARED, "coverage": {"root": root.as_posix()}, "jobs": jobs,
            "map": {"run_id": "review", "recommendation": "none", "documents": listed} if bound else None}


def stream(path: Path, calls: list[tuple[str, str, str]]) -> Path:
    """One event per call: (the worker's starting call, the tool, the file it names)."""
    path.write_text("".join(json.dumps({"type": "assistant", "parent_tool_use_id": worker, "message": {"content": [
        {"type": "tool_use", "name": tool, "input": {"file_path": target}}]}}) + "\n"
        for worker, tool, target in calls), encoding="utf-8")
    return path


def test_b_counts_the_workers_that_read_every_document_and_a_skipped_read_leaves_it_valid(tmp_path):
    root = tmp_path / "project"
    both = [("w1", "Read", str(root / path)) for path in DOCUMENTS] + [("w2", "Read", DOCUMENTS[0])]
    calls = both + [("w1", "Write", str(root / ".team-review/jobs/job-01.json")),
                    ("w2", "Write", ".team-review/jobs/job-02.json"),
                    ("v1", "Read", DOCUMENTS[1]), ("v1", "Write", str(root / ".team-review/jobs/job-03.md"))]
    use = launcher.map_use(stream(tmp_path / "review.jsonl", calls), prepared(root, bound=True))
    assert (use["discovery_workers"], use["map_reads"]) == (2, 3)
    # The verifier's read of 05-risks.md stands for no discovery worker; a skipped read is an outcome, not a mismatch.
    assert [job["unread"] for job in use["jobs"]] == [{}, {"w2": [DOCUMENTS[1]]}]
    assert (use["map_read_rate"], launcher.as_claimed("map-docs", use)) == (0.5, [])
    calls.insert(0, ("w2", "Read", str(root / DOCUMENTS[1])))
    assert launcher.map_use(stream(tmp_path / "review.jsonl", calls), prepared(root, bound=True))["map_read_rate"] == 1


def test_b_refuses_a_job_without_the_map_and_a_review_without_a_prepared_record(tmp_path):
    root = tmp_path / "project"
    record = prepared(root, bound=True)
    del record["jobs"][1]["map"]
    use = launcher.map_use(stream(tmp_path / "review.jsonl", []), record)
    # No worker wrote job-01's result: the review's outcome, left to the coverage, with no rate to give.
    assert (launcher.as_claimed("map-docs", use), use["map_read_rate"]) == (["job-02 carries no map"], None)
    assert launcher.as_claimed("map-docs", launcher.map_use(stream(tmp_path / "review.jsonl", []), None)) == [
        "no prepared review was written after the review started"]


def test_c_needs_the_flow_units_a_and_b_refuse_them_and_the_ends_of_cut_links_read_are_counted(tmp_path):
    root = tmp_path / "project"
    record = prepared(root, bound=True)
    assert launcher.as_claimed("flow-groups", launcher.map_use(stream(tmp_path / "review.jsonl", []), record)) == [
        "the bind bound no flow units"]
    record["coverage"]["flow_units"] = (root / "UNITS.json").as_posix()
    record["jobs"][0]["cut_links"] = [
        {"entry": "app/1.py::start", "edge": ["app/1.py::start", "app/2.py::handle"], "type": "chiama"},
        {"type": "store", "store": "orders", "writer_file": "app/1.py", "reader_files": ["app/2.py", "app/3.py"]}]
    calls = [("w1", "Read", str(root / "app/2.py")), ("w1", "Write", ".team-review/jobs/job-01.json"),
             ("w2", "Write", ".team-review/jobs/job-02.json")]
    use = launcher.map_use(stream(tmp_path / "review.jsonl", calls), record)
    # job-01's own file is no other end; job-02 has no cut link, so its worker does not enter the rate.
    assert [(job["cut_files"], job["cut_unread"]) for job in use["jobs"]] == [
        (["app/2.py", "app/3.py"], {"w1": ["app/3.py"]}), ([], {})]
    assert (use["cut_read_rate"], launcher.as_claimed("flow-groups", use)) == (0.5, [])
    assert launcher.as_claimed("map-docs", use) == ["the bind bound flow units"]
    assert launcher.as_claimed("source-only", use)[0] == "the bind bound flow units"
    assert launcher.map_use(stream(tmp_path / "review.jsonl", []), prepared(root, bound=True))["cut_read_rate"] is None


def test_d_needs_the_run_on_the_jobs_and_the_worker_with_the_queries_and_the_others_refuse_both(tmp_path):
    root = tmp_path / "project"
    record = prepared(root, bound=True)
    record["coverage"]["flow_units"] = (root / "UNITS.json").as_posix()
    trace = "mcp__plugin_codebase-map_codebase-map__codebase_map_trace"

    def run(agents: dict[str, str], asked: list[tuple[str, dict]]) -> dict:
        """A stream where the coordinator starts each worker on its agent, then each worker asks and delivers."""
        events = [{"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": worker, "name": "Agent", "input": {"subagent_type": agent}}
            for worker, agent in agents.items()]}}]
        events += [{"type": "assistant", "parent_tool_use_id": worker, "message": {"content": [
            {"type": "tool_use", "name": trace, "input": arguments}]}} for worker, arguments in asked]
        events += [{"type": "assistant", "parent_tool_use_id": worker, "message": {"content": [
            {"type": "tool_use", "name": "Write", "input": {"file_path": f".team-review/jobs/job-0{n}.json"}}]}}
            for n, worker in enumerate(agents, 1)]
        path = tmp_path / "review.jsonl"
        path.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
        return launcher.map_use(path, record)

    plain = {"w1": "senior-review:isolated-worker", "w2": "senior-review:isolated-worker"}
    assert launcher.as_claimed("map-queries", run(plain, [])) == ["the bind gave no job the map's run to query"]
    assert launcher.as_claimed("flow-groups", run(plain, [])) == []
    for job in record["jobs"][:2]:
        job["map_run"] = "review"
    assert launcher.as_claimed("map-queries", run(plain, [])) == ["job-01 ran on senior-review:isolated-worker",
                                                        "job-02 ran on senior-review:isolated-worker"]
    with_map = {"w1": "senior-review:isolated-worker-map", "w2": "senior-review:isolated-worker-map"}
    use = run(with_map, [("w1", {"run_id": "review", "start": "app/1.py::start"}),
                         ("w1", {"run_id": "review", "start": "app/1.py::start", "uncertain": True}),
                         ("coordinator-helper", {"run_id": "review", "start": "app/2.py::handle"})])
    assert (use["map_tools"], use["map_queries"], use["uncertain_queries"]) == (True, 2, 1)  # discovery workers only
    assert [job["agents"] for job in use["jobs"]] == [["senior-review:isolated-worker-map"]] * 2
    assert launcher.as_claimed("map-queries", use) == []
    assert launcher.as_claimed("map-queries", run(with_map, [])) == []  # a worker that asks nothing is an outcome
    assert launcher.as_claimed("flow-groups", use) == ["the bind gave the jobs the map's run to query",
                                             "discovery workers called a map tool 2 times"]
    assert launcher.as_claimed("source-only", use)[:2] == ["the bind bound flow units", "the bind gave the jobs the map's run to query"]
    del record["coverage"]["flow_units"]  # both reasons stand: the queries given and the units missing
    assert launcher.as_claimed("flow-groups", run(with_map, [])) == ["the bind gave the jobs the map's run to query",
                                                           "the bind bound no flow units"]
    assert [launcher.FLAGS[name].split() for name in ("map-docs", "flow-groups", "map-queries")] == [["--no-flow-units", "--no-map-tools"], ["--no-map-tools"], []]


def test_a_refuses_a_bound_map_and_a_discovery_workers_read_of_the_mirror_but_not_a_verifiers(tmp_path):
    root = tmp_path / "project"
    calls = [("v1", "Read", str(root / ".daodan/map/05-risks.md")), ("w1", "Write", ".team-review/jobs/job-01.json")]
    use = launcher.map_use(stream(tmp_path / "review.jsonl", calls), prepared(root, bound=False))
    assert launcher.as_claimed("source-only", use) == []
    calls.append(("w1", "Read", ".daodan/map/05-risks.md"))
    use = launcher.map_use(stream(tmp_path / "review.jsonl", calls), prepared(root, bound=False))
    assert launcher.as_claimed("source-only", use) == ["discovery workers read the map 1 times"]
    use = launcher.map_use(stream(tmp_path / "review.jsonl", []), prepared(root, bound=True))
    assert launcher.as_claimed("source-only", use) == ["the bind bound map run review"]


def test_the_reviewers_of_the_discovery_jobs_are_kept_and_a_case_that_names_them_refuses_others(tmp_path):
    root = tmp_path / "project"
    record = prepared(root, bound=True)
    for job, role in zip(record["jobs"], ("code-auditor", "prior-art-auditor", "verifier")):
        job["role"] = f"senior-review:{role}"  # the third job verifies: it is no reviewer of the content
    use = launcher.map_use(stream(tmp_path / "review.jsonl", []), record)
    assert use["roles"] == ["senior-review:code-auditor", "senior-review:prior-art-auditor"]
    assert launcher.as_claimed("map-docs", use) == []  # a case that names none takes the review's own choice
    assert launcher.as_claimed("map-docs", use, ["prior-art-auditor", "code-auditor"]) == []
    assert launcher.as_claimed("map-docs", use, ["code-auditor"]) == [
        "the bind bound the reviewers code-auditor, prior-art-auditor, the case names code-auditor"]
    assert launcher.as_claimed("map-docs", use, ["code-auditor", "python-auditor", "prior-art-auditor"]) == [
        "the bind bound the reviewers code-auditor, prior-art-auditor, the case names"
        " code-auditor, prior-art-auditor, python-auditor"]
    plain = launcher.map_use(stream(tmp_path / "review.jsonl", []), prepared(root, bound=False))
    assert plain["roles"] == [] and launcher.as_claimed("source-only", plain, ["code-auditor"]) == [
        "the bind bound the reviewers none, the case names code-auditor"]
    asked = launcher.review_prompt("typer", "flow-groups", ["code-auditor", "python-auditor"])
    assert "typer --no-map-tools --reviewers code-auditor,python-auditor: use these reviewers and no other. " in asked
    assert "--reviewers" not in launcher.review_prompt("typer", "flow-groups")
    assert launcher.review_prompt("typer", "map-queries", ["code-auditor"]).startswith(
        "/senior-review:review-method typer --reviewers code-auditor: use these")


def test_the_prepared_review_is_the_newest_file_of_its_schema_written_after_the_start(tmp_path):
    def write(name: str, payload: dict, when: float) -> None:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload), encoding="utf-8")
        os.utime(path, (when, when))

    write("old/PREPARED-REVIEW.json", {"schema": launcher.PREPARED, "jobs": "before"}, 100)
    write("rv/prepared.json", {"schema": launcher.PREPARED, "jobs": "first"}, 300)
    write("rv/again.json", {"schema": launcher.PREPARED, "jobs": "second"}, 400)
    write("rv/ROSTER.json", {"schema": "daodan/review-roster/v1"}, 500)
    assert launcher.prepared_review((tmp_path,), 200)["jobs"] == "second"
    assert launcher.prepared_review((tmp_path,), 600) is None
    # A document of the target, bound on its own after the content: the content's prepared review is the one read.
    write("rv/content.json", {"schema": launcher.PREPARED, "jobs": "content", "coverage": {"root": "."}}, 350)
    assert launcher.prepared_review((tmp_path,), 200)["jobs"] == "content"


def test_an_endpoint_sends_every_model_alias_to_the_gateway_with_the_secrets_key_and_none_leaves_claude_alone():
    assert launcher.gateway({}) == []
    words = launcher.gateway({"REVIEW_GATEWAY_URL": "https://llm.example", "REVIEW_GATEWAY_MODEL": "m",
                              "REVIEW_GATEWAY_KEY_ENV": "K", "K": "secret", "REVIEW_GATEWAY_WINDOW": "131072",
                              "REVIEW_GATEWAY_OUTPUT": "16384"})
    assert "ANTHROPIC_BASE_URL=https://llm.example" in words and "ANTHROPIC_AUTH_TOKEN=secret" in words
    assert {f"ANTHROPIC_DEFAULT_{size}_MODEL=m" for size in ("OPUS", "SONNET", "HAIKU")} <= set(words)
    assert "CLAUDE_CODE_SUBAGENT_MODEL=m" in words and "CLAUDE_CODE_AUTO_COMPACT_WINDOW=131072" in words


def test_a_server_pending_when_the_session_opened_is_loaded_once_the_session_called_its_tools(tmp_path):
    opened = {"type": "system", "subtype": "init", "plugins": [{"name": name} for name in launcher.PLUGINS],
              "mcp_servers": [{"name": "plugin:codebase-map:codebase-map", "status": "pending"}]}
    called = {"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": "t1", "name": "mcp__plugin_codebase-map_codebase-map__codebase_map_runs"}]}}
    stream = tmp_path / "map.jsonl"
    stream.write_text(json.dumps(opened) + "\n", encoding="utf-8")
    assert not launcher.parse(stream)["loaded"]
    stream.write_text(json.dumps(opened) + "\n" + json.dumps(called) + "\n", encoding="utf-8")
    assert launcher.parse(stream)["loaded"]


def test_a_session_here_keeps_only_the_models_access_of_this_machines_environment(tmp_path, monkeypatch):
    seen = tmp_path / "seen"
    claude = tmp_path / "claude"
    claude.write_text(f"#!/bin/sh\nenv > {seen}\n", encoding="utf-8")
    claude.chmod(0o755)
    monkeypatch.setattr(launcher, "WORK", tmp_path)
    monkeypatch.setattr(launcher, "CLAUDE", str(claude))
    monkeypatch.setenv(launcher.HERE, "1")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "the model's")
    monkeypatch.setenv("MODAL_TOKEN_ID", "this machine's")
    row = launcher.session(tmp_path, "map", "prompt", "model", 60, 1.0)
    names = {line.partition("=")[0] for line in seen.read_text(encoding="utf-8").splitlines()}
    assert row["exit"] == 0 and {"ANTHROPIC_API_KEY", "HOME", "IS_SANDBOX"} <= names
    assert not {"MODAL_TOKEN_ID", launcher.HERE} & names


def test_a_jobs_files_the_ones_its_workers_read_and_the_ones_their_briefs_do_not_name_are_kept(tmp_path):
    root = tmp_path / "project"
    record = prepared(root, bound=True)
    record["jobs"][0]["context_paths"] = ["app/shared.py"]
    record["jobs"][0]["cut_links"] = [{"edge": ["app/1.py::start", "app/2.py::handle"], "type": "chiama"}]
    brief = root / ".team-review/briefs/job-01.md"
    brief.parent.mkdir(parents=True)
    # The brief names job-01's file in full and its context from the root; `lib/app/2.py` is another file.
    brief.write_text(f"Review {root}/app/1.py with `app/shared.py` as context. See also lib/app/2.py.", encoding="utf-8")
    (root / "app").mkdir()
    (root / "app/1.py").write_text("# calls app/2.py", encoding="utf-8")  # source the worker Read is no brief
    events = [{"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": "w1", "name": "Agent", "input": {
            "subagent_type": "senior-review:isolated-worker", "prompt": f"Your brief is the file {brief}."}},
        {"type": "tool_use", "id": "w2", "name": "Agent", "input": {
            "subagent_type": "senior-review:isolated-worker", "prompt": "Review app/2.py."}}]}}]
    events += [{"type": "assistant", "parent_tool_use_id": worker, "message": {"content": [
        {"type": "tool_use", "name": tool, "input": {"file_path": target}}]}} for worker, tool, target in (
        ("w1", "Read", str(brief)), ("w1", "Read", str(root / "app/1.py")), ("w1", "Read", "/etc/hostname"),
        ("w1", "Write", ".team-review/jobs/job-01.json"), ("w2", "Write", ".team-review/jobs/job-02.json"))]
    path = tmp_path / "review.jsonl"
    path.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
    first, second = launcher.map_use(path, record)["jobs"]
    assert (first["paths"], first["context"], first["cut_files"]) == (["app/1.py"], ["app/shared.py"], ["app/2.py"])
    assert first["read"] == {"w1": [".team-review/briefs/job-01.md", "app/1.py"]}
    assert first["unbriefed"] == {"w1": ["app/2.py"]}
    assert (second["read"], second["unbriefed"]) == ({"w2": []}, {})
    assert launcher.map_use(path, record)["brief_rate"] == 0.75  # 2 of job-01's 3 files, and job-02's one


def test_the_pairs_of_files_are_those_an_edge_or_a_store_joins_once_each():
    links = {"edges": [{"from": "web/api.ts::save", "to": "srv/orders.py::create", "type": "chiama"},
                       {"from": "srv/orders.py::create", "to": "srv/orders.py::check", "type": "chiama"},
                       {"from": "srv/orders.py::create", "to": "module:billing", "type": "usa"},
                       {"from": "srv/orders.py::create", "to": "web/api.ts::save", "type": "attiva"}],
             "stores": {"orders": {"writes": ["srv/orders.py::create"], "reads": ["srv/report.py::total", "srv/orders.py::check"]}}}
    assert launcher.file_pairs(links) == [["srv/orders.py", "srv/report.py"], ["srv/orders.py", "web/api.ts"]]
    assert launcher.file_pairs({}) == []


def test_each_entry_point_keeps_the_pairs_of_files_its_flow_joins(tmp_path, monkeypatch):
    from daodan.core import flows

    edge = lambda start, end, kind="chiama": {"from": start, "to": end, "type": kind, "origin": "diretto"}  # noqa: E731
    links = {"edges": [edge("web/api.ts::save", "srv/orders.py::create"), edge("srv/orders.py::create", "srv/db.py::put"),
                       edge("srv/jobs.py::nightly", "srv/jobs.py::sweep"), edge("srv/report.py::total", "srv/db.py::get")],
             "entries": [{"symbol": "web/api.ts::save"}, {"symbol": "srv/jobs.py::nightly"}], "stores": {}, "gaps": []}
    monkeypatch.setattr(flows, "cached_links", lambda manifest, rules: links)
    pairs, flow_pairs = launcher.linked(tmp_path / "manifest.sqlite")
    assert pairs == [["srv/db.py", "srv/orders.py"], ["srv/db.py", "srv/report.py"], ["srv/orders.py", "web/api.ts"]]
    # The nightly job's flow stays in one file; no entry point reaches the report's read.
    assert flow_pairs == {"web/api.ts::save": [["srv/db.py", "srv/orders.py"], ["srv/orders.py", "web/api.ts"]]}
