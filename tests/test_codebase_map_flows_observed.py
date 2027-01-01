"""A control the browser pressed is an entry of the links when its handler is a function of the snapshot (plan task 11.4).

The links are `flows.cached_links`; the controls come from the file `observed-controls.json` beside the manifest
(`observed_entries`), which the exploration writes. A handler the browser isolated is found in the snapshot as the
Noir reader's endpoints are: by its name and the lines of its declaration, and only when exactly one function fits.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_flows_observed.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import container  # noqa: E402
from daodan.core import edge_view  # noqa: E402
from daodan.core import observed_entries  # noqa: E402
from daodan.core.dynamic import app, execution_cache  # noqa: E402
from daodan.core.snapshot_store import logical_digest, open_snapshot  # noqa: E402
from test_codebase_map_dynamic_app import start  # noqa: E402
from test_codebase_map_dynamic_javascript import Played, write  # noqa: E402
from test_codebase_map_entries import flows, snapshot_of  # noqa: E402

LIB = "export function save(n: number) {\n  return n + 1;\n}\n"
ALONE = {"src/lib.ts": LIB}


def pressed(name: str, handler: dict | None, **more) -> dict:
    """A control that ran `save` (so it is an entry) and whose handler the browser named as `handler`."""
    return {"role": "button", "name": name, "url": None, "occurrence": 0, "state": "pressed", "requests": [],
            "calls": [{"url": "/src/lib.ts", "source": "src/lib.ts", "line": 1, "name": "save", "count": 1}],
            **({"handler": handler} if handler else {}), **more}


def explored(manifest: Path, apps: list[dict]) -> None:
    """`apps` kept as explored on the snapshot of `manifest`: each with its digest, as `dynamic.app.record` writes."""
    with open_snapshot(manifest) as store:
        digest = logical_digest(store)
    observed_entries.write(manifest, [{**one, "digest": digest} for one in apps])


def keep(manifest: Path, *controls: dict) -> None:
    explored(manifest, [{"declared_in": "package.json#scripts.dev",
                                       "pages": [{"url": "http://localhost:5173/", "controls": list(controls)}]}])


def named(name: str, line: int = 2) -> dict:
    return {"name": name, "url": "/assets/index.js", "source": "/src/lib.ts", "line": line}


def started(file: str, line: int, at: int, column: int, name: str = "onClick") -> dict:
    """What the browser gives for a handler: the place it paused at (`line`) and where the function starts (`at`, `column`)."""
    return {"name": name, "url": "/assets/index.js", "source": f"/{file}", "line": line, "start": {"line": at, "column": column}}


def test_a_control_whose_handler_the_browser_isolated_starts_a_flow_at_that_handler(tmp_path):
    manifest = snapshot_of(tmp_path, ALONE)
    assert flows.cached_links(manifest, [])["entries"] == []
    keep(manifest, pressed("Save", named("save")))
    [entry] = flows.cached_links(manifest, [])["entries"]  # the file appearing recomputes the links
    assert (entry["symbol"], entry["site"], entry["kind"]) == ("src/lib.ts::save", "src/lib.ts:1", observed_entries.KIND)
    assert (entry["reader"], entry["label"], entry["handler_confidence"]) == ("observed", "Save", "observed")
    (tmp_path / "snapshot" / observed_entries.FILE).unlink()
    assert flows.cached_links(manifest, [])["entries"] == []  # and so does its going


def test_the_controls_of_another_snapshot_start_no_flow(tmp_path):
    """The file stays beside the manifest when the code changes: its apps name lines of the snapshot they were explored
    on (`digest`), which are now other code, so those of another digest are no entry and no observed request."""
    manifest = snapshot_of(tmp_path, ALONE)
    control = pressed("Save", named("save"), requests=[{"method": "POST", "url": "http://localhost:5173/api/x"}])
    observed_entries.write(manifest, [{"declared_in": "package.json#scripts.dev", "digest": "of-another-snapshot",
                                       "pages": [{"url": "http://localhost:5173/", "controls": [control]}]}])
    links = flows.cached_links(manifest, [])
    assert links["entries"] == [] and not (links.get("routes") or {}).get("observed")
    stale, = [g for g in links["source_gaps"] if g["kind"] == "observations_stale"]
    assert stale["count"] == 1 and stale["remedy"]
    keep(manifest, control)
    assert not any(g["kind"] == "observations_stale" for g in flows.cached_links(manifest, [])["source_gaps"])


def test_current_and_stale_controls_are_counted_separately(tmp_path):
    path = tmp_path / "manifest.sqlite"
    gaps = []
    observed_entries.write(path, [{"digest": "old"}, {"digest": "current"}])
    assert observed_entries.apps(path, "current", gaps=gaps) == [{"digest": "current"}]
    assert gaps[0]["kind"] == "observations_stale" and gaps[0]["count"] == 1
    path.with_name(observed_entries.FILE).write_text("{")
    assert not observed_entries.apps(path, "current", gaps=gaps)
    assert gaps[-1]["kind"] == "observations_unreadable"


def test_a_handler_no_function_of_the_snapshot_holds_is_no_entry_and_a_gap(tmp_path):
    manifest = snapshot_of(tmp_path, ALONE)
    keep(manifest, pressed("Elsewhere", named("save", line=40)), pressed("Unisolated", None),
         pressed("Another file", {"name": "save", "url": "/assets/index.js", "source": "/src/none.ts", "line": 2}))
    links = flows.cached_links(manifest, [])
    assert links["entries"] == []  # they stay candidates, with the gap that says why
    assert [gap["site"] for gap in links["gaps"]] == ["src/lib.ts:40"]  # none for the other two: no place in the snapshot
    assert all("observed" in gap["reason"] for gap in links["gaps"])


WIRED = ("export function wire(el: HTMLElement) {\n  el.addEventListener(\"click\", () => {\n    save(1);\n  });\n}\n")


def test_an_inline_arrow_is_its_own_node_and_the_function_that_holds_it_activates_it(tmp_path):
    manifest = snapshot_of(tmp_path, {"src/lib.ts": LIB, "src/wire.ts": 'import {save} from "./lib";\n' + WIRED})
    keep(manifest, pressed("Wired", {"name": "onClick", "url": "/assets/index.js", "source": "/src/wire.ts", "line": 4}))
    links = flows.cached_links(manifest, [])
    [entry] = links["entries"]
    assert entry["symbol"].startswith("src/wire.ts::function@3:") and entry["site"] == "src/wire.ts:3"
    assert [(edge["from"], edge["to"], edge["label"]) for edge in links["edges"] if edge["type"] == "attiva"] == [
        ("src/wire.ts::wire", entry["symbol"], "Wired")]


def test_two_controls_of_one_handler_are_one_entry(tmp_path):
    manifest = snapshot_of(tmp_path, ALONE)
    keep(manifest, pressed("Save", named("save")), pressed("Save again", named("save")))
    assert [entry["symbol"] for entry in flows.cached_links(manifest, [])["entries"]] == ["src/lib.ts::save"]


def test_a_handler_the_static_reader_already_starts_from_is_not_an_entry_twice(tmp_path):
    manifest = snapshot_of(tmp_path, {
        "src/lib.ts": LIB,
        "src/View.tsx": 'import {save} from "./lib";\nexport function View() { return <button onClick={save}>Pay</button>; }\n'})
    before = flows.cached_links(manifest, [])
    assert [entry["symbol"] for entry in before["entries"]] == ["src/lib.ts::save"]  # the static reader starts there
    keep(manifest, pressed("Paga", named("save")))
    assert flows.cached_links(manifest, [])["entries"] == before["entries"]


NEST = ('export function wire(el: HTMLElement, set: (f: (o: boolean) => boolean) => void) {' + "\n"
        '  el.addEventListener("click", () => {' + "\n"
        '    set(o => !o);' + "\n"
        '  });' + "\n"
        '}' + "\n")
FLAT = ('export function wire(el: HTMLElement, set: (f: (o: boolean) => boolean) => void) {' + "\n"
        '  el.addEventListener("click", () => set(o => !o));' + "\n"
        '}' + "\n")


def test_the_handler_is_the_function_that_starts_where_the_browser_says_not_a_callback_its_first_statement_holds(tmp_path):
    """The pause is at the handler's first statement, which here is the line of a callback that starts on it."""
    manifest = snapshot_of(tmp_path, {"src/lib.ts": LIB, "src/wire.ts": NEST})
    keep(manifest, pressed("Toggle", started("src/wire.ts", line=3, at=2, column=31)))
    [entry] = flows.cached_links(manifest, [])["entries"]
    assert entry["symbol"].startswith("src/wire.ts::function@2:") and entry["site"] == "src/wire.ts:2"


