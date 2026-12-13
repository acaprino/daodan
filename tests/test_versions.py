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


@pytest.mark.parametrize("ecosystem, spec", [
    ("npm", "latest"), ("npm", "workspace:*"), ("npm", "file:../folder"),
    ("crates", "1 || 2"), ("pypi", "git+https://example.org/lib"), ("npm", "9" * 800),
    ("python", "unknown"), ("pypi", ""), ("npm", None), ("unknown", "1"),
])
def test_unknown_does_not_mean_safe_or_incompatible(ecosystem, spec):
    assert versions.admits(ecosystem, spec, "20.1.7") is None


@pytest.mark.parametrize("eco,spec,lo,hi,inclusive,overlap", [
    ("npm", "^20.1.0", "20.1.7", "20.1.8", False, True),
    ("npm", "20.1.8", "20.1.7", "20.1.8", False, False),
    ("npm", "20.1.8", "20.1.7", "20.1.8", True, True),
    ("npm", ">20.1.6 <20.1.8", None, "20.1.8", False, True),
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
