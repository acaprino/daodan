"""Canonical test runner names shared by premap (CI workflow detection) and dynamic observers.

Keeping these runner identifiers in a Layer-1 data module avoids an upward import from Step 4 (`premap`)
into Step 7 (`dynamic`) while preserving a single source of truth.
"""
from __future__ import annotations

from collections.abc import Sequence
import posixpath

CLANG_RUNNER = "ctest"
MESON_RUNNER = "meson test"
BAZEL_RUNNER = "bazel test"
CLANG_RUNNERS = (CLANG_RUNNER, MESON_RUNNER, BAZEL_RUNNER)
DOTNET_RUNNER = "dotnet test"
GO_RUNNER = "go test"
JAVASCRIPT_RUNNERS = ("jest", "mocha", "node:test", "npm", "vitest", "turbo", "lerna", "playwright", "bun")
JVM_PROGRAMS = {"gradle": ("gradle", "gradlew"), "maven": ("mvn", "mvnw")}
JVM_RUNNERS = tuple(name for names in JVM_PROGRAMS.values() for name in names)
ANT_RUNNER = "ant"  # an Ant target that runs JUnit, by its name: the JVM observer's too
SBT_RUNNER = "sbt"  # an sbt build's tests under the JVM observer's agent
DJANGO_RUNNER = "django test"
PYTHON_RUNNERS = ("pytest", "unittest", "tox", DJANGO_RUNNER)
RUST_RUNNER = "cargo test"
PHPUNIT_RUNNER = "phpunit"
PEST_RUNNER = "pest"
PHP_RUNNERS = (PHPUNIT_RUNNER, PEST_RUNNER)
# Known runners with no dynamic call observer yet: never hijack into another language's observer via `dynamic.scripted`.
UNOBSERVED_RUNNERS = PHP_RUNNERS

ALL_OBSERVED_RUNNERS = (
    *CLANG_RUNNERS,
    DOTNET_RUNNER,
    GO_RUNNER,
    RUST_RUNNER,
    *JAVASCRIPT_RUNNERS,
    *JVM_RUNNERS,
    ANT_RUNNER,
    SBT_RUNNER,
    *PYTHON_RUNNERS,
)

# Official `cargo test` options taking a separate value argument (`cargo test --help`).
CARGO_TEST_VALUED = frozenset({
    "-p", "--package", "--exclude", "--manifest-path", "-F", "--features",
    "--bin", "--example", "--test", "--bench", "-j", "--jobs", "--profile",
    "--target", "--target-dir", "--color", "--config", "-Z", "--timings",
    "--lockfile-path", "--message-format",
})


def cargo_target(words: Sequence[str], cwd: str = ".") -> tuple | None:
    """Normalized package/manifest/exclusion target of a `cargo test` invocation, or None for workspace scope."""
    if len(words) < 2 or posixpath.basename(words[0]) != "cargo" or words[1] != "test":
        return None
    packages: list[str] = []
    excludes: list[str] = []
    manifest: str | None = None
    feature_modes: set[str] = set()
    features: list[str] = []
    i = 2
    while i < len(words):
        word = words[i]
        if word == "--":
            break
        if word.startswith("--") and "=" in word:
            flag, _, value = word.partition("=")
            i += 1
        elif word.startswith(("-p", "-F", "-j", "-Z")) and len(word) > 2 and not word.startswith("--"):
            flag, value = word[:2], word[2:]
            i += 1
        elif word in CARGO_TEST_VALUED:
            flag = word
            value = words[i + 1] if i + 1 < len(words) else ""
            i += 2
        else:
            flag, value = word, None
            i += 1
        if flag in ("-p", "--package") and value:
            packages.append(value)
        elif flag == "--exclude" and value:
            excludes.append(value)
        elif flag == "--manifest-path" and value:
            manifest = posixpath.normpath(posixpath.join(cwd or ".", value))
        elif flag in ("-F", "--features") and value:
            features.extend(part for part in value.replace(",", " ").split() if part)
        elif flag in ("--all-features", "--no-default-features"):
            feature_modes.add(flag)
    norm_cwd = posixpath.normpath(cwd or ".")
    if (not (packages or excludes or manifest) and norm_cwd != "."
            and (feature_modes or features) and "--workspace" not in words and "--all" not in words):
        manifest = f"{norm_cwd}/Cargo.toml"
    if not (packages or excludes or manifest):
        return None
    return (
        tuple(sorted(set(packages))),
        tuple(sorted(set(excludes))),
        manifest,
        tuple(sorted(feature_modes)),
        tuple(sorted(set(features))),
    )
