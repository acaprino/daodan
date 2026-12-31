"""Identity of recorded dependencies, independent of how a project was built.

Aliases describe package managers only. A toolchain named python or a Debian
package named node must never be treated as a PyPI or npm project. An OSV
archive is enabled only with a matching version adapter and accepted sources.
"""
from dataclasses import dataclass

from packaging.utils import canonicalize_name


@dataclass(frozen=True)
class Ecosystem:
    category: str = "package"
    aliases: tuple[str, ...] = ()
    readers: tuple[str, ...] = ()
    osv: str | None = None
    purl: str | None = None


REGISTRY = {
    "npm": Ecosystem(aliases=("yarn", "pnpm", "bun"),
                     readers=("npm", "npm-files", "npm-installed", "npm-tests", "npm-start"),
                     osv="npm", purl="npm"),
    "pypi": Ecosystem(aliases=("python", "pip", "poetry", "uv", "pdm", "pipenv", "hatch"),
                      readers=("requirements", "uv", "uv-pip", "poetry", "python-build", "python-tests", "tox"),
                      osv="PyPI", purl="pypi"),
    "crates": Ecosystem(aliases=("cargo", "crates.io"), readers=("cargo",), osv="crates.io", purl="cargo"),
    "maven": Ecosystem(aliases=("gradle", "sbt"), readers=("jvm-files", "maven", "gradle", "sbt")),
    "go": Ecosystem(aliases=("gomod", "golang"), readers=("go",)),
    "nuget": Ecosystem(aliases=("dotnet",), readers=("dotnet", "project-files")),
    "rubygems": Ecosystem(aliases=("bundler", "gem")),
    "composer": Ecosystem(aliases=("packagist",)),
    "deno": Ecosystem(),
    "jsr": Ecosystem(),
    "pub": Ecosystem(aliases=("melos",)),
    "swiftpm": Ecosystem(aliases=("swift",)),
    "cocoapods": Ecosystem(),
    "hex": Ecosystem(aliases=("mix",)),
    "hackage": Ecosystem(aliases=("cabal",)),
    "julia": Ecosystem(),
    "opam": Ecosystem(),
    "cran": Ecosystem(),
    "terraform": Ecosystem(),
    "terraform-resource": Ecosystem(),
    "github-actions": Ecosystem(),
    "bazel": Ecosystem(readers=("bazel",)),
    "conan": Ecosystem("native", readers=("cmake",)),
    "vcpkg": Ecosystem("native", readers=("cmake", "vcpkg")),
    "docker": Ecosystem("image", readers=("compose", "buildkit")),
    "devcontainer-feature": Ecosystem("tool", readers=("devcontainer",)),
    "toolchain": Ecosystem("tool"),
    "apt": Ecosystem("system", aliases=("apt-get",)),
    **{name: Ecosystem("system") for name in ("deb", "dpkg", "apk", "rpm", "dnf", "yum", "zypper",
                                              "homebrew", "winget", "chocolatey", "scoop")},
}
_NAMES = {alias: name for name, spec in REGISTRY.items() for alias in (name, *spec.aliases)}
_UNKNOWN = Ecosystem("external")


def canonical(manager: str) -> str:
    """Keep unknown namespaces distinct. A name match alone never changes ecosystem."""
    manager = manager.lower()
    return _NAMES.get(manager, manager)


def describe(manager: str) -> Ecosystem:
    return REGISTRY.get(canonical(manager), _UNKNOWN)


def key(eco: str, name: str) -> str:
    return canonicalize_name(name) if canonical(eco) == "pypi" else name
