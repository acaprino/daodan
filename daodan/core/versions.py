"""Version semantics shared by dependency checks, toolchain preparation and execution plans.

Always pass the ecosystem and the role of the input. A selected Python 3.12 is a release,
a requested interpreter 3.12 is a series, and a Cargo dependency 3.12 is a caret requirement.
No registry lookup, project code or shell commands here. Only native resolvers select an installation.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import takewhile
from pathlib import PurePosixPath
from string import ascii_letters, ascii_lowercase, digits

from packaging.markers import Environment, Marker, UndefinedEnvironmentName
from packaging.requirements import InvalidRequirement, Requirement as PythonRequirement
from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.version import Version as PythonVersion
from semver import Version as SemVer

from daodan.core import ecosystems

NODE_TOOLS = {"node", "deno", "bun", "pnpm", "npm"}
SEMVER_TOOLS = NODE_TOOLS | {"go", "dotnet"}
MAX_LENGTH = 512


def python_environment(record) -> dict:
    """Only PEP 508 interpreter facts. In particular, never infer an extras or dependency group selection."""
    if not isinstance(record, dict):
        return {}
    return {key: value for key, value in record.items() if key in Environment.__annotations__
            and isinstance(value, str) and value and len(value) <= MAX_LENGTH and value.isprintable()}


def python_marker(expression: str, target: dict) -> bool | None:
    """PEP 508 for this interpreter only. evaluate() fills missing keys from Daodan's own host."""
    try:
        return Marker(expression).evaluate_prepared(target)
    except (ValueError, UndefinedEnvironmentName, RecursionError, OverflowError, TypeError):
        return None


def _text(value):
    if not isinstance(value, str) or not value.strip() or len(value) > MAX_LENGTH or not value.isprintable():
        raise ValueError("missing or invalid version")
    return value.strip()


def parse_version(eco, value):
    """A selected release only. Never fill in missing SemVer fields."""
    text = _text(value)
    if eco in ("pypi", "python"):
        return PythonVersion(text)
    if eco in SEMVER_TOOLS:
        return SemVer.parse(text.removeprefix("v"))
    if eco == "crates":
        return SemVer.parse(text)
    raise ValueError("unsupported version ecosystem")


def release_key(eco: str, release):
    """Identity of one artifact. PEP 440 normalizes zeros. SemVer build labels distinguish artifacts."""
    version = parse_version(eco, release)
    return str(version) if isinstance(version, SemVer) else version


def in_interval(value, lower=None, upper=None, *, inclusive=False) -> bool:
    """Precedence of parsed releases, with an inclusive lower bound and optional inclusive upper bound."""
    return ((lower is None or value >= lower) and
            (upper is None or value < upper or (inclusive and value == upper)))


def in_cycle(eco: str, release: str, cycle: str) -> bool:
    """Numeric product cycles are whole components of the release, so 2.1 cannot match 2.10."""
    if not narrow_prefix(cycle, cycle):
        return False
    value = parse_version(eco, release)
    if isinstance(value, PythonVersion):
        if value.epoch:
            return False
        parts = value.release
    else:
        parts = (value.major, value.minor, value.patch)
    return ".".join(map(str, parts[:cycle.count(".") + 1])) == cycle


# Only the container resolves named mise channels such as "lts/hydrogen".
def tool_request(text: str) -> str:
    """A mise pin can be a series. SemVer handles prereleases and build metadata."""
    if text == "lts/*":
        return "name"
    try:
        SemVer.parse(text.removeprefix("v"), optional_minor_and_patch=True)
        return "pin"
    except ValueError:
        if text and text[0] in ascii_letters and not set(text).difference(ascii_letters + digits + "_.:/-"):
            return "range" if {"x", "X"}.intersection(text.split(".")) else "name"
        return "range"


def jdk_major(version) -> int | None:
    """Major version of a project-stated JDK (`21`, `21.0.2`, `21-ea`, `1.8` -> 8), or None."""
    head = str(version or "").strip().removeprefix("1.")
    digits = "".join(takewhile(str.isdigit, head))
    return int(digits) if digits else None


