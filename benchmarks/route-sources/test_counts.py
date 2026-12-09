"""The counts of the route sources' measure, on rows written by hand (`counts.py`): pure, no snapshot, no container.

    modal run tests/modal_pytest.py --args "benchmarks/route-sources/test_counts.py -q"
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import apps  # noqa: E402
import counts  # noqa: E402


def schema(path: str) -> str | None:
    """A stand-in of `flows.path_schema` for these rows: `:id` and `<id>` are one hole."""
    parts = ["{}" if part.startswith(":") or part.startswith("<") else part for part in path.split("/")]
    return "/".join(parts)


def row(method, path, function, gap=None) -> dict:
    return {"method": method, "path": path, "symbol": None if gap else function, "function": function, **({"gap": gap} if gap else {})}


def test_compare_splits_routes_by_function_and_path():
    source = [row("GET", "/api/users/:id", "users.get"), row("POST", "/api/users", "users.create"),
              row("GET", "/plugins/x", "plugins.asset"), row("GET", "/z", None, gap="flask route GET /z: a lambda at a.py:3")]
    noir = [row("GET", "/api/users/<id>", "users.get"), row("POST", "/users", "users.create"), row("GET", "/health", "health")]
    found = counts.compare(source, noir, schema)
    assert found["source_bound"] == 3 and found["noir_bound"] == 3
    assert found["same_route_and_function"] == 1  # GET /api/users/{} on users.get: the hole is the same
    assert found["other_path"] == [["POST", "/api/users", "users.create"]]  # Noir lost the prefix
    assert found["only_source"] == [["GET", "/plugins/x", "plugins.asset"]]
    assert found["only_noir"] == [["GET", "/health", "health"]]
    assert found["source_gaps"] == {"a lambda": 1}


def test_a_method_bound_elsewhere_is_not_the_same_route():
    found = counts.compare([row("PUT", "/a", "f")], [row("GET", "/a", "f")], schema)
    assert found["only_source"] == [["PUT", "/a", "f"]] and found["only_noir"] == [["GET", "/a", "f"]]


def test_a_route_with_no_method_answers_any_method():
    found = counts.compare([row(None, "/a", "f"), row(None, "/b", "g")], [row("GET", "/a", "f"), row("POST", "/c", "g")], schema)
    assert found["same_route_and_function"] == 1 and found["other_path"] == [[None, "/b", "g"]]
    assert found["only_source"] == [] and found["only_noir"] == []


def test_sample_is_fixed_by_its_seed():
    compared = {"b": {"only_source": [["GET", f"/{n}", f"f{n}"] for n in range(30)]}, "a": {"only_source": [["GET", "/x", "g"]]}}
    first, second = counts.sample(compared, "only_source"), counts.sample(dict(reversed(compared.items())), "only_source")
    assert first == second and len(first) == counts.SAMPLE


def test_verdict_reads_one_condition_of_real_applications():
    compared = counts.compare([row("GET", "/a", "f"), row("GET", "/b", "g")], [row("GET", "/a", "f")], schema)
    results = {"ctfd": {"framework": "flask", "static": {"loaded": False}, "resolved": {"loaded": True, "compare": compared},
                        "dynamic": {"loaded": True, "compare": compared}},
               "redash": {"framework": "flask", "static": {"loaded": False}, "resolved": {"loaded": False}, "dynamic": {"loaded": False}},
               "flask-fixture": {"framework": "flask", "dynamic": {"loaded": True, "compare": compared}}}
    assert counts.verdict(results, "flask", apps.REAL, "resolved") == {
        "framework": "flask", "condition": "resolved", "applications": 2, "loaded": 1, "noir_bound": 1, "only_source": 1,
        "share": 1.0, "other_path": 0}
    assert counts.verdict(results, "flask", apps.REAL, "static")["loaded"] == 0


def test_every_real_application_has_a_pinned_commit():
    for name in apps.REAL:
        framework, repository, commit, licence, folder, values = apps.APPS[name]
        assert framework in (*apps.PYTHON, apps.EXPRESS, apps.HONO) and "/" in repository and len(commit) == 40 and licence
        assert all(isinstance(k, str) and isinstance(v, str) for k, v in values.items())
