"""The same version request has different semantics in a manifest, an installed inventory or a toolchain."""
import pytest

from daodan.core import versions


@pytest.mark.parametrize("ecosystem, spec, yes, no", [
    ("npm", "^20.1.0", "20.1.7", "21.0.0"), ("npm", "~20.1", "20.1.7", "20.2.0"),
    ("npm", "20.1.x", "20.1.7", "20.1.8-rc.1"), ("npm", "v20.1.7", "20.1.7", "20.1.8"),
    ("npm", "19 - 20.1", "20.1.7", "20.2.0"), ("npm", "19 || >=20.1.5 <20.1.8", "20.1.7", "20.1.8"),
    ("npm", ">=20.1.7-rc.1 <20.1.7", "20.1.7-rc.2", "20.1.7"),
    ("node", "^0.2.0", "0.2.5", "0.3.0"), ("bun", "1.1", "1.1.3", "1.2.0"),
    ("pypi", ">=20.1,!=20.1.7,<21", "20.1.8", "20.1.7"),
    ("pypi", "~=20.1.4", "20.1.7", "20.2"), ("pypi", "==1!2.3.*", "1!2.3.4", "2.3.4"),
    ("pypi", "==1.0rc1", "1.0rc1", "1.0"), ("pypi", "20.1", "20.1.0", "20.1.7"),
    ("python", "3.12", "3.12.7", "3.13"), ("python", "^3.9", "3.13.4", "4.0"),
    ("python", "~3.12", "3.12.7", "3.13.0"), ("python", ">=3.9 <3.11 || ^3.13", "3.14", "3.12"),
    ("crates", "20.1.7", "20.3.0", "21.0.0"), ("crates", "=20.1.7", "20.1.7", "20.1.8"),
    ("crates", ">=1.2, <2", "1.3.4", "2.0.0"), ("crates", "0.2", "0.2.1", "0.3.0"),
])
def test_native_version_semantics(ecosystem, spec, yes, no):
    assert versions.admits(ecosystem, spec, yes) is True
    assert versions.admits(ecosystem, spec, no) is False


@pytest.mark.parametrize("stated, spelling", [
    (">=4, <8", "<8,>=4"), ("(>=1.0.1,<2.0.0)", "<2.0.0,>=1.0.1"), ("(==0.9)", "==0.9"),
    ("^8.1", "^8.1"), ("*", "*"), ("(>=1.0.1", "(>=1.0.1"), ("@ https://example.org/lib.zip", "@ https://example.org/lib.zip"),
])
def test_a_python_constraint_has_one_spelling_with_or_without_the_parentheses_of_pep_508(stated, spelling):
    assert versions.library_request("pypi", stated) == spelling
    assert versions.library_request("npm", stated) == stated


@pytest.mark.parametrize("ecosystem, spec", [
    ("npm", "latest"), ("npm", "workspace:*"), ("npm", "file:../folder"),
    ("crates", "1 || 2"), ("pypi", "git+https://example.org/lib"), ("npm", "9" * 800),
    ("python", "unknown"), ("pypi", ""), ("npm", None), ("unknown", "1"),
])
def test_unknown_does_not_mean_safe_or_incompatible(ecosystem, spec):
    assert versions.admits(ecosystem, spec, "20.1.7") is None


@pytest.mark.parametrize("a, b, expected", [
    ("^1", ">=1.6 <2", True), ("^1 || ^3", "3.1.0", True), ("<2", ">=2", False),
    ("^2", "2.1.0-beta.1", False), ("^2", "latest", False), ("file:../folder", "*", False)])
def test_npm_override_range_is_checked_against_the_original_request(a, b, expected):
    assert versions.npm_ranges_overlap(a, b) is expected
    assert versions.npm_ranges_overlap(b, a) is expected


@pytest.mark.parametrize("request_, expected", [
    ("^1.2", True), ("", True), ("^2", False),
    ("npm:@shop/paint@^1.2", True), ("NPM:paint", True), ("npm:@shop/paint", True), ("npm:@shop/paint@^2", False),
    ("github:shop/paint#semver:^1.2", True), ("github:shop/paint#semver:^2", False),
    ("latest", True), ("file:../paint", True),  # nothing to compare: npm accepts the key
])
def test_npm_override_key_reads_the_version_a_request_carries(request_, expected):
    assert versions.npm_override_covers("1", request_) is expected


@pytest.mark.parametrize("spec, tag, expected", [
    ("^2", None, True), ("^3", None, False), ("latest", None, None), ("latest", "latest", True),
])
def test_only_the_observed_installation_can_confirm_a_tag(spec, tag, expected):
    request = {"ecosystem": "npm", "name": "chosen", "package_name": "real", "version": spec,
               "path": "web/package.json"}
    selection = {"ecosystem": "npm", "name": "real", "alias": "chosen", "version": "2.1.0", "tag": tag,
                 "path": "web/package.json", "direct": True}
    assert versions.library_key(request) == versions.library_key(selection)
    assert versions.library_match(request, selection) is expected
    assert versions.library_match(request, {**selection, "path": "other/package.json"}) is False