def test_two_functions_on_the_line_the_handler_starts_at_are_told_apart_by_the_column(tmp_path):
    manifest = snapshot_of(tmp_path, {"src/lib.ts": LIB, "src/wire.ts": FLAT})
    keep(manifest, pressed("Toggle", started("src/wire.ts", line=2, at=2, column=31)),
         pressed("Inner", started("src/wire.ts", line=2, at=2, column=41)))
    links = flows.cached_links(manifest, [])
    assert sorted(entry["symbol"].partition("@")[2] for entry in links["entries"]) == ["2:31", "2:41"]


def test_a_control_the_browser_pressed_is_a_card_with_its_label_event_and_handler(tmp_path):
    """The cards of the paths (`flow_paths`) are the entries of the links: an observed one carries the control's name."""
    from daodan.core import flow_paths
    manifest = snapshot_of(tmp_path, ALONE)
    keep(manifest, pressed("Save", named("save")))
    _links, cards, _revision = flow_paths._deck(manifest, [])
    [card] = [card for card in cards.values() if card.get("reader") == "observed"]
    assert (card["label"], card["event"], card["handler"], card["kind"]) == (
        "Save", "click", "src/lib.ts::save", observed_entries.KIND)
    assert card["handler_confidence"] == "observed" and card["site"] == "src/lib.ts:1"
    [step] = flow_paths._bfs_steps(flow_paths._graph(_links, None), card)[:1]
    assert step["from"] == "src/lib.ts::save"  # the path starts at the handler the browser named


