"""The criterion of egress: canonical hosts, the user's four answers and where they are kept: the project's lists in
its project file, the analysis's answers in the shared folder.

    python -B -m pytest -q tests/test_codebase_map_egress.py
"""
from __future__ import annotations

import json
import sys
from contextlib import closing
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core import container  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import project_file  # noqa: E402
from daodan.core import repository  # noqa: E402

PROJECT = "/work/app"  # no checkout of the app: the answers of an analysis only
EMPTY = {"always": [], "block": []}


def test_contact_summary_withholds_private_data_and_never_guesses_the_phase():
    from daodan.core import egress_proxy as proxy

    event = json.dumps({"host": "Example.ORG", "port": "443", "path": "canary"})
    log = "\n".join([proxy.MARK_ASKED + event, proxy.MARK_REFUSED + event, proxy.MARK_UNREACHED + event,
                     proxy.MARK_ALLOWED + event, proxy.MARK_ALLOWED + event])
    assert egress.contacts(log, "build") == ([{"host": "example.org", "port": 443, "phase": "build"}] * 2, [])
    log += "\n" + proxy.MARK_ALLOWED + json.dumps({"host": "example.org/path", "port": "443"})
    log += "\n" + proxy.MARK_CONTACT_LIMIT
    rows, gaps = egress.contacts(log, None)
    assert rows == [{"host": "example.org", "port": 443, "phase": None}] * 2
    assert {g["kind"] for g in gaps} == {"contact_private", "contact_limit", "contact_phase_unknown"}
    assert "canary" not in json.dumps([rows, gaps])


def test_proxy_contacts_go_through_the_runs_private_output_filter(tmp_path):
    from daodan.core import egress_proxy as proxy

    gaps, result = [], {}
    active = container.RunOutput(tmp_path, {}, lambda text: text.replace("private.example", "[redacted]"), gaps)
    token = container.RUN_OUTPUT.set(active)
    try:
        log = "\n".join(proxy.MARK_ALLOWED + json.dumps({"host": host, "port": "443"})
                        for host in ("private.example", "public.example"))
        container._record_contacts(result, log, "build")
    finally:
        container.RUN_OUTPUT.reset(token)
    assert result == {"contacts": [{"host": "public.example", "port": 443, "phase": "build"}]}
    assert gaps and gaps[0]["kind"] == "output_withheld"
    assert "private.example" not in json.dumps(gaps)


@pytest.fixture(autouse=True)
def shared(tmp_path, monkeypatch):
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    egress.PENDING.clear()
    return tmp_path / "shared"


def _checkout(tmp_path: Path, name: str = "app") -> str:
    """A project laid out as the app's checkout (`repository.checkout`), whose project file keeps its lists."""
    folder = tmp_path / "repositories" / "owner" / name / "commit" / repository.CHECKOUT
    folder.mkdir(parents=True)
    return str(folder.resolve())


@pytest.fixture
def checkout(tmp_path) -> str:
    return _checkout(tmp_path)


def _rows(project: str) -> tuple[list[dict], list[dict]]:
    with closing(project_file.open_project(egress.project_file_of(project))) as db:
        return egress.answers_of(db)


def test_the_canonical_hosts_pass_and_every_other_host_asks():
    state, session = egress.load(PROJECT), egress.new_session()
    assert all(egress.decide(host, PROJECT, state, session) == "allow" for host in container.REGISTRIES)
    assert egress.decide("NodeJS.org", PROJECT, state, session) == "allow"  # a host has no case
    for host in ("example.com", "github.com", "codeload.github.com", "objects.githubusercontent.com",
                 "release-assets.githubusercontent.com", "storage.googleapis.com", "aka.ms",
                 "cache-redirector.jetbrains.com", "d2xrhe97vsfxuc.cloudfront.net", "scala.jfrog.io",
                 "dotnetcli.azureedge.net", "playwright.azureedge.net"):
        assert egress.decide(host, PROJECT, state, session) == "ask", host


def test_always_is_for_one_project_kept_in_its_project_file_with_author_and_instant(tmp_path, checkout):
    other = _checkout(tmp_path, "other")
    egress.respond("Git.Example.com", checkout, "always")
    assert egress.decide("git.example.com", checkout, egress.load(checkout), egress.new_session()) == "allow"
    assert egress.decide("git.example.com", other, egress.load(other), egress.new_session()) == "ask"
    path = egress.project_file_of(checkout)
    assert path == repository.project_path(checkout) == tmp_path / "repositories/owner/app/project.daodan"
    [row], others = _rows(checkout)
    assert others == []
    assert (row["host"], row["answer"], row["author"]) == ("git.example.com", "always", egress.person())
    assert row["answered_at"].endswith("+00:00")
    assert not project_file.started(path)  # the schema and the answer: the first analysis writes the project into it
    egress.end(checkout)  # it outlives the analysis
    assert egress.load(checkout) == {"always": ["git.example.com"], "block": []}


def test_once_and_no_last_for_the_analysis_only_and_write_no_project_file(checkout):
    egress.respond("a.example.com", checkout, "once")
    egress.respond("b.example.com", checkout, "no")
    state, session = egress.load(checkout), egress.session(checkout)
    assert egress.decide("a.example.com", checkout, state, session) == "allow"
    assert egress.decide("b.example.com", checkout, state, session) == "deny"
    assert state == EMPTY and not egress.project_file_of(checkout).exists()  # nothing durable
    egress.end(checkout)
    assert egress.decide("a.example.com", checkout, state, egress.session(checkout)) == "ask"
    assert egress.decide("b.example.com", checkout, state, egress.session(checkout)) == "ask"


def test_a_folder_that_is_no_checkout_of_the_app_has_no_lists_and_keeps_no_answer(tmp_path):
    folder = tmp_path / "work" / "app"
    (tmp_path / "project.daodan").write_bytes(b"")  # where `repository.project_path` would look: never read
    assert egress.project_file_of(str(folder)) is None and egress.project_file_of(None) is None
    assert egress.load(str(folder)) == egress.load(None) == EMPTY
    for reply in ("always", "block"):
        with pytest.raises(ValueError, match="no checkout of the app"):
            egress.respond("x.example.com", str(folder), reply)
    egress.respond("x.example.com", str(folder), "once")  # the analysis's answers need no project file
    assert egress.session(str(folder))["allow"] == ["x.example.com"]


