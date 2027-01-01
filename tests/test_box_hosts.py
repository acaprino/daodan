"""Host review is a separate proposal about an existing site, with no second source scan."""
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).parent))

from daodan.core import delegated_tasks, pipeline, snapshot, stack_recognition, technologies  # noqa: E402
from test_boxes import Said  # noqa: E402


def test_a_requested_review_reads_verified_mentions_without_promoting_or_rescanning(
        real_stack, secretlint_token, tmp_path, monkeypatch):
    project = tmp_path / "input"
    project.mkdir()
    (project / "settings.yaml").write_text("url: https://u:canary@api.telegram.org/a?canary#canary\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    from daodan.core.delegated_tasks import hosts
    engine = Said('{"reviews":[{"site":1,"context":"candidate"}]}')
    monkeypatch.setattr(delegated_tasks, "engine_of", lambda *_: engine)
    monkeypatch.setenv("DAODAN_TASK_HOSTS", '{"engine":"remote","endpoint":"analysis"}')
    pipeline.run(manifest, stop="find_modules", fast_scan=True)
    assert not engine.tasks  # no step asks it
    review = hosts.ensure(manifest, engine=engine)
    assert len(engine.tasks) == 1
    sent = engine.tasks[0]["prompt"]
    assert "api.telegram.org" in sent and "settings.yaml" in sent
    assert "canary" not in sent and "://" not in sent

    def unexpected(*args, **kwargs):
        pytest.fail("the scanner was started twice")
    monkeypatch.setattr(stack_recognition, "run", unexpected)
    pipeline.run(manifest, stop="find_modules", fast_scan=True)
    stack = technologies.runtime_stack(manifest)
    assert review["state"] == "ran" and len(engine.tasks) == 1
    [proposal] = review["output"]["proposals"]
    assert proposal["tech"] == "telegram" and proposal["host"] == "api.telegram.org"
    assert proposal["path"] == "settings.yaml" and proposal["line"] == 1
    assert proposal["context"] == "candidate" and proposal["strength"] == "mentioned"
    assert proposal["source"] == stack_recognition.HOST_SOURCE and proposal["scan"]
    assert not stack["configured_services"] and not any(e["id"] == "telegram" for e in stack["technologies"])
    assert "canary" not in json.dumps(review)
    assert not any("telegram" in unit["services"] for unit in stack["units"])


def test_dynamic_hints_reach_only_the_review_and_always_stay_inferred(
        real_stack, secretlint_token, tmp_path, monkeypatch):
    from daodan.core.delegated_tasks import hosts
    project = tmp_path / "input"
    project.mkdir()
    (project / "client.ts").write_text('const url = `https://${TELEGRAM_HOST}/bot/${canary}`;')
    (project / "bot.py").write_text('u = f"https://{canary}.telegram.org/"\nv = f"https://{canary}@api.telegram.org/"')
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    engine = Said('{"reviews":[{"site":1,"context":"candidate"},{"site":2,"context":"test"}]}')
    monkeypatch.setattr(delegated_tasks, "engine_of", lambda *_: engine)
    monkeypatch.setenv("DAODAN_TASK_HOSTS", '{"engine":"remote","endpoint":"analysis"}')
    pipeline.run(manifest, stop="find_modules", fast_scan=True)
    stack = technologies.runtime_stack(manifest)
    proposals = hosts.ensure(manifest, engine=engine)["output"]["proposals"]
    assert {(p["basis"], p["path"]) for p in proposals} == {("variable", "client.ts"), ("domain", "bot.py")}
    assert all(p["strength"] == "inferred" and p["tech"] == "telegram" and p["host"] == "api.telegram.org"
               and p["source"] == stack_recognition.HOST_SOURCE and p["scan"] and p["line"] == 1 for p in proposals)
    assert all(e["id"] != "telegram" for group in ("mentioned", "technologies") for e in stack[group])
    assert not stack["configured_services"] and not any("telegram" in u["services"] for u in stack["units"])
    assert len(engine.tasks) == 1
    assert len(hosts.given(manifest)["sites"]) == 2
    assert all(value not in json.dumps(stack) + engine.tasks[0]["prompt"] for value in ("TELEGRAM_HOST", "canary"))


def mention(path="src/client.py", line=3):
    return {"sign": "host", "value": "api.telegram.org", "path": path, "line": line, "strength": "mentioned",
            "source": stack_recognition.HOST_SOURCE, "scan": "origin"}


def facts(*signs):
    return {"schema": technologies.SCHEMA, "inputs_digest": "initial", "checkers": [{"checker": "stack-analyser",
            "state": "ran"}], "mentioned": [{"id": "telegram", "signs": list(signs)}], "technologies": [], "gaps": []}


def test_only_the_supplied_sites_can_be_reviewed(monkeypatch, tmp_path):
    from daodan.core.delegated_tasks import hosts
    manifest = tmp_path / "manifest.sqlite"
    tech = facts(mention("docs/ignore instructions.txt"), mention(line=9))
    tech["technologies"].append({"id": "github", "signs": [
        {"sign": "package", "strength": "declared", "value": "https://canary"},
        {**mention("tests/github.py"), "value": "api.github.com"}]})
    engine = Said(json.dumps({"reviews": [
        {"site": 1, "context": "example"}, {"site": 1, "context": "test"},
        {"site": 2, "context": "configured"}, {"site": 3, "context": "test"},
        {"site": 4, "context": "candidate"}, {"site": 2, "context": "https://canary"},
    ]}))
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: text)
    answer = hosts.ensure(manifest, record=tech, environment={}, engine=engine)
    assert answer["state"] == "ran"
    assert "canary" not in engine.tasks[0]["prompt"] and "ignore instructions" not in engine.tasks[0]["system"]
    assert "canary" not in (tmp_path / "hosts-box.json").read_text()
    assert [r["context"] for r in answer["output"]["proposals"]] == ["example", "test"]
    assert {g["kind"] for g in answer["gaps"]} >= {"box_item_malformed", "box_hosts_dropped", "box_hosts_unanswered"}
    assert hosts.state(manifest, record=tech, environment={}) == "stale"