def test_a_handler_the_static_reader_could_not_name_is_an_entry_though_it_has_a_candidate_of_the_same_name(tmp_path):
    """The static candidate (`Save`, click) is there with a prop for a handler: no entry. The browser ran `save`: that is one."""
    manifest = snapshot_of(tmp_path, {
        "src/lib.ts": LIB,
        "src/View.tsx": "export function View(props: {onSave: () => void}) { return <button onClick={props.onSave}>Save</button>; }\n"})
    assert flows.cached_links(manifest, [])["entries"] == []
    keep(manifest, pressed("Save", named("save")))
    [entry] = flows.cached_links(manifest, [])["entries"]
    assert (entry["symbol"], entry["reader"], entry["label"]) == ("src/lib.ts::save", "observed", "Save")


def test_a_static_candidate_of_the_same_name_does_not_hide_a_handler_the_browser_ran_that_the_candidate_does_not_start_from(tmp_path):
    """On a private case the static reader gave `Dismiss` the member of a context's interface (`clearError`), a declaration with no body; the
    browser ran the arrow that implements it. The two are told apart by the function, not by the name of the control: here the
    static entry is the arrow of `Save` and the browser says `save`, the function it calls."""
    view = 'import {save} from "./lib";\nexport function View() { return <button onClick={() => save(1)}>Save</button>; }\n'
    manifest = snapshot_of(tmp_path, {"src/lib.ts": LIB, "src/View.tsx": view})
    [static] = flows.cached_links(manifest, [])["entries"]
    assert static["label"] == "Save" and static["symbol"].startswith("src/View.tsx::function@")
    keep(manifest, pressed("Save", named("save")))
    entries = flows.cached_links(manifest, [])["entries"]
    assert sorted(entry["symbol"] for entry in entries) == sorted([static["symbol"], "src/lib.ts::save"])


# --- Observed frontiers gap (T3.B.19) -------------------------------------------------------------------------