def test_only_the_persons_own_answers_apply_and_a_confirmed_one_becomes_theirs(checkout):
    """A file received from someone: its answers wait (`egress.adopt`, the app's confirmation), also one that names
    the person as its author, because a label in a file authorizes nothing: only what the person approved on this
    computer applies (`egress.approved`). MCP and the command line read `load`, so they never apply them. A
    confirmation adds rows: the earlier ones stay in the log with their authors."""
    path = egress.project_file_of(checkout)
    project_file.create(path)
    with closing(project_file.open_project(path, write=True)) as db:
        for host, said in (("a.example.com", "always"), ("b.example.com", "block"), ("c.example.com", "always")):
            project_file.keep_answer(db, host, said, f"not-{egress.person()}")
        project_file.keep_answer(db, "forged.example.com", "always", egress.person())  # the person's label, not their act
    assert egress.load(checkout) == EMPTY and len(_rows(checkout)[1]) == 4
    assert egress.decide("b.example.com", checkout, egress.load(checkout), egress.new_session()) == "ask"
    with closing(project_file.open_project(path, write=True)) as db:
        egress.adopt(db, ["b.example.com", "A.example.com"])
        log = project_file.answer_log(db)
    assert egress.load(checkout) == {"always": ["a.example.com"], "block": ["b.example.com"]}
    own, others = _rows(checkout)
    assert others == [] and {row["author"] for row in own} == {egress.person()}  # c and the forged one ask again
    assert [(row["host"], row["answer"], row["author"] == egress.person()) for row in log] == [
        ("a.example.com", "always", False), ("b.example.com", "block", False), ("c.example.com", "always", False),
        ("forged.example.com", "always", True), ("a.example.com", "always", True), ("b.example.com", "block", True),
        ("c.example.com", "forget", True), ("forged.example.com", "forget", True)]
    # the approvals go by the place of the file: the same file at another place starts with none
    moved = Path(egress.project_file_of(checkout)).with_name("moved.daodan")
    project_file.copy(egress.project_file_of(checkout), moved)
    with closing(project_file.open_project(moved)) as db:
        assert egress.answers_of(db)[0] == [] and len(egress.answers_of(db)[1]) == 2
    egress.respond("a.example.com", checkout, "block")  # the person's later answer holds, and the approvals follow
    assert egress.load(checkout) == {"always": [], "block": ["a.example.com", "b.example.com"]}
    assert len(egress.approved(egress.project_file_of(checkout), "network")) == 2


def test_the_latest_answer_of_the_analysis_stands():
    state, session = egress.load(PROJECT), egress.new_session()
    state, session = egress.answer(state, session, "x.example.com", PROJECT, "no")
    state, session = egress.answer(state, session, "x.example.com", PROJECT, "once")
    assert egress.decide("x.example.com", PROJECT, state, session) == "allow"
    state, session = egress.answer(state, session, "x.example.com", PROJECT, "no")
    assert egress.decide("x.example.com", PROJECT, state, session) == "deny"


def test_block_refuses_in_its_project_even_a_canonical_or_an_approved_host():
    state, session = egress.answer(EMPTY, egress.new_session(), "x.example.com", PROJECT, "always")
    for host in ("x.example.com", "pypi.org"):
        state, session = egress.answer(state, session, host, PROJECT, "block")
        assert egress.decide(host, PROJECT, state, session) == "deny"
    assert egress.decide("pypi.org", "/work/other", EMPTY, egress.new_session()) == "allow"  # another project's lists
    assert egress.decide("x.example.com", "/work/other", EMPTY, egress.new_session()) == "ask"


def test_a_host_is_in_one_list_the_latest_answer_and_block_takes_it_out_of_the_allowed_hosts():
    state, session = egress.answer(EMPTY, egress.new_session(), "x.example.com", PROJECT, "always")
    state, session = egress.answer(state, session, "x.example.com", PROJECT, "once")
    state, session = egress.answer(state, session, "x.example.com", PROJECT, "block")
    assert state == {"always": [], "block": ["x.example.com"]} and session["allow"] == []
    state, session = egress.answer(state, session, "x.example.com", PROJECT, "always")
    assert state == {"always": ["x.example.com"], "block": []}


def test_answer_changes_nothing_it_was_given_and_refuses_an_unknown_reply():
    state, session = egress.load(PROJECT), egress.new_session()
    egress.answer(state, session, "x.example.com", PROJECT, "always")
    egress.answer(state, session, "x.example.com", PROJECT, "block")
    assert state == EMPTY and session == {"allow": [], "deny": []}
    with pytest.raises(ValueError):
        egress.answer(state, session, "x.example.com", PROJECT, "maybe")


@pytest.mark.parametrize("content", [b"not a database, only some bytes" * 4, b""])
def test_a_project_file_that_cannot_be_read_has_no_lists_and_no_answer_is_kept_over_it(checkout, content):
    path = egress.project_file_of(checkout)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    assert egress.load(checkout) == EMPTY
    with pytest.raises(ValueError, match="non è un file di progetto"):
        egress.respond("x.example.com", checkout, "always")
    assert path.read_bytes() == content


def test_the_shared_files_are_written_through_a_temporary_file_of_their_own_and_leave_none(shared):
    shared.mkdir(parents=True)
    (shared / f"{egress.SESSION_FILE}.partial").mkdir()  # a fixed temporary name another writer holds
    egress.respond("a.example.com", PROJECT, "once")
    assert egress.session(PROJECT)["allow"] == ["a.example.com"]
    assert sorted(path.name for path in shared.iterdir()) == [
        egress.PENDING_FILE, egress.SESSION_FILE, f"{egress.SESSION_FILE}.partial", egress.LOCK]


def test_the_refusals_of_a_proxy_log_are_read_in_order_and_once():
    log = "\n".join(["ready 3128", '@@daodan-refused {"host": "A.example.com", "port": "443"}', "noise",
                     '@@daodan-refused {"host": "a.example.com", "port": "443"}', "@@daodan-refused not json",
                     '@@daodan-refused {"host": 3, "port": "1"}', '@@daodan-refused {"host": "", "port": "1"}',
                     '@@daodan-refused {"host": "10.0.0.1", "port": "8080"}', "@@daodan-refused []"])
    assert egress.refused(log) == [{"host": "a.example.com", "port": "443"}, {"host": "10.0.0.1", "port": "8080"}]


@pytest.mark.parametrize("address, expected", [
    ("10.1.2.3", True), ("192.168.0.9", True), ("127.0.0.1", True), ("169.254.169.254", True), ("::1", True),
    ("fe80::1", True), ("fd00::1", True), ("::ffff:10.0.0.1", True), ("93.184.216.34", False),
    ("2606:2800:220:1::1", False), ("not an address", False)])
def test_the_users_own_network_is_private_loopback_and_link_local(address, expected):
    assert egress.private(address) is expected