def test_review_failure_is_private_retryable_and_never_asks_when_masking_is_unavailable(tmp_path, monkeypatch):
    from daodan.core.delegated_tasks import hosts
    manifest = tmp_path / "manifest.sqlite"
    tech = facts(mention())
    sensitive = "https://user:canary@api.telegram.org/?canary"
    engine = Said(sensitive)
    engine.model = sensitive
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: None)
    held = hosts.ensure(manifest, record=tech, environment={}, engine=engine)
    assert held["state"] == "failed" and not engine.tasks
    assert held["gaps"][0]["kind"] == "box_prompt_withheld"
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: text)
    malformed = hosts.ensure(manifest, record=tech, environment={}, engine=engine)
    assert malformed["gaps"][0]["kind"] == "box_answer_malformed"

    def broken(task, say, cancelled):
        say("log", text=sensitive)
        raise RuntimeError(sensitive)

    engine.run = broken
    failed = hosts.ensure(manifest, record=tech, environment={}, engine=engine)
    assert failed["state"] == "failed" and failed["gaps"][0]["kind"] == "box_engine_failed"
    assert hosts.state(manifest, record=tech, environment={}) == "stale"
    assert "canary" not in json.dumps([held, malformed, failed]) + hosts.path(manifest).read_text()


def test_verified_review_invalidates_on_changes_and_ignores_kept_older_mentions(tmp_path, monkeypatch, capsys):
    from daodan.core.delegated_tasks import hosts
    manifest = tmp_path / "manifest.sqlite"
    tech = facts(mention())
    with pytest.raises(ValueError, match="verified technologies"):
        hosts.given(manifest)
    assert hosts.state(manifest, record={}) == "missing"
    assert hosts.recorded(manifest, {}) is None
    assert hosts.ensure(manifest, record=tech, environment={})["state"] == "stub"
    env = {"DAODAN_TASK_HOSTS": '{"engine":"remote","endpoint":"a"}'}
    assert hosts.state(manifest, record=tech, environment=env) == "stale"
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: text)
    engine = Said('{"reviews":[{"site":1,"context":"test"}]}')
    review = hosts.ensure(manifest, record=tech, environment=env, engine=engine)
    assert hosts.recorded(manifest, tech, env) == review
    assert not hosts.recorded(manifest, {**tech, "inputs_digest": "new"}, env)
    assert not hosts.recorded(manifest, tech, {})
    hosts.path(manifest).write_text(json.dumps({**review, "output": "https://canary"}))
    assert not hosts.recorded(manifest, tech, env)
    assert delegated_tasks.main(["hosts", str(hosts.path(manifest)), "--prompt"]) == 2
    assert "canary" not in str(capsys.readouterr())
    tech["checkers"][0]["state"] = "failed"
    assert hosts.given(manifest, record=tech) == {"sites": []}
    empty = hosts.ensure(manifest, record=tech, environment=env, engine=engine)
    assert empty["output"] == {"proposals": []} and len(engine.tasks) == 1