def _app_ready() -> str:
    return json.dumps({"state": "ready", "address": "http://localhost:3000/", "port": 3000,
                       "seconds": 1, "stopped": "term", "left": [], "tail": ""})


def _explored() -> str:
    return json.dumps({"totals": {"pages": 1, "controls": 1, "pressed": 1, "skipped": 0, "failed": 0},
                       "pages": [], "gaps": []})


def test_explored_app_with_ready_sibling_services_emits_frontiers_not_observed(tmp_path):
    """After T3.B.18 rejected OpenTelemetry auto-instrumentation, exploring an app beside ready non-HTTP
    services (databases, caches, queues) declares `frontiers_not_observed` instead of staying silent."""
    project = tmp_path / "proj"
    project.mkdir()
    planned = {
        "apps": [start(".", "dev")],
        "gaps": [],
        "roots": [""],
        "toolchains": [],
        "explore": True,
        "seeds": [],
        "beside": {
            "services": [{"name": "db", "image": "postgres:16", "host": "db", "env": {}, "args": [], "command": []}],
            "env": {"DATABASE_URL": "postgresql://u:p@db/app"},
            "steps": [],
            "paths": {"db": "ci.yml#jobs.test.services.db"},
        },
    }

    def run(proj, command, **options):
        _svcs, _env, _steps, said = container.BESIDE.get()
        said.services.append({"name": "db", "image": "postgres:16", "outcome": "ready"})
        write(Path(options["out_dir"]), {"execute.log": "DAODAN-APP 0 exit 0 3\n"})
        write(Path(options["out_dir"]) / "out", {"app-0.json": _app_ready(), "explore-0.json": _explored()})
        return {"state": "done", "exit_code": 0, "outputs": []}

    with mock.patch("daodan.core.container.run_in_container", side_effect=run), \
         mock.patch("daodan.core.preparation.fetched", side_effect=lambda u, d, n: Path(n)):
        seen = app.observe(project, planned, tmp_path / "out")

    assert seen["state"] == "ran" and seen["apps"][0]["state"] == "ready"
    [gap] = [g for g in seen["gaps"] if g["kind"] == app.FRONTIERS_GAP]
    assert gap["path"] == "package.json#scripts.dev"
    assert gap["services"] == ["db"]
    assert "OpenTelemetry" in gap["detail"]
    assert execution_cache.reusable(seen["gaps"], planned["gaps"])


def test_explored_app_with_module_declared_services_emits_frontiers_not_observed(tmp_path):
    """A module whose stack declares service technologies (e.g. postgresql, redis) emits `frontiers_not_observed`
    when explored, even if no sibling container ran beside it."""
    project = tmp_path / "proj"
    project.mkdir()
    units = [{"id": "mod:app", "name": "app", "paths": ["."], "technologies": ["postgresql", "redis"],
              "services": ["postgresql", "redis"], "technology_evidence": {}}]
    planned = app.plan({"starts": [start(".", "dev")]}, explore=True, units=units)
    assert planned["apps"][0]["services"] == ["postgresql", "redis"]

    played = Played({"app-0.json": _app_ready(), "explore-0.json": _explored()},
                    {"execute.log": "DAODAN-APP 0 exit 0 3\n"})
    with mock.patch("daodan.core.container.run_in_container", side_effect=played), \
         mock.patch("daodan.core.preparation.fetched", side_effect=lambda u, d, n: Path(n)):
        seen = app.observe(project, planned, tmp_path / "out")

    [gap] = [g for g in seen["gaps"] if g["kind"] == app.FRONTIERS_GAP]
    assert gap["services"] == ["postgresql", "redis"]


