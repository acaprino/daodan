"""Use the private reader's saved mixed control with a synthetic route table. No network."""
from contextlib import closing, nullcontext
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

import observe
from daodan.core import app_view, flow_paths, flows, mcp_service, passive, project_file, project_rows, technologies, visual


@pytest.fixture(params=["mixed", "mixed-root", "mixed-scope"])
def report(request):
    data = json.loads((Path(__file__).with_name("results") / f"exercise-{request.param}.json").read_text())
    assert data["passed"] and data["node"]["reader"]["messages"] == (13 if request.param == "mixed-root" else 12)
    return data["node"]["reader"]["report"]


def route(folder="web", **kwargs):
    return {"symbol": folder + "/app.py::home", "kind": "rotta", "site": folder + "/app.py:1",
            "method": "GET", "schema": "/", "path": "/", **kwargs}


def test_private_reader_rejects_foreign_or_unseen_alerts_and_omits_free_text():
    secret = "PRIVATE-NOT-IN-ENV"
    url = observe.probe.APP + "/"
    alert = dict(url=url, pluginId="10020", alertRef="10020-1", method="GET", risk="Medium",
                 confidence="High", cweid="1021", evidence=secret, param=secret, name=secret, description=secret)
    rules = [dict(id="10020", name="Official")]
    history = [["GET", url, 200]]
    safe = observe.fixture_alerts([alert], rules, history)
    assert safe["alerts"][0]["name"] == "Official" and secret not in json.dumps(safe)
    for changed in ({"url": url + "?" + secret}, {"method": "POST"}, {"risk": secret}, {"url": url + "echo"},
                    {"url": "http://other.test/"}, {"alertRef": secret}):
        with pytest.raises(ValueError):
            observe.fixture_alerts([{**alert, **changed}], rules, history)


def test_invalid_or_unexpected_fields_never_reach_a_handler(report):
    one = report["alerts"][0]
    signal = "PRIVATE-NOT-IN-ENV"
    app = {"root": "web", "passive": {**report, "log": signal, "alerts": [{**one, "param": signal, "body": signal}]}}
    entries, gaps = [route()], []
    reports = passive.bind([app], entries, gaps)
    assert reports and not gaps and signal not in json.dumps([reports, entries])
    for url in ("/?key=" + signal, "http://localhost:3000/", "/#hash", "//elsewhere", "/../"):
        app["passive"]["alerts"][0]["url"] = url
        entries, gaps = [route()], []
        assert passive.bind([app], entries, gaps) == []
        assert "passive" not in entries[0] and gaps == [{"site": "web", "reason": "passive_scan_not_finished"}]


def test_only_intact_paths_and_unique_handlers_in_the_right_app(report):
    one = report["alerts"][0]
    assert one["url"] == "/"
    entries = [route(), route(method="POST"), route("other"), route(schema="/unvisited")]
    gaps = []
    reports = passive.bind([{"root": "web", "passive": {**report, "alerts": [one, {**one, "exact": False}]}},
                            {"root": "other", "passive": {**report, "coverage": "passive_scan_not_finished",
                                                        "alerts": []}}], entries, gaps)
    assert reports[0]["alert_without_entry"] == 1
    assert reports[1]["counts"] == {}
    assert len(entries[0]["passive"]) == 1 and not any("passive" in e for e in entries[1:])
    assert [g["reason"] for g in gaps] == ["alert_without_entry", "passive_scan_not_finished"]
    entries = [route(), route(symbol="web/app.py::other")]
    result, = passive.bind([{"root": "web", "passive": report}], entries, [])
    assert all("passive" not in e for e in entries)
    assert result["alert_without_entry"] == len(report["alerts"])


def test_duplicate_app_or_invalid_metadata_cannot_supply_a_record(report):
    app = {"root": "web", "passive": report}
    one = report["alerts"][0]
    for apps in ([app, app], [{**app, "passive": {**report, "version": ["bad"]}}],
                 [{**app, "passive": {**report, "alerts": [{**one, "name": {"body": "bad"}}]}}]):
        entries, gaps = [route()], []
        assert passive.bind(apps, entries, gaps) == []
        assert "passive" not in entries[0] and gaps == [{"site": "web", "reason": "passive_scan_not_finished"}]


