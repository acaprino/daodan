"""Version semantics shared by dependency checks, toolchain preparation and execution plans.

Always pass the ecosystem and the role of the input. A selected Python 3.12 is a release,
a requested interpreter 3.12 is a series, and a Cargo dependency 3.12 is a caret requirement.
No registry lookup, project code or shell commands here. Only native resolvers select an installation.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.version import Version as PythonVersion
from semver import Version as SemVer

NODE_TOOLS = {"node", "deno", "bun", "pnpm", "npm"}
MAX_LENGTH = 512


def _text(value):
    if not isinstance(value, str) or not value.strip() or len(value) > MAX_LENGTH or not value.isprintable():
        raise ValueError("missing or invalid version")
    return value.strip()


def parse_version(eco, value):
    """A selected release only. Never fill in missing SemVer fields."""
    text = _text(value)
    if eco in ("pypi", "python"):
        return PythonVersion(text)
    if eco in NODE_TOOLS:
        return SemVer.parse(text.removeprefix("v"))
    if eco == "crates":
        return SemVer.parse(text)
    raise ValueError("unsupported version ecosystem")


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
    if "|" in text or " - " in text or text.startswith("v"):
        raise ValueError("unsupported Cargo requirement")
    terms = []
    for term in text.split(","):
        term = term.strip()
        if not term or len(term.lstrip("<>=~^").strip().split()) != 1:
            raise ValueError("invalid Cargo comparator")
        if term[0].isdigit() and not {"*", "x", "X"}.intersection(term.split(".")):
            term = "^" + term
        terms.append(term)
    return " ".join(terms)


@dataclass(frozen=True)
class Requirement:
    ecosystem: str
    alternatives: tuple[SpecifierSet, ...] = ()
    npm: object = None

    def accepts(self, release):
        value = parse_version(self.ecosystem, release)
        if self.npm is not None:
            return self.npm.test(str(value))
        return any(spec.contains(value) for spec in self.alternatives)

    def intersects(self, lower=None, upper=None, *, inclusive=False):
        """Is any release permitted inside [lower, upper) or [lower, upper]? Never select it for installation."""
        if self.npm is None:
            bounds = [">=" + str(lower)] if lower is not None else []
            if upper is not None:
                bounds.append(("<=" if inclusive else "<") + str(upper))
            window = SpecifierSet(",".join(bounds))
            return any(not spec.is_disjoint(window) for spec in self.alternatives)
        # node-semver exposes comparator sets but no intersection operation in its Python port.
        # Each OR arm can first match at the lower edge, a comparator, or its immediate successor.
        # Test those witnesses with the parser itself, including its prerelease admission rule.
        from nodesemver import ANY
        starts = {lower or SemVer(0)}
        for arm in self.npm.set:
            starts.update(SemVer.parse(str(c.semver)) for c in arm if c.semver is not ANY)
        for start in starts:
            after = start.replace(prerelease=start.prerelease + ".0") if start.prerelease else start.bump_patch()
            for value in (start, after, start.finalize_version()):
                if lower is not None and value < lower:
                    continue
                if upper is not None and (value > upper or (not inclusive and value == upper)):
                    continue
                if self.npm.test(str(value)):
                    return True
        return False


@lru_cache(maxsize=1024)
def requirement(eco: str, stated: str) -> Requirement:
    """Parse declarations independently of whether that package is actually present."""
    text = _text(stated)
    if eco in ("pypi", "python"):
        return Requirement(eco, tuple(SpecifierSet(s) for s in python_specs(text, tool=eco == "python")))
    if eco in NODE_TOOLS or eco == "crates":
        # npm's native semver runs only in Kiri. The standalone host uses its Python port.
        from nodesemver import Range
        return Requirement(eco, npm=Range(_cargo(text) if eco == "crates" else text, loose=False))
    raise ValueError("unsupported requirement ecosystem")


def admits(eco, stated, release) -> bool | None:
    """Unknown input is not a negative match. Native tools retain ownership of aliases and tags."""
    try:
        return requirement(eco, stated).accepts(release)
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
        for arm in asked.npm.set:
            if all(c.semver is ANY or (c.operator in (">", ">=") and c.test(str(low)))
                   or (c.operator in ("<", "<=") and SemVer.parse(str(c.semver)) >= end) for c in arm):
                return "keep"
        return "resolve"
    except (ValueError, TypeError, OverflowError):
        return "resolve"  # defer unfamiliar syntax to the tool's own resolver in Kiri