def test_no_frontiers_gap_without_services_or_without_exploration(tmp_path):
    """Apps with no non-HTTP services, or runs with `explore=False`, do not emit `frontiers_not_observed`."""
    project = tmp_path / "proj"
    project.mkdir()
    planned_plain = app.plan({"starts": [start(".", "dev")]}, explore=True)
    assert "services" not in planned_plain["apps"][0]
    played = Played({"app-0.json": _app_ready(), "explore-0.json": _explored()},
                    {"execute.log": "DAODAN-APP 0 exit 0 3\n"})
    with mock.patch("daodan.core.container.run_in_container", side_effect=played), \
         mock.patch("daodan.core.preparation.fetched", side_effect=lambda u, d, n: Path(n)):
        seen_plain = app.observe(project, planned_plain, tmp_path / "out1")
    assert not any(g["kind"] == app.FRONTIERS_GAP for g in seen_plain["gaps"])

    units = [{"id": "mod:app", "name": "app", "paths": ["."], "technologies": ["postgresql"],
              "services": ["postgresql"], "technology_evidence": {}}]
    planned_no_explore = app.plan({"starts": [start(".", "dev")]}, explore=False, units=units)
    played_no_exp = Played({"app-0.json": _app_ready()}, {"execute.log": "DAODAN-APP 0 exit 0 3\n"})
    with mock.patch("daodan.core.container.run_in_container", side_effect=played_no_exp), \
         mock.patch("daodan.core.preparation.fetched", side_effect=lambda u, d, n: Path(n)):
        seen_no_exp = app.observe(project, planned_no_explore, tmp_path / "out2")
    assert not any(g["kind"] == app.FRONTIERS_GAP for g in seen_no_exp["gaps"])


# --- Observed route edges in assemble_graph (T3.B.20) ---------------------------------------------------------

def _write_noir(manifest: Path, endpoints: list[dict]) -> None:
    from daodan.core import entry_points
    from daodan.core.entry_points import noir
    entry_points.write(manifest, sources=(noir,), runner=lambda commands: [
        {"root": "/work", "returncode": 0, "stdout": json.dumps({"endpoints": endpoints}), "stderr": ""}])


def test_an_observed_request_joins_a_declared_route_with_control_request_and_server_calls(tmp_path):
    """An HTTP request captured when pressing a control joins the declared route via `link_types.REST`,
    producing a new observed edge carrying control, sanitized request and server call tree."""
    from test_codebase_map_manifest_entries import noir_route
    files = {
        "web/client.ts": "export function buy() {\n  return 1;\n}\n",
        "api/orders.ts": "export function createOrder() {\n  return {};\n}\n",
    }
    manifest = snapshot_of(tmp_path, files)
    _write_noir(manifest, [noir_route("/api/orders/:id", "POST", "api/orders.ts", "createOrder", 1)])
    control = {
        "role": "button", "name": "Buy now", "url": None, "occurrence": 0, "state": "pressed",
        "handler": {"name": "buy", "url": "/assets/index.js", "source": "/web/client.ts", "line": 2},
        "handler_id": "api/orders.ts::createOrder",
        "calls": [{"url": "/web/client.ts", "source": "web/client.ts", "line": 1, "name": "buy", "count": 1}],
        "run_id": "one", "press_id": 2, "effect": "same_page",
        "requests": [{"method": "POST", "url": "http://localhost:5173/api/orders/7?token=secret",
                      "path": "/api/orders/7", "status": 409}],
        "joined": [{"caller": "api/orders.ts::createOrder", "callee": "api/db.ts::insertOrder",
                    "reference_id": 11, "file": "api/orders.ts", "line": 2}],
    }
    explored(manifest, [{"declared_in": "package.json#scripts.dev",
                                       "pages": [{"url": "http://localhost:5173/shop", "controls": [control]}]}])
    links = flows.cached_links(manifest, [])
    assert links["routes"] == {"offered": 1, "called": 0, "linked": 0, "observed": 1}
    [edge] = [e for e in links["edges"] if e.get("route")]
    assert (edge["from"], edge["to"], edge["origin"], edge["confidence"], edge["grades"]) == (
        "web/client.ts::buy", "api/orders.ts::createOrder", "osservato", "observed", ["observed"])
    assert "rule" not in edge and edge_view.generators(edge) == ["run"]  # only the run gives it
    assert edge["route"] == ["*", "POST", "/api/orders/{}"]
    assert edge["offered"] == "api/orders.ts:1"
    assert edge["observed"]["control"] == {"name": "Buy now", "role": "button", "page": "/shop",
                                           "run_id": "one", "press_id": 2, "effect": "same_page"}
    assert edge["observed"]["request"] == {
        "method": "POST", "url": "http://localhost:5173/api/orders/7", "path": "/api/orders/7", "status": 409}
    assert edge["observed"]["server_calls"] == [{
        "caller": "api/orders.ts::createOrder", "callee": "api/db.ts::insertOrder",
        "reference_id": 11, "file": "api/orders.ts", "line": 2,
    }]


