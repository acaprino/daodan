"""The graph references of the real cases keep their shape, and the checker names a citation that does not hold."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import real_references  # noqa: E402


COMPLETE = ("auth0-go", "bank-of-anthos", "microblog", "next-subscriptions", "sveltekit-realworld")


def test_a_complete_case_is_one_folder_with_its_four_files_and_the_graph_keeps_its_shape():
    assert set(COMPLETE) <= set(real_references.cases())
    for case in real_references.cases():
        folder = real_references.FIXTURES / case
        source = json.loads((folder / "source.json").read_text(encoding="utf-8"))
        assert set(source) == {"repo", "commit", "licence", "why"} and len(source["commit"]) == 40, case
        system = json.loads((folder / "system.json").read_text(encoding="utf-8"))
        assert (system["case"], system["commit"]) == (case, source["commit"])
        assert (folder / "expected.json").is_file(), case
        assert real_references.shape(case) == [] and real_references.commands_shape(case) == []
        assert real_references.secrets_shape(case) == []


def test_a_place_that_is_not_in_the_checkout_is_named(tmp_path, monkeypatch):
    (tmp_path / "app").mkdir()
    (tmp_path / "app/main.go").write_text('package main\n\nfunc Home() {}\nrouter.GET("/home", Home)\n', encoding="utf-8")
    graph = {"schema": real_references.GRAPH_SCHEMA, "case": "x", "modules": [], "module_edges": [], "externals": [],
             "routes": [], "external_calls": [], "stores": {"db/t": {"writes": ["app/main.go::Gone"], "reads": []}},
             "config": [], "gaps": [], "entry_points": {"route": [
                 {"module": None, "method": "GET", "path": "/home", "handler": "app/main.go::Home", "at": "app/main.go:4"},
                 {"module": None, "method": "GET", "path": "/away", "handler": "app/missing.go::Home", "at": "app/main.go:4"},
                 {"module": None, "method": "GET", "path": "/home", "handler": "app/main.go::Home", "at": "app/main.go:9"}]}}
    monkeypatch.setattr(real_references, "_load", lambda case: graph)
    assert real_references.shape("x") == []
    assert real_references.cited("x", tmp_path) == [
        "x: app/main.go::Gone: Gone is not written in the file",
        "x: app/missing.go::Home: app/missing.go is not in the checkout",
        "x: app/main.go:9: no such line, or an empty one",
        "x: route /away: line app/main.go:4 does not hold /away"]


def test_a_command_names_what_is_wrong_and_a_line_that_does_not_hold_its_text(tmp_path, monkeypatch):
    (tmp_path / "package.json").write_text("\n".join(['{', '  "scripts": {', '    "test": "vitest run"', '  }', '}', '']),
                                           encoding="utf-8")
    declared = {"kind": "tests", "unit": "web", "root": ".", "argv": ["vitest", "run"], "runner": "vitest", "source": "project",
                "grade": "dichiarato", "declared_in": "package.json:3", "has": '"test": "vitest run"', "what": "The tests.",
                "in_daodan": "not measured"}
    proposed = {"kind": "starts", "unit": "web", "root": ".", "argv": ["vite"], "source": "proposal", "grade": "proposto",
                "rests_on": ["package.json:3"], "why": "No start script.", "what": "Starts it.", "in_daodan": "not measured"}
    for kind in ("deploys", "checks", "maintains"):
        assert real_references._command_problems({**declared, "kind": kind}, {"web"}, set()) == []
        assert real_references._command_problems({**proposed, "kind": kind}, {"web"}, set()) == [
            f"{kind} needs a declaration in the project"]
    wrong = [{**declared, "has": "jest"}, {**proposed, "grade": "dichiarato", "unit": "api"}, {**declared, "surface": "tv"},
             {**proposed, "rests_on": ["missing.json:1"]}]
    commands = {"schema": real_references.COMMANDS_SCHEMA, "case": "x", "commit": "c", "made": "d",
                "commands": [declared, proposed, *wrong, {**declared, "needs": {"env": [{"name": "TOKEN", "at": "package.json:1"}]}}],
                "environment": [{"name": "PORT", "secret": False, "required": False, "units": ["web"], "read_in": "package.json:3",
                                 "default_in": None, "what": "The port."}, {"name": "KEY", "secret": "yes"}],
                "logins": [{"interface": None, "unit": "web", "method": "form", "at": "package.json:2", "has": "scripts",
                            "account": {"from": "seed", "env": ["PORT"], "at": "package.json:3"}, "what": "Sign-in."},
                           {"unit": "web", "method": "password", "at": "package.json:2", "has": "absent"}],
                "gaps": [{"class": "no_debug", "what": "w"}]}
    monkeypatch.setattr(real_references, "_commands", lambda case: commands)
    monkeypatch.setattr(real_references, "_load", lambda case: {"modules": [{"name": "web", "root": "."}]})
    monkeypatch.setattr(real_references, "_system", lambda case: {"nodes": []})
    assert real_references.commands_shape("x") == [
        "x: command 3 (starts of api): source is ci, project, convention (dichiarato) or proposal (proposto)",
        "x: command 3 (starts of api): unit 'api' is a module of the graph, or null with whole_system",
        "x: command 4 (tests of web): surface is one of web, webview, desktop, tui, android, ios, windows",
        "x: variable KEY: one entry per name, with secret, required, a read_in (places, or null beside a set_in or a "
        "documented_in), a default_in (a place or null), its units among the modules and what",
        "x: command 6: needs the variable TOKEN, which environment does not list",
        "x: login 1: method one of form, external provider, token, basic, api key, certificate; account.from one of seed, "
        "fixture, registration, external, none, its env among the variables; at, has, what; unit and interface that exist",
        "x: gap 0: what, why and a class of reference-corpus.md, not 'no_debug'"]
    assert real_references.commands_cited("x", tmp_path) == [
        "x: missing.json:1: missing.json is not in the checkout",
        "x: command 2: «jest» is not within 3 lines of package.json:3",
        "x: login 1: «absent» is not within 3 lines of package.json:2"]


def test_a_unit_says_what_it_is_and_an_active_module_has_its_commands_or_says_why(monkeypatch):
    def mod(name, root, category, kind, runnable, surfaces=(), what="It.", manifest="pkg.json"):
        return {"name": name, "root": root, "manifest": f"{root}/{manifest}" if root != "." else manifest,
                "category": category, "kind": kind, "surfaces": list(surfaces), "runnable": runnable, "description": what}

    modules = [
        mod("api", "api", "module", "service", True),
        mod("shell", "shell", "module", "app", True, ["webview"]),
        mod("types", "types", "module", "library", False),
        mod("core", "core", "module", "library", False),
        mod("guide", "guide", "support", "docs", False),
        mod("tsconfig", "tsconfig", "support", "config", False),
        mod("root", ".", "support", "workspace", False),
        mod("bench", "bench", "support", "benchmark", False),
        mod("demo", "demo", "support", "example", False),
        mod("api.tests", "tests", "support", "test", False),
        mod("dev", "dev", "support", "tooling", False),
        mod("rules", "rules", "module", "plugin", False),
        # Invalid modules that strict canonical shape must reject:
        mod("docs", "docs", "support", "docs", True),                  # support unit cannot be runnable
        mod("cfg", "cfg", "support", None, False),                     # missing kind
        mod("tool", "tool", "module", "cli", False),                   # cli must be runnable
        mod(None, "scripts", "support", "config", False, what=""),     # missing description
        {"name": "old", "root": "old", "manifest": "old/pkg.json", "type": "web", "runnable": True, "description": "Legacy."},
    ]
    graph = {"schema": real_references.GRAPH_SCHEMA, "case": "x", "modules": modules,
             **{field: [] for field in real_references.GRAPH_FIELDS - {"schema", "case", "modules", "entry_points", "stores"}},
             "entry_points": {}, "stores": {}}
    monkeypatch.setattr(real_references, "_load", lambda case: graph)
    problems = real_references.shape("x")
    bad_names = sorted({p.split(": module ", 1)[1].split(":", 1)[0] for p in problems if ": module " in p})
    assert bad_names == ["cfg", "docs", "old", "scripts", "tool"]
    command = {"root": ".", "argv": ["make"], "source": "project", "grade": "dichiarato", "declared_in": "Makefile:1",
               "has": "all:", "what": "It.", "in_daodan": "not measured"}
    commands = {"schema": real_references.COMMANDS_SCHEMA, "case": "x", "commit": "c", "made": "d", "environment": [],
                "logins": [], "gaps": [{"class": "no_tests", "unit": "api", "what": "w", "why": "y"},
                                       {"class": "no_tests", "unit": None, "what": "w", "why": "y"},
                                       {"class": "not_established", "unit": "core", "what": "w", "why": "y"}],
                "commands": [{**command, "kind": "starts", "unit": "api"}, {**command, "kind": "prepares", "unit": "types"},
                             {**command, "kind": "tests", "unit": "api.tests", "runner": "xunit", "targets": ["shell"]},
                             {**command, "kind": "builds", "unit": None, "whole_system": True},
                             {**command, "kind": "debug", "unit": "guide"},
                             {**command, "kind": "checks", "unit": "types"}, {**command, "kind": "maintains", "unit": "rules"}]}
    graph["modules"] = modules[:12]  # the units whose tags hold
    monkeypatch.setattr(real_references, "_commands", lambda case: commands)
    monkeypatch.setattr(real_references, "_system", lambda case: {"nodes": []})
    # api starts and says why it has no tests; shell is tested through the test unit's targets; core says why it has no
    # command; the support units need none; a prepare, a debug, a check, upkeep or a command of the whole system is no module's own
    assert real_references.commands_shape("x") == [
        "x: module shell: it runs, with no starts command and no gap of its own that says why",
        *(f"x: module {name}: no command builds or tests it, and no gap of its own that says why" for name in ("rules", "types"))]


def test_registry_excludes_platform_and_release_only_vars_and_formats_read_in_lists(monkeypatch):
    commands = {
        "schema": real_references.COMMANDS_SCHEMA, "case": "x", "commit": "c", "made": "d",
        "commands": [{"kind": kind, "unit": "web", "argv": [kind], "source": "project", "declared_in": "Makefile:1"}
                     for kind in ("checks", "maintains", "maintains")], "logins": [], "gaps": [],
        "environment": [
            {"name": "CROWDIN_TOKEN", "secret": True, "required": True, "units": [], "used_for": ["checks", "maintains"],
             "read_in": "sync.sh:2", "default_in": None, "set_in": [], "what": "Exchanges the translations."},
            {"name": "TARGETARCH", "secret": False, "required": True, "units": [], "used_for": ["builds"],
             "read_in": "Dockerfile:2", "default_in": None, "set_in": [], "what": "BuildKit arch."},
            {"name": "GITHUB_TOKEN", "secret": True, "required": True, "units": [], "used_for": ["release"],
             "read_in": ".github/workflows/rel.yml:9", "default_in": None, "set_in": [{"where": "ci", "at": ".github/workflows/rel.yml:9", "how": "secret"}], "what": "CI token."},
            {"name": "NPM_PUBLISH_KEY", "secret": True, "required": True, "units": [], "used_for": ["release"],
             "read_in": ".github/workflows/rel.yml:12", "default_in": None, "set_in": [], "what": "Release key."},
            {"name": "API_KEY", "secret": True, "required": True, "units": [], "used_for": ["starts"],
             "read_in": ["a.py:1", "b.py:2"], "default_in": None,
             "set_in": [{"where": "test", "at": "test_a.py:3", "how": "literal"}], "what": "Runtime key: a test gives itself one, a person must still give theirs."},
        ],
    }
    monkeypatch.setattr(real_references, "cases", lambda: ["x"])
    monkeypatch.setattr(real_references, "_commands", lambda case: commands)
    text = real_references.registry()
    assert "| x | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 5 | 4 | 1 | 0 | 0 |" in text
    assert "| x | web | Checks | project | `checks` | `Makefile:1` |" in text
    assert "| x | web | Maintains | project | `maintains` | `Makefile:1` |" in text
    assert "`a.py:1`, `b.py:2`" in text and "`['a.py:1'" not in text


def test_main_registry_prints_or_writes_to_requested_path(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(real_references, "registry", lambda: "# Register\n")
    assert real_references.main(["registry"]) == 0
    assert capsys.readouterr().out == "# Register\n\n"

    out = tmp_path / "out/COMMANDS.md"
    assert real_references.main(["registry", str(out)]) == 0
    assert out.read_text(encoding="utf-8") == "# Register\n"
    assert str(out) in capsys.readouterr().out

    assert real_references.main(["registry", str(out), "extra"]) == 2
    assert "usage:" in capsys.readouterr().err


def test_unit_lookup_flags_cross_name_root_collisions_while_preserving_exact_unit_keys():
    # Cross-collision: unnamed module at root 'api' vs named module 'api' at 'services/api' -> bare 'api' is ambiguous.
    mods = [
        {"name": None, "root": "api", "tool": "npm"},
        {"name": "api", "root": "services/api", "tool": "go"},
    ]
    _, ref_to_key, _, ambiguous = real_references._unit_lookup(mods)
    assert "api" in ambiguous and real_references._lookup_ref("api", ref_to_key) is None
    assert real_references._lookup_ref("api@npm", ref_to_key) == "api@npm"
    assert real_references._lookup_ref("api@services/api", ref_to_key) == "api@services/api"

    # Ambiguous name 'api' + third module with unique root 'api' -> bare 'api' must NOT resolve to the third module.
    three = [
        {"name": "api", "root": "a", "tool": "go"},
        {"name": "api", "root": "b", "tool": "go"},
        {"name": "web", "root": "api", "tool": "npm"},
    ]
    _, ref3, _, amb3 = real_references._unit_lookup(three)
    assert "api" in amb3 and real_references._lookup_ref("api", ref3) is None
    assert real_references._is_ambiguous("api/", amb3)

    # Exact unit_key takes precedence over root alias (transmission / bootzooka pattern).
    trans = [
        {"name": "transmission", "root": "libtransmission", "tool": "cmake"},
        {"name": "libtransmission", "root": ".", "tool": "xcode"},
    ]
    _, ref_t, _, amb_t = real_references._unit_lookup(trans)
    assert "libtransmission" not in amb_t
    assert real_references._lookup_ref("libtransmission", ref_t) == "libtransmission"


def test_a_variable_no_line_reads_says_so_and_where_it_is_set_or_documented():
    given = {"where": "test", "at": "a_test.go:3", "how": "literal"}
    for variable, accepted in (({"read_in": "a.py:1"}, True), ({"read_in": ["a.py:1", "b.py:2"]}, True),
                               ({"read_in": None, "set_in": [given]}, True), ({"read_in": None, "documented_in": ["README.md:4"]}, True),
                               ({"read_in": None, "set_in": []}, False), ({"read_in": None}, False),
                               ({"read_in": [], "set_in": [given]}, False), ({"set_in": [given]}, False)):
        assert real_references._read_or_given(variable) is accepted, variable


def test_the_secrets_register_names_a_place_and_a_key_and_never_the_value(tmp_path, monkeypatch):
    (tmp_path / ".env").write_text("PORT=8080\nDB_PASSWORD=correct-horse-battery\nMODE=dev\n", encoding="utf-8")
    secret = {"at": ".env:2", "key": "DB_PASSWORD", "label": "chosen_secret", "carrier": "env file", "variable": "DB_PASSWORD",
              "what": "Password of the database."}
    register = {"schema": real_references.SECRETS_SCHEMA, "case": "x", "commit": "c", "made": "d", "gaps": [{"what": "w"}],
                "secrets": [secret, secret, {**secret, "at": ".env:3", "carrier": "vault", "variable": "MODE"},
                            {**secret, "at": ".env:1"}, {**secret, "at": "gone.env:1"}]}
    monkeypatch.setattr(real_references, "_secrets", lambda case: register)
    monkeypatch.setattr(real_references, "_commands", lambda case: {"environment": [{"name": "DB_PASSWORD"}]})
    assert real_references.secrets_shape("x") == [
        "x: secret 1: .env:2 DB_PASSWORD is written twice",
        "x: secret 2: at (a path or a path:line), key, a label of provider_token, chosen_secret, placeholder, not_secret, "
        "a carrier of ci, compose, dockerfile, deployment, template, env file, script, docs, config, code, test, "
        "variable (a name or null) and what",
        "x: secret 2: the variable MODE is not in the environment of commands.json",
        "x: secrets gap 0: what and why"]
    assert real_references.secrets_cited("x", tmp_path) == [
        "x: secret 2: line .env:3 does not hold DB_PASSWORD",
        "x: secret 3: line .env:1 does not hold DB_PASSWORD",
        "x: secret 4: gone.env:1: gone.env is not in the checkout"]
    register["secrets"] = [{**secret, "what": "It is correct-horse-battery."}]
    assert real_references.secrets_cited("x", tmp_path) == ["x: secret 0: the value at .env:2 is written in the register"]
    # A stand-in that repeats its key, a variable or the name of its file is no pasted value; the same text in a sentence with more is.
    (tmp_path / "google0123456789.html").write_text("verification: google0123456789.html\n", encoding="utf-8")
    (tmp_path / "test.exs").write_text('fastly_docs_key: "fastly_docs_key"\n', encoding="utf-8")
    register["secrets"] = [{**secret, "at": "google0123456789.html:1", "key": "verification", "label": "not_secret", "variable": None},
                           {**secret, "at": "test.exs:1", "key": "fastly_docs_key", "label": "placeholder", "variable": None}]
    assert real_references.secrets_cited("x", tmp_path) == []
    register["gaps"] = [{"what": "w", "why": "It holds google0123456789.html."}]
    assert real_references.secrets_cited("x", tmp_path) == ["x: secret 0: the value at google0123456789.html:1 is written in the register"]
    assert real_references.in_pact(secret) and real_references.in_pact({"label": "provider_token", "carrier": "code"})
    assert not real_references.in_pact({**secret, "carrier": "code"}) and not real_references.in_pact({**secret, "label": "placeholder"})