def test_link_cache_drops_report_after_snapshot_or_permission_change(tmp_path, report):
    from daodan.core import observed_entries, snapshot
    from daodan.core.snapshot_store import logical_digest, open_snapshot
    web = tmp_path / "toy" / "web"
    web.mkdir(parents=True)
    (web / "app.py").write_text("def home():\n    return 'OK'\n", encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(web.parent, manifest)
    with open_snapshot(manifest) as store:
        digest = logical_digest(store)
    app = {"root": "web", "pages": [], "declared_in": "web/app.py", "digest": digest}
    observed_entries.write(manifest, [{**app, "passive": report}])
    linked = flows.cached_links(manifest, [])
    assert linked["passive"][0]["alert_without_entry"] == len(report["alerts"])
    assert flows.cached_links(manifest, [])["passive"] == linked["passive"]
    for changed in ({**app, "passive": report, "digest": "old"}, app):
        observed_entries.write(manifest, [changed])
        assert "passive" not in flows.cached_links(manifest, [])


def test_same_alert_in_map_reopened_project_mcp_and_handler_card(tmp_path, monkeypatch, report):
    manifest = tmp_path / "manifest.json"
    entries, gaps = [route(), route("other")], []
    reports = passive.bind([{"root": "web", "passive": report}], entries, gaps)
    links = dict(entries=entries, gaps=gaps, edges=[], routes={}, stores={}, external=[], passive=reports)
    monkeypatch.setattr(flows, "cached_links", lambda *a, **kw: (None, links) if kw.get("with_key") else links)
    monkeypatch.setattr(technologies, "ensure", lambda *a: None)
    monkeypatch.setattr(mcp_service.snapshot, "query_gate", lambda path: None)
    service = mcp_service.MapService(tmp_path)
    monkeypatch.setattr(service, "_operation", lambda **kw: nullcontext())
    monkeypatch.setattr(service, "_bound_run", lambda run: (None, None, SimpleNamespace(path=manifest), None))
    summary = service.flows("toy", rules=[])
    assert summary["passive"][0]["coverage"] == "complete"
    assert summary["gaps"][0]["count"] == len(report["alerts"]) - 5
    evidence = summary["entries"][0]["passive"]
    assert len(evidence) == 5 and all(item["origin"] == "tool-reported" for item in evidence)
    cards = flow_paths.page(manifest, [])["cards"]
    assert cards[0]["passive"] == evidence and "passive" not in cards[1]
    # the reviewer packet: the same items, for the reviewer whose files hold the handler
    monkeypatch.setattr(flows, "read_cached_links", lambda *a, **kw: (None, links))
    held, held_gaps = passive.held(manifest, set())
    assert [{k: v for k, v in item.items() if k != "handler"} for item in held] == evidence
    assert {item["handler"] for item in held} == {"web/app.py::home"}
    assert held_gaps == [f"passive scan of web: {len(report['alerts']) - 5} alerts without a single handler"]
    assert passive.held(manifest, {"web/app.py"})[0] == []

    entities, actual, missing = {}, [], []

    def entity(ref, kind, name, **fields):
        entities[ref] = dict(ref=ref, type=kind, species="simbolo", name=name, status="confirmed", **fields)

    visual._flows(manifest, entities, {}, {}, missing, entity, actual)
    assert actual == reports
    entities["applicazione:web"] = dict(ref="applicazione:web", type="applicazione", species="applicazione",
                                       root="web", name="Web", status="confirmed", location="internal")
    envelope = dict(entities=list(entities.values()), flows=[], memberships=[], relations=[], gaps=missing, passive=actual)
    path = tmp_path / "offline.daodan"
    project_file.create(path, name="demo", source={"tree_sha256": "a" * 64, "inventory_policy": "{}"},
                        analysis={"daodan_version": "test", "config": {}},
                        rows=project_rows.assign(project_rows.from_envelope(envelope), {}))
    with closing(project_file.open_project(path)) as db:
        opened = project_rows.to_envelope(db)
    nodes = {e["ref"]: {**e, "kind": e["type"]} for e in opened["entities"]}
    handler = nodes["symbol:web/app.py::home"]
    assert handler["evidence"][0]["record_version"] > 0
    assert handler["evidence"][0]["locator"] == evidence[0]["locator"]
    passive.present(opened, nodes)
    assert handler["alerts"] == [item["alert"] for item in evidence]
    assert not handler["evidence"] and "alerts" not in nodes["symbol:other/app.py::home"]
    app_node, = [node for node in app_view.view(opened)["nodes"] if node["kind"] == "applicazione"]
    assert app_node["passive"]["counts"] == summary["passive"][0]["counts"]
    assert app_node["alerts"] == report["alerts"]
    from daodan.core.app import App
    app = App(tmp_path / "work")
    try:
        assert app.project_open({"path": str(path)})["state"]["run"] is None
        assert app.graph({})["nodes"] == [app_node]
        saved = app.project_records({"kind": "zap"})
        assert saved["editable"] == [] and saved["records"][0]["payload"] == reports[0]
    finally:
        app.close()