def test_a_statically_proven_and_observed_route_stays_one_edge_with_both_grades(tmp_path):
    """When a link is both statically proven and observed at runtime, `assemble_graph` keeps ONE edge
    carrying both grades (`confirmed`, `observed`) instead of duplicating it."""
    from test_codebase_map_manifest_entries import noir_route
    files = {
        "web/client.ts": (
            "declare function apiPost(url: string): void;\n"
            "export function buy(id: string) {\n  apiPost(`/api/orders/${id}`);\n}\n"
        ),
        "api/orders.ts": "export function createOrder() {\n  return {};\n}\n",
    }
    rules = [{"written": "apiPost", "in": ["web"], "link": "rotta",
              "route": {"service": "api", "method": "POST", "path": "arg0"}}]
    manifest = snapshot_of(tmp_path, files)
    _write_noir(manifest, [noir_route("/api/orders/:id", "POST", "api/orders.ts", "createOrder", 1)])
    control = {
        "role": "button", "name": "Buy now", "url": None, "occurrence": 0, "state": "pressed",
        "handler": {"name": "buy", "url": "/assets/index.js", "source": "/web/client.ts", "line": 3},
        "calls": [],
        "requests": [{"method": "POST", "url": "http://localhost:5173/api/orders/42", "path": "/api/orders/42"}],
    }
    explored(manifest, [{"declared_in": "package.json#scripts.dev",
                                       "pages": [{"url": "http://localhost:5173/shop", "controls": [control]}]}])
    links = flows.cached_links(manifest, rules)
    assert links["routes"] == {"offered": 1, "called": 1, "linked": 1, "observed": 1}
    route_edges = [e for e in links["edges"] if e.get("route")]
    assert len(route_edges) == 1
    [edge] = route_edges
    assert (edge["from"], edge["to"], edge["origin"], edge["confidence"], edge["grades"]) == (
        "web/client.ts::buy", "api/orders.ts::createOrder", "dedotto", "observed", ["confirmed", "observed"])
    # the static join is there through a rule of the file, and a run saw the same link
    assert edge["rule"] is True and edge_view.generators(edge) == ["model", "run"]
    assert edge["observed"]["control"]["name"] == "Buy now"
    assert edge["observed"]["request"]["path"] == "/api/orders/42"


def test_a_methodless_declared_server_route_meets_an_observed_request_while_explicit_method_wins():
    """`link_types.REST` accepts `ANY_METHOD` on an offered route only behind an explicit method, while keeping
    `ANY_SERVICE` forbidden on the asking side; a page control posting to a method-less server route joins cleanly."""
    from daodan.core.link_types import ANY_METHOD, ANY_SERVICE, REST
    assert REST.meet(("web", "POST", "/login"), (ANY_SERVICE, ANY_METHOD, "/login")) is not None
    assert (REST.meet(("web", "POST", "/login"), (ANY_SERVICE, "POST", "/login"))
            > REST.meet(("web", "POST", "/login"), (ANY_SERVICE, ANY_METHOD, "/login")))
    assert REST.meet((ANY_SERVICE, "GET", "/y"), ("api", "GET", "/y")) is None