def numeric_release(text: str) -> tuple[int, ...]:
    """The numeric components of Go and CMake minimums or a runtime series. Ignore invalid inputs."""
    try:
        return PythonVersion(_text(text).removeprefix("go")).release
    except (ValueError, TypeError):
        return ()


def release_order(text: str) -> PythonVersion:
    """Comparable release order where trailing zeros match (`1.24 == 1.24.0`) and pre-releases sort below finals."""
    try:
        return PythonVersion(_text(text).removeprefix("go").removeprefix("v"))
    except (ValueError, TypeError):
        return PythonVersion("0")


def semver_at_least(text: str, minimum: tuple[int, int, int]) -> bool:
    """Whether strict SemVer `text` (ignoring build metadata) is at least `minimum` (pre-releases sort below)."""
    try:
        parsed = SemVer.parse(_text(text).removeprefix("v"))
    except ValueError:
        return False
    return parsed >= SemVer(*minimum)


def go_release_at_least(current: str, tag: str) -> bool:
    """Whether Go toolchain `current` satisfies a `//go:build` `go1.N` release tag."""
    if not tag.startswith("go1.") or not tag[4:].isdigit():
        return False
    return release_order(current) >= release_order(tag[2:])


def narrow_prefix(held: str, other: str) -> str | None:
    """mise accepts a numeric prefix. Return the more specific of two compatible prefixes."""
    short, long = sorted((v.split(".") for v in (held, other)), key=len)
    if short == long[:len(short)] and all(p.isascii() and p.isdigit() for p in long):
        return ".".join(long)
    return None


def python_series(text: str) -> str | None:
    """The release requested by a Python version file, image tag or equality wildcard."""
    if not isinstance(text, str) or len(text) > MAX_LENGTH:
        return None
    text = text.strip().removeprefix("v")
    if text.startswith("=="):
        try:
            parts = list(SpecifierSet(text))
        except InvalidSpecifier:
            return None
        if len(parts) != 1 or parts[0].operator != "==" or not parts[0].version.endswith(".*"):
            return None
        text = parts[0].version[:-2]
    base, _, suffix = text.partition("-")
    if suffix:
        try:
            PythonVersion(text)
        except ValueError:
            if not suffix[0].isalpha() or not all(c.isalnum() or c in ".-" for c in suffix):
                return None
        else:
            return None  # a recognized prerelease or post release cannot stand for the final series
    if len(base.split(".")) <= 3 and narrow_prefix(base, base):
        return base
    return None


def python_minor(spec: str) -> tuple[int, int] | None:
    """`(major, minor)` of a virtualenv/tox Python spec (`py313`, `3.11`, `cpython-3.11`, `pypy-3.10`, `python3.12`,
    `cpython3.12-64`), or None when no minor is stated or the spec is a path."""
    if not isinstance(spec, str) or len(spec) > MAX_LENGTH:
        return None
    token = next(iter(spec.split()), "").lower()
    rest = token.lstrip(ascii_lowercase)
    if rest != token:
        rest = rest.removeprefix("-")
    lead = rest[:len(rest) - len(rest.lstrip(digits + "."))]
    parts = lead.split(".")
    if 2 <= len(parts) <= 3 and all(p.isascii() and p.isdigit() for p in parts):
        return int(parts[0]), int(parts[1])
    if len(parts) == 1 and parts[0].isascii() and parts[0].isdigit() and int(parts[0]) > 9:
        return int(parts[0][0]), int(parts[0][1:])
    return None


def python_specs(text, *, tool=False):
    """Return alternative PEP 440 intersections. Poetry owns its extra syntax, including unions."""
    text = _text(text)
    if tool and (series := python_series(text)):
        return ("==" + series + (".*" if series.count(".") < 2 else ""),)
    try:
        SpecifierSet(text)
        return (text,)
    except InvalidSpecifier:
        pass
    from poetry.core.constraints.version import parse_constraint

    alternatives = []
    for span in parse_constraint(text).flatten():
        if span.min == span.max and span.min is not None:
            alternatives.append("==" + str(span.min))
        else:
            bounds = []
            if span.min is not None:
                bounds.append((">=" if span.include_min else ">") + str(span.min))
            if span.max is not None:
                bounds.append(("<=" if span.include_max else "<") + str(span.max))
            alternatives.append(",".join(bounds))
    if not alternatives:
        raise ValueError("empty Python constraint")
    return tuple(alternatives)