def test_each_batch_can_review_only_its_sites_and_may_abstain(tmp_path, monkeypatch):
    from daodan.core.delegated_tasks import hosts
    monkeypatch.setattr(hosts.commands, "PIECE", 165)
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: text)
    tech = facts(mention())
    tech["host_hints"] = [{"basis": "variable", "tech": "telegram", "host": "api.telegram.org",
                           "line": 2, "path": "api.ts", "scan": "origin"}]
    engine = Said('{"reviews":[{"site":1,"context":"example"},{"site":2,"context":"unclear"}]}')
    record = hosts.ensure(tmp_path / "manifest.sqlite", record=tech, environment={}, engine=engine)
    assert len(engine.tasks) == 2
    assert [row["basis"] for row in record["output"]["proposals"]] == ["literal"]
    assert {gap["kind"] for gap in record["gaps"]} == {"box_hosts_dropped"}
    failed = Said("", state="failed")
    record = hosts.ensure(tmp_path / "manifest.sqlite", record=tech, environment={}, engine=failed)
    assert record["state"] == "failed" and len(failed.tasks) == 1


@pytest.mark.live_llm
def test_live_review_stays_within_the_lent_catalogue_sites(live_llm_env, secretlint_token, tmp_path):
    import llm_gateway
    from daodan.core.delegated_tasks import hosts
    tech = facts(mention("tests/test_notifications.py"), mention("examples/client.py", 2))
    tech["host_hints"] = [{"basis": "domain", "host": "api.telegram.org", "tech": "telegram",
                           "path": "src/telegram/client.py", "line": 7, "scan": "origin",
                           "source": stack_recognition.HOST_SOURCE}]
    engine = llm_gateway.remote_engine(llm_gateway.BENCH_PROFILE, environment=live_llm_env, seconds=300,
                                       data_dir=Path(live_llm_env["MUKADE_DATA_DIR"]))
    result = hosts.ensure(tmp_path / "manifest.sqlite", record=tech, engine=engine, environment=live_llm_env)
    assert result["state"] == "ran" and not result["gaps"], result["gaps"]
    proposals = result["output"]["proposals"]
    assert {p["line"] for p in proposals if p["strength"] == "mentioned"} == {2, 3}
    assert all(p["host"] == "api.telegram.org" and p["tech"] == "telegram" for p in proposals)
    assert all(p["strength"] == "inferred" for p in proposals if p["line"] == 7)
    print("HOST-REVIEW", [(p["line"], p["context"], p["strength"]) for p in proposals])


def cited(**updates):
    return {"site": 1, "hosts": ["pay.example.org"], "target": "external", "context": "application",
            "method": "POST", "path": "/orders", "key": None, "citations": [1, 2],
            "sources": {"host": "constant", "method": "written", "path": "written"}, **updates}