def test_a_page_control_posting_to_a_methodless_server_route_links_page_to_server_route(tmp_path):
    """On a real SvelteKit project read via `entry_points.sveltekit` (where routes have `method: None` and `offered: 0`),
    an observed `POST /blog/hello` meets `+page.server.ts::load` via `ANY_METHOD` without self-loop, and `POST /api/pay`
    meets `+server.ts::POST` (not `+server.ts::GET`) via its RFC 9110 export name."""
    from daodan.core import entry_points
    import test_codebase_map_premap_sveltekit as sk
    _, manifest = sk.manifest_of(tmp_path, sk.project())
    sk.premap.write(manifest)
    entry_points.write(manifest, sources=(entry_points.sveltekit,), runner=sk.runner_for(sk.answers())[1])
    post_blog = {
        "role": "button", "name": "Comment", "url": None, "occurrence": 0, "state": "pressed",
        "calls": [],
        "requests": [{"method": "POST", "url": "http://localhost:5173/blog/hello", "path": "/blog/hello"}],
    }
    post_pay = {
        "role": "button", "name": "Pay", "url": None, "occurrence": 0, "state": "pressed",
        "calls": [],
        "requests": [{"method": "POST", "url": "http://localhost:5173/api/pay", "path": "/api/pay"}],
    }
    explored(manifest, [{"declared_in": "package.json#scripts.dev", "pages": [
        {"url": "http://localhost:5173/blog/hello", "controls": [post_blog]},
        {"url": "http://localhost:5173/", "controls": [post_pay]},
    ]}])
    links = flows.cached_links(manifest, [])
    assert links["routes"] == {"offered": 0, "called": 0, "linked": 0, "observed": 2}
    found = {(e["to"], tuple(e["route"]), e["origin"], tuple(e["grades"])): e["from"]
             for e in links["edges"] if e.get("route")}
    assert ("src/routes/blog/[slug]/+page.server.ts::load", ("*", "POST", "/blog/{}"), "osservato", ("observed",)) in found
    assert found[("src/routes/blog/[slug]/+page.server.ts::load", ("*", "POST", "/blog/{}"), "osservato", ("observed",))] != (
        "src/routes/blog/[slug]/+page.server.ts::load")
    assert ("src/routes/api/pay/+server.ts::POST", ("*", "POST", "/api/pay"), "osservato", ("observed",)) in found


def test_ambiguous_observed_route_is_a_gap_and_unmatched_external_request_stays_quiet(tmp_path):
    """Two handlers answering the same observed request produce a gap and no edge; an unmatched external URL
    neither creates an edge nor inflates `routes.called`."""
    from test_codebase_map_manifest_entries import noir_route
    files = {
        "web/client.ts": "export function go() {\n  return 1;\n}\n",
        "api/a.ts": "export function first() {\n  return 1;\n}\n",
        "api/b.ts": "export function second() {\n  return 2;\n}\n",
    }
    manifest = snapshot_of(tmp_path, files)
    _write_noir(manifest, [
        noir_route("/api/twin", "GET", "api/a.ts", "first", 1),
        noir_route("/api/twin", "GET", "api/b.ts", "second", 1),
    ])
    control = {
        "role": "button", "name": "Go", "url": None, "occurrence": 0, "state": "pressed",
        "handler": {"name": "go", "url": "/assets/index.js", "source": "/web/client.ts", "line": 2},
        "calls": [],
        "requests": [
            {"method": "GET", "url": "http://localhost:5173/api/twin", "path": "/api/twin"},
            {"method": "GET", "url": "https://cdn.example.test/logo.png", "path": "/logo.png"},
        ],
    }
    explored(manifest, [{"declared_in": "package.json#scripts.dev",
                                       "pages": [{"url": "http://localhost:5173/", "controls": [control]}]}])
    links = flows.cached_links(manifest, [])
    assert links["routes"] == {"offered": 1, "called": 0, "linked": 0, "observed": 0}
    assert not [e for e in links["edges"] if e.get("route")]
    [gap] = [g for g in links["gaps"] if "observed route" in g["reason"]]
    assert gap["candidates"] == ["api/a.ts::first", "api/b.ts::second"]