@pytest.mark.parametrize("spec,tag", [("^2", None), ("latest", "latest"), (None, None)])
def test_an_explicit_npm_alias_requires_the_selected_registry_name(spec, tag):
    request = {"ecosystem": "npm", "name": "pretty", "package_name": "@scope/real", "version": spec}
    raw = {"name": "@scope/real", "version": "2.1.0", "tag": tag}
    for selected in (raw, {**raw, "ecosystem": "npm", "alias": "pretty"}):
        assert versions.library_match(request, selected) is True
        assert versions.library_match(request, {**selected, "name": "another"}) is False
    assert versions.library_match(request, {**raw, "ecosystem": "npm", "alias": "other"}) is False


def test_removing_an_alias_changes_the_identity_even_at_the_same_npm_location():
    request = {"ecosystem": "npm", "name": "pretty", "version": "^2"}
    pin = {"name": "real", "version": "2.1.0", "location": "node_modules/pretty"}
    projected = {**pin, "ecosystem": "npm", "alias": "pretty"}
    assert versions.library_key(request) != versions.library_key(projected)
    assert versions.library_match(request, pin) is False
    assert versions.library_match(request, projected) is False


@pytest.mark.parametrize("eco,spec,lo,hi,inclusive,overlap", [
    ("npm", "^20.1.0", "20.1.7", "20.1.8", False, True),
    ("npm", "20.1.8", "20.1.7", "20.1.8", False, False),
    ("npm", "20.1.8", "20.1.7", "20.1.8", True, True),
    ("npm", ">20.1.6 <20.1.8", None, "20.1.8", False, True),
    ("npm", ">1.0.0 <1.0.1-beta", None, None, False, True),
    ("npm", ">1.0.0 <1.0.1-beta", "1.0.0", "1.0.1", False, True),
    ("npm", "18 || 21", "19.0.0", "21.0.0", False, False),
    ("pypi", ">=20,!=20.1.7", "20.1.7", "20.1.7", True, False),
    ("pypi", "~=20.1", "20.1.7", "21", False, True),
    ("python", "^3.16", "3.12", None, False, True),
    ("crates", "=20.1.8", None, "20.1.7", True, False),
])
def test_intersections(eco, spec, lo, hi, inclusive, overlap):
    start = versions.parse_version(eco, lo) if lo else None
    end = versions.parse_version(eco, hi) if hi else None
    assert versions.requirement(eco, spec).intersects(start, end, inclusive=inclusive) is overlap


@pytest.mark.parametrize("tool,pin,stated,decision", [
    ("node", "24", ">=20", "keep"), ("pnpm", "8", ">=9", "conflict"),
    ("node", "20", ">=20.1.7", "resolve"), ("node", "20.1.7", "20.x", "keep"),
    ("node", "20", "^20", "keep"), ("node", "20", "20.x", "keep"), ("node", "20", ">=20.0.0 <21.0.0-0", "keep"),
    ("python", "3.12", "~=3.10", "keep"), ("python", "3.12", "<3.12", "conflict"),
    ("python", "3.12", ">=3.12.7", "resolve"), ("python", "3.13.4", "!=3.13.4", "conflict"),
])
def test_installation_combines_pins_and_constraints(tool, pin, stated, decision):
    assert versions.constrain_tool(tool, pin, stated) == decision


def test_python_interpreter_bounds_are_not_based_on_a_list_of_sampled_versions():
    assert versions.python_at_least(">=3.16.4,<3.16.8", (3, 12)) is True
    assert versions.python_at_least("<3.12", (3, 12)) is False
    assert versions.python_at_least("stable", (3, 12)) is None
    assert versions.python_series("3.13.0-rc1") is None
    assert versions.python_series("3.11-slim") == "3.11"


@pytest.mark.parametrize("spec, expected", [
    ("20.x", "range"), ("20.1.x", "range"), ("20.1", "pin"), ("v20.1.7", "pin"),
    (">=20", "range"), ("21-ea", "pin"), ("v20.1.0-rc.2+ci", "pin"), ("x", "range"),
    ("20 && echo", "range"), ("lts/*", "name"), ("latest", "name"), ("lts/hydrogen", "name")])
def test_one_tool_request_classification_for_installation_and_indexing(spec, expected):
    assert versions.tool_request(spec) == expected


def test_tag_uses_only_this_packages_observation_and_keeps_build_identity():
    tags = {"latest": "20.1.7", "beta": "v21.0.0-beta.2"}
    assert versions.admits("npm", "latest", "v20.1.7", dist_tags=tags) is True
    assert versions.admits("npm", "latest", "20.1.8", dist_tags=tags) is False
    assert versions.admits("npm", "beta", "21.0.0-beta.2", dist_tags=tags) is True
    assert versions.admits("npm", "latest", "20.1.7+other", dist_tags=tags) is False
    assert versions.admits("npm", "next", "20.1.7", dist_tags=tags) is None
    assert versions.admits("npm", "latest", "20.1.7", dist_tags={"latest": "broken"}) is None
    assert versions.admits("npm", "latest", "20.1.7") is None
    assert versions.admits("pypi", "latest", "20.1.7", dist_tags=tags) is None