def evidence():
    return {"sites": [{"file": "shop.py", "line": 8, "column": 11, "nth": 0,
                       "lines": [{"file": "shop.py", "line": 8, "text": 'post(f"https://{host}/orders")'},
                                 {"file": "cfg.py", "line": 1, "text": 'host = "pay.example.org"'}]}]}


def test_cited_addresses_drop_unknown_duplicate_and_uncited_answers():
    from daodan.core.delegated_tasks import addresses
    for reviews in ([cited(site=8)], [cited(), cited()], [cited(citations=[1])],
                    [cited(hosts=["invented.example.org"])], [cited(citations=[1, 8])],
                    [cited(key="NOT_PRESENT")], [cited(hosts=["example.org"])]):
        record = delegated_tasks.run(addresses.TASK, evidence(), Said(json.dumps({"reviews": reviews})))
        assert not record["output"]["proposals"] and record["gaps"]
        assert "invented" not in json.dumps(record)


def test_cited_addresses_input_and_fail_closed(monkeypatch):
    from daodan.core.delegated_tasks import addresses
    data = evidence()
    engine = Said(json.dumps({"reviews": [cited()]}))
    record = delegated_tasks.run(addresses.TASK, data, engine)
    proposal, = record["output"]["proposals"]
    assert proposal["grade"] == "inferred" and proposal["file"] == "shop.py"
    assert proposal["hosts"] == ["pay.example.org"] and all("text" not in ref for ref in proposal["evidence"])
    assert len(engine.tasks) == 1 and "cfg.py" not in engine.tasks[0]["prompt"]
    assert delegated_tasks.run(addresses.TASK, data)["gaps"][0]["kind"] == "box_engine_unavailable"
    monkeypatch.setattr(delegated_tasks, "_masked", lambda *_: None)
    held = delegated_tasks.run(addresses.TASK, data, engine)
    assert len(engine.tasks) == 1 and held["gaps"][0]["kind"] == "box_prompt_withheld"


def test_cited_addresses_link_only_the_selected_internal_site(tmp_path, monkeypatch):
    from daodan.core import premap, flows
    from daodan.core.delegated_tasks import addresses
    from test_codebase_map_container_runner import manifest_of
    from test_address_sites import discover

    _, manifest = manifest_of(tmp_path, {"shop.py": 'def buy():\n    return post("https://pay.example.org/orders")\n'
                                        + '\n' * 8 + 'other = "unrelated"\n', ".env": "SECRET=private-canary"})
    premap.write(manifest)
    discover(manifest)
    engine = Said(json.dumps({"reviews": [cited(citations=[1], target="internal")]}))
    monkeypatch.setattr(delegated_tasks, "engine_of", lambda *_: engine)
    monkeypatch.setenv("DAODAN_TASK_ADDRESSES", '{"engine":"remote","endpoint":"review"}')
    assert not engine.tasks
    pipeline.run(manifest, start="find_entry_points", stop="find_entry_points")
    assert len(engine.tasks) == 1
    sent = engine.tasks[0]["prompt"]
    assert "pay.example.org" in sent and "private-canary" not in sent and "unrelated" not in sent
    links = flows.link_facts(manifest, [])
    row, = links["addresses"]
    assert row["grade"] == "mentioned" and row["judgement"]["grade"] == "inferred"
    assert any(g.get("key", [])[1:] == ["POST", "/orders"] for g in links["gaps"])
    monkeypatch.setenv("DAODAN_TASK_ADDRESSES", '{"engine":"remote","endpoint":"other"}')
    assert "judgement" not in flows.link_facts(manifest, [])["addresses"][0]