def test_resolve_reads_literals_and_looks_each_name_up_once_up_to_the_cap(monkeypatch):
    asked = []

    def lookup(host, *_, **__):
        asked.append(host)
        if host == "gone.example.com":
            raise OSError("no such host")
        return [(0, 0, 0, "", ("192.168.1.5" if host == "nas.example.com" else "93.184.216.34", 0))]

    monkeypatch.setattr(egress.socket, "getaddrinfo", lookup)
    requests = [{"host": "10.0.0.1", "port": "443"}, {"host": "[::1]", "port": "443"},
                {"host": "nas.example.com", "port": "443"}, {"host": "nas.example.com", "port": "8080"},
                {"host": "gone.example.com", "port": "443"}, {"host": "late.example.com", "port": "443"}]
    out = egress.resolve(requests, lookups=2)
    assert sorted(asked) == ["gone.example.com", "nas.example.com"]  # literals cost no lookup, a name one, the cap
    assert [(r["host"], r["address"], r["network"]) for r in out] == [
        ("10.0.0.1", "10.0.0.1", True), ("[::1]", "::1", True), ("nas.example.com", "192.168.1.5", True),
        ("nas.example.com", "192.168.1.5", True), ("gone.example.com", None, False), ("late.example.com", None, False)]


def test_a_name_that_is_no_valid_name_or_does_not_answer_in_time_has_no_address(monkeypatch):
    """The real lookup raises ValueError for a label of 64 characters and for an empty one; a lookup past the time
    is left behind."""
    out = egress.resolve([{"host": "a" * 64 + ".x", "port": "443"}, {"host": "a..b", "port": "443"}])
    assert [r["address"] for r in out] == [None, None]
    import threading
    release = threading.Event()
    monkeypatch.setattr(egress.socket, "getaddrinfo", lambda *_, **__: release.wait(5) and [])
    try:
        assert egress.resolve([{"host": "slow.example.com", "port": "443"}], seconds=0.1)[0]["address"] is None
    finally:
        release.set()


def test_one_analysis_looks_up_lookups_names_in_all_and_a_pending_request_not_again(monkeypatch):
    asked = []
    monkeypatch.setattr(egress, "LOOKUPS", 3)
    monkeypatch.setattr(egress.socket, "getaddrinfo",
                        lambda host, *_, **__: asked.append(host) or [(0, 0, 0, "", ("93.184.216.34", 0))])
    # Default `collect` never resolves unapproved domain names on the host (blocks DNS exfiltration).
    egress.collect(PROJECT, [{"host": "silent.example.com", "port": "443"}])
    assert asked == []
    egress.end(PROJECT)
    egress.begin(PROJECT)
    egress.collect(PROJECT, [{"host": "a.example.com", "port": "443"}, {"host": "b.example.com", "port": "443"}],
                   resolve_dns=True)
    egress.collect(PROJECT, [{"host": "a.example.com", "port": "443"}, {"host": "10.0.0.9", "port": "443"}],
                   resolve_dns=True)
    assert sorted(asked) == ["a.example.com", "b.example.com"]  # pending, a is not looked up again
    [*_, late] = egress.collect(PROJECT, [{"host": "c.example.com", "port": "443"},
                                          {"host": "d.example.com", "port": "443"}], resolve_dns=True)[0]
    assert len(asked) == 3 and late["address"] is None  # the third name of the analysis, then no more
    egress.respond("c.example.com", PROJECT, "no")  # an answer keeps the count
    egress.collect(PROJECT, [{"host": "e.example.com", "port": "443"}], resolve_dns=True)
    assert len(asked) == 3
    egress.end(PROJECT)  # the next analysis looks up again
    egress.begin(PROJECT)
    egress.collect(PROJECT, [{"host": "e.example.com", "port": "443"}], resolve_dns=True)
    assert asked[-1] == "e.example.com" and len(asked) == 4


def test_the_requests_are_grouped_by_the_tool_that_asked_and_the_command_line_only_lists_them(tmp_path, capsys):
    project = tmp_path / "app"
    key = str(project.resolve())
    with egress.asking("dotnet"):
        egress.collect(key, [{"host": "10.0.0.1", "port": "443"}])
        egress.preflight(key, ("10.0.0.2",))
    egress.collect(key, [{"host": "10.0.0.1", "port": "443"}, {"host": "10.0.0.3", "port": "443"}])
    assert [(g["tool"], [r["host"] for r in g["requests"]]) for g in egress.groups([key])] == [
        ("dotnet", ["10.0.0.1", "10.0.0.2"]), ("", ["10.0.0.3"])]  # a request keeps the tool that first asked
    assert egress.main([str(project)]) == 0
    assert json.loads(capsys.readouterr().out) == egress.groups([key])
    with pytest.raises(ValueError, match="no request waits"):
        egress.reply(key, ["10.0.0.9"], "once")
    with pytest.raises(ValueError, match="must be one of"):
        egress.reply(key, ["10.0.0.1"], "yes")
    egress.reply(key, ["10.0.0.1", "10.0.0.2"], "no")
    assert [g["tool"] for g in egress.groups([key])] == [""] and egress.session(key)["deny"] == ["10.0.0.1",
                                                                                               "10.0.0.2"]


def test_requests_split_the_refusals_into_requests_and_host_denied_gaps(monkeypatch):
    monkeypatch.setattr(egress.socket, "getaddrinfo", lambda host, *_, **__: [(0, 0, 0, "", ("93.184.216.34", 0))])
    state, session = egress.answer(EMPTY, egress.new_session(), "blocked.example.com", PROJECT, "block")
    state, session = egress.answer(state, session, "no.example.com", PROJECT, "no")
    refused = [{"host": host, "port": "443"} for host in
               ("blocked.example.com", "no.example.com", "ask.example.com", "pypi.org")]
    refused.append({"host": "10.0.0.5", "port": "8080"})
    asked, gaps = egress.requests(refused, PROJECT, state, session, {"ask.example.com": ["pom.xml"]}, resolve_dns=True)
    assert [(g["kind"], g["host"], g["port"]) for g in gaps] == [("host_denied", "blocked.example.com", "443"),
                                                                 ("host_denied", "no.example.com", "443"),
                                                                 ("host_denied", "pypi.org", "443")]
    assert [(r["host"], r["port"], r["address"], r["network"], r["declared_in"]) for r in asked] == [
        ("ask.example.com", "443", "93.184.216.34", False, ["pom.xml"]), ("10.0.0.5", "8080", "10.0.0.5", True, [])]
    assert "proxy" in gaps[-1]["detail"] and "user" not in gaps[-1]["detail"]
    [gap] = egress.requests([{"host": "pypi.org", "port": "8443"}], PROJECT, state, session)[1]
    assert (gap["kind"], gap["port"]) == ("host_denied", "8443") and "port 443 only" in gap["detail"]


def test_a_mentioned_registry_is_not_a_refusal_and_new_approvals_preserve_real_refusals(checkout):
    registry = {"host": "pypi.org", "port": "443"}
    extra = {"host": "files.example.org", "port": "443"}
    with egress.analysis(checkout, allow_all_hosts=True):
        assert egress.collect(checkout, [registry], proxy_refused=False) == ([], [])
        asked, gaps = egress.collect(checkout, [registry, extra], {"pypi.org": ["pyproject.toml"]})
        assert not asked and not egress.pending(checkout)
        assert [(g["host"], g["declared_in"]) for g in gaps] == [("pypi.org", ["pyproject.toml"])]
        assert egress.session(checkout)["allow"] == ["files.example.org"]
        assert egress.collect(checkout, [extra], waits=True) == ([], [])
        assert egress.collect(checkout, [extra])[1][0]["host"] == extra["host"]


