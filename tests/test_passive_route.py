"""Which local destinations the browser behind ZAP may reach: only the run's own ready services, as Kiri checked them."""
from daodan.core.dynamic.passive_route import admitted

APP = {"name": "daodan-app-0", "host": "localhost", "aliases": ["web"]}
API = {"name": "api", "host": "localhost", "aliases": ["api", "backend"]}


def row(name, outcome="ready", ports=None):
    return {"name": name, "outcome": outcome, **({"ports": ports} if ports is not None else {})}


def test_the_origin_and_its_ready_siblings_with_checked_ports():
    found = admitted("daodan-app-0", [APP, API], [row("daodan-app-0", ports=["3000"]), row("api", ports=["4100"])])
    assert found["port"] == 3000 and found["limits"] == []
    assert found["authorities"] == ["127.0.0.1:3000", "localhost:3000", "web:3000"]
    assert found["links"] == [["127.0.0.1:4100", 4100], ["api:4100", 4100], ["backend:4100", 4100],
                              ["localhost:4100", 4100]]


def test_failed_stale_unchecked_or_foreign_services_grant_nothing():
    db = {"name": "db", "host": "localhost"}
    rows = [row("daodan-app-0", ports=["3000"]), row("api", "failed", ["4100"]), row("db"),
            row("elsewhere", ports=["5000"])]  # a row of a service this run does not declare
    found = admitted("daodan-app-0", [APP, API, db], rows)
    assert found["links"] == [] and found["limits"] == ["db: ready without a port Kiri checked"]


def test_ports_that_are_not_one_tcp_port_are_limits():
    for ports in (["80:3000"], ["3000-3005"], ["53/udp"], ["0"], ["70000"]):
        found = admitted("daodan-app-0", [APP, API], [row("daodan-app-0", ports=["3000"]), row("api", ports=ports)])
        assert found["links"] == [] and found["limits"] == ["api: a port Kiri checked is not one TCP port"], ports


def test_with_two_apps_only_the_visited_one_is_the_origin():
    other = {"name": "daodan-app-1", "host": "localhost", "aliases": ["admin"]}
    rows = [row("daodan-app-0", ports=["3000"]), row("daodan-app-1", ports=["3001"])]
    found = admitted("daodan-app-1", [APP, other], rows)
    assert found["port"] == 3001 and ["web:3000", 3000] in found["links"]
    assert not any(authority.endswith(":3001") for authority, _ in found["links"])


def test_an_origin_not_ready_or_unchecked_has_no_port():
    assert admitted("daodan-app-0", [APP], [row("daodan-app-0", "failed")])["limits"] == [
        "daodan-app-0: not ready in this run"]
    found = admitted("daodan-app-0", [APP], [row("daodan-app-0", ports=["3000", "3001"])])
    assert found["port"] is None and found["limits"] == ["daodan-app-0: the app has 2 checked ports, not one"]


def test_a_name_a_configuration_could_read_otherwise_never_becomes_an_authority():
    odd = {"name": "api", "host": "localhost", "aliases": ["a$(id)", "b`x`", "c\nd", "e{f}", "g%h", "ok-name"]}
    found = admitted("daodan-app-0", [APP, odd], [row("daodan-app-0", ports=["3000"]), row("api", ports=["4100"])])
    assert [authority for authority, _ in found["links"]] == ["127.0.0.1:4100", "localhost:4100", "ok-name:4100"]