def _cargo(text):
    """Cargo.toml uses comma conjunctions and an implicit caret for a bare release.
    Cargo metadata is authoritative for resolutions. Only translate the shared SemVer subset
    for offline candidates. Never give an npm union or hyphen range Cargo semantics.
    """
    if "|" in text or " - " in text:
        raise ValueError("unsupported Cargo requirement")
    terms = []
    for term in text.split(","):
        term = term.strip()
        body = term.lstrip("<>=~^").strip()
        if not term or len(body.split()) != 1:
            raise ValueError("invalid Cargo comparator")
        if body.startswith(("v", "V")):
            raise ValueError("unsupported Cargo requirement")
        core = term.partition("-")[0].partition("+")[0]
        if term[0].isdigit() and not {"*", "x", "X"}.intersection(core.split(".")):
            term = "^" + term
        terms.append(term)
    return " ".join(terms)


@dataclass(frozen=True)
class Requirement:
    ecosystem: str
    alternatives: tuple[SpecifierSet, ...] = ()
    npm: object = None
    prerelease_bounds: object = None

    def accepts(self, release):
        value = parse_version(self.ecosystem, release)
        if self.npm is not None:
            return self._allows(value)
        return any(spec.contains(value) for spec in self.alternatives)

    def _allows(self, value):
        # The default mode checks admission to a prerelease line. The inclusive mode also
        # compares partial upper bounds at -0. Both conditions must hold for a prerelease.
        return self.npm.test(str(value)) and (not value.prerelease or self.prerelease_bounds.test(str(value)))

    def intersects(self, lower=None, upper=None, *, inclusive=False):
        """Is any release permitted inside [lower, upper) or [lower, upper]? Never select it for installation."""
        if self.npm is None:
            bounds = [">=" + str(lower)] if lower is not None else []
            if upper is not None:
                bounds.append(("<=" if inclusive else "<") + str(upper))
            window = SpecifierSet(",".join(bounds))
            return any(not spec.is_disjoint(window) for spec in self.alternatives)
        return any(in_interval(value, lower, upper, inclusive=inclusive) for value in self._witnesses(lower))

    def _witnesses(self, lower=None):
        """The Python port exposes comparator sets but no intersection operation. The first accepted
        release in any arm is a boundary or its successor. npm itself judges prerelease admission."""
        from nodesemver import ANY
        starts = {lower or SemVer(0)}
        for arm in self.npm.set:
            starts.update(SemVer.parse(str(c.semver)) for c in arm if c.semver is not ANY)
        for start in starts:
            after = start.replace(prerelease=start.prerelease + ".0") if start.prerelease else start.bump_patch()
            candidates = (start, after, start.finalize_version())
            if start.prerelease:
                candidates = (*candidates, start.replace(prerelease="0", build=None))
            for value in candidates:
                if self._allows(value):
                    yield value


@lru_cache(maxsize=1024)
def requirement(eco: str, stated: str) -> Requirement:
    """Parse declarations independently of whether that package is actually present."""
    text = _text(stated)
    if eco in ("pypi", "python"):
        return Requirement(eco, tuple(SpecifierSet(s) for s in python_specs(text, tool=eco == "python")))
    if eco in SEMVER_TOOLS or eco == "crates":
        # npm's native semver runs only in Kiri. The standalone host uses its Python port.
        from nodesemver import Range
        spec = _cargo(text) if eco == "crates" else text
        return Requirement(eco, npm=Range(spec, loose=False),
                           prerelease_bounds=Range(spec, loose=False, include_prerelease=True))
    raise ValueError("unsupported requirement ecosystem")


def admits(eco, stated, release, *, dist_tags=None) -> bool | None:
    """Match a request against an exact release. Supply only the tags verified for this package and run."""
    try:
        if eco == "npm" and dist_tags and stated in dist_tags:
            return release_key(eco, release) == release_key(eco, dist_tags[stated])
        return requirement(eco, stated).accepts(release)
    except (ValueError, TypeError, OverflowError):
        return None