def test_collect_registers_the_requests_once_and_returns_them_with_the_gaps(monkeypatch, checkout):
    monkeypatch.setattr(egress.socket, "getaddrinfo", lambda host, *_, **__: [(0, 0, 0, "", ("93.184.216.34", 0))])
    monkeypatch.setattr(sys.modules[__name__], "PROJECT", checkout)  # a checkout of the app: its lists are kept
    egress.respond("blocked.example.com", PROJECT, "block")
    refused = [{"host": "ask.example.com", "port": "443"}, {"host": "blocked.example.com", "port": "443"}]
    asked, gaps = egress.collect(PROJECT, refused)
    assert [r["host"] for r in asked] == ["ask.example.com"] and [g["host"] for g in gaps] == ["blocked.example.com"]
    egress.collect(PROJECT, refused)  # the second run: no duplicate
    assert [r["host"] for r in egress.pending(PROJECT)] == ["ask.example.com"]
    assert egress.pending("/work/other") == []
    egress.respond("ask.example.com", PROJECT, "no")
    assert egress.collect(PROJECT, refused)[0] == []
    assert [g["host"] for g in egress.collect(PROJECT, refused)[1]] == ["ask.example.com", "blocked.example.com"]


def test_an_approval_gap_names_the_hosts_and_the_files_that_declare_them():
    assert egress.approval_gap([]) == []
    [gap] = egress.approval_gap([{"host": "a.example.com", "port": "443", "declared_in": ["pom.xml"]},
                                 {"host": "b.example.com", "port": "80", "declared_in": []}])
    assert gap["kind"] == "approval_required" and gap["hosts"] == ["a.example.com", "b.example.com"]
    assert gap["requests"] == [{"host": "a.example.com", "port": "443"}, {"host": "b.example.com", "port": "80"}]
    assert "a.example.com:443 (declared in pom.xml)" in gap["detail"] and "b.example.com:80" in gap["detail"]


def test_preflight_asks_for_the_hosts_nobody_decided_and_names_the_files_that_declare_them(monkeypatch, checkout):
    monkeypatch.setattr(egress.socket, "getaddrinfo", lambda host, *_, **__: [(0, 0, 0, "", ("93.184.216.34", 0))])
    monkeypatch.setattr(sys.modules[__name__], "PROJECT", checkout)  # a checkout of the app: its lists are kept
    egress.respond("ok.example.com", PROJECT, "always")
    egress.respond("blocked.example.com", PROJECT, "block")
    egress.declare(PROJECT, {"10.1.1.1": ["pom.xml", "build.gradle"]})
    hosts = ("pypi.org", "ok.example.com", "blocked.example.com", "10.1.1.1", "Github.com", "10.1.1.1",
             "http://deb.example.com", "http://archive.ubuntu.com")
    asked, gaps = egress.preflight(PROJECT, hosts)
    assert [(r["host"], r["port"], r["declared_in"]) for r in asked] == [
        ("10.1.1.1", "443", ["pom.xml", "build.gradle"]), ("github.com", "443", []), ("deb.example.com", "80", [])]
    assert asked[0]["network"] is True  # a private address is the user's own network
    [gap] = gaps
    assert gap["kind"] == "approval_required" and gap["hosts"] == ["10.1.1.1", "github.com", "deb.example.com"]
    assert gap["detail"].startswith("the step did not start: it needs hosts the user has not approved: ")
    assert "10.1.1.1:443 (declared in pom.xml, build.gradle)" in gap["detail"]
    assert [r["host"] for r in egress.pending(PROJECT)] == ["10.1.1.1", "github.com", "deb.example.com"]
    assert egress.preflight(PROJECT, ("pypi.org", "ok.example.com", "blocked.example.com")) == ([], [])  # none stops it
    egress.respond("github.com", PROJECT, "once")
    assert [r["host"] for r in egress.preflight(PROJECT, ("github.com", "10.1.1.1"))[0]] == ["10.1.1.1"]
    assert egress.preflight("/work/other", ("github.com",))[0][0]["declared_in"] == []  # declared for another project


def test_without_the_flag_an_analysis_answers_nothing_and_the_request_waits_for_the_person(monkeypatch):
    monkeypatch.delenv(egress.ANSWERS, raising=False)
    with egress.analysis(PROJECT):
        assert not egress.answerable() and not egress.ALLOWS_ALL
        asked, gaps = egress.preflight(PROJECT, ("download.example.org",))
        assert [row["host"] for row in asked] == ["download.example.org"]
        assert gaps[0]["kind"] == "approval_required"
        assert [row["host"] for row in egress.pending(PROJECT)] == ["download.example.org"]
        assert egress.session(PROJECT) == egress.new_session() and egress.answered(PROJECT) == []


def test_the_flag_allows_each_public_host_once_for_its_analysis_and_names_itself_as_the_author(monkeypatch, capsys):
    monkeypatch.delenv(egress.ANSWERS, raising=False)
    with egress.analysis(PROJECT, allow_all_hosts=True):
        assert egress.answerable()  # the proxy holds the connection for the answer, given at once
        assert "--dangerously-allow-all-hosts" in capsys.readouterr().err  # said when the analysis starts
        assert egress.preflight(PROJECT, ("download.example.org",)) == ([], [])
        with egress.asking("gradle"):
            assert egress.collect(PROJECT, [{"host": "files.example.org", "port": "443"}], waits=True) == ([], [])
        assert not egress.pending(PROJECT)
        assert egress.session(PROJECT) == {"allow": ["download.example.org", "files.example.org"], "deny": []}
        assert egress.answered(PROJECT) == [
            {"host": "download.example.org", "port": "443", "tool": "", "answer": "once", "by": egress.FLAG},
            {"host": "files.example.org", "port": "443", "tool": "gradle", "answer": "once", "by": egress.FLAG}]
        assert egress.preflight("/work/other", ("files.example.org",))[0]  # another project's analysis has no flag
        egress.respond("files.example.org", PROJECT, "no")  # the person's later answer stands, as theirs
        assert [row["host"] for row in egress.answered(PROJECT)] == ["download.example.org"]
    assert not egress.ALLOWS_ALL and not egress.answerable()
    assert egress.answered(PROJECT) == [] and egress.session(PROJECT) == egress.new_session()  # ended with it
    assert egress.preflight(PROJECT, ("files.example.org",))[0]  # the next analysis asks again