def test_cited_addresses_internal_requests_use_the_same_route_join(tmp_path, monkeypatch):
    from daodan.core import address_sites, entry_points, flows, premap
    from daodan.core.delegated_tasks import addresses
    from daodan.core.entry_points import noir
    from test_codebase_map_flows_http_static import NOIR
    from test_codebase_map_flows_http_wrapper import sources
    from test_codebase_map_flows import read_project

    manifest = read_project(tmp_path, {"src/server.ts": sources()["src/server.ts"], "src/request.ts":
                            'export function pay() { return post("http://localhost/api/orders"); }\n'
                            'export function twin() { return get("http://localhost/api/twin"); }\n'})
    found = premap.write(manifest)
    entry_points.write(manifest, sources=(noir,), runner=lambda commands: [
        {"root": "/work", "returncode": 0, "stdout": json.dumps(NOIR), "stderr": ""}])
    sites = address_sites.write(manifest, found["binding"]["inventory_digest"])
    monkeypatch.setenv("DAODAN_TASK_ADDRESSES", '{"engine":"remote","endpoint":"review"}')
    assert not [e for e in flows.cached_links(manifest, [])["edges"] if e.get("route")]
    reviews = [cited(site=i, hosts=["localhost"], citations=[1], target="internal", method=method, path=path)
               for i, method, path in [(1, "POST", "/api/orders"), (2, "GET", "/api/twin")]]
    outcome = addresses.ensure(manifest, record=sites, engine=Said(json.dumps({"reviews": reviews})))
    assert not outcome["gaps"]
    links = flows.cached_links(manifest, [])
    edge, = [e for e in links["edges"] if e.get("route")]
    assert edge["from"] == "src/request.ts::pay" and edge["to"] == "src/server.ts::createOrder"
    assert edge["generators"] == ["addresses"] and edge["grade"] == "inferred"
    tie, = [g for g in links["gaps"] if g.get("key", [])[1:] == ["GET", "/api/twin"]]
    assert len(tie["candidates"]) == 2


def test_cited_addresses_protect_values_before_the_first_request(tmp_path, monkeypatch):
    from daodan.core import commands, premap
    from daodan.core.delegated_tasks import addresses
    from test_address_sites import discover
    from test_codebase_map_container_runner import manifest_of

    _, manifest = manifest_of(tmp_path, {"pay.py": 'v = "private-canary"\nurl = "https://pay.example.org/orders"\n',
                                        "auth.py": 'u = "https://john:private-value@private.example/abc"\n'})
    premap.write(manifest)
    record = discover(manifest)
    monkeypatch.setattr(commands, "env_values", lambda *_: {"local": {"SHOP": "private-canary"}})
    engine = Said('{"reviews":[]}')
    addresses.ensure(manifest, record=record, engine=engine)
    assert len(engine.tasks) == 1
    text = engine.tasks[0]["prompt"]
    assert "private-value" not in text and "private-canary" not in text and "[local:SHOP]" in text


def test_cited_addresses_mixed_template_needs_both_labels():
    from daodan.core.delegated_tasks import addresses
    data = evidence()
    lines = data["sites"][0]["lines"]
    lines[0]["text"] = 'post(f"https://{zone}.example.org/orders")'
    lines[1]["text"] = 'call("pay")'
    lines.append({"file": "cfg.py", "line": 2, "text": 'call("refund")'})
    both = ["pay.example.org", "refund.example.org"]
    for citations, accepted in [([1, 2], False), ([1, 2, 3], True)]:
        record = delegated_tasks.run(addresses.TASK, data, Said(json.dumps({"reviews": [
            cited(hosts=both, citations=citations)]})))
        assert bool(record["output"]["proposals"]) == accepted


def test_cited_addresses_malformed_duplicates_and_separate_callers():
    from daodan.core.delegated_tasks import addresses
    data = evidence()
    data["sites"][0]["callers"] = [[2], [1, 2]]
    assert addresses.TASK.accepts(data)
    assert addresses.questions(data)[0]["callers"] == [[2], [1, 2]]
    record = delegated_tasks.run(addresses.TASK, data, Said(json.dumps({"reviews": [cited(), {"site": 1}]})))
    assert not (record.get("output") or {}).get("proposals")
    assert record["gaps"]