def library_request(eco: str, stated: str) -> str:
    """Use the same PEP 440 spelling as the manifest reader. Preserve Poetry and other native syntax."""
    if eco == "pypi":
        try:  # PEP 508 takes a specifier in parentheses as well, which are the requirement's and no part of it
            return str(PythonRequirement(f"x {stated}").specifier) or stated
        except InvalidRequirement:
            pass
    return stated


def library_key(item: dict) -> tuple:
    """Within a module, npm must agree on both the local name and the registry package."""
    eco = ecosystems.canonical(item["ecosystem"])
    if eco == "npm":
        name = (item.get("alias", item["name"]), npm_alias_target(item) or item["name"])
    else:
        name = ecosystems.key(eco, item["name"])
    return eco, name, item.get("marker"), item.get("target")


def pnpm_release(reference: str) -> str:
    """Release in a pnpm importer, before its peer context `(react@…)` or, up to format 5, `_react@…`."""
    return reference.partition("(")[0].partition("_")[0]


@lru_cache(maxsize=1024)
def npm_ranges_overlap(first: str, second: str) -> bool:
    """An npm override selector applies to the original edge range, before its version is replaced."""
    try:
        a, b = requirement("npm", first), requirement("npm", second)
        # A common release can start at a boundary of either range.
        return (any(b._allows(v) for v in a._witnesses())
                or any(a._allows(v) for v in b._witnesses()))
    except (ValueError, TypeError, OverflowError):
        return False


@lru_cache(maxsize=1024)
def npm_override_covers(selector: str, request: str) -> bool:
    """Whether the range of an npm override key applies to a request (OverrideSet.getEdgeRule of @npmcli/arborist 9.9.4).
    An alias counts with the range of its target and a repository with its `#semver:`. npm also accepts a request that has
    no version to compare, such as a tag or a folder."""
    if request.lstrip().lower().startswith("npm:"):
        name, _, wanted = request.partition(":")[2].rpartition("@")
        request = wanted if name else "*"
    request = request.partition("#semver:")[2] or request
    try:
        requirement("npm", request)
    except (ValueError, TypeError, OverflowError):
        return True
    return npm_ranges_overlap(selector, request)


def npm_lock_slot(row: dict) -> tuple[str, str] | None:
    """The exact consumer and local import name recorded by the producer. Keep transitive slots separate."""
    location = row["location"]
    if row.get("declared_in"):
        return row["declared_in"], location.rsplit("/node_modules/", 1)[-1]
    if location.startswith("node_modules/") and "/node_modules/" not in location:
        return PurePosixPath(row["path"]).with_name("package.json").as_posix(), location.removeprefix("node_modules/")
    return None


def npm_alias_target(item: dict) -> str | None:
    """Only explicit npm aliases identify a registry target independently of the local name."""
    if item.get("package_name") and ecosystems.canonical(item["ecosystem"]) == "npm":
        return item["package_name"]
    return None


def same_environment(path: str | None, selected: dict, environment_root: str | None = None) -> bool:
    """Older observations may lack a root. Never pair two known, different environments."""
    root = selected.get("root")
    if not root or not path:
        return True
    expected = PurePosixPath(environment_root) if environment_root else PurePosixPath(path).parent
    return expected == PurePosixPath(root)


def library_match(declared: dict, selected: dict) -> bool | None:
    """For a candidate indexed by library_key, reject unrelated sites and incompatible releases.

    An unknown range can be displayed beside a unique direct selection. Only a confirmed
    match settles the request for the dependency check.
    """
    if not selected.get("direct", True):
        return False
    eco = ecosystems.canonical(declared["ecosystem"])
    if "ecosystem" in selected:
        if library_key(declared) != library_key(selected):
            return False
    # Raw npm observations have already been indexed by location, but carry no ecosystem.
    elif eco == "npm" and selected.get("name") != (npm_alias_target(declared) or declared["name"]):
        return False
    path, owner = declared.get("path"), selected.get("declared_in")
    if eco == "npm" and not owner and selected.get("path"):
        owner = (PurePosixPath(selected["path"]).parent / "package.json").as_posix()
    owners = selected.get("requested_in", (owner,) if owner else None)
    if path and owners is not None and path not in owners:
        return False
    if not same_environment(path, selected, declared.get("environment_root")):
        return False
    stated, release = declared.get("version"), selected.get("version")
    if not release:
        return None
    # Arborist records the tag on the direct edge. Its registry value can change after installation.
    if not stated or (eco == "npm" and selected.get("tag") == stated):
        return True
    return admits(eco, stated, release)