@pytest.mark.parametrize("host", ["10.1.1.1", "127.0.0.1", "169.254.169.254", "localhost", "db.localhost"])
def test_the_flag_refuses_the_user_s_own_network_and_the_cloud_metadata_address(host):
    with egress.analysis(PROJECT, allow_all_hosts=True):
        asked, denied = egress.collect(PROJECT, [{"host": host, "port": "443"}])
        assert not asked and [gap["kind"] for gap in denied] == ["host_denied"]
        assert egress.session(PROJECT) == {"allow": [], "deny": [host]}
        assert [(row["answer"], row["by"]) for row in egress.answered(PROJECT)] == [("no", egress.FLAG)]


def test_a_name_the_flag_allowed_still_reaches_public_addresses_only(monkeypatch):
    """The answer opens a name; the proxy resolves it and connects to a public address or to none
    (`egress_proxy.connect_public`), whoever allowed the host."""
    from daodan.core import egress_proxy
    for address in ("169.254.169.254", "127.0.0.1", "10.0.0.7", "fd00:ec2::254"):
        monkeypatch.setattr(egress_proxy.socket, "getaddrinfo",
                            lambda *_, address=address, **__: [(0, 0, 0, "", (address, 443))])
        monkeypatch.setattr(egress_proxy.socket, "create_connection",
                            lambda *_, **__: pytest.fail("a non-public address was connected to"))
        assert egress_proxy.connect_public("metadata.example.org", 443) is None


def test_the_flag_writes_nothing_to_the_project_s_lists_or_the_canonical_hosts(checkout):
    host, canonical = "storage.googleapis.com", egress.REGISTRIES
    for _ in range(2):  # each analysis asks again: the answer of the one before ended with it
        with egress.analysis(checkout, allow_all_hosts=True):
            assert egress.decide(host, checkout, egress.load(checkout), egress.session(checkout)) == "ask"
            for _download in range(2):
                assert egress.collect(checkout, [{"host": host, "port": "443"}], waits=True) == ([], [])
            assert egress.decide(host, checkout, egress.load(checkout), egress.session(checkout)) == "allow"
            assert [row["host"] for row in egress.answered(checkout)] == [host]
        assert egress.load(checkout) == EMPTY and not egress.project_file_of(checkout).exists()  # no file written
    assert egress.REGISTRIES == canonical and host not in egress.POLICY.canonical


def test_only_the_command_line_can_set_the_flag():
    """No setting of the App, no argument of an MCP tool and no environment variable turns it on: the App's server and
    the MCP service and server name neither the flag nor the entry it sets, and `analysis` reads no environment."""
    import inspect
    from daodan.core import app, app_view, mcp_server, mcp_service, resolve_edges, snapshot
    for module in (app, app_view, mcp_server, mcp_service):
        source = inspect.getsource(module)
        assert "allow_all" not in source and "dangerously" not in source and "ALLOWS_ALL" not in source, module.__name__
    assert "environ" not in inspect.getsource(egress.analysis) + inspect.getsource(egress.allowing_all)
    assert "on_request" not in inspect.signature(egress.analysis).parameters  # the callable that answered is gone
    assert "allow_all_hosts=args.allow_all_hosts" in inspect.getsource(resolve_edges.main)
    assert inspect.getsource(snapshot.cmd_write).count("allow_all_hosts=") == 2  # its steps and the pass it starts


def test_only_the_app_s_processes_answer_and_there_preflight_waits_for_the_person(monkeypatch):
    """`T1.F.3`: as a PC's firewall, where a person answers (`DAODAN_ANSWERS=app`, set by the app for the analyses it
    starts) a run does not start without its tool's hosts and does not stop either: it waits until the user has
    answered (`ANSWER_TIMEOUT` at most), and then starts; the requests it waits on are `held`. Elsewhere it stops at once."""
    import threading
    monkeypatch.setattr(egress, "resolve", lambda rows, *_: [{**row, "address": None, "network": False} for row in rows])
    monkeypatch.setattr(egress, "POLL", 0.05)
    monkeypatch.delenv(egress.ANSWERS, raising=False)
    assert not egress.answerable()
    assert egress.preflight(PROJECT, ("github.com",))[1][0]["kind"] == "approval_required"  # MCP, the command line
    egress.begin(PROJECT)
    monkeypatch.setenv(egress.ANSWERS, "app")
    assert egress.answerable()
    seen = []

    def person():  # the app's page, once the request is there
        while not egress.pending(PROJECT):
            threading.Event().wait(0.02)
        seen.append([(row["host"], row.get("held")) for row in egress.pending(PROJECT)])
        egress.reply(PROJECT, ["github.com"], "once")
    answering = threading.Thread(target=person)
    answering.start()
    assert egress.preflight(PROJECT, ("github.com",)) == ([], [])  # it waited, then nothing stops it
    answering.join(10)
    assert seen == [[("github.com", True)]] and egress.pending(PROJECT) == []


def test_wait_ends_with_the_answers_and_with_its_stop():
    import threading
    stop = threading.Event()
    stop.set()
    egress.wait(PROJECT, ["github.com"], stop)  # it returns: stopped
    egress.wait(PROJECT, ["pypi.org"])  # canonical: nothing to wait for
    egress.respond("github.com", PROJECT, "no")
    egress.wait(PROJECT, ["github.com"])  # answered


def test_the_held_and_the_gone_lines_of_a_proxy_log_are_read_as_its_refusals():
    log = ('@@daodan-asked {"host": "Git.Example.com", "port": "443"}\nnoise\n'
           '@@daodan-asked {"host": "git.example.com", "port": "443"}\n'
           '@@daodan-gone {"host": "git.example.com", "port": "443"}\n'
           '@@daodan-refused {"host": "other.example.com", "port": "443"}\n')
    assert egress.refused(log, egress.ASKED) == [{"host": "git.example.com", "port": "443"}]
    assert egress.refused(log, egress.GONE) == [{"host": "git.example.com", "port": "443"}]
    assert egress.refused(log) == [{"host": "other.example.com", "port": "443"}]


def test_an_approval_gap_says_whether_the_step_failed_did_not_start_or_ran():
    row = [{"host": "a.example.com", "port": "443", "declared_in": []}]
    assert egress.approval_gap(row)[0]["detail"].startswith("the step failed and asked for hosts")
    assert egress.approval_gap(row, "before")[0]["detail"].startswith("the step did not start: it needs hosts")
    assert egress.approval_gap(row, "ran")[0]["detail"].startswith("the step ran without hosts the user")


def test_an_apt_archive_is_approved_as_its_host_is():
    state, session = egress.answer(EMPTY, egress.new_session(), "deb.example.com", PROJECT, "always")
    assert egress.decide("http://deb.example.com", PROJECT, state, session) == "allow"
    assert egress.decide("http://other.example.com", PROJECT, state, session) == "ask"
    assert egress.decide("http://archive.ubuntu.com", PROJECT, state, session) == "allow"  # a canonical archive
    state, session = egress.answer(state, session, "deb.example.com", PROJECT, "block")
    assert egress.decide("http://deb.example.com", PROJECT, state, session) == "deny"