def test_one_release_identity_and_numeric_support_cycles():
    assert versions.release_key("pypi", "1.2") == versions.release_key("pypi", "1.2.0")
    assert versions.release_key("crates", "1.2.0+build") != versions.release_key("crates", "1.2.0")
    assert versions.in_cycle("node", "v20.1.7", "20.1")
    assert not versions.in_cycle("npm", "20.10.0", "20.1")
    assert not versions.in_cycle("pypi", "1!20.1.7", "20.1")
    assert versions.numeric_release("go1.23.1") > versions.numeric_release("1.23")
    assert versions.numeric_release("3.30.0") > versions.numeric_release("3.9.9")
    assert not versions.numeric_release("latest")


@pytest.mark.parametrize("request_text, expected", [
    ("6 || 7", None), ("7 || 6", None), ("8.x", 8), (">=6 <7", 6), ("<=7", None),
    (">=6.0.0 <7.0.0-rc.2", None), (">1.0.0 <1.0.1-beta", 1),
    ("6.1 || ~6.3", 6), ("^9", 9), ("*", None), (">6", None), ("latest", None)])
def test_major_is_inferred_only_if_unambiguous(request_text, expected):
    assert versions.npm_major(request_text) == expected
    assert versions.npm_major(request_text, locked="8.1.2") == 8


@pytest.mark.parametrize("release, major", [("1.8", 8), ("21-ea", 21), ("21.0.2+13", 21), ("latest", None)])
def test_jdk_series(release, major):
    assert versions.jdk_major(release) == major


def test_cargo_requirement_preserves_prerelease_x_and_rejects_v_prefix_per_term():
    assert versions._cargo("1.2.3-alpha.x") == "^1.2.3-alpha.x"
    assert versions.admits("crates", "1.2.3-alpha.x", "1.3.0") is True
    assert versions.admits("crates", "1.2.3-alpha.x", "2.0.0") is False
    assert versions._cargo("1.2.x") == "1.2.x"
    assert versions.admits("crates", ">=1.0, <v2.0", "1.5.0") is None


@pytest.mark.parametrize("spec, expected", [
    ("py313", (3, 13)), ("3.11", (3, 11)), ("cpython-3.11", (3, 11)),
    ("pypy-3.10", (3, 10)), ("python3.12", (3, 12)), ("cpython3.12-64", (3, 12)),
    ("py3", None), ("-3.11", None), ("/usr/bin/python3.11", None), ("", None),
])
def test_python_minor_parses_implementation_and_version_specs(spec, expected):
    assert versions.python_minor(spec) == expected


@pytest.mark.security_integration
def test_offline_constraints_against_npm_on_modal():
    """Compare partial bounds, prereleases and unions with the semver in the pinned npm."""
    import itertools
    import json
    from pathlib import Path
    import shutil
    import subprocess

    if not shutil.which("node"):
        pytest.skip("needs Node")
    semver = Path(shutil.which("node")).resolve().parents[1] / "lib/node_modules/npm/node_modules/semver"
    if not semver.is_dir():
        pytest.skip("needs npm's own semver")
    labels = ("0", "0.0", "0.0.0", "0.0.1", "0.1", "0.1.1", "1", "1.x", "1.2.*", "1.0", "1.0.0", "1.0.0-alpha",
              "1.2", "1.2.3", "1.2.3-pre", "1.2.3-pre.1", "1.2.3+build", "1.2.3-pre.2+build", "1.3.0-beta.1",
              "2.0.0-beta.2", "2", "*", "x", "v1.2.3", "2.x", "2.3.x")
    specs = [op + v for op in ("", "^", "~", "<", ">", "<=", ">=", "=") for v in labels]
    specs += [a + " - " + b for a in labels for b in ("1", "1.2", "2.x", "2.0.0", "2.0.0-beta.2")]
    specs += [a + " " + b for a in (">=0.0.0", ">0.0.0", ">=1", ">=1.2.3-beta", ">=1.2.3", ">=1.2.3-0",
                                    ">=1.2.3-0 <1.2.3 ||")
              for b in ("<1", "<1.2", "<2", "<=2.0.0", "2.x", "^2", "~2.1", ">3")]
    releases = [f"{a}.{b}.{c}{suffix}" for a, b, c in itertools.product(range(4), range(4), (0, 1, 3, 4))
                for suffix in ("", "-alpha", "-pre.1", "-pre.3", "-rc.3", "+build")]
    js = """const s=require(process.argv[1]), [specs,rels]=JSON.parse(require('fs').readFileSync(0,'utf-8'));
            console.log(JSON.stringify(specs.map(q=>rels.map(v=>s.satisfies(v,q)))))"""
    result = subprocess.run(["node", "-e", js, str(semver)], input=json.dumps([specs, releases]),
                            text=True, capture_output=True, check=True, timeout=60)
    for spec, expected in zip(specs, json.loads(result.stdout), strict=True):
        for release, accepted in zip(releases, expected, strict=True):
            assert versions.admits("npm", spec, release) is accepted, (spec, release)