def library_resolutions(module: dict) -> list[dict]:
    """Older snapshots stored direct npm locks on the declaration itself."""
    resolved = module.get("resolved_libraries") or []
    legacy = {(item["lock_path"], item["name"], item["locked_version"]): item
              for item in module.get("libraries", ()) if item.get("locked_version") and item.get("lock_path")}
    if not legacy:
        return resolved
    for row in resolved:
        legacy.pop((row.get("path"), row.get("alias", row["name"]), row.get("version")), None)
    return resolved + [{"ecosystem": item["ecosystem"], "name": name, "version": release, "direct": True,
                        "path": lock, "declared_in": item["path"], "location": "node_modules/" + name}
                       for (lock, name, release), item in legacy.items()]


def npm_major(stated: str, *, locked: str = "") -> int | None:
    """One selected major, or the only major allowed by every arm. Never trust the first arm of a union."""
    try:
        if locked:
            return parse_version("npm", locked).major
        constraint = requirement("npm", stated)
        majors = {value.major for value in constraint._witnesses()}
        if len(majors) != 1:
            return None
        major, = majors
        # Open ranges may also admit later majors without having a comparator there.
        if constraint.accepts(str(SemVer(major + 1))) or constraint.accepts(f"{major + 1}.0.0-0"):
            return None
        return major
    except (ValueError, TypeError, OverflowError):
        return None


def python_admits(stated: str, version: tuple) -> bool | None:
    return admits("python", stated, ".".join(map(str, version)))


def python_at_least(stated: str, minimum: tuple) -> bool | None:
    """Whether an interpreter requirement allows any release from the minimum onwards."""
    try:
        lower = parse_version("python", ".".join(map(str, minimum)))
        return requirement("python", stated).intersects(lower)
    except (ValueError, TypeError, OverflowError):
        return None


def python_disjoint(one: str, other: str) -> bool:
    """Whether no interpreter release satisfies both requirements. A pre-release counts as its release, as for uv and
    pip: 3.15.0rc2 is one of `>=3.15`."""
    def final(stated):
        try:
            return PythonVersion(stated.strip().removeprefix("v")).base_version
        except ValueError:
            return stated
    try:
        return all(a.is_disjoint(b) for a in requirement("python", final(one)).alternatives
                   for b in requirement("python", final(other)).alternatives)
    except (ValueError, TypeError, OverflowError):
        return False


def constrain_tool(tool: str, selected: str, stated: str) -> str:
    """Compare a mise release/series with another request: keep, resolve both, or report a conflict."""
    try:
        asked = requirement(tool, stated)
        if selected.count(".") >= 2:
            return "keep" if asked.accepts(selected) else "conflict"
        if not narrow_prefix(selected, selected):
            return "resolve"
        if tool == "python":
            prefix = requirement(tool, selected).alternatives[0]
            if any(prefix.is_subset(spec) for spec in asked.alternatives):
                return "keep"
            return "conflict" if all(prefix.is_disjoint(spec) for spec in asked.alternatives) else "resolve"
        low = SemVer.parse(selected, optional_minor_and_patch=True)
        end = low.bump_minor() if "." in selected else low.bump_major()
        if not asked.intersects(low, end):
            return "conflict"
        # Let mise install a prefix directly only when one entire comparator set admits the series.
        from nodesemver import ANY
        upper_floor = end.replace(prerelease="0")
        for arm in asked.npm.set:
            if all(c.semver is ANY or (c.operator in (">", ">=") and c.test(str(low)))
                   or (c.operator in ("<", "<=") and SemVer.parse(str(c.semver)) >= upper_floor) for c in arm):
                return "keep"
        return "resolve"
    except (ValueError, TypeError, OverflowError):
        return "resolve"  # defer unfamiliar syntax to the tool's own resolver in Kiri