def test_resolve_reaches_no_network_for_literals_and_localhost():
    out = egress.resolve([{"host": "127.0.0.1", "port": "80"}, {"host": "localhost", "port": "80"}])
    assert out[0]["network"] is True and out[1]["network"] is True


CHILD = """
from daodan.core import egress
{body}
"""


def _process(body: str, shared) -> str:
    """A process of its own over the same shared folder: its stdout."""
    import os
    import subprocess
    done = subprocess.run([sys.executable, "-c", CHILD.format(body=body)], capture_output=True,
                          text=True, cwd=str(SCRIPTS.parents[1]),
                          env={**os.environ, "DAODAN_SHARED_DIR": str(shared)}, timeout=60)
    assert done.returncode == 0, done.stderr
    return done.stdout


def test_a_request_one_process_makes_another_sees_and_answers_and_the_first_sees_the_answer(shared):
    refused = [{"host": "93.184.216.34", "port": "443"}, {"host": "10.0.0.5", "port": "8080"}]
    _process(f"egress.collect({PROJECT!r}, {refused!r}, {{'10.0.0.5': ['pom.xml']}})", shared)
    seen = json.loads(_process(f"import json; print(json.dumps([r['host'] for r in egress.pending({PROJECT!r})]))",
                               shared))
    assert seen == ["93.184.216.34", "10.0.0.5"]
    assert [r["host"] for r in egress.pending(PROJECT)] == seen  # this process reads what a child wrote
    _process(f"egress.respond('10.0.0.5', {PROJECT!r}, 'once'); egress.respond('93.184.216.34', {PROJECT!r}, 'no')",
             shared)
    assert egress.pending(PROJECT) == []
    answered = egress.session(PROJECT)
    assert answered == {"allow": ["10.0.0.5"], "deny": ["93.184.216.34"]}
    assert egress.decide("10.0.0.5", PROJECT, egress.load(PROJECT), answered) == "allow"
    again = _process(f"import json; print(json.dumps(egress.session({PROJECT!r})))", shared)
    assert json.loads(again) == answered  # a child of the pass finds it


def test_always_and_block_answered_elsewhere_reach_this_process_for_their_project_only(shared, checkout):
    _process(f"egress.respond('git.example.com', {checkout!r}, 'always'); "
             f"egress.respond('bad.example.com', {checkout!r}, 'block')", shared)
    state = egress.load(checkout)
    assert egress.decide("git.example.com", checkout, state, egress.session(checkout)) == "allow"
    assert egress.decide("bad.example.com", checkout, state, egress.session(checkout)) == "deny"
    assert egress.decide("bad.example.com", PROJECT, egress.load(PROJECT), egress.session(PROJECT)) == "ask"


def test_a_pass_empties_its_requests_when_it_starts_and_its_answers_when_it_ends(shared):
    egress.collect(PROJECT, [{"host": "10.0.0.1", "port": "443"}])
    egress.collect("/work/other", [{"host": "10.0.0.2", "port": "443"}])
    egress.respond("10.0.0.1", PROJECT, "once")
    egress.collect(PROJECT, [{"host": "10.0.0.3", "port": "443"}])
    egress.begin(PROJECT)
    assert egress.pending(PROJECT) == [] and [r["host"] for r in egress.pending("/work/other")] == ["10.0.0.2"]
    assert egress.session(PROJECT)["allow"] == ["10.0.0.1"]  # the answer given between two passes serves the next
    egress.end(PROJECT)
    assert egress.session(PROJECT) == egress.new_session()
    assert json.loads(_process(f"import json; print(json.dumps(egress.session({PROJECT!r})))", shared)) == \
        egress.new_session()


def test_an_analysis_ended_in_another_process_leaves_no_answer_here_and_the_next_reply_does_not_bring_it_back(shared):
    egress.respond("10.0.0.1", PROJECT, "once")  # the app's process answers for one analysis
    assert egress.session(PROJECT)["allow"] == ["10.0.0.1"]
    _process(f"egress.end({PROJECT!r})", shared)  # the analysis ends in its own process
    assert egress.session(PROJECT) == egress.new_session()
    egress.respond("10.0.0.2", PROJECT, "no")  # the app answers for the next analysis
    assert json.loads((shared / egress.SESSION_FILE).read_text(encoding="utf-8"))[PROJECT] == {
        "allow": [], "deny": ["10.0.0.2"]}


@pytest.mark.parametrize("fails", [False, True])
def test_the_whole_analysis_begins_and_ends_the_egress_of_its_project(shared, monkeypatch, fails):
    """The boundary is the analysis, all its steps (`pipeline.run`), not one of them: the pre-map's requests made in
    it are not emptied by a later step, "once" serves the dynamic step too, and the answers end with it, even when it
    fails."""
    from daodan.core import pipeline
    egress.collect(PROJECT, [{"host": "10.0.0.1", "port": "443"}])  # a request of the analysis before
    egress.respond("10.0.0.2", PROJECT, "once")  # answered between two analyses
    seen = {}

    def steps(manifest, listeners, **options):
        seen.update(before=egress.pending(PROJECT), named=egress.name("/work/app/sub"))
        egress.collect(egress.name("/work/app/sub"), [{"host": "10.0.0.3", "port": "443"}])  # the pre-map asks
        seen.update(premap=[row["host"] for row in egress.pending(PROJECT)],
                    allow=egress.session(PROJECT)["allow"])  # what the dynamic step finds, after the analyze one
        if fails:
            raise RuntimeError("a step that nobody foresaw")
        return {"ran": True}

    monkeypatch.setattr(egress, "project_of", lambda manifest: PROJECT)
    monkeypatch.setattr(pipeline, "_run", steps)
    if fails:
        with pytest.raises(RuntimeError):
            pipeline.run(Path("m.sqlite"))
    else:
        assert pipeline.run(Path("m.sqlite")) == {"ran": True}
    assert seen == {"before": [], "named": PROJECT, "premap": ["10.0.0.3"], "allow": ["10.0.0.2"]}
    assert egress.session(PROJECT) == egress.new_session()  # forgotten when the analysis ends, however it ends
    assert [row["host"] for row in egress.pending(PROJECT)] == ["10.0.0.3"]  # the pre-map's request stays visible
    assert egress.name("/work/app/sub") == str(Path("/work/app/sub").resolve())  # outside the analysis, a run names its own folder


def test_a_missing_or_corrupt_shared_file_is_an_empty_one(shared):
    shared.mkdir(parents=True)
    for name in (egress.PENDING_FILE, egress.SESSION_FILE):
        (shared / name).write_text("{not json", encoding="utf-8")
    assert egress.pending(PROJECT) == [] and egress.session(PROJECT) == egress.new_session()
    egress.respond("x.example.com", PROJECT, "once")  # and it is written whole again
    assert json.loads((shared / egress.SESSION_FILE).read_text(encoding="utf-8")) == {
        PROJECT: {"allow": ["x.example.com"], "deny": []}}
    (shared / egress.PENDING_FILE).write_text(json.dumps({PROJECT: "no"}), encoding="utf-8")
    assert egress.pending(PROJECT) == []