def test_connection_run_keeps_configuration_and_proxy_distinct(tmp_path):
    from daodan.core import address_sites, connections, premap
    from test_address_bindings import SOURCE, OCCURRENCES, PY_PREFIX, _write_indexed_project

    files = {f"{module}/web.py": SOURCE for module in ("shop", "other")}
    occurrences = {f: [(n, name, i, symbol.replace("shop.web", f.split("/")[0] + ".web"), role)
                       for n, name, i, symbol, role in OCCURRENCES] for f in files}
    manifest = _write_indexed_project(tmp_path, "python", files, occurrences, PY_PREFIX)
    address_sites.write(manifest, premap.load_record(manifest)["binding"]["inventory_digest"])

    def rows():
        return {r["file"]: r for r in flows.cached_links(manifest, [])["addresses"] if r["line"] == 12}

    assert len(rows()) == 2 and all(r["host"] is None for r in rows().values())
    values = {"PAY_URL": "https://alice:private-canary@api.telegram.org/path?q=hidden"}
    report = {"contacts": [{"host": "api.telegram.org", "port": 443, "phase": phase}
                           for phase in ("build", "test", "start", "start")], "requested": True}
    settings = connections.configured("shop", values)
    assert settings == [{"module": "shop", "recipient": "process", "phase": "start",
                         "key": "PAY_URL", "host": "api.telegram.org"}]
    settings += connections.configured("other", {"PAY_URL": "https://other.example"})
    report["configured"] = [*settings, {**settings[0], "phase": "test", "host": "test.example"},
                            {**settings[0], "recipient": "service", "host": "service.example"}]
    connections.write(manifest, report)
    current = rows()
    assert {file: r["host"] for file, r in current.items()} == {
        "shop/web.py": "api.telegram.org", "other/web.py": "other.example"}
    shop = current["shop/web.py"]
    assert shop["grade"] == "inferred" and "telegram" in shop["services"]
    graph = flows.cached_links(manifest, [])
    assert graph["network"]["contacts"] == report["contacts"]
    assert "contact_origin_unknown" in {gap["kind"] for gap in graph["network"]["gaps"]}
    flow = flows.trace(graph, shop["function"], "from")
    assert flow["network"] == graph["network"] and flow["addresses"] == [shop]
    assert all(word not in json.dumps(graph["network"]) for word in ("alice", "hidden", "private-canary"))
    assert not any(e.get("observed") for e in graph["edges"])
    report["configured"].append({**settings[0], "host": "conflict.example"})
    connections.write(manifest, report)
    assert rows()["shop/web.py"]["host"] is None
    connections.write(manifest, {"requested": False})
    assert all(r["host"] is None for r in rows().values())
    assert not flows.cached_links(manifest, [])["network"]["contacts"]


def test_connection_run_no_guessing_or_secrets(tmp_path):
    from daodan.core import connections
    assert not connections.configured("shop", {"KEY": "host.example", "URL": "https://bad?pass@host.example"})
    assert not connections.configured("../outside", {"URL": "http://host.example"})
    assert not connections.configured("shop", {"URL": "https://user:pass@bad.example@host.example"})
    manifest = snapshot_of(tmp_path, ALONE)
    connections.write(manifest, {"requested": True, "outcome": "none", "contacts": [
        {"host": "https://user:pass@bad.example", "port": 1, "phase": "start"}]})
    network = flows.cached_links(manifest, [])["network"]
    assert not network["contacts"] and network["gaps"] and "user:pass" not in json.dumps(network)
    connections.path(manifest).write_text("{}", encoding="utf-8")
    assert "network" not in flows.cached_links(manifest, [])


def test_connection_run_survives_saved_project(tmp_path):
    from contextlib import closing
    from daodan.core import app_view, project_file, project_rows
    from test_codebase_map_project_rows import envelope

    data = envelope()
    data["network"] = {"contacts": [{"host": "api.example.org", "port": 443, "phase": "build"}],
                       "gaps": [{"kind": "contact_origin_unknown"}]}
    target = tmp_path / "saved.daodan"
    project_file.create(target, name="shop", source={"tree_sha256": "0" * 64, "inventory_policy": "{}"},
                        analysis={"daodan_version": "test", "config": {}},
                        rows=project_rows.assign(project_rows.from_envelope(data), {}))
    with closing(project_file.open_project(target)) as db:
        restored = project_rows.to_envelope(db)
    flow, = restored["flows"]
    assert app_view.flow(restored, flow["ref"])["network"] == data["network"]