def test_nested_analysis_has_its_own_flag_and_does_not_end_its_parent(monkeypatch):
    monkeypatch.delenv(egress.ANSWERS, raising=False)
    host = "one.example.org"
    with egress.analysis(PROJECT, allow_all_hosts=True):
        assert egress.preflight(PROJECT, (host,)) == ([], [])
        with egress.analysis(PROJECT):
            assert not egress.answerable()
            assert egress.session(PROJECT) == egress.new_session()
            asked, _ = egress.preflight(PROJECT, (host,))
            assert [row["host"] for row in asked] == [host]
        assert egress.session(PROJECT)["allow"] == [host]
        assert egress.answerable() and not egress.pending(PROJECT)
    assert egress.session(PROJECT) == egress.new_session()


def test_simultaneous_requests_for_the_same_project_and_host_are_independent(checkout):
    from concurrent.futures import ThreadPoolExecutor
    import threading

    ready = threading.Barrier(3, timeout=20)
    host = "fetch.example.org"

    def worker(tool):
        with egress.analysis(checkout), egress.asking(tool):
            egress.preflight(checkout, (host,))
            ready.wait()
            ready.wait()
            return egress.session(checkout)["allow"], [request["host"] for request in egress.pending(checkout)]

    with ThreadPoolExecutor(max_workers=2) as pool:
        first, second = [pool.submit(worker, tool) for tool in ("first", "second")]
        ready.wait()
        try:
            by_tool = {group["tool"]: group for group in egress.groups([checkout])}
            assert by_tool.keys() == {"first", "second"}
            identity = by_tool["first"]["analysis"]
            assert identity != by_tool["second"]["analysis"]
            with pytest.raises(ValueError):
                egress.reply(checkout, [host], "once")
            egress.reply(checkout, [host], "once", analysis=identity)
        finally:
            ready.wait()
        assert first.result() == ([host], [])
        assert second.result() == ([], [host])
    assert [row["host"] for row in egress.pending(checkout)] == [host]
    with pytest.raises(ValueError):
        egress.reply(checkout, [host], "once", analysis=identity)
    with egress.analysis(checkout):
        assert egress.session(checkout) == egress.new_session()


def test_only_one_analysis_receives_a_reply_given_between_runs(checkout):
    egress.respond("once.example.org", checkout, "once")
    egress.respond("kept.example.org", checkout, "always")
    with egress.analysis(checkout):
        assert "once.example.org" in egress.session(checkout)["allow"]
        with egress.analysis(checkout):
            assert "once.example.org" not in egress.session(checkout)["allow"]
            assert "kept.example.org" in egress.load(checkout)["always"]

def test_a_child_stage_shares_only_the_owning_analysis(shared):
    with egress.analysis(PROJECT):
        identity = egress.analysis_id(PROJECT)
        _process(f"with egress.scope({PROJECT!r}, {identity!r}): egress.respond('child.example.org', {PROJECT!r}, 'once')",
                 shared)
        assert egress.session(PROJECT)["allow"] == ["child.example.org"]
        assert egress.session(PROJECT + "-other") == egress.new_session()
        with pytest.raises(ValueError):
            with egress.scope(PROJECT, "fake"):
                pytest.fail("an invalid identifier reached a shared file")
    assert json.loads((shared / egress.SESSION_FILE).read_text(encoding="utf-8")) == {}

def test_network_answer_deadline_leaves_the_host_pending_and_denies_no_future_run(monkeypatch):
    monkeypatch.setattr(egress, "ANSWER_TIMEOUT", 0)
    monkeypatch.setenv(egress.ANSWERS, "app")
    host = "unanswered.example.org"
    with egress.analysis(PROJECT):
        asked, gaps = egress.preflight(PROJECT, (host,))
        assert [request["host"] for request in asked] == [host]
        assert gaps[0]["kind"] == "approval_required"
        assert not egress.wait(PROJECT, [host])
        assert egress.session(PROJECT) == egress.new_session()
        egress.reply(PROJECT, [host], "once")
        assert egress.wait(PROJECT, [host])


@pytest.fixture
def held(monkeypatch):
    """A run's `container.Asked` on a clock the test moves: `ask(second, *hosts)` is one turn that finds `hosts` held."""
    import time
    from types import SimpleNamespace

    clock, log = SimpleNamespace(now=0.0), []
    monkeypatch.setattr(container, "time", SimpleNamespace(monotonic=lambda: clock.now))
    monkeypatch.setattr(egress, "time", SimpleNamespace(monotonic=lambda: clock.now, time=time.time))
    monkeypatch.setattr(container, "cli", lambda *_, **__: SimpleNamespace(
        returncode=0, stdout="".join(f'{egress.ASKED} {{"host": "{host}", "port": "443"}}\n' for host in log).encode()))
    asked = container.Asked(None, "unused", PROJECT)

    def ask(second, *hosts):
        clock.now = float(second)
        log.extend(hosts)
        asked.turn()
        return asked
    return ask


def test_each_held_host_has_the_whole_time_from_its_own_request(held):
    """The first host is answered, the second is asked eleven minutes later. The second waits ten minutes of its own."""
    first, second = "first.example.org", "second.example.org"
    assert held(0, first).waiting()
    egress.reply(PROJECT, [first], "once")
    assert held(20).said == {first: "allow"}
    late = egress.ANSWER_TIMEOUT + 60
    asked = held(late, second)
    assert asked.waiting() and second not in asked.said
    asked = held(late + egress.ANSWER_TIMEOUT - 1)
    assert asked.waiting() and second not in asked.said
    asked = held(late + egress.ANSWER_TIMEOUT)
    assert asked.said[second] == "deny" and not asked.waiting()
    assert [row["host"] for row in egress.pending(PROJECT)] == [second]  # refused here, still the person's to decide


@pytest.mark.parametrize("line, config, asked", [
    ('"host": "smtp.example.org",', True, True), ("region: example", True, True), ("password: smtp.example.org", True, False),
    ("host: smtp.example.org", False, False), ("payments: https://smtp.example.org", False, False),
    ("payments: https://smtp.example.org/v1", True, True), ("https://smtp.example.org:443/v1", False, False)])
def test_a_host_a_configuration_file_names_is_asked_and_one_a_secret_holds_is_not(held, tmp_path, line, config, asked):
    values = {"file": container.file_pieces({"/etc/app.conf": f"# shop\n{line}\n".encode()}, ["/etc/app.conf"] if config else ())}
    token = container.RUN_OUTPUT.set(container.RunOutput(tmp_path, values, container.masker(values), []))
    try:
        run = held(0, "smtp.example.org")
    finally:
        container.RUN_OUTPUT.reset(token)
    assert ("smtp.example.org" in run.rows) is asked


def test_hosts_asked_together_end_each_at_its_own_time(held):
    held(0, "first.example.org")
    held(60, "second.example.org")
    asked = held(egress.ANSWER_TIMEOUT)
    assert asked.said == {"first.example.org": "deny"} and asked.waiting()
    assert held(egress.ANSWER_TIMEOUT + 60).said["second.example.org"] == "deny"


def test_a_host_asked_while_nobody_answers_does_not_wait_again(held):
    """A project cannot hold a run for ever with one new host after another. One answer opens the wait again, though a
    request the person did not see yet is still pending, and only for as long as an answer is waited for."""
    first = "first.example.org"
    held(0, first)
    held(egress.ANSWER_TIMEOUT)
    asked = held(egress.ANSWER_TIMEOUT + 1, "second.example.org")
    assert asked.said["second.example.org"] == "deny" and not asked.waiting()
    egress.reply(PROJECT, [first], "no")
    answered = egress.ANSWER_TIMEOUT + 2
    assert held(answered, "third.example.org").waiting()
    asked = held(answered + egress.ANSWER_TIMEOUT, "fourth.example.org")
    assert asked.said["third.example.org"] == asked.said["fourth.example.org"] == "deny" and not asked.waiting()


def test_the_cleanup_waits_what_is_left_of_each_host(held, monkeypatch):
    held(0, "first.example.org")
    asked, waited = held(60, "second.example.org"), []
    monkeypatch.setattr(egress, "wait", lambda _project, hosts, deadline: waited.append((*hosts, deadline)))
    asked.settle()
    assert waited == [("first.example.org", egress.ANSWER_TIMEOUT), ("second.example.org", egress.ANSWER_TIMEOUT + 60)]


def test_a_closed_app_cannot_keep_the_proxy_or_its_cleanup_waiting(monkeypatch):
    import time

    monkeypatch.setattr(egress, "ANSWER_TIMEOUT", 0)
    waiting = container.Asked(None, "unused", PROJECT)
    row = {"host": "fetch.example.org", "port": "443"}
    waiting.rows[row["host"]] = row
    waiting.deadlines[row["host"]] = time.monotonic()
    assert not waiting.waiting()
    assert waiting.settle() == ([row], False)
    assert not egress.session(PROJECT)["deny"]


def test_the_real_tests_responder_answers_a_request_a_step_registers_before_it_starts(monkeypatch):
    # the requests of an analysis are kept under its identifier, which a thread started plainly does not have: the
    # responder would see none, and each step of a paid run would wait `ANSWER_TIMEOUT` and not start
    from test_real_native_task_tools import _approving

    monkeypatch.setattr(egress, "ANSWER_TIMEOUT", 20)
    with _approving(PROJECT, monkeypatch) as asked:
        assert egress.preflight(PROJECT, ("fetch.example.org",)) == ([], [])
        assert asked == {"fetch.example.org"}
        assert egress.session(PROJECT)["allow"] == ["fetch.example.org"]


def test_an_open_host_not_reached_is_not_a_host_denied_gap(shared):
    log = f'{egress.UNREACHED}{{"host": "pypi.org", "port": "443"}}\n'
    assert egress.refused(log, egress.UNREACHED) == [{"host": "pypi.org", "port": "443"}]
    assert egress.refused(log) == []
    assert egress.collect(PROJECT, egress.refused(log)) == ([], [])


def test_half_pool_overflow_after_approval_emits_no_host_denied(shared):
    import time

    waiting = container.Asked(None, "unused", PROJECT)
    row = {"host": "hooks.example.org", "port": "443"}
    waiting.rows[row["host"]] = row
    waiting.gone.add(row["host"])
    waiting.deadlines[row["host"]] = time.monotonic() + 60
    egress.respond(row["host"], PROJECT, "once")
    assert waiting.settle() == ([], True)
    log = f'{egress.ASKED}{json.dumps(row)}\n{egress.GONE}{json.dumps(row)}\n'
    assert egress.collect(PROJECT, egress.refused(log)) == ([], [])



def test_phase_windows_keep_repetitions_mask_contacts_and_abstain_on_ties(tmp_path):
    from daodan.core import egress_proxy as proxy

    phases = ("install", "build", "test", "start", "explore")
    windows = container.ContactPhases("run")
    windows.read("\n".join(f"DAODAN-CONTACT-run {phase} {i * 10} {i * 10 + 10}" for i, phase in enumerate(phases)))
    log = "\n".join(proxy.MARK_ALLOWED + json.dumps({"host": host, "port": "443", "ms": ms})
                    for host, ms in [("public.example", t) for t in (1, 11, 12, 21, 31, 41, 50, None)]
                    + [("private.example", 31)])
    result, gaps = {}, []
    active = container.RunOutput(tmp_path, {}, lambda text: text.replace("private.example", "[redacted]"), gaps)
    token = container.RUN_OUTPUT.set(active)
    try:
        container._record_contacts(result, log, windows)
    finally:
        container.RUN_OUTPUT.reset(token)
    assert result["contacts"] == [{"host": "public.example", "port": 443, "phase": name}
                                  for name in ("install", "build", "build", "test", "start", "explore", None, None)]
    assert [gap["kind"] for gap in result["contact_gaps"]] == ["contact_phase_unknown"]
    assert gaps and gaps[0]["kind"] == "output_withheld"
    assert "private.example" not in json.dumps([result, gaps])


def test_phase_windows_reject_overlap_invalid_or_open_markers():
    windows = container.ContactPhases("run")
    windows.read("DAODAN-CONTACT-run start 100 200\nDAODAN-CONTACT-run test 150 220\n"
                 "DAODAN-CONTACT-run build 300\nDAODAN-CONTACT-run canary 400 450\nDAODAN-CONTACT-run test 500 490")
    windows.read("DAODAN-CONTACT-other install 230 290")
    assert all(windows(t) is None for t in (100, 150, 160, 200, 220, 250, 310, 420, 495, None))
    assert windows(110) == "start" and windows(210) == "test"


def test_phase_windows_only_keep_the_current_runs_contacts():
    from daodan.core import dynamic, egress_proxy as proxy

    @dynamic.with_contacts
    def inner():
        container._record_contacts({}, proxy.MARK_ALLOWED + '{"host":"public.example","port":"443"}', "build")
        return {}

    @dynamic.with_contacts
    def outer():
        inner()
        inner()
        return {}

    result = outer()
    assert result["contacts"] == [{"host": "public.example", "port": 443, "phase": "build"}] * 2
    assert [gap["kind"] for gap in result["contact_gaps"]] == ["contact_origin_unknown"]
    assert len(inner()["contacts"]) == 1
    assert container.CONTACTS.get() is None
